"""Caso «Nuevo Belén»: creación del agua potable por gravedad con tratamiento y UBS composteras en selva alta (Lamas, San
Martín). Un solo sistema para dos caseríos que hoy acarrean agua de quebrada y usan letrinas. Una sola alternativa.
El departamento, la provincia y el distrito son reales; los caseríos, cifras, nombres, ubigeos y resoluciones son ficticios."""
import datetime

from motor_casos import *  # noqa: F401,F403

F = datetime.date
TITULO = "Agua potable y UBS composteras en Nuevo Belén y Alto Belén (selva alta, creación)"
SISTEMAS = {"agua": "CREACIÓN", "ubs": "MEJORAMIENTO"}
PROYECTO = ("CREACIÓN DEL SERVICIO DE AGUA POTABLE Y MEJORAMIENTO DEL SERVICIO DE SANEAMIENTO BÁSICO RURAL EN LOS CASERÍOS NUEVO BELÉN Y ALTO BELÉN, "
            "DISTRITO DE ALONSO DE ALVARADO, PROVINCIA DE LAMAS, DEPARTAMENTO DE SAN MARTÍN")
NIVEL, ENTIDAD = "GOBIERNO LOCAL", "Municipalidad Distrital de Alonso de Alvarado"
UF, UF_RESP, FORMULADOR = "Unidad Formuladora de la Gerencia de Desarrollo Territorial", "Ing. Rosario Tuanama Isuiza", "Ing. Hernán Pinchi Cachique"
UEI, UEI_RESP = "Gerencia de Obras y Mantenimiento de Infraestructura", None  # NO está en los documentos
LUGAR = ("SAN MARTÍN", "LAMAS", "ALONSO DE ALVARADO")
CCPP = [("Nuevo Belén", "2205020047"), ("Alto Belén", "2205020052")]

ZONA = "SELVA ALTA"
FISICO = [("Arcilla limosa", 1085, "18 a 27", 1480, 82), ("Arcilla con grava", 1142, "17 a 26", 1510, 83)]
FUENTE_FISICO = "SENAMHI, estación Alao"
FUENTES = [("Quebrada Shitariyacu", F(2026, 7, 21), 4.2, 3.1, 1236, 312480, 9292615, "Sin uso", "SI", "Resolución Directoral N° 0412-2026-ANA-AAA.HUALLAGA", "Turbiedad y coliformes termotolerantes"),
           ("Quebrada Agua Mansa", F(2026, 7, 22), 1.6, 0.9, 1198, 313105, 9291870, "Riego", "NO", "", "Hierro y coliformes totales")]
QMIN_DICE = {0: 3.8}  # FE DE ERRATAS: el informe dice 3.8 l/s; vale 3.1
TRATAMIENTO = ("SI", "el agua de la quebrada Shitariyacu SÍ necesita tratamiento (filtración y desinfección) antes del consumo.")
PELIGROS = [("Lluvias intensas", "SI", "Alto", "Alto", "Alto", "Si", "Tormentas más frecuentes entre diciembre y marzo", "Alto", AGUA), ("Deslizamientos", "SI", "Medio", "Alto", "Alto", "Si", "Mayor saturación de laderas deforestadas", "Medio", AGUA),
            ("Sismos", "SI", "Bajo", "Medio", "Medio", "No", "", "Bajo", "TODOS LOS SISTEMAS")]

UPS = [("ubs", 312915, 9290480, "Nuevo Belén", "NO", "NO", "NO"), ("ubs", 313360, 9291015, "Alto Belén", "NO", "NO", "NO")]
SB = [(("Nuevo Belén", "NO", "NO", 14.5, "Arcilla limosa de baja permeabilidad"), [("Letrina o similar", 48, "Madera y calamina", 9, "Malo", 21, "Hoyos llenos, sin ventilación y con moscas")]),
      (("Alto Belén", "NO", "NO", None, "Arcilla con grava, ladera de 15 %"), [("Letrina o similar", 13, "Madera", 7, "Malo", 5, "Casetas caídas y losas rajadas")])]
VULNERABILIDAD = [("Alto", "Alto", "Alto", "Medio", "Alto", "Alto"), ("Alto", "Alto", "Alto", "Medio", "Alto", "Muy alto")]

