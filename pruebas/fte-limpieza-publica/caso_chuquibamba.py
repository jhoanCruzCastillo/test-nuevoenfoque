"""Caso de CONTROL (no se usa para afinar): pueblo pequeño, compostaje manual y relleno manual, casi todo en un Word y un PDF."""
import datetime

from motor_casos import *  # noqa: F403

F = datetime.date
TITULO = "Limpieza pública de Chuquibamba – Condesuyos, Arequipa (control)"
SEMILLA, PRECIO, LUGAR = 109, .96, ("Arequipa", "Condesuyos", "Chuquibamba", "Chuquibamba")
MENSUAL = False
KG_DIA, KM, LITROS, HECTAREAS, REPONE = True, True, False, True, False
SITUACION = ["La municipalidad recoge los residuos tres días por semana con un volquete prestado por el área de obras.", "No hay papeleras en la plaza ni en los parques, y el botadero de Quebrada Honda está junto a la carretera."]
INVOLUCRADOS = [("Municipalidad Provincial de Condesuyos", "Local", "Cooperante", "Ordenar el servicio de limpieza pública", "Contratar al personal del relleno"), ("Familias de Chuquibamba", "Local", "Beneficiario", "Tener calles limpias", "Separar los restos de cocina"), ("Propietarios vecinos de Quebrada Honda", "Local", "Oponente", "Que el relleno no contamine su agua", "Participar en el comité de vigilancia")]
TERRENO = "El terreno de Pampa Colorada, de 3,5 ha, está inscrito a nombre de la municipalidad."
RELLENO = "Queda en Pampa Colorada, a 6 km del pueblo."
CONCLUSION = "Conviene ejecutar el proyecto porque resuelve la disposición final de Chuquibamba con un relleno manual de bajo costo y aprovecha los residuos orgánicos en compost para las áreas verdes."
ACCIONES = [251, 252, 253, 254, 255, 256, 257, *range(261, 265), *range(271, 276), 277, 278, 287, 288]
DETALLES = {372: "papeleras de 50 lts", 373: "BARRIDO MANUAL", 374: "kit de barrido MANUAL", 383: "planta MANUAL", 393: "sanitario MANUAL", 394: "(0 - 2", 395: "eléctrico - MANUAL", 415: "Pintado de murales con mensajes de reciclaje"}
OMITE = {399, 402, 414}
DATOS = {
    "": {"B17": "RECUPERACIÓN", "AU6": F(2026, 11, 20), "S40": "Gobierno Local", "S41": "Municipalidad Provincial de Condesuyos", "S42": "Unidad Formuladora de Condesuyos", "S43": "Arq. Leonor Taco Huamaní", "S44": "Ing. Percy Llerena Cáceres", "S56": "Gobierno Local", "S57": "Municipalidad Provincial de Condesuyos", "S58": "Gerencia de Obras y Desarrollo Urbano", "S59": "Ing. Nancy Cornejo Zúñiga", "Q70": 742180, "AA70": 8248910, "AN70": 2945, "O71": "SIERRA",
         "AE115": .35, "P124": 740660, "W124": 8250330, "AE124": 9600, "AE128": 1.3, "AE130": 1, "AE131": 6, "AE132": 118000, "AE133": 107320, "AE135": 1, "AE136": "38 %", "B190": "X", "B191": "X", "U190": "X", "U299": "X", **{f"Y{f}": "X" for f in (305, 306, 307, 309, 313, 316)}, "H326": 9, "O658": 1, "R658": 2028,
         "B685": "División de Servicios Comunales", "B690": "SI", "L702": "NO", "L703": "SI", "O703": "Alta", "S703": "Medio", "W703": "Dispersión de residuos livianos", "AF703": "Cerco vivo y malla", "L707": "SI", "O707": "Medio", "S707": "Medio", "W707": "Fisuras en la caseta", "AF707": "Estructura según norma E.030", "R712": "Administración Directa", "R714": "DONACIONES Y TRANSFERENCIAS",
         "B720": "Polvo por excavación de la trinchera", "N720": "Humedecer el material antes de excavar", "AA720": 2600, "B724": "Presencia de moscas y roedores", "N724": "Fumigación trimestral y cobertura diaria", "AA724": 3900, "Z744": 100, "Z747": 100, "Z748": 100, "Z750": 25, "Z751": 100, "Z753": 70, "Q782": 3, "Q783": 2300, "Q786": 1, "Q787": 1, "Q788": 9},
    "DAT": {"N7": 2017, "N8": 2026, "N9": 2027, "Q14": 3346, "Q15": 2510, "Q16": 860, "Q18": "0.6 %", "AQ14": 1620, "AQ16": 3.2, "AQ17": 7.5, "AQ19": 41, "Q23": 2025, "Q24": .45, "Q26": 185, "Q27": .08, "Q28": .06, "Q30": .03, "Q31": .04, "Q32": .12, "AQ24": .11, "AQ30": 26, "AQ31": "80 %", "N71": 2, "N72": 1, "J78": 900, "N78": 2, "J80": 4300, "N80": 2, "J86": 260, "N86": 1, "AJ78": 900, "AN78": 1, "J99": 2700, "N99": 1,
            "G118": "Camión Volquete", "B118": 19, "K118": 6, "AF118": 1, "AI118": 1, "AL118": 1, "AO118": 3, "Y130": .85, "AU130": .4},
    "PT": {"C11": .05, "D11": 14, "C24": .05, "D24": 12, "D37": 26, "E37": 26, "F37": 26, "C50": 1.5, "C54": "X", "B69": "Locker de 4 casilleros", "C141": "X", "C148": 4, "C154": 4, "J154": 1, "G154": 1, "H154": 4, "L154": 14, "M154": 12, "C202": 2, "C344": .62, "C345": .1, "C346": "40 %", "C353": "MANUAL", "C358": 1, "C366": 1, "C367": 1, "C368": 1, "C369": 1, "C387": 30,
           "C424": "MANUAL", "C434": 2, "C439": 1, "C440": 1, "C441": 1, "F458": 1, "F462": 2, "C479": 2.5, "D598": 1, "D599": 1, "D615": 3, "D617": 5},
    "PVO": {"J162": "9 %", "J163": "5 %", "J164": "18 %"}, "PRS": {"C260": "9 %", "C261": "5 %", "C262": "18 %"}}
