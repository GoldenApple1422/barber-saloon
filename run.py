from app import create_app

app = create_app()
@app.route('/routes')
def index():
    return str(app.url_map)
@app.route('/url-map')
def show_url_map():
    from flask import jsonify
    return jsonify({
        'routes': [str(rule) for rule in app.url_map.iter_rules()],
        'blueprints': list(app.blueprints.keys())
    })
if __name__ == '__main__':
    app.run(debug=True)