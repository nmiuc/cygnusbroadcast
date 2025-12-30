#!/bin/bash
# Protocolo de Restauración de DB - Cygnus Hub
ESTRUCTURA="/home/nmiuc/ssll/cbh/db/estructura_congelada_v1.sql"

echo "⚠️  Restaurando estructura original de MariaDB..."

if [ -f "$ESTRUCTURA" ]; then
    docker exec -i cbh_mariadb mariadb -u root -pcygnus_root cygnus_db < "$ESTRUCTURA"
    echo "✅ Estructura v1 restaurada con éxito."
else
    echo "❌ Error: No se encontró el archivo estructura_congelada_v1.sql"
fi
