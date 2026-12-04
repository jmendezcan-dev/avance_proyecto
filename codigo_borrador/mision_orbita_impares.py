# ============================================================
# Archivo: mision_orbita_impares.py
# Curso: SOFT-01 Principios de Programación 1 - Sección SCP0
# Integrantes: Nombre Apellido 1, Nombre Apellido 2, ...
# Fecha: 04/12/2026        Versión: 1.0
# Descripción: Rutinas impares del sistema integrado Misión Órbita
#              (1, 3, 5, 7, 9, 11, 13, 15 y 17).
# NOTA: este archivo solo reúne las rutinas impares. Para ejecutarlo
#       también hacen falta las rutinas auxiliares (registrarEvento,
#       leerEntero, mostrarMenu) y las pares (prepararMision,
#       autorizarLanzamiento, ejecutarExploracion, etc.).
# ============================================================


# ============================================================
# SECCIÓN A. CONSTANTES Y ESTRUCTURAS DE DATOS FIJAS
# ============================================================

# --- Reglas de combustible (unidades ficticias de misión) ---
CONSUMO_COMBUSTIBLE_DIA = 8
RESERVA_COMBUSTIBLE = 10

# --- Consumos diarios (coinciden con la fórmula de supervivencia 7.10) ---
CONSUMO_OXIGENO_TRIPULANTE = 2
CONSUMO_PROVISIONES_TRIPULANTE = 1
CONSUMO_ENERGIA_DIA = 5

# --- Reservas de recursos requeridos (reglas del Ejercicio 5) ---
RESERVA_OXIGENO = 5
RESERVA_PROVISIONES = 3
ENERGIA_EXPLORACION = 10

# --- Clasificación de riesgo ---
MARGEN_RIESGO_MODERADO = 10
RIESGO_BAJO = "BAJO"
RIESGO_MODERADO = "MODERADO"
RIESGO_CRITICO = "CRÍTICO"

# --- Estados posibles de la misión ---
ESTADO_PREPARADA = "Misión preparada."
ESTADO_AUTORIZADA = "Lanzamiento autorizado."
ESTADO_RECHAZADA = "Lanzamiento rechazado."
ESTADO_EN_VIAJE = "En viaje."
ESTADO_EN_DESTINO = "En destino."
ESTADO_FALLIDA = "Misión fallida."
ESTADO_REGRESO_POSIBLE = "Regreso posible."
ESTADO_VARADA = "Tripulación varada."

# --- Opciones del menú principal ---
OPCION_NINGUNA = 0
OPCION_PREPARAR = 1
OPCION_ESTADO = 2
OPCION_LANZAMIENTO = 3
OPCION_VIAJE = 4
OPCION_EXPLORACION = 5
OPCION_REGRESO = 6
OPCION_BITACORA = 7
OPCION_RESULTADOS = 8
OPCION_SALIR = 9
OPCION_DESTINOS = 10
OPCION_BUSCAR = 11
ENTRADA_INVALIDA = -1

# --- Actividades de exploración (sección D) ---
COSTO_ENERGIA_ANALIZAR = 8
PUNTOS_ANALIZAR = 10
COSTO_ENERGIA_MUESTRA = 12
COSTO_PROVISIONES_MUESTRA = 2
PUNTOS_MUESTRA = 20
COSTO_ENERGIA_OBSERVACION = 5
PUNTOS_OBSERVACION = 8

# --- Destinos: tupla (información fija) + diccionario (datos por destino) ---
DESTINOS_NOMBRES = ("Luna", "Marte", "Europa")
DESTINOS_INFO = {
    "Luna": {"nombre": "Luna", "diasIda": 3, "diasRegreso": 3, "valorCientifico": 30},
    "Marte": {"nombre": "Marte", "diasIda": 5, "diasRegreso": 5, "valorCientifico": 60},
    "Europa": {"nombre": "Europa", "diasIda": 7, "diasRegreso": 7, "valorCientifico": 90},
}


# ============================================================
# SECCIÓN C. RUTINAS IMPARES
# ============================================================

