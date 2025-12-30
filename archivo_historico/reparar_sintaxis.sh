#!/bin/bash
# Ruta del archivo
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Crear backup de seguridad (versionado)
cp "$DB_FILE" "${DB_FILE}.bak2"

echo "✅ Backup de seguridad creado: database.py.bak2"

# 2. Aplicar cambio quirúrgico en la línea 126
# Cambiamos replace("+", "") por replace('+', '')
sed -i "126s/replace(\"+\", \"\")/replace('+', '')/" "$DB_FILE"

echo "🚀 Sintaxis corregida. El ID dinámico ahora es compatible con Python 3.9."
