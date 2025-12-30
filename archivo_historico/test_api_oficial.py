import mariadb
import requests

def probar_api_oficial():
    try:
        # 1. Obtener Token
        conn = mariadb.connect(user="root", password="cygnus_root", host="127.0.0.1", port=3306, database="cygnus_db")
        cur = conn.cursor()
        cur.execute("SELECT api_token FROM cuentas_config WHERE nombre_cuenta = 'Principal'")
        token = cur.fetchone()[0]
        conn.close()

        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

        # 2. PASO CLAVE: Obtener el ID de la Sesión
        print("🔍 Buscando sesiones activas...")
        r_sessions = requests.get("https://wasenderapi.com/api/whatsapp-sessions", headers=headers)
        
        if r_sessions.status_code == 200:
            sesiones = r_sessions.json()
            if not sesiones:
                print("❌ No hay sesiones vinculadas en este Token.")
                return
            
            # Usamos el ID de la primera sesión encontrada
            session_id = sesiones[0]['id'] 
            print(f"✅ Sesión encontrada ID: {session_id}")

            # 3. Intentar leer logs de mensajes recibidos
            url_logs = f"https://wasenderapi.com/api/whatsapp-sessions/{session_id}/message-logs"
            print(f"📥 Leyendo logs en: {url_logs}")
            r_logs = requests.get(url_logs, headers=headers)
            
            if r_logs.status_code == 200:
                print("✅ ¡LOGS RECUPERADOS!")
                print(r_logs.text[:500]) # Ver los primeros mensajes
            else:
                print(f"❌ Error al leer logs: {r_logs.status_code}")
        else:
            print(f"❌ Error al buscar sesiones: {r_sessions.status_code}")

    except Exception as e:
        print(f"💥 Error: {e}")

if __name__ == "__main__":
    probar_api_oficial()