# ------------------------------------------------------------
# DIAGRAMA 1. main() / menú principal
# ------------------------------------------------------------
def main():
    """
    Propósito: controla el menú principal y coordina las demás rutinas; el orden
               de las operaciones se controla mediante el estado de la misión.
    Parámetros: ninguno.
    Retorna: None.
    """
    # Inicialización: aún no existe misión preparada.
    mision = None
    opcion = OPCION_NINGUNA

    # Ciclo principal: se repite hasta que el usuario elija salir.
    while opcion != OPCION_SALIR:
        mostrarMenu()
        opcion = leerEntero("Seleccione una opción: ")

        if opcion == OPCION_SALIR:
            print("Programa finalizado.")
        elif opcion == OPCION_PREPARAR:
            mision = prepararMision(DESTINOS_NOMBRES, DESTINOS_INFO)
        elif opcion == OPCION_DESTINOS:
            consultarDestinos(DESTINOS_NOMBRES, DESTINOS_INFO)
        elif opcion == OPCION_BUSCAR:
            nombreBuscado = input("Nombre del destino a buscar: ")
            buscarDestino(nombreBuscado, DESTINOS_NOMBRES, DESTINOS_INFO)
        elif opcion >= OPCION_ESTADO and opcion <= OPCION_RESULTADOS and mision is None:
            # Regla de operación: no hay nada que consultar o ejecutar sin misión.
            print("Primero debe preparar una misión (opción 1).")
        elif opcion == OPCION_ESTADO:
            mostrarEstadoMision(mision)
        elif opcion == OPCION_LANZAMIENTO:
            if mision["estado"] == ESTADO_PREPARADA:
                mision["riesgo"] = clasificarRiesgo(mision)
                print("Nivel de riesgo de la misión:", mision["riesgo"])
                autorizarLanzamiento(mision)
            else:
                print("El lanzamiento ya fue evaluado. Estado actual:", mision["estado"])
        elif opcion == OPCION_VIAJE:
            if mision["destinoAlcanzado"]:
                print("La misión ya llegó a su destino; no se puede iniciar otro viaje.")
            elif mision["estado"] != ESTADO_AUTORIZADA:
                print("No se puede viajar: el lanzamiento no ha sido autorizado.")
            else:
                simularViaje(mision)
        elif opcion == OPCION_EXPLORACION:
            if not mision["destinoAlcanzado"]:
                print("No se puede explorar: la nave todavía no ha alcanzado el destino.")
            else:
                ejecutarExploracion(mision)
                # Regla de operación: tras explorar se verifica de nuevo el regreso.
                verificarRegreso(mision)
        elif opcion == OPCION_REGRESO:
            if not mision["destinoAlcanzado"]:
                print("No se puede verificar el regreso: la nave no ha alcanzado el destino.")
            else:
                verificarRegreso(mision)
        elif opcion == OPCION_BITACORA:
            mostrarBitacora(mision["bitacora"])
        elif opcion == OPCION_RESULTADOS:
            mostrarResultadosCientificos(mision["puntuaciones"])
            mostrarResumenFinal(mision)
        else:
            print("Opción inválida. Ingrese un número del menú.")


# ------------------------------------------------------------
# DIAGRAMA 3. seleccionarDestino()
# ------------------------------------------------------------
def seleccionarDestino(nombresDestinos, infoDestinos):
    """
    Propósito: permite elegir un destino y devuelve la información asociada.
    Parámetros: nombresDestinos (tuple) nombres de los destinos disponibles;
                infoDestinos (dict) datos de cada destino indexados por nombre.
    Retorna: dict con nombre, diasIda, diasRegreso y valorCientifico del destino.
    """
    destino = None

    # Se repite hasta que el usuario elija una opción válida.
    while destino is None:
        print("\nDESTINOS DISPONIBLES")
        posicion = 0
        while posicion < len(nombresDestinos):
            nombre = nombresDestinos[posicion]
            print(str(posicion + 1) + ". " + nombre + " (" + str(infoDestinos[nombre]["diasIda"]) + " días de viaje)")
            posicion = posicion + 1

        opcion = leerEntero("Seleccione el destino: ")

        if opcion >= 1 and opcion <= len(nombresDestinos):
            nombreElegido = nombresDestinos[opcion - 1]
            # Se copia el diccionario para no alterar la constante global.
            destino = dict(infoDestinos[nombreElegido])
        else:
            print("Opción de destino no válida.")

    return destino


