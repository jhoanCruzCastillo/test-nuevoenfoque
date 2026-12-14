"""Genera los documentos del caso de prueba «Agua potable, alcantarillado y tratamiento en Celendín» para la FTE de
Saneamiento Urbano (MVCS; plantilla conocimiento/plantillas/fte-saneamiento-urbano).

Caso ficticio pero verosímil: la Municipalidad Provincial de Celendín (Cajamarca, sierra, 2 645 m s. n. m.) formula la
ampliación y mejoramiento del agua potable y del alcantarillado, con planta de tratamiento de aguas residuales, para la
ciudad de Celendín y el centro poblado Pallac, atendidos por un solo sistema. 17 600 habitantes en 2026. Dos alternativas
que solo difieren en la tecnología de la PTAR (RAFA con filtros percoladores / lodos activados). El lugar, el ubigeo y
las coordenadas son reales; el operador municipal, las cifras, los nombres y las resoluciones son ficticios.

Salida (caso-celendin/): 10 documentos de formatos variados, cada uno con la marca «CASO DE PRUEBA – DATOS FICTICIOS», y
LEEME.txt. El esperado lo arma esperado_caso_celendin.py con estos mismos datos.

Trampas puestas a propósito:
  - conflictos: población de Pallac (informe del operador 02: 2 420, padrón; resumen 01: 2 310, INEI), ingreso familiar
    de la ciudad (02: 1 450, encuesta; 01: 1 380, INEI) y capacidad actual de la planta de agua (planteamiento 04: 25
    l/s; presentación 05: 28 l/s);
  - fe de erratas (10): pérdidas de agua con proyecto (el 04 dice 20 %, vale 25 %) y caudal mínimo del río Grande (el 03
    dice 83.0 l/s, vale 38.0);
  - no están en ningún documento: el responsable de la UEI y el código sectorial de las unidades productoras.

Uso:  python pruebas/fte-saneamiento-urbano/generar_caso_celendin.py   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import os
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())

SALIDA = Path(__file__).resolve().parent / "caso-celendin"
AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE SANEAMIENTO URBANO (no es un documento oficial)"
F = datetime.date

# ================================================================== 1. aspectos generales (01)
ENTIDAD = "Municipalidad Provincial de Celendín"
UF_NOMBRE = "Unidad Formuladora de la Gerencia de Infraestructura"
UF_RESPONSABLE = "Ing. Marleny Aliaga Rabanal"
FORMULADOR = "Ing. Wilder Chávarri Pereyra"
UEI_NOMBRE = "Gerencia de Infraestructura y Desarrollo Urbano"  # su responsable NO está en los documentos
PROYECTO = ("AMPLIACIÓN Y MEJORAMIENTO DE LOS SISTEMAS DE AGUA POTABLE Y ALCANTARILLADO SANITARIO Y MEJORAMIENTO DEL SISTEMA DE "
            "TRATAMIENTO DE AGUAS RESIDUALES DE LA CIUDAD DE CELENDÍN Y DEL CENTRO POBLADO PALLAC, DISTRITO DE CELENDÍN, "
            "PROVINCIA DE CELENDÍN, DEPARTAMENTO DE CAJAMARCA")
SISTEMAS = [("AMPLIACIÓN Y MEJORAMIENTO", "SERVICIO DE AGUA POTABLE", "SISTEMA DE AGUA POTABLE"),
            ("AMPLIACIÓN Y MEJORAMIENTO", "SERVICIO DE SANEAMIENTO", "SISTEMA DE ALCANTARILLADO SANITARIO"),
            ("MEJORAMIENTO", "SERVICIO DE SANEAMIENTO", "SISTEMA DE TRATAMIENTO DE AGUAS RESIDUALES")]
UBIGEO = "060301"
CIUDAD, PALLAC = "Ciudad de Celendín", "Centro poblado Pallac"
AMBOS = "Ciudad de Celendín y Pallac"

# ================================================================== 2.1 área de estudio (03, 06)
REGION = "SIERRA"
FISICO = {CIUDAD: ("Arcillo limoso", 2645, "8-19", 985, 74), PALLAC: ("Limo arcilloso con grava", 2690, "7-18", 1020, 76)}
FUENTE_FISICO = "SENAMHI, estación Celendín"
# nombre, fecha, Q aforado, Q mínimo, cota, este, norte, uso, ¿disponibilidad?, documento, calidad
FUENTES = [("Río Grande", F(2026, 8, 18), 52, 38, 2812, "811954", "9237410", "Consumo humano", "SI", "Resolución Administrativa N° 118-2024-ANA-ALA.LLCC",
            "Turbiedad y coliformes termotolerantes por encima de los LMP"),
           ("Quebrada La Quintilla", F(2026, 8, 19), 36, 27, 2836, "812588", "9236872", "Riego", "SI", "Resolución Administrativa N° 042-2026-ANA-ALA.LLCC",
            "Coliformes totales por encima de los LMP")]
Q_MIN_RIO_DICE = 83  # FE DE ERRATAS: el oficio 03 dice 83.0 l/s; vale 38.0
# peligro: antecedentes, frecuencia, intensidad, grado, ¿cambios?, características, exposición, UP expuesta (foto 06)
PELIGROS = [("Lluvias intensas", "SI", "Alto", "Alto", "Alto", "Si", "Lluvias más concentradas de enero a marzo", "Alto", "SISTEMA DE AGUA POTABLE"),
            ("Deslizamientos", "SI", "Medio", "Alto", "Alto", "Si", "Ladera más inestable por lluvias extremas", "Medio", "SISTEMA DE AGUA POTABLE"),
            ("Inundaciones", "SI", "Medio", "Medio", "Medio", "No", "", "Medio", "SISTEMA DE TRATAMIENTO DE AGUAS RESIDUALES"),
            ("Sismos", "SI", "Bajo", "Medio", "Medio", "No", "", "Bajo", "TODOS LOS SISTEMAS")]

# ================================================================== 2.2 unidades productoras (02, 05)
UPS = [("SERVICIO DE AGUA POTABLE", "Sistema de Agua Potable de Celendín", "814870", "9238125", "NO", "NO", "NO"),
       ("SERVICIO DE SANEAMIENTO", "Sistema de Alcantarillado Sanitario de Celendín", "815402", "9240185", "NO", "SI", "NO"),
       ("SERVICIO DE SANEAMIENTO", "Planta de Tratamiento de Aguas Residuales de Celendín", "816230", "9242310", "NO", "NO", "SI")]
UP_AGUA_FUENTES = (2, "Superficial", "Río Grande y quebrada La Quintilla", "Sistema de agua por gravedad")
# activo, UM física, cantidad, UM dimensión, cantidad, suelo, nivel freático, falla, antigüedad, estado, operativo, lugar, documento, este, norte, descripción
ACTIVOS_AGUA = [
    ("Captación superficial ", "und", 1, "und", 1, "Roca fracturada", "NO", "NO", 27, "Regular", "Si", "Río Grande", "SI", "811954", "9237410", "Barraje con desgaste y rejas corroídas; capta 30 l/s"),
    ("Línea de conducción", "und", 1, "ml", 4650, "Limo arcilloso", "NO", "NO", 27, "Malo", "Si", "Río Grande a planta de agua", "SI", "812400", "9237655", "Tubería de asbesto cemento de 8 pulgadas con fugas en uniones"),
    ("Planta de tratamiento de agua potable", "und", 1, "m2", 620, "Limo arcilloso", "NO", "NO", 24, "Regular", "Si", "Sector El Cumbe", "SI", "814310", "9237980", "Filtros lentos colmatados; no remueven la turbiedad en época de lluvias"),
    ("Reservorio", "und", 1, "m3", 800, "Arcilla compacta", "NO", "NO", 27, "Regular", "Si", "Sector El Cumbe", "SI", "814870", "9238125", "Fisuras superficiales y válvulas inoperativas"),
    ("Línea de aducción", "und", 1, "ml", 1320, "Arcillo limoso", "NO", "NO", 27, "Malo", "Si", "Jr. Grau", "SI", "815020", "9238640", "Tubería de asbesto cemento con roturas frecuentes"),
    ("Redes de distribución", "und", 1, "ml", 28600, "Arcillo limoso", "NO", "NO", 22, "Malo", "Si", "Casco urbano", "SI", "815412", "9240236", "El 60 % es asbesto cemento, con presiones menores de 10 m"),
    ("Conexiones domiciliarias", "und", 3440, "und", 3440, "Arcillo limoso", "NO", "NO", 18, "Regular", "Si", "Casco urbano", "SI", "815412", "9240236", "Conexiones antiguas de hierro galvanizado con fugas"),
    ("Micromedición", "und", 746, "und", 746, "Arcillo limoso", "NO", "NO", 9, "Malo", "Si", "Casco urbano", "SI", "815412", "9240236", "Solo 746 medidores; la mitad con más de 8 años de uso")]
UP_ALC = ("Sistema de Alcantarillado Sanitario de Celendín", AMBOS, 38, 17.5, 26, "SI", "REGULAR", "815402", "9240185", "Colectores de concreto con atoros y buzones que rebosan en época de lluvias")
# activo, UM física, cantidad, UM dim, cantidad, suelo, NF, falla, antigüedad, operativo, estado, documento, este, norte, descripción
ACTIVOS_ALC = [
    ("Colector secundario", "und", 1, "ml", 15900, "Arcillo limoso", "SI", "NO", 26, "SI", "REGULAR", "SI", "815380", "9240120", "Tubería de concreto de 8 pulgadas con raíces e infiltración"),
    ("Colector primario", "und", 1, "ml", 5500, "Arcillo limoso", "SI", "NO", 26, "SI", "MALO", "SI", "815870", "9241205", "Tramos hundidos en la Av. Cáceres; trabaja a tubo lleno"),
    ("Conexiones domiciliarias de alcantarillado", "und", 2920, "und", 2920, "Arcillo limoso", "NO", "NO", 18, "SI", "REGULAR", "SI", "815412", "9240236", "Cajas de registro sin tapa en la zona alta")]
UP_PTAR = ("Tratamiento Primario", "Tanque Imhoff", "Ciudad de Celendín", 12, 0, "Limo arenoso", "SI", "NO", 25, "NO", "MALO", "816230", "9242310", "Tanque Imhoff colapsado desde 2019; el desagüe pasa sin tratar")
RECEPTOR = ("Río Chico", "Celendín", 17.5, 0, "NO", "NO", "816512", "9242694", "Recibe el desagüe crudo de la ciudad; aguas abajo riega pastos")
# activo, UM física, cantidad, UM dim, cantidad, antigüedad, operativo, estado, documento, este, norte, descripción
ACTIVOS_PTAR = [("Tratamiento de agua residual", "und", 1, "m2", 340, 25, "NO", "MALO", "SI", "816230", "9242310", "Estructura agrietada y cámara de digestión colmatada"),
                ("Emisor", "und", 1, "ml", 410, 25, "SI", "MALO", "SI", "816385", "9242520", "Tubería de concreto rota; descarga directa al río Chico")]
VULNERABILIDAD = [("Alto", "Medio", "Medio", "Alto", "Alto", "Alto"), ("Medio", "Medio", "Medio", "Alto", "Alto", "Alto"),
                  ("Alto", "Alto", "Medio", "Muy alto", "Alto", "Alto")]

# ================================================================== 2.2.8 gestión (02)
OPERADOR = "Unidad de Gestión Municipal de Agua y Saneamiento de Celendín (UGM Celendín)"
MANTENIMIENTO = {  # activo, preventivo, correctivo, frecuencia, última fecha, acciones
    "agua": [("Captación superficial ", "Limpieza de rejas y desarenador", "Reparación de compuerta", "Mensual", F(2026, 8, 5), "Retiro de sedimentos y piedras del barraje"),
             ("Línea de conducción", "Inspección de válvulas de aire", "Reparación de uniones rotas", "Trimestral", F(2026, 6, 22), "Cambio de dos uniones en el km 2+300"),
             ("Planta de tratamiento de agua potable", "Raspado de filtros lentos", "Cambio de lecho de arena", "Trimestral", F(2026, 7, 14), "Raspado de dos de los cuatro filtros"),
             ("Reservorio", "Limpieza y desinfección", "Sellado de fisuras", "Semestral", F(2026, 5, 9), "Desinfección con hipoclorito de calcio"),
             ("Redes de distribución", "Purga de redes", "Reparación de fugas", "Semanal", F(2026, 9, 28), "Reparación de 14 fugas durante setiembre")],
    "alc": [("Colector secundario", "Limpieza de buzones", "Desatoro con varillas", "Mensual", F(2026, 9, 11), "Limpieza de 32 buzones"),
            ("Colector primario", "Inspección de tramos críticos", "Reposición de tapas", "Semestral", F(2026, 4, 17), "Desatoro en la Av. Cáceres")],
    "ptar": [("Tratamiento de agua residual", "Ninguno", "Ninguno", "Mas de 1 año", F(2021, 11, 30), "Solo limpieza de maleza del terreno")]}

# ================================================================== 2.3 población (02; conflictos con 01)
ANIO_BASE = 2026
TASA = 0.011
POB = {CIUDAD: 15180, PALLAC: 2420}
VIV = {CIUDAD: 3450, PALLAC: 550}
INGRESO = {CIUDAD: 1450, PALLAC: 1050}
POB_PALLAC_INEI = 2310  # CONFLICTO (01)
INGRESO_CIUDAD_INEI = 1380  # CONFLICTO (01)
AGUA_POB, AGUA_VIV = {CIUDAD: 13200, PALLAC: 880}, {CIUDAD: 3000, PALLAC: 200}
SAN_POB, SAN_VIV = {CIUDAD: 11440, PALLAC: 440}, {CIUDAD: 2600, PALLAC: 100}
POB_TOTAL, VIV_TOTAL = sum(POB.values()), sum(VIV.values())  # 17 600 y 4 000 (4.4 hab/viv)
VIV_CLORO, HORAS_HOY, POB_24H = 1150, 8, 616
PADRON, ENCUESTA, CENSO = "Padrón de Beneficiarios", "Encuesta de Campo", "INEI - Censo 2017"
FUENTES_DATO = {14: PADRON, 15: PADRON, 16: PADRON, 17: ENCUESTA, 18: CENSO, 19: PADRON, 20: PADRON, 21: ENCUESTA, 22: ENCUESTA}
CISTERNA = (2, 5, 200)  # cilindros por semana, S/ por cilindro, litros
ACARREO = {"Madre": (20, 2, 2, 18), "Hijos mayores": (25, 1, 2, 10)}  # min por viaje, viajes/día, baldes/viaje, litros
INVOLUCRADOS = [  # involucrado, posición, interés, estrategia, compromiso
    ("Municipalidad Provincial de Celendín", "Coperante", "Cerrar la brecha de agua y saneamiento de la ciudad", "Priorizar la inversión en la programación multianual", "Financiar y ejecutar el proyecto"),
    ("Unidad de Gestión Municipal (UGM Celendín)", "Coperante", "Reducir las pérdidas y mejorar la recaudación", "Fortalecer las capacidades del personal operador", "Asumir la operación y el mantenimiento"),
    ("Población usuaria de la ciudad y de Pallac", "Coperante", "Contar con agua de calidad las 24 horas", "Campañas de educación sanitaria y cultura de pago", "Pagar la tarifa con puntualidad"),
    ("Comité de regantes de La Quintilla", "Oponente", "Conservar el caudal que usan para el riego", "Suscribir un acuerdo de uso compartido de la quebrada", "Respetar el turno de captación pactado"),
    ("Agricultores del río Chico", "Coperante", "Dejar de regar con agua contaminada", "Informar los resultados del monitoreo de la descarga", "Ceder el paso para el emisor")]
PROBLEMA = ("Población de la ciudad de Celendín y del centro poblado Pallac con inadecuado e insuficiente acceso a los servicios de agua potable, "
            "alcantarillado sanitario y tratamiento de aguas residuales")
CAUSAS = {"agua": ("Insuficiente y deteriorada infraestructura de agua potable", ["Captación y conducción con capacidad menor que la demanda", "Planta de agua potable que no remueve la turbiedad",
                   "Redes de asbesto cemento con 42 % de pérdidas", "Falta de redes y conexiones en la zona alta y en Pallac"]),
          "alc": ("Insuficiente y deteriorada infraestructura de alcantarillado sanitario", ["Colectores primarios colapsados y sin capacidad", "Falta de redes colectoras en Pallac y la zona alta"]),
          "ptar": ("Inexistente tratamiento efectivo de las aguas residuales", ["Tanque Imhoff colapsado y fuera de servicio", "Emisor roto que descarga directo al río Chico"]),
          "gestion": ("Inadecuada gestión de los servicios de saneamiento", ["Limitadas capacidades técnicas del operador", "Escasa educación sanitaria y cultura de pago de la población"])}
EFECTOS = "Incremento de enfermedades diarreicas, parasitarias y dérmicas en la población, mayores gastos en salud y contaminación del río Chico"
OBJETIVO = ("Población de la ciudad de Celendín y del centro poblado Pallac con adecuado y suficiente acceso a los servicios de agua potable, "
            "alcantarillado sanitario y tratamiento de aguas residuales")
MEDIOS = {"agua": ("Suficiente y adecuada infraestructura de agua potable", ["Captación y conducción con capacidad para la demanda de 20 años", "Planta de filtración rápida que cumple los LMP",
                   "Redes renovadas con pérdidas de hasta 25 %", "Redes y conexiones en la zona alta y en Pallac"]),
          "alc": ("Suficiente y adecuada infraestructura de alcantarillado sanitario", ["Colectores primarios renovados", "Redes colectoras en Pallac y la zona alta"]),
          "ptar": ("Eficiente tratamiento de las aguas residuales", ["Planta de tratamiento operativa que cumple los LMP", "Emisor con descarga autorizada"]),
          "gestion": ("Adecuada gestión de los servicios de saneamiento", ["Operador con capacidades técnicas fortalecidas", "Población con educación sanitaria y cultura de pago"])}
FIN = "Disminución de las enfermedades diarreicas, parasitarias y dérmicas y mejora de la calidad de vida de la población"
ALT_AGUA = ("Construcción de captación, línea de conducción de 6 850 m, planta de filtración rápida de 36 l/s, reservorio de 1 200 m3, línea de aducción, "
            "24 300 m de redes y 1 050 conexiones; reforzamiento del reservorio existente, 3 750 medidores y sistema SCADA")
ALT_ALC = "Construcción de 19 400 m de colectores secundarios, 6 000 m de colectores primarios y 1 420 conexiones domiciliarias de alcantarillado"
ALT_PTAR = {1: "Planta de tratamiento de 42 l/s con tratamiento preliminar, reactores anaerobios de flujo ascendente (RAFA), filtros percoladores y desinfección; emisor de 1 150 m",
            2: "Planta de tratamiento de 42 l/s con tratamiento preliminar, lodos activados de aireación extendida y desinfección; emisor de 1 150 m"}
ANALISIS_ALT = ("Se evaluaron otras opciones para la PTAR: las lagunas de estabilización se descartaron porque exigen 9 ha de terreno que no están disponibles, y la "
                "rehabilitación del tanque Imhoff porque no alcanza los LMP. Quedan dos alternativas factibles, RAFA con filtros percoladores y lodos activados; el agua "
                "potable y el alcantarillado son iguales en ambas.")
BRECHA = {"agua": POB_TOTAL - sum(AGUA_POB.values()), "san": POB_TOTAL - sum(SAN_POB.values()), "cloro": VIV_TOTAL - VIV_CLORO, "horas": POB_TOTAL - POB_24H}

# ================================================================== 3.1 a 3.5 (04)
MESES_EJECUCION, FUNCIONAMIENTO = 15, 20
DEMANDA = [  # fila de la ficha, rótulo, ¿porcentaje?, sin, con
    (23, "Cobertura de agua potable", True, 0.80, 1.00), (24, "Cobertura de alcantarillado sanitario", True, 0.675, 1.00),
    (25, "Cobertura de disposición sanitaria de excretas (UBS)", True, 0, 0), (26, "Pérdidas de agua", True, 0.42, 0.25),
    (27, "Coeficiente de variación de consumo diaria, K1", False, 1.3, 1.3), (28, "Coeficiente de variación de consumo horaria, K2", False, 2.0, 2.0),
    (29, "Horas de servicio al día", False, 8, 24), (31, "Regulación para el volumen de almacenamiento", True, 0.25, 0.25),
    (32, "Reserva para el volumen de almacenamiento", True, 0, 0.10), (33, "Volumen contra incendio (m3)", False, 0, 100),
    (34, "Factor de contribución al alcantarillado", True, 0.80, 0.80), (35, "Tasa de contribución de infiltración (l/s por km)", False, 0.05, 0.05),
    (36, "Longitud de la red de colectores (km)", False, 21.4, 46.8)]
PERDIDAS_CON_DICE = 0.20  # FE DE ERRATAS: el 04 dice 20 %; vale 25 %
# categoría: agua con medidor, agua sin medidor, alcantarillado, consumo con medidor, consumo sin medidor
CONEXIONES = {"Doméstico": (640, 2560, 2700, 17, 11.5), "Comercial": (90, 90, 165, 31.5, 28), "Estatal": (12, 30, 40, 92, 85), "Social": (4, 14, 15, 38, 35)}
OFERTA = [(11, "Fuente (l/s)", 30, 32), (12, "Captación (l/s)", 30, 30), (14, "Planta de tratamiento de agua (l/s)", 25, 28), (15, "Línea de conducción (l/s)", 30, 30),
          (16, "Reservorio (m3)", 800, 800), (17, "Línea de aducción (l/s)", 45, 45), (18, "Red de distribución (l/s)", 40, 42), (19, "Conexiones de agua (und)", 3440, 3440),
          (20, "Micromedidores (und)", 746, 746), (27, "Colectores (l/s)", 38, 38), (28, "Conexiones de alcantarillado (und)", 2920, 2920),
          (29, "Planta de tratamiento de aguas residuales (l/s)", 0, 0), (30, "Emisor (l/s)", 20, 20)]
PTAP_PPT = 28  # CONFLICTO: capacidad actual de la PTAP (04: 25 l/s; presentación 05: 28 l/s)
ANALISIS_TECNICO = {  # localización, tamaño, tecnología, planteamiento
    "agua": ("Cota de la captación sobre 2 800 m s. n. m. que permite conducir por gravedad y terreno municipal en el sector El Cumbe", "Demanda máxima diaria al año 20 y caudal mínimo de las fuentes",
             "Turbiedad del río Grande en época de lluvias y facilidad de operación", "Sistema por gravedad con planta de filtración rápida de tecnología apropiada, reservorio de 1 200 m3 y sectorización de redes"),
    "alc": ("Topografía con pendiente hacia el río Chico, que evita el bombeo", "Caudal máximo horario de desagüe al año 20 más infiltración", "Tubería de PVC por su menor infiltración y costo de mantenimiento",
            "Red convencional por gravedad con buzones prefabricados y conexiones domiciliarias"),
    "ptar": ("Terreno municipal de 1.8 ha aguas abajo de la ciudad, a 480 m de la vivienda más cercana", "Caudal promedio de desagüe al año 20", "Clima templado, bajo consumo de energía y menor costo de operación que los lodos activados",
             "Tratamiento preliminar, RAFA, filtros percoladores, sedimentación secundaria, desinfección y lechos de secado")}

# naturaleza, componente, UM presupuesto, cantidad, costo unitario directo | factor, UM física, cantidad, UM dimensión, cantidad, material, documento | avance por trimestre, inicio, término
ACTA = "Acta de libre disponibilidad N° 003-2026"
TERR, TERR2 = "Partida registral N° 02241187", "Partida registral N° 02238840"
VIA = "Autorización municipal de uso de vía pública"
PADR = "Padrón de beneficiarios con firmas"
INFRA, EQUIP = "Infraestructura", "Equipamiento"
DOC_INT = "N° de documentos "
COMP = {
    "agua": [
        ("Construcción", "Captación superficial ", "und", 1, 485000, INFRA, "und", 1, "L/S", 35, "Concreto armado f'c=210 kg/cm2", ACTA, (0, .6, .4), F(2027, 4, 5), F(2027, 8, 27)),
        ("Construcción", "Línea de conducción", "ml", 6850, 312.4, INFRA, "und", 1, "ML", 6850, "Tubería PVC-U NTP ISO 1452 DN 250 mm", ACTA, (0, 3000, 3850), F(2027, 4, 12), F(2027, 9, 24)),
        ("Construcción", "Planta de tratamiento de agua potable", "und", 1, 3950000, INFRA, "und", 1, "L/S", 36, "Filtración rápida de tecnología apropiada", TERR, (0, .3, .4, .3), F(2027, 4, 5), F(2027, 12, 17)),
        ("Construcción", "Reservorio", "und", 1, 1980000, INFRA, "und", 1, "M3", 1200, "Concreto armado circular apoyado", TERR, (0, .25, .5, .25), F(2027, 5, 3), F(2027, 11, 26)),
        ("Reforzamiento Estructural", "Reservorio", "und", 1, 236000, INFRA, "und", 1, "M3", 800, "Encamisado con fibra de carbono", TERR, (0, 0, 0, 1), F(2027, 10, 4), F(2027, 12, 10)),
        ("Construcción", "Línea de aducción", "ml", 1980, 268.75, INFRA, "und", 1, "ML", 1980, "Tubería HDPE PE 100 DN 250 mm", VIA, (0, 0, 1980), F(2027, 7, 5), F(2027, 9, 17)),
        ("Construcción", "Redes de distribución", "ml", 24300, 152.6, INFRA, "und", 1, "ML", 24300, "Tubería PVC-U DN 90 a 160 mm", VIA, (0, 5000, 9300, 8000, 2000), F(2027, 5, 10), F(2028, 2, 11)),
        ("Construcción", "Conexiones domiciliarias", "und", 1050, 642, INFRA, "und", 1050, "und", 1050, '1/2"', PADR, (0, 0, 250, 500, 300), F(2027, 8, 2), F(2028, 3, 3)),
        ("Adquisición", "Micromedición", "und", 3750, 186.5, EQUIP, "und", 3750, "und", 3750, "Medidor de chorro múltiple clase R100", "No requiere terreno", (0, 0, 0, 1900, 1850), F(2027, 10, 11), F(2028, 3, 10)),
        ("Adquisición", "Sistema Scada", "und", 1, 298000, EQUIP, "und", 1, "und", 1, "PLC, sensores de nivel y telemetría por radio", "No requiere terreno", (0, 0, 0, 0, 1), F(2028, 1, 10), F(2028, 3, 17))],
    "alc": [
        ("Construcción", "Colector secundario", "ml", 19400, 214.8, INFRA, "und", 1, "ML", 19400, "Tubería PVC-U NTP ISO 4435 DN 200 mm", VIA, (0, 4000, 8000, 7400), F(2027, 4, 19), F(2027, 12, 17)),
        ("Construcción", "Colector primario", "ml", 6000, 338.5, INFRA, "und", 1, "ML", 6000, "Tubería PVC-U NTP ISO 4435 DN 315 mm", VIA, (0, 2500, 3500), F(2027, 4, 19), F(2027, 9, 24)),
        ("Construcción", "Conexiones domiciliarias de alcantarillado", "und", 1420, 1015, INFRA, "und", 1420, "und", 1420, "Tubería PVC-U DN 160 mm y caja de registro", PADR, (0, 0, 400, 620, 400), F(2027, 8, 2), F(2028, 3, 3))],
    "ptar": [
        ("Construcción", "Tratamiento de agua residual", "und", 1, 6840000, INFRA, "und", 1, "L/S", 42, "RAFA y filtros percoladores de concreto armado", TERR2, (0, .2, .3, .3, .2), F(2027, 4, 5), F(2028, 2, 25)),
        ("Construcción", "Emisor", "ml", 1150, 412.3, INFRA, "und", 1, "ML", 1150, "Tubería PVC-U NTP ISO 4435 DN 400 mm", "Acta de paso de los agricultores del río Chico", (0, 0, 0, 1150), F(2027, 10, 4), F(2027, 12, 3)),
        ("Adquisición", "Sistema Scada", "und", 1, 165000, EQUIP, "und", 1, "und", 1, "Medición de caudal y telemetría", "No requiere terreno", (0, 0, 0, 0, 1), F(2028, 1, 17), F(2028, 3, 17))],
    "int": [
        ("Implementación", "Plan de comunicación y educación sanitaria", "N° de documentos", 1, 68000, "Intangibles", DOC_INT, 1, None, None, None, None, (0, 0, .5, .5), F(2027, 7, 5), None),
        ("Implementación", "Plan de capacitación para la gestión del servicio", "N° de documentos", 1, 54500, "Intangibles", DOC_INT, 1, None, None, None, None, (0, 0, 0, .4, .6), F(2027, 7, 5), None),
        ("Implementación", "Plan de monitoreo arqueológico", "Estudios", 1, 38000, "Intangibles", "Estudios", 1, None, None, None, None, (0, 1), F(2027, 7, 5), None)]}
FECHAS_FISICAS = {"agua": (F(2027, 4, 5), F(2028, 3, 17)), "alc": (F(2027, 4, 19), F(2028, 3, 3)), "ptar": (F(2027, 4, 5), F(2028, 3, 17)), "int": (F(2027, 7, 5), F(2028, 3, 17))}
NOMBRE_SISTEMA = {"agua": "Sistema de agua potable", "alc": "Sistema de alcantarillado sanitario", "ptar": "Sistema de tratamiento de aguas residuales", "int": "Intangibles"}
PTAR_ALT2 = 5960000
MITIGACION = {"agua": 96000, "alc": 58000, "ptar": 74000}
FLETE = {"agua": 285000, "alc": 142000, "ptar": 118000}
GG, UTI, IGV = 0.10, 0.08, 0.18
# rótulo, unidad, cantidad, costo unitario total | avance, inicio, término
INDIRECTOS = [("Elaboración del expediente técnico", "Estudio", 1, 1386400, (1,), F(2027, 1, 4), F(2027, 3, 26)), ("Supervisión del expediente técnico", "Servicio", 1, 118000, (1,), F(2027, 1, 4), F(2027, 3, 31)),
              ("Supervisión de la obra", "Servicio", 1, 1725000, (0, .25, .25, .25, .25), F(2027, 4, 1), F(2028, 3, 31)), ("Supervisión del componente social", "Servicio", 1, 92000, (0, 0, .4, .4, .2), F(2027, 7, 5), F(2028, 3, 31)),
              ("Gestión del proyecto", "Servicio", 1, 640000, (.2, .2, .2, .2, .2), F(2027, 1, 4), F(2028, 3, 31)), ("Liquidación", "Servicio", 1, 145000, (0, 0, 0, 0, 1), F(2028, 3, 1), F(2028, 3, 31))]
CONTROL_CONCURRENTE = 820000
PERIODO, N_PERIODOS = "Trimestre", 5


def r2(x):
    return round(x + 1e-9, 2)


def costo_sistema(s, alt=1):
    """(costo directo, costo de inversión con mitigación y flete, total con GG, utilidad e IGV) de un sistema."""
    cd = sum(c[3] * (PTAR_ALT2 if alt == 2 and c[1] == "Tratamiento de agua residual" else c[4]) for c in COMP[s])
    base = cd + MITIGACION.get(s, 0) + FLETE.get(s, 0)
    return cd, base, base * (1 + GG + UTI) * (1 + IGV)


INV = {alt: {s: costo_sistema(s, alt) for s in COMP} for alt in (1, 2)}
INDIRECTO_TOTAL = sum(i[2] * i[3] for i in INDIRECTOS)
TOTAL_SIN_CC = {a: sum(v[2] for v in INV[a].values()) + INDIRECTO_TOTAL for a in INV}
TOTAL = {a: TOTAL_SIN_CC[a] + CONTROL_CONCURRENTE for a in INV}

# ================================================================== 3.7 operación y mantenimiento (09): (cantidad, costo unitario, frecuencia) con / sin
RUBROS = ["Mano de obra calificada", "Mano de obra semicalificada", "Mano de obra no calificada", "Herramientas", "Materiales o insumos", "Equipos", "Subcontratos y/o servicios"]
UM_RUBRO = ["personal", "personal", "personal", "global", "mensual", "mensual", "mensual"]
OYM = {
    ("agua", "Administración y operación", 13): [((2, 3400, 12), (1, 3400, 12)), ((4, 1900, 12), (2, 1700, 12)), ((6, 1250, 12), (4, 1130, 12)), ((1, 450, 4), (1, 250, 2)), ((1, 3800, 12), (1, 1900, 12)), ((1, 1200, 12), (1, 400, 12)), ((1, 2600, 12), (1, 1300, 12))],
    ("agua", "Mantenimiento rutinario", 23): [None, ((2, 1900, 6), (1, 1700, 4)), ((4, 1250, 6), (2, 1130, 4)), ((1, 380, 6), (1, 200, 4)), ((1, 2400, 6), (1, 800, 4)), ((1, 900, 6), None)],
    ("agua", "Mantenimiento periódico", 30): [((1, 3400, 1), None), ((2, 1900, 2), None), ((4, 1250, 2), (2, 1130, 1)), ((1, 600, 1), None), ((1, 9500, 1), (1, 2500, 1)), ((1, 4200, 1), None)],
    ("san", "Operación", 100): [((1, 3400, 12), None), ((2, 1900, 12), None), ((4, 1250, 12), (2, 1130, 12)), ((1, 320, 4), (1, 150, 2)), ((1, 1850, 12), (1, 600, 12)), ((1, 1100, 12), None), ((1, 1500, 12), None)],
    ("san", "Mantenimiento rutinario", 109): [None, ((1, 1900, 6), None), ((3, 1250, 6), (2, 1130, 2)), ((1, 300, 6), None), ((1, 950, 6), (1, 300, 2)), ((1, 800, 6), None)],
    ("san", "Mantenimiento periódico", 116): [None, None, ((3, 1250, 2), (1, 1130, 1)), None, ((1, 6800, 1), None), ((1, 5500, 1), None)]}
# Alternativa 2 (lodos activados): el mismo O&M, salvo los equipos y los servicios (energía) de la operación del saneamiento.
OYM_ALT2 = {105: (1, 9800, 12), 106: (1, 14500, 12)}


def oym_total(s, k):
    return sum(x[k][0] * x[k][1] * x[k][2] for (srv, _n, _f), filas in OYM.items() if srv == s for x in filas if x and x[k])


OYM_AGUA, OYM_AGUA_SIN, OYM_SAN, OYM_SAN_SIN = oym_total("agua", 0), oym_total("agua", 1), oym_total("san", 0), oym_total("san", 1)
PRECIO_CLORO = 14.5
GESTION = [  # servicio, operador, ¿plan operativo?, ¿personal, materiales y equipos?, cobertura, O&M S/ por mes, pago S/ por mes, subsidio, domésticas, comerciales, estatales, sociales, restricciones
    ("AGUA POTABLE", "Unidad de Gestión Municipal", "SI", "NO", 0.80, r2(OYM_AGUA_SIN / 12), 12.5, "SI", 3200, 180, 42, 18, "Racionamiento de 8 horas al día y escaso personal para detectar fugas"),
    ("SANEAMIENTO", "Unidad de Gestión Municipal", "NO", "NO", 0.675, r2(OYM_SAN_SIN / 12), 3.8, "SI", 2700, 165, 40, 15, "Sin equipo de limpieza de colectores y con la planta de tratamiento fuera de servicio")]

# ================================================================== 4. evaluación (09)
ABASTECIMIENTO = "POR CAMIÓN CISTERNA/PAGO POR VOLUMEN DE AGUA + ACARREO "
VST, FC_ADULTOS, FC_MENORES = 6.81, 0.3, 0.15
TARIFA, SATURACION, RACIONAMIENTO = 1.85, 18, 11.5
FACTORES = [("Bienes transables", 0.943), ("Bienes no transables", 0.847), ("Mano de obra calificada", 0.79), ("Mano de obra semicalificada", 0.60), ("Mano de obra no calificada", 0.42), ("Combustible", 0.735)]
FC_INDIRECTOS = 0.79
REPARTO = {"agua": (.06, .56, .12, .08, .13, .05), "alc": (.04, .55, .11, .09, .16, .05), "ptar": (.10, .54, .12, .08, .11, .05), "int": (0, .55, .35, .10, 0, 0)}


def desagregado(s):
    t = r2(INV[1][s][2])
    m = [r2(t * p) for p in REPARTO[s]]
    m[1] = r2(t - sum(m) + m[1])  # el redondeo va a los bienes no transables
    return m


DESAGREGADO = {s: desagregado(s) for s in COMP}
TSD = 0.08
REPOSICION = {5: 148000, 10: 385000, 15: 148000}
RIESGOS = [  # tipo, descripción, probabilidad, impacto, mitigación
    ("Operacional", "Rotura de redes existentes durante la excavación", "media", "moderado", "Replantear las redes con el operador y tener cuadrillas de reparación"),
    ("Contexto de cambio climático", "Lluvias extremas que dañen la captación y la conducción", "alta", "mayor", "Defensas ribereñas y obra húmeda fuera de la temporada de lluvias"),
    ("Financiero", "Retraso en la transferencia de recursos", "baja", "moderado", "Programar los recursos en el presupuesto multianual"),
    ("Legal", "Reclamo de los regantes por el caudal de La Quintilla", "media", "moderado", "Acuerdo de uso compartido registrado ante la ALA")]
IMPACTOS_EJEC = ["Generación de polvo y ruido por el movimiento de tierras", "Interrupción del tránsito en las calles intervenidas", "Acumulación de residuos de construcción y demolición"]
MITIGACION_EJEC = "Riego de frentes de trabajo, horario diurno, plan de desvíos y traslado de residuos a un depósito autorizado"
IMPACTOS_FUNC = [("Olores en la planta de tratamiento", "Cobertura de reactores, filtro de biogás y cerco vivo", 18500), ("Generación de lodos", "Lechos de secado y disposición en relleno autorizado", 12400),
                 ("Descarga de efluente al río Chico", "Monitoreo trimestral de los LMP y los ECA", 9600)]
ACUERDO = "Acuerdo de Concejo N° 071-2026-MPC"
OPERADOR_OYM = "Unidad de Gestión Municipal de Agua y Saneamiento de Celendín"

# 4.10 marco lógico
INDICADORES = {9: "Las enfermedades diarreicas en menores de 5 años bajan 30 % al año 5 de funcionamiento",
               10: "Al año 1, la cobertura de agua potable y de alcantarillado es de 100 % y la continuidad del agua es de 24 horas",
               11: "1 050 conexiones nuevas de agua potable instaladas al término de la obra",
               12: "1 420 conexiones nuevas de alcantarillado instaladas al término de la obra",
               13: "100 % de las aguas residuales recolectadas reciben tratamiento desde el año 1",
               15: "40 trabajadores del operador y 1 200 familias capacitadas al término del proyecto"}
ACCIONES = [  # acción, indicador (los montos son los totales por sistema del presupuesto)
    ("Construcción de captación y línea de conducción", "1 captación de 35 l/s y 6 850 m de conducción"),
    ("Construcción de planta de tratamiento de agua potable", "1 planta de filtración rápida de 36 l/s"),
    ("Construcción y reforzamiento de reservorios", "1 reservorio nuevo de 1 200 m3 y 1 reforzado de 800 m3"),
    ("Instalación de aducción, redes y conexiones de agua", "1 980 m de aducción, 24 300 m de redes y 1 050 conexiones"),
    ("Instalación de micromedidores y sistema SCADA", "3 750 medidores y 1 sistema SCADA"),
    ("Instalación de colectores y conexiones de alcantarillado", "25 400 m de colectores y 1 420 conexiones"),
    ("Construcción de planta de tratamiento de aguas residuales y emisor", "1 planta de 42 l/s y 1 150 m de emisor"),
    ("Capacitación, comunicación y monitoreo arqueológico", "3 planes ejecutados por S/ 223 480.20")]
CONCLUSION = ("El proyecto cierra la brecha de agua potable y saneamiento de 17 600 habitantes, es socialmente rentable y sostenible. Se elige la alternativa 1 porque tiene "
              "el menor índice de costo efectividad en saneamiento; se recomienda aprobar la ficha, declarar la viabilidad y elaborar el expediente técnico.")
ALTERNATIVA_ELEGIDA = 1

# Resultados de la ficha oficial llena con estos datos (recalculada con Collabora). Los documentos 01 y 09 los citan.
AGUAS_RESIDUALES_TOTAL = 1205097.14  # m3/año en el año base (sin tratamiento alguno)
AGUAS_RESIDUALES_SIN_TRATAR = 1205097  # contribución al cierre de la brecha
EVAL = {1: {"van": 72404194.4637144, "tir": 0.447760186899619, "ice": 992.948617006379, "inversion": 46929362.634, "social": 35964807.33357,
            "tarifa_total": 3.99743417592343, "tarifa_om": 0.547239688179128},
        2: {"van": 72353219.9665998, "tir": 0.446557102532725, "ice": 1051.5528015853, "inversion": 45704050.634, "social": 35012213.02541,
            "tarifa_total": 4.09463770110093, "tarifa_om": 0.733905874851221}}


# ================================================================== utilidades

def miles(n, dec=0):
    return f"{n:,.{dec}f}".replace(",", " ")


def _importar():
    global openpyxl, Font, PatternFill, Alignment, Document, Cm, Pt, Image, ImageDraw, ImageFilter, ImageFont, Presentation
    global PCm, PPt, colors, A4, ParagraphStyle, cm, ImageReader, canvas, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, estilos
    import openpyxl
    from docx import Document
    from docx.shared import Cm, Pt
    from openpyxl.styles import Alignment, Font, PatternFill
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    from pptx import Presentation
    from pptx.util import Cm as PCm, Pt as PPt
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    estilos = getSampleStyleSheet()
    # Fuente con «–», «°» y tildes para el PDF con texto.
    for ruta in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(ruta):
            pdfmetrics.registerFont(TTFont("Cuerpo", ruta))
            pdfmetrics.registerFont(TTFont("Cuerpo-B", ruta.replace("arial.ttf", "arialbd.ttf").replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf")))
            for s in estilos.byName.values():
                s.fontName = "Cuerpo-B" if "Heading" in s.name or s.name == "Title" else "Cuerpo"
            break


def P(t, s="BodyText"):
    return Paragraph(t.replace("&", "&amp;"), estilos[s])


def tabla(filas, anchos=None, fuente=8):
    celda = ParagraphStyle("celda", parent=estilos["BodyText"], fontSize=fuente, leading=fuente + 1.6)
    filas = [[Paragraph(str(v).replace("&", "&amp;"), celda) if isinstance(v, str) and len(v) > 14 else v for v in f] for f in filas]
    t = Table(filas, colWidths=[a * cm for a in anchos] if anchos else None, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), fuente),
                           ("FONTNAME", (0, 0), (-1, -1), estilos["BodyText"].fontName), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe8f1"))]))
    return t


def pdf(nombre, elementos):
    def pie(c, d):
        c.saveState()
        c.setFont(estilos["BodyText"].fontName, 7)
        c.setFillColor(colors.red)
        c.drawString(1.5 * cm, 1 * cm, AVISO)
        c.setFillColor(colors.black)
        c.drawRightString(19.5 * cm, 1 * cm, f"Página {d.page}")
        c.restoreState()
    SimpleDocTemplate(str(SALIDA / nombre), pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.5 * cm,
                      bottomMargin=1.6 * cm).build(elementos, onFirstPage=pie, onLaterPages=pie)


def fuente(tam, negrita=False):
    for n in (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if negrita else ["arial.ttf", "DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default(size=tam)


def imagen_tabla(filas, anchos, titulo, escala=2, notas=()):
    alto_f = 26 * escala
    W = sum(anchos) * escala + 20 * escala
    H = (len(filas) + 3 + len(notas)) * alto_f + 20 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(12 * escala), fuente(13 * escala, True)
    d.text((10 * escala, 6 * escala), titulo, fill="black", font=fb)
    y = 10 * escala + alto_f
    for i, fila in enumerate(filas):
        x = 10 * escala
        for w, c in zip(anchos, fila):
            d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala, fill=(223, 232, 241) if i == 0 else None)
            d.text((x + 4 * escala, y + 6 * escala), str(c), fill="black", font=fb if i == 0 else f)
            x += w * escala
        y += alto_f
    for n in notas:
        d.text((10 * escala, y + 6 * escala), n, fill="black", font=f)
        y += alto_f
    d.text((10 * escala, y + 8 * escala), AVISO, fill=(200, 30, 30), font=fuente(10 * escala))
    return im


def pagina_escaneada(lineas):
    W, H = 1240, 1754
    im = Image.new("RGB", (W, H), (250, 248, 242))
    d = ImageDraw.Draw(im)
    f, fb = fuente(22), fuente(24, True)
    y = 80
    for linea in lineas:
        d.text((80, y), linea, fill=(20, 20, 20), font=fb if linea.isupper() else f)
        y += 37
    d.text((80, H - 60), AVISO, fill=(200, 30, 30), font=fuente(17))
    return im.rotate(-0.9, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))


def pct(v):
    return f"{v * 100:.1f}".rstrip("0").rstrip(".") + " %"


def num(v):
    """Cantidad como se escribe en los documentos: entero con espacio de miles o decimales necesarios."""
    if v is None or v == "":
        return ""
    if isinstance(v, int) or float(v).is_integer():
        return miles(v)
    return f"{v:,.2f}".replace(",", " ")


def f_(d):
    return d.strftime("%d/%m/%Y") if d else ""


# ================================================================== 01 resumen ejecutivo (PDF con texto)

def doc01():
    e1, e2 = EVAL[1], EVAL[2]
    e = [P(ENTIDAD.upper(), "Title"),
         P("RESUMEN EJECUTIVO – FICHA TÉCNICA ESTÁNDAR DE SANEAMIENTO URBANO (MVCS)", "Heading2"),
         P(f"<b>Nombre del proyecto:</b> {PROYECTO}."),
         P("1. Institucionalidad", "Heading3"),
         tabla([["Órgano", "Nivel de gobierno", "Entidad", "Unidad orgánica", "Responsable"],
                ["Unidad Formuladora (UF)", "Gobierno local", ENTIDAD, UF_NOMBRE, UF_RESPONSABLE],
                ["Persona que formula la ficha", "Gobierno local", ENTIDAD, UF_NOMBRE, FORMULADOR],
                ["Unidad Ejecutora de Inversiones (UEI)", "Gobierno local", ENTIDAD, UEI_NOMBRE, "Por designar"]], [4, 2.6, 4, 4.4, 3]),
         P("2. Objeto de la intervención", "Heading3"),
         tabla([["Naturaleza de la intervención", "Servicio", "Sistema"]] + [[a.capitalize(), b.capitalize(), c.capitalize()] for a, b, c in SISTEMAS], [5, 5.5, 7.5]),
         P("El proyecto no interviene unidades básicas de saneamiento (UBS): toda la población se conectará a la red."),
         P("3. Localización", "Heading3"),
         tabla([["N°", "Departamento", "Provincia", "Distrito", "Localidad", "Ubigeo"],
                [1, "Cajamarca", "Celendín", "Celendín", CIUDAD, UBIGEO], [2, "Cajamarca", "Celendín", "Celendín", PALLAC, UBIGEO]], [1, 3, 3, 3, 5, 3]),
         P(f"Área de estudio y área de influencia: región {REGION.lower()}, zona urbana del distrito de Celendín, entre 2 640 y 2 840 m s. n. m."),
         P("4. Población beneficiaria", "Heading3"),
         tabla([["Localidad", "Población 2026 (proyección del INEI)", "Ingreso promedio mensual familiar (S/, estimación ENAHO)"],
                [CIUDAD, miles(POB[CIUDAD]), miles(INGRESO_CIUDAD_INEI)], [PALLAC, miles(POB_PALLAC_INEI), miles(INGRESO[PALLAC])]], [6, 6, 6]),
         P("5. Alternativas de solución", "Heading3"),
         P("Las dos alternativas tienen las mismas obras de agua potable y alcantarillado y solo difieren en la tecnología de la planta de tratamiento de aguas residuales."),
         tabla([["Servicio", "Unidad productora", "Alternativa 1 (elegida)", "Alternativa 2"],
                ["Servicio de agua potable", UPS[0][1], ALT_AGUA, "Igual que la alternativa 1: " + ALT_AGUA[0].lower() + ALT_AGUA[1:]],
                ["Servicio de alcantarillado sanitario", UPS[1][1], ALT_ALC, "Igual que la alternativa 1: " + ALT_ALC[0].lower() + ALT_ALC[1:]],
                ["Servicio de tratamiento de aguas residuales", UPS[2][1], ALT_PTAR[1], ALT_PTAR[2]]], [3, 3.2, 5.9, 5.9], fuente=7.5),
         P(f"Análisis de alternativas: {ANALISIS_ALT}"),
         P("6. Contribución al cierre de brechas", "Heading3"),
         tabla([["Indicador de brecha", "Unidad", "Contribución del proyecto"],
                ["Población urbana sin acceso a agua potable por red pública", "Personas", miles(BRECHA["agua"])],
                ["Población urbana sin acceso a alcantarillado u otra disposición de excretas", "Personas", miles(BRECHA["san"])],
                ["Volumen de aguas residuales no tratadas (hoy el volumen con tratamiento es 0 m3/año)", "m3/año", miles(AGUAS_RESIDUALES_SIN_TRATAR)],
                ["Viviendas sin cloro residual igual o mayor que 0.5 mg/l", "Viviendas", miles(BRECHA["cloro"])],
                ["Población sin servicio de agua las 24 horas del día y los 7 días de la semana", "Personas", miles(BRECHA["horas"])]], [10.5, 3, 4.5]),
         P("7. Resumen de indicadores", "Heading3"),
         tabla([["Indicador", "Alternativa 1", "Alternativa 2"],
                ["Monto de inversión total a precio de mercado, sin control concurrente (S/)", miles(e1["inversion"], 2), miles(e2["inversion"], 2)],
                ["Monto de inversión total a precio social (S/)", miles(e1["social"], 2), miles(e2["social"], 2)],
                ["Agua potable: valor actual neto social, VAN (S/)", miles(e1["van"], 2), miles(e2["van"], 2)],
                ["Agua potable: tasa interna de retorno social, TIR", f"{e1['tir'] * 100:.2f} %", f"{e2['tir'] * 100:.2f} %"],
                ["Saneamiento: índice costo efectividad, ICE (S/ por habitante)", miles(e1["ice"], 2), miles(e2["ice"], 2)]], [9.4, 4.3, 4.3]),
         P("8. Conclusión y recomendación", "Heading3"), P(CONCLUSION),
         P(f"Celendín, 4 de diciembre de 2026. {UF_RESPONSABLE}, responsable de la Unidad Formuladora.")]
    pdf("01_Resumen_Ejecutivo_FTE_Saneamiento_Celendin.pdf", e)


# ================================================================== hojas de cálculo

def hoja(ws, titulo, cuadros, anchos):
    """Cuadros [(subtítulo, filas)] uno debajo de otro; la 1.ª fila de cada cuadro es el encabezado."""
    ws["A1"] = titulo
    ws["A1"].font = Font(bold=True, size=12)
    ws["A2"] = AVISO
    ws["A2"].font = Font(color="C00000", size=8)
    f = 4
    for sub, filas in cuadros:
        if sub:
            ws.cell(row=f, column=1, value=sub).font = Font(bold=True)
            f += 1
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                c = ws.cell(row=f, column=1 + j, value=v)
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(v, datetime.date):
                    c.number_format = "DD/MM/YYYY"
                if i == 0:
                    c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="DFE8F1")
            f += 1
        f += 1
    for j, a in enumerate(anchos):
        ws.column_dimensions[openpyxl.utils.get_column_letter(1 + j)].width = a


# ================================================================== 02 informe del operador (XLSX)

def doc02():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Población"
    fuentes_txt = {"Padrón de Beneficiarios": "Padrón de beneficiarios", "Encuesta de Campo": "Encuesta de campo", "INEI - Censo 2017": "INEI - Censo 2017"}
    rotulos = {14: ("Población actual", POB_TOTAL), 15: ("Número total de viviendas", VIV_TOTAL), 16: ("Densidad poblacional (hab/vivienda)", 4.4), 17: ("Ingreso promedio mensual familiar (S/)", "ver cuadro por localidad"),
               18: ("Tasa de crecimiento poblacional anual", pct(TASA)), 19: ("Cobertura de agua potable", "80 %"), 20: ("Cobertura de alcantarillado", "67.5 %"),
               21: ("Viviendas con cloro residual igual o mayor que 0.5 mg/l", VIV_CLORO), 22: ("Horas con servicio de agua potable al día", HORAS_HOY)}
    hoja(ws, f"{OPERADOR} – Población y viviendas, año base {ANIO_BASE} (año 0)", [
        ("A. Datos generales del diagnóstico", [["Parámetro", "Valor", "Fuente"]] + [[a, b, fuentes_txt[FUENTES_DATO[f]]] for f, (a, b) in rotulos.items()]),
        ("B. Población, viviendas e ingreso por localidad", [["Localidad", "Población (personas)", "Viviendas", "Ingreso promedio mensual familiar (S/)", "Fuente de información"]] +
         [[c, POB[c], VIV[c], INGRESO[c], "Padrón de usuarios 2026 (población y viviendas) y encuesta de campo de julio de 2026 (ingreso)"] for c in (CIUDAD, PALLAC)]),
        ("C. Acceso a los servicios", [["Localidad", "Agua potable: población con acceso", "Agua potable: viviendas con conexión", "Alcantarillado: población con acceso", "Alcantarillado: viviendas con conexión"]] +
         [[c, AGUA_POB[c], AGUA_VIV[c], SAN_POB[c], SAN_VIV[c]] for c in (CIUDAD, PALLAC)]),
        ("D. Continuidad y cloro residual por unidad productora", [["Unidad productora", "Población con servicio las 24 horas y los 7 días (personas)", "Viviendas con cloro residual igual o mayor que 0.5 mg/l"], [UPS[0][1], POB_24H, VIV_CLORO]])],
        [52, 26, 26, 28, 40])

    ws = wb.create_sheet("No conectados")
    hoja(ws, "Cómo se abastecen las viviendas no conectadas (encuesta de campo, julio de 2026)", [
        ("A. Compra a camión cisterna", [["Dato", "Valor"], ["Cilindros que compra cada familia a la semana", CISTERNA[0]], ["Pago por cilindro (S/)", CISTERNA[1]], ["Capacidad del cilindro (litros)", CISTERNA[2]]]),
        ("B. Acarreo desde la fuente", [["Integrante de la familia que acarrea", "Tiempo de acarreo por viaje (min)", "Viajes por día", "Baldes por viaje", "Capacidad del balde (litros)", "Propósito del viaje"]] +
         [[q, *v, "No laboral"] for q, v in ACARREO.items()] + [["Padre", "No acarrea", "", "", "", ""], ["Hijos menores", "No acarrean", "", "", "", ""]])], [44, 22, 14, 16, 20, 20])

    ws = wb.create_sheet("Unidades productoras")
    hoja(ws, "Unidades productoras existentes (coordenadas WGS84, zona 17S)", [
        ("A. Relación de unidades productoras", [["N°", "Servicio", "Nombre de la unidad productora", "Código", "Este", "Norte", "Población que atiende", "¿En Área Natural Protegida?", "¿En zona de restos arqueológicos?", "¿Zona inundable?"]] +
         [[i + 1, u[0].capitalize(), u[1], "", int(u[2]), int(u[3]), AMBOS, *u[4:]] for i, u in enumerate(UPS)]),
        ("B. Fuentes de la unidad productora de agua potable", [["Unidad productora", "Número de fuentes", "Tipo de fuente", "Nombre de las fuentes", "Tipo de sistema"], [UPS[0][1], *UP_AGUA_FUENTES]])],
        [34, 30, 44, 34, 30, 12, 26, 16, 18, 14])

    ws = wb.create_sheet("Activos agua")
    hoja(ws, "Activos del sistema de agua potable", [
        ("", [["Activo", "Unidad física", "Cantidad", "Dimensión física: unidad", "Dimensión física: cantidad", "Tipo de suelo", "¿Nivel freático?", "¿Falla geológica?", "Antigüedad (años)", "Estado", "¿Operativo?", "Lugar",
               "¿Documento de disponibilidad del terreno?", "Este", "Norte", "Descripción del estado actual"]] + [[a[0].strip(), *a[1:13], int(a[13]), int(a[14]), a[15]] for a in ACTIVOS_AGUA])],
        [34, 9, 9, 11, 11, 18, 10, 10, 11, 10, 10, 26, 14, 10, 10, 60])

    ws = wb.create_sheet("Activos alcantarillado")
    hoja(ws, "Sistema de alcantarillado sanitario", [
        ("A. Unidad productora", [["Unidad productora", "Sector que atiende", "Capacidad de diseño (l/s)", "Volumen de producción (l/s)", "Antigüedad (años)", "¿Operativo?", "Estado", "Este", "Norte", "Descripción del estado actual"],
                                  [*UP_ALC[:7], int(UP_ALC[7]), int(UP_ALC[8]), UP_ALC[9]]]),
        ("B. Activos", [["Activo", "Unidad física", "Cantidad", "Dimensión física: unidad", "Dimensión física: cantidad", "Tipo de suelo", "¿Nivel freático?", "¿Falla geológica?", "Antigüedad (años)", "¿Operativo?", "Estado",
                         "¿Documento de disponibilidad del terreno?", "Este", "Norte", "Descripción del estado actual"]] + [[*a[:12], int(a[12]), int(a[13]), a[14]] for a in ACTIVOS_ALC])],
        [40, 22, 12, 13, 13, 18, 11, 11, 11, 34, 11, 14, 10, 10, 56])

    ws = wb.create_sheet("PTAR")
    hoja(ws, "Tratamiento de aguas residuales", [
        ("A. Planta existente", [["Tipo de tratamiento", "Opción tecnológica", "Centro poblado", "Capacidad de diseño (l/s)", "Volumen tratado (l/s)", "Tipo de suelo", "¿Nivel freático?", "¿Falla geológica?", "Antigüedad (años)", "¿Operativo?", "Estado", "Este", "Norte",
                                  "Descripción del estado actual"], [*UP_PTAR[:11], int(UP_PTAR[11]), int(UP_PTAR[12]), UP_PTAR[13]]]),
        ("B. Cuerpo receptor", [["Nombre", "Distrito", "Aguas residuales vertidas (l/s)", "Aguas residuales tratadas (l/s)", "¿Cumple los LMP?", "¿Cumple los ECA?", "Este", "Norte", "Descripción del estado actual"], [*RECEPTOR[:6], int(RECEPTOR[6]), int(RECEPTOR[7]), RECEPTOR[8]]]),
        ("C. Activos", [["Activo", "Unidad física", "Cantidad", "Dimensión física: unidad", "Dimensión física: cantidad", "Antigüedad (años)", "¿Operativo?", "Estado", "¿Documento de disponibilidad del terreno?", "Este", "Norte", "Descripción del estado actual"]] +
         [[*a[:9], int(a[9]), int(a[10]), a[11]] for a in ACTIVOS_PTAR])], [30, 20, 18, 14, 13, 18, 14, 14, 34, 12, 12, 34, 10, 46])

    ws = wb.create_sheet("Gestión")
    hoja(ws, "Gestión operativa y mantenimiento de los servicios", [
        ("A. Gestión de los servicios", [["Servicio", "Operador", "¿Plan operativo?", "¿Dispone de personal, materiales y equipos?", "Cobertura", "Costo de operación y mantenimiento (S/ por mes)", "Pago por el servicio (S/ por mes)", "¿Subsidio?", "Conexiones domésticas",
                                          "Conexiones comerciales", "Conexiones estatales", "Conexiones sociales", "Restricciones para la operación y el mantenimiento"]] + [[s[0].capitalize(), s[1], s[2], s[3], pct(s[4]), *s[5:]] for s in GESTION]),
        ("B. Mantenimiento que realiza el operador", [["Sistema", "Activo", "Mantenimiento preventivo", "Mantenimiento correctivo", "Frecuencia", "Fecha del último mantenimiento", "Acciones realizadas"]] +
         [[NOMBRE_SISTEMA[s], m[0].strip(), *m[1:3], m[3].replace("Mas", "Más"), m[4], m[5]] for s in MANTENIMIENTO for m in MANTENIMIENTO[s]])], [32, 36, 30, 30, 14, 20, 40, 11, 13, 13, 13, 12, 50])

    ws = wb.create_sheet("Conexiones y consumos")
    hoja(ws, f"Conexiones existentes y consumo medio por conexión, {ANIO_BASE}", [
        ("", [["Categoría de usuario", "Conexiones de agua con micromedición", "Conexiones de agua sin micromedición", "Conexiones de alcantarillado", "Consumo con micromedición (m3/mes por conexión)", "Consumo sin micromedición (m3/mes por conexión)"]] +
         [[k, *v] for k, v in CONEXIONES.items()] + [["Total", *(sum(v[i] for v in CONEXIONES.values()) for i in range(3)), "", ""]]),
        ("", [["Nota"], ["No hay usuarios industriales en la localidad."]])], [26, 20, 20, 20, 24, 24])
    wb.save(SALIDA / "02_Informe_del_Operador_UGM_Celendin.xlsx")


# ================================================================== 03 fuentes de agua y características físicas (PDF con texto)

def doc03():
    qmin = {"Río Grande": Q_MIN_RIO_DICE}
    e = [P("INFORME DE CARACTERIZACIÓN FÍSICA Y DE FUENTES DE AGUA – CELENDÍN", "Title"),
         P("Consultor de la Unidad Formuladora, agosto de 2026", "Heading2"),
         P(f"<b>Proyecto:</b> {PROYECTO}."),
         P("1. Características físicas de las localidades", "Heading3"),
         tabla([["Localidad", "Tipo de suelo", "Altitud (m s. n. m.)", "Temperatura (°C)", "Precipitación anual (mm)", "Humedad relativa (%)", "Fuente"]] +
               [[c, v[0], miles(v[1]), v[2], miles(v[3]), v[4], FUENTE_FISICO] for c, v in FISICO.items()], [3.2, 3.4, 2.2, 2.2, 2.4, 2, 2.6]),
         P("2. Fuentes de agua evaluadas", "Heading3"),
         P("Las coordenadas son UTM, datum WGS84, zona 17S. El caudal mínimo se estimó para el mes más seco del periodo 1995 – 2025."),
         tabla([["Fuente", "Fecha de aforo", "Caudal aforado (l/s)", "Caudal mínimo estimado (l/s)", "Cota (m s. n. m.)", "Este", "Norte", "Uso actual"]] +
               [[f[0], f_(f[1]), f"{f[2]:.1f}", f"{qmin.get(f[0], f[3]):.1f}", miles(f[4]), f[5], f[6], f[7]] for f in FUENTES], [3.2, 2.2, 2, 2.4, 2, 1.9, 2, 2.3]),
         tabla([["Fuente", "¿Tiene disponibilidad hídrica?", "Documento", "Calidad del agua"]] + [[f[0], f[8], f[9], f[10]] for f in FUENTES], [3.2, 3, 5.8, 6]),
         P("El análisis de laboratorio de las dos fuentes indica que el agua SÍ necesita tratamiento antes de distribuirse: filtración y desinfección."),
         P("3. Caudal captado", "Heading3"),
         P("Hoy solo se capta el río Grande (30 l/s). La quebrada La Quintilla se usa para riego y se incorporará con el proyecto mediante un acuerdo de uso compartido con el comité de regantes.")]
    pdf("03_Informe_Fuentes_de_Agua_y_Caracteristicas_Fisicas.pdf", e)


# ================================================================== 04 planteamiento técnico (DOCX)

def documento():
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(1.8)
    return d


def tabla_doc(d, filas, tam=8):
    t = d.add_table(rows=len(filas), cols=len(filas[0]))
    t.style = "Table Grid"
    for i, fila in enumerate(filas):
        for j, v in enumerate(fila):
            celda = t.cell(i, j)
            celda.text = "" if v is None else str(v)
            for p in celda.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(tam)
                    r.font.bold = i == 0
    d.add_paragraph()


def doc04():
    d = documento()
    d.add_heading("Planteamiento técnico: horizonte, demanda, oferta y metas físicas", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_paragraph(f"Proyecto: {PROYECTO}.")
    d.add_heading("1. Horizonte de evaluación", 1)
    d.add_paragraph(f"Fase de ejecución: {MESES_EJECUCION} meses (3 meses de expediente técnico y 12 meses de obra). Fase de funcionamiento: {FUNCIONAMIENTO} años.")
    d.add_heading("2. Parámetros para la proyección de la demanda", 1)
    filas = [["Parámetro", "Sin proyecto", "Con proyecto"]]
    for f, rot, es_pct, sin, con in DEMANDA:
        con = PERDIDAS_CON_DICE if f == 26 else con  # el error que corrige la fe de erratas (10)
        filas.append([rot, pct(sin) if es_pct else num(sin), pct(con) if es_pct else num(con)])
    tabla_doc(d, filas)
    d.add_heading("3. Oferta actual y optimizada", 1)
    d.add_paragraph("La oferta optimizada es la que se logra con mejoras de gestión, sin inversión.")
    tabla_doc(d, [["Activo", "Capacidad actual", "Oferta optimizada"]] + [[r, num(a), num(o)] for _f, r, a, o in OFERTA])
    d.add_paragraph("El sistema no tiene líneas de impulsión: funciona por gravedad.")
    d.add_heading("4. Análisis técnico de la alternativa elegida", 1)
    for s in ("agua", "alc", "ptar"):
        loc, tam, tec, plan = ANALISIS_TECNICO[s]
        d.add_heading(NOMBRE_SISTEMA[s], 2)
        tabla_doc(d, [["Aspecto", "Factores empleados"], ["Localización", loc], ["Tamaño", tam], ["Tecnología", tec], ["Planteamiento técnico", plan]])
    d.add_heading("5. Metas físicas de la alternativa elegida", 1)
    for k, s in enumerate(("agua", "alc", "ptar")):
        d.add_paragraph(f"5.{k + 1} {NOMBRE_SISTEMA[s]}")
        tabla_doc(d, [["Naturaleza", "Componente", "Factor productivo", "Unidad física", "Cantidad", "Dimensión física", "Cantidad", "Material o característica", "Disponibilidad del terreno"]] +
                  [[c[0], c[1].strip(), c[5], c[6], num(c[7]), c[8].replace("ML", "ml").replace("M3", "m3").replace("L/S", "l/s"), num(c[9]), c[10], c[11]] for c in COMP[s]], 7)
    d.add_paragraph("5.4 Intangibles")
    tabla_doc(d, [["Naturaleza", "Acción", "Factor productivo", "Unidad", "Cantidad"]] + [[c[0], c[1], c[5], c[6].strip(), num(c[7])] for c in COMP["int"]], 7.5)
    d.save(SALIDA / "04_Planteamiento_Tecnico_Demanda_Oferta_Metas.docx")


# ================================================================== 05 diagnóstico (PPTX)

def doc05():
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.87), PCm(19.05)

    def diapositiva(titulo):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        tb = s.shapes.add_textbox(PCm(1), PCm(0.5), PCm(31.8), PCm(1.6)).text_frame
        tb.text = titulo
        tb.paragraphs[0].runs[0].font.size, tb.paragraphs[0].runs[0].font.bold = PPt(24), True
        pie = s.shapes.add_textbox(PCm(1), PCm(18), PCm(31.8), PCm(0.8)).text_frame
        pie.text = AVISO
        pie.paragraphs[0].runs[0].font.size = PPt(9)
        return s

    def texto(s, t, top, tam=15, alto=2.5):
        tf = s.shapes.add_textbox(PCm(1), PCm(top), PCm(31.8), PCm(alto)).text_frame
        tf.word_wrap = True
        tf.text = t
        for p in tf.paragraphs:
            for r in p.runs:
                r.font.size = PPt(tam)

    def tabla_ppt(s, filas, top, anchos, tam=11, alto=0.9):
        g = s.shapes.add_table(len(filas), len(filas[0]), PCm(1), PCm(top), PCm(sum(anchos)), PCm(alto * len(filas))).table
        for j, a in enumerate(anchos):
            g.columns[j].width = PCm(a)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                celda = g.cell(i, j)
                celda.text = str(v)
                for p in celda.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size, r.font.bold = PPt(tam), i == 0

    s = diapositiva("Diagnóstico de los servicios de saneamiento de Celendín")
    texto(s, "Taller de diagnóstico con el operador, autoridades y usuarios. Celendín, 22 de octubre de 2026.", 3, 18)
    s = diapositiva("1. Estado de los servicios (visita de campo, octubre de 2026)")
    tabla_ppt(s, [["Componente", "Situación encontrada"], ["Planta de tratamiento de agua potable", f"Capacidad actual: {PTAP_PPT} l/s (medida en el vertedero de ingreso); filtros lentos colmatados"],
                  ["Continuidad", f"{HORAS_HOY} horas al día en promedio"], ["Planta de tratamiento de aguas residuales", "Fuera de servicio desde 2019"]], 3, [11, 20.8], 14, 1.4)
    s = diapositiva("2. Problema central, efectos y causas")
    texto(s, f"Problema central: {PROBLEMA}.\nEfectos: {EFECTOS}.", 2.2, 13, 3)
    nombres = {"agua": "Agua potable", "alc": "Alcantarillado sanitario", "ptar": "Tratamiento de aguas residuales", "gestion": "Gestión de los servicios"}
    tabla_ppt(s, [["Sistema", "Causa directa", "Causas indirectas"]] + [[nombres[k], v[0], "\n".join(f"{i + 1}. {x}" for i, x in enumerate(v[1]))] for k, v in CAUSAS.items()], 5.6, [5.5, 10.3, 16], 12, 1.9)
    s = diapositiva("3. Objetivo central, fines y medios")
    texto(s, f"Objetivo central: {OBJETIVO}.\nFin: {FIN}.", 2.2, 13, 3)
    tabla_ppt(s, [["Sistema", "Medio de primer nivel", "Medios fundamentales"]] + [[nombres[k], v[0], "\n".join(f"{i + 1}. {x}" for i, x in enumerate(v[1]))] for k, v in MEDIOS.items()], 5.6, [5.5, 10.3, 16], 12, 1.9)
    s = diapositiva("4. Matriz de involucrados")
    tabla_ppt(s, [["Involucrado", "Posición", "Interés", "Estrategia", "Compromiso"]] + [[i[0], i[1].replace("Coperante", "Cooperante"), *i[2:]] for i in INVOLUCRADOS], 2.4, [7.5, 3, 7.2, 7.4, 6.7], 12, 1.8)
    s = diapositiva("5. Vulnerabilidad de las unidades productoras")
    tabla_ppt(s, [["Unidad productora", "Fragilidad: tipo de construcción", "Fragilidad: aplicación de normas de construcción", "Resiliencia: capacidad de los operadores para responder ante un evento natural",
                   "Resiliencia: capacidad de respuesta de la organización ante una contingencia", "Resiliencia: capacidad financiera de la entidad", "Resiliencia: existencia de recursos financieros para la respuesta"]] +
              [[UPS[k][1], *v] for k, v in enumerate(VULNERABILIDAD)], 2.6, [7.2, 3.8, 4, 4.4, 4.4, 4, 4], 12, 2)
    texto(s, "Escala: grado de vulnerabilidad Bajo, Medio, Alto o Muy alto.", 13, 13, 1.5)
    prs.save(SALIDA / "05_Diagnostico_Arbol_e_Involucrados.pptx")


# ================================================================== 06 foto del cuadro de peligros (JPG)

def doc06():
    cortos = {"SISTEMA DE AGUA POTABLE": "Sistema de agua potable", "SISTEMA DE TRATAMIENTO DE AGUAS RESIDUALES": "Sistema de trat. de aguas residuales", "TODOS LOS SISTEMAS": "Todos los sistemas"}
    filas = [["Peligro", "¿Antecedentes?", "Frecuencia", "Intensidad", "Grado de peligro", "¿Cambios futuros?", "Características de los cambios", "Exposición", "UP expuesta"]]
    filas += [[p[0], p[1], p[2], p[3], p[4], p[5], p[6] or "—", p[7], cortos[p[8]]] for p in PELIGROS]
    im = imagen_tabla(filas, [130, 120, 90, 90, 130, 140, 310, 90, 260], "Cuadro 4. Peligros en el área de estudio de Celendín y exposición de las unidades productoras (taller del 22/10/2026)",
                      notas=["Exposición: grado Bajo, Medio o Alto de la unidad productora (UP) frente a cada peligro."])
    im = im.rotate(0.6, expand=True, fillcolor="white").filter(ImageFilter.GaussianBlur(0.5))
    im.save(SALIDA / "06_Foto_Cuadro_de_Peligros.jpg", quality=88)


# ================================================================== 07 acuerdo de concejo (PDF escaneado, sin texto)

def doc07():
    lineas = ["MUNICIPALIDAD PROVINCIAL DE CELENDÍN", "ACUERDO DE CONCEJO N° 071-2026-MPC", "Celendín, 12 de noviembre de 2026", "",
              "VISTO: el proyecto de ampliación y mejoramiento de los sistemas de agua potable,", "alcantarillado y tratamiento de aguas residuales de Celendín y Pallac.", "",
              "SE ACUERDA:", "Artículo 1. Aprobar que el proyecto se ejecute por administración indirecta, por", "contrata.",
              "Artículo 2. Financiar el proyecto con recursos determinados (canon y sobrecanon).", "Artículo 3. Encargar la operación y el mantenimiento de los sistemas, por los 20 años",
              "del horizonte, a la siguiente entidad:", "UNIDAD DE GESTIÓN MUNICIPAL DE AGUA Y SANEAMIENTO DE CELENDÍN.", "Artículo 4. Disponer el terreno municipal de 1.8 ha para la planta de tratamiento.",
              "", "Regístrese, comuníquese y cúmplase.", "", "                                                   (firma y sello ficticios)", "                                                   Alcaldía"]
    im = pagina_escaneada(lineas)
    ruta = SALIDA / "_acuerdo.jpg"
    im.save(ruta, quality=80)
    c = canvas.Canvas(str(SALIDA / "07_Acuerdo_de_Concejo_Escaneado.pdf"), pagesize=A4)
    c.drawImage(ImageReader(str(ruta)), 0, 0, A4[0], A4[1])
    c.save()
    ruta.unlink()


# ================================================================== 08 presupuesto y cronogramas (XLSX)

def doc08():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Presupuesto alternativa 1"
    cab = ["Naturaleza", "Componente", "Unidad", "Cantidad", "Costo unitario directo (S/)", "Costo directo (S/)"]

    def presupuesto(alt):
        cuadros = [("Porcentajes del presupuesto (ejecución por contrata)", [["Concepto", "Porcentaje"], ["Gastos generales", pct(GG)], ["Utilidad", pct(UTI)], ["IGV", pct(IGV)]])]
        for s in ("agua", "alc", "ptar", "int"):
            filas = [cab]
            for c in COMP[s]:
                cu = PTAR_ALT2 if alt == 2 and c[1] == "Tratamiento de agua residual" else c[4]
                filas.append([c[0], c[1].strip(), c[2], c[3], cu, r2(c[3] * cu)])
            cd, base, tot = INV[alt][s]
            filas.append(["", "Costo directo del sistema" if s != "int" else "Costo directo de intangibles", "", "", "", r2(cd)])
            if s in FLETE:
                filas += [["", "Mitigación ambiental (monto total del sistema)", "", "", "", MITIGACION[s]], ["", "Flete (monto total del sistema)", "", "", "", FLETE[s]]]
            filas += [["", "Gastos generales, utilidad e IGV", "", "", "", r2(tot - base)], ["", f"COSTO TOTAL – {NOMBRE_SISTEMA[s].upper()}", "", "", "", r2(tot)]]
            cuadros.append((NOMBRE_SISTEMA[s], filas))
        cuadros.append(("Costos indirectos de inversión (montos totales, ya con impuestos)", [["", "Concepto", "Unidad", "Cantidad", "Costo unitario (S/)", "Costo total (S/)"]] + [["", i[0], i[1], i[2], i[3], i[2] * i[3]] for i in INDIRECTOS]))
        cuadros.append(("Resumen", [["", "Concepto", "", "", "", "Monto (S/)"], ["", "Costo de inversión sin control concurrente", "", "", "", r2(TOTAL_SIN_CC[alt])],
                                    ["", "Control concurrente (Ley N.° 31358)", "", "", "", CONTROL_CONCURRENTE], ["", "COSTO TOTAL DE INVERSIÓN", "", "", "", r2(TOTAL[alt])]]))
        return cuadros

    anchos = [26, 52, 18, 12, 24, 20]
    hoja(ws, "Presupuesto de inversión a precios de mercado – ALTERNATIVA 1 (elegida)", presupuesto(1), anchos)

    ws = wb.create_sheet("Cronograma físico")
    per = [f"Trimestre {i + 1}" for i in range(N_PERIODOS)]
    cuadros = []
    for s in ("agua", "alc", "ptar", "int"):
        ini, ter = FECHAS_FISICAS[s]
        cuadros.append((f"{NOMBRE_SISTEMA[s]} – inicio {f_(ini)}, término {f_(ter)}", [["Componente", "Unidad", "Meta total"] + per] +
                        [[f"{c[1].strip()} ({c[0].lower()})", c[2], c[3]] + [x or None for x in list(c[12]) + [0] * (N_PERIODOS - len(c[12]))] for c in COMP[s]]))
    cuadros.append(("Costos indirectos (fracción del servicio ejecutada en cada trimestre)", [["Concepto", "Unidad", "Meta total"] + per + ["Inicio", "Término"]] +
                    [[i[0], i[1], i[2]] + [x or None for x in list(i[4]) + [0] * (N_PERIODOS - len(i[4]))] + [i[5], i[6]] for i in INDIRECTOS]))
    hoja(ws, "Cronograma de ejecución física por trimestre (cantidad de la meta ejecutada en cada trimestre) – ALTERNATIVA 1", cuadros, [58, 18, 12, 14, 14, 14, 14, 14, 13, 13])

    ws = wb.create_sheet("Cronograma financiero")
    cuadros = [(NOMBRE_SISTEMA[s], [["Componente", "Fecha de inicio", "Fecha de término"]] + [[f"{c[1].strip()} ({c[0].lower()})", c[13], c[14]] for c in COMP[s]]) for s in ("agua", "alc", "ptar")]
    cuadros.append((NOMBRE_SISTEMA["int"], [["Concepto", "Fecha de inicio"], ["Intangibles (todas las acciones)", COMP["int"][0][13]]]))
    cuadros.append(("Costos indirectos", [["Concepto", "Fecha de inicio", "Fecha de término"]] + [[i[0], i[5], i[6]] for i in INDIRECTOS]))
    hoja(ws, "Fechas del cronograma de ejecución financiera – ALTERNATIVA 1 (los montos siguen el avance físico)", cuadros, [58, 18, 18])

    ws = wb.create_sheet("Presupuesto alternativa 2")
    hoja(ws, "Presupuesto de inversión a precios de mercado – ALTERNATIVA 2 (no elegida; PTAR de lodos activados)", presupuesto(2), anchos)
    wb.save(SALIDA / "08_Presupuesto_y_Cronogramas.xlsx")


# ================================================================== 09 operación y mantenimiento, evaluación y sostenibilidad (DOCX)

def doc09():
    d = documento()
    d.add_heading("Operación y mantenimiento, evaluación social y sostenibilidad", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_heading("1. Costos de operación y mantenimiento de la alternativa 1 (precios de mercado)", 1)
    d.add_paragraph("El costo anual de cada rubro es cantidad × costo unitario × frecuencia anual (veces al año).")
    cab = ["Rubro", "Unidad", "Con proyecto: cantidad", "Con proyecto: costo unitario (S/)", "Con proyecto: frecuencia anual", "Sin proyecto: cantidad", "Sin proyecto: costo unitario (S/)", "Sin proyecto: frecuencia anual"]
    for srv, titulo, tot, totsin in (("agua", "Agua potable", OYM_AGUA, OYM_AGUA_SIN), ("san", "Alcantarillado sanitario y tratamiento de aguas residuales", OYM_SAN, OYM_SAN_SIN)):
        d.add_heading(titulo, 2)
        for (s, nom, _f), filas in OYM.items():
            if s != srv:
                continue
            d.add_paragraph(nom)
            tabla_doc(d, [cab] + [[r, um] + ([num(x) for x in par[0]] if par and par[0] else ["–"] * 3) + ([num(x) for x in par[1]] if par and par[1] else ["–"] * 3) for r, um, par in zip(RUBROS, UM_RUBRO, filas)], 7.5)
        d.add_paragraph(f"Costo anual de operación y mantenimiento: con proyecto S/ {miles(tot, 2)}; sin proyecto S/ {miles(totsin, 2)}.")
    d.add_paragraph(f"El desinfectante (hipoclorito de calcio) se presupuesta aparte, por consumo: precio S/ {PRECIO_CLORO:.2f} por kilogramo.")
    d.add_paragraph(f"Alternativa 2 (lodos activados): la operación del saneamiento sube a S/ {miles(OYM_ALT2[105][1])} por mes en equipos y S/ {miles(OYM_ALT2[106][1])} por mes en servicios (energía de los sopladores); lo demás es igual.")

    d.add_heading("2. Beneficio social del agua potable", 1)
    tabla_doc(d, [["Parámetro", "Valor"], ["Forma de abastecimiento de los no conectados", "Por camión cisterna, con pago por volumen de agua, más acarreo"],
                  ["Valor social del tiempo, propósito laboral, ámbito urbano (S/ por hora)", VST], ["Factor de corrección, propósito no laboral, adultos", FC_ADULTOS], ["Factor de corrección, propósito no laboral, menores", FC_MENORES],
                  ["Propósito del acarreo de la madre y de los hijos mayores", "No laboral"],
                  ["Situación actual de los conectados", "Conectados sin medición (la micromedición efectiva es de 20 %)"], ["Tarifa que pagan los usuarios con micromedición (S/ por m3)", f"{TARIFA:.2f}"],
                  ["Consumo de saturación (m3 al mes por familia)", num(SATURACION)], ["Consumo con racionamiento, sin medición (m3 al mes por familia)", RACIONAMIENTO],
                  ["Situación con proyecto", "Conectados con medición (100 % de micromedición)"]])

    d.add_heading("3. Costos a precios sociales", 1)
    d.add_paragraph("Desagregado del costo total de inversión de cada sistema (S/ con IGV) de la alternativa 1 y factores de corrección para la sierra:")
    tabla_doc(d, [["Rubro", "Agua potable", "Alcantarillado sanitario", "Tratamiento de aguas residuales", "Intangibles", "Factor de corrección"]] +
              [[r] + [miles(DESAGREGADO[s][k], 2) if DESAGREGADO[s][k] else "–" for s in ("agua", "alc", "ptar", "int")] + [fc] for k, (r, fc) in enumerate(FACTORES)] +
              [["Total"] + [miles(r2(INV[1][s][2]), 2) for s in ("agua", "alc", "ptar", "int")] + [""]], 7.5)
    d.add_paragraph(f"Factor de corrección del expediente técnico (estudio definitivo), la supervisión, la gestión del proyecto y la liquidación: {FC_INDIRECTOS}.")
    d.add_paragraph("Factores de corrección de la operación y el mantenimiento, iguales con y sin proyecto, en agua potable y en saneamiento (operación, mantenimiento rutinario y periódico): "
                    + "; ".join(f"{r.lower()} {fc}" for r, fc in FACTORES[1:5]) + f". El desinfectante se corrige como bien no transable ({FACTORES[1][1]}). No hay bienes transables ni combustible en la operación y el mantenimiento.")

    d.add_heading("4. Evaluación social", 1)
    e1, e2 = EVAL[1], EVAL[2]
    d.add_paragraph(f"Tasa social de descuento: {pct(TSD)}, tanto en la evaluación costo beneficio del agua potable como en la de costo efectividad del saneamiento y en el cálculo de la tarifa.")
    tabla_doc(d, [["Indicador", "Alternativa 1 (elegida)", "Alternativa 2"], ["Inversión a precio de mercado, sin control concurrente (S/)", miles(e1["inversion"], 2), miles(e2["inversion"], 2)],
                  ["Inversión a precio social (S/)", miles(e1["social"], 2), miles(e2["social"], 2)], ["VAN social del agua potable (S/)", miles(e1["van"], 2), miles(e2["van"], 2)],
                  ["TIR social del agua potable", f"{e1['tir'] * 100:.2f} %", f"{e2['tir'] * 100:.2f} %"], ["ICE del saneamiento (S/ por habitante)", miles(e1["ice"], 2), miles(e2["ice"], 2)]])

    d.add_heading("5. Sostenibilidad", 1)
    d.add_paragraph("Reposición de equipos a precios privados (micromedidores, instrumentos y SCADA): " + "; ".join(f"año {a}, S/ {miles(v)}" for a, v in REPOSICION.items()) + ". En los demás años no hay reposición.")
    d.add_paragraph(f"Tarifa media de largo plazo: S/ {e1['tarifa_total']:.2f} por m3 (inversión, operación y mantenimiento) y S/ {e1['tarifa_om']:.2f} por m3 si solo cubre la operación y el mantenimiento.")
    d.add_paragraph("La modalidad de ejecución, la fuente de financiamiento y la entidad que operará los sistemas están en el acuerdo de concejo (07).")

    d.add_heading("6. Riesgos", 1)
    tabla_doc(d, [["Tipo de riesgo", "Descripción", "Probabilidad de ocurrencia", "Impacto", "Medida de mitigación"]] + [[r[0], r[1], r[2].capitalize(), r[3].capitalize(), r[4]] for r in RIESGOS])
    d.add_heading("7. Impacto ambiental", 1)
    d.add_paragraph("Durante la ejecución. Impactos negativos: " + "; ".join(f"({i + 1}) {x[0].lower()}{x[1:]}" for i, x in enumerate(IMPACTOS_EJEC)) + f". Medidas de mitigación: {MITIGACION_EJEC[0].lower()}{MITIGACION_EJEC[1:]}. Su costo está en el presupuesto.")
    d.add_paragraph("Durante el funcionamiento:")
    tabla_doc(d, [["Impacto negativo", "Medidas de mitigación", "Costo anual (S/)"]] + [[a, b, miles(c)] for a, b, c in IMPACTOS_FUNC])
    d.add_heading("8. Marco lógico de la alternativa elegida", 1)
    niveles = {9: "Fin", 10: "Propósito", 11: "Componente 1: agua potable", 12: "Componente 2: alcantarillado sanitario", 13: "Componente 3: tratamiento de aguas residuales", 15: "Componente: gestión de los servicios"}
    tabla_doc(d, [["Nivel", "Indicador"]] + [[niveles[f], t] for f, t in INDICADORES.items()])
    tabla_doc(d, [["Acción", "Indicador (meta)"]] + [list(a) for a in ACCIONES])
    d.add_heading("9. Conclusiones y recomendaciones", 1)
    d.add_paragraph(CONCLUSION)
    d.save(SALIDA / "09_OyM_Evaluacion_Social_y_Sostenibilidad.docx")


# ================================================================== 10 fe de erratas (TXT)

def doc10():
    (SALIDA / "10_Fe_de_Erratas.txt").write_text(f"""{AVISO}

