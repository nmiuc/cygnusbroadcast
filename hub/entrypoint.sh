#!/bin/bash
echo "🛡️ Iniciando Orquestador Cygnus V3.2..."

# 1. Limpieza de procesos previos (Zombies)
pkill -f python3

# 2. Webhook (Puerto 7502)
python3 /app/hub/webhook_receiver.py > /app/webhook.log 2>&1 &

# 3. Worker (Motor de envíos)
python3 /app/hub/worker.py > /app/worker.log 2>&1 &

# 4. Streamlit (Interfaz Principal)
echo "🖥️ Sistema operativo. Revisando worker.log..."
exec streamlit run /app/hub/main.py --server.port 7501 --server.address 0.0.0.0
