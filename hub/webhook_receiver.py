from flask import Flask, request, jsonify
import mysql.connector
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

def get_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="cygnus_root",
        database="cygnus_db"
    )

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data"}), 400
        
        # Ajuste para capturar número y mensaje de WaSender
        numero = str(data.get('phone', data.get('from', ''))).replace('+', '')
        mensaje = str(data.get('message', data.get('text', ''))).upper()

        if "DETENER" in mensaje or "BAJA" in mensaje:
            conn = get_db_connection(); cur = conn.cursor()
            cur.execute("INSERT IGNORE INTO blacklist (numero, motivo) VALUES (%s, %s)", (numero, mensaje))
            conn.commit(); cur.close(); conn.close()
            print(f"--- BLOQUEADO: {numero} por palabra {mensaje} ---")
            return jsonify({"status": "blacklisted"}), 200
            
        return jsonify({"status": "ignored"}), 200
    except Exception as e:
        print(f"--- ERROR WEBHOOK: {e} ---")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=7502)
