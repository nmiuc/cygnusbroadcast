#!/bin/bash
DB_FILE="/home/nmiuc/ssll/cbh/spider_engine/database.py"
MAIN_FILE="/home/nmiuc/ssll/cbh/hub/main.py"

# 1. Backups
cp "$DB_FILE" "${DB_FILE}.bak_btn"
cp "$MAIN_FILE" "${MAIN_FILE}.bak_btn"
echo "✅ Backups creados."

# 2. Agregar función de borrado a database.py
cat << 'FUNC_EOF' >> "$DB_FILE"

def delete_from_blacklist(numbers):
    if not numbers: return False
    conn = get_db_connection()
    if not conn: return False
    cur = conn.cursor()
    try:
        # Crea los placeholders %s según la cantidad de números
        placeholders = ', '.join(['%s'] * len(numbers))
        cur.execute(f"DELETE FROM blacklist WHERE numero IN ({placeholders})", tuple(numbers))
        conn.commit()
        return True
    except: return False
    finally:
        if conn: conn.close()
FUNC_EOF
echo "✅ Función delete_from_blacklist agregada a database.py."

# 3. Insertar el botón y la lógica en main.py
# Reemplazamos el comentario por el código del botón
python3 - << 'PY_EOF'
import sys

path = "/home/nmiuc/ssll/cbh/hub/main.py"
with open(path, 'r') as f:
    content = f.read()

btn_logic = """
                        if st.button("🔄 Reincorporar Seleccionados"):
                            seleccionados = edited_df[edited_df["Seleccionar"] == True]["numero"].tolist()
                            if seleccionados:
                                if db.delete_from_blacklist(seleccionados):
                                    st.success(f"✅ {len(seleccionados)} números reincorporados exitosamente.")
                                    st.rerun()
                                else:
                                    st.error("❌ Error al intentar eliminar de la lista.")
                            else:
                                st.warning("⚠️ Por favor, selecciona al menos un número.")
"""

target = "# Lógica de reincorporación aquí si es necesaria"
if target in content:
    new_content = content.replace(target, btn_logic)
    with open(path, 'w') as f:
        f.write(new_content)
    print("✅ Botón y lógica insertados en main.py.")
else:
    print("❌ No se encontró el comentario de anclaje en main.py.")
PY_EOF

echo "🚀 Proceso completado. Refresca el Hub en tu navegador."
