import streamlit as st
import pandas as pd
import sys
import os
import time
from auth import show_login

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db

st.set_page_config(page_title="Cygnus Hub", layout="wide")

st.markdown("<style>header {visibility: hidden;} .stApp {margin-top: -100px !important; background-color: #f3f5f7;}</style>", unsafe_allow_html=True)

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    show_login()
else:
    with st.sidebar:
        logo_path = os.path.expanduser("~/ssll/cbh/hub/assets/logo.webp")
        if os.path.exists(logo_path): st.image(logo_path, width=200)
        
        st.markdown("---")
        u_rol = str(st.session_state.get("user_rol", "VIEWER")).strip().upper()
        opciones = ["Lanzar Campaña", "📊 Monitoreo"]
        if u_rol == "ADMINISTRADOR":
            opciones.append("🛠️ Configuración")
        
        menu = st.radio("MENÚ PRINCIPAL", opciones, index=0)
        st.markdown("---")
        
        if menu == "Lanzar Campaña":
            cuentas = db.get_all_accounts()
            tel_sel = st.selectbox("📱 Seleccionar Número Emisor", cuentas if cuentas else ["No hay cuentas"])
            video_url = st.text_input("URL Video")
            mensaje = st.text_area("Cuerpo del Mensaje", height=300)
            uploaded_file = st.file_uploader("Subir Destinatarios", type=["csv", "xlsx"])
            btn_enviar = st.button("🚀 ENVIAR A COLA", use_container_width=True)

    if menu == "Lanzar Campaña":
        st.title("Lanzar Nueva Campaña")
        if uploaded_file:
            df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
            st.subheader("Monitor de Campaña (Previsualización)")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total registros", len(df))
            col2.metric("Estado", "Listo")
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            if btn_enviar:
                if not mensaje or tel_sel == 'No hay cuentas':
                    st.error('❌ Revisa el mensaje y la cuenta emisora.')
                else:
                    with st.spinner('Registrando en cola...'):
                        key_asociada = db.get_account_key(tel_sel)
                        lista_final, _, _ = db.save_and_cross_data('Campaña', df.to_dict('records'))
                        u_off = st.session_state.get('user_off', 'Gral')
                        nombre_campana = f"Camp_{u_off}_{time.strftime('%H%M%S')}"
                        id_camp = db.register_campaign_to_queue(nombre_campana, tel_sel, key_asociada, video_url, mensaje, lista_final)
                        if id_camp:
                            st.success(f"✅ Campaña registrada con ID: {id_camp}")
                            st.balloons()

    elif menu == "📊 Monitoreo":
        st.title("📊 Monitor de Envíos")
        conn = db.get_db_connection()
        df_c = pd.read_sql("SELECT id, nombre, emisor_asociado, total_mensajes, procesados, exitosos, fallidos, estado FROM campanas ORDER BY creado_at DESC LIMIT 10", conn)
        conn.close()
        if df_c.empty:
            st.info("No hay campañas.")
        else:
            for _, row in df_c.iterrows():
                with st.expander(f"Campaña: {row['nombre']} | Emisor: {row['emisor_asociado']} | {row['estado']}", expanded=True):
                    prog = row['procesados']/row['total_mensajes'] if row['total_mensajes']>0 else 0
                    st.progress(prog)
                    st.write(f"Progreso: {row['procesados']}/{row['total_mensajes']} (✅ {row['exitosos']} | ❌ {row['fallidos']})")

    elif menu == "🛠️ Configuración":
        st.title("Configuración del Sistema")
        t1, t2, t3 = st.tabs(["🛡️ Cuentas Wasender", "👥 Usuarios", "🚫 Blacklist"])
        
        with t1:
            st.subheader("Gestión de Cuentas")
            conn = db.get_db_connection(); df_acc = pd.read_sql("SELECT phone_num, api_key FROM system_accounts", conn); conn.close()
            st.dataframe(df_acc, use_container_width=True)
            with st.expander("➕ Agregar/Actualizar Cuenta"):
                nt = st.text_input("Número (+...)")
                nk = st.text_input("API Key", type="password")
                if st.button("Guardar Cuenta"):
                    db.save_account_config(nt, nk, f"sid_{nt}")
                    st.success("Cuenta guardada"); st.rerun()

        with t2:
            st.subheader("Gestión de Usuarios")
            u_data = db.get_all_users()
            st.dataframe(pd.DataFrame(u_data, columns=['Usuario', 'Nombre', 'Rol', 'Oficina']), use_container_width=True)

        with t3:
            st.subheader("Números en Blacklist")
            conn = db.get_db_connection(); df_bl = pd.read_sql("SELECT numero, fecha_baja FROM blacklist", conn); conn.close()
            st.dataframe(df_bl, use_container_width=True)

st.markdown("<center style='opacity:0.6; font-size: 0.85rem;'>© 2025 Cygnus, Robots & Humans, LLC</center>", unsafe_allow_html=True)
