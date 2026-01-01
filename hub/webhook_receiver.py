from flask import Flask, request, jsonify
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    data = request.json
    if not data: return jsonify({'status': 'no_data'}), 400
    
    raw_num = str(data.get('phone', data.get('from', '')))
    mensaje = str(data.get('message', data.get('text', ''))).upper().strip()

    # Fix Sugerido: Normalización de número
    num_limpio = "".join(filter(str.isdigit, raw_num))
    numero_final = ("1" + num_limpio) if len(num_limpio) == 10 else num_limpio

    # Keywords hispanas añadidas
    if any(k in mensaje for k in ['DETENER', 'BAJA', 'STOP', 'NO', 'PARAR', 'CANCELAR']):
        conn = db.get_db_connection(); cur = conn.cursor()
        try:
            cur.execute("INSERT IGNORE INTO blacklist (numero, motivo) VALUES (%s, %s)", (numero_final, f"Baja: {mensaje[:30]}"))
            conn.commit()
            app.logger.info(f"🛡️ Blacklist: {numero_final}")
            return jsonify({'status': 'added'}), 200
        finally:
            cur.close(); conn.close()
    return jsonify({'status': 'ignored'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7502)
