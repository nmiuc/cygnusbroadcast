import streamlit as st
import requests

st.title("🧪 Triple Test de Formatos Multimedia")

url_api = "https://www.wasenderapi.com/api/send-message"
token = "3242e0a0cb4a33f4e62ef6769c962a664b4a50cefb152aab2784441621d5b3a3"

# Datos de prueba
tel = "14077458775"
vid = "https://files.catbox.moe/v1pnfl.mp4"
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Formato A (media_url)"):
        payload = {"to": tel, "text": "Prueba Formato A", "media_url": vid}
        r = requests.post(url_api, headers=headers, json=payload)
        st.write(r.json())

with col2:
    if st.button("Formato B (url)"):
        # Muchas APIs usan 'url' en lugar de 'media_url'
        payload = {"to": tel, "text": "Prueba Formato B", "url": vid}
        r = requests.post(url_api, headers=headers, json=payload)
        st.write(r.json())

with col3:
    if st.button("Formato C (type: video)"):
        # Otras requieren especificar el tipo de mensaje
        payload = {
            "to": tel,
            "text": "Prueba Formato C",
            "media_url": vid,
            "type": "video"
        }
        r = requests.post(url_api, headers=headers, json=payload)
        st.write(r.json())
