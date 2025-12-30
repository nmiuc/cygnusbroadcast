#!/bin/bash
# Ruta del archivo definida por Wilmer
FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"
BACKUP="/home/nmiuc/ssll/cbh/spider_engine/database.py.bak"

# 1. Crear backup de seguridad
cp "$FILE" "$BACKUP"

# 2. Aplicar cambios quirúrgicos de indentación
# Línea 87: Añadir 12 espacios para alinearla con el 'for' (total 16)
sed -i '87s/^    /                /' "$FILE"

# Líneas 88, 89 y 90: Añadir 16 espacios para alinearlas con el bloque interno (total 20)
sed -i '88,90s/^    /                    /' "$FILE"

echo "✅ Cambio aplicado. Se ha creado un backup en: $BACKUP"
