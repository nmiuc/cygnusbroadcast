import mariadb
import sys

def get_db_connection():
    try:
        return mariadb.connect(
            user="root", 
            password="cygnus_root", 
            host="127.0.0.1", 
            port=3306, 
            database="cygnus_db"
        )
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return None

def verify_and_get_id(phone_num, api_key):
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    print(f"\n--- VALIDANDO REGISTRO ---")
    print(f"Número: {phone_num}")
    print(f"API Key: {api_key[:10]}********") # Por seguridad no mostramos toda la key
    
    try:
        # Buscamos si el número ya tiene una configuración
        cur.execute("SELECT session_id, api_key FROM system_accounts WHERE phone_num = %s", (phone_num,))
        row = cur.fetchone()
        
        if row:
            db_session = row[0]
            db_key = row[1]
            print(f"✅ Registro encontrado.")
            print(f"🔗 ID de Sesión actual: {db_session}")
            if db_key != api_key:
                print(f"⚠️ Nota: La API Key ingresada es distinta a la guardada.")
        else:
            # Lógica automática que propusiste: usar el ID de Wasender (el número)
            generated_id = f"sid_{phone_num.replace('+', '').strip()}"
            print(f"✨ Nuevo número detectado.")
            print(f"⚙️ ID de Sesión generado automáticamente: {generated_id}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python3 test_full_logic.py <numero> <api_key>")
    else:
        verify_and_get_id(sys.argv[1], sys.argv[2])
