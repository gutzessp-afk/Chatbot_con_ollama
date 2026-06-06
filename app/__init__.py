from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
from dotenv import load_dotenv

# Cargar variables del .env
load_dotenv()

# Inicializar la extensión de base de datos
db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    
    # Configuración de la base de datos
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///ashenfit.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Vincular la base de datos con la app
    db.init_app(app)
    
    # Registrar las rutas y modelos dentro del contexto de la app
    with app.app_context():
        from app import routes, models
        db.create_all()
        
    return app