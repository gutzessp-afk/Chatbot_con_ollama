from flask import current_app as app, request, jsonify
import os
from datetime import datetime
from dotenv import load_dotenv

from app import db
from app.models import Interaccion
from app.services.whatsapp import enviar_mensaje
from app.services.rag_ollama import generar_respuesta

load_dotenv()

VERIFY_TOKEN = os.getenv("META_WEBHOOK_VERIFY_TOKEN")


@app.route('/', methods=['GET'])
def index():
    return jsonify({"mensaje": "🏋️ AshenFit Bot funcionando 🚀"}), 200


@app.route("/webhook", methods=["GET", "POST"])
def webhook_whatsapp():
    # === Verificación del webhook (GET) ===
    if request.method == "GET":
        if request.args.get("hub.verify_token") == VERIFY_TOKEN:
            print("✅ Webhook verificado por Meta", flush=True)
            return request.args.get("hub.challenge")
        print("❌ Token de verificación inválido", flush=True)
        return "Error de autenticación", 403
    
    # === Recepción de mensajes (POST) ===
    elif request.method == "POST":
        try:
            body = request.get_json()
            if not body:
                return "Sin Body", 200
            
            entry = body.get("entry", [{}])[0]
            changes = entry.get("changes", [{}])[0]
            value = changes.get("value", {})
            
            if "messages" in value:
                msg = value["messages"][0]
                number = msg.get("from")
                
                # Fix para México: 521 → 52
                if number and number.startswith("521") and len(number) == 13:
                    number = "52" + number[3:]
                
                if "text" in msg:
                    texto_recibido = msg["text"].get("body", "").strip()
                    
                    print("--------------------------------------------------", flush=True)
                    print(f"📥 MENSAJE de {number}: '{texto_recibido}'", flush=True)
                    
                    # === Generar respuesta con Ollama (Llama 3.2) ===
                    respuesta_bot = generar_respuesta(texto_recibido)
                    
                    # === Enviar respuesta a WhatsApp ===
                    envio_exitoso = enviar_mensaje(number, respuesta_bot)
                    
                    # === Guardar en BD ===
                    if envio_exitoso:
                        nueva_interaccion = Interaccion(
                            telefono_usuario=number,
                            mensaje_usuario=texto_recibido,
                            respuesta_bot=respuesta_bot,
                            fecha=datetime.utcnow()
                        )
                        db.session.add(nueva_interaccion)
                        db.session.commit()
                        print("💾 Interacción guardada en BD", flush=True)
                    print("--------------------------------------------------", flush=True)
            
            return "EVENT_RECEIVED", 200
            
        except Exception as e:
            print(f"🚨 ERROR POST: {str(e)}", flush=True)
            return "EVENT_RECEIVED", 500