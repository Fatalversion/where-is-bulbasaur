# Where is Bulbasaur? 🔍

An interactive field guide to the wild Pokémon of Kanto (and the Sevii Islands),
built around the **Pokémon FireRed & LeafGreen** encounter data.

> **Why I made this:** I built this as a personal guide for myself — a quick way
> to look up where every Pokémon can be found and how to catch it, so I can
> complete the **LeafGreen Pokédex** when it comes to the Nintendo Switch.

## What it does

- **Interactive Kanto town map** — click a location to see which Pokémon appear
  there, tagged with FireRed / LeafGreen version exclusivity.
- **National Dex mode** — browse all 151 Gen III Pokémon; pick one to open its
  data card.
- **Data cards** — sprite, types, height/weight, base stats, the Pokédex entry,
  **how to catch it** (fishing / surf / grass), and every location it's found in.

## Tech

- **Backend:** Python + [Flask](https://flask.palletsprojects.com/), with a small
  [pandas](https://pandas.pydata.org/) data layer over a CSV of Kanto / Sevii
  encounter data (`db/pokemon_db.csv`).
- **Frontend:** a single server-rendered page styled as a red Pokédex device —
  no build step, no framework.
- **Live data:** sprites, types, base stats, flavour text and encounter methods
  are pulled from [PokéAPI](https://pokeapi.co).
- **Hosting:** deployed on [Vercel](https://vercel.com) (see `vercel.json`).

## Run it locally

```bash
pip install -r requirements.txt
python app.py
```

Then open <http://localhost:8000>.

## API

| Endpoint | Description |
| --- | --- |
| `GET /api/locations` | Every catalogued location |
| `GET /api/pokemon?location=<name>` | Pokémon found at a location |
| `GET /api/pokemon/detail?name=<name>` | Aggregated info for one Pokémon |
| `GET /api/pokedex` | The National Dex roster (dex number + name) |

## Credits

Pokémon data provided by [PokéAPI](https://pokeapi.co). Pokémon and Pokémon
character names are trademarks of Nintendo, Game Freak and The Pokémon Company.
This is a non-commercial, fan-made reference tool and is not affiliated with or
endorsed by them.
