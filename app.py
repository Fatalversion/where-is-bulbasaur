from flask import Flask, render_template, jsonify, request
import os
import threading
import pandas as pd
from main import load_pokemon_db, get_pokemon_by_location, get_pokemon_detail, get_pokedex_list

app = Flask(__name__)


class DatabaseUnavailable(RuntimeError):
    """Raised when the Pokémon database cannot be loaded and no cache exists."""


@app.errorhandler(DatabaseUnavailable)
def _handle_database_unavailable(err):
    """Return a controlled 503 instead of a 500 stack trace when the DB is gone."""
    return jsonify({'error': 'The Pokémon database is currently unavailable.'}), 503


# Resolve data paths relative to this file so the app works regardless of the
# process working directory (e.g. on Vercel's serverless runtime, where CWD is
# not guaranteed to be the project root).
_HERE = os.path.dirname(os.path.abspath(__file__))

# Lazy-loaded, file-timestamp-aware cache for the Pokémon database
_DF_CACHE = {
    'df': None,               # type: pd.DataFrame | None
    'csv_path': os.path.join(_HERE, 'db', 'pokemon_db.csv'),
    'last_mtime': None        # type: float | None
}
_DF_LOCK = threading.Lock()


def _get_db_df() -> pd.DataFrame:
    """Return a cached DataFrame, reloading if the CSV changed on disk.

    - Loads lazily on first access.
    - Uses os.path.getmtime to detect changes and hot-reload the cache.
    - Applies forward-fill on load for data completeness.
    """
    csv_path = _DF_CACHE['csv_path']
    try:
        mtime = os.path.getmtime(csv_path)
    except OSError:
        # If file missing or inaccessible, fall back to previous cache if any
        mtime = None

    with _DF_LOCK:
        needs_load = (
            _DF_CACHE['df'] is None or
            (mtime is not None and _DF_CACHE['last_mtime'] != mtime)
        )
        if needs_load:
            try:
                # Load with forward-fill for data completeness
                df = load_pokemon_db(csv_path=csv_path, ffill=True)
            except OSError:
                # File missing or unreadable. Honour the documented fallback:
                # serve the last good cache if we have one, otherwise signal
                # unavailability with a controlled 503 (not a 500 stack trace).
                if _DF_CACHE['df'] is not None:
                    return _DF_CACHE['df']
                raise DatabaseUnavailable(csv_path)
            _DF_CACHE['df'] = df
            _DF_CACHE['last_mtime'] = mtime
        return _DF_CACHE['df']


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/locations')
def get_locations():
    """Return all unique locations from the database."""
    df = _get_db_df()
    locations = df['location'].dropna().unique().tolist()
    return jsonify(locations)


@app.route('/api/pokemon')
def get_pokemon():
    """Fetch Pokémon for a given location.

    The location arrives as a query string (``?location=...``) rather than a
    path segment, so names containing spaces or other special characters
    survive hosts that mishandle percent-encoded path segments (e.g. Vercel
    returns an empty 404 for ``%20`` in a path).
    """
    location = request.args.get('location', '')
    df = _get_db_df()
    pokemons = get_pokemon_by_location(location, df=df)
    # Drop rows with no name (e.g. a leading blank row that forward-fill
    # cannot backfill). They are not real Pokémon and would otherwise be
    # serialized as the bare token `NaN`, which is invalid JSON and breaks
    # the browser's response.json().
    pokemons = pokemons[pokemons['name'].notna()]
    if pokemons.empty:
        return jsonify({'error': f'No Pokémon found in {location}'}), 404

    # Convert to list of dicts for JSON serialization
    result = []
    for _, row in pokemons.iterrows():
        result.append({
            'dex_number': int(row['dex_number']) if pd.notna(row['dex_number']) else None,
            'name': row['name'] if pd.notna(row['name']) else None,
            'location': row['location'],
            'exclusive': (row['exclusive'] if pd.notna(row['exclusive']) and row['exclusive'] in ['FR','LG'] else '')
        })
    return jsonify(result)


@app.route('/api/pokemon/detail')
def get_pokemon_summary():
    """Return an aggregated summary for a single Pokémon (``?name=...``)."""
    name = request.args.get('name', '')
    df = _get_db_df()
    detail = get_pokemon_detail(name, df=df)
    if detail is None:
        return jsonify({'error': f'No data found for {name}'}), 404
    return jsonify(detail)


@app.route('/api/pokedex')
def get_pokedex():
    """Return the National Dex roster (dex number + name) for the dex picker."""
    df = _get_db_df()
    return jsonify(get_pokedex_list(df=df))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
