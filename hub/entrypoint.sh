#!/bin/bash
echo "🛡️ Iniciando Orquestador Cygnus V3..."

# Esto le dice a Python que busque módulos en la raíz del proyecto
export PYTHONPATH="${PYTHONPATH}:/app"

# 1. Iniciar Webhook (Segundo plano)
python3 /app/hub/webhook_receiver.py &

# 2. Iniciar Worker (Segundo plano)
python3 /app/hub/worker.py &

# 3. Iniciar Streamlit (Proceso Principal)
echo "🖥️ Ecosistema listo. Interfaz: 7501 | Webhook: 7502"
exec streamlit run /app/hub/main.py --server.port 7501 --server.address 0.0.0.0
