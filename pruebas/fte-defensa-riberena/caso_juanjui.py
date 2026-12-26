"""Caso 4 (control): recuperación de la defensa del río Huallaga (Juanjuí – San Martín), selva, una alternativa. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Defensa ribereña del río Huallaga – Juanjuí (recuperación, una alternativa)"
PROYECTO = "Recuperación del servicio de protección en riberas de río vulnerables ante el peligro de inundación en la margen derecha del río Huallaga, sector La Merced, distrito de Juanjuí, provincia de Mariscal Cáceres, departamento de San Martín"
NATURALEZA = "Recuperación"
INSTITUCION = ('GOBIERNO NACIONAL', 'Autoridad Nacional de Infraestructura', 'Unidad Formuladora de la Dirección de Soluciones Integrales', 'Ing. Rolando Tuanama Sangama')
PUNTOS = 3
TEXTO_BRECHA = "La intervención cierra tres puntos críticos en ribera de río: La Merced, Puerto Amberes y Las Palmas."
_L = ("San Martín", "Mariscal Cáceres", "Juanjuí")
ESTUDIO = [(*_L, "La Merced"), (*_L, "Puerto Amberes"), (*_L, "Las Palmas")]
INFLUENCIA = [(*_L, "La Merced"), (*_L, "Puerto Amberes")]
CROQUIS = "Mapa de inundación del modelo Iber con caudal de 100 años"
SUELOS = [("Limoso", 940000, "Barrancos inestables que se desploman al bajar el río", "Sondajes de agosto de 2026"), ("Arena fina", 310000, "Playas e islas que cambian cada año", "Sondajes de agosto de 2026")]
CLIMA = (283, 26.8, 79, 1390, "Senamhi, estación Juanjuí")
ACCESO = "Se llega por la carretera Fernando Belaunde Terry desde Tarapoto (136 km) y por el puerto fluvial. La ciudad vive del cacao, el comercio y el transporte en botes por el Huallaga."
SERVICIOS = [("Agua potable", "Planta de tratamiento con captación en el Huayabamba"), ("Telefonía", "Cobertura 4G de tres operadores"), ("Educación", "Dos instituciones de nivel secundario")]
RECURSOS = [("Roca", "Cantera Pajarillo a 41 km"), ("Combustible", "Dos grifos en la ciudad"), ("Barcazas", "Se alquilan en Puerto Amberes")]
PELIGROS = {"Inundaciones": ("Inundación de marzo de 2021 con 0.95 m de agua en 400 viviendas", "Modelo hidráulico de 2026"), "Lluvias intensas": ("Lluvias de 96 mm en un día en 2021", "Escenarios climáticos del Senamhi"), "Vientos fuertes": ("Ventarrones que arrancan techos en setiembre", None), "Sismos": ("Sismo de magnitud 7.5 en Moyobamba en 1990", "Mapa de zonas sísmicas"), "Erosión": ("El barranco retrocede cinco metros por año", "Informe del Ingemmet de 2024")}
FRECUENCIA = {"Inundaciones": ("A", "X", "ANA 2025"), "Lluvias intensas": ("A", "A", "Senamhi 2025"), "Vientos fuertes": ("M", "B", "Indeci 2023"), "Sismos": ("M", "M", "IGP 2024"), "Erosión": ("X", "X", "Ingemmet 2024")}
PREGUNTAS = {0: (1, "Dos personas murieron en el desplome de 2021"), 1: (1, "Unas 260 personas por dengue y leptospirosis"), 3: (1, "Cuatro meses hasta reponer el enrocado"), 4: (1, "El puerto dejaría de atender a 900 pasajeros diarios")}
UPS = [("Hospital de Juanjuí", (308214, 9205611, 284.2, 1984, "Ministerio de Salud", "Hospital de dos pisos con 46 camas", "S-1+120", 285.3), ("Queda a 85 m del barranco", "X"), ("Pabellones antiguos sin refuerzo", "A"), ("Tiene plan de contingencia actualizado", "B"), "Anegamiento de emergencia y rayos X", "MA"),
       ("Puerto Amberes", (308052, 9205380, 281.7, 2008, "Municipalidad Provincial de Mariscal Cáceres", "Rampa y embarcadero de concreto", "S-0+870", 285.0), ("Está dentro del cauce de crecidas", "X"), ("Losas sin pilotes", "A"), ("La municipalidad repone la rampa en un mes", "M"), "Pérdida de la rampa y del patio", "AX"),
       ("Colector principal de alcantarillado", (308190, 9205497, 280.9, 1997, "Empresa Prestadora de Servicios Moyobamba", "Tubería de 24 pulgadas en 1.9 km", "S-1+010", 285.2), ("Corre al pie del barranco", "X"), ("Tubería de concreto simple", "A"), ("La empresa no tiene tubería de repuesto", "A"), "Rotura de 350 m y vertido al río", "AX")]
UPS = [(n, g, (a, "A" if x == "X" else x), fr, re_, d, r.replace("X", "A")) for n, g, (a, x), fr, re_, d, r in UPS]
DEFENSA = {"nombre": "Enrocado de La Merced", "situacion": "El enrocado de 2005 solo cubre 420 m y se asentó 0.70 m; el agua lo sobrepasa en cada creciente grande.",
           "ubicacion": [(*_L, "La Merced", 308101, 9205430)],
           "activos": [("Enrocado de La Merced", "Capítulo 10 de la Norma E.060 del Reglamento Nacional de Edificaciones", 0, "Asentado y con roca de tamaño insuficiente", "Reforzar y prolongar 1 220 m", ("10/09/2025", "R", "Relleno de huecos con roca menor", 38000, 1, 0, "Falta excavadora", "Gerencia de Infraestructura")),
                       ("Organización responsable de la operación y mantenimiento", "Plan de Gestión de Riesgos de Desastres del Gobierno Regional o Local", 1, "Oficina con un ingeniero y dos operarios", "Sumar un especialista en ríos", None)],
           "plan": "Resolución de Alcaldía 118-2024", "protegidas": [3, 3, 2, 1, 1], "exposicion": {"Inundaciones": "X", "Lluvias intensas": "M", "Sismos": "M", "Erosión": "X"}, "vulnerabilidad": "MAMMAA",
           "mapa": [("Enrocado de La Merced", 308101, 9205430)], "mapa_fuente": "Levantamiento batimétrico de julio de 2026"}
POBLACION = (8420, 2105, "Urbano", "Empadronamiento de Indeci 2025")
OTRA_POB = None
AGENTES = [("Hospital de Juanjuí", "Sociedad Civil", "Beneficiario", "Evacua pacientes en cada creciente", "Atender todo el año", "Cede un área para el campamento"), ("Municipalidad Provincial de Mariscal Cáceres", "Municipaliad Provincial", "Cooperante", "El puerto se destruye cada dos años", "Un malecón seguro", "Recibe y mantiene la obra"),
           ("Transportistas fluviales", "Población Afectada", "Oponente", "Temen perder el embarcadero", "Seguir usando la rampa durante la obra", "Aceptan mudarse a un muelle provisional")]
PROBLEMA = "Unidades Productoras en riesgo acceden a servicios de protección inadecuados frente a inundaciones"
CAUSAS = [("Desbordes del agua del río.", "El barranco pierde cinco metros cada año", ["Insuficiente estabilidad de taludes de las riberas de los cauces por procesos de erosión y socavación."]), ("Ineficiente gestión del servicio", "El enrocado se repara solo después de cada creciente", ["Inadecuadas capacidades para la gestión del servicio"])]
EFECTOS = [("Daños o destrucción de la infraestructura de las Unidades Productoras", "El hospital se anegó en 2021", [("Interrupción de los servicios.", "Emergencia cerró 19 días"), ("Costos de atención de emergencia, rehabilitación y reconstrucción.", "Se gastaron S/ 2 700 000")])]
ACCIONES = {"1.1": ("Construcción", "Muro de protección"), "2.1": ("Implementación", "Instrumentos de gestión del servicio de protección (capacidad organizacional)"), "2.2": ("Implementación", "Capacidades del personal de la organización en la gestión del servicio (capacidad humana)")}
ALTERNATIVAS = [("Muro de protección enrocado con geotextil y uña volada", ["1.1"], ["2.1"], ["2.2"])]
TECNOLOGIA = [("Muro de protección", "Enrocado", ("Condiciones climáticas y físicas", "Disponibilidad de recursos"), "Admite asentamientos en suelo limoso sin perder función")]
MEDIDAS = "Se colocará una uña volada de roca de 6 m, geotextil no tejido y drenes en el barranco."
RESUMEN = [("Caudal de 9 850 m3/s con periodo de retorno de 100 años", "Margen derecha desde el puerto hasta el hospital", ["Enrocado"], "1 640 m de muro enrocado", "Talud 2:1, altura de 7.5 m y corona de 4 m", "Hidráulica, batimetría y geotecnia")]
HORIZONTE = [(2, 30, 40)]
DEMANDA = 3
OFERTA = [("Estructura de Protección.", 1, ["Reponer roca en los tramos asentados"], 1)]
METAS = [{"1.1": (1, 1640, "ml"), "2.1": (2, None, ""), "2.2": (5, None, "")}]
COSTOS = [{"unit": {"1.1": 5260, "2.1": 38500, "2.2": 6900}, "gg": .12, "util": .07, "igv": .18, "otros": [96000, 388000, 455000, 41000]}]
CRONOGRAMA = [(F(2027, 4, 5), "Trimestre", 5, {"1.1": (0, .2, .45, .25, .1), "2.1": (0, 0, 0, 1, 0), "2.2": (0, 0, 0, .4, .6)}, [(.2,) * 5, (1, 0, 0, 0, 0), (0, .25, .3, .3, .15), (0, 0, 0, 0, 1)])]
APORTE = None
INICIO_OPERA = "agosto de 2028"
OYM = [((14000, 21000, 9500, None), (26000, 68000, 31000, 4200))]
REGION, FACTORES = "selva", (.82, .61, .50, .626, "diésel B5")
COMPOSICION = {"1.1": (.14, .26, .05, .07, .12, .36), "2.1": (.2, 0, .8, 0, 0, 0), "2.2": (.45, 0, .55, 0, 0, 0)}
COMP_OYM = {"Personal": (0, 0, .3, .3, .4, 0), "Bienes": (.7, .1, 0, 0, 0, .2), "Servicios": (1, 0, 0, 0, 0, 0), "Otros": (1, 0, 0, 0, 0, 0)}
_n = [u[0] for u in UPS]
EVITADOS = {"sectores": [], "danos": None, "divisa": None, "cultivos": [], "ups": {_n[0]: (48600000, 0, 410000), _n[1]: (6200000, 0, 95000), _n[2]: (0, 1840000, 260000)}, "otros": [("Interrupción prolongada del Tránsito vehicular", 720000)]}
BENEFICIOS = ["Costo evitado por recuperación (reconstrucción) de la Unidad Productora", "Costo evitado por atención de la emergencia por inundación y erosión"]
_ue = "Dirección de Soluciones Integrales"
_pl = {21: (F(2027, 4, 5), F(2027, 5, 14), _ue), 26: (F(2027, 5, 17), F(2027, 7, 9), "Consorcio proyectista"), 33: (F(2027, 7, 12), F(2028, 6, 16), "Empresa supervisora"), 40: (F(2027, 7, 12), F(2028, 5, 31), "Consorcio constructor"), 41: (F(2028, 1, 17), F(2028, 6, 9), "Consultora en gestión"), 44: (F(2028, 6, 19), F(2028, 6, 30), _ue)}
PLAN_EJEC = [_pl]
DURACION = [(1, 3)]
PREVIAS = {("F", 0): "La faja marginal se fijó con resolución de 2022", ("E", 3): "Sin restos arqueológicos según inspección de 2026"}
MODALIDAD, FINANCIA, OPERADOR = 1, 0, "Municipalidad Provincial de Mariscal Cáceres, mediante su Gerencia de Infraestructura"
ACTA = ["AYUDA MEMORIA – REUNIÓN DEL 21 DE OCTUBRE DE 2026", "Se definió lo siguiente para el proyecto de defensa ribereña de Juanjuí:", "a) Modalidad de ejecución: administración indirecta, por contrata.", "b) Fuente de financiamiento: recursos ordinarios.", f"c) Operación y mantenimiento: {OPERADOR}."]
SOST = [("La Gerencia de Infraestructura tiene un ingeniero y dos operarios", "Reglamento de organización"), ("Cada año se programan S/ 129 200 para el mantenimiento", "Compromiso presupuestal"), ("Acuerdo con los transportistas para cuidar la rampa", "Acta de acuerdo"), ("La municipalidad mantiene el malecón desde 2005", "Informe de gestión")]
RIESGOS = [("Construcción", "Creciente repentina con la uña abierta", "Alta", "Alto", "Trabajar la uña entre junio y octubre"), ("Social", "Bloqueo de transportistas fluviales", "Media", "Medio", "Habilitar un muelle provisional")]
CONCLUSIONES = ["Cierre de brechas: atiende tres puntos críticos del Huallaga.", "Contribución al bienestar: el hospital atiende sin evacuar pacientes.", "Sostenibilidad: la municipalidad compromete el mantenimiento anual.", "Juicio técnico: la batimetría de 2026 respalda el trazo."]
RECOMENDACIONES = ["Viabilizar el proyecto con la alternativa única.", "Comprar la roca antes de las lluvias."]
TAMBIEN = {"S4!B32": ["Sociedad Civil"]}  # los transportistas fluviales: gremio o población
CONFLICTOS = {"S8!K89": [1640, 1460]}
CORRIGE = {"S6!H24": 35, f"CEV!G{98 + 1}": 6500000}
PROHIBIDOS = {"S6!H24": [30], "CEV!G99": [6200000]}


def s_evitados_no(c, D, E):
    D.p("El área inundable es urbana: no hay tierras de cultivo ni cosechas que proteger.")
    E.vacias += ["CEV!B13", "CEV!E13", "CEV!H13", "CEV!K13", "CEV!E28", "CEV!E45"]


DOCUMENTOS = [("01_Perfil_Resumen.docx", "Defensa ribereña de Juanjuí: resumen", [s_general, s_fisico, s_involucrados, s_evitados_no]), ("02_Estudio_de_Riesgo.docx", "Estudio de riesgo", [s_peligros, s_frecuencia, s_ups]),
              ("03_Diagnostico_Enrocado.pdf", "Diagnóstico del enrocado de La Merced", [s_defensa, s_exposicion]), ("04_Problema_y_Solucion.docx", "Problema y solución", [s_arbol, s_acciones, "No se plantea una segunda alternativa: el muro de concreto no es viable en suelo limoso.", s_tecnico, s_horizonte, s_metas]),
              ("05_Costos.xlsx", "Costos", [s_presupuesto, s_cronograma, s_mantenimiento]), ("06_Beneficios_y_Evaluacion.docx", "Beneficios y evaluación social", [s_beneficios, s_evitados_up, s_social]),
              ("07_Gestion.pdf", "Gestión y sostenibilidad", [s_gestion, s_sostenibilidad, s_conclusiones]), ("08_Ayuda_Memoria_scan.pdf", "Ayuda memoria", [s_acta]),
              ("09_Metrados_Topografia.txt", "Metrados", ["Metrado de topografía, setiembre de 2026.", "Acción Construcción – Muro de protección: 1 unidad, dimensión 1 460 ml."]),
              ("10_Fe_de_Erratas.docx", "Fe de erratas", ["En el documento 04, la vida útil de la infraestructura de la alternativa 1 no es 30 años sino 35 años.", "En el documento 06, el costo de recuperación (reconstrucción) de Puerto Amberes dice 6 200 000 y debe decir 6 500 000."])]
LEEME = """Qué prueba (control, no se usó para afinar): selva, gobierno nacional, recuperación de un enrocado con plan de mantenimiento, una alternativa, zona urbana sin cultivos y cinco trimestres.
Conflicto: longitud del muro (04: 1 640 m; 09: 1 460 m).
Fe de erratas: vida útil (30 -> 35 años) y recuperación de Puerto Amberes (6 200 000 -> 6 500 000).
Sin dato: agricultura, otros involucrados, responsables de la alternativa 2."""
