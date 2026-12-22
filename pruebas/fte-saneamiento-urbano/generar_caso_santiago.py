"""Genera los documentos del caso de prueba «Agua potable por bombeo, alcantarillado y UBS en Santiago (Ica)» para la FTE de
Saneamiento Urbano (MVCS; plantilla conocimiento/plantillas/fte-saneamiento-urbano).

Caso ficticio pero verosímil, pensado para ejercitar lo que el caso Celendín deja vacío: el Gobierno Regional de Ica (costa)
formula la ampliación y mejoramiento del agua potable (pozos tubulares, estaciones de bombeo, línea de impulsión, reservorio
elevado), la ampliación del alcantarillado (con cámara de bombeo de desagüe) y la creación de unidades básicas de saneamiento
(UBS) para la localidad de Santiago, el centro poblado La Venta Baja y el sector Santa Dominguita. 13 000 habitantes en 2026.
Opera una EPS, se ejecuta por administración directa (sin utilidad ni IGV) y los cronogramas van por bimestre. La planta de
tratamiento de aguas residuales NO se interviene. Dos alternativas que solo difieren en la fuente de agua (pozos / canal).
El distrito y su ubigeo son reales; las coordenadas son aproximadas y la EPS, los sectores, las cifras, los nombres y las
resoluciones son ficticios.

Salida (caso-santiago/): 10 documentos de formatos variados, cada uno con la marca «CASO DE PRUEBA – DATOS FICTICIOS», y
LEEME.txt. El esperado lo arma esperado_caso_santiago.py con estos mismos datos.

Trampas puestas a propósito:
  - conflictos: antigüedad del reservorio (informe de la EPS 02: 34 años; taller 05: 29), pago mensual por el agua (02: S/ 26.40,
    facturación; evaluación 09: S/ 32.00, encuesta) y tasa de percolación del sector de las UBS (estudio 04: 4 min/cm; 05: 6);
  - fe de erratas (10): tasa de crecimiento (el 02 dice 2.1 %, vale 1.2 %) y horas de bombeo con proyecto (el 04 dice 12, vale 18);
  - no están en ningún documento: quién formuló la ficha, el ingreso familiar de Santa Dominguita y el código de las UP.

Uso:  python pruebas/fte-saneamiento-urbano/generar_caso_santiago.py   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import csv
import datetime
import os
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())

SALIDA = Path(__file__).resolve().parent / "caso-santiago"
AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE SANEAMIENTO URBANO (no es un documento oficial)"
F = datetime.date

# ================================================================== 1. aspectos generales (01, 06)
ENTIDAD = "Gobierno Regional de Ica"
UF_NOMBRE = "Unidad Formuladora de la Gerencia Regional de Infraestructura"
UF_RESPONSABLE = "Ing. Rosaura Huamaní Legua"  # quién formuló la ficha NO está en los documentos
UEI_NOMBRE = "Subgerencia de Obras"  # solo en la resolución escaneada (06)
UEI_RESPONSABLE = "Ing. Teodoro Anicama Pecho"
PROYECTO = ("AMPLIACIÓN Y MEJORAMIENTO DEL SERVICIO DE AGUA POTABLE, AMPLIACIÓN DEL SERVICIO DE ALCANTARILLADO SANITARIO Y CREACIÓN DEL "
            "SERVICIO DE SANEAMIENTO BÁSICO EN LA LOCALIDAD DE SANTIAGO, EL CENTRO POBLADO LA VENTA BAJA Y EL SECTOR SANTA DOMINGUITA, "
            "DISTRITO DE SANTIAGO, PROVINCIA DE ICA, DEPARTAMENTO DE ICA")
SISTEMAS = [("AMPLIACIÓN Y MEJORAMIENTO", "SERVICIO DE AGUA POTABLE", "SISTEMA DE AGUA POTABLE"),
            ("AMPLIACIÓN", "SERVICIO DE SANEAMIENTO", "SISTEMA DE ALCANTARILLADO SANITARIO"),
            ("CREACIÓN", "SERVICIO DE SANEAMIENTO", "SISTEMA DE SANEAMIENTO BÁSICO")]
UBIGEO = "110111"
STGO, VENTA, DOMI = "Localidad de Santiago", "Centro poblado La Venta Baja", "Sector Santa Dominguita"
LOCALIDADES = (STGO, VENTA, DOMI)
RED = "Santiago y La Venta Baja"
PTAR_AJENA = ("Las aguas residuales recolectadas se conducen a las lagunas de estabilización de Yaurilla, que pertenecen a otra unidad productora "
              "de la EPS (la de la ciudad de Ica), están fuera del área de influencia, tienen capacidad disponible y no forman parte de este "
              "proyecto ni de su diagnóstico")

# ================================================================== 2.1 área de estudio (03, 04, 05)
REGION = "COSTA"
FISICO = {STGO: ("Arena limosa", 378, "15-32", 8, 68), VENTA: ("Arena fina con limo", 372, "15-32", 8, 68), DOMI: ("Arena gravosa suelta", 385, "14-33", 9, 66)}
FUENTE_FISICO = "SENAMHI, estación San Camilo"
# nombre, fecha, Q aforado, Q mínimo, cota, este, norte, uso, ¿disponibilidad?, documento, calidad
FUENTES = [("Pozo tubular P-1", F(2026, 7, 14), 22, 20, 376, "424180", "8430650", "Consumo humano", "SI", "R.D. N° 0412-2019-ANA-AAA.CHCH", "Ningún parámetro supera los LMP"),
           ("Pozo tubular P-2", F(2026, 7, 15), 18, 15, 374, "424960", "8430120", "Consumo humano", "SI", "R.D. N° 0413-2019-ANA-AAA.CHCH", "Ningún parámetro supera los LMP"),
           ("Pozo tubular P-3", F(2026, 7, 21), 20, 18, 381, "425730", "8431480", "Sin uso", "NO", "En trámite", "Ningún parámetro supera los LMP")]
# peligro: antecedentes, frecuencia, intensidad, grado, ¿cambios?, características, exposición, UP expuesta (taller 05)
PELIGROS = [("Sismos", "SI", "Medio", "Alto", "Alto", "No", "", "Alto", "TODOS LOS SISTEMAS"),
            ("Inundaciones", "SI", "Medio", "Alto", "Alto", "Si", "Crecidas del río Ica más frecuentes con el Fenómeno El Niño", "Medio", "SISTEMA DE ALCANTARILLADO SANITARIO"),
            ("Sequías", "SI", "Alto", "Medio", "Alto", "Si", "Descenso del nivel del acuífero por sobreexplotación agrícola", "Alto", "SISTEMA DE AGUA POTABLE"),
            ("Vientos fuertes", "SI", "Medio", "Bajo", "Bajo", "No", "", "Bajo", "SISTEMA DE AGUA POTABLE")]

# ================================================================== 2.2 unidades productoras (02, 05)
UPS = [("SERVICIO DE AGUA POTABLE", "Sistema de Agua Potable de Santiago", "424620", "8430410", "NO", "NO", "NO"),
       ("SERVICIO DE SANEAMIENTO", "Sistema de Alcantarillado Sanitario de Santiago", "423890", "8429760", "NO", "NO", "SI")]
UP_AGUA_FUENTES = (2, "Subterranea", "Pozos tubulares P-1 y P-2", "Sistema de agua por bombeo")
# activo, UM física, cantidad, UM dimensión, cantidad, suelo, nivel freático, falla, antigüedad, estado, operativo, lugar, documento, este, norte, descripción
ACTIVOS_AGUA = [
    ("Captación subterránea", "und", 2, "und", 2, "Arena gravosa", "SI", "NO", 31, "Regular", "Si", "Sector Casa Blanca", "SI", "424180", "8430650", "Dos pozos tubulares de 80 m; el P-2 tiene los filtros incrustados y rinde menos"),
    ("Estación de bombeo  ", "und", 2, "und", 2, "Arena gravosa", "SI", "NO", 14, "Malo", "Si", "Sector Casa Blanca", "SI", "424190", "8430640", "Electrobombas sumergibles de 40 HP con tableros obsoletos y sin equipo de reserva"),
    ("Línea de impulsión", "und", 1, "ml", 1850, "Arena limosa", "NO", "NO", 31, "Malo", "Si", "Pozos al reservorio", "SI", "424400", "8430520", "Tubería de asbesto cemento de 8 pulgadas con roturas por golpe de ariete"),
    ("Reservorio", "und", 1, "m3", 600, "Arena limosa", "NO", "NO", 34, "Regular", "Si", "Cerrillo San Juan", "SI", "424620", "8430410", "Reservorio elevado de concreto con fisuras en la cuba y escalera corroída"),
    ("Línea de aducción", "und", 1, "ml", 940, "Arena limosa", "NO", "NO", 31, "Regular", "Si", "Av. Panamericana", "SI", "424300", "8430200", "Tubería de asbesto cemento de 10 pulgadas sin válvulas de control"),
    ("Redes de distribución", "und", 1, "ml", 31400, "Arena limosa", "NO", "NO", 26, "Malo", "Si", "Casco urbano", "SI", "423950", "8429900", "La mitad de la red es de asbesto cemento y tiene fugas frecuentes"),
    ("Conexiones domiciliarias", "und", 2824, "und", 2824, "Arena limosa", "NO", "NO", 20, "Regular", "Si", "Casco urbano", "SI", "423950", "8429900", "Abrazaderas y llaves de paso deterioradas en la zona antigua"),
    ("Micromedición", "und", 2404, "und", 2404, "Arena limosa", "NO", "NO", 11, "Regular", "Si", "Casco urbano", "SI", "423950", "8429900", "2 404 medidores; un tercio superó su vida útil")]
RESERVORIO_TALLER = 29  # CONFLICTO: antigüedad del reservorio (02: 34 años; taller 05: 29)
UP_ALC = ("Sistema de Alcantarillado Sanitario de Santiago", RED, 48, 31.5, 28, "SI", "REGULAR", "423890", "8429760", "Colectores de concreto con sedimentos y una cámara de bombeo que rebosa en las horas punta")
# activo, UM física, cantidad, UM dim, cantidad, suelo, NF, falla, antigüedad, operativo, estado, documento, este, norte, descripción
ACTIVOS_ALC = [
    ("Colector secundario", "und", 1, "ml", 19800, "Arena limosa", "NO", "NO", 28, "SI", "REGULAR", "SI", "423900", "8429800", "Tubería de concreto simple de 8 pulgadas con sedimentos y juntas abiertas"),
    ("Colector primario", "und", 1, "ml", 4800, "Arena limosa", "SI", "NO", 28, "SI", "REGULAR", "SI", "423600", "8429300", "Tubería de concreto reforzado de 14 pulgadas con corrosión en la clave"),
    ("Estación de bombeo de aguas residuales", "und", 1, "und", 1, "Arena fina", "SI", "NO", 17, "SI", "MALO", "SI", "423240", "8428950", "Cámara húmeda con una sola bomba operativa y sin grupo electrógeno"),
    ("Línea de impulsión de aguas residuales", "und", 1, "ml", 620, "Arena fina", "SI", "NO", 17, "SI", "REGULAR", "SI", "423100", "8428800", "Tubería de PVC de 6 pulgadas con válvula de retención averiada"),
    ("Conexiones domiciliarias de alcantarillado", "und", 2462, "und", 2462, "Arena limosa", "NO", "NO", 20, "SI", "REGULAR", "SI", "423950", "8429900", "Cajas de registro rotas en La Venta Baja")]
# área de las UBS (04): nombre, nivel freático (m), ¿inundable?, percolación (min/cm), suelo
AREA_UBS = ("Sector Santa Dominguita", 14, "No", 4, "Arena gravosa suelta, de buena permeabilidad")
PERCOLACION_TALLER = 6  # CONFLICTO (04: 4 min/cm; taller 05: 6)
LETRINAS = "Hoy las 195 viviendas del sector usan letrinas artesanales de hoyo seco, en mal estado; no existen unidades básicas de saneamiento."
VULNERABILIDAD = [("Medio", "Alto", "Medio", "Medio", "Bajo", "Medio"), ("Alto", "Alto", "Medio", "Alto", "Bajo", "Medio")]

# ================================================================== 2.2.8 gestión (02)
OPERADOR = "EPS Aguas del Valle de Ica S.A."
MANTENIMIENTO = {  # activo, preventivo, correctivo, frecuencia, última fecha, acciones
    "agua": [("Captación subterránea", "Medición del nivel dinámico", "Limpieza de filtros con pistoneo", "Semestral", F(2026, 3, 18), "Pistoneo y desinfección del pozo P-1"),
             ("Estación de bombeo  ", "Revisión de tableros y megado de motores", "Rebobinado de motor", "Trimestral", F(2026, 8, 6), "Cambio de contactores del tablero del P-2"),
             ("Reservorio", "Limpieza y desinfección", "Resane de fisuras", "Semestral", F(2026, 6, 11), "Desinfección con hipoclorito de sodio"),
             ("Redes de distribución", "Purga de grifos contra incendio", "Reparación de roturas", "Semanal", F(2026, 9, 24), "Reparación de 19 roturas durante setiembre")],
    "alc": [("Colector secundario", "Limpieza con hidrojet", "Desatoro manual", "Mensual", F(2026, 9, 15), "Limpieza de 2 300 m de colector"),
            ("Colector primario", "Inspección de buzones", "Reposición de tapas", "Semestral", F(2026, 5, 20), "Reposición de 7 tapas de buzón"),
            ("Estación de bombeo de aguas residuales", "Limpieza de la cámara húmeda", "Reparación de bomba sumergible", "Mensual", F(2026, 9, 2), "Retiro de sólidos de la cámara húmeda")]}

# ================================================================== 2.3 población (02)
ANIO_BASE = 2026
TASA = 0.012
TASA_DICE = 0.021  # FE DE ERRATAS: el 02 dice 2.1 %; vale 1.2 %
POB = {STGO: 9800, VENTA: 2420, DOMI: 780}
VIV = {STGO: 2450, VENTA: 605, DOMI: 195}
INGRESO = {STGO: 1680, VENTA: 1320, DOMI: None}  # el de Santa Dominguita NO está en los documentos
AGUA_POB, AGUA_VIV = {STGO: 8800, VENTA: 1600, DOMI: 0}, {STGO: 2200, VENTA: 400, DOMI: 0}
SAN_POB, SAN_VIV = {STGO: 8000, VENTA: 1100, DOMI: 0}, {STGO: 2000, VENTA: 275, DOMI: 0}
POB_TOTAL, VIV_TOTAL = sum(POB.values()), sum(VIV.values())  # 13 000 y 3 250 (4 hab/viv)
VIV_CLORO, HORAS_HOY, POB_24H = 2080, 10, 1240
EPS, ENCUESTA, CENSO = "EPS", "Encuesta de Campo", "INEI - Censo 2017"
FUENTES_DATO = {14: EPS, 15: EPS, 16: EPS, 17: ENCUESTA, 18: CENSO, 19: EPS, 20: EPS, 21: EPS, 22: EPS}
FUENTE_LOCALIDAD = {STGO: "Padrón de Usuarios", VENTA: "Padrón de Usuarios", DOMI: "Encuesta de Campo"}
CISTERNA = (3, 2.5, 200)  # cilindros por semana, S/ por cilindro, litros
INVOLUCRADOS = [  # involucrado, posición, interés, estrategia, compromiso
    ("Gobierno Regional de Ica", "Coperante", "Cerrar la brecha de agua y saneamiento del distrito", "Programar la inversión en su cartera multianual", "Financiar y ejecutar el proyecto"),
    ("EPS Aguas del Valle de Ica S.A.", "Coperante", "Reducir el agua no facturada y ampliar su ámbito", "Participar en el diseño y la recepción de las obras", "Operar y mantener los sistemas"),
    ("Municipalidad Distrital de Santiago", "Coperante", "Ordenar el crecimiento urbano del distrito", "Facilitar licencias y uso de vías", "Entregar los terrenos y las autorizaciones"),
    ("Familias de Santa Dominguita", "Coperante", "Dejar las letrinas y tener agua en casa", "Talleres de educación sanitaria y uso de las UBS", "Cuidar y mantener su unidad básica de saneamiento"),
    ("Junta de usuarios de agua subterránea", "Oponente", "Evitar que baje el nivel de sus pozos de riego", "Mostrar el estudio hidrogeológico y el monitoreo del acuífero", "Respetar el caudal autorizado por la ANA")]
PROBLEMA = ("Población de Santiago, La Venta Baja y Santa Dominguita con limitado acceso y baja continuidad del servicio de agua potable e inadecuada "
            "disposición sanitaria de excretas")
CAUSAS = {"agua": ("Insuficiente capacidad de producción e impulsión de agua potable", ["Pozos con rendimiento reducido y equipos de bombeo obsoletos", "Línea de impulsión de asbesto cemento con roturas",
                   "Volumen de almacenamiento menor que el requerido", "Sin redes ni conexiones en las zonas de expansión"]),
          "alc": ("Redes de alcantarillado que no cubren toda la zona urbana", ["Sin colectores en La Venta Baja y la zona norte", "Cámara de bombeo de desagüe sin capacidad"]),
          "ubs": ("Inexistencia de sistemas adecuados de disposición de excretas en la zona dispersa", ["Letrinas artesanales de hoyo seco en mal estado", "Viviendas dispersas que no pueden conectarse al alcantarillado"]),
          "gestion": ("Débil gestión comercial y operativa del prestador", ["Micromedición incompleta y catastro desactualizado", "Población con malas prácticas de higiene y de uso del agua"])}
EFECTOS = "Aumento de casos de enfermedades diarreicas y parasitarias, gasto de las familias en agua de camión cisterna y contaminación del suelo"
OBJETIVO = ("Población de Santiago, La Venta Baja y Santa Dominguita con acceso continuo al servicio de agua potable y adecuada disposición sanitaria "
            "de excretas")
MEDIOS = {"agua": ("Suficiente capacidad de producción e impulsión de agua potable", ["Pozos rehabilitados y equipos de bombeo nuevos", "Línea de impulsión renovada",
                   "Volumen de almacenamiento acorde con la demanda", "Redes y conexiones en las zonas de expansión"]),
          "alc": ("Redes de alcantarillado que cubren toda la zona urbana", ["Colectores en La Venta Baja y la zona norte", "Cámara de bombeo de desagüe con capacidad suficiente"]),
          "ubs": ("Sistemas adecuados de disposición de excretas en la zona dispersa", ["Unidades básicas de saneamiento con arrastre hidráulico", "Familias que usan y mantienen bien sus UBS"]),
          "gestion": ("Eficiente gestión comercial y operativa del prestador", ["Micromedición completa y catastro actualizado", "Población con buenas prácticas de higiene y de uso del agua"])}
FIN = "Reducción de las enfermedades diarreicas y parasitarias y mejora de las condiciones de vida de la población"
ALT_AGUA = {1: "Equipamiento del pozo P-3 y rehabilitación del pozo P-2, tres equipos de bombeo, línea de impulsión de 2 460 m, reservorio elevado de 900 m3, "
               "remodelación del reservorio existente, 9 850 m de redes, 650 conexiones y 1 070 medidores",
            2: "Captación superficial en el canal La Achirana, línea de conducción de 5 200 m y planta de tratamiento de agua potable de 20 l/s, en lugar de los "
               "pozos, el bombeo y la impulsión; el reservorio, las redes, las conexiones y los medidores son iguales"}
ALT_ALC = "Construcción de 8 400 m de colectores secundarios, una estación de bombeo de aguas residuales, 780 m de línea de impulsión y 780 conexiones domiciliarias"
ALT_UBS = "Construcción de 200 unidades básicas de saneamiento con arrastre hidráulico (biodigestor y zanja de infiltración) en Santa Dominguita"
ANALISIS_ALT = ("Se compararon dos fuentes para el agua potable: el agua subterránea de los pozos y el agua superficial del canal La Achirana, que solo lleva agua "
                "cuatro meses al año y obliga a construir una planta de tratamiento. El alcantarillado y las UBS son iguales en ambas alternativas; no se plantea "
                "alcantarillado en Santa Dominguita porque sus viviendas están dispersas y a más de 2 km del colector más cercano.")
BRECHA = {"agua": POB_TOTAL - sum(AGUA_POB.values()), "san": POB_TOTAL - sum(SAN_POB.values()), "cloro": VIV_TOTAL - VIV_CLORO, "horas": POB_TOTAL - POB_24H}

# ================================================================== 3.1 a 3.5 (04)
MESES_EJECUCION, MESES_OBRA, FUNCIONAMIENTO = 14, 10, 20
DEMANDA = [  # fila de la ficha, rótulo, ¿porcentaje?, sin, con
    (23, "Cobertura de agua potable", True, 0.80, 1.00), (24, "Cobertura de alcantarillado sanitario", True, 0.70, 0.94),
    (25, "Cobertura de disposición sanitaria de excretas (UBS)", True, 0, 0.06), (26, "Pérdidas de agua", True, 0.38, 0.25),
    (27, "Coeficiente de variación de consumo diaria, K1", False, 1.3, 1.3), (28, "Coeficiente de variación de consumo horaria, K2", False, 1.8, 1.8),
    (29, "Horas de servicio al día", False, 10, 24), (30, "Horas de bombeo al día", False, 16, 18), (31, "Regulación para el volumen de almacenamiento", True, 0.25, 0.25),
    (32, "Reserva para el volumen de almacenamiento", True, 0, 0.07), (33, "Volumen contra incendio (m3)", False, 0, 50),
    (34, "Factor de contribución al alcantarillado", True, 0.80, 0.80), (35, "Tasa de contribución de infiltración (l/s por km)", False, 0.05, 0.05),
    (36, "Longitud de la red de colectores (km)", False, 24.6, 33)]
BOMBEO_CON_DICE = 12  # FE DE ERRATAS: el 04 dice 12 horas de bombeo con proyecto; vale 18
# categoría: agua con medidor, agua sin medidor, alcantarillado, consumo con medidor, consumo sin medidor
CONEXIONES = {"Doméstico": (2210, 390, 2275, 16.5, 22), "Comercial": (160, 20, 150, 30, 36), "Estatal": (18, 4, 20, 85, 95), "Social": (10, 6, 12, 32, 40),
              "Industrial": (6, None, 5, 180, None)}
OFERTA = [(11, "Fuente (l/s)", 40, 40), (12, "Captación (l/s)", 36, 40), (13, "Línea de impulsión de agua (l/s)", 36, 38), (16, "Reservorio (m3)", 600, 600),
          (17, "Línea de aducción (l/s)", 55, 55), (18, "Red de distribución (l/s)", 52, 54), (19, "Conexiones de agua (und)", 2824, 2824),
          (20, "Micromedidores (und)", 2404, 2404), (27, "Colectores (l/s)", 48, 48), (28, "Conexiones de alcantarillado (und)", 2462, 2462),
          (31, "Línea de impulsión de aguas residuales (l/s)", 12, 12)]
ANALISIS_TECNICO = {  # localización, tamaño, tecnología, planteamiento
    "agua": ("Zona del acuífero con mayor espesor saturado y terreno del reservorio en la cota más alta del distrito", "Caudal máximo diario al año 20 y 18 horas de bombeo",
             "Calidad del agua subterránea, que solo requiere cloración, y disponibilidad de energía eléctrica trifásica", "Sistema por bombeo desde tres pozos tubulares a un reservorio elevado de 900 m3, con distribución por gravedad"),
    "alc": ("Pendiente natural hacia el colector primario existente, salvo La Venta Baja", "Caudal máximo horario de desagüe al año 20 más infiltración", "Tubería de PVC y bombeo de desagüe por la cota baja de La Venta Baja",
            "Red convencional por gravedad con una cámara de bombeo que impulsa el desagüe de La Venta Baja al colector primario"),
    "ubs": ("Lotes dispersos con área libre mayor de 60 m2 y nivel freático a 14 m", "Una unidad por vivienda: 195 viviendas actuales más 5 lotes en construcción", "Suelo permeable y disponibilidad de agua, que permiten el arrastre hidráulico",
            "Caseta con inodoro, ducha y lavadero, biodigestor de 600 litros y zanja de infiltración")}

# naturaleza, componente, UM presupuesto, cantidad, costo unitario directo | factor, UM física, cantidad, UM dimensión, cantidad, material, documento | avance por bimestre, inicio, término
TERR = "Minuta de compraventa del terreno de 600 m2"
SERV = "Acta de servidumbre de paso N° 011-2026"
VIA = "Autorización municipal de uso de vía pública"
PADR = "Padrón de beneficiarios con firmas"
LIC = "Licencia de uso de agua subterránea"
INFRA, EQUIP = "Infraestructura", "Equipamiento"
BOMBEO = "Estación de bombeo  "
COMP = {
    "agua": [
        ("Construcción", "Captación subterránea", "und", 1, 386000, INFRA, "und", 1, "L/S", 20, "Caseta de albañilería y árbol de descarga de acero", "Acreditación de disponibilidad hídrica en trámite", (0, 0, 1), F(2027, 5, 3), F(2027, 6, 25)),
        ("Reparación", "Captación subterránea", "und", 1, 148500, INFRA, "und", 1, "L/S", 18, "Filtros de acero inoxidable tipo puente trapezoidal", LIC, (0, 0, 0, 1), F(2027, 7, 5), F(2027, 8, 20)),
        ("Adquisición", BOMBEO, "und", 3, 212000, EQUIP, "und", 3, "und", 3, "Electrobomba sumergible de 50 HP con variador de velocidad", "No requiere terreno", (0, 0, 0, 1, 2), F(2027, 7, 12), F(2027, 10, 29)),
        ("Construcción", "Línea de impulsión", "ml", 2460, 286.5, INFRA, "und", 1, "ML", 2460, "Tubería de hierro dúctil K-9 DN 250 mm", SERV, (0, 0, 800, 1000, 660), F(2027, 5, 10), F(2027, 10, 22)),
        ("Construcción", "Reservorio", "und", 1, 1640000, INFRA, "und", 1, "M3", 900, "Concreto armado, cuba elevada tipo Intze", TERR, (0, 0, .2, .3, .3, .2), F(2027, 5, 3), F(2027, 12, 17)),
        ("Remodelación", "Reservorio", "und", 1, 195000, INFRA, "und", 1, "M3", 600, "Impermeabilización de la cuba y cambio de válvulas", "Partida registral N° 11034562", (0, 0, 0, 0, 0, 0, 1), F(2028, 1, 10), F(2028, 2, 18)),
        ("Construcción", "Redes de distribución", "ml", 9850, 148.2, INFRA, "und", 1, "ML", 9850, "Tubería PVC-U NTP ISO 1452 DN 110 mm", VIA, (0, 0, 1850, 2500, 2500, 2000, 1000), F(2027, 5, 17), F(2028, 2, 11)),
        ("Construcción", "Conexiones domiciliarias", "und", 650, 585, INFRA, "und", 650, "und", 650, '1/2"', PADR, (0, 0, 0, 150, 200, 200, 100), F(2027, 8, 2), F(2028, 2, 18)),
        ("Adquisición", "Micromedición", "und", 1070, 178.5, EQUIP, "und", 1070, "und", 1070, "Medidor volumétrico clase R160", "No requiere terreno", (0, 0, 0, 0, 370, 400, 300), F(2027, 9, 6), F(2028, 2, 18)),
        ("Adquisición", "Terreno", "und", 1, 96000, "Terrenos", "und", 1, "M2", 600, "Terreno eriazo cercado", TERR, (0, 0, 1), F(2027, 5, 3), F(2027, 5, 28))],
    "alc": [
        ("Construcción", "Colector secundario", "ml", 8400, 205.4, INFRA, "und", 1, "ML", 8400, "Tubería PVC-U NTP ISO 4435 DN 200 mm", VIA, (0, 0, 1400, 2000, 2000, 2000, 1000), F(2027, 5, 17), F(2028, 2, 4)),
        ("Construcción", "Estación de bombeo de aguas residuales", "und", 1, 468000, INFRA, "und", 1, "L/S", 14, "Cámara húmeda de concreto con dos bombas sumergibles", "Acta de cesión de terreno municipal N° 004-2026", (0, 0, 0, .4, .6), F(2027, 7, 5), F(2027, 10, 29)),
        ("Construcción", "Línea de impulsión de aguas residuales", "ml", 780, 298, INFRA, "und", 1, "ML", 780, "Tubería HDPE PE 100 DN 160 mm", VIA, (0, 0, 0, 0, 780), F(2027, 9, 6), F(2027, 10, 29)),
        ("Construcción", "Conexiones domiciliarias de alcantarillado", "und", 780, 965, INFRA, "und", 780, "und", 780, "Tubería PVC-U DN 160 mm y caja de registro", PADR, (0, 0, 0, 180, 200, 200, 200), F(2027, 8, 2), F(2028, 2, 18))],
    "ubs": [
        ("Construcción", "UBS con arrastre hidráulico", "und", 200, 14850, INFRA, "und", 200, "und", 200, "Caseta de albañilería, biodigestor de 600 litros y zanja de infiltración", "Constancias de posesión de los lotes", (0, 0, 20, 50, 50, 50, 30), F(2027, 5, 24), F(2028, 2, 25))],
    "int": [
        ("Implementación", "Plan de comunicación y educación sanitaria", "N° de documentos", 1, 52000, "Intangibles", "N° de documentos ", 1, None, None, None, None, (0, 0, 0, .5, 0, .5), F(2027, 7, 5), None),
        ("Implementación", "Operación asistida", "Horas de asistencia técnica", 480, 95, "Intangibles", "Horas de asistencia técnica", 480, None, None, None, None, (0, 0, 0, 0, 0, 160, 320), F(2027, 7, 5), None)]}
FECHAS_FISICAS = {"agua": (F(2027, 5, 3), F(2028, 2, 18)), "alc": (F(2027, 5, 17), F(2028, 2, 18)), "ubs": (F(2027, 5, 24), F(2028, 2, 25)), "int": (F(2027, 7, 5), F(2028, 2, 25))}
NOMBRE_SISTEMA = {"agua": "Sistema de agua potable", "alc": "Sistema de alcantarillado sanitario", "ubs": "Sistema de saneamiento básico (UBS)", "int": "Intangibles"}
MITIGACION = {"agua": 64000, "alc": 41000, "ubs": 12000}
FLETE = {"agua": 118000, "alc": 76000, "ubs": 38000}
GG, UTI, IGV = 0.14, 0, 0  # administración directa: sin utilidad ni IGV
# Alternativa 2 (canal La Achirana): en vez de las cuatro primeras filas de agua potable
COMP_ALT2 = [("Construcción", "Captación superficial ", "und", 1, 310000, (0, 0, .5, .5)), ("Construcción", "Línea de conducción", "ml", 5200, 268, (0, 0, 1200, 2000, 2000)),
             ("Construcción", "Planta de tratamiento de agua potable", "und", 1, 3150000, (0, 0, .2, .3, .3, .2))]
# rótulo, unidad, cantidad, costo unitario total | avance, inicio, término
INDIRECTOS = [("Elaboración del expediente técnico", "Estudio", 1, 612000, (.5, .5), F(2027, 1, 4), F(2027, 4, 23)), ("Supervisión del expediente técnico", "Servicio", 1, 58000, (.5, .5), F(2027, 1, 4), F(2027, 4, 30)),
              ("Supervisión de la obra", "Servicio", 1, 742000, (0, 0, .2, .2, .2, .2, .2), F(2027, 5, 3), F(2028, 2, 25)), ("Supervisión del componente social", "Servicio", 1, 46000, (0, 0, 0, .25, .25, .25, .25), F(2027, 7, 5), F(2028, 2, 25)),
              ("Gestión del proyecto", "Servicio", 1, 285000, (.1, .1, .16, .16, .16, .16, .16), F(2027, 1, 4), F(2028, 2, 25)), ("Liquidación", "Servicio", 1, 68000, (0, 0, 0, 0, 0, 0, 1), F(2028, 2, 1), F(2028, 2, 28))]
CONTROL_CONCURRENTE = 310000
PERIODO, N_PERIODOS = "Bimestre", 7


def r2(x):
    return round(x + 1e-9, 2)


def costo_sistema(s, alt=1):
    """(costo directo, costo de inversión con mitigación y flete, total con gastos generales) de un sistema."""
    filas = [(c[3], c[4]) for c in COMP[s]]
    if alt == 2 and s == "agua":
        filas = [(c[3], c[4]) for c in COMP_ALT2] + filas[4:]
    cd = sum(a * b for a, b in filas)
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
    ("agua", "Administración y operación", 13): [((2, 4200, 12), (2, 4200, 12)), ((4, 2300, 12), (3, 2300, 12)), ((5, 1400, 12), (4, 1400, 12)), ((1, 600, 4), (1, 400, 2)), ((1, 2900, 12), (1, 2100, 12)), ((1, 1500, 12), (1, 900, 12)), ((1, 21500, 12), (1, 14800, 12))],
    ("agua", "Mantenimiento rutinario", 23): [None, ((2, 2300, 6), (1, 2300, 4)), ((3, 1400, 6), (2, 1400, 4)), ((1, 450, 6), (1, 300, 4)), ((1, 3100, 6), (1, 1500, 4)), ((1, 1200, 6), None)],
    ("agua", "Mantenimiento periódico", 30): [((1, 4200, 1), None), ((2, 2300, 2), (1, 2300, 1)), ((3, 1400, 2), (2, 1400, 1)), ((1, 800, 1), None), ((1, 18500, 1), (1, 6500, 1)), ((1, 7400, 1), None)],
    ("san", "Operación", 100): [((1, 4200, 12), (1, 4200, 12)), ((2, 2300, 12), (1, 2300, 12)), ((3, 1400, 12), (2, 1400, 12)), ((1, 350, 4), (1, 200, 2)), ((1, 1250, 12), (1, 700, 12)), ((1, 950, 12), None), ((1, 3800, 12), (1, 2600, 12))],
    ("san", "Mantenimiento rutinario", 109): [None, ((1, 2300, 6), None), ((2, 1400, 6), (2, 1400, 2)), ((1, 320, 6), None), ((1, 1100, 6), (1, 450, 2)), ((1, 900, 6), None)],
    ("san", "Mantenimiento periódico", 116): [None, None, ((2, 1400, 2), (1, 1400, 1)), None, ((1, 5200, 1), None), ((1, 4600, 1), None)],
    # UBS: costo de UNA unidad (solo con proyecto: hoy no hay UBS)
    ("ubs", "Mantenimiento rutinario de una UBS", 128): [None, None, ((1, 10, 12), None), ((1, 15, 1), None), ((1, 6, 12), None), None, None],
    ("ubs", "Mantenimiento periódico de una UBS", 136): [None, ((1, 80, 1), None), None, None, ((1, 45, 1), None), ((1, 60, 1), None)]}
N_UBS = 200
# Alternativa 2 (canal y planta de tratamiento): cambian los insumos (químicos) y los servicios (energía) de la operación del agua potable.
OYM_ALT2 = {17: (1, 9800, 12), 19: (1, 6200, 12)}


def oym_total(s, k):
    return sum(x[k][0] * x[k][1] * x[k][2] for (srv, _n, _f), filas in OYM.items() if srv == s for x in filas if x and x[k])


OYM_AGUA, OYM_AGUA_SIN, OYM_SAN, OYM_SAN_SIN = oym_total("agua", 0), oym_total("agua", 1), oym_total("san", 0), oym_total("san", 1)
OYM_UBS = N_UBS * oym_total("ubs", 0)
PRECIO_CLORO = 16.8
PAGO_AGUA_ENCUESTA = 32  # CONFLICTO: pago mensual por el agua (02: 26.40, facturación de la EPS; 09: 32.00, encuesta)
GESTION = [  # servicio, operador, ¿plan operativo?, ¿personal, materiales y equipos?, cobertura, O&M S/ por mes, pago S/ por mes, subsidio, domésticas, comerciales, estatales, sociales, industriales, restricciones
    ("AGUA POTABLE", "Empresa Prestadora de Servicios", "SI", "NO", 0.80, r2(OYM_AGUA_SIN / 12), 26.4, "NO", 2600, 180, 22, 16, 6, "Servicio de 10 horas al día, equipos de bombeo sin reserva y alto costo de energía"),
    ("SANEAMIENTO", "Empresa Prestadora de Servicios", "SI", "NO", 0.70, r2(OYM_SAN_SIN / 12), 9.8, "NO", 2275, 150, 20, 12, 5, "Un solo equipo hidrojet para toda la provincia y cámara de bombeo sin grupo electrógeno")]

# ================================================================== 4. evaluación (09)
ABASTECIMIENTO = "POR CAMIÓN CISTERNA/PAGO POR VOLUMEN DE AGUA"
TARIFA = 2.35
FACTORES = [("Bienes transables", 0.943), ("Bienes no transables", 0.847), ("Mano de obra calificada", 0.80), ("Mano de obra semicalificada", 0.65), ("Mano de obra no calificada", 0.62), ("Combustible", 0.735)]
FC_INDIRECTOS = 0.80
REPARTO = {"agua": (.10, .52, .12, .09, .12, .05), "alc": (.05, .55, .11, .09, .15, .05), "ubs": (.04, .56, .10, .10, .17, .03), "int": (0, .55, .35, .10, 0, 0)}


def desagregado(s):
    t = r2(INV[1][s][2])
    m = [r2(t * p) for p in REPARTO[s]]
    m[1] = r2(t - sum(m) + m[1])  # el redondeo va a los bienes no transables
    return m


DESAGREGADO = {s: desagregado(s) for s in COMP}
TSD = 0.08
REPOSICION = {7: 96000, 10: 318000, 14: 96000}
RIESGOS = [  # tipo, descripción, probabilidad, impacto, mitigación
    ("Contexto de cambio climático", "Descenso del nivel del acuífero que reduzca el rendimiento de los pozos", "media", "mayor", "Monitoreo piezométrico y bombas con variador de velocidad"),
    ("Operacional", "Cortes de energía eléctrica que detengan el bombeo", "alta", "moderado", "Grupo electrógeno de respaldo en la estación de bombeo"),
    ("Legal", "Demora en la acreditación de disponibilidad hídrica del pozo P-3", "media", "mayor", "Iniciar el trámite ante la ANA durante el expediente técnico"),
    ("Financiero", "Sobrecostos por el alza de precios de la tubería", "baja", "moderado", "Compras corporativas al inicio de la obra")]
IMPACTOS_EJEC = ["Emisión de polvo por la excavación de zanjas en suelo arenoso", "Ruido de maquinaria en zonas residenciales", "Restricción temporal del acceso a viviendas y comercios"]
MITIGACION_EJEC = "Humedecimiento de zanjas, trabajo en horario diurno, pases peatonales provisionales y señalización"
IMPACTOS_FUNC = [("Mayor extracción de agua del acuífero", "Monitoreo mensual del nivel freático y reporte a la ANA", 14200), ("Lodos de los biodigestores de las UBS", "Extracción anual y secado en lecho antes de su uso como mejorador de suelo", 8600),
                 ("Ruido de la estación de bombeo de desagüe", "Caseta insonorizada y mantenimiento de los equipos", 5400)]
RESOLUCION = "Resolución Gerencial General Regional N° 0187-2026-GORE-ICA/GGR"

# 4.10 marco lógico
INDICADORES = {9: "Los casos de enfermedades diarreicas en menores de 5 años bajan 25 % al año 5 de funcionamiento",
               10: "Al año 1, la cobertura de agua potable es de 100 %, la continuidad es de 24 horas y toda la población tiene disposición sanitaria de excretas",
               11: "650 conexiones nuevas de agua potable y 3 pozos operativos al término de la obra",
               12: "780 conexiones nuevas de alcantarillado al término de la obra",
               14: "200 unidades básicas de saneamiento en uso al término de la obra",
               15: "480 horas de operación asistida a la EPS y 1 plan de educación sanitaria ejecutados"}
ACCIONES = [  # acción, indicador
    ("Equipamiento y rehabilitación de pozos tubulares", "1 pozo equipado de 20 l/s y 1 pozo rehabilitado de 18 l/s"),
    ("Instalación de equipos de bombeo y línea de impulsión", "3 electrobombas y 2 460 m de impulsión"),
    ("Construcción y remodelación de reservorios", "1 reservorio elevado de 900 m3 y 1 remodelado de 600 m3"),
    ("Instalación de redes, conexiones y medidores de agua", "9 850 m de redes, 650 conexiones y 1 070 medidores"),
    ("Instalación de colectores y conexiones de alcantarillado", "8 400 m de colectores y 780 conexiones"),
    ("Construcción de estación de bombeo e impulsión de desagüe", "1 estación de 14 l/s y 780 m de impulsión"),
    ("Construcción de unidades básicas de saneamiento", "200 UBS con arrastre hidráulico"),
    ("Educación sanitaria y operación asistida", "1 plan y 480 horas de asistencia técnica")]
CONCLUSION = ("El proyecto cierra la brecha de agua potable y de disposición de excretas de 13 000 habitantes, es socialmente rentable y sostenible con la tarifa de la EPS. "
              "Se elige la alternativa 1 (agua subterránea) porque tiene el mayor valor actual neto social; se recomienda aprobar la ficha, declarar la viabilidad y "
              "elaborar el expediente técnico.")
ALTERNATIVA_ELEGIDA = 1

# Resultados de la ficha oficial llena con estos datos (recalculada con Collabora). Los documentos 01 y 09 los citan.
EVAL = {1: {"van": 50253382.2561792, "tir": 0.861413966896013, "ice": 571.156911352404, "inversion": 15983941.7, "social": 12697252.57803,
            "tarifa_total": 2.4099857320018, "tarifa_om": 0.939685347699423},
        2: {"van": 48221036.7830514, "tir": 0.603039744867766, "ice": 560.15097881995, "inversion": 19379215.1, "social": 15414795.45332,
            "tarifa_total": 2.62804827983222, "tarifa_om": 0.849974078772198}}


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
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6efe4"))]))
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


def imagen_tablas(cuadros, escala=2, notas=()):
    """Una imagen con varios cuadros [(título, filas, anchos)] uno debajo de otro."""
    alto_f = 28 * escala
    W = max(sum(a) for _t, _f, a in cuadros) * escala + 20 * escala
    H = (sum(len(f) + 2 for _t, f, _a in cuadros) + 1 + len(notas)) * alto_f + 20 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(12 * escala), fuente(13 * escala, True)
    y = 8 * escala
    for titulo, filas, anchos in cuadros:
        d.text((10 * escala, y + 4 * escala), titulo, fill="black", font=fb)
        y += alto_f
        for i, fila in enumerate(filas):
            x = 10 * escala
            for w, c in zip(anchos, fila):
                d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala, fill=(230, 239, 228) if i == 0 else None)
                d.text((x + 4 * escala, y + 6 * escala), str(c), fill="black", font=fb if i == 0 else f)
                x += w * escala
            y += alto_f
        y += alto_f
    for n in notas:
        d.text((10 * escala, y - alto_f + 6 * escala), n, fill="black", font=f)
        y += alto_f
    d.text((10 * escala, y - alto_f + 8 * escala), AVISO, fill=(200, 30, 30), font=fuente(10 * escala))
    return im


def pagina_escaneada(lineas):
    W, H = 1240, 1754
    im = Image.new("RGB", (W, H), (249, 247, 240))
    d = ImageDraw.Draw(im)
    f, fb = fuente(22), fuente(24, True)
    y = 80
    for linea in lineas:
        d.text((80, y), linea, fill=(20, 20, 20), font=fb if linea.isupper() else f)
        y += 37
    d.text((80, H - 60), AVISO, fill=(200, 30, 30), font=fuente(17))
    return im.rotate(0.8, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))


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


def corto(loc):
    return loc.replace("Localidad de ", "").replace("Centro poblado ", "").replace("Sector ", "")


# ================================================================== 01 resumen ejecutivo (PDF con texto)

def doc01():
    e1, e2 = EVAL[1], EVAL[2]
    e = [P(ENTIDAD.upper(), "Title"),
         P("RESUMEN EJECUTIVO – FICHA TÉCNICA ESTÁNDAR DE SANEAMIENTO URBANO (MVCS)", "Heading2"),
         P(f"<b>Nombre del proyecto:</b> {PROYECTO}."),
         P("1. Institucionalidad", "Heading3"),
         tabla([["Órgano", "Nivel de gobierno", "Entidad", "Unidad orgánica", "Responsable"],
                ["Unidad Formuladora (UF)", "Gobierno regional", ENTIDAD, UF_NOMBRE, UF_RESPONSABLE],
                ["Unidad Ejecutora de Inversiones (UEI)", "Gobierno regional", ENTIDAD, "La que designa la resolución (documento 06)", "Ver la resolución (documento 06)"]], [4, 2.6, 3.4, 4.6, 3.4]),
         P("La ficha fue elaborada por el equipo técnico de la Unidad Formuladora; no se designó a una persona como responsable de la formulación."),
         P(f"Las obras se entregarán para su operación a {OPERADOR}, que no ejecuta el proyecto."),
         P("2. Objeto de la intervención", "Heading3"),
         tabla([["Naturaleza de la intervención", "Servicio", "Sistema"]] + [[a.capitalize(), b.capitalize(), c.capitalize()] for a, b, c in SISTEMAS], [5, 5.5, 7.5]),
         P(f"El proyecto no interviene el tratamiento de aguas residuales. {PTAR_AJENA}."),
         P("3. Localización", "Heading3"),
         tabla([["N°", "Departamento", "Provincia", "Distrito", "Localidad", "Ubigeo"]] + [[i + 1, "Ica", "Ica", "Santiago", loc, UBIGEO] for i, loc in enumerate(LOCALIDADES)], [1, 3, 3, 3, 5, 3]),
         P(f"Área de estudio y área de influencia: región {REGION.lower()}, valle del río Ica, entre 370 y 390 m s. n. m."),
         P("4. Alternativas de solución", "Heading3"),
         P("Las dos alternativas tienen el mismo alcantarillado y las mismas UBS, y solo difieren en la fuente de agua potable."),
         tabla([["Servicio", "Unidad productora", "Alternativa 1 (elegida)", "Alternativa 2"],
                ["Servicio de agua potable", UPS[0][1], ALT_AGUA[1], ALT_AGUA[2]],
                ["Servicio de alcantarillado sanitario", UPS[1][1], ALT_ALC, "Igual que la alternativa 1"],
                ["Servicio de saneamiento básico (UBS)", "Unidades básicas de saneamiento de Santa Dominguita (nueva)", ALT_UBS, "Igual que la alternativa 1"]], [3, 3.2, 6.4, 5.4], fuente=7.5),
         P(f"Análisis de alternativas: {ANALISIS_ALT}"),
         P("5. Contribución al cierre de brechas", "Heading3"),
         tabla([["Indicador de brecha", "Unidad", "Contribución del proyecto"],
                ["Población urbana sin acceso a agua potable por red pública", "Personas", miles(BRECHA["agua"])],
                ["Población urbana sin acceso a alcantarillado u otra disposición de excretas", "Personas", miles(BRECHA["san"])],
                ["Viviendas sin cloro residual igual o mayor que 0.5 mg/l", "Viviendas", miles(BRECHA["cloro"])],
                ["Población sin servicio de agua las 24 horas del día y los 7 días de la semana", "Personas", miles(BRECHA["horas"])]], [10.5, 3, 4.5]),
         P("6. Resumen de indicadores", "Heading3"),
         tabla([["Indicador", "Alternativa 1", "Alternativa 2"],
                ["Monto de inversión total a precio de mercado, sin control concurrente (S/)", miles(e1["inversion"], 2), miles(e2["inversion"], 2)],
                ["Monto de inversión total a precio social (S/)", miles(e1["social"], 2), miles(e2["social"], 2)],
                ["Agua potable: valor actual neto social, VAN (S/)", miles(e1["van"], 2), miles(e2["van"], 2)],
                ["Agua potable: tasa interna de retorno social, TIR", f"{e1['tir'] * 100:.2f} %", f"{e2['tir'] * 100:.2f} %"],
                ["Saneamiento: índice costo efectividad, ICE (S/ por habitante)", miles(e1["ice"], 2), miles(e2["ice"], 2)]], [9.4, 4.3, 4.3]),
         P("7. Conclusión y recomendación", "Heading3"), P(CONCLUSION),
         P(f"Ica, 9 de diciembre de 2026. {UF_RESPONSABLE}, responsable de la Unidad Formuladora.")]
    pdf("01_Resumen_Ejecutivo_FTE_Saneamiento_Santiago.pdf", e)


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
                    c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="E6EFE4")
            f += 1
        f += 1
    for j, a in enumerate(anchos):
        ws.column_dimensions[openpyxl.utils.get_column_letter(1 + j)].width = a


# ================================================================== 02 informe de la EPS (XLSX)

def doc02():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Población"
    fuentes_txt = {EPS: "Registros de la EPS", ENCUESTA: "Encuesta de campo", CENSO: "INEI - Censo 2017"}
    rotulos = {14: ("Población actual", POB_TOTAL), 15: ("Número total de viviendas", VIV_TOTAL), 16: ("Densidad poblacional (hab/vivienda)", 4), 17: ("Ingreso promedio mensual familiar (S/)", "ver cuadro por localidad"),
               18: ("Tasa de crecimiento poblacional anual", pct(TASA_DICE)), 19: ("Cobertura de agua potable", "80 %"), 20: ("Cobertura de alcantarillado", "70 %"),
               21: ("Viviendas con cloro residual igual o mayor que 0.5 mg/l", VIV_CLORO), 22: ("Horas con servicio de agua potable al día", HORAS_HOY)}
    hoja(ws, f"{OPERADOR} – Población y viviendas del distrito de Santiago, año base {ANIO_BASE} (año 0)", [
        ("A. Datos generales del diagnóstico", [["Parámetro", "Valor", "Fuente"]] + [[a, b, fuentes_txt[FUENTES_DATO[f]]] for f, (a, b) in rotulos.items()]),
        ("B. Población, viviendas e ingreso por localidad", [["Localidad", "Población (personas)", "Viviendas", "Ingreso promedio mensual familiar (S/)", "Fuente de información"]] +
         [[c, POB[c], VIV[c], INGRESO[c] or "No se levantó", {"Padrón de Usuarios": "Padrón de usuarios de la EPS, 2026", "Encuesta de Campo": "Encuesta de campo (empadronamiento de agosto de 2026)"}[FUENTE_LOCALIDAD[c]]] for c in LOCALIDADES]),
        ("C. Acceso a los servicios", [["Localidad", "Agua potable: población con acceso", "Agua potable: viviendas con conexión", "Alcantarillado: población con acceso", "Alcantarillado: viviendas con conexión"]] +
         [[c, AGUA_POB[c], AGUA_VIV[c], SAN_POB[c], SAN_VIV[c]] for c in LOCALIDADES]),
        ("D. Continuidad y cloro residual por unidad productora", [["Unidad productora", "Población con servicio las 24 horas y los 7 días (personas)", "Viviendas con cloro residual igual o mayor que 0.5 mg/l"], [UPS[0][1], POB_24H, VIV_CLORO]]),
        ("E. Viviendas no conectadas: compra a camión cisterna (nadie acarrea agua desde una fuente)", [["Dato", "Valor"], ["Cilindros que compra cada familia a la semana", CISTERNA[0]], ["Pago por cilindro (S/)", CISTERNA[1]], ["Capacidad del cilindro (litros)", CISTERNA[2]]])],
        [52, 26, 26, 28, 44])

    ws = wb.create_sheet("Unidades productoras")
    hoja(ws, "Unidades productoras existentes en el área de influencia (coordenadas WGS84, zona 18S)", [
        ("A. Relación de unidades productoras", [["N°", "Servicio", "Nombre de la unidad productora", "Código", "Este", "Norte", "Población que atiende", "¿En Área Natural Protegida?", "¿En zona de restos arqueológicos?", "¿Zona inundable?"]] +
         [[i + 1, u[0].capitalize(), u[1], "No definido", int(u[2]), int(u[3]), RED, *u[4:]] for i, u in enumerate(UPS)]),
        ("B. Fuentes de la unidad productora de agua potable", [["Unidad productora", "Número de fuentes", "Tipo de fuente", "Nombre de las fuentes", "Tipo de sistema"], [UPS[0][1], UP_AGUA_FUENTES[0], "Subterránea", UP_AGUA_FUENTES[2], UP_AGUA_FUENTES[3]]]),
        ("", [["Nota"], [PTAR_AJENA + "."], ["No existen unidades básicas de saneamiento en el área de influencia."]])],
        [34, 30, 46, 34, 30, 12, 26, 16, 18, 14])

    ws = wb.create_sheet("Activos agua")
    hoja(ws, "Activos del sistema de agua potable de Santiago", [
        ("", [["Activo", "Unidad física", "Cantidad", "Dimensión física: unidad", "Dimensión física: cantidad", "Tipo de suelo", "¿Nivel freático?", "¿Falla geológica?", "Antigüedad (años)", "Estado", "¿Operativo?", "Lugar",
               "¿Documento de disponibilidad del terreno?", "Este", "Norte", "Descripción del estado actual"]] + [[a[0].strip(), *a[1:13], int(a[13]), int(a[14]), a[15]] for a in ACTIVOS_AGUA]),
        ("", [["Nota"], ["El sistema no tiene planta de tratamiento de agua potable ni línea de conducción: el agua de los pozos se clora y se impulsa al reservorio."]])],
        [34, 9, 9, 11, 11, 18, 10, 10, 11, 10, 10, 26, 14, 10, 10, 62])

    ws = wb.create_sheet("Alcantarillado")
    hoja(ws, "Sistema de alcantarillado sanitario de Santiago", [
        ("A. Unidad productora", [["Unidad productora", "Sector que atiende", "Capacidad de diseño (l/s)", "Volumen de producción (l/s)", "Antigüedad (años)", "¿Operativo?", "Estado", "Este", "Norte", "Descripción del estado actual"],
                                  [*UP_ALC[:7], int(UP_ALC[7]), int(UP_ALC[8]), UP_ALC[9]]]),
        ("B. Activos", [["Activo", "Unidad física", "Cantidad", "Dimensión física: unidad", "Dimensión física: cantidad", "Tipo de suelo", "¿Nivel freático?", "¿Falla geológica?", "Antigüedad (años)", "¿Operativo?", "Estado",
                         "¿Documento de disponibilidad del terreno?", "Este", "Norte", "Descripción del estado actual"]] + [[*a[:12], int(a[12]), int(a[13]), a[14]] for a in ACTIVOS_ALC])],
        [40, 22, 12, 13, 13, 18, 11, 11, 11, 12, 11, 14, 10, 10, 60])

    ws = wb.create_sheet("Gestión")
    hoja(ws, "Gestión operativa y mantenimiento de los servicios", [
        ("A. Gestión de los servicios", [["Servicio", "Operador", "¿Plan operativo?", "¿Dispone de personal, materiales y equipos?", "Cobertura", "Costo de operación y mantenimiento (S/ por mes)", "Pago por el servicio (S/ por mes, facturación media)", "¿Subsidio?",
                                          "Conexiones domésticas", "Conexiones comerciales", "Conexiones estatales", "Conexiones sociales", "Conexiones industriales", "Restricciones para la operación y el mantenimiento"]] +
         [[s[0].capitalize(), f"{OPERADOR} (empresa prestadora de servicios)", s[2], s[3], pct(s[4]), *s[5:]] for s in GESTION]),
        ("B. Mantenimiento que realiza el operador", [["Sistema", "Activo", "Mantenimiento preventivo", "Mantenimiento correctivo", "Frecuencia", "Fecha del último mantenimiento", "Acciones realizadas"]] +
         [[NOMBRE_SISTEMA[s], m[0].strip(), *m[1:]] for s in MANTENIMIENTO for m in MANTENIMIENTO[s]])], [32, 40, 30, 30, 14, 20, 40, 11, 13, 13, 13, 12, 13, 52])

    ws = wb.create_sheet("Conexiones y consumos")
    hoja(ws, f"Conexiones existentes y consumo medio por conexión, {ANIO_BASE}", [
        ("", [["Categoría de usuario", "Conexiones de agua con micromedición", "Conexiones de agua sin micromedición", "Conexiones de alcantarillado", "Consumo con micromedición (m3/mes por conexión)", "Consumo sin micromedición (m3/mes por conexión)"]] +
         [[k, *[0 if (x is None and i == 1) else x for i, x in enumerate(v)]] for k, v in CONEXIONES.items()] + [["Total", *(sum(v[i] or 0 for v in CONEXIONES.values()) for i in range(3)), "", ""]])], [26, 20, 20, 20, 24, 24])
    wb.save(SALIDA / "02_Informe_de_la_EPS_Aguas_del_Valle.xlsx")


# ================================================================== 03 foto del cuadro de pozos (PNG): 2.1.4 solo está aquí

def doc03():
    a = [["Fuente", "Fecha de aforo", "Q aforado (l/s)", "Q mínimo (l/s)", "Cota (m s. n. m.)", "Este", "Norte", "Uso actual"]] + [[f[0], f_(f[1]), f"{f[2]:.1f}", f"{f[3]:.1f}", f[4], f[5], f[6], f[7]] for f in FUENTES]
    b = [["Fuente", "¿Disponibilidad hídrica?", "Documento de disponibilidad hídrica", "Calidad del agua"]] + [[f[0], f[8], f[9], f[10]] for f in FUENTES]
    im = imagen_tablas([("Cuadro 2. Pruebas de bombeo de los pozos tubulares de Santiago (julio de 2026) – coordenadas UTM WGS84, zona 18S", a, [170, 130, 135, 130, 150, 90, 100, 150]),
                        ("Cuadro 3. Disponibilidad hídrica y calidad del agua de cada pozo", b, [170, 215, 330, 340])],
                       notas=["El agua de los tres pozos NO necesita tratamiento: solo desinfección con cloro antes de distribuirse."])
    im = im.rotate(-0.5, expand=True, fillcolor="white").filter(ImageFilter.GaussianBlur(0.5))
    im.save(SALIDA / "03_Foto_Cuadro_de_Pozos.png")


# ================================================================== 04 estudio técnico (DOCX)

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


DIM = {"ML": "ml", "M3": "m3", "L/S": "l/s", "M2": "m2", "und": "und"}


def doc04():
    d = documento()
    d.add_heading("Estudio técnico: características físicas, demanda, oferta y metas físicas", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_paragraph(f"Proyecto: {PROYECTO}.")
    d.add_heading("1. Características físicas de las localidades", 1)
    tabla_doc(d, [["Localidad", "Tipo de suelo", "Altitud (m s. n. m.)", "Temperatura (°C)", "Precipitación anual (mm)", "Humedad relativa (%)", "Fuente"]] + [[c, v[0], v[1], v[2], v[3], v[4], FUENTE_FISICO] for c, v in FISICO.items()])
    d.add_heading("2. Área donde se ubicarán las unidades básicas de saneamiento", 1)
    tabla_doc(d, [["Sector", "Profundidad del nivel freático (m)", "¿Zona inundable?", "Tasa de percolación (min/cm), prueba de campo", "Características del suelo"], list(AREA_UBS)])
    d.add_paragraph(LETRINAS)
    d.add_heading("3. Horizonte de evaluación", 1)
    d.add_paragraph(f"Fase de ejecución: {MESES_EJECUCION} meses ({MESES_EJECUCION - MESES_OBRA} meses de expediente técnico y {MESES_OBRA} meses de obra). Fase de funcionamiento: {FUNCIONAMIENTO} años.")
    d.add_heading("4. Parámetros para la proyección de la demanda", 1)
    filas = [["Parámetro", "Sin proyecto", "Con proyecto"]]
    for f, rot, es_pct, sin, con in DEMANDA:
        con = BOMBEO_CON_DICE if f == 30 else con  # el error que corrige la fe de erratas (10)
        filas.append([rot, pct(sin) if es_pct else num(sin), pct(con) if es_pct else num(con)])
    tabla_doc(d, filas)
    d.add_heading("5. Oferta actual y optimizada", 1)
    d.add_paragraph("La oferta optimizada es la que se logra con mejoras de gestión, sin inversión.")
    tabla_doc(d, [["Activo", "Capacidad actual", "Oferta optimizada"]] + [[r, num(a), num(o)] for _f, r, a, o in OFERTA])
    d.add_paragraph("El sistema de agua no tiene planta de tratamiento ni línea de conducción, y hoy no existen unidades básicas de saneamiento.")
    d.add_heading("6. Análisis técnico de la alternativa elegida", 1)
    for s in ("agua", "alc", "ubs"):
        loc, tam, tec, plan = ANALISIS_TECNICO[s]
        d.add_heading(NOMBRE_SISTEMA[s], 2)
        tabla_doc(d, [["Aspecto", "Factores empleados"], ["Localización", loc], ["Tamaño", tam], ["Tecnología", tec], ["Planteamiento técnico", plan]])
    d.add_heading("7. Metas físicas de la alternativa elegida", 1)
    for k, s in enumerate(("agua", "alc", "ubs")):
        d.add_paragraph(f"7.{k + 1} {NOMBRE_SISTEMA[s]}")
        tabla_doc(d, [["Naturaleza", "Componente", "Factor productivo", "Unidad física", "Cantidad", "Dimensión física", "Cantidad", "Material o característica", "Disponibilidad del terreno"]] +
                  [[c[0], c[1].strip(), c[5], c[6], num(c[7]), DIM[c[8]], num(c[9]), c[10], c[11]] for c in COMP[s]], 7)
    d.add_paragraph("7.4 Intangibles")
    tabla_doc(d, [["Naturaleza", "Acción", "Factor productivo", "Unidad", "Cantidad"]] + [[c[0], c[1], c[5], c[6].strip(), num(c[7])] for c in COMP["int"]], 7.5)
    d.save(SALIDA / "04_Estudio_Tecnico_Demanda_Oferta_Metas.docx")


# ================================================================== 05 taller de diagnóstico (PPTX)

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

    s = diapositiva("Taller de diagnóstico de agua y saneamiento del distrito de Santiago")
    texto(s, "Con la EPS, la municipalidad distrital, la junta de usuarios y vecinos de los tres sectores. Santiago, 15 de octubre de 2026.", 3, 18)
    s = diapositiva("1. Peligros del área de estudio y exposición de las unidades productoras")
    cortos = {"SISTEMA DE AGUA POTABLE": "Sistema de agua potable", "SISTEMA DE ALCANTARILLADO SANITARIO": "Sistema de alcantarillado sanitario", "TODOS LOS SISTEMAS": "Todos los sistemas"}
    tabla_ppt(s, [["Peligro", "¿Antecedentes?", "Frecuencia", "Intensidad", "Grado de peligro", "¿Cambios futuros?", "Características de los cambios", "Exposición", "UP expuesta"]] +
              [[p[0], p[1], p[2], p[3], p[4], p[5], p[6] or "—", p[7], cortos[p[8]]] for p in PELIGROS], 2.6, [3.2, 2.8, 2.5, 2.5, 2.8, 2.8, 8.2, 2.5, 4.5], 11, 1.5)
    texto(s, "Exposición: grado Bajo, Medio o Alto de la unidad productora (UP) frente a cada peligro.", 11.5, 13, 1.5)
    s = diapositiva("2. Vulnerabilidad de las unidades productoras")
    tabla_ppt(s, [["Unidad productora", "Fragilidad: tipo de construcción", "Fragilidad: aplicación de normas de construcción", "Resiliencia: capacidad de los operadores para responder ante un evento natural",
                   "Resiliencia: capacidad de respuesta de la organización ante una contingencia", "Resiliencia: capacidad financiera de la entidad", "Resiliencia: existencia de recursos financieros para la respuesta"]] +
              [[UPS[k][1], *v] for k, v in enumerate(VULNERABILIDAD)], 2.6, [7.2, 3.8, 4, 4.4, 4.4, 4, 4], 12, 2)
    texto(s, "Escala: grado de vulnerabilidad Bajo, Medio, Alto o Muy alto.", 10.5, 13, 1.5)
    s = diapositiva("3. Hallazgos de la visita de campo (octubre de 2026)")
    tabla_ppt(s, [["Tema", "Situación encontrada"], ["Reservorio elevado", f"Según la inspección estructural tiene {RESERVORIO_TALLER} años de antigüedad; fisuras en la cuba"],
                  ["Sector Santa Dominguita", f"Prueba de percolación hecha en el taller: {PERCOLACION_TALLER} min/cm; letrinas de hoyo seco en mal estado"],
                  ["Continuidad", f"{HORAS_HOY} horas al día en promedio"]], 3, [9, 22.8], 14, 1.5)
    nombres = {"agua": "Agua potable", "alc": "Alcantarillado sanitario", "ubs": "Saneamiento básico (UBS)", "gestion": "Gestión de los servicios"}
    s = diapositiva("4. Problema central, efectos y causas")
    texto(s, f"Problema central: {PROBLEMA}.\nEfectos: {EFECTOS}.", 2.2, 13, 3)
    tabla_ppt(s, [["Sistema", "Causa directa", "Causas indirectas"]] + [[nombres[k], v[0], "\n".join(f"{i + 1}. {x}" for i, x in enumerate(v[1]))] for k, v in CAUSAS.items()], 5.6, [5.5, 10.3, 16], 12, 1.9)
    s = diapositiva("5. Objetivo central, fines y medios")
    texto(s, f"Objetivo central: {OBJETIVO}.\nFin: {FIN}.", 2.2, 13, 3)
    tabla_ppt(s, [["Sistema", "Medio de primer nivel", "Medios fundamentales"]] + [[nombres[k], v[0], "\n".join(f"{i + 1}. {x}" for i, x in enumerate(v[1]))] for k, v in MEDIOS.items()], 5.6, [5.5, 10.3, 16], 12, 1.9)
    s = diapositiva("6. Matriz de involucrados")
    tabla_ppt(s, [["Involucrado", "Posición", "Interés", "Estrategia", "Compromiso"]] + [[i[0], i[1].replace("Coperante", "Cooperante"), *i[2:]] for i in INVOLUCRADOS], 2.4, [7.5, 3, 7.2, 7.4, 6.7], 12, 1.8)
    prs.save(SALIDA / "05_Taller_Peligros_Arbol_e_Involucrados.pptx")


# ================================================================== 06 resolución (PDF escaneado, sin texto): UEI, modalidad y financiamiento

def doc06():
    lineas = ["GOBIERNO REGIONAL DE ICA", "RESOLUCIÓN GERENCIAL GENERAL REGIONAL N° 0187-2026-GORE-ICA/GGR", "Ica, 18 de noviembre de 2026", "",
              "VISTO: el proyecto de agua potable, alcantarillado y saneamiento básico de Santiago,", "La Venta Baja y Santa Dominguita, distrito de Santiago.", "",
              "SE RESUELVE:", "Artículo 1. Designar como Unidad Ejecutora de Inversiones (UEI) del proyecto a la",
              "SUBGERENCIA DE OBRAS", "del Gobierno Regional de Ica. Responsable de la UEI:", "ING. TEODORO ANICAMA PECHO.",
              "Artículo 2. Disponer que el proyecto se ejecute por administración directa.",
              "Artículo 3. Financiar el proyecto con la fuente de financiamiento recursos ordinarios.",
              "Artículo 4. Encargar a la Gerencia Regional de Infraestructura el seguimiento.",
              "", "Regístrese y comuníquese.", "", "                                                   (firma y sello ficticios)", "                                                   Gerencia General Regional"]
    im = pagina_escaneada(lineas)
    ruta = SALIDA / "_resolucion.jpg"
    im.save(ruta, quality=80)
    c = canvas.Canvas(str(SALIDA / "06_Resolucion_UEI_y_Modalidad_Escaneada.pdf"), pagesize=A4)
    c.drawImage(ImageReader(str(ruta)), 0, 0, A4[0], A4[1])
    c.save()
    ruta.unlink()


# ================================================================== 07 presupuesto (XLSX)

def doc07():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Presupuesto alternativa 1"
    cab = ["Naturaleza", "Componente", "Unidad", "Cantidad", "Costo unitario directo (S/)", "Costo directo (S/)"]
    cuadros = [("Porcentajes del presupuesto (ejecución por administración directa)", [["Concepto", "Porcentaje"], ["Gastos generales", pct(GG)], ["Utilidad", "No aplica"], ["IGV", "No aplica (los precios de los insumos ya lo incluyen)"]])]
    for s in ("agua", "alc", "ubs", "int"):
        cd, base, tot = INV[1][s]
        filas = [cab] + [[c[0], c[1].strip(), c[2], c[3], c[4], r2(c[3] * c[4])] for c in COMP[s]]
        filas.append(["", "Costo directo del sistema" if s != "int" else "Costo directo de intangibles", "", "", "", r2(cd)])
        if s in FLETE:
            filas += [["", "Mitigación ambiental (monto total del sistema)", "", "", "", MITIGACION[s]], ["", "Flete (monto total del sistema)", "", "", "", FLETE[s]]]
        filas += [["", "Gastos generales", "", "", "", r2(tot - base)], ["", f"COSTO TOTAL – {NOMBRE_SISTEMA[s].upper()}", "", "", "", r2(tot)]]
        cuadros.append((NOMBRE_SISTEMA[s], filas))
    cuadros.append(("Costos indirectos de inversión (montos totales)", [["", "Concepto", "Unidad", "Cantidad", "Costo unitario (S/)", "Costo total (S/)"]] + [["", i[0], i[1], i[2], i[3], i[2] * i[3]] for i in INDIRECTOS]))
    cuadros.append(("Resumen", [["", "Concepto", "", "", "", "Monto (S/)"], ["", "Costo de inversión sin control concurrente", "", "", "", r2(TOTAL_SIN_CC[1])],
                                ["", "Control concurrente (Ley N.° 31358)", "", "", "", CONTROL_CONCURRENTE], ["", "COSTO TOTAL DE INVERSIÓN", "", "", "", r2(TOTAL[1])]]))
    hoja(ws, "Presupuesto de inversión a precios de mercado – ALTERNATIVA 1 (elegida)", cuadros, [26, 52, 26, 12, 24, 20])

    ws = wb.create_sheet("Alternativa 2 (no elegida)")
    cd, base, tot = INV[2]["agua"]
    hoja(ws, "ALTERNATIVA 2 (no elegida): agua superficial del canal La Achirana – solo cambia el sistema de agua potable", [
        ("Componentes que reemplazan a los pozos, el bombeo y la impulsión", [cab] + [[c[0], c[1].strip(), c[2], c[3], c[4], r2(c[3] * c[4])] for c in COMP_ALT2]),
        ("Resumen de la alternativa 2", [["Concepto", "Monto (S/)"], ["Costo total del sistema de agua potable con gastos generales", r2(tot)], ["Costo de inversión sin control concurrente", r2(TOTAL_SIN_CC[2])], ["COSTO TOTAL DE INVERSIÓN", r2(TOTAL[2])]])],
        [26, 52, 26, 12, 24, 20])
    wb.save(SALIDA / "07_Presupuesto_de_Inversion.xlsx")


# ================================================================== 08 cronogramas (CSV)

def doc08():
    per = [f"Bimestre {i + 1}" for i in range(N_PERIODOS)]
    relleno = lambda av: [x or "" for x in list(av) + [0] * (N_PERIODOS - len(av))]  # noqa: E731
    filas = [[f"# {AVISO}"], ["# Cronograma de ejecución física y financiera por bimestre – ALTERNATIVA 1. Cada celda es la cantidad de la meta ejecutada en el bimestre."],
             ["# Las fechas de cada componente son las de su ejecución financiera; los montos siguen el avance físico."],
             ["Sistema", "Concepto", "Unidad", "Meta total", *per, "Fecha de inicio", "Fecha de término"]]
    for s in ("agua", "alc", "ubs", "int"):
        ini, ter = FECHAS_FISICAS[s]
        filas.append([NOMBRE_SISTEMA[s], "EJECUCIÓN FÍSICA DEL SISTEMA (inicio y término)", "", "", *[""] * N_PERIODOS, f_(ini), f_(ter)])
        for c in COMP[s]:
            filas.append([NOMBRE_SISTEMA[s], f"{c[1].strip()} ({c[0].lower()})", c[2], c[3], *relleno(c[12]), f_(c[13]) if s != "int" else "", f_(c[14]) if s != "int" else ""])
    filas.append(["Intangibles", "EJECUCIÓN FINANCIERA DE LOS INTANGIBLES (inicio)", "", "", *[""] * N_PERIODOS, f_(COMP["int"][0][13]), ""])
    for i in INDIRECTOS:
        filas.append(["Costos indirectos", i[0], i[1], i[2], *relleno(i[4]), f_(i[5]), f_(i[6])])
    with open(SALIDA / "08_Cronograma_Fisico_y_Financiero.csv", "w", encoding="utf-8-sig", newline="") as fh:
        csv.writer(fh, delimiter=";").writerows(filas)


# ================================================================== 09 operación y mantenimiento, evaluación y sostenibilidad (PDF con texto)

def doc09():
    e1, e2 = EVAL[1], EVAL[2]
    e = [P("OPERACIÓN Y MANTENIMIENTO, EVALUACIÓN SOCIAL Y SOSTENIBILIDAD", "Title"), P(f"<b>Proyecto:</b> {PROYECTO}."),
         P("1. Costos de operación y mantenimiento de la alternativa 1 (precios de mercado)", "Heading3"),
         P("El costo anual de cada rubro es cantidad × costo unitario × frecuencia anual (veces al año).")]
    cab = ["Rubro", "Unidad", "Con proyecto: cantidad", "Con proyecto: costo unitario (S/)", "Con proyecto: frecuencia anual", "Sin proyecto: cantidad", "Sin proyecto: costo unitario (S/)", "Sin proyecto: frecuencia anual"]
    titulos = {"agua": "1.1 Agua potable", "san": "1.2 Alcantarillado sanitario", "ubs": "1.3 Unidades básicas de saneamiento (costo de UNA unidad)"}
    for srv in ("agua", "san", "ubs"):
        e.append(P(titulos[srv], "Heading4"))
        for (s, nom, _f), filas in OYM.items():
            if s != srv:
                continue
            e += [P(nom), tabla([cab] + [[r, um] + ([num(x) for x in par[0]] if par and par[0] else ["–"] * 3) + ([num(x) for x in par[1]] if par and par[1] else ["–"] * 3) for r, um, par in zip(RUBROS, UM_RUBRO, filas)],
                                [4.2, 1.6, 1.9, 2.2, 2, 1.9, 2.2, 1.8], fuente=7)]
        if srv == "agua":
            e.append(P(f"Costo anual de operación y mantenimiento del agua potable: con proyecto S/ {miles(OYM_AGUA, 2)}; sin proyecto S/ {miles(OYM_AGUA_SIN, 2)}."))
        elif srv == "san":
            e.append(P(f"Costo anual de operación y mantenimiento del alcantarillado: con proyecto S/ {miles(OYM_SAN, 2)}; sin proyecto S/ {miles(OYM_SAN_SIN, 2)}."))
        else:
            e.append(P(f"Cantidad de UBS con proyecto: {N_UBS}; sin proyecto no hay UBS. Costo anual de mantenimiento de las {N_UBS} unidades: S/ {miles(OYM_UBS, 2)}."))
    e += [P(f"El desinfectante (hipoclorito de calcio) se presupuesta aparte, por consumo: precio S/ {PRECIO_CLORO:.2f} por kilogramo."),
          P(f"Alternativa 2 (canal y planta de tratamiento): la operación del agua potable cambia a S/ {miles(OYM_ALT2[17][1])} por mes en insumos químicos y S/ {miles(OYM_ALT2[19][1])} por mes en servicios (energía); lo demás es igual."),
          P("2. Beneficio social del agua potable", "Heading3"),
          tabla([["Parámetro", "Valor"], ["Forma de abastecimiento de los no conectados", "Por camión cisterna, con pago por volumen de agua (no hay acarreo)"],
                 ["Situación actual de los conectados", "Conectados con medición (85 % de las conexiones domésticas tiene medidor)"], ["Tarifa que pagan los usuarios con micromedición (S/ por m3)", f"{TARIFA:.2f}"],
                 ["Situación con proyecto", "Conectados con medición (100 % de micromedición)"],
                 ["Pago mensual por el servicio de agua que declaran las familias conectadas (encuesta de campo, S/ por mes)", f"{PAGO_AGUA_ENCUESTA:.2f}"]], [11, 6.8]),
          P("3. Costos a precios sociales", "Heading3"),
          P("Desagregado del costo total de inversión de cada sistema (S/) de la alternativa 1 y factores de corrección para la costa:"),
          tabla([["Rubro", "Agua potable", "Alcantarillado sanitario", "Saneamiento básico (UBS)", "Intangibles", "Factor de corrección"]] +
                [[r] + [miles(DESAGREGADO[s][k], 2) if DESAGREGADO[s][k] else "–" for s in ("agua", "alc", "ubs", "int")] + [fc] for k, (r, fc) in enumerate(FACTORES)] +
                [["Total"] + [miles(r2(INV[1][s][2]), 2) for s in ("agua", "alc", "ubs", "int")] + [""]], [4.2, 2.9, 2.9, 2.9, 2.4, 2.5], fuente=7.5),
          P(f"Factor de corrección del expediente técnico (estudio definitivo), la supervisión, la gestión del proyecto y la liquidación: {FC_INDIRECTOS:.2f}."),
          P("Factores de corrección de la operación y el mantenimiento, iguales con y sin proyecto, en agua potable, alcantarillado y UBS (operación, mantenimiento rutinario y periódico): "
            + "; ".join(f"{r.lower()} {fc}" for r, fc in FACTORES[1:5]) + f". El desinfectante se corrige como bien no transable ({FACTORES[1][1]}). No hay bienes transables ni combustible en la operación y el mantenimiento."),
          P("4. Evaluación social", "Heading3"),
          P(f"Tasa social de descuento: {pct(TSD)}, tanto en la evaluación costo beneficio del agua potable como en la de costo efectividad del saneamiento y en el cálculo de la tarifa."),
          tabla([["Indicador", "Alternativa 1 (elegida)", "Alternativa 2"], ["Inversión a precio de mercado, sin control concurrente (S/)", miles(e1["inversion"], 2), miles(e2["inversion"], 2)],
                 ["Inversión a precio social (S/)", miles(e1["social"], 2), miles(e2["social"], 2)], ["VAN social del agua potable (S/)", miles(e1["van"], 2), miles(e2["van"], 2)],
                 ["TIR social del agua potable", f"{e1['tir'] * 100:.2f} %", f"{e2['tir'] * 100:.2f} %"], ["ICE del saneamiento (S/ por habitante)", miles(e1["ice"], 2), miles(e2["ice"], 2)]], [8.4, 4.7, 4.7]),
          P("5. Sostenibilidad", "Heading3"),
          P("Reposición de equipos a precios privados (electrobombas, tableros y medidores): " + "; ".join(f"año {a}, S/ {miles(v)}" for a, v in REPOSICION.items()) + ". En los demás años no hay reposición."),
          P(f"Tarifa media de largo plazo: S/ {e1['tarifa_total']:.2f} por m3 (inversión, operación y mantenimiento) y S/ {e1['tarifa_om']:.2f} por m3 si solo cubre la operación y el mantenimiento."),
          P(f"Operación y mantenimiento: al término de la obra los sistemas se transfieren a {OPERADOR}, que los operará y mantendrá durante los {FUNCIONAMIENTO} años del horizonte. "
            "La unidad ejecutora, la modalidad de ejecución y la fuente de financiamiento están en la resolución (documento 06)."),
          P("6. Riesgos", "Heading3"),
          tabla([["Tipo de riesgo", "Descripción", "Probabilidad de ocurrencia", "Impacto", "Medida de mitigación"]] + [[r[0], r[1], r[2].capitalize(), r[3].capitalize(), r[4]] for r in RIESGOS], [3, 5, 2.4, 2, 5.4]),
          P("7. Impacto ambiental", "Heading3"),
          P("Durante la ejecución. Impactos negativos: " + "; ".join(f"({i + 1}) {x[0].lower()}{x[1:]}" for i, x in enumerate(IMPACTOS_EJEC)) + f". Medidas de mitigación: {MITIGACION_EJEC[0].lower()}{MITIGACION_EJEC[1:]}. Su costo está en el presupuesto."),
          P("Durante el funcionamiento:"),
          tabla([["Impacto negativo", "Medidas de mitigación", "Costo anual (S/)"]] + [[a, b, miles(c)] for a, b, c in IMPACTOS_FUNC], [6, 8.8, 3]),
          P("8. Marco lógico de la alternativa elegida", "Heading3")]
    niveles = {9: "Fin", 10: "Propósito", 11: "Componente: agua potable", 12: "Componente: alcantarillado sanitario", 14: "Componente: saneamiento básico (UBS)", 15: "Componente: gestión de los servicios"}
    e += [tabla([["Nivel", "Indicador"]] + [[niveles[f], t] for f, t in INDICADORES.items()], [5, 12.8]), Spacer(1, 6),
          tabla([["Acción", "Indicador (meta)"]] + [list(a) for a in ACCIONES], [8.9, 8.9]),
          P("9. Conclusiones y recomendaciones", "Heading3"), P(CONCLUSION)]
    pdf("09_OyM_Evaluacion_Social_y_Sostenibilidad.pdf", e)


# ================================================================== 10 fe de erratas (TXT)

def doc10():
    (SALIDA / "10_Fe_de_Erratas.txt").write_text(f"""{AVISO}

