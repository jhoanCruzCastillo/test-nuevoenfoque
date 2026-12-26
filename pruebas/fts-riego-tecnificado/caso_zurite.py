"""Caso 3: gravedad tecnificada (multicompuertas y mangas) en Zurite, Anta (Cusco). Productores de 2 ha o menos, 100 % público. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Multicompuertas y mangas Tambo Real – Zurite, Anta (sierra)"
NOMBRE, CODIGO, HA = ("MEJORAMIENTO Y AMPLIACIÓN", "DEL SERVICIO DE AGUA PARA RIEGO TECNIFICADO", "EN LA COMUNIDAD CAMPESINA DE TAMBO REAL DEL DISTRITO DE ZURITE, PROVINCIA DE ANTA, DEPARTAMENTO DE CUSCO"), 2701956, 36.5
UF = ("Gobierno Local", "Municipalidad Provincial de Anta", "Unidad Formuladora de la Municipalidad Provincial de Anta", ("Wilbert Huamán Cusi", "Ingeniero Agrícola"), ("Yanet Quispe Sullca", "Economista"))
UEI = ("Gobierno Local", "Municipalidad Provincial de Anta", "Gerencia de Desarrollo Económico", ("Percy Challco Tito", "Ingeniero Agrónomo"), "Subgerencia de Riego y Desarrollo Agropecuario")
LUGAR, UTM, ALTURA, REGION = ("Cusco", "Anta", "Zurite", "Tambo Real"), (799860, 8511240, "18 - L"), 3365, "Sierra"
HIDRO = ("Atlántico", "Urubamba", "Vilcanota", "Hatunmayo")
VIAS = [("Cusco", "Izcuchaca", 26, .75, "Carretera asfaltada", "B"), ("Izcuchaca", "Zurite", 14, .5, "Carretera asfaltada", "R"), ("Zurite", "Tambo Real", 3.2, .15, "Trocha carrozable", "M")]
OUA, FORMAL = ("Urubamba Vilcanota", "Cusco", "Junta de Usuarios Cusco", None, "Comité de Usuarios Tambo Real", "Comunidad Campesina Tambo Real"), False
FUENTES = {"Canal": ("Canal Hatunmayo", 799420, 8512310, "18 - L", 3392), "Manantial (Puquial)": ("Qoripujio", 798850, 8512640, "18 - L", 3418)}
SITUACION = ["La comunidad riega 36.5 ha por surcos desde acequias de tierra, sin control del caudal que entra a cada parcela.", "Ninguna familia conduce más de 2 ha: la parcela promedio es de 0.7 ha. El agua erosiona los surcos en las partes altas y encharca las bajas."]
CLAVE_SITUACION = "erosiona los surcos en las partes altas"
PROBLEMA, OBJETIVO = "Baja producción y productividad agrícola en la comunidad de Tambo Real.", "Incremento de la producción y productividad agrícola en la comunidad de Tambo Real."
AFECTADA = ("Rural", ("Junta de Usuarios Cusco", None, None), 185, 740, "Censo comunal 2025")
OBJETIVA = ("Rural", ("Comité de Usuarios Tambo Real", None, None), 52, 214, "Padrón comunal actualizado a marzo de 2026")
INDICADORES = [("Rendimiento agrícola del maíz blanco", 3100, 4900, "Encuesta de la Agencia Agraria Anta"), ("Eficiencia de aplicación del riego parcelario", 30, 60, "Evaluación de riego en parcela")]
INVOLUCRADOS = [("Comunidad Campesina Tambo Real", "Local", "Organización comunal", "Beneficiario", "Asegurar el riego de sus parcelas", "Aporta los terrenos para las obras comunes"),
                ("Municipalidad Provincial de Anta", "Local", "Gobierno Local", "Cooperante", "Elevar la producción de la provincia", "Financia el proyecto")]
ALTERNATIVAS = ("Riego por gravedad tecnificada con multicompuertas y mangas", None)
HORIZONTE, CLAVE_HORIZONTE = (10, "Es el periodo que fija la ficha simplificada para cultivos anuales."), "cultivos anuales"
ACREDITA, CAUDAL = ("SI", "NO", "la Resolución Administrativa N° 0093-2017-ANA-ALA CUSCO"), 48.5
OFERTA = ([48.5, 48.5, 48.5, 45, 40, 36, 34, 34, 36, 40, 44, 48], [7, 7, 7, 7, 7.5, 7.5, 7.5, 7.5, 7.5, 7, 7, 7], [36.5] * 12, [15, 15, 15, 15, 12, 12, 12, 12, 12, 15, 15, 15])
FUENTE_OFERTA = "Aforos del canal Hatunmayo hechos por la municipalidad, 2025"
ETO, PEF = [3.6, 3.5, 3.4, 3.3, 3.1, 2.9, 3, 3.4, 3.8, 4.1, 4.2, 3.9], [3.4, 3.3, 2.7, 1, .2, .1, .1, .2, .6, 1.3, 1.9, 2.9]
SIN = ("GRAVEDAD POR SURCOS", .3)
CEDULA_SIN = [("GRAVEDAD", "MAÍZ BLANCO", [16, 16, 16, 16, 0, 0, 0, 0, 16, 16, 16, 16]), ("GRAVEDAD", "PAPA", [9.5, 9.5, 9.5, 0, 0, 0, 0, 0, 0, 9.5, 9.5, 9.5]), ("GRAVEDAD", "HABA", [6, 6, 6, 0, 0, 0, 0, 6, 6, 6, 6, 6]), ("GRAVEDAD", "CEBADA", [5, 5, 5, 5, 0, 0, 0, 0, 0, 0, 5, 5])]
KC_SIN = [[1.15, 1.1, .95, .7, 0, 0, 0, 0, .4, .6, .85, 1.05], [1.1, .95, .7, 0, 0, 0, 0, 0, 0, .45, .75, 1.05], [1.05, .8, .5, 0, 0, 0, 0, .45, .6, .8, 1, 1.1], [1.05, 1.1, .8, .4, 0, 0, 0, 0, 0, 0, .35, .75]]
FUENTE_SIN = "Agencia Agraria Anta, campaña 2024-2025"
CON = [(22.5, "MULTICOMPUERTAS", 60), (14, "MANGAS", 55)]
CEDULA_CON = [("MULTICOMPUERTAS", "MAÍZ BLANCO", [22.5, 22.5, 22.5, 22.5, 0, 0, 0, 0, 22.5, 22.5, 22.5, 22.5]), ("MANGAS", "PAPA", [8, 8, 8, 0, 0, 0, 8, 8, 8, 8, 8, 8]), ("MANGAS", "HABA", [6, 6, 6, 0, 0, 0, 0, 6, 6, 6, 6, 6])]
KC_CON = [[1.15, 1.1, .95, .7, 0, 0, 0, 0, .4, .6, .85, 1.05], [1.1, .95, .7, 0, 0, 0, .45, .7, 1, 1.1, .9, .6], [1.05, .8, .5, 0, 0, 0, 0, .45, .6, .8, 1, 1.1]]
FUENTE_CON = "Acuerdo de asamblea comunal del 8 de marzo de 2026"
TECNICO = ("Se tecnifican las 36.5 ha que hoy tienen turno de riego en la comunidad, sin sumar área nueva.", "El área está en la pampa de Anta, con pendientes menores de 3 %, sin restos arqueológicos en la superficie.", "Las multicompuertas y las mangas trabajan con baja presión, son baratas y las familias las pueden reparar solas.")
DESCRIPCION = "Mejoramiento de la toma en el canal Hatunmayo, 820 m de canal de concreto, dos cámaras de carga, tubería enterrada de PVC con hidrantes, tubos de multicompuertas en 22.5 ha y mangas en 14 ha."
EXPEDIENTE = 34500
COMUNES = {22: ("Toma en canal", 1, 14200, 48.5), 23: ("Canal de concreto", 820, 128, 48.5), 25: ("Revestimiento con concreto", 2, 18400, 45), 29: ("Tubería de PVC", 1240, 88.5, 24), 30: ("Tubería de PVC", 3150, 41.2, 12), 34: ("Varios", 1, 16800, None), 35: ("Válvulas tipo compuerta", 1, 27600, None)}
PARCELARIA, CAPACITACION, ASISTENCIA = ("Riego por multicompuertas", 4260), (1, 16800), (1, 29400)
FUENTE_COSTOS, HP = "Precios de ferreterías de Izcuchaca y Cusco, febrero de 2026", None
PLAZOS = [(F(2026, 11, 2), F(2026, 12, 18)), (F(2027, 5, 3), F(2027, 9, 30)), (F(2027, 9, 6), F(2027, 10, 15)), (F(2027, 10, 18), F(2028, 6, 30))]
AVANCE = [[1, 0, 0, 0, 0, 0], [0, 0, .55, .45, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, .35, .65, 0]]
PUBLICO, MODALIDAD = 1, ("administración indirecta, por núcleo ejecutor", "ADMINISTRACIÓN INDIRECTA – NÚCLEO EJECUTOR")
REPOSICION, REPONE = (19600, 4), "las mangas de polietileno"
OYM_SIN, OYM_CON, BOMBEO_SIN, BOMBEO_CON = (5200, 640, 380), (6900, 2450, 720), None, None
BENEF_SIN = [("MAÍZ BLANCO", 16, 3100, 3.2, 4100), ("PAPA", 9.5, 10500, 1.1, 6200), ("HABA", 6, 1400, 3.8, 2900), ("CEBADA", 5, 1700, 1.6, 1500)], []
BENEF_CON = [("MAÍZ BLANCO", 22.5, 4900, 3.2, 5200), ("PAPA", 8, 17200, 1.1, 8400), ("HABA", 6, 2300, 3.8, 3600)], []
OPERADOR, ACUERDOS = "Comité de Usuarios Tambo Real", [("Acta de asamblea comunal del 8 de marzo de 2026", "Asumir la operación y mantenimiento con faenas y una cuota anual"), ("Constancia de posesión de las parcelas", "No cambiar el uso agrícola de las parcelas beneficiadas")]
PELIGROS = {"Heladas": ("ALTO", "Adelantar la siembra y regar antes de la helada", None), "Sequías": ("MEDIO", "Turnos de riego según el caudal del mes", None), "Granizadas": ("MEDIO", "Seguro agrario catastrófico para los cultivos", 2400), "Lluvias intensas.": ("BAJO", "Limpieza de drenes antes de diciembre", 3100)}
CERTIFICADO, FECHA = False, F(2026, 4, 17)
IMPACTOS = [[("Compactación del suelo por la maquinaria", "Pase de arado al terminar la obra", 2700)], [("Mangas rotas abandonadas en las parcelas", "Punto de acopio en el local comunal", 900), ("Encharcamiento al final de los surcos", "Drenes cortos y control del tiempo de riego", None)]]
CONFLICTOS, CORRIGE, PROHIBIDOS = {}, {}, {}
DOCUMENTOS = [
    ("01_Informe_de_Identificacion.docx", "Informe de identificación", [s_nombre, s_brecha, s_institucional, s_ubicacion, s_vias, s_situacion, s_problema]),
    ("02_Ficha_de_la_Organizacion.png", "Ficha de la organización de usuarios", [s_oua, s_poblacion]),
    ("03_Matrices.pdf", "Matrices de involucrados e indicadores", [s_involucrados, s_indicadores, s_alternativas]),
    ("04_Balance_de_Agua.pdf", "Informe de balance hídrico", [s_fuentes, s_acreditacion, s_oferta, s_clima, s_horizonte, s_cedula_sin]),
    ("05_Cultivos_scan.pdf", "Cultivos propuestos", [s_cedula_con]),
    ("06_Kc.csv", "Coeficientes de cultivo", [s_kc]),
    ("07_Ingenieria.docx", "Informe de ingeniería", [s_tecnico, s_descripcion, s_presupuesto]),
    ("08_Programacion.xlsx", "Programación de la obra", [s_plazos, s_avance]),
    ("09_Informe_Economico.docx", "Informe económico", [s_financiamiento, s_oym, s_benef_sin, s_benef_con, s_rentabilidad]),
    ("10_Compromisos_y_Ambiente.pdf", "Compromisos, riesgos y ambiente", [s_sostenibilidad, s_riesgos, s_ambiente, s_fecha]),
]
LEEME = """Qué prueba: riego por gravedad tecnificada con dos métodos, cuatro cultivos hoy y tres con proyecto, 100 % público por ser productores de 2 ha o menos, dos fuentes de agua,
organización sin formalizar, cédula propuesta en un PDF escaneado, Kc en un CSV, organización en una imagen, hectáreas con decimales.
Sin dato: alternativa 2, comisión de usuarios, bombeo."""
