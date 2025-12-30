import time, random, logging, sys, os
from datetime import datetime
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db
from spider_engine.spider import main as spider_send

logging.basicConfig(level=logging.INFO, format='%(asctime)s - WORKER - %(message)s')
logger = logging.getLogger('WorkerOrquesta')

# [2025-12-30 17:15] ACTUALIZACIÓN DE SEGURIDAD - WILMER:
# 1. Delay entre IDs: 2 segundos.
# 2. Delay Humano: 50-70 segundos.
# 3. Límite de Volumen DINÁMICO: Entre 30 y 40 mensajes por hora. (NUEVO)
# 4. Pausa de Seguridad: 1 hora de enfriamiento.

def procesar_colas():
    while True:
        try:
            conn = db.get_db_connection(); cur = conn.cursor()
            cur.execute("SELECT id, emisor_asociado, api_key_usada, total_mensajes FROM campanas WHERE estado IN ('PENDIENTE', 'EJECUTANDO')")
            campanas_activas = cur.fetchall()
            
            if not campanas_activas:
                conn.close(); time.sleep(10); continue

            mensajes_enviados_en_esta_ronda = 0

            for id_camp, emisor, api_key, total in campanas_activas:
                # REGLA 3: Verificar límite ALEATORIO (30-40)
                en_limite, cupo_hoy = db.check_emisor_limit(emisor)
                if en_limite:
                    logger.info(f"Emisor {emisor} alcanzó su límite dinámico de {cupo_hoy} msg. Pausa de 1h.")
                    continue

                if mensajes_enviados_en_esta_ronda > 0:
                    time.sleep(2)

                cur.execute("SELECT id, numero, mensaje, url_video FROM cola_envios WHERE campana_id=%s AND estado='ESPERA' LIMIT 1", (id_camp,))
                msg_fila = cur.fetchone()

                if msg_fila:
                    cur.execute("UPDATE campanas SET estado='EJECUTANDO' WHERE id=%s", (id_camp,))
                    id_msg, numero, texto, video = msg_fila
                    exito, resp = spider_send(numero, texto, video, api_key)
                    
                    cur.execute("UPDATE cola_envios SET estado=%s, actualizado_at=NOW() WHERE id=%s", ('ENVIADO' if exito else 'ERROR', id_msg))
                    field = "exitosos" if exito else "fallidos"
                    cur.execute(f"UPDATE campanas SET procesados = procesados + 1, {field} = {field} + 1 WHERE id=%s", (id_camp,))
                    conn.commit()
                    
                    mensajes_enviados_en_esta_ronda += 1
                else:
                    cur.execute("UPDATE campanas SET estado='FINALIZADO' WHERE id=%s", (id_camp,))
                    conn.commit()

            conn.close()

            if mensajes_enviados_en_esta_ronda > 0:
                delay_humano = random.randint(50, 70) if total > 5 else 7
                logger.info(f"Ronda terminada. Pausa de {delay_humano}s...")
                time.sleep(delay_humano)
            else:
                time.sleep(10)

        except Exception as e:
            logger.error(f"Error: {e}"); time.sleep(10)

if __name__ == "__main__":
    procesar_colas()
