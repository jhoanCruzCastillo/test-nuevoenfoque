"""Ciudad de la selva: solo recolección, gestión municipal y educación; sin obras ni plantas."""
import datetime

from motor_casos import *  # noqa: F403

F = datetime.date
TITULO = "Recolección de residuos de Nauta – Loreto (selva, sin obras)"
SEMILLA, PRECIO, LUGAR = 83, 1.15, ("Loreto", "Loreto", "Nauta", "Nauta")
MENSUAL = True
KG_DIA, KM, LITROS, HECTAREAS, REPONE = False, False, True, False, True
SITUACION = ["Nauta ya tiene relleno sanitario en funcionamiento, pero sus dos vehículos no alcanzan: la recolección llega al 58 % de las viviendas.", "En los barrios altos la gente quema o entierra la basura."]
INVOLUCRADOS = [("Municipalidad Provincial de Loreto - Nauta", "Local", "Cooperante", "Ampliar la cobertura de recolección", "Operar y mantener los vehículos"), ("Población de Nauta", "Local", "Beneficiario", "Que el camión pase por todos los barrios", "Sacar la basura en el horario fijado")]
TERRENO, RELLENO = "", ""
CONCLUSION = "Se concluye que renovar la flota de recolección y fortalecer la gestión es la alternativa más conveniente para que todos los barrios de Nauta tengan el servicio."
ACCIONES = [255, 256, 257, 258, 278, 282, 284, 287, 289]
DETALLES = {379: "6 y 8 m3 sin alza", 380: "Trimóvil y triciclo"}
OMITE = {402, 408, 413}
DATOS = {
    "": {"B17": "AMPLIACIÓN", "AU6": F(2026, 10, 5), "S40": "Gobierno Regional", "S41": "Gobierno Regional de Loreto", "S42": "Unidad Formuladora de la Gerencia Subregional de Loreto Nauta", "S43": "Ing. Reategui Pinedo Marlon", "S44": "Biol. Silvia Tananta Ahuanari", "S56": "Gobierno Regional", "S57": "Gobierno Regional de Loreto", "S58": "Gerencia Subregional de Loreto Nauta", "S59": "Ing. Kiara Panduro Vela",
         "V51": "021-2026-GRL", "AN51": 2, "AP51": 3, "AR51": 2026, "AN53": 31, "AP53": 12, "AR53": 2028, "Q70": 662310, "AA70": 9502640, "AN70": 111, "O71": "SELVA", "AE115": 2.6, "AE128": 6.4, "AE130": 3, "AE131": 19, "AE132": 131000, "AE133": 122960, "AE136": "72 %", "B191": "X", "B192": "X", "U191": "X",
         "Y306": "X", "H326": 8, "O658": 10, "R658": 2027, "B685": "Subgerencia de Limpieza Pública y Ornato", "B690": "NO", "S693": "Convenio de transferencia de vehículos", "X693": "Municipalidad Provincial de Loreto - Nauta", "AG693": "Recibir los vehículos y pagar su operación",
         "L702": "SI", "O702": "Alta", "S702": "Medio", "W702": "Calles bajas sin acceso para el camión en creciente", "AF702": "Ruta alterna con trimóviles", "L704": "SI", "O704": "Alta", "S704": "Alta", "W704": "Demoras en la ruta", "AF704": "Llantas para lodo y horario flexible",
         "R712": "Administración Directa", "R714": "RECURSOS ORDINARIOS", "B724": "Emisión de gases de los vehículos", "N724": "Mantenimiento preventivo mensual", "AA724": 5400, "Z744": 100, "Z748": 95, "Z753": 50, "Q783": 4100, "Q786": 1, "Q788": 1},
    "DAT": {"N7": 2017, "N8": 2026, "N9": 2027, "Q14": 30086, "Q15": 14950, "Q16": 3020, "Q18": "1.9 %", "AQ14": 1280, "AQ16": 3, "Q23": 2024, "Q24": .55, "Q26": 230, "Q27": .74, "Q28": .4, "Q30": .22, "Q32": 1.1, "G118": "Camión Compactador", "B118": 12, "K118": 6, "AF118": 1, "AI118": 2, "AL118": 1, "AO118": 5, "G119": "Trimóvil", "B119": 7, "K119": 1, "AF119": 1, "AI119": 3, "AL119": 1, "AO119": 5, "Y130": 6.8, "AU130": 3.1},
    "PT": {"C50": 1.5, "C54": "X", "C142": "X", "C250": 6, "C257": 6, "J257": 2, "G257": 1, "H257": 2, "L257": 30, "M257": 24, "C259": 8, "J259": 1, "G259": 2, "H259": 2, "L259": 34, "M259": 24, "C296": 2, "D599": 1, "D605": 1, "D608": 1, "D616": 60, "D618": 3},
    "RE": {}}
OBRAS = {}
EXP = {28: (1, "100 %", 2, 8500), 32: (1, "100 %", 1, 4500), 45: (1, "100 %", 2, 2800), 77: (1, "50 %", 5, 8500), 93: (1, "100 %", 1, 7000)}
OM = {216: 2, 218: 2}
SIN = {194: 58400, 195: 12000, 198: 600, 201: 540, 213: 980, 218: 1100, 223: 3400, 229: 1420, 236: 1460, 251: 460, 261: 31800, 266: 7600, 273: 1900, 274: 1300}
INICIO, MESES, MESES_ET, PERIODO, PERIODOS = F(2027, 2, 1), 8, 2, "Meses", 8
CONFLICTOS, CORRIGE = {}, {}
PROHIBIDOS = {"DAT!Q15": [30086], "PT!C424": ["MANUAL"]}
DOCUMENTOS = [("01_Informe_Tecnico.pdf", "Informe técnico de la inversión", [s_nombre, s_responsables, s_situacion, s_poblacion, s_existente, s_problema, s_involucrados, s_terreno, s_periodo]),
              ("02_Propuesta_Tecnica.docx", "Propuesta técnica", [s_planteamiento, s_detalles, s_metas, s_riesgos, s_impactos, s_sostenibilidad, s_ejecucion, s_conclusiones]),
              ("03_Costos.xlsx", "Costos del proyecto", [s_sin_proyecto, s_equipos, s_gestion, s_estudios, s_operacion, s_reposicion]),
              ("04_Cronograma.xlsx", "Cronograma", [s_metas_fechas, s_cronogramas])]
SIN_SECCION = ("s_valorizacion", "s_disposicion", "s_obras")
LEEME = """Qué prueba: proyecto chico y sin obras (recolección, gestión y educación), formulado por un gobierno regional con convenio; el relleno ya existe y no debe llenarse como nuevo.
Sin dato: almacenamiento, barrido existente, valorización, relleno, obras."""
