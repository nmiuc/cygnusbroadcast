from flask import Flask, request, jsonify
import mariadb
import datetime

app = Flask(__name__)

def registrar_baja(numero):
    try:
        conn = mariadb.connect(
            user="root", password="cygnus_root", 
            host="cbh_mariadb", port=3306, database="cygnus_db"
        )
        cur = conn.cursor()
        # Limpiar número (solo dígitos)
        num_clean = ''.join(filter(str.isdigit, str(numero)))
        cur.execute("INSERT IGNORE INTO blacklist (numero) VALUES (%s)", (num_clean,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error DB: {e}")
        return False

@app.route('/webhook', methods=['POST'])
def listener():
    data = request.json
    try:
        msg_info = data.get('data', {}).get('messages', {})
        mensaje = msg_info.get('messageBody', '').strip().upper()
        remitente = msg_info.get('key', {}).get('cleanedSenderPn', 'Desconocido')

        # Filtro de bajas (Detener, Stop, Baja)
        if any(palabra in mensaje for palabra in ["DETENER", "STOP", "BAJA"]):
            if registrar_baja(remitente):
                ahora = datetime.datetime.now().strftime('%H:%M:%S')
                print(f"🚫 [{ahora}] BAJA REGISTRADA: {remitente}")
            
    except Exception:
        pass
    
    return jsonify({"status": "received"}), 200

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=7502)