ANIO_BASE, TASA = 2026, 0.0142
POB = [(236, 56, 720, "Padrón de Usuarios"), (104, 24, 640, "Padrón de Usuarios")]
IE_N, OTRAS_N = 2, 1
FUENTES_DATO = ["Padrón de usuarios", "Padrón de usuarios", "Cálculo propio", "Encuesta de campo", "Encuesta de campo", "Encuesta de campo", "ESCALE - MINEDU", "Municipalidad distrital", "INEI - Censo 2017"]
ACCESO_AGUA, ACCESO_SAN = [(0, 0), (0, 0)], [(0, 0), (0, 0)]
ACARREO = [(24, 3, 2, 18), None, (20, 2, 2, 18), (28, 1, 1, 10)]
INVOLUCRADOS = [("Pobladores de Nuevo Belén y Alto Belén", "Cooperante", "Contar con agua segura y baños dignos en su vivienda", "Asambleas informativas en cada etapa", "Aportar mano de obra no calificada y pagar la cuota familiar"),
                ("Municipalidad Distrital de Alonso de Alvarado", "Cooperante", "Reducir la brecha de agua y saneamiento rural", "Incluir el proyecto en la programación multianual", "Financiar y ejecutar la obra"),
                ("Centro de Salud de Roque", "Cooperante", "Disminuir las enfermedades diarreicas en niños", "Charlas de higiene en las viviendas", "Vigilar la calidad del agua"),
                ("Agricultores de la quebrada Agua Mansa", "Oponente", "Mantener el agua que usan para riego", "Explicar que la captación será en otra quebrada", "Respetar la faja marginal")]
PROBLEMA = "Limitado acceso de la población de Nuevo Belén y Alto Belén a servicios de agua potable y saneamiento básico de calidad"
CAUSAS = {"agua": ("Inexistencia de infraestructura de agua potable", ["Consumo de agua de quebrada sin tratamiento", "Tiempo excesivo dedicado al acarreo"]),
          "ubs": ("Inadecuada disposición sanitaria de excretas", ["Letrinas colapsadas y sin mantenimiento"]),
          "gestion": ("Limitada organización para administrar los servicios", ["Ausencia de una JASS constituida", "Escasos conocimientos de higiene en las familias"])}
EFECTO = "Alta incidencia de enfermedades diarreicas y parasitarias en la población infantil"
OBJETIVO = "Adecuado acceso de la población de Nuevo Belén y Alto Belén a servicios de agua potable y saneamiento básico de calidad"
MEDIOS = {"agua": ("Existencia de infraestructura de agua potable", ["Abastecimiento de agua tratada por red pública", "Conexiones domiciliarias en todas las viviendas"]),
          "ubs": ("Adecuada disposición sanitaria de excretas", ["Unidades básicas de saneamiento con compostera"]),
          "gestion": ("Eficiente organización para administrar los servicios", ["JASS constituida y capacitada", "Familias con prácticas de higiene adecuadas"])}
FIN = "Reducción de enfermedades diarreicas y parasitarias en la población infantil"
ALTERNATIVAS = [[("Servicio de agua potable", "Sistema de abastecimiento de agua potable de Nuevo Belén", "Captación de barraje en la quebrada Shitariyacu, 2 350 m de conducción, planta de filtros lentos, reservorio de 15 m3, 3 480 m de redes y 83 conexiones domiciliarias"),
                 ("Servicio de saneamiento", "Sistema de saneamiento básico de Nuevo Belén", "Construcción de 83 UBS de doble cámara compostera con lavadero multiusos y zanja de infiltración para aguas grises")]]
ANALISIS_ALT = ("la única alternativa viable. Las UBS con arrastre hidráulico se descartaron porque el suelo arcilloso tiene una percolación de 14.5 min/cm, mayor que el límite de 12 min/cm de la norma técnica rural; "
                "la quebrada Agua Mansa se descartó porque no tiene disponibilidad hídrica.")
BRECHA = {"agua": 340, "san": 340}

