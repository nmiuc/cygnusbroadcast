import mariadb
import sys
import logging
import time
import random
import os
from spider_engine.spider import main as spider_send

# --- LOGS OPERATIVOS WILMER ---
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

# --- FUNCIONES DE AUTENTICACIÓN Y USUARIOS (RESTAURADAS) ---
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
    if p == '': # Mantiene password actual si viene vacío
        cur.execute('UPDATE usuarios SET nombre=%s, rol=%s, oficina=%s WHERE usuario=%s', (n, r, o, u))
    else:
        cur.execute('INSERT INTO usuarios (usuario, password, nombre, rol, oficina) VALUES (%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE password=%s, nombre=%s, rol=%s, oficina=%s', (u, p, n, r, o, p, n, r, o))
    conn.close(); return True

def delete_user(u):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('DELETE FROM usuarios WHERE usuario=%s', (u,)); conn.close(); return True

# --- GESTIÓN DE CUENTAS ---
def get_all_accounts():
    try:
        conn = get_db_connection(); cur = conn.cursor()
        cur.execute('SELECT phone_num FROM system_accounts')
        res = cur.fetchall(); conn.close()
        return [r[0] for r in res] if res else []
    except: return []

def save_account_config(num, key, sid):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('INSERT INTO system_accounts (phone_num, api_key, session_id) VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE api_key=%s, session_id=%s', (num, key, sid, key, sid))
    conn.close()

# --- LÓGICA DE ENVÍO UNIFICADO (TRADUCTOR + DIRECTO) ---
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

def execute_real_send(campana, lista, video, mensaje, placeholder, sender):
    conn = get_db_connection(); cur = conn.cursor()
    # Limpieza de registros en espera para evitar colisiones
    cur.execute("DELETE FROM cola_envios WHERE estado='ESPERA'")
    
    cur.execute('SELECT api_key FROM system_accounts WHERE phone_num=%s', (sender,))
    res_t = cur.fetchone(); token = res_t[0] if res_t else None
    
    if not token:
        placeholder.error(f'❌ Sin API Key para {sender}'); conn.close(); return

    enviados = 0
    total = len(lista)
    for item in lista:
        target = item.get('numero')
        espera = random.randint(6, 10)
        placeholder.info(f'⏳ Pausa: {espera}s antes de enviar a {target}...')
        time.sleep(espera)
        
        exito, resp = spider_send(target, mensaje, video, token)
        estado_final = 'ENVIADO' if exito else 'ERROR'
        cur.execute('INSERT INTO cola_envios (numero, mensaje, url_video, estado, sender_num) VALUES (%s,%s,%s,%s,%s)', 
                   (target, mensaje, video, estado_final, sender))
        
        if exito:
            enviados += 1
            placeholder.success(f'✅ Enviado [{enviados}/{total}] a {target}')
        else:
            placeholder.error(f'❌ Fallo en {target}')
    
    placeholder.balloons()
    placeholder.success(f'🏆 Finalizado: {enviados} enviados con éxito.')
    conn.close()

def delete_from_blacklist(nums):
    conn = get_db_connection(); cur = conn.cursor()
    for n in nums: cur.execute('DELETE FROM blacklist WHERE numero=%s', (n,))
    conn.close(); return True