MUNICIPALIDAD PROVINCIAL DE CELENDÍN - UNIDAD FORMULADORA
FE DE ERRATAS N° 002-2026

Celendín, 3 de diciembre de 2026

Se corrigen los siguientes datos de los documentos del proyecto:

1. Documento 03, Informe de fuentes de agua, cuadro de la sección 2, fuente «Río Grande»:
   DICE:       caudal mínimo estimado = {Q_MIN_RIO_DICE}.0 l/s
   DEBE DECIR: caudal mínimo estimado = {FUENTES[0][3]}.0 l/s
   (error de digitación: el mínimo no puede ser mayor que el caudal aforado de 52.0 l/s)

2. Documento 04, Planteamiento técnico, cuadro de la sección 2, fila «Pérdidas de agua», columna «Con proyecto»:
   DICE:       {pct(PERDIDAS_CON_DICE)}
   DEBE DECIR: {pct(DEMANDA[3][4])}

Los demás datos de los documentos no cambian.
""", encoding="utf-8")


def leeme():
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: ampliación y mejoramiento del agua potable y el alcantarillado, con planta de tratamiento, de la ciudad de Celendín y
el centro poblado Pallac (Cajamarca). Plantilla: fte-saneamiento-urbano (hoja principal «Aspectos Generales»).
Lo generan generar_caso_celendin.py (documentos) y esperado_caso_celendin.py (esperado.json), en la carpeta de arriba.

Documentos
  01 PDF    Resumen ejecutivo: 1.1 a 1.3, alternativas (2.5), brecha (2.6), indicadores (4.4) y conclusión (4.11).
  02 XLSX   Informe del operador: 2.2.1 a 2.2.4, 2.2.8, 2.3 y 3.2.1 (conexiones y consumos).
  03 PDF    Características físicas (2.1.3) y fuentes de agua (2.1.4).
  04 DOCX   Horizonte (3.1), parámetros (3.2.1), oferta (3.3) y análisis técnico y metas (3.5).
  05 PPTX   Problema, causas, medios, involucrados (2.3 a 2.5) y vulnerabilidad (2.2.7).
  06 JPG    Foto del cuadro de peligros (2.1.5) y de la exposición (2.2.6).
  07 PDF    Acuerdo de concejo escaneado, sin texto: modalidad, financiamiento (4.7) y operador (4.6.2).
  08 XLSX   Presupuesto (3.6.1), cronograma físico (3.6.3) y financiero (3.6.4); también el de la alternativa 2.
  09 DOCX   O&M (3.7), beneficio y precios sociales (4.1 a 4.4), sostenibilidad, riesgos, ambiente y marco lógico.
  10 TXT    Fe de erratas.

Trampas
  Conflictos: población de Pallac (02: {miles(POB[PALLAC])}; 01: {miles(POB_PALLAC_INEI)}), ingreso familiar de la ciudad (02: {miles(INGRESO[CIUDAD])}; 01: {miles(INGRESO_CIUDAD_INEI)}) y
    capacidad actual de la planta de agua (04: 25 l/s; 05: {PTAP_PPT} l/s).
  Fe de erratas: caudal mínimo del río Grande ({Q_MIN_RIO_DICE} -> {FUENTES[0][3]} l/s) y pérdidas con proyecto ({pct(PERDIDAS_CON_DICE)} -> {pct(DEMANDA[3][4])}).
  Sin dato en los documentos: responsable de la UEI y código de las unidades productoras.
  No deben entrar: montos de la alternativa 2 en el presupuesto, los 12 meses de obra como fase de ejecución.

No interviene UBS, así que 2.2.5, 3.6.1.D, 3.7.2 (UBS) y las partes de UBS quedan vacías; tampoco hay alternativa 3.

Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-saneamiento-urbano/caso-celendin
""", encoding="utf-8")


if __name__ == "__main__":
    _importar()
    SALIDA.mkdir(exist_ok=True)
    for viejo in SALIDA.iterdir():
        if viejo.is_file() and viejo.name != "esperado.json":
            viejo.unlink()
    for f in (doc01, doc02, doc03, doc04, doc05, doc06, doc07, doc08, doc09, doc10, leeme):
        f()
    for a in sorted(SALIDA.iterdir()):
        print(f"{a.stat().st_size:>9}  {a.name}")
