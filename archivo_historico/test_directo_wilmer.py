import sys
import os

# Asegurar que Python encuentre tu spider
sys.path.append('/home/nmiuc/ssll/cbh')
from spider_engine import spider

def enviar_a_wilmer():
    # --- DATOS DE TU PRUEBA ---
    mi_numero = "14077458775" 
    mensaje = "¡Hola Wilmer! Soy Lucy. Si recibes esto, el sistema Cygnus ya está enviando mensajes correctamente."
    video = "https://files.catbox.moe/v1pnfl.mp4"
    
    # Estos deben ser tus datos reales de Wasender
    token = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"
    session = "sid_17572876271" # Asegúrate de que esta sesión esté 'Connected' en tu panel
    
    print(f"🚀 Disparando mensaje de prueba a tu número: {mi_numero}...")
    
    try:
        exito, respuesta = spider.main(mi_numero, mensaje, video, token, session)
        
        if exito:
            print(f"✅ ¡ENVIADO CON ÉXITO!")
            print(f"📱 Revisa tu WhatsApp en unos segundos.")
            print(f"Respuesta API: {respuesta}")
        else:
            print(f"❌ LA API RECHAZÓ EL ENVÍO.")
            print(f"Motivo: {respuesta}")
            
    except Exception as e:
        print(f"💥 ERROR DE CÓDIGO: {e}")

if __name__ == "__main__":
    enviar_a_wilmer()