# ------------------------------------------------------------
# DIAGRAMA 5. calcularRecursosRequeridos()
# ------------------------------------------------------------
def calcularRecursosRequeridos(tripulantes, diasIda):
    """
    Propósito: calcula oxígeno, energía y provisiones requeridos para el viaje de ida,
               incluyendo la reserva definida para cada recurso.
    Parámetros: tripulantes (int) cantidad de tripulantes; diasIda (int) duración del
                viaje de ida en días.
    Retorna: tupla (oxigenoRequerido: int, energiaRequerida: int, provisionesRequeridas: int).
    """
    oxigenoRequerido = tripulantes * diasIda * CONSUMO_OXIGENO_TRIPULANTE + RESERVA_OXIGENO
    energiaRequerida = diasIda * CONSUMO_ENERGIA_DIA + ENERGIA_EXPLORACION
    provisionesRequeridas = tripulantes * diasIda * CONSUMO_PROVISIONES_TRIPULANTE + RESERVA_PROVISIONES
    return (oxigenoRequerido, energiaRequerida, provisionesRequeridas)


# ------------------------------------------------------------
# DIAGRAMA 7. clasificarRiesgo()
# ------------------------------------------------------------
def clasificarRiesgo(mision):
    """
    Propósito: clasifica la misión como riesgo crítico, moderado o bajo según los
               recursos disponibles y requeridos. Primero se evalúa lo crítico.
    Parámetros: mision (dict) estado de la misión con recursos disponibles y requeridos.
    Retorna: str, uno de RIESGO_CRITICO, RIESGO_MODERADO o RIESGO_BAJO.
    """
    # Un recurso insuficiente hace crítica la misión sin evaluar más condiciones.
    if (mision["combustible"] < mision["combustibleRequerido"]
            or mision["oxigeno"] < mision["oxigenoRequerido"]
            or mision["energia"] < mision["energiaRequerida"]
            or mision["provisiones"] < mision["provisionesRequeridas"]):
        riesgo = RIESGO_CRITICO
    else:
        # Todos alcanzan: se revisa cuánto sobra de cada recurso (el margen).
        margenCombustible = mision["combustible"] - mision["combustibleRequerido"]
        margenOxigeno = mision["oxigeno"] - mision["oxigenoRequerido"]
        margenEnergia = mision["energia"] - mision["energiaRequerida"]
        margenProvisiones = mision["provisiones"] - mision["provisionesRequeridas"]

        if (margenCombustible < MARGEN_RIESGO_MODERADO
                or margenOxigeno < MARGEN_RIESGO_MODERADO
                or margenEnergia < MARGEN_RIESGO_MODERADO
                or margenProvisiones < MARGEN_RIESGO_MODERADO):
            riesgo = RIESGO_MODERADO
        else:
            riesgo = RIESGO_BAJO

    return riesgo


