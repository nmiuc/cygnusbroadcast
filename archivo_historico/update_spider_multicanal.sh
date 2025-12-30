#!/bin/bash
# Script Quirúrgico para spider.py - Cygnus Hub

FILE="/home/nmiuc/ssll/cbh/spider_engine/spider.py"
BACKUP="/home/nmiuc/ssll/cbh/spider_engine/spider.py.bak"

echo "💾 Creando backup de seguridad..."
cp "$FILE" "$BACKUP"

echo "💉 Aplicando cambios en spider.py..."

# 1. Modificar la firma de la función main para recibir token_dinamico
sed -i 's/def main(numero, mensaje, url_video):/def main(numero, mensaje, url_video, token_dinamico):/' "$FILE"

# 2. Comentar la línea del token fijo para seguridad
sed -i 's/token = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"/# token_fijo_centralizado/' "$FILE"

# 3. Actualizar los headers para usar la nueva variable
sed -i 's/"Authorization": f"Bearer {token}"/"Authorization": f"Bearer {token_dinamico}"/' "$FILE"

echo "✅ Proceso completado. spider.py ahora es dinámico."
