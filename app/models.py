from datetime import datetime
from app import db


class Interaccion(db.Model):
    __tablename__ = 'interacciones'
    
    id = db.Column(db.Integer, primary_key=True)
    telefono_usuario = db.Column(db.String(20), nullable=False)
    mensaje_usuario = db.Column(db.Text, nullable=False)
    respuesta_bot = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Interaccion {self.telefono_usuario} - {self.fecha}>"