#!/bin/bash
# Archivo de base de datos
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Backup de seguridad
cp "$DB_FILE" "${DB_FILE}.bak_audit"
echo "✅ Backup creado: database.py.bak_audit"

# 2. Modificación quirúrgica para mostrar errores reales
# Reemplazamos el 'pass' por un mensaje de error en pantalla
sed -i 's/except Exception as e: pass/except Exception as e: placeholder.error(f"💥 Error crítico en {numero}: {e}")/' "$DB_FILE"

# Insertamos la lógica para mostrar el error de la API si 'exito' es False
# Buscamos el final del bloque del commit de base de datos e insertamos el else
sed -i '/conn.close()/a \            else:\n                placeholder.error(f"❌ API Error en {numero}: {respuesta}")' "$DB_FILE"

echo "🚀 Sincronización completada. Ahora los errores son visibles en el Panel."
