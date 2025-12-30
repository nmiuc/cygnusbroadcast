#!/bin/bash
# Script para limpiar datos de operación del Cygnus Hub sin borrar usuarios

echo "🧹 Iniciando limpieza selectiva de la base de datos..."

docker exec -it cbh_mariadb mariadb -u root -pcygnus_root cygnus_db -e "
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE envios;
TRUNCATE TABLE destinatarios;
TRUNCATE TABLE campanas;
SET FOREIGN_KEY_CHECKS = 1;
"

echo "✅ Se han borrado:"
echo "   - Historial de envíos"
echo "   - Lista de destinatarios"
echo "   - Nombres de campañas"
echo "------------------------------------------------"
echo "🛡️  TABLA DE USUARIOS PROTEGIDA: Tu acceso sigue activo."
