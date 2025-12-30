import time
import random
import logging
import sys
import os

# Ajustar ruta para importar la base de datos y el spider
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db
from spider_engine.spider import main as spider_send

logging.basicConfig(level=logging.INFO, format='%(asctime)s - WORKER - %(message)s')
logger = logging.getLogger('WorkerEnvios')

def procesar_colas():
    while True:
        try:
            conn = db.get_db_connection()
            cur = conn.cursor()

            # 1. Buscar la campaña más antigua que esté PENDIENTE o EJECUTANDO
            cur.execute("""SELECT id, api_key_usada, emisor_asociado 
                           FROM campanas 
                           WHERE estado IN ('PENDIENTE', 'EJECUTANDO') 
                           ORDER BY creado_at ASC LIMIT 1""")
            campana = cur.fetchone()

            if not campana:
                conn.close()
                time.sleep(10) # No hay nada que hacer, dormir 10s
                continue

            id_camp, api_key, emisor = campana
            
            # Marcar como ejecutando si estaba pendiente
            cur.execute("UPDATE campanas SET estado='EJECUTANDO' WHERE id=%s", (id_camp,))

            # 2. Buscar el siguiente mensaje en ESPERA para esta campaña
            cur.execute("""SELECT id, numero, mensaje, url_video 
                           FROM cola_envios 
                           WHERE campana_id=%s AND estado='ESPERA' 
                           LIMIT 1""", (id_camp,))
            mensaje_fila = cur.fetchone()

            if not mensaje_fila:
                # Si no hay más mensajes, la campaña terminó
                cur.execute("UPDATE campanas SET estado='FINALIZADO' WHERE id=%s", (id_camp,))
                logger.info(f"Campaña {id_camp} finalizada.")
                conn.close()
                continue

            id_msg, numero, texto, video = mensaje_fila
            
            # 3. EJECUTAR ENVÍO REAL
            logger.info(f"Enviando a {numero} desde {emisor}...")
            exito, respuesta = spider_send(numero, texto, video, api_key)

            # 4. Actualizar estado del mensaje y contadores de la campaña
            nuevo_estado = 'ENVIADO' if exito else 'ERROR'
            cur.execute("UPDATE cola_envios SET estado=%s WHERE id=%s", (nuevo_estado, id_msg))
            
            if exito:
                cur.execute("UPDATE campanas SET procesados = procesados + 1, exitosos = exitosos + 1 WHERE id=%s", (id_camp,))
            else:
                cur.execute("UPDATE campanas SET procesados = procesados + 1, fallidos = fallidos + 1 WHERE id=%s", (id_camp,))

            conn.close()
            
            # Pausa humana aleatoria entre mensajes (6 a 12 segundos)
            time.sleep(random.randint(6, 12))

        except Exception as e:
            logger.error(f"Error en el ciclo del worker: {e}")
            time.sleep(5)

if __name__ == "__main__":
    logger.info("Motor de Segundo Plano Iniciado...")
    procesar_colas()
