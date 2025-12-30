import mariadb
import os
import sys
from dotenv import load_dotenv

load_dotenv()

def clean_database():
    try:
        # Usamos las variables de entorno para que Docker sepa a dónde ir
        conn = mariadb.connect(
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "cygnus_root"),
            host=os.getenv("DB_HOST", "cbh_mariadb"), # Nombre del servicio en Docker
            port=3306,
            database=os.getenv("DB_NAME", "cygnus_db")
        )
        cur = conn.cursor()
        
        print("\n⚠️  Iniciando limpieza de base de datos...")
        
        # Desactivar chequeo de llaves foráneas para evitar errores de integridad
        cur.execute("SET FOREIGN_KEY_CHECKS = 0;")
        
        tablas = ['envios', 'destinatarios', 'campanas', 'oficinas']
        for tabla in tablas:
            try:
                cur.execute(f"TRUNCATE TABLE {tabla};")
                print(f"✅ Tabla '{tabla}' vaciada.")
            except:
                print(f"ℹ️  La tabla '{tabla}' no existía o ya estaba limpia.")
        
        cur.execute("SET FOREIGN_KEY_CHECKS = 1;")
        
        conn.commit()
        print("\n✨ Base de datos impecable. Lista para nuevas pruebas.")
        
    except Exception as e:
        print(f"\n❌ Error de conexión: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    confirm = input("¿Confirmas borrar TODO en 'cygnus_db'? (s/n): ")
    if confirm.lower() == 's':
        clean_database()
    else:
        print("Operación cancelada.")
