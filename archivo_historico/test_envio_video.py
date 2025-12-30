import requests
import json

def enviar_prueba_video():
    url_api = "https://www.wasenderapi.com/api/send-message"
    token = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "to": "14077458775",
        "text": "Hola Wilmer, esta es una prueba de video desde Cygnus Hub.",
        "media_url": "https://files.catbox.moe/v1pnfl.mp4"
    }
    
    print(f"🚀 Iniciando envío de video a {payload['to']}...")
    
    try:
        response = requests.post(url_api, headers=headers, json=payload, timeout=60)
        
        if response.status_code in [200, 201]:
            print("✅ ¡Éxito! El servidor de WASender aceptó el envío.")
            print(f"Respuesta: {response.text}")
        else:
            print(f"❌ Error {response.status_code}")
            print(f"Detalle: {response.text}")
            
    except Exception as e:
        print(f"💥 Falló la conexión: {e}")

if __name__ == "__main__":
    enviar_prueba_video()
