from app import create_app

app = create_app()
@app.route('/routes')
def index():
    return str(app.url_map)
if __name__ == '__main__':
    app.run(debug=True)