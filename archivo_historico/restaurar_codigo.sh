#!/bin/bash
# Protocolo de Restauración de Código - Cygnus Hub
BASE_DIR="/home/nmiuc/ssll/cbh"

echo "🔄 Restaurando archivos de Python a la versión v1..."

# Restaurar Interfaz
cp "$BASE_DIR/hub/main.py.congelado_v1" "$BASE_DIR/hub/main.py"
# Restaurar Motor de Datos
cp "$BASE_DIR/spider_engine/database.py.congelado_v1" "$BASE_DIR/spider_engine/database.py"
# Restaurar Motor de Envío
cp "$BASE_DIR/spider_engine/spider.py.congelado_v1" "$BASE_DIR/spider_engine/spider.py"

echo "✅ Código restaurado. Reiniciando contenedor..."
docker restart cbh_hub
