import mariadb
import sys
import logging
import time
import random
import os
from spider_engine.spider import main as spider_send

# --- LOGS OPERATIVOS ---
LOG_DIR = '/app/logs_operativos'
if not os.path.exists(LOG_DIR): os.makedirs(LOG_DIR)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[logging.FileHandler(os.path.join(LOG_DIR, 'operaciones.log')), logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger('CygnusDB')

def get_db_connection():
    return mariadb.connect(user='root', password='cygnus_root', host='cbh_mariadb', port=3306, database='cygnus_db', autocommit=True)

# --- USUARIOS Y AUTENTICACIÓN ---
def login_user(u, p):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT usuario, rol, oficina FROM usuarios WHERE usuario=%s AND password=%s', (u, p))
    res = cur.fetchone(); conn.close(); return res

def get_all_users():
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT usuario, nombre, rol, oficina FROM usuarios'); res = cur.fetchall()
    conn.close(); return res

def save_user(u, p, n, r, o):
    conn = get_db_connection(); cur = conn.cursor()
    if p == '':
        cur.execute('UPDATE usuarios SET nombre=%s, rol=%s, oficina=%s WHERE usuario=%s', (n, r, o, u))
    else:
        cur.execute('INSERT INTO usuarios (usuario, password, nombre, rol, oficina) VALUES (%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE password=%s, nombre=%s, rol=%s, oficina=%s', (u, p, n, r, o, p, n, r, o))
    conn.close(); return True

def delete_user(u):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('DELETE FROM usuarios WHERE usuario=%s', (u,)); conn.close(); return True

# --- GESTIÓN DE CUENTAS (Atado a system_accounts) ---
def get_all_accounts():
    try:
        conn = get_db_connection(); cur = conn.cursor()
        cur.execute('SELECT phone_num FROM system_accounts')
        res = cur.fetchall(); conn.close()
        return [r[0] for r in res] if res else []
    except: return []

def get_account_key(phone_num):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT api_key FROM system_accounts WHERE phone_num=%s', (phone_num,))
    res = cur.fetchone(); conn.close()
    return res[0] if res else None

def save_account_config(num, key, sid):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('INSERT INTO system_accounts (phone_num, api_key, session_id) VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE api_key=%s, session_id=%s', (num, key, sid, key, sid))
    conn.close()

# --- NUEVA LÓGICA DE CAMPAÑAS (Segundo Plano ready) ---
def register_campaign_to_queue(nombre, emisor, api_key, video, mensaje, lista_destinatarios):
    conn = get_db_connection(); cur = conn.cursor()
    try:
        # 1. Crear la campaña con estado PENDIENTE y la Key amarrada
        cur.execute('''INSERT INTO campanas 
            (nombre, emisor_asociado, api_key_usada, total_mensajes, estado) 
            VALUES (%s, %s, %s, %s, 'PENDIENTE')''', 
            (nombre, emisor, api_key, len(lista_destinatarios)))
        campana_id = cur.lastrowid

        # 2. Insertar destinatarios en la cola
        for d in lista_destinatarios:
            num = d.get('numero')
            nombre_c = d.get('Nombre', 'Cliente')
            cur.execute('''INSERT INTO cola_envios 
                (campana_id, sender_num, numero, nombre_contacto, mensaje, url_video, estado) 
                VALUES (%s, %s, %s, %s, %s, %s, 'ESPERA')''',
                (campana_id, emisor, num, nombre_c, mensaje, video))
        
        return campana_id
    except Exception as e:
        logger.error(f"Error registrando campaña: {e}")
        return None
    finally:
        conn.close()

def save_and_cross_data(campana, datos):
    vistos = set(); lista_final = []
    for d in datos:
        num_raw = d.get('Telefono') or d.get('telefono')
        if num_raw:
            num_clean = ''.join(filter(str.isdigit, str(num_raw)))
            if len(num_clean) == 10: num_clean = '1' + num_clean
            if num_clean not in vistos:
                vistos.add(num_clean)
                d['numero'] = num_clean
                lista_final.append(d)
    return lista_final, len(datos), 0

def delete_from_blacklist(nums):
    conn = get_db_connection(); cur = conn.cursor()
    for n in nums: cur.execute('DELETE FROM blacklist WHERE numero=%s', (n,))
    conn.close(); return True