GOBIERNO REGIONAL DE ICA - UNIDAD FORMULADORA DE LA GERENCIA REGIONAL DE INFRAESTRUCTURA
FE DE ERRATAS N° 001-2026

Ica, 7 de diciembre de 2026

Se corrigen los siguientes datos de los documentos del proyecto:

1. Documento 02, Informe de la EPS, hoja «Población», cuadro A, fila «Tasa de crecimiento poblacional anual»:
   DICE:       {pct(TASA_DICE)}
   DEBE DECIR: {pct(TASA)}
   (se invirtieron los dígitos de la tasa intercensal del INEI)

2. Documento 04, Estudio técnico, cuadro de la sección 4, fila «Horas de bombeo al día», columna «Con proyecto»:
   DICE:       {BOMBEO_CON_DICE}
   DEBE DECIR: {DEMANDA[7][4]}

Los demás datos de los documentos no cambian.
""", encoding="utf-8")


def leeme():
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: ampliación y mejoramiento del agua potable (pozos y bombeo), ampliación del alcantarillado y creación de unidades básicas
de saneamiento (UBS) en Santiago, La Venta Baja y Santa Dominguita (distrito de Santiago, Ica). Plantilla: fte-saneamiento-urbano
(hoja principal «Aspectos Generales»). Lo generan generar_caso_santiago.py (documentos) y esperado_caso_santiago.py
(esperado.json), en la carpeta de arriba.

Qué ejercita que el caso Celendín deja vacío: costa, gobierno regional, EPS, fuente subterránea y sistema por bombeo (captación
subterránea, estación de bombeo, línea de impulsión, horas de bombeo), bombeo de desagüe, UBS (2.2.5, 3.5.1 D, 3.5.2 D, 3.6.1 D,
3.7.2 D a F, 4.2.1 D), usuarios industriales, conectados con medición, solo camión cisterna, terreno como componente, operación
asistida, administración directa (sin utilidad ni IGV), recursos ordinarios y cronogramas por bimestre (7 periodos).
No interviene el tratamiento de aguas residuales: 2.2.4, 3.5.1 C, 3.5.2 C, 3.6.1 C y lo demás de la PTAR quedan vacíos.

Documentos
  01 PDF    Resumen ejecutivo: UF (1.1), nombre y objeto (1.3), alternativas (2.5), brecha (2.6), indicadores (4.4) y conclusión.
  02 XLSX   Informe de la EPS: población y no conectados (2.3), UP y activos (2.2.1 a 2.2.3), gestión (2.2.8) y conexiones (3.2.1).
  03 PNG    Foto del cuadro de pozos: las fuentes de agua (2.1.4) SOLO están aquí.
  04 DOCX   Características físicas (2.1.3), área de las UBS (2.2.5), horizonte (3.1), parámetros (3.2.1), oferta (3.3), análisis
            técnico y metas físicas (3.5).
  05 PPTX   Peligros y exposición (2.1.5, 2.2.6), vulnerabilidad (2.2.7), problema, causas, medios e involucrados (2.3 a 2.5).
  06 PDF    Resolución escaneada, sin texto: UEI y su responsable (1.1), modalidad y financiamiento (4.7). SOLO están aquí.
  07 XLSX   Presupuesto (3.6.1) de la alternativa 1 y, en otra hoja, lo que cambia en la alternativa 2.
  08 CSV    Cronograma físico (3.6.3) y fechas del financiero (3.6.4), por bimestre.
  09 PDF    O&M (3.7), beneficio y precios sociales (4.1 a 4.4), sostenibilidad y operador (4.6), riesgos, ambiente y marco lógico.
  10 TXT    Fe de erratas.

Trampas
  Conflictos: antigüedad del reservorio (02: {ACTIVOS_AGUA[3][8]} años; 05: {RESERVORIO_TALLER}), pago mensual por el agua (02: {GESTION[0][6]:.2f}; 09: {PAGO_AGUA_ENCUESTA:.2f})
    y tasa de percolación del sector de las UBS (04: {AREA_UBS[3]} min/cm; 05: {PERCOLACION_TALLER}).
  Fe de erratas: tasa de crecimiento ({pct(TASA_DICE)} -> {pct(TASA)}) y horas de bombeo con proyecto ({BOMBEO_CON_DICE} -> {DEMANDA[7][4]}).
  Sin dato en los documentos: responsable de formular la ficha (no es la responsable de la UF), ingreso familiar de Santa
    Dominguita, código de las unidades productoras y documento de disponibilidad hídrica del pozo P-3 (en trámite).
  No deben entrar: un cuarto sistema (la PTAR de Yaurilla es de otra unidad productora y no se interviene), la EPS como unidad
    ejecutora, utilidad ni IGV (administración directa), los componentes y costos de la alternativa 2 (canal La Achirana), los
    {MESES_OBRA} meses de obra como fase de ejecución, las letrinas como UBS existentes.

Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-saneamiento-urbano/caso-santiago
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