DEMANDA = {25: (0, 1), 26: (0, 1), 28: (None, 70), 29: (0, None), 30: (None, 0.25), 31: (None, 1.3), 32: (None, 2), 33: (None, 0.2), 34: (0, 24)}
DEMANDA_DICE = {33: 0.25}  # FE DE ERRATAS: pérdidas con proyecto 25 % -> 20 %
IE = [("Institución educativa inicial N° 1184", 1, 18, 20), ("Institución educativa primaria N° 0763", 1, 46, 20)]
OTRAS = {"ubs": (3, 3)}
TECNICA = {"agua": ("La captación está a 2.4 km de los caseríos y 94 m por encima del reservorio, lo que permite conducir por gravedad", "Para la demanda máxima diaria del año 20: 0.61 l/s, y un reservorio de 15 m3",
                    "Filtración lenta con prefiltro de grava y cloración por goteo, por la turbiedad de la quebrada", "Captación de barraje, conducción de PVC de 1 1/2 pulgadas, planta de filtros lentos de 0.65 l/s, reservorio apoyado de 15 m3, aducción, redes y 83 conexiones"),
           "ubs": ("En el lote de cada vivienda, a 8 m del dormitorio y fuera de quebradas", "Una UBS por vivienda, más tres para la escuela inicial, la primaria y el local comunal", "Doble cámara compostera con separación de orina, porque el suelo no infiltra",
                   "Se construirán 83 UBS composteras de albañilería con ducha, urinario, lavadero y zanja de infiltración de aguas grises")}
TIPO_AGUA, TIPO_FUENTE, TEC_UBS = "Sistema por gravedad con tratamiento", "FUENTE SUPERFICIAL", "UBS/COMPOSTERA"
ACTA1 = "Acta de libre disponibilidad de terreno N° 002-2026"
PASO = "Acta de autorización de paso de los predios"
METAS = {"agua": [("Construcción", "Captación superficial ", "Infraestructura", "und", 1, "m2", 24, "Barraje fijo de concreto con toma lateral", ACTA1), ("Construcción", "Línea de conducción", "Infraestructura", "ml", 2350, "", "", "Tubería PVC C-10 de 1 1/2 pulgadas", PASO),
                  ("Construcción", "Planta de tratamiento de agua potable", "Infraestructura", "und", 1, "m2", 86, "Prefiltro y dos filtros lentos de arena", ACTA1), ("Construcción", "Reservorio", "Infraestructura", "und", 1, "m3", 15, "Apoyado, de concreto armado, con caseta de cloración", ACTA1),
                  ("Construcción", "Línea de aducción", "Infraestructura", "ml", 420, "", "", "Tubería PVC C-10 de 2 pulgadas", PASO), ("Construcción", "Red de distribución", "Infraestructura", "ml", 3480, "", "", "Tubería PVC C-10 de 3/4 a 1 1/2 pulgadas", PASO),
                  ("Construcción", "Conexiones domiciliarias", "Infraestructura", "und", 83, "", "", "Caja termoplástica, llave de paso y lavadero", "Padrón de beneficiarios con firmas")],
         "ubs": [[("Construcción", "Unidad Básica de Saneamiento (UBS)", "Infraestructura", "und", 58, "m2", 4.6, "Doble cámara compostera de albañilería", "Padrón de beneficiarios con firmas")],
                 [("Construcción", "Unidad Básica de Saneamiento (UBS)", "Infraestructura", "und", 25, "m2", 4.6, "Doble cámara compostera de albañilería", "Padrón de beneficiarios con firmas")]]}
OBRAS = {"agua": [("Construcción", "Captación superficial ", "und", 1, 21450, {3: 1}), ("Construcción", "Línea de conducción", "ml", 2350, 48.6, {3: 1200, 4: 1150}), ("Construcción", "Planta de tratamiento de agua potable", "und", 1, 118700, {4: 0.4, 5: 0.6}),
                  ("Construcción", "Reservorio", "und", 1, 64200, {4: 0.5, 5: 0.5}), ("Construcción", "Línea de aducción", "ml", 420, 55.3, {5: 420}), ("Construcción", "Red de distribución", "ml", 3480, 41.9, {5: 1500, 6: 1980}), ("Construcción", "Conexiones domiciliarias", "und", 83, 865, {6: 40, 7: 43})],
         "ubs": [("Construcción", "Unidad Básica de Saneamiento (UBS)", "und", 83, 11480, {4: 15, 5: 25, 6: 25, 7: 18})],
         "int": [("Implementación", "Plan de comunicación y educación sanitaria", "Plan", 1, 38500, {3: 0.2, 4: 0.2, 5: 0.2, 6: 0.2, 7: 0.1, 8: 0.1}), ("Implementación", "Plan de capacitación para la gestión del servicio", "Plan", 1, 24800, {5: 0.3, 6: 0.3, 7: 0.2, 8: 0.2})]}
