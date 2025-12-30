#!/bin/bash
# Script de limpieza y actualización de DB - Cygnus Labs
echo "🧹 Limpiando datos de prueba en MariaDB..."

docker exec -i cbh_mariadb mariadb -u root -pcygnus_root cygnus_db <<SQL
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE envios;
TRUNCATE TABLE destinatarios;
TRUNCATE TABLE campanas;
SET FOREIGN_KEY_CHECKS = 1;

-- Asegurar que la tabla destinatarios tenga la columna de última campaña
ALTER TABLE destinatarios ADD COLUMN IF NOT EXISTS ultima_campana VARCHAR(100);
SQL

echo "✅ Base de datos lista y en blanco para nuevas pruebas."