OBRAS = {"PVO.2": .12, "PRS.1": .15, "PRS.2": .15}
EXP = {9: (None, "100 %", 1, 7800), 28: (1, "100 %", 2, 7000), 29: (1, "100 %", 2, 6800), 45: (1, "100 %", 2, 2400), 48: (None, 1, None, 8700), 52: (None, 1, None, 6900), 78: (1, "100 %", 6, 6900), 94: (1, "100 %", 1, 6000)}
OM = {152: 1, 154: 1, 269: 6, 274: 12, 393: 2, 397: 2, 404: 4, 405: 4, 410: 8, 419: 90, 444: 1, 445: 1, 448: 1}
SIN = {194: 64800, 198: 420, 200: 190, 207: 160, 215: 780, 229: 560, 236: 610, 261: 32400, 266: 6200, 273: 1200}
INICIO, MESES, MESES_ET, PERIODO, PERIODOS = F(2027, 3, 1), 9, 2, "Meses", 9
CONFLICTOS, CORRIGE = {}, {}
PROHIBIDOS = {"DAT!Q15": [3346]}
DOCUMENTOS = [("01_Estudio_de_Preinversion.docx", "Estudio de preinversión", [s_nombre, s_responsables, s_situacion, s_poblacion, s_existente, s_problema, s_involucrados, s_terreno, s_periodo, s_detalles, s_planteamiento, s_valorizacion, s_disposicion, s_sostenibilidad, s_riesgos, s_ejecucion, s_impactos, s_metas, s_conclusiones]),
              ("02_Presupuesto_General.pdf", "Presupuesto general", [s_equipos, s_obras, s_gestion, s_estudios]),
              ("03_Costos_Anuales.xlsx", "Costos anuales", [s_sin_proyecto, s_operacion]),
              ("04_Cronogramas.pdf", "Cronogramas de ejecución", [s_metas_fechas, s_cronogramas])]
SIN_SECCION = ("s_reposicion",)
LEEME = """Qué prueba: caso de CONTROL, no usado para afinar. Documentos largos y mezclados, presupuesto en PDF, un involucrado que se opone, naturaleza «recuperación».
Sin dato: papeleras existentes, planta de inorgánicos, reposición, convenio, programa."""
