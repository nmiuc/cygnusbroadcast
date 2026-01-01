import time, random, logging, sys, os
from datetime import datetime
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db
from spider_engine.spider import main as spider_send

logging.basicConfig(level=logging.INFO, format='%(asctime)s - WORKER - %(message)s')
logger = logging.getLogger('WorkerOrquesta')

def procesar_colas():
    while True:
        try:
            conn = db.get_db_connection(); cur = conn.cursor()
            cur.execute("SELECT id, emisor_asociado, api_key_usada, total_mensajes FROM campanas WHERE estado IN ('PENDIENTE', 'EJECUTANDO')")
            campanas_activas = cur.fetchall()
            
            if not campanas_activas:
                conn.close(); time.sleep(10); continue

            for id_camp, emisor, api_key, total in campanas_activas:
                # 1. Verificar límites (Protección contra el error unpack)
                res_limit = db.check_emisor_limit(emisor)
                if isinstance(res_limit, tuple):
                    en_limite, cupo_hoy = res_limit
                    if en_limite:
                        logger.info(f"Emisor {emisor} al límite. Pausa 1h.")
                        continue

                # 2. Obtener el siguiente mensaje
                cur.execute("SELECT id, numero, mensaje, url_video FROM cola_envios WHERE campana_id=%s AND estado='ESPERA' LIMIT 1", (id_camp,))
                msg_fila = cur.fetchone()

                if msg_fila:
                    id_msg, numero, texto, video = msg_fila
                    
                    # --- FILTRO DE BLACKLIST (REQUERIMIENTO WILMER) ---
                    cur.execute("SELECT id FROM blacklist WHERE numero = %s", (numero,))
                    if cur.fetchone():
                        logger.info(f"Número {numero} en BLACKLIST. Saltando envío.")
                        cur.execute("UPDATE cola_envios SET estado='BLOQUEADO', actualizado_at=NOW() WHERE id=%s", (id_msg,))
                        conn.commit()
                        continue
                    # --------------------------------------------------

                    cur.execute("UPDATE campanas SET estado='EJECUTANDO' WHERE id=%s", (id_camp,))
                    exito, resp = spider_send(numero, texto, video, api_key)
                    
                    cur.execute("UPDATE cola_envios SET estado=%s, actualizado_at=NOW() WHERE id=%s", ('ENVIADO' if exito else 'ERROR', id_msg))
                    field = "exitosos" if exito else "fallidos"
                    cur.execute(f"UPDATE campanas SET procesados = procesados + 1, {field} = {field} + 1 WHERE id=%s", (id_camp,))
                    conn.commit()
                    logger.info(f"Mensaje enviado a {numero}")
                    time.sleep(random.randint(50, 70) if total > 5 else 2)
                else:
                    cur.execute("UPDATE campanas SET estado='FINALIZADO' WHERE id=%s", (id_camp,))
                    conn.commit()

            conn.close()
        except Exception as e:
            logger.error(f"Error: {e}"); time.sleep(10)

if __name__ == "__main__":
    procesar_colas()
