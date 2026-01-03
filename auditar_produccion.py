import difflib
import subprocess
import sys

# 1. El código que me acabas de pasar (Tu Verdad en Git)
codigo_git = """import spider_engine.spider as spider
import streamlit as st
import pandas as pd
import sys
import os
import importlib
uploaded_file = None
from auth import show_login

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import spider_engine.database as db

st.set_page_config(page_title="Cygnus Hub", layout="wide")

st.markdown("<style>header {visibility: hidden;} .stApp {margin-top: -100px !important; background-color: #f3f5f7;}</style>", unsafe_allow_html=True)

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'lista_procesada' not in st.session_state:
    st.session_state.lista_procesada = []

if not st.session_state.logged_in:
    show_login()
else:
    with st.sidebar:
        logo_path = os.path.expanduser("~/ssll/cbh/hub/assets/logo.webp")
        if os.path.exists(logo_path): st.image(logo_path, width=200)
        
        st.markdown("---")
        # Blindaje Wilmer: Control de acceso por Rol
        u_rol = str(st.session_state.get("user_rol", "VIEWER")).strip().upper()
        opciones = ["Lanzar Campaña"]
        if u_rol == "ADMINISTRADOR":
            opciones.append("Configuración")
        
        menu = st.radio("MENÚ PRINCIPAL", opciones, index=0)
        st.markdown("---")
        
        if menu == "Lanzar Campaña":
            # Cargamos las cuentas para el selector del emisor
            # Mapeo profesional: Nombre -> Numero
            data_acc = db.get_all_accounts_full()
            dict_emisores = {f"{acc['name']} ({acc['phone']})": acc['phone'] for acc in data_acc} if data_acc else {}
            emisor_visual = st.selectbox("📱 Seleccionar Emisor", options=list(dict_emisores.keys()) if dict_emisores else ["No hay cuentas"])
            tel_sel = dict_emisores.get(emisor_visual)
            
            video_url = st.text_input("URL Video")
            if video_url: st.video(video_url.strip())
            mensaje = st.text_area("Cuerpo del Mensaje", height=300)
            uploaded_file = st.file_uploader("Subir Destinatarios", type=["csv", "xlsx"])
            btn_enviar = st.button("🚀 INICIAR CAMPAÑA", use_container_width=True)

    if menu == "Lanzar Campaña":
        st.title("CygnusBroadcast")
        if uploaded_file:
            
            df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
            
            # --- CANDADO DE SEGURIDAD WILMER ---
            u_rol = st.session_state.get('user_rol', 'VIEWER')
            u_off = st.session_state.get('user_off', '')
            
            if u_rol == 'OPERADOR' and u_off:
                total_inicial = len(df)
                # Filtramos el DataFrame antes de cualquier otra operación
                df = df[df['Oficina'].astype(str).str.upper() == str(u_off).upper()]
                descartados = total_inicial - len(df)
                if descartados > 0:
                    st.warning(f"🛡️ Seguridad: Se han filtrado {descartados} registros ajenos a tu oficina ({u_off}).")
            # -----------------------------------
            
            # Previsualización aislada (Wilmer)
            lista, l_dups, l_errs = [], [], []
            st.session_state.lista_procesada = lista

            st.subheader("Monitor de Campaña")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total", len(df))
            col2.metric("Estado", "Vista Previa")
            col3.metric("Registros", len(df))
            col4.metric("Descartados", len(l_errs))
            
            cols_mostrar = [c for c in ["Nombre", "Apellido", "Telefono", "Oficina", "Motivo"] if c in df.columns]
            st.dataframe(df[cols_mostrar].astype(str), use_container_width=True, hide_index=True)
            
            if btn_enviar:
                if not video_url or not mensaje:
                    st.error('❌ Falta video o mensaje.')
                elif tel_sel == 'No hay cuentas':
                    st.error('❌ Debes configurar una cuenta primero.')
                else:
                    with st.spinner('Procesando datos y enviando...'):
                        # Guardado real solo al confirmar
                        lista_final, _, _ = db.save_and_cross_data('Campaña ' + u_off, df.to_dict('records'))
                        msg_final = f'{mensaje}' + chr(10) + chr(10) + 'Para detener estos mensajes, responda: DETENER'
                        placeholder = st.empty()
                        # Obtener token dinámico del emisor seleccionado
                        acc_info = db.get_account_info(tel_sel)
                        token_actual = acc_info[0] if acc_info else None
                        if token_actual:
                            import time
                            barra = st.progress(0)
                            txt_est = st.empty()
                            for i, d in enumerate(lista_final):
                                txt_est.text(f'🚀 Enviando {i+1}/{len(lista_final)} -> {d["numero"]}')
                                try:
                                    spider.main(d['numero'], msg_final, video_url, token_actual)
                                    time.sleep(6)
                                except Exception as e: st.warning(f'⚠️ Error en {d["numero"]}: {e}')
                                barra.progress((i + 1) / len(lista_final))
                            st.success('✅ ¡Campaña completada!')
                        else: st.error('❌ No se encontró el Token para este emisor.')
    elif menu == "Configuración":
        st.title("Configuración del Sistema")
        tab_bajas, tab_api, tab_users = st.tabs(["Gestión de Exclusiones", "Credenciales", "Usuarios y Roles"])
        
        with tab_bajas:
            st.subheader("Lista de Números Excluidos")
            try:
                conn = db.get_db_connection()
                if conn:
                    df_bl = pd.read_sql("SELECT numero, fecha_baja FROM blacklist ORDER BY fecha_baja DESC", conn)
                    conn.close()
                    if not df_bl.empty:
                        df_bl["Seleccionar"] = False
                        df_bl = df_bl[["Seleccionar", "numero", "fecha_baja"]]
                        edited_df = st.data_editor(df_bl, hide_index=True, use_container_width=True)
                        
                        if st.button("🔄 Reincorporar Seleccionados"):
                            seleccionados = edited_df[edited_df["Seleccionar"] == True]["numero"].tolist()
                            if seleccionados:
                                if db.delete_from_blacklist(seleccionados):
                                    st.success(f"✅ {len(seleccionados)} números reincorporados exitosamente.")
                                    st.rerun()
                                else:
                                    st.error("❌ Error al intentar eliminar de la lista.")
                            else:
                                st.warning("⚠️ Por favor, selecciona al menos un número.")

                    else: st.info("No hay exclusiones registradas.")
            except Exception as e: st.error(f"Error: {e}")

        with tab_api:
            st.subheader('🛡️ Gestión de Cuentas Wasender')
            data_acc = db.get_all_accounts_full()
            if data_acc:
                df_view = pd.DataFrame(data_acc)
                df_view = df_view[['name', 'phone', 'key', 'phone']].copy()
                df_view['key'] = df_view['key'].apply(lambda x: f'{str(x)[:4]}****{str(x)[-4:]}' if len(str(x)) > 8 else '****')
                df_view.columns = ['Cuenta', 'Número', 'API Key', 'Session ID']
                st.table(df_view)
                st.markdown('---')
                opciones_edit = {f"{acc['name']} ({acc['phone']})": acc for acc in data_acc}
                tel_config = st.selectbox('📞 Seleccionar Cuenta para editar:', options=['Seleccione...'] + list(opciones_edit.keys()))
                if tel_config != 'Seleccione...':
                    acc_sel = opciones_edit[tel_config]
                    st.info(f'**Editando:** {tel_config}')
            with st.expander("➕ AGREGAR / ACTUALIZAR CUENTA"):
                n_tel = st.text_input("Número (+...)")
                n_key = st.text_input("API Key", type="password")
                n_sid = st.text_input("ID Sesión (Opcional, se genera sid_numero si queda vacío)", value="")
                if st.button("🚀 Guardar Configuración"):
                    if n_tel and n_key:
                        db.save_account_config(n_tel, n_key, n_sid)
                        st.success("✅ Cuenta guardada correctamente.")
                        st.rerun()


        
        with tab_users:
            st.subheader('👥 Gestión de Usuarios')
            st.markdown('<style>.stTextInput>div>div>input, .stSelectbox>div>div>div {background-color: white !important; color: black !important;}</style>', unsafe_allow_html=True)
            
            u_data = db.get_all_users()
            if u_data:
                df_u = pd.DataFrame(u_data, columns=['Usuario', 'Nombre', 'Rol', 'Oficina'])
                st.dataframe(df_u, use_container_width=True, hide_index=True)
            
            # Línea de control modesta
            c_mod1, c_mod2 = st.columns([1, 3])
            show_add = c_mod1.button("➕ Agregar", use_container_width=True)
            user_to_manage = c_mod2.selectbox("🔍 Gestionar usuario existente:", [u[0] for u in u_data if u[0] != 'admin'], index=None, placeholder="Seleccione para editar o eliminar...", key="gestor_u")

            # --- LÓGICA: AGREGAR NUEVO ---
            if show_add:
                st.session_state.modo_usuario = 'crear'
            if user_to_manage:
                st.session_state.modo_usuario = 'gestionar'

            if 'modo_usuario' in st.session_state:
                st.markdown("---")
                
                # FORMULARIO DE CREACIÓN
                if st.session_state.modo_usuario == 'crear':
                    st.info("📝 Registro de Nuevo Usuario")
                    c1, c2 = st.columns(2)
                    nu = c1.text_input("Usuario (Login)")
                    np = c2.text_input("Contraseña", type="password")
                    nn = c1.text_input("Nombre Completo")
                    
                    off_list = ['DELAWARE', 'FLORIDA', 'MANASSAS', 'NORFOLK', 'SPRINGFIELD', 'WOODBRIDGE', 'TODAS']
                    rol_list = ['ADMINISTRADOR', 'OPERADOR', 'VIEWER']
                    
                    nr = c2.selectbox("Rol", rol_list)
                    no = st.selectbox("Oficina", off_list)
                    
                    if st.button("💾 Guardar Nuevo Usuario"):
                        if nu and np and nn and nr and no:
                            if db.save_user(nu, np, nn, nr, no):
                                st.success(f"✅ Usuario {nu} creado.")
                                del st.session_state.modo_usuario
                                st.rerun()
                        else:
                            st.error("⚠️ Todos los campos son obligatorios.")

                # FORMULARIO DE GESTIÓN (EDITAR/ELIMINAR)
                elif st.session_state.modo_usuario == 'gestionar' and user_to_manage:
                    u_info = [u for u in u_data if u[0] == user_to_manage][0]
                    st.warning(f"🛠️ Gestionando a: **{user_to_manage}**")
                    
                    col_btn1, col_btn2, col_btn3 = st.columns(3)
                    
                    if col_btn1.button("🔑 Clave", use_container_width=True):
                        st.session_state.sub_accion = 'pass'
                    
                    if col_btn2.button("✏️ Perfil", use_container_width=True):
                        st.session_state.sub_accion = 'perfil'
                    
                    if col_btn3.button("🗑️ Eliminar", use_container_width=True):
                        if db.delete_user(user_to_manage):
                            st.success(f"🚫 {user_to_manage} eliminado.")
                            if 'modo_usuario' in st.session_state: del st.session_state.modo_usuario
                            if 'gestor_u' in st.session_state: del st.session_state.gestor_u
                            st.rerun()

                    
                    if st.session_state.get('sub_accion') == 'perfil':
                        st.markdown("---")
                        st.info(f"📋 Editando Perfil de {user_to_manage}")
                        u_info = [u for u in u_data if u[0] == user_to_manage][0]
                        
                        off_list = ['DELAWARE', 'FLORIDA', 'MANASSAS', 'NORFOLK', 'SPRINGFIELD', 'WOODBRIDGE', 'TODAS']
                        rol_list = ['ADMINISTRADOR', 'OPERADOR', 'VIEWER']
                        
                        c_ed1, c_ed2 = st.columns(2)
                        # Pre-seleccionamos los valores actuales
                        new_r = c_ed1.selectbox("Nuevo Rol", rol_list, index=rol_list.index(u_info[2]) if u_info[2] in rol_list else 0)
                        new_o = c_ed2.selectbox("Nueva Oficina", off_list, index=off_list.index(u_info[3]) if u_info[3] in off_list else 0)
                        
                        if st.button("💾 Actualizar Perfil"):
                            # Usamos la contraseña vacía "" porque el motor ya sabe mantener la anterior
                            if db.save_user(user_to_manage, "", u_info[1], new_r, new_o):
                                st.success("✅ Perfil actualizado.")
                                for key in ['modo_usuario', 'gestor_u', 'sub_accion']:
                                    if key in st.session_state: del st.session_state[key]
                                st.rerun()

                    if st.session_state.get('sub_accion') == 'pass':
                        st.markdown("---")
                        cp1, cp2 = st.columns(2)
                        p1 = cp1.text_input("Nueva Contraseña", type="password")
                        p2 = cp2.text_input("Confirmar Contraseña", type="password")
                        
                        
                        if st.button("✅ Confirmar Cambio de Clave"):
                            if p1 == p2 and p1:
                                if db.save_user(user_to_manage, p1, u_info[1], u_info[2], u_info[3]):
                                    st.success(f"✅ Contraseña de {user_to_manage} actualizada con éxito.")
                                    if 'sub_accion' in st.session_state: del st.session_state.sub_accion
                                    if 'modo_usuario' in st.session_state: del st.session_state.modo_usuario
                                    if 'gestor_u' in st.session_state: del st.session_state.gestor_u
                                    st.rerun()
                            else:
                                st.error("❌ Las contraseñas no coinciden o están vacías.")



st.markdown("<center style='opacity:0.6; font-size: 0.85rem;'>© 2025 Cygnus, Robots & Humans, LLC</center>", unsafe_allow_html=True)"""

# 2. Obtenemos el código REAL que está en el contenedor
try:
    codigo_produccion = subprocess.check_output(['docker', 'exec', 'cbh_hub', 'cat', '/app/app.py'], text=True)
except Exception as e:
    print(f"❌ Error al leer Docker: {e}")
    sys.exit(1)

# 3. Comparación línea por línea
git_lines = codigo_git.splitlines(keepends=True)
prod_lines = codigo_produccion.splitlines(keepends=True)

diff = difflib.unified_diff(
    prod_lines, 
    git_lines, 
    fromfile='Producción (Docker LIVE)', 
    tofile='Lo que pegaste (Git)', 
    lineterm=''
)

diferencias = list(diff)

if not diferencias:
    print("\n✅ EXCELENTE: El código que pegaste es 100% IGUAL al que está en producción.")
else:
    print("\n⚠️ SE ENCONTRARON DIFERENCIAS:")
    for line in diferencias:
        print(line.strip())