# ------------------------------------------------------------
# DIAGRAMA 9. simularViaje()
# ------------------------------------------------------------
def simularViaje(mision):
    """
    Propósito: simula día por día el viaje de ida, descontando recursos y registrando
               cada día en la bitácora. Antes de cada día verifica que pueda cubrirse
               el consumo y que quede combustible para regresar.
    Parámetros: mision (dict) estado de la misión; se modifica con los recursos,
                los días transcurridos, el estado y la bitácora.
    Retorna: bool, True si la nave alcanzó el destino; False si el viaje se interrumpió.
    """
    diasViaje = mision["destino"]["diasIda"]
    consumoOxigenoDiario = mision["tripulantes"] * CONSUMO_OXIGENO_TRIPULANTE
    consumoProvisionesDiario = mision["tripulantes"] * CONSUMO_PROVISIONES_TRIPULANTE

    mision["estado"] = ESTADO_EN_VIAJE
    registrarEvento(mision, "Viaje iniciado hacia " + mision["destino"]["nombre"] + ".")

    # Variables de control del ciclo.
    diasCompletados = 0
    viajeInterrumpido = False

    while diasCompletados < diasViaje and not viajeInterrumpido:
        # Combustible necesario desde hoy: días que faltan de ida + regreso completo.
        combustibleNecesario = ((diasViaje - diasCompletados) * CONSUMO_COMBUSTIBLE_DIA
                                + mision["combustibleRegreso"])

        if (mision["combustible"] >= combustibleNecesario
                and mision["oxigeno"] >= consumoOxigenoDiario
                and mision["energia"] >= CONSUMO_ENERGIA_DIA
                and mision["provisiones"] >= consumoProvisionesDiario):
            # El día puede cubrirse: se descuentan los consumos diarios.
            mision["combustible"] = mision["combustible"] - CONSUMO_COMBUSTIBLE_DIA
            mision["oxigeno"] = mision["oxigeno"] - consumoOxigenoDiario
            mision["energia"] = mision["energia"] - CONSUMO_ENERGIA_DIA
            mision["provisiones"] = mision["provisiones"] - consumoProvisionesDiario
            diasCompletados = diasCompletados + 1
            mision["diasTranscurridos"] = mision["diasTranscurridos"] + 1
            registrarEvento(mision, "Día " + str(diasCompletados) + " completado.")
            print("Día", diasCompletados, "| Combustible:", mision["combustible"],
                  "| Oxígeno:", mision["oxigeno"],
                  "| Energía:", mision["energia"],
                  "| Provisiones:", mision["provisiones"])
        else:
            viajeInterrumpido = True

    if viajeInterrumpido:
        # Se identifican los recursos que impidieron completar el día.
        recursosInsuficientes = ""
        if mision["combustible"] < combustibleNecesario:
            recursosInsuficientes = recursosInsuficientes + "Combustible "
        if mision["oxigeno"] < consumoOxigenoDiario:
            recursosInsuficientes = recursosInsuficientes + "Oxígeno "
        if mision["energia"] < CONSUMO_ENERGIA_DIA:
            recursosInsuficientes = recursosInsuficientes + "Energía "
        if mision["provisiones"] < consumoProvisionesDiario:
            recursosInsuficientes = recursosInsuficientes + "Provisiones "

        mision["estado"] = ESTADO_FALLIDA
        registrarEvento(mision, "Viaje interrumpido en el día " + str(diasCompletados + 1)
                        + ": recursos insuficientes.")
        print("Viaje interrumpido en el día " + str(diasCompletados + 1) + ".")
        print("Recurso(s) insuficiente(s):", recursosInsuficientes)
        print("Días completados:", diasCompletados)
    else:
        mision["estado"] = ESTADO_EN_DESTINO
        mision["destinoAlcanzado"] = True
        registrarEvento(mision, mision["destino"]["nombre"] + " alcanzado.")
        print("La nave llegó al destino en", diasCompletados, "días.")
        print("Recursos restantes -> Combustible:", mision["combustible"],
              "| Oxígeno:", mision["oxigeno"],
              "| Energía:", mision["energia"],
              "| Provisiones:", mision["provisiones"])

    return mision["destinoAlcanzado"]


# ------------------------------------------------------------
# DIAGRAMA 11. verificarRegreso()
# ------------------------------------------------------------
def verificarRegreso(mision):
    """
    Propósito: determina si el combustible restante alcanza para el viaje de regreso.
               Si no alcanza, cambia el estado a tripulación varada y llama a
               calcularSupervivencia().
    Parámetros: mision (dict) estado de la misión; se modifica el estado, la bitácora,
                el combustible estimado tras el regreso y la supervivencia.
    Retorna: bool, True si el regreso es posible; False si la tripulación quedó varada.
    """
    if mision["combustible"] >= mision["combustibleRegreso"]:
        combustibleDespuesRegreso = mision["combustible"] - mision["combustibleRegreso"]
        mision["combustibleDespuesRegreso"] = combustibleDespuesRegreso
        mision["estado"] = ESTADO_REGRESO_POSIBLE
        registrarEvento(mision, "Combustible de regreso verificado.")
        print("Estado de regreso: REGRESO POSIBLE")
        print("Combustible disponible:", mision["combustible"])
        print("Combustible requerido para regresar:", mision["combustibleRegreso"])
        print("Combustible restante después del regreso:", combustibleDespuesRegreso)
        regresoPosible = True
    else:
        mision["estado"] = ESTADO_VARADA
        registrarEvento(mision, "Combustible de regreso insuficiente.")
        registrarEvento(mision, "Tripulación varada.")
        print("Estado de regreso: REGRESO NO POSIBLE")
        print("La tripulación ha quedado varada.")
        diasOxigeno, diasEnergia, diasProvisiones, diasSupervivencia, recursoCritico = calcularSupervivencia(
            mision["tripulantes"], mision["oxigeno"], mision["provisiones"], mision["energia"])
        mision["diasSupervivencia"] = diasSupervivencia
        mision["recursoCritico"] = recursoCritico
        registrarEvento(mision, "Supervivencia estimada: " + str(diasSupervivencia) + " días.")
        print("Días por oxígeno:", diasOxigeno)
        print("Días por energía:", diasEnergia)
        print("Días por provisiones:", diasProvisiones)
        print("Supervivencia estimada:", diasSupervivencia, "días")
        print("Recurso crítico:", recursoCritico)
        regresoPosible = False

    return regresoPosible


