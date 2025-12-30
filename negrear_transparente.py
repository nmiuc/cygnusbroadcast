import requests
import os

# --- CONFIGURACIÓN DE SEGURIDAD ---
# Puedes poner el token aquí manualmente para la prueba
API_TOKEN = "ESCRIBE_AQUI_TU_TOKEN_DE_WASENDER" 
URL_BASE = "https://wasenderapi.com/api/v1/get_bajas" # Ajusta según tu documentación de WASender

def negrear():
    print(f"📡 Iniciando conexión con la API usando el Token: {API_TOKEN[:5]}***")
    
    # 1. PETICIÓN A LA API
    try:
        # Aquí es donde se usa la KEY en la URL
        params = {'token': API_TOKEN}
        response = requests.get(URL_BASE, params=params, timeout=10)
        
        print(f"🔗 URL consultada: {response.url}") # Aquí verás la KEY en la terminal
        
        if response.status_code == 200:
            data = response.json()
            # Asumimos que la API devuelve un objeto con una lista 'numeros'
            bajas = data.get('numeros', [])
            print(f"✅ Éxito: Se encontraron {len(bajas)} números en la API.")
            print(f"📋 Números: {bajas}")
            return bajas
        else:
            print(f"❌ Error de API (Status {response.status_code}): {response.text}")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
    return []

if __name__ == "__main__":
    negrear()
