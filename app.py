from flask import Flask, render_template, jsonify
import pandas as pd
from main import load_pokemon_db, get_pokemon_by_location

app = Flask(__name__)

df = load_pokemon_db(ffill=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/locations')
def get_locations():
    """Return all unique locations from the database."""
    locations = df['location'].unique().tolist()
    return jsonify(locations)

@app.route('/api/pokemon/<location>')
def get_pokemon(location):
    """Fetch Pokémon for a given location."""
    pokemons = get_pokemon_by_location(location, df=df)
    if pokemons.empty:
        return jsonify({'error': f'No Pokémon found in {location}'}), 404
    
    # Convert to list of dicts for JSON serialization
    result = []
    for _, row in pokemons.iterrows():
        result.append({
            'dex_number': int(row['dex_number']) if pd.notna(row['dex_number']) else None,
            'name': row['name'],
            'location': row['location'],
            'exclusive': (row['exclusive'] if pd.notna(row['exclusive']) and row['exclusive'] in ['FR','LG'] else '')
        })
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
