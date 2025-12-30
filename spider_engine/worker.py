import sys, os, time, mariadb, random, logging
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from spider_engine.spider import main as spider_send

# Configuración de Log Operativo para ver qué
