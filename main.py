import pandas as pd

def load_pokemon_db(
    csv_path: str = 'db/pokemon_db.csv',
    ffill: bool = False,
) -> pd.DataFrame:
    """Read the Pokémon database CSV and return a DataFrame.

    This normalises the column names so that callers can always refer to
    ``dex_number`` instead of the awkward ``dex_no`` used in the source
    CSV. Forward-filling can be applied before or after renaming; it is
    performed prior to renaming so that any blank ``dex_no`` cells also
    get propagated.

    Parameters
    ----------
    csv_path : str
        Path to the CSV file (defaults to the database location).
    ffill : bool, optional
        If True, forward-fill missing values (`DataFrame.ffill()`),
        by default False.

    Returns
    -------
    pd.DataFrame
        The loaded (and optionally filled) dataset with a ``dex_number``
        column.
    """
    df = pd.read_csv(csv_path)
    if ffill:
        df[['dex_no', 'name']] = df[['dex_no', 'name']].ffill()

    if 'dex_no' in df.columns:
        df = df.rename(columns={'dex_no': 'dex_number'})

    if 'dex_number' in df.columns:
        df['dex_number'] = df['dex_number'].astype('Int64')
    return df


def get_pokemon_location(
    name: str,
    df: pd.DataFrame | None = None,
    csv_path: str = 'db/pokemon_db.csv',
    ffill: bool = True,
) -> pd.Series:
    """Return the location(s) for a given Pokémon name.

    The function will load the dataset if a DataFrame isn't provided.
    Forward-fill is enabled by default so that blank rows are populated
    from previous entries.

    Parameters
    ----------
    name : str
        Pokémon name to look up (case-sensitive by default).
    df : pd.DataFrame or None
        Pre-loaded DataFrame; if None the dataset is read from ``csv_path``.
    csv_path : str
        Path to the CSV file, only used when ``df`` is None.
    ffill : bool
        Whether to forward-fill missing values when loading.

    Returns
    -------
    pd.Series
        Series of location values matching the given name. Empty if not found.
    """
    if df is None:
        df = load_pokemon_db(csv_path=csv_path, ffill=ffill)

    matches = df.loc[df['name'] == name, 'location']
    return matches


def get_pokemon_by_location(
    location: str,
    df: pd.DataFrame | None = None,
    csv_path: str = 'db/pokemon_db.csv',
    ffill: bool = True,
) -> pd.DataFrame:
    """Return all Pokémon entries for a given location.

    This mirrors :func:`get_pokemon_location` but filters by the
    ``location`` column and returns the full row(s) so you can see
    additional fields like dex number or comments.

    Parameters
    ----------
    location : str
        Location name to look up (exact match, case-sensitive).
    df : pd.DataFrame or None
        Existing DataFrame; if ``None`` the CSV is loaded as needed.
    csv_path : str
        Path used when loading the CSV.
    ffill : bool
        Forward-fill missing values during load if True.

    Returns
    -------
    pd.DataFrame
        Rows of the database matching the given location. Empty
        DataFrame if no matches.
    """
    if df is None:
        df = load_pokemon_db(csv_path=csv_path, ffill=ffill)

    matches = df.loc[df['location'] == location]
    return matches


def get_pokemon_detail(
    name: str,
    df: pd.DataFrame | None = None,
    csv_path: str = 'db/pokemon_db.csv',
    ffill: bool = True,
) -> dict | None:
    """Aggregate a single Pokémon's record for a summary view.

    Collects the dex number, every real location the Pokémon is found in
    (with per-version exclusivity), and the first comment/evolution note.
    The ``Unknown`` sentinel location is excluded.

    Returns ``None`` if the name is not present in the dataset.
    """
    if df is None:
        df = load_pokemon_db(csv_path=csv_path, ffill=ffill)

    rows = df.loc[df['name'] == name]
    if rows.empty:
        return None

    dex_series = rows['dex_number'].dropna()
    dex_val = int(dex_series.iloc[0]) if not dex_series.empty else None

    locations = []
    seen = set()
    for _, row in rows.iterrows():
        loc = row.get('location')
        if pd.isna(loc) or loc == 'Unknown' or loc in seen:
            continue
        seen.add(loc)
        exclusive = row.get('exclusive')
        exclusive = exclusive if (pd.notna(exclusive) and exclusive in ('FR', 'LG')) else ''
        locations.append({'location': loc, 'exclusive': exclusive})

    comment_series = rows['comments'].dropna()
    comment_val = str(comment_series.iloc[0]) if not comment_series.empty else ''

    return {
        'dex_number': dex_val,
        'name': name,
        'comments': comment_val,
        'locations': locations,
    }


def get_pokedex_list(
    df: pd.DataFrame | None = None,
    csv_path: str = 'db/pokemon_db.csv',
    ffill: bool = True,
) -> list[dict]:
    """Return the National Dex roster: one ``{dex_number, name}`` per Pokémon,
    ordered by dex number.

    Rows without a dex number or name are skipped, and each dex number appears
    once (the first, named row wins).
    """
    if df is None:
        df = load_pokemon_db(csv_path=csv_path, ffill=ffill)

    named = df.dropna(subset=['dex_number', 'name'])
    named = named.drop_duplicates(subset='dex_number', keep='first')
    named = named.sort_values('dex_number')
    return [
        {'dex_number': int(row['dex_number']), 'name': row['name']}
        for _, row in named.iterrows()
    ]



