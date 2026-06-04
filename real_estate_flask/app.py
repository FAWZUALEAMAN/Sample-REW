import os
import json
from flask import Flask, render_template, request, jsonify, abort

app = Flask(__name__)

# Helper to load properties
def load_properties():
    data_path = os.path.join(os.path.dirname(__file__), 'data', 'properties.json')
    with open(data_path, 'r', encoding='utf-8') as f:
        return json.load(f)

@app.route('/')
def index():
    properties = load_properties()
    featured = [p for p in properties if p.get('featured')]
    return render_template('home.html', featured=featured)

@app.route('/listings')
def listings():
    properties = load_properties()
    
    # Simple search & filter logic
    query = request.args.get('q', '').lower()
    prop_type = request.args.get('type', '').lower()
    price_max = request.args.get('price_max', '')
    
    filtered = properties
    if query:
        filtered = [p for p in filtered if query in p['title'].lower() or query in p['location'].lower()]
    if prop_type:
        filtered = [p for p in filtered if p['type'].lower() == prop_type]
    if price_max:
        try:
            max_val = int(price_max.replace('$', '').replace(',', '').strip())
            def parse_price(p_str):
                return int(p_str.replace('$', '').replace(',', '').strip())
            filtered = [p for p in filtered if parse_price(p['price']) <= max_val]
        except ValueError:
            pass

    # Extract unique types for the filter dropdown
    types = sorted(list(set(p['type'] for p in properties)))
    
    return render_template('listings.html', properties=filtered, types=types, selected_type=prop_type, query=query, price_max=price_max)

@app.route('/property/<int:property_id>')
def property_detail(property_id):
    properties = load_properties()
    prop = next((p for p in properties if p['id'] == property_id), None)
    if not prop:
        abort(404)
    return render_template('property_detail.html', property=prop)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        # In a real app, send email or save to DB. For mock/demo, return success template or JSON.
        return render_template('contact.html', success=True, name=name)
    return render_template('contact.html')

# Flask API Endpoint for AJAX search or dynamic maps
@app.route('/api/properties')
def api_properties():
    return jsonify(load_properties())

@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', content="<h1>404 - Page Not Found</h1><p>The page you are looking for does not exist.</p>"), 404

if __name__ == '__main__':
    app.run(debug=True)
