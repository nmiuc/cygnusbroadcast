import streamlit as st
import os
import sys

# Forzar ruta para encontrar el motor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from spider_engine.database import login_user

def show_login():
    st.markdown("""
    <style>
        header {visibility: hidden;}
        .login-container { text-align: center; max-width: 280px; margin: auto; }
        .login-title { color: #000000 !important; font-weight: 800; font-size: 1.8rem; margin-bottom: 20px; }
        .stTextInput > div > div > input {
            background-color: white !important;
            color: black !important;
            border: 1px solid #004578 !important;
            height: 32px !important;
        }
        .stButton > button {
            background-color: #004578;
            color: white;
            font-weight: bold;
            height: 2.5rem;
            width: 100%;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div style="background-color: #f3f5f7; height: 120vh; width: 100%; position: fixed; top: 0; left: 0; z-index: -1;"></div>', unsafe_allow_html=True)
    st.write("<br><br><br><br><br><br><br><br>", unsafe_allow_html=True)
    
    _, col_login, _ = st.columns([1.6, 1, 1.6])
    
    with col_login:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        if os.path.exists("assets/logo.webp"): 
            st.image("assets/logo.webp", width=130)
        
        st.markdown("<h1 class='login-title'>CYGNUS HUB</h1>", unsafe_allow_html=True)
        
        # Usamos nombres de clave únicos para evitar conflictos de cache
        u = st.text_input("User", key="user_web_final", label_visibility="collapsed", placeholder="Usuario")
        p = st.text_input("Pass", type="password", key="pass_web_final", label_visibility="collapsed", placeholder="Contraseña")
        
        if st.button("INGRESAR"):
            # Aquí llamamos a la misma función que pasó el test de consola
            res = login_user(u, p)
            if res:
                st.session_state.logged_in = True
                st.session_state.user_name = res[0]
                st.session_state.user_rol = res[1]
                st.session_state.user_off = res[2]
                st.rerun()
            else:
                st.error("Credenciales incorrectas")
        st.markdown('</div>', unsafe_allow_html=True)
