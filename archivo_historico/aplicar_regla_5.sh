#!/bin/bash
# Archivo a modificar
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Crear backup de seguridad (Protocolo Wilmer)
cp "$DB_FILE" "${DB_FILE}.bak_regla5"
echo "✅ Backup creado: database.py.bak_regla5"

# 2. Insertar la regla de los 5 justo después de definir la función
# Usamos un marcador para asegurar el lugar correcto
sed -i '/def save_and_cross_data(campana_nombre, contactos):/a \    if contactos and len(contactos) <= 5:\n        return contactos, [], []' "$DB_FILE"

# 3. Insertar aviso visual de cuántos contactos se van a enviar
sed -i '/def execute_real_send(campana, lista, url_video, mensaje_texto, placeholder, sender_num):/a \    placeholder.info(f"📊 Procesando envío para {len(lista)} contactos...")' "$DB_FILE"

echo "🚀 Sincronización completada. La regla de los 5 y el monitor están activos."
