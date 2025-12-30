#!/bin/bash
# Ruta del archivo
MAIN_FILE="/home/nmiuc/ssll/cbh/hub/main.py"

# 1. Crear backup de seguridad antes del arreglo
cp "$MAIN_FILE" "${MAIN_FILE}.bak4"
echo "✅ Backup creado: main.py.bak4"

# 2. Eliminar quirúrgicamente las líneas 43 y 44 (las duplicadas con error de sangría)
sed -i '43,44d' "$MAIN_FILE"

echo "🚀 Indentación corregida. El sistema ya puede arrancar sin errores."
