#!/bin/bash
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# Backup de seguridad
cp "$DB_FILE" "${DB_FILE}.bak_diag"

# Inyectamos un mensaje informativo al inicio del envío
sed -i '/def execute_real_send/a \    placeholder.info(f"📊 Iniciando envío para {len(lista)} contactos...")' "$DB_FILE"

echo "✅ Diagnóstico activado. Ahora verás cuántos contactos se procesan en pantalla."
