"""Ciudad de la costa con más de 10 mil habitantes: barrido mixto, plantas semimecanizadas y relleno semimecanizado."""
import datetime

from motor_casos import *  # noqa: F403

F = datetime.date
TITULO = "Limpieza pública de Chulucanas – Morropón, Piura (costa, más de 10 mil habitantes, semimecanizado)"
SEMILLA, PRECIO, LUGAR = 57, 1.08, ("Piura", "Morropón", "Chulucanas", "Chulucanas")
MENSUAL = False
KG_DIA, KM, LITROS, HECTAREAS, REPONE = True, True, False, False, True
SITUACION = ["La ciudad genera cada día unas 24 toneladas de residuos y solo recoge las tres cuartas partes; el resto queda en la ribera del río y en terrenos baldíos.", "El botadero de Yecala recibe los residuos sin ninguna cobertura."]
INVOLUCRADOS = [("Municipalidad Provincial de Morropón Chulucanas", "Local", "Cooperante", "Cerrar la brecha del servicio de limpieza pública", "Ejecutar el proyecto y asumir su operación"),
    ("Vecinos de la zona urbana de Chulucanas", "Local", "Beneficiario", "Recibir la recolección todos los días", "Cumplir los horarios y pagar los arbitrios"),
    ("Comerciantes del mercado de abastos", "Local", "Beneficiario", "Tener un mercado sin acumulación de basura", "Entregar separados los residuos orgánicos")]
TERRENO = "El terreno de Pampa Yecala, de 12 ha, es del Gobierno Regional de Piura, que lo cedió en uso por 30 años."
RELLENO = "Se ubica en Pampa Yecala, a 11 km del centro de la ciudad."
CONCLUSION = "El proyecto es viable y debe pasar a ejecución: amplía la recolección a toda la zona urbana, trata los residuos orgánicos del mercado y reemplaza el botadero de Yecala por un relleno sanitario semimecanizado."
ACCIONES = [251, 252, 253, 254, 255, 256, 257, 260, *range(261, 271), *range(271, 277), 278, 280, 282, 283, 284, 285, 288, 289, 291]
DETALLES = {372: "papeleras y contenedores soterrados", 373: "mediana", 374: "kit de barrido MIXTO", 379: "8 y 12 m3 sin alza", 382: "Trimóvil", 383: "planta SEMIMECANIZADA", 387: "Minicargador - SEMI", 388: "SEMICANIZADO dentro", 390: "SEMIMECANIZADO (> 4", 392: "SEMIMECANIZADO", 393: "SEMIMECANIZADO", 394: "- SEMIMECANIZADO", 395: "SEMICANIZADO (> 20", 398: "SEMIMECANIZADO (> 6", 409: "camioneta",
            415: "Producción de cuñas radiales y videos cortos", 419: "Concurso anual de barrios limpios"}
