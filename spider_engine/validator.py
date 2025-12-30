import re
import pandas as pd

def clean_us_phone(phone):
    if pd.isna(phone) or str(phone).strip().lower() in ['nan', 'none', '']:
        return None, "Vacio"
    phone_str = str(phone).split('.')[0]
    digits = re.sub(r'\D', '', phone_str)
    if len(digits) == 10: return f"+1{digits}", None
    elif len(digits) == 11 and digits.startswith('1'): return f"+{digits}", None
    return None, f"Digitos: {len(digits)}"

def process_file_logic(df):
    results = {"validos": [], "duplicados": [], "invalidos": []}
    seen = {}
    cols = [str(c).lower() for c in df.columns]
    
    # Identificar columnas
    col_tel = df.columns[cols.index(next((c for c in cols if 'tel' in c or 'phone' in c), cols[0]))]
    col_nom = df.columns[cols.index(next((c for c in cols if 'nom' in c or 'client' in c), cols[0]))]
    
    # Verificar si existe una columna de apellido
    col_ape = None
    if any('ape' in c or 'last' in c for c in cols):
        col_ape = df.columns[cols.index(next((c for c in cols if 'ape' in c or 'last' in c)))]

    for _, row in df.iterrows():
        raw_val = row.get(col_tel, '')
        phone, error = clean_us_phone(raw_val)
        
        nombre = str(row.get(col_nom, 'CLIENTE')).upper()
        apellido = str(row.get(col_ape, '')) if col_ape else ""
        
        # Crear el item con el orden solicitado
        item = {
            "Nombre": nombre,
            "Apellido": apellido.upper(),
            "Telefono": phone if phone else str(raw_val)
        }
        
        if not phone:
            item["Motivo"] = error
            results["invalidos"].append(item)
        elif phone in seen:
            item["Original"] = seen[phone]
            results["duplicados"].append(item)
        else:
            seen[phone] = nombre
            results["validos"].append(item)
    return results
