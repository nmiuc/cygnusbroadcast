import mariadb, sys, os
from datetime import datetime

def get_db_connection():
    return mariadb.connect(user='root', password='cygnus_root', host='cbh_mariadb', port=3306, database='cygnus_db', autocommit=True)

# --- LÓGICA DE AUDITORÍA Y LÍMITES (V3.7) ---
def check_emisor_limit(emisor):
    conn = get_db_connection()
    if not conn: return (True, 0, 0)
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM cola_envios WHERE sender_num=%s AND estado='ENVIADO' AND actualizado_at > NOW() - INTERVAL 1 HOUR", (emisor,))
        c_h = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM cola_envios WHERE sender_num=%s AND estado='ENVIADO' AND DATE(actualizado_at) = CURDATE()", (emisor,))
        c_d = cur.fetchone()[0]
        return (c_h >= 40 or c_d >= 800, c_h, c_d)
    except: return (True, 0, 0)
    finally: conn.close()

def manejar_resultado_envio(emisor, exito):
    conn = get_db_connection(); cur = conn.cursor()
    try:
        if exito:
            cur.execute("UPDATE motor_status SET errores_consecutivos = 0, pausado_hasta = NULL WHERE sender_num = %s", (emisor,))
        else:
            cur.execute("INSERT INTO motor_status (sender_num, errores_consecutivos) VALUES (%s, 1) ON DUPLICATE KEY UPDATE errores_consecutivos = errores_consecutivos + 1", (emisor,))
            cur.execute("SELECT errores_consecutivos FROM motor_status WHERE sender_num=%s", (emisor,))
            err = cur.fetchone()
            if err and err[0] >= 5:
                cur.execute("UPDATE motor_status SET pausado_hasta = DATE_ADD(NOW(), INTERVAL 30 MINUTE) WHERE sender_num=%s", (emisor,))
        conn.commit()
    finally: conn.close()

def esta_pausado(emisor):
    conn = get_db_connection(); cur = conn.cursor()
    try:
        cur.execute("SELECT pausado_hasta FROM motor_status WHERE sender_num = %s AND pausado_hasta > NOW()", (emisor,))
        return cur.fetchone() is not None
    finally: conn.close()

# --- FUNCIONES PARA LA UI (main.py) ---
def login_user(u, p):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT usuario, rol, oficina FROM usuarios WHERE usuario=%s AND password=%s', (u, p))
    res = cur.fetchone(); conn.close(); return res

def get_all_accounts_full():
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT phone_num, api_key, account_name, oficina FROM system_accounts')
    res = cur.fetchall(); conn.close()
    return [{"phone": r[0], "key": r[1], "name": r[2], "oficina": r[3]} for r in res]

def get_account_info(phone_num):
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute('SELECT api_key, account_name FROM system_accounts WHERE phone_num=%s', (phone_num,))
    res = cur.fetchone(); conn.close()
    return res if res else (None, None)

def register_campaign_to_queue(nombre, emisor, api_key, video, lista_destinatarios, dups=0, bajas=0):
    conn = get_db_connection(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO campanas (nombre, emisor_asociado, api_key_usada, total_mensajes, duplicados, bajas, estado) VALUES (%s, %s, %s, %s, %s, %s, 'PENDIENTE')", (nombre, emisor, api_key, len(lista_destinatarios), dups, bajas))
        camp_id = cur.lastrowid
        for d in lista_destinatarios:
            cur.execute("INSERT INTO cola_envios (campana_id, sender_num, numero, nombre_contacto, mensaje, url_video, estado) VALUES (%s, %s, %s, %s, %s, %s, 'ESPERA')", (camp_id, emisor, d['numero'], d.get('Nombre', 'Cliente'), d['mensaje_final'], video))
        conn.commit()
        conn.commit()
        conn.commit()
        return camp_id
    except Exception as e: print(f"❌ DB_ERROR: {e}", flush=True); return None
    finally: conn.close()

def save_and_cross_data(nombre_camp, datos):
    print(f"📥 DB_RECV: Procesando {len(datos)} registros...", flush=True)
    conn = get_db_connection(); cur = conn.cursor()
    for r in datos:
        print(f"🎯 DB_MATCH: Procesando -> {r}", flush=True)
    cur.execute("SELECT numero FROM blacklist"); bl = {r[0] for r in cur.fetchall()}; conn.close()
    vistos, lista_final, dups, bajas_count = set(), [], 0, 0
    for d in datos:
        num_raw = d.get('Telefono') or d.get('telefono') or d.get('Number')
        if num_raw:
            num_clean = ''.join(filter(str.isdigit, str(num_raw)))
            if len(num_clean) == 10: num_clean = '1' + num_clean
            if num_clean in bl: bajas_count += 1; continue
            if num_clean in vistos: dups += 1; continue
            vistos.add(num_clean); d['numero'] = num_clean; lista_final.append(d)
    return lista_final, dups, bajas_count

def get_all_users():
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('SELECT usuario, rol, oficina, id FROM usuarios')
            res = cursor.fetchall()
            return res
        finally:
            conn.close()
    return []
