import sys
import os

# Añadir la ruta del motor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'spider_engine')))

try:
    from database import login_user, get_db_connection
    print("✅ Módulos cargados correctamente.")
except ImportError as e:
    print(f"❌ Error al importar módulos: {e}")
    sys.exit(1)

# Prueba 1: Conexión a MariaDB
print("\n--- TEST 1: Conexión a Base de Datos ---")
conn = get_db_connection()
if conn:
    print("✅ Conexión exitosa a cbh_mariadb.")
    conn.close()
else:
    print("❌ Fallo total de conexión. ¿Está el contenedor 'cbh_mariadb' corriendo?")

# Prueba 2: Validación de Credenciales
print("\n--- TEST 2: Validación de Credenciales ---")
user_test = "admin"
pass_test = "cygnus2025"
resultado = login_user(user_test, pass_test)

if resultado:
    print(f"✅ Login Exitoso. Usuario reconocido: {resultado[0]}")
else:
    print(f"❌ Login Fallido. El motor rechazó 'admin' / 'cygnus2025'")
