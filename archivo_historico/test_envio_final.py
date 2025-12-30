import sys
import os
from spider_engine.spider import main as spider_send

def test_final():
    # DATOS PROPORCIONADOS POR WILMER
    NUMERO_ENVIA = "+17572876271"
    NUMERO_RECIBE = "+14077458775"
    TOKEN_API = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"
    
    MENSAJE = "🚀 Prueba de validación técnica - Wilmer\nEnviado desde el script de diagnóstico."
    URL_VIDEO = "https://files.catbox.moe/v1pnfl.mp4"

    print(f"🔍 Probando envío de {NUMERO_ENVIA} hacia {NUMERO_RECIBE}...")
    
    # Ejecutamos la función main del spider.py restaurado
    exito, respuesta = spider_send(
        numero=NUMERO_RECIBE,
        mensaje=MENSAJE,
        url_video=URL_VIDEO,
        token_dinamico=TOKEN_API
    )

    print("-" * 30)
    if exito:
        print(f"✅ ÉXITO TOTAL: La API aceptó el mensaje.")
        print(f"📡 Respuesta de Wasender: {respuesta}")
    else:
        print(f"❌ FALLO TÉCNICO: La API rechazó la petición.")
        print(f"📡 Motivo detallado: {respuesta}")
    print("-" * 30)

if __name__ == "__main__":
    test_final()
