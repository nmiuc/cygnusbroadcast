import mariadb
import requests
import json

def probar_lectura_api():
    print("📡 Iniciando prueba de lectura de mensajes...")
    
    try:
        # 1. Obtener el Token de la DB
        conn = mariadb.connect(user="root", password="cygnus_root", host="127.0.0.1", port=3306, database="cygnus_db")
        cur = conn.cursor()
        cur.execute("SELECT api_token FROM cuentas_config WHERE nombre_cuenta = 'Principal'")
        res = cur.fetchone()
        conn.close()

        if not res:
            print("❌ No se encontró el token en la base de datos.")
            return
        
        token = res[0]
        # Endpoint para obtener mensajes recibidos (Ajustado según auditoría de negrear_final.py)
        url_mensajes = "https://www.wasenderapi.com/api/v1/get-messages" 
        headers = {"Authorization": f"Bearer {token}"}
        
        print("📥 Solicitando mensajes a WASender...")
        response = requests.get(url_mensajes, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            # Intentamos extraer la lista de mensajes (usualmente en 'data' o directamente la lista)
            mensajes = data if isinstance(data, list) else data.get('data', [])
            
            if not mensajes:
                print("info: No se han recibido mensajes recientemente.")
            else:
                print(f"✅ Se encontraron {len(mensajes)} mensajes nuevos:\n")
                for msg in mensajes:
                    # Extraemos remitente y texto (ajustar según respuesta real de la API)
                    remitente = msg.get('from', 'Desconocido')
                    texto = msg.get('body', msg.get('text', 'Sin contenido'))
                    print(f"👤 De: {remitente} | 💬 Dice: {texto}")
                    
                    # Verificación de lógica de baja
                    if "DETENER" in texto.upper():
                        print(f"   ⚠️  ¡ALERTA DE BAJA DETECTADA para el número {remitente}!")
        else:
            print(f"❌ Error API ({response.status_code}): {response.text}")

    except Exception as e:
        print(f"💥 Error técnico: {e}")

if __name__ == "__main__":
    probar_lectura_api()