OMITE = set()
DATOS = {
    "": {"B17": "MEJORAMIENTO", "AC29": "NO", "AC34": "SI", "AC36": "C-2026-014", "S40": "Gobierno Local", "S41": "Municipalidad Provincial de Morropón Chulucanas", "S42": "Oficina de Formulación de Proyectos", "S43": "Econ. Maribel Yarlequé Sandoval", "S44": "Ing. Wilmer Castillo Ruesta", "S56": "Gobierno Local", "S57": "Municipalidad Provincial de Morropón Chulucanas", "S58": "Subgerencia de Obras Públicas", "S59": "Ing. Fanny Abad Carhuapoma",
         "Q70": 593420, "AA70": 9436180, "AN70": 92, "O71": "COSTA", "AE115": 5.8, "P124": 588930, "W124": 9441270, "AE124": 46200, "AE128": 17.9, "AE130": 6, "AE131": 58, "AE132": 1840000, "AE133": 1561350, "AE135": 8, "AE136": "47.5 %", "B190": "X", "B191": "X", "B192": "X", "B193": "X", "U190": "X", "U191": "X", "U298": "X",
         **{f"Y{f}": "X" for f in (305, 306, 307, 308, 309, 313, 314, 316, 317, 319, 320)}, "H326": 15, "O658": 4, "R658": 2028, "T651": 38000, "AF651": 41500, "AR651": 44000, "B685": "Gerencia de Servicios Públicos y Gestión Ambiental", "B690": "PARCIALMENTE", "S693": "Acuerdo de Concejo N° 048-2026", "X693": "Concejo Provincial de Morropón Chulucanas", "AG693": "Cubrir con recursos propios la parte que no paguen los arbitrios",
         "L702": "SI", "O702": "Medio", "S702": "Alta", "W702": "Corte del acceso y arrastre de residuos en El Niño", "AF702": "Dique perimetral y canal de coronación", "L703": "NO", "L704": "SI", "O704": "Medio", "S704": "Alta", "W704": "Rebose de la poza de lixiviados", "AF704": "Poza con borde libre de un metro", "L705": "NO", "L706": "NO", "L707": "SI", "O707": "Bajo", "S707": "Alta", "W707": "Falla del talud de la plataforma", "AF707": "Taludes 3H:1V",
         "R712": "Administración Indirecta - Obras por Impuestos", "R714": "RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO", "B720": "Retiro de la cobertura de algarrobo", "N720": "Reposición de tres árboles por cada uno retirado", "AA720": 18600, "B721": "Polvo en el camino de acceso", "N721": "Riego con cisterna dos veces al día", "AA721": 12400, "B722": "Residuos de construcción", "N722": "Traslado a la escombrera autorizada", "AA722": 9100, "B724": "Olores de la planta de compostaje", "N724": "Volteo programado y cerco vivo", "AA724": 8300,
         "Z744": 100, "Z747": 90, "Z748": 95, "Z749": 100, "Z750": 35, "Z751": 100, "Z752": 90, "Z753": 65, "Q781": 60, "Q782": 9, "Q783": 18500, "Q785": 1, "Q786": 1, "Q787": 2, "Q788": 12},
    "DAT": {"N7": 2017, "N8": 2026, "N9": 2027, "Q14": 82521, "Q15": 28640, "Q16": 7310, "Q18": "1.35 %", "AQ14": 2100, "AQ16": 7.2, "AQ17": 18.5, "AQ18": 8.4, "AQ19": 74, "Q23": 2025, "Q24": .58, "Q26": 214, "Q27": 1.62, "Q28": .94, "Q29": .21, "Q30": .38, "Q31": .66, "Q32": 2.85, "AQ24": 2.1, "AQ30": 260, "AQ31": "75 %", "AQ32": "80 %",
            "H40": .05, "L40": 45, "H41": .08, "L41": 20, "AF40": 1.1, "AJ40": 8, "H56": .05, "L56": 18, "N71": 26, "N72": 18, "N73": 0, "J78": 9800, "N78": 2, "J79": 7400, "N79": 2, "J80": 21600, "N80": 2, "J81": 2300, "N81": 1, "J86": 1240, "N86": 1, "J87": 1760, "N87": 1, "J90": 850, "N90": 1, "AJ78": 7200, "AN78": 2, "AJ79": 6100, "AN79": 2, "AJ80": 5400, "AN80": 1, "J98": 3900, "N98": 2, "J99": 14700, "N99": 1,
            "G118": "Camión Compactador", "B118": 9, "K118": 8, "AF118": 2, "AI118": 2, "AL118": 1, "AO118": 6, "G119": "Camión Volquete", "B119": 17, "K119": 10, "AF119": 1, "AI119": 1, "AL119": 1, "AO119": 6, "Y130": 14.2, "AU130": 6.9, "B134": .4, "V134": .7, "R184": 1, "V184": 11, "AA184": "NO", "AF184": "Malo", "AL184": "Motor fundido desde 2024", "R185": 3, "V185": 4, "AA185": "SI", "AF185": "Bueno"},
    "PT": {"C11": .05, "D11": 120, "C24": .05, "D24": 64, "C37": 184, "D37": 184, "E37": 184, "F37": 184, "C38": 4, "D38": 0, "E38": 4, "F38": 4, "C50": 1.8, "C55": "X", "B111": "Locker de 9 casilleros", "C111": 4, "B112": "Barredora mecánica mediana", "C112": 1, "C142": "X", "C250": 6, "C259": 8, "J259": 2, "G259": 1, "H259": 2, "L259": 42, "M259": 44, "C263": 12, "J263": 3, "G263": 1, "H263": 2, "L263": 48, "M263": 44,
           "C272": 6.2, "C273": "70 %", "C274": 3, "C283": 1.2, "J283": 5, "G283": 1, "H283": 2, "L283": 16, "M283": 22, "C296": 3, "C344": 7.4, "C345": 2.6, "C346": "45 %", "C353": "SEMIMECANIZADO", "C358": 6, "C366": 1, "C367": 1, "C368": 1, "C369": 1, "C377": 1, "C387": 100, "J344": 5.1, "J345": 2.2, "J346": "55 %", "J353": "SEMIMECANIZADO", "J358": 8, "J377": 1, "J378": 1, "J379": 1, "J380": 1, "J392": 1, "J398": 20,
           "C424": "SEMIMECANIZADO", "C487": 5, "C492": 1, "C493": 1, "C494": 1, "C495": 1, "C499": 1, "F511": 2, "F512": 1, "F513": 1, "F514": 1, "F515": 8, "F516": 1, "C533": 5, "D599": 1, "D600": 1, "D602": 1, "D603": 1, "D605": 2, "D606": 1, "D607": 1, "D608": 2, "D609": 1, "D617": 6, "D618": 4, "D621": 1},
    "PVO": {"J162": "11 %", "J163": "7 %", "J164": "18 %"}, "PVI": {"C164": "11 %", "C165": "7 %", "C166": "18 %"}, "PRS": {"C260": "11 %", "C261": "7 %", "C262": "18 %"},
    "RE": {"D96": 5600, "E96": 58, "G130": 284000, "J130": 291500, "L130": 299000}}
