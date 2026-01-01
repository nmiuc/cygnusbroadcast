#!/bin/bash
echo "🛡️ Iniciando Orquestador Cygnus V3.8..."

# 1. Lanzar el Worker Multihilo en segundo plano
export PYTHONPATH=$PYTHONPATH:/app
python3 /app/hub/worker_v38.py > /app/hub/worker.log 2>&1 &
echo "🚀 Pentágono (Worker V3.8) lanzado en segundo plano."

# 2. Lanzar la Interfaz Web (Streamlit) en primer plano
# Esto mantiene el contenedor vivo
streamlit run /app/hub/main.py --server.port 7501 --server.address 0.0.0.0
