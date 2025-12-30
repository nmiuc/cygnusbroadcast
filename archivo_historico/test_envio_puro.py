import sys
import os

# Añadimos la ruta para encontrar el spider
sys.path.append('/home/nmiuc/ssll/cbh')
from spider_engine import spider

def prueba_minima():
    # --- CONFIGURACIÓN DE PRUEBA ---
    # Coloca aquí tus datos reales para la prueba
    numero_destino = "17572876271" 
    mensaje = "Prueba de conexión Cygnus"
    video = "https://files.catbox.moe/v1pnfl.mp4"
    
    # Estos datos deben ser EXACTOS a los de tu panel de Wasender
    token = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"
    session = "sid_17572876271" # O el ID que tengas activo
    
    print(f"🚀 Intentando envío a {numero_destino}...")
    
    try:
        exito, respuesta = spider.main(numero_destino, mensaje, video, token, session)
        
        if exito:
            print(f"✅ ¡FUNCIONA! La API aceptó el mensaje.\nRespuesta: {respuesta}")
        else:
            print(f"❌ FALLÓ: La API rechazó el envío.\nMotivo: {respuesta}")
            
    except Exception as e:
        print(f"💥 ERROR CRÍTICO: No se pudo ni siquiera conectar con la función.\nDetalle: {e}")

if __name__ == "__main__":
    prueba_minima()
