import mariadb
import sys, logging, time, random, os
from spider_engine.spider import main as spider_send

# --- LOGS ---
LOG_DIR = '/app/logs_operativos'
if not os.path.exists(LOG_DIR): os.makedirs(LOG_DIR)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s',
    handlers=[logging.FileHandler(os.path.join(LOG_DIR, 'operaciones.log')), logging.StreamHandler(sys.stdout)])
logger = logging.getLogger('CygnusDB')

def get_db_connection():
    return mariadb.connect(user='root', password='cygnus_root', host='cbh_mariadb', port=3306, database='cygnus_db', autocommit=True)

# --- USUARIOS (RESTAURADOS) ---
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

# --- CUENTAS ---
def get_all_accounts_full():
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT phone_num, api_key, account_name FROM system_accounts')
    res = cur.fetchall(); conn.close()
    return [{"phone": r[0], "key": r[1], "name": r[2]} for r in res]

def get_account_info(phone_num):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT api_key, account_name FROM system_accounts WHERE phone_num=%s', (phone_num,))
    res = cur.fetchone(); conn.close()
    return res if res else (None, None)

def save_account_config(num, key, sid, name=None):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('INSERT INTO system_accounts (phone_num, api_key, session_id, account_name) VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE api_key=%s, session_id=%s, account_name=%s', (num, key, sid, name, key, sid, name))
    conn.close()

# --- CAMPAÑAS Y COLA ---
def register_campaign_to_queue(nombre, emisor, api_key, video, lista_destinatarios, dups=0, bajas=0):
    conn = get_db_connection(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO campanas (nombre, emisor_asociado, api_key_usada, total_mensajes, duplicados, bajas, estado) VALUES (%s, %s, %s, %s, %s, %s, 'PENDIENTE')", 
                   (nombre, emisor, api_key, len(lista_destinatarios), dups, bajas))
        camp_id = cur.lastrowid
        for d in lista_destinatarios:
            # Aquí se guarda el mensaje ya personalizado con Saludo + Nombre + Cierre
            cur.execute("INSERT INTO cola_envios (campana_id, sender_num, numero, nombre_contacto, mensaje, url_video, estado) VALUES (%s, %s, %s, %s, %s, %s, 'ESPERA')",
                       (camp_id, emisor, d['numero'], d.get('Nombre', 'Cliente'), d['mensaje_final'], video))
        return camp_id
    except Exception as e:
        logger.error(f"Error DB: {e}"); return None
    finally: conn.close()

def save_and_cross_data(datos):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("SELECT numero FROM blacklist"); bl = {r[0] for r in cur.fetchall()}; conn.close()
    vistos, lista_final, dups, bajas_count = set(), [], 0, 0
    for d in datos:
        num_raw = d.get('Telefono') or d.get('telefono')
        if num_raw:
            num_clean = ''.join(filter(str.isdigit, str(num_raw)))
            if len(num_clean) == 10: num_clean = '1' + num_clean
            if num_clean in bl: bajas_count += 1; continue
            if num_clean in vistos: dups += 1; continue
            vistos.add(num_clean); d['numero'] = num_clean; lista_final.append(d)
    return lista_final, dups, bajas_count
