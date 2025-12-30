#!/bin/bash
# Rutas de archivos
MAIN_FILE="/home/nmiuc/ssll/cbh/hub/main.py"
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"

# 1. Crear Backups de seguridad
cp "$MAIN_FILE" "${MAIN_FILE}.bak"
cp "$DB_FILE" "${DB_FILE}.bak"

echo "✅ Backups creados: .bak"

# 2. Modificar main.py (Línea 59): Pasar el número seleccionado (tel_sel) a la función
# Buscamos la llamada y agregamos tel_sel como último parámetro
sed -i '59s/placeholder)/placeholder, tel_sel)/' "$MAIN_FILE"

# 3. Modificar main.py (Línea 109): Quitar el valor quemado del campo de texto
# Cambiamos value="w_latino_001" por value="" para que esté limpio
sed -i '109s/value="w_latino_001"/value=""/' "$MAIN_FILE"

# 4. Modificar database.py (Línea 113): Actualizar cabecera de la función
# Agregamos sender_num como parámetro aceptado
sed -i '113s/placeholder):/placeholder, sender_num):/' "$DB_FILE"

# 5. Modificar database.py (Líneas 123-125): Inyectar Lógica Inteligente
# Reemplazamos las 3 líneas de carga estática por carga dinámica basada en el número
sed -i '123,125c\    # Cargar configuración dinámica (Automática por número)\n    acc_cfg = get_account_config(sender_num)\n    t_dyn = acc_cfg.get("api_key", "")\n    s_dyn = acc_cfg.get("session_id") if acc_cfg.get("session_id") else f"sid_{str(sender_num).replace(\"+\", \"\").strip()}"' "$DB_FILE"

echo "🚀 Sistema profesionalizado: ID de sesión ahora es automático (sid_numero)."
