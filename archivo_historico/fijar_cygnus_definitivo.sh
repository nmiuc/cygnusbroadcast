#!/bin/bash
# Ruta del archivo
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Backup de seguridad (Protocolo Wilmer)
cp "$DB_FILE" "${DB_FILE}.bak_final"
echo "✅ Backup creado: database.py.bak_final"

# 2. Reconstrucción total con sincronización de 5 parámetros
cat << 'INNER_EOF' > "$DB_FILE"
import mariadb
import time
import sys
import os
import importlib.util
import random

def get_db_connection():
    try:
        # Se usa 127.0.0.1 por el network_mode: host del docker-compose
        return mariadb.connect(
            user="root", 
            password="cygnus_root", 
            host="127.0.0.1", 
            port=3306, 
            database="cygnus_db"
        )
    except:
        return None

def login_user(u, p):
    if u == "admin" and p == "cygnus2025": return ("Wilmer",)
    return None

def get_account_config(phone_num):
    conn = get_db_connection()
    if not conn: return {}
    cur = conn.cursor()
    config = {}
    try:
        cur.execute("CREATE TABLE IF NOT EXISTS system_accounts (phone_num VARCHAR(20) PRIMARY KEY, api_key TEXT, session_id TEXT)")
        cur.execute("SELECT api_key, session_id FROM system_accounts WHERE phone_num = %s", (phone_num,))
        row = cur.fetchone()
        if row: config = {'api_key': row[0], 'session_id': row[1]}
    except: pass
    finally:
        if conn: conn.close()
    return config

def get_all_accounts():
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    try:
        cur.execute("SELECT phone_num FROM system_accounts")
        return [row[0] for row in cur.fetchall()]
    except: return []
    finally:
        if conn: conn.close()

def save_account_config(phone_num, api_key, session_id):
    conn = get_db_connection()
    if not conn: return False
    # Generación automática de sid si viene vacío
    if not session_id or not str(session_id).strip():
        limpio = "".join(filter(str.isdigit, str(phone_num)))
        session_id = f"sid_{limpio}"
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO system_accounts (phone_num, api_key, session_id) 
            VALUES (%s, %s, %s) 
            ON DUPLICATE KEY UPDATE api_key=%s, session_id=%s
        """, (phone_num, api_key, session_id, api_key, session_id))
        conn.commit()
        return True
    except: return False
    finally:
        if conn: conn.close()

def save_and_cross_data(campana_nombre, contactos):
    conn = get_db_connection()
    if not conn: return contactos, [], []
    cur = conn.cursor()
    final_list, dups_list, errs_list, vistos = [], [], [], set()
    try:
        cur.execute("CREATE TABLE IF NOT EXISTS reportes (id INT AUTO_INCREMENT PRIMARY KEY, campana VARCHAR(100), nombre_contacto VARCHAR(100), numero VARCHAR(20), fecha_envio DATETIME, estado VARCHAR(20))")
        cur.execute("SELECT numero FROM reportes")
        db_nums = {str(row[0]).strip() for row in cur.fetchall()}
        for c in contactos:
            p_raw = str(c.get("Telefono", c.get("telefono", ""))).strip()
            limpio = "".join(filter(str.isdigit, p_raw))
            if len(limpio) >= 10:
                final = "+1" + limpio if len(limpio) == 10 else ("+" + limpio if limpio.startswith("1") else limpio)
                if final in db_nums or final in vistos:
                    dups_list.append(c)
                else:
                    vistos.add(final)
                    nuevo_c = c.copy()
                    nuevo_c["Telefono"] = final
                    final_list.append(nuevo_c)
        return final_list, dups_list, errs_list
    except: return contactos, [], []
    finally:
        if conn: conn.close()

def execute_real_send(campana, lista, url_video, mensaje_texto, placeholder, sender_num):
    spider_path = "/app/spider_engine/spider.py"
    if not os.path.exists(spider_path):
        placeholder.error("❌ Error: No se halló el spider")
        return
    spec = importlib.util.spec_from_file_location("spider", spider_path)
    spider = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(spider)
    
    # Buscamos la credencial específica del emisor seleccionado
    acc_cfg = get_account_config(sender_num)
    t_dyn = acc_cfg.get("api_key", "")
    s_dyn = acc_cfg.get("session_id", f"sid_{str(sender_num).replace('+', '').strip()}")

    if not t_dyn:
        placeholder.error(f"❌ Error: El número {sender_num} no tiene API Key configurada.")
        return

    for i, contacto in enumerate(lista):
        nombre = contacto.get('Nombre', 'Cliente')
        numero = contacto.get('Telefono', '')
        msg_final = f"Hola!\n\n{mensaje_texto}"
        time.sleep(random.randint(5, 10))
        try:
            # AQUÍ SE ENVIAN LOS 5 DATOS AL SPIDER
            exito, respuesta = spider.main(numero, msg_final, url_video, t_dyn, s_dyn)
            if exito:
                conn = get_db_connection()
                if conn:
                    cur = conn.cursor()
                    cur.execute("INSERT INTO reportes (campana, nombre_contacto, numero, fecha_envio, estado) VALUES (%s, %s, %s, NOW(), %s)", (campana, nombre, numero, 'Enviado'))
                    conn.commit()
                    conn.close()
            else:
                placeholder.error(f"❌ API rechazo a {nombre}: {respuesta}")
        except Exception as e:
            placeholder.error(f"💥 Error al procesar {nombre}: {e}")
    placeholder.success(f"✅ Campaña '{campana}' terminada.")
INNER_EOF

echo "🚀 Sistema sincronizado. Los 5 cables están conectados y la indentación es perfecta."
