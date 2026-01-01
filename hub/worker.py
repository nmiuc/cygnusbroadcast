import time, random, logging, sys, os
from datetime import datetime, time as dtime
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db
from spider_engine.spider import main as spider_send

logging.basicConfig(level=logging.INFO, format='%(asctime)s - WORKER - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger('CygnusWorker')

HORA_INICIO, HORA_FIN = dtime(8, 0), dtime(21, 0)

def procesar_colas():
    logger.info("🚀 Motor Cygnus V3.7 (Blindado) Iniciado...")
    while True:
        h_actual = datetime.now().time()
        if not (HORA_INICIO <= h_actual <= HORA_FIN):
            logger.info(f"🌙 Modo Nocturno activo ({h_actual}). Durmiendo 30 min.")
            time.sleep(1800); continue

        conn = None
        try:
            conn = db.get_db_connection(); cur = conn.cursor(dictionary=True)
            cur.execute("SELECT id, emisor_asociado, api_key_usada FROM campanas WHERE estado IN ('PENDIENTE', 'EJECUTANDO')")
            campanas = cur.fetchall()
            
            for camp in campanas:
                em = camp['emisor_asociado']
                
                if db.esta_pausado(em):
                    logger.warning(f"⏸️ Emisor {em} pausado temporalmente. Saltando.")
                    continue

                res_lim = db.check_emisor_limit(em)
                # Manejo robusto de la tupla (Auditado)
                en_limite, c_h, c_d = res_lim if len(res_lim) == 3 else (res_lim[0], res_lim[1], 0)
                
                if en_limite:
                    logger.warning(f"⚠️ Límites {em}: Hora {c_h}/40 | Día {c_d}/800. Pausa.")
                    continue

                cur.execute("SELECT id, numero, mensaje, url_video FROM cola_envios WHERE campana_id=%s AND estado IN ('ESPERA', 'PENDIENTE') LIMIT 1", (camp['id'],))
                msg = cur.fetchone()
                
                if msg:
                    num_clean = "".join(filter(str.isdigit, str(msg['numero'])))
                    if len(num_clean) < 10:
                        cur.execute("UPDATE cola_envios SET estado='ERROR_FORMATO' WHERE id=%s", (msg['id'],))
                        conn.commit(); continue

                    cur.execute("UPDATE cola_envios SET estado='ENVIANDO' WHERE id=%s", (msg['id'],)); conn.commit()
                    
                    try:
                        exito, resp = spider_send(msg['numero'], msg['mensaje'], msg['url_video'], camp['api_key_usada'])
                        st = 'ENVIADO' if exito else 'ERROR'
                        db.manejar_resultado_envio(em, exito)
                    except Exception as e:
                        logger.error(f"❌ Error API: {e}")
                        st = 'ERROR'; db.manejar_resultado_envio(em, False)

                    cur.execute("UPDATE cola_envios SET estado=%s, actualizado_at=NOW() WHERE id=%s", (st, msg['id']))
                    f = "exitosos" if st == 'ENVIADO' else "fallidos"
                    cur.execute(f"UPDATE campanas SET procesados = procesados + 1, {f} = {f} + 1, estado='EJECUTANDO' WHERE id=%s", (camp['id'],))
                    conn.commit()
                    logger.info(f"📤 {msg['numero']}: {st}")
                    time.sleep(random.randint(25, 45))
                else:
                    cur.execute("UPDATE campanas SET estado='FINALIZADO' WHERE id=%s", (camp['id'],)); conn.commit()
        except Exception as e:
            logger.error(f"🛑 Error: {e}"); time.sleep(10)
        finally:
            if conn: conn.close()

if __name__ == "__main__":
    procesar_colas()
