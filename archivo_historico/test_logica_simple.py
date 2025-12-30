import sys

def mostrar_logica_automatica(numero_input):
    # 1. Limpiamos el número (quitamos +, espacios o guiones)
    numero_limpio = "".join(filter(str.isdigit, numero_input))
    
    # 2. Generamos el ID automático (Prefijo profesional + número)
    id_automatico = f"sid_{numero_limpio}"
    
    print("\n" + "="*40)
    print(f"📱 NÚMERO INGRESADO: {numero_input}")
    print(f"✨ ID DE SESIÓN GENERADO: {id_automatico}")
    print("="*40)
    print(f"\n💡 Resultado: Al guardar, el sistema usará '{id_automatico}'")
    print("   sin que tú tengas que escribirlo manualmente.")
    print("="*40 + "\n")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\nUso: python3 test_logica_simple.py <numero>")
        print("Ejemplo: python3 test_logica_simple.py +17572876271\n")
    else:
        mostrar_logica_automatica(sys.argv[1])
