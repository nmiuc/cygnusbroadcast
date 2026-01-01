import threading, time, random, logging, sys, os
from datetime import datetime, time as dtime

# Ajuste de rutas e importaciones
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db
from spider_engine.spider import main as spider_send

logging.basicConfig(level=logging.INFO, format='%(asctime)s - PENTAGONO - %(message)s')
logger = logging.getLogger('CygnusV38')

# --- CONFIGURACIÓN MAESTRA ---
HORA_INICIO, HORA_FIN = dtime(8, 0), dtime(21, 0)
SEMAFORO_GLOBAL = threading.Lock()
ULTIMO_DISPARO_GLOBAL = datetime.now()

def hilo_emisor(phone_num, api_key):
    global ULTIMO_DISPARO_GLOBAL
    logger.info(f"🚀 Hilo iniciado para: {phone_num}")
    
    while True:
        ahora = datetime.now()
        # 1. Ventana Temporal (8 AM - 9 PM NY)
        if not (HORA_INICIO <= ahora.time() <= HORA_FIN):
            time.sleep(600)
            continue
            
        # 2. Consultar siguiente mensaje en la cola para ESTE emisor
        msg = None
        try:
            conn = db.get_db_connection()
            cur = conn.cursor(dictionary=True)
            # Usamos sender_num que es el nombre real en cola_envios
            query = "SELECT id, campana_id, numero, mensaje, url_video FROM cola_envios WHERE estado='ESPERA' AND sender_num=%s AND numero NOT IN (SELECT numero FROM blacklist) AND numero NOT IN (SELECT numero FROM blacklist) LIMIT 1"
            cur.execute(query, (phone_num,))
            msg = cur.fetchone()
            conn.close()
        except Exception as e:
            logger.error(f"❌ Error DB en hilo {phone_num}: {e}")

        if msg:
            # --- CERROJO GLOBAL DE 2 SEGUNDOS ---
            with SEMAFORO_GLOBAL:
                lapso = (datetime.now() - ULTIMO_DISPARO_GLOBAL).total_seconds()
                if lapso < 2.0:
                    time.sleep(2.0 - lapso)
                
                logger.info(f"📤 {phone_num} -> {msg['numero']} (Disparando)")
                try:
                    # Envío vía API Wasender
                    exito, resp = spider_send(msg['numero'], msg['mensaje'], msg['url_video'], api_key)
                    nuevo_estado = 'ENVIADO' if exito else 'ERROR'
                    
                    # Actualización de estados y LOGS real (usando error_log que ya existe)
                    conn = db.get_db_connection()
                    cur = conn.cursor()
                    cur.execute("UPDATE cola_envios SET estado=%s, error_log=%s, actualizado_at=NOW() WHERE id=%s", (nuevo_estado, str(resp), msg['id']))
                    cur.execute("UPDATE campanas SET procesados = procesados + 1 WHERE id=%s", (msg['campana_id'],))
                    conn.commit()
                    conn.close()
                    
                    db.manejar_resultado_envio(phone_num, exito)
                except Exception as e:
                    logger.error(f"❌ Fallo en envío para {phone_num}: {e}")
                
                ULTIMO_DISPARO_GLOBAL = datetime.now()
            
            # 3. Delay Humano individual (50-70 segundos)
            time.sleep(random.randint(50, 70))
        else:
            time.sleep(15) # No hay mensajes, pausa corta

def iniciar_pentagono():
    # Obtener cuentas usando los nombres de columnas de system_accounts
    try:
        conn = db.get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT phone_num, api_key FROM system_accounts")
        cuentas = cur.fetchall()
        conn.close()
        
        for c in cuentas:
            if c['api_key'] and c['phone_num']:
                t = threading.Thread(target=hilo_emisor, args=(c['phone_num'], c['api_key']))
                t.daemon = True
                t.start()
                time.sleep(5) # Arranque escalonado
    except Exception as e:
        logger.error(f"❌ Error al iniciar hilos: {e}")
    
    while True: time.sleep(1)

if __name__ == "__main__":
    iniciar_pentagono()
