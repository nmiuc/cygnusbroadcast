import mysql.connector
import time
import sys
import os

# Añadimos la ruta para poder importar spider_engine
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from spider_engine import spider

def get_db_connection():
    return mysql.connector.connect(
        host='10.1.1.11', 
        user='root', 
        password='cygnus_root', 
        database='cygnus_db',
        connect_timeout=5
    )

def procesar():
    print("🚀 Motor de Envío Real + Filtro Blacklist Iniciado...")
    while True:
        try:
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)
            
            # Traemos el token de la campaña junto con el mensaje
            query = """
                SELECT c.id, c.numero, c.mensaje, c.url_video, cam.api_key_usada 
                FROM cola_envios c
                JOIN campanas cam ON c.campana_id = cam.id
                WHERE c.estado IN ('PENDIENTE', 'ESPERA') 
                LIMIT 5
            """
            cur.execute(query)
            pendientes = cur.fetchall()
            
            for msg in pendientes:
                num = str(msg['numero'])
                suffix = num[-10:]
                token = msg['api_key_usada']
                
                print(f"🧐 Procesando ID {msg['id']}: {num}")
                
                # 1. FILTRO BLACKLIST (Tu seguridad, Wilmer)
                cur.execute("SELECT id FROM blacklist WHERE numero LIKE %s", (f"%{suffix}",))
                if cur.fetchone():
                    print(f"🚫 BLOQUEADO: {num} (En Blacklist)")
                    cur.execute("UPDATE cola_envios SET estado = 'BLOQUEADO' WHERE id = %s", (msg['id'],))
                else:
                    # 2. ENVÍO REAL (Llamada al motor spider)
                    print(f"📡 Disparando mensaje a API para: {num}...")
                    exito, respuesta = spider.main(num, msg['mensaje'], msg['url_video'], token)
                    
                    if exito:
                        print(f"✅ ENVIADO EXITOSAMENTE a {num}")
                        cur.execute("UPDATE cola_envios SET estado = 'ENVIADO' WHERE id = %s", (msg['id'],))
                    else:
                        print(f"❌ FALLO DE API: {respuesta}")
                        cur.execute("UPDATE cola_envios SET estado = 'ERROR' WHERE id = %s", (msg['id'],))
                
                conn.commit()
            
            cur.close(); conn.close()
        except Exception as e:
            print(f"❌ Error crítico en Worker: {e}")
        
        time.sleep(3)

if __name__ == "__main__":
    procesar()
