import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("META_ACCESS_TOKEN")
ID_NUMERO_TELEFONO = os.getenv("META_PHONE_NUMBER_ID")
API_VERSION = os.getenv("META_VERSION", "v25.0")

API_URL = f"https://graph.facebook.com/{API_VERSION}/{ID_NUMERO_TELEFONO}/messages"


def enviar_mensaje(numero, texto):
    """
    Envía un mensaje de texto a un número de WhatsApp vía Meta Graph API.
    """
    body = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": texto}
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {TOKEN}"
    }
    
    try:
        print(f"⚙️  Enviando mensaje a {numero}...", flush=True)
        response = requests.post(API_URL, data=json.dumps(body), headers=headers)
        
        if response.status_code == 200:
            print(f"✅ Mensaje entregado a WhatsApp.\n", flush=True)
            return True
        else:
            print(f"❌ ERROR Meta {response.status_code}: {response.text}\n", flush=True)
            return False
            
    except Exception as e:
        print(f"🚨 ERROR en envío: {str(e)}\n", flush=True)
        return False