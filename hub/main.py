import streamlit as st
import pandas as pd
import sys, os, time, random
from datetime import datetime
from auth import show_login

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db

st.set_page_config(page_title="Cygnus Hub", layout="wide")

st.markdown("""
    <style>
    header {visibility: hidden;} .stApp {margin-top: -100px !important; background-color: #f3f5f7;}
    [data-testid="stSidebar"] { min-width: 26rem !important; max-width: 26rem !important; }
    .stTextInput > div > div > input, .stTextArea > div > div > textarea, .stSelectbox > div > div > div {
        background-color: white !important; color: black !important;
    }
    </style>
""", unsafe_allow_html=True)

saludos = ["Hola", "Buen día", "Saludos", "Qué tal"]

if 'logged_in' not in st.session_state: st.session_state.logged_in = False

if not st.session_state.logged_in:
    show_login()
else:
    cuentas_full = db.get_all_accounts_full()
    with st.sidebar:
        logo_path = os.path.expanduser("~/ssll/cbh/hub/assets/logo.webp")
        if os.path.exists(logo_path): st.image(logo_path, width=200)
        st.markdown("---")
        menu = st.radio("MENÚ", ["Lanzar Campaña", "📊 Monitoreo", "🛠️ Configuración"])
        
        if menu == "Lanzar Campaña":
            st.subheader("Configuración")
            nombres_cuentas = {c['phone']: c['name'] if c['name'] else c['phone'] for c in cuentas_full}
            tel_sel = st.selectbox("📱 Emisor", ["Seleccione..."] + list(nombres_cuentas.keys()), format_func=lambda x: nombres_cuentas.get(x, x))
            video_url = st.text_input("URL Video")
            if video_url:
                try: st.video(video_url.strip())
                except: st.warning("Video no válido.")
            mensaje_base = st.text_area("Cuerpo del Mensaje", height=150)
            uploaded_file = st.file_uploader("Subir Lista", type=["csv", "xlsx"])
            btn_cola = st.button("🚀 ENVIAR A COLA", use_container_width=True)

    if menu == "Lanzar Campaña" and uploaded_file:
        df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
        lista_f, dups, bajas = db.save_and_cross_data(df.to_dict('records'))
        st.title("Nueva Campaña")
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        if btn_cola:
            if tel_sel == "Seleccione...": st.error("Selecciona emisor"); st.stop()
            with st.spinner('Personalizando...'):
                key, acc_id = db.get_account_info(tel_sel)
                for d in lista_f:
                    sal = random.choice(saludos)
                    nom = d.get('Nombre', d.get('nombre', 'Cliente'))
                    d['mensaje_final'] = f"{sal} {nom}.\n\n{mensaje_base}\n\nResponde DETENER para no recibir más mensajes."
                
                nombre_auto = f"{acc_id if acc_id else tel_sel}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                db.register_campaign_to_queue(nombre_auto, tel_sel, key, video_url, lista_f, dups, bajas)
                st.success(f"✅ Registrada: {nombre_auto}"); st.balloons()

    elif menu == "📊 Monitoreo":
        st.title("📊 Monitor")
        conn = db.get_db_connection(); df_c = pd.read_sql("SELECT nombre, procesados, total_mensajes, estado FROM campanas ORDER BY creado_at DESC LIMIT 5", conn); conn.close()
        for _, r in df_c.iterrows():
            with st.expander(f"{r['nombre']} ({r['estado']})", expanded=True):
                st.progress(r['procesados']/r['total_mensajes'] if r['total_mensajes']>0 else 0)

    elif menu == "🛠️ Configuración":
        st.title("🛠️ Configuración")
        with st.expander("➕ Gestionar Cuenta"):
            # (Lógica de guardado de cuentas que ya tenías...)
            st.write("Configuración de cuentas activa.")
