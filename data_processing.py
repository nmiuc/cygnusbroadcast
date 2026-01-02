import pandas as pd
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import os
import streamlit as st

# Configuración MariaDB
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'db'),
    'user': os.getenv('DB_USER', 'cygnus_user'),
    'password': os.getenv('DB_PASS', 'cygnuspass123'),
    'database': os.getenv('DB_NAME', 'cygnus')
}

def init_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS contactos (
                     telefono VARCHAR(20) PRIMARY KEY,
                     apellido1 VARCHAR(100),
                     apellido2 VARCHAR(100),
                     nombre VARCHAR(100),
                     segundo_nombre VARCHAR(100),
                     direccion TEXT,
                     oficina VARCHAR(100),
                     fecha_import DATETIME
                     )''')
        c.execute('''CREATE TABLE IF NOT EXISTS envios (
                     campana VARCHAR(200),
                     telefono VARCHAR(20),
                     fecha DATETIME,
                     PRIMARY KEY(campana, telefono)
                     )''')
        conn.commit()
    except Error as e:
        st.error(f"Error inicializando BD: {e}")
    finally:
        if conn.is_connected():
            c.close()
            conn.close()

def procesar_archivo(file, campana):
    init_db()
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        c = conn.cursor()
        
        # Leer archivo
        if file.name.endswith('.xlsx'):
            df = pd.read_excel(file)
        else:
            df = pd.read_csv(file)
        
        # Detectar columna teléfono
        tel_col = None
        for col in df.columns:
            if any(keyword in str(col).lower() for keyword in ['telefono', 'phone', 'celular', '# de']):
                tel_col = col
                break
        
        if tel_col is None:
            if len(df.columns) >= 5:
                tel_col = df.columns[4]  # fallback columna 5 TAXES 2024
            else:
                tel_col = df.columns[0]  # fallback primera columna CSV
        
        procesados = []
        nuevos = 0
        excluidos = 0
        errores = 0
        
        # Cargar existentes
        c.execute("SELECT telefono FROM contactos")
        existentes = {row[0] for row in c.fetchall()}
        
        for _, row in df.iterrows():
            raw = str(row[tel_col])
            num = ''.join(c for c in raw if c.isdigit())
            
            if len(num) == 10:
                final = '+1' + num
            elif len(num) == 11 and num.startswith('1'):
                final = '+' + num
            else:
                procesados.append({"original": raw, "final": "Error", "estado": "Formato no válido (no +1 USA)"})
                errores += 1
                continue
            
            if final in existentes:
                procesados.append({"original": raw, "final": final, "estado": "Ya en base de datos"})
                excluidos += 1
            else:
                # Guardar contacto completo
                c.execute("""INSERT IGNORE INTO contactos 
                             (telefono, apellido1, apellido2, nombre, segundo_nombre, direccion, oficina, fecha_import)
                             VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                          (final,
                           str(row[df.columns[0]]) if len(df.columns) > 0 else "",
                           str(row[df.columns[1]]) if len(df.columns) > 1 else "",
                           str(row[df.columns[2]]) if len(df.columns) > 2 else "",
                           str(row[df.columns[3]]) if len(df.columns) > 3 else "",
                           str(row[df.columns[6]]) if len(df.columns) > 6 else "",
                           str(row[df.columns[7]]) if len(df.columns) > 7 else "",
                           datetime.now()))
                procesados.append({"original": raw})
            except Exception as e:
                print(f'Error: {e}')
    return procesados
