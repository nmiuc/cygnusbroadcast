import os
import sys

db_path = "/home/nmiuc/ssll/cbh/spider_engine/database.py"
main_path = "/home/nmiuc/ssll/cbh/hub/main.py"

# 1. Backups preventivos
os.system(f"cp {db_path} {db_path}.bak")
os.system(f"cp {main_path} {main_path}.bak")

# 2. Migración interna de datos
sys.path.append("/home/nmiuc/ssll/cbh")
import spider_engine.database as db

# Definir tus 3 números reales (Edita aquí si necesitas otros)
mis_numeros = ["+13054508499", "+17865551234", "+17869998877"]

try:
    # Rescatar llave vieja de la tabla system_config
    old_cfg = db.get_system_config()
    old_key = old_cfg.get('api_key', '')
    if old_key:
        db.save_account_config(mis_numeros[0], old_key, "w_latino_001")
        print(f"✅ Datos migrados al número {mis_numeros[0]}")
except Exception as e:
    print(f"Nota: {e}")

# 3. Modificar main.py para mostrar números reales y enmascaramiento
with open(main_path, "r") as f:
    lines = f.readlines()

new_content = []
skip = False
ui_block = f"""            # Definición de tus 3 números reales
            opciones_telefonos = ["Seleccione un emisor...", "{mis_numeros[0]}", "{mis_numeros[1]}", "{mis_numeros[2]}"]
            tel_seleccionado = st.selectbox("Número Emisor (Configuración Actual):", opciones_telefonos)
            
            if tel_seleccionado != "Seleccione un emisor...":
                acc_cfg = db.get_account_config(tel_seleccionado)
                key_actual = acc_cfg.get('api_key', '')
                
                # Función de enmascaramiento profesional
                def enmascarar(k):
                    if not k or len(k) < 10: return "No configurada"
                    return f"{{k[:4]}}****{{k[-4:]}}"
                
                st.text(f"Clave actual vinculada: {{enmascarar(key_actual)}}")
                
                nueva_key = st.text_input("Nueva API Key", type="password", help="Ingrese la clave para actualizar este número")
                id_sesion = st.text_input("ID de Sesión", value=acc_cfg.get('session_id', 'w_latino_001'))
                
                if st.button("Guardar Cambios de Cuenta", use_container_width=True):
                    final_key = nueva_key if nueva_key else key_actual
                    if db.save_account_config(tel_seleccionado, final_key, id_sesion):
                        st.success(f"Configuración para {{tel_seleccionado}} guardada.")
                        st.rerun()
"""

for line in lines:
    if 'with tab_api:' in line:
        new_content.append(line)
        new_content.append(ui_block)
        skip = True
        continue
    if skip:
        if 'st.markdown("---")' in line:
            skip = False
            new_content.append(line)
        continue
    new_content.append(line)

with open(main_path, "w") as f:
    f.writelines(new_content)

print("✅ Interfaz profesionalizada y números vinculados.")