OBRAS = {"PVO.2": .3, "PVI.1": .2, "PRS.1": .3, "PRS.2": .3}
EXP = {9: (None, "100 %", 3, 16500), 10: (None, "100 %", 1, 4300), 14: (None, "100 %", 2, 6800), 16: (None, "100 %", 1, 2900), 19: (1, "100 %", 4, 3500), 28: (1, "100 %", 4, 9500), 29: (1, "100 %", 4, 9000), 33: (1, "50 %", 2, 8800), 37: (1, "50 %", 2, 7000), 41: (1, "100 %", 3, 8200), 45: (3, "100 %", 4, 2900), 48: (None, 2, None, 13400), 49: (None, 3, None, 4100), 51: (None, 1, None, 22300), 52: (None, 1, None, 12700),
       63: (1, "50 %", 4, 9500), 65: (1, "25 %", 4, 9000), 77: (1, "100 %", 11, 9800), 78: (1, "100 %", 11, 9200), 81: (1, "50 %", 6, 6000), 84: (2, "100 %", 11, 3100), 93: (1, "100 %", 1, 9000), 94: (1, "100 %", 1, 8500)}
OM = {86: 1, 95: 1, 216: 2, 218: 2, 220: 5, 269: 12, 270: 2, 274: 12, 275: 12, 277: 12, 278: 6, 287: 1, 289: 1, 296: (1450, 1500, 1560, 1560), 303: 2, 315: 8, 317: 16, 319: 2, 329: 16, 330: 16, 335: 48, 336: 32, 341: 12, 343: (3, 3.2, 3.4, 3.4), 347: 12, 348: 12, 364: 1, 371: 820, 380: 2, 393: 5, 394: 1, 397: 5, 398: 3, 404: 10, 405: 10, 410: 30, 412: 40, 419: 420, 420: (5200, 5500, 5800, 5800), 422: 12, 444: 4, 445: 4, 446: 2, 448: 4, 449: 12, 450: 1, 459: 24, 471: 1, 472: 2, 474: 640, 476: 1, 477: 1}
SIN = {194: 842000, 195: 54000, 197: 1650, 198: 8900, 200: 2700, 213: 6900, 215: 21400, 218: 6300, 223: 17400, 224: 26800, 229: 10400, 230: 9300, 235: 3600, 236: 13700, 247: 4800, 250: 12600, 252: 7800, 261: 402000, 266: 88500, 273: 14400, 274: 6200}
INICIO, MESES, MESES_ET, PERIODO, PERIODOS = F(2027, 1, 1), 15, 4, "Trimestres", 5
CONFLICTOS = {"DAT!AQ16": [7.2, 6.5]}
CORRIGE = {}
PROHIBIDOS = {"DAT!Q15": [82521], "AE115": [23.7], "S42": ["Subgerencia de Obras Públicas"]}
DOCUMENTOS = [("01_Ficha_Resumen.pdf", "Resumen del proyecto", [s_nombre, s_responsables, s_periodo, s_ejecucion, s_conclusiones]),
              ("02_Diagnostico_del_Servicio.docx", "Diagnóstico del servicio de limpieza pública", [s_situacion, s_poblacion, s_existente, s_problema, s_involucrados]),
              ("03_Ingenieria_del_Proyecto.docx", "Ingeniería del proyecto", [s_terreno, s_planteamiento, s_valorizacion, s_disposicion, s_detalles, s_metas]),
              ("04_Costos_de_Inversion.xlsx", "Costos de inversión", [s_equipos, s_obras, s_gestion, s_estudios]),
              ("05_Costos_del_Servicio_Actual_scan.pdf", "Costos del servicio actual", [s_sin_proyecto]),
              ("06_OyM_con_Proyecto.xlsx", "Operación y mantenimiento con proyecto", [s_operacion, s_reposicion]),
              ("07_Programacion.xlsx", "Programación de la ejecución", [s_metas_fechas, s_cronogramas]),
              ("08_Gestion_Ambiental_y_Riesgos.pdf", "Riesgos, impacto ambiental y sostenibilidad", [s_riesgos, s_impactos, s_sostenibilidad]),
              ("09_Ordenanza_de_Arbitrios.txt", "Resumen de la ordenanza de arbitrios 2026", ["La tarifa promedio mensual de limpieza pública que paga cada vivienda de Chulucanas es de S/ 6,50."])]
LEEME = """Qué prueba: ciudad grande con barrido mixto, plantas y relleno semimecanizados; generación en kg/día y vías en km (la ficha pide t/día y m), costo sin proyecto en un escaneo, conflicto en la tarifa (7,20 y 6,50), conglomerado, tres líneas «Otros».
Sin dato: autor externo, convenio, fecha de registro."""