MITIGA, FLETE = {"agua": 14200, "ubs": 9800}, {"agua": 31500, "ubs": 58600}
GG, UTI, IGV = 0.12, 0, 0
SIN_IGV = "La obra se ejecutará por administración directa: no se considera utilidad ni IGV sobre el costo directo."
INDIRECTOS = {0: ("Estudio", 1, 62400, F(2027, 2, 1), F(2027, 3, 26), {1: 0.5, 2: 0.5}), 1: ("Servicio", 1, 11200, F(2027, 2, 8), F(2027, 3, 31), {1: 0.5, 2: 0.5}), 2: ("Servicio", 1, 96500, F(2027, 4, 5), F(2027, 9, 30), {3: 0.2, 4: 0.2, 5: 0.2, 6: 0.2, 7: 0.1, 8: 0.1}),
              3: ("Servicio", 1, 18600, F(2027, 4, 5), F(2027, 9, 30), {3: 0.2, 4: 0.2, 5: 0.2, 6: 0.2, 7: 0.1, 8: 0.1}), 5: ("Servicio", 1, 14500, F(2027, 9, 6), F(2027, 9, 30), {8: 1})}
CONTROL = 0
PERIODICIDAD, PERIODOS = "Mensual", 8
MESES = (2, 6)
FECHAS = {"agua": (F(2027, 4, 5), F(2027, 8, 27)), "ubs": (F(2027, 5, 3), F(2027, 8, 27)), "int": (F(2027, 4, 5), F(2027, 9, 24))}

NO = (0, 0, 0)
OYM = {"admin": {1: ("personal", (1, 350, 12), None), 3: ("global", (1, 120, 1), None), 4: ("global", (1, 25, 12), None)},
       "rut": {2: ("personal", (4, 50, 4), None), 3: ("global", (1, 180, 1), None), 4: ("global", (1, 260, 2), None)},
       "per": {1: ("personal", (2, 90, 2), None), 4: ("global", (1, 640, 1), None)},
       "ubs_rut": {4: ("global", (1, 6, 12), None), 5: ("global", (2, 3.5, 12), None)}, "ubs_per": {2: ("personal", (1, 50, 1), None), 4: ("global", (1, 35, 1), None)}}
CLORO = (0.0025, 18.5)
N_UBS = (0, 83)
FC = (0.943, 0.847, 0.82, 0.61, 0.50, 0.735)
REPARTO = {"agua": (0, .58, .12, .10, .20, 0), "ubs": (0, .60, .10, .12, .18, 0), "int": (0, .30, .70, 0, 0, 0)}
MOROSIDAD, EXONERADOS, SUBSIDIO = 0.05, 3, None
RIESGOS = [("Operacional", "Turbiedad alta en la quebrada en época de lluvias", "alta", "moderado", "Prefiltro de grava y cierre temporal de la toma"), ("Contexto de cambio climático", "Deslizamientos sobre la línea de conducción", "media", "mayor", "Anclajes, reforestación y pases protegidos"),
           ("Financiero", "Familias que dejan de pagar la cuota", "media", "moderado", "Capacitación a la JASS y corte por deuda")]
AMB_EJEC = (["Generación de polvo y ruido por la excavación de zanjas", "Pérdida de cobertura vegetal en la franja de tuberías"], "Humedecer el terreno, reponer la vegetación y retirar el desmonte a un botadero autorizado")
AMB_FUNC = [("Generación de lodos en los filtros lentos", "Secado y disposición en zanja", 450), ("Mal manejo del compost de las UBS", "Control semestral de humedad y tiempo de secado", 380)]
ACTA = ["Expediente N° 118-2026-MDAA/A", "El Concejo Municipal de Alonso de Alvarado, en sesión ordinaria del 9 de noviembre de 2026, ACUERDA:",
        "PRIMERO.- Que la obra de agua potable y saneamiento de Nuevo Belén y Alto Belén se ejecute por la modalidad de ADMINISTRACIÓN DIRECTA, por contar la municipalidad con equipo técnico y maquinaria propia.",
        "SEGUNDO.- Financiar la inversión con RECURSOS DETERMINADOS (canon y FONCOMUN).", "TERCERO.- Encargar la operación y el mantenimiento a la Junta Administradora de Servicios de Saneamiento (JASS) de Nuevo Belén, que se constituirá durante la ejecución.",
        "Regístrese, comuníquese y cúmplase."]
