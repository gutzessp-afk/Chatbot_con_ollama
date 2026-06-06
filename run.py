from app import create_app

app = create_app()

if __name__ == '__main__':
    print("==================================================", flush=True)
    print("🏋️  ASHENFIT BOT - Iniciando servidor", flush=True)
    print("==================================================", flush=True)
    app.run(host="0.0.0.0", debug=True, port=5000)