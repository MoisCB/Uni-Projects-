from collections import defaultdict
import re
from datetime import datetime

# Patrón para capturar mensajes del archivo
PATRON_MENSAJE = r"(\d{1,2}/\d{1,2}/\d{4}), (\d{1,2}:\d{2})\s?([ap])\.?\s?m\. - ([^:]+):"

def procesar_chat(archivo_chat):
    """
    Procesa un archivo de chat y organiza los mensajes en orden cronológico.
    """
    mensajes = []
    try:
        with open(archivo_chat, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                coincidencia = re.match(PATRON_MENSAJE, linea)
                if coincidencia:
                    fecha = coincidencia.group(1)  # Fecha (dd/mm/yyyy)
                    hora = coincidencia.group(2)  # Hora (hh:mm)
                    am_pm = coincidencia.group(3)  # "a" o "p"
                    persona = coincidencia.group(4)  # Remitente
                    if validar_fecha(fecha):
                        # Convertir "a" o "p" a "AM" o "PM"
                        am_pm = "AM" if am_pm == "a" else "PM"
                        # Convertir fecha y hora a datetime
                        fecha_hora = datetime.strptime(f"{fecha} {hora} {am_pm}", "%d/%m/%Y %I:%M %p")
                        mensajes.append((fecha_hora, persona))
        return mensajes
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{archivo_chat}'.")
        return []

def validar_fecha(fecha):
    """
    Verifica si una fecha está en formato dd/mm/yyyy.
    """
    try:
        datetime.strptime(fecha, "%d/%m/%Y")
        return True
    except ValueError:
        return False

def calcular_mensajes_y_tiempos_mayores(mensajes):
    """
    Calcula los mensajes enviados y los tiempos mayores de respuesta por bloques horarios.
    """
    mensajes_por_dia = defaultdict(lambda: defaultdict(int))
    tiempos_mayores_respuesta = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

    for i in range(1, len(mensajes)):
        tiempo_actual, persona_actual = mensajes[i]
        tiempo_anterior, persona_anterior = mensajes[i - 1]
        fecha_actual = tiempo_actual.date()

        # Determinar el bloque horario (AM/PM)
        if tiempo_actual.strftime("%p") == "AM":
            bloque = "12AM a 11:59AM"
        else:
            bloque = "12PM a 11:59PM"

        # Incrementar el conteo de mensajes enviados por persona
        mensajes_por_dia[fecha_actual][persona_actual] += 1

        # Calcular tiempos mayores si es un intercambio entre diferentes personas
        if persona_actual != persona_anterior:
            intervalo = (tiempo_actual - tiempo_anterior).total_seconds() / 60  # En minutos
            tiempos_mayores_respuesta[fecha_actual][bloque][persona_actual].append(intervalo)

    # Identificar los tiempos mayores de respuesta
    for fecha, bloques in tiempos_mayores_respuesta.items():
        for bloque, personas in bloques.items():
            for persona, intervalos in personas.items():
                if intervalos:
                    # Ordenar y tomar los 8 intervalos más largos
                    tiempos_mayores_respuesta[fecha][bloque][persona] = sorted(intervalos, reverse=True)[:10]

    return mensajes_por_dia, tiempos_mayores_respuesta

def mostrar_resultados(mensajes_por_dia, tiempos_mayores_respuesta):
    """
    Muestra los resultados en consola: mensajes enviados por día y los tiempos mayores de respuesta,
    ordenando los nombres de los remitentes alfabéticamente.
    """
    print("Resultados del análisis de mensajes:")
    for fecha, personas in mensajes_por_dia.items():
        fecha_formateada = fecha.strftime("%d de %B")
        print(f"{fecha_formateada}:")
        
        # Ordenar personas alfabéticamente por nombre
        for persona in sorted(personas.keys()):
            conteo = personas[persona]
            print(f"  {persona}: Envío {conteo} mensajes")

        # Mostrar los tiempos mayores de respuesta
        print("\nTiempo Mayor de Respuesta:")
        for bloque, datos in tiempos_mayores_respuesta[fecha].items():
            print(f"{bloque}:")
            for persona, tiempos in datos.items():
                if tiempos:
                    print(f"  {persona}: Respuestas más tardías (en minutos): {', '.join(f'{t:.2f}' for t in tiempos)}")
                else:
                    print(f"  {persona} No tiene tiempos mayores registrados.")
        print("-" * 50)

def main():
    # Solicitar al usuario el archivo de chat
    archivo_chat = input("Introduce el nombre del archivo de chat: ").strip()
    mensajes = procesar_chat(archivo_chat)
    if mensajes:
        mensajes_ordenados = sorted(mensajes, key=lambda x: x[0])
        mensajes_por_dia, tiempos_mayores_respuesta = calcular_mensajes_y_tiempos_mayores(mensajes_ordenados)
        mostrar_resultados(mensajes_por_dia, tiempos_mayores_respuesta)

if __name__ == "__main__":
    main()