MODALIDAD, FINANCIA, OPERADOR = 0, 4, "Junta Administradora de Servicios de Saneamiento (JASS) de Nuevo Belén"
INDICADORES = {9: "Disminución de 32 % a 15 % de los casos de diarrea en menores de cinco años al quinto año", 10: "El 100 % de la población accede a agua potable y a disposición sanitaria de excretas al primer año de operación",
               11: "Un sistema de agua potable por gravedad con 83 conexiones en funcionamiento", 12: "Se cuenta con 83 UBS composteras construidas y en uso", 15: "Una JASS constituida y 80 familias capacitadas en educación sanitaria"}
ACCIONES = [("Construcción de la captación y la línea de conducción", "1 captación y 2 350 m de tubería"), ("Construcción de la planta y el reservorio", "1 planta de 0.65 l/s y 1 reservorio de 15 m3"),
            ("Tendido de redes y conexiones domiciliarias", "3 900 m de tubería y 83 conexiones"), ("Construcción de unidades básicas de saneamiento", "83 UBS composteras"), ("Implementación de los planes de educación sanitaria y capacitación", "2 planes ejecutados en 6 meses")]
CONCLUSION = "Se recomienda aprobar y declarar viable el proyecto porque es socialmente rentable, cierra la brecha de agua y saneamiento de 340 personas y su operación es sostenible con la cuota familiar."
RESULTADOS = {"inversion": 2095588.96, "social": 1595788.86, "van": 531263.59, "tir": 0.1806, "ice": 2921.77}  # calculados con la propia ficha

ING_CENSO = 580  # CONFLICTO
CONFLICTOS = {"POBL!L28": [640, 580], "INVE!M30": [58600, 52600]}
DOCUMENTOS = [("01_Resumen_Ejecutivo_Nuevo_Belen.pdf", "Resumen ejecutivo – agua potable y saneamiento rural de Nuevo Belén y Alto Belén", [
                   s_general, s_alternativas, s_brecha, s_indicadores, "Dato del INEI: el ingreso promedio mensual familiar de Alto Belén es de S/ 580 según el censo.", s_marco]),
              ("02_Diagnostico_Social_y_Padron.xlsx", "Diagnóstico social", [s_poblacion, s_involucrados, s_vulnerabilidad]),
              ("03_Informe_Campo_Fuentes_y_Saneamiento.docx", "Informe de campo: fuentes de agua, suelos y letrinas", [s_fisico, s_unidades, s_basico]),
              ("04_Foto_Cuadro_de_Peligros.jpg", "Cuadro N° 6 – Peligros y exposición", [s_peligros]),
              ("05_Presentacion_Arbol_de_Problemas.pptx", "Taller participativo", [s_arbol]),
              ("06_Memoria_de_Calculo_y_Metas.pdf", "Memoria de cálculo: demanda, planteamiento técnico y metas", [s_demanda, s_tecnica, "En la cotización de transporte el flete de las UBS figura con S/ 52 600."]),
              ("07_Presupuesto_y_Cronograma.xlsx", "Presupuesto y cronograma", [s_presupuesto, s_cronograma]),
              ("08_Operacion_Evaluacion_y_Sostenibilidad.docx", "Operación, evaluación social y sostenibilidad", [s_oym, s_social, s_sostenibilidad]),
              ("09_Acuerdo_de_Concejo_Escaneado.pdf", "Acuerdo de Concejo N° 047-2026-MDAA", [s_acta]),
              ("10_Fe_de_Erratas.txt", "Fe de erratas", ["1. Informe de campo (documento 03): en el cuadro de fuentes, el caudal mínimo estimado de la quebrada Shitariyacu dice 3.8 l/s; debe decir 3.1 l/s.",
                                                         "2. Memoria de cálculo (documento 06): en los parámetros de la demanda, las pérdidas de agua con proyecto dicen 25 %; deben decir 20 %."])]
LEEME = """Qué prueba: un solo sistema de agua para dos caseríos sin servicio (acarreo), UBS por centro poblado, obra por administración
directa (sin utilidad ni IGV) y una sola alternativa.
Conflictos: ingreso familiar de Alto Belén (02: 640; 01: 580) y flete de las UBS (07: 58 600; 06: 52 600).
Fe de erratas: caudal mínimo de la quebrada (3.8 -> 3.1) y pérdidas con proyecto (25 % -> 20 %).
Sin dato: responsable de la UEI y ensayo de percolación de Alto Belén. No hay alcantarillado ni PTAR: sus hojas quedan vacías."""
