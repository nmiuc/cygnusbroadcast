#!/bin/bash
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Crear Backup
cp "$DB_FILE" "${DB_FILE}.bak"
echo "✅ Backup creado: database.py.bak"

# 2. Eliminar la función get_all_accounts duplicada (líneas 65 a 72)
sed -i '65,72d' "$DB_FILE"

# 3. Inyectar lógica de ID automático en save_account_config
# Buscamos la línea de definición y añadimos la lógica justo debajo
sed -i '/def save_account_config(phone_num, api_key, session_id):/a \    if not session_id or not str(session_id).strip():\n        limpio = "".join(filter(str.isdigit, str(phone_num)))\n        session_id = f"sid_{limpio}"' "$DB_FILE"

echo "🚀 database.py corregido con ID automático y sin duplicados."
