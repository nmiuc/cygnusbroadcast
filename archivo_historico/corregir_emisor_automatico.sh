#!/bin/bash
# Rutas
MAIN_FILE="/home/nmiuc/ssll/cbh/hub/main.py"
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Backups
cp "$MAIN_FILE" "${MAIN_FILE}.bak3"
cp "$DB_FILE" "${DB_FILE}.bak3"
echo "✅ Backups creados (.bak3)"

# 2. Agregar función 'get_all_accounts' a database.py (después de get_account_config)
# Buscamos el final de la función get_account_config para insertar la nueva
sed -i '/return config/a \\ndef get_all_accounts():\n    conn = get_db_connection()\n    if not conn: return []\n    cur = conn.cursor()\n    try:\n        cur.execute("SELECT phone_num FROM system_accounts")\n        return [row[0] for row in cur.fetchall()]\n    except: return []\n    finally: conn.close()' "$DB_FILE"

# 3. Modificar main.py para definir 'tel_sel' mediante un selector en la barra lateral
# Insertamos el selector justo después de 'if menu == "Lanzar Campaña":'
sed -i '/if menu == "Lanzar Campaña":/a \            cuentas = db.get_all_accounts()\n            tel_sel = st.selectbox("📱 Seleccionar Número Emisor", cuentas if cuentas else ["No hay cuentas configuradas"])' "$MAIN_FILE"

echo "🚀 Interfaz actualizada. Ahora puedes elegir el emisor y el ID será automático."
