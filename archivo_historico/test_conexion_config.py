import mariadb
import requests

def test_wasender_config():
    try:
        conn = mariadb.connect(user="root", password="cygnus_root", host="127.0.0.1", port=3306, database="cygnus_db")
        cur = conn.cursor()
        cur.execute("SELECT nombre_cuenta, api_token FROM cuentas_config WHERE nombre_cuenta = 'Principal'")
        res = cur.fetchone()
        
        if res:
            nombre, token = res
            # Usamos la URL que ya funciona en tu spider.py
            url_test = "https://www.wasenderapi.com/api/send-message" 
            headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
            
            # Hacemos una petición vacía solo para ver si el Token es aceptado (400 = Token OK, falta datos / 401 = Token Mal)
            response = requests.post(url_test, headers=headers, json={}, timeout=15)
            
            if response.status_code != 401:
                print(f"✅ ¡Token de cuenta '{nombre}' validado exitosamente!")
            else:
                print(f"❌ Token rechazado (401 Unauthorized).")
        conn.close()
    except Exception as e:
        print(f"💥 Error: {e}")

if __name__ == "__main__":
    test_wasender_config()
