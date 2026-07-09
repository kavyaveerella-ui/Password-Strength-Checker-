from app import create_app

app = create_app()

if __name__ == '__main__':
    # Running locally in debug mode
    app.run(host='127.0.0.1', port=5000)
