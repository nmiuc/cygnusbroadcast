import mariadb
import requests

def probar_metodo():
    try:
        conn = mariadb.connect(user="root", password="cygnus_root", host="127.0.0.1", port=3306, database="cygnus_db")
        cur = conn.cursor()
        cur.execute("SELECT api_token FROM cuentas_config WHERE nombre_cuenta = 'Principal'")
        res = cur.fetchone()
        conn.close()
        if not res: return
        token = res[0]

        url = "https://www.wasenderapi.com/api/messages/received"
        
        # Prueba A: POST con Header
        print(f"📡 Probando POST en: {url}")
        r_post = requests.post(url, headers={"Authorization": f"Bearer {token}"}, timeout=10)
        print(f"   Resultado POST: {r_post.status_code}")
        if r_post.status_code == 200:
            print(f"   📦 Datos: {r_post.text[:200]}")

        # Prueba B: GET con Token en URL (como sugería tu código antiguo)
        print(f"📡 Probando GET con parámetro token...")
        r_get_param = requests.get(url, params={"token": token}, timeout=10)
        print(f"   Resultado GET con Param: {r_get_param.status_code}")
        if r_get_param.status_code == 200:
            print(f"   📦 Datos: {r_get_param.text[:200]}")

    except Exception as e:
        print(f"💥 Error: {e}")

if __name__ == "__main__":
    probar_metodo()
