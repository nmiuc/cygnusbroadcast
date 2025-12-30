#!/bin/bash
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Crear backup (Protocolo de Seguridad Wilmer)
cp "$DB_FILE" "${DB_FILE}.bak_seguro"
echo "✅ Backup creado: database.py.bak_seguro"

# 2. Inyectar alerta si el Token está vacío
sed -i '/t_dyn = acc_cfg.get("api_key", "")/a \    if not t_dyn:\n        placeholder.error("❌ Error: La API Key de este número está vacía en la base de datos.")\n        return' "$DB_FILE"

# 3. Cambiar el "pass" por una alerta real del error
# Buscamos la línea del except y la reemplazamos
sed -i 's/except Exception as e: pass/except Exception as e: placeholder.error(f"💥 Error al enviar a {numero}: {e}")/' "$DB_FILE"

# 4. Mostrar el error si la API responde con fallo (exito == False)
# Buscamos el final del bloque "if exito:" para añadir un "else"
sed -i '/conn.close()/a \            else:\n                placeholder.error(f"❌ API Error en {numero}: {respuesta}")' "$DB_FILE"

echo "🚀 Cambios aplicados. Ahora el sistema nos dirá la verdad sobre los envíos."
