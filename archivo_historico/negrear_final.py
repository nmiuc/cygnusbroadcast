import requests
import mysql.connector

TOKEN = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"
# Probamos el endpoint estándar de blacklist para esta API
URL_BAJAS = "https://www.wasenderapi.com/api/blacklist"

def negrear():
    print(f"🚀 Iniciando acción NEGREADAR en CygnusBroadcast...")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    try:
        r = requests.get(URL_BAJAS, headers=headers, timeout=15)
        print(f"📡 Estado API: {r.status_code}")
        
        if r.status_code == 200:
            data = r.json()
            # La API suele devolver una lista de objetos o números
            numeros = data if isinstance(data, list) else data.get('data', [])
            
            if not numeros:
                print("⚠️ No hay números nuevos para negrear.")
                return

            print(f"✅ Se encontraron {len(numeros)} números.")
            
            # Conexión a DB
            conn = mysql.connector.connect(
                host="cbh_mariadb",
                user="root",
                password="cygnus_root",
                database="cygnus_db"
            )
            cur = conn.cursor()
            
            for item in numeros:
                # Extraemos el número (dependiendo de si viene como string o dict)
                num = item.get('phone') if isinstance(item, dict) else str(item)
                cur.execute("INSERT IGNORE INTO blacklist (numero) VALUES (%s)", (num,))
            
            conn.commit()
            print(f"✨ ¡Proceso completado! Base de datos actualizada.")
            cur.close()
            conn.close()
        else:
            print(f"❌ Error API: {r.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    negrear()