# ------------------------------------------------------------
# DIAGRAMA 13. consultarDestinos()
# ------------------------------------------------------------
def consultarDestinos(nombresDestinos, infoDestinos):
    """
    Propósito: recorre la tupla de destinos y muestra la información de cada uno.
    Parámetros: nombresDestinos (tuple) nombres de los destinos; infoDestinos (dict)
                datos de cada destino indexados por nombre.
    Retorna: int, cantidad de destinos mostrados.
    """
    cantidadMostrados = 0
    print("\nDestinos registrados:")

    # El contador cantidadMostrados también es la posición dentro de la tupla.
    while cantidadMostrados < len(nombresDestinos):
        nombre = nombresDestinos[cantidadMostrados]
        destino = infoDestinos[nombre]
        print("-", destino["nombre"], "| Ida:", destino["diasIda"], "días | Regreso:",
              destino["diasRegreso"], "días | Valor científico:", destino["valorCientifico"], "puntos")
        cantidadMostrados = cantidadMostrados + 1

    return cantidadMostrados


# ------------------------------------------------------------
# DIAGRAMA 15. mostrarEstadoMision()
# ------------------------------------------------------------
def mostrarEstadoMision(mision):
    """
    Propósito: muestra el estado actual de la misión sin modificarla.
    Parámetros: mision (dict o None) estado de la misión; None si aún no se preparó.
    Retorna: bool, True si se mostró una misión; False si no existe misión preparada.
    """
    if mision is None:
        print("No existe una misión preparada.")
        mostrada = False
    else:
        print("\n===== ESTADO DE LA MISIÓN =====")
        print("Misión:", mision["nombreMision"])
        print("Destino:", mision["destino"]["nombre"])
        print("Tripulantes:", mision["tripulantes"])
        print("Estado:", mision["estado"])
        print("Días transcurridos:", mision["diasTranscurridos"])
        print("Combustible:", mision["combustible"], "| Requerido para regresar:", mision["combustibleRegreso"])
        print("Oxígeno:", mision["oxigeno"], "| Energía:", mision["energia"],
              "| Provisiones:", mision["provisiones"])
        print("Puntos científicos:", mision["puntosCientificos"], "| Muestras:", mision["muestras"])
        mostrada = True

    return mostrada


# ------------------------------------------------------------
# DIAGRAMA 17. mostrarBitacora()
# ------------------------------------------------------------
def mostrarBitacora(bitacora):
    """
    Propósito: muestra en orden cronológico los eventos registrados en la bitácora.
    Parámetros: bitacora (list) lista de eventos (str) en el orden en que ocurrieron.
    Retorna: int, cantidad de eventos mostrados.
    """
    cantidadEventos = len(bitacora)

    if cantidadEventos == 0:
        print("La bitácora está vacía.")
    else:
        print("\n===== BITÁCORA DE LA MISIÓN =====")
        numeroEvento = 1
        while numeroEvento <= cantidadEventos:
            evento = bitacora[numeroEvento - 1]
            print(numeroEvento, ".", evento)
            numeroEvento = numeroEvento + 1

    return cantidadEventos
