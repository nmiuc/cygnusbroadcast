path = '/home/nmiuc/ssll/cbh/hub/main.py'
with open(path, 'r') as f:
    content = f.read()

# Lógica para contar cuántos son de Lista Negra
count_logic = """
            l_blacklist = [e for e in l_errs if e.get("Motivo") == "Lista Negra (DETENER)"]
            l_otros_errs = [e for e in l_errs if e.get("Motivo") != "Lista Negra (DETENER)"]
            
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Válidos", len(l_final))
            c2.metric("Duplicados", len(l_dups))
            c3.metric("Bajas (Blacklist)", len(l_blacklist))
            c4.metric("Errores", len(l_otros_errs))
"""

# Inyectamos los métricos y el nuevo expander
content = re.sub(r'c1, c2, c3 = st\.columns\(3\).*?c3\.metric\("Errores", len\(l_errs\)\)', count_logic, content, flags=re.DOTALL)

# Añadimos el desplegable de Blacklist antes del de Errores
expander_blacklist = """
            if l_blacklist:
                with st.expander(f"Ver {len(l_blacklist)} números en Lista Negra"):
                    st.dataframe(pd.DataFrame(l_blacklist).astype(str), hide_index=True)
            
            if l_otros_errs:"""

content = content.replace('if l_errs:', expander_blacklist)

with open(path, 'w') as f:
    f.write(content)
