import mariadb
import requests

def investigar():
    try:
        conn = mariadb.connect(user="root", password="cygnus_root", host="127.0.0.1", port=3306, database="cygnus_db")
        cur = conn.cursor()
        cur.execute("SELECT api_token FROM cuentas_config WHERE nombre_cuenta = 'Principal'")
        res = cur.fetchone()
        conn.close()
        if not res: return
        token = res[0]

        # Estructuras de endpoints reportadas en integraciones similares
        pruebas = [
            {"url": "https://www.wasenderapi.com/api/v1/messages/inbound", "auth": "header"},
            {"url": "https://www.wasenderapi.com/api/v1/get_bajas", "auth": "params"},
            {"url": "https://wasenderapi.com/api/v1/chats", "auth": "header"},
            {"url": "https://www.wasenderapi.com/api/v1/get-messages", "auth": "params"}
        ]

        for p in pruebas:
            print(f"📡 Investigando: {p['url']} (Auth: {p['auth']})")
            try:
                if p['auth'] == "header":
                    r = requests.get(p['url'], headers={"Authorization": f"Bearer {token}"}, timeout=10)
                else:
                    r = requests.get(p['url'], params={"token": token}, timeout=10)
                
                if r.status_code == 200:
                    print(f"✅ ¡RESPUESTA EXITOSA!")
                    print(f"📦 Datos: {r.text[:200]}")
                    break
                else:
                    print(f"❌ Status {r.status_code}")
            except Exception as e:
                print(f"⚠️ Error de conexión en esta ruta.")

    except Exception as e:
        print(f"💥 Error técnico: {e}")

if __name__ == "__main__":
    investigar()
