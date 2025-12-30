import mariadb
import requests

def diagnosticar():
    try:
        conn = mariadb.connect(user="root", password="cygnus_root", host="127.0.0.1", port=3306, database="cygnus_db")
        cur = conn.cursor()
        cur.execute("SELECT api_token FROM cuentas_config WHERE nombre_cuenta = 'Principal'")
        res = cur.fetchone()
        conn.close()
        if not res: return
        token = res[0]

        headers = {"Authorization": f"Bearer {token}"}
        
        # Estas rutas son las más probables según documentación de gateways similares
        rutas_finales = [
            "https://www.wasenderapi.com/api/blacklist",
            "https://www.wasenderapi.com/api/messages/received",
            "https://www.wasenderapi.com/api/v1/messages?type=inbound",
            "https://www.wasenderapi.com/api/v1/receive-message"
        ]

        for url in rutas_finales:
            print(f"📡 Probando ruta: {url}")
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                print(f"✅ ¡ÉXITO ENCONTRADO!")
                print(f"📦 Respuesta: {r.text[:250]}")
                return
            else:
                print(f"❌ Falló (Status {r.status_code})")

    except Exception as e:
        print(f"💥 Error: {e}")

if __name__ == "__main__":
    diagnosticar()
