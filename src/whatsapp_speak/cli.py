import sys
import os
import logging
import io

# Configurar stdout para UTF-8 en Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from whatsapp_speak.core import agrupar_mensajes_generator, contar_por_remitente_from_generator, obtener_rango_fecha
from whatsapp_speak.contacts import load_contacts_from_env, resolve_remitentes_generator

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def _procesar_archivo(archivo, contactos_map, inicio=None, fin=None):
    try:
        with open(archivo, 'r', encoding='utf-8') as f:
            mensajes = agrupar_mensajes_generator(f)
            mensajes = resolve_remitentes_generator(mensajes, contactos_map)
            conteo = contar_por_remitente_from_generator(mensajes, inicio, fin)
        return conteo
    except UnicodeDecodeError as e:
        logger.error(f"Error de codificación en {archivo}: {e}")
        logger.info("Reintentando con codificación UTF-8 más permisiva...")
        with open(archivo, 'r', encoding='utf-8', errors='replace') as f:
            mensajes = agrupar_mensajes_generator(f)
            mensajes = resolve_remitentes_generator(mensajes, contactos_map)
            conteo = contar_por_remitente_from_generator(mensajes, inicio, fin)
        logger.warning("Algunos caracteres fueron reemplazados. Verifica la integridad de los datos.")
        return conteo

def mostrar_resultados(conteo_usuarios, etiqueta, tipo):
    if not conteo_usuarios:
        print("No se encontraron mensajes en el período seleccionado.")
        return
    usuarios_ordenados = sorted(conteo_usuarios.items(), key=lambda x: x[1], reverse=True)
    total = sum(v for _, v in usuarios_ordenados) if usuarios_ordenados else 0
    top_20 = usuarios_ordenados[:20]

    if tipo == "todos":
        print("\n🏆 Top 20 personas que más han hablado en todos los tiempos:")
    elif tipo == "mes":
        print(f"\n📅 Top 20 personas que más hablaron en {etiqueta}:")
    elif tipo == "año":
        print(f"\n📆 Top 20 personas que más hablaron en el año {etiqueta}:")

    for i, (usuario, mensajes) in enumerate(top_20, start=1):
        porcentaje = (mensajes / total) * 100 if total else 0
        medalla = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        print(f"{medalla} {usuario}: {mensajes} mensajes ({porcentaje:.1f}%)")

def mostrar_menos_hablador(conteo_usuarios, etiqueta):
    if not conteo_usuarios:
        print("No se encontraron mensajes en el período seleccionado.")
        return
    usuarios_ordenados = sorted(conteo_usuarios.items(), key=lambda x: x[1])
    minimo = usuarios_ordenados[0][1]
    menos_habladores = [(u, c) for u, c in usuarios_ordenados if c == minimo]
    if len(menos_habladores) == 1:
        usuario, cuenta = menos_habladores[0]
        print(f"\n🔇 Menos hablador en {etiqueta}: {usuario} con {cuenta} mensajes")
    else:
        print(f"\n🔇 Empate - menos habladores en {etiqueta} ({minimo} mensajes):")
        for usuario, cuenta in menos_habladores:
            print(f" - {usuario}")

def mostrar_menu():
    print("\n--- Análisis de WhatsApp ---")
    print("1. Top de todos los tiempos")
    print("2. Top del mes pasado")
    print("3. Top del mes actual")
    print("4. Top del año actual")
    print("5. Top del año pasado")
    print("6. Menos hablador (todos los tiempos)")
    print("7. Menos hablador (mes pasado)")
    print("8. Menos hablador (mes actual)")
    print("9. Menos hablador (año actual)")
    print("10. Menos hablador (año pasado)")
    print("11. Salir")

OPCIONES = {
    "1": ("todos", "todos", "top"),
    "2": ("mes_anterior", "mes", "top"),
    "3": ("mes_actual", "mes", "top"),
    "4": ("año_actual", "año", "top"),
    "5": ("año_anterior", "año", "top"),
    "6": ("todos", "todos", "menos"),
    "7": ("mes_anterior", "mes", "menos"),
    "8": ("mes_actual", "mes", "menos"),
    "9": ("año_actual", "año", "menos"),
    "10": ("año_anterior", "año", "menos"),
}

def main():
    archivo = None
    if len(sys.argv) > 1 and sys.argv[1].strip():
        archivo = sys.argv[1].strip()
    else:
        archivo = os.environ.get('CHAT_FILE', 'chat.txt')

    if not os.path.isfile(archivo):
        print(f"No se encontró el archivo de chat: {archivo}")
        print("Especifica el archivo mediante la variable de entorno CHAT_FILE o pasando el nombre como argumento: python main.py <archivo>")
        sys.exit(1)

    contactos_map = load_contacts_from_env('contact.csv')

    while True:
        mostrar_menu()
        opcion = input("Selecciona una opción (1-11): ")

        if not opcion.isdigit() or int(opcion) < 1 or int(opcion) > 11:
            print("Opción no válida. Intenta de nuevo.")
            continue

        if opcion == "11":
            print("Saliendo del programa...")
            break

        if opcion not in OPCIONES:
            print("Opción no válida. Intenta de nuevo.")
            continue

        tipo_rango, tipo_etiqueta, accion = OPCIONES[opcion]
        if tipo_rango == "todos":
            inicio, fin, nombre = None, None, "todos los tiempos"
        else:
            inicio, fin, nombre = obtener_rango_fecha(tipo_rango)

        conteo = _procesar_archivo(archivo, contactos_map, inicio, fin)

        if accion == "top":
            mostrar_resultados(conteo, nombre, tipo_etiqueta)
        elif accion == "menos":
            mostrar_menos_hablador(conteo, nombre)

if __name__ == "__main__":
    main()
