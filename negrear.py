import sys
try:
    # Intentamos importar la librería que usa el motor de CygnusBroadcast
    import mysql.connector
    from spider_engine import spider

    print("🚀 Iniciando acción: NEGREADAR...")
    
    # 1. API WASender
    print("📡 Consultando WASender API...")
    bajas_api = spider.get_bajas()
    
    if not bajas_api:
        print("⚠️ La API no devolvió nada. Revisa si el mensaje DETENER llegó al teléfono.")
    else:
        print(f"✅ Recibidos: {bajas_api}")

        # 2. Base de Datos (Usando el host interno del contenedor)
        conn = mysql.connector.connect(
            host="cbh_mariadb",
            user="root",
            password="cygnus_root",
            database="cygnus_db"
        )
        cur = conn.cursor()
        
        nuevos = 0
        for num in bajas_api:
            cur.execute("INSERT IGNORE INTO blacklist (numero) VALUES (%s)", (num,))
            if cur.rowcount > 0:
                print(f"➕ Negreado: {num}")
                nuevos += 1
        
        conn.commit()
        cur.close()
        conn.close()
        print(f"\n✨ Finalizado. {nuevos} nuevos en la lista negra.")

except Exception as e:
    print(f"❌ ERROR: {e}")
