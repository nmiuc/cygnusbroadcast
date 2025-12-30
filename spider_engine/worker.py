import time, random, logging, sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db
from spider_engine.spider import main as spider_send

logging.basicConfig(level=logging.INFO, format='%(asctime)s - WORKER - %(message)s')
logger = logging.getLogger('WorkerEnvios')

def procesar_colas():
    while True:
        try:
            conn = db.get_db_connection(); cur = conn.cursor()
            cur.execute("SELECT id, api_key_usada, total_mensajes FROM campanas WHERE estado IN ('PENDIENTE', 'EJECUTANDO') ORDER BY creado_at ASC LIMIT 1")
            campana = cur.fetchone()
            if not campana:
                conn.close(); time.sleep(10); continue
            
            id_camp, api_key, total = campana
            cur.execute("UPDATE campanas SET estado='EJECUTANDO' WHERE id=%s", (id_camp,))
            # Traemos el mensaje (que ahora viene ya personalizado desde el Hub)
            cur.execute("SELECT id, numero, mensaje, url_video FROM cola_envios WHERE campana_id=%s AND estado='ESPERA' LIMIT 1", (id_camp,))
            msg_fila = cur.fetchone()

            if not msg_fila:
                cur.execute("UPDATE campanas SET estado='FINALIZADO' WHERE id=%s", (id_camp,))
                conn.close(); continue

            id_msg, numero, texto, video = msg_fila
            exito, resp = spider_send(numero, texto, video, api_key)
            
            cur.execute("UPDATE cola_envios SET estado=%s WHERE id=%s", ('ENVIADO' if exito else 'ERROR', id_msg))
            field = "exitosos" if exito else "fallidos"
            cur.execute(f"UPDATE campanas SET procesados = procesados + 1, {field} = {field} + 1 WHERE id=%s", (id_camp,))
            conn.close()

            delay = 7 if total <= 5 else random.randint(15, 30)
            time.sleep(delay)
        except Exception as e:
            logger.error(f"Error: {e}"); time.sleep(5)

if __name__ == "__main__":
    procesar_colas()
