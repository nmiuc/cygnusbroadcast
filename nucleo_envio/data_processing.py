import pandas as pd
from datetime import datetime

def procesar_archivo(df, tel_col, c, conn):
    procesados = []
    errores = 0
    excluidos = 0
    
    try:
        # Cargar existentes para evitar duplicados
        c.execute("SELECT telefono FROM contactos")
        existentes = {row[0] for row in c.fetchall()}
        
        for index, row in df.iterrows():
            try:
                raw = str(row[tel_col])
                num = ''.join(c for c in raw if c.isdigit())
                
                if len(num) == 10:
                    final = '+1' + num
                elif len(num) == 11 and num.startswith('1'):
                    final = '+' + num
                else:
                    procesados.append({"original": raw, "final": "Error", "estado": "Formato no válido"})
                    errores += 1
                    continue
                
                if final in existentes:
                    procesados.append({"original": raw, "final": final, "estado": "Ya en DB"})
                    excluidos += 1
                else:
                    c.execute("""INSERT IGNORE INTO contactos 
                                 (telefono, apellido1, apellido2, nombre, segundo_nombre, direccion, oficina, fecha_import)
                                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                              (final, 
                               str(row[df.columns[0]]) if len(df.columns) > 0 else "",
                               str(row[df.columns[1]]) if len(df.columns) > 1 else "",
                               str(row[df.columns[2]]) if len(df.columns) > 2 else "",
                               str(row[df.columns[3]]) if len(df.columns) > 3 else "",
                               str(row[df.columns[6]]) if len(df.columns) > 6 else "",
                               str(row[df.columns[7]]) if len(df.columns) > 7 else "",
                               datetime.now()))
                    procesados.append({"original": raw, "final": final, "estado": "Importado"})
            
            except Exception as e:
                print(f"Error en fila {index}: {e}")
                errores += 1
                
        conn.commit()
        return procesados, errores, excluidos

    except Exception as e:
        print(f"Error general en procesamiento: {e}")
        return [], 0, 0
