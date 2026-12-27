"""Ciudad pequeña de la sierra (menos de 10 mil habitantes) con todos los procesos: barrido manual, plantas manuales y relleno manual."""
import datetime

from motor_casos import *  # noqa: F403

F = datetime.date
TITULO = "Limpieza pública de Coracora – Parinacochas, Ayacucho (sierra, menos de 10 mil habitantes)"
SEMILLA, PRECIO, LUGAR = 31, 1.0, ("Ayacucho", "Parinacochas", "Coracora", "Coracora")
MENSUAL = False
KG_DIA, KM, LITROS, HECTAREAS, REPONE = False, False, True, True, True
SITUACION = ["El servicio cubre el 62 % de la ciudad. Los residuos se arrojan a un botadero a cielo abierto a 4 km de la plaza y se queman dos veces por semana.", "El camión actual tiene 14 años y se malogra con frecuencia; los días que no sale, las familias dejan sus bolsas en siete puntos críticos."]
INVOLUCRADOS = [("Municipalidad Provincial de Parinacochas", "Local", "Cooperante", "Contar con un servicio eficiente y ordenado", "Financiar la operación y el mantenimiento del servicio"),
    ("Población urbana de Coracora", "Local", "Beneficiario", "Vivir en una ciudad limpia y sin quema de basura", "Pagar los arbitrios y separar los residuos en casa"),
    ("Dirección Regional de Salud de Ayacucho", "Regional", "Cooperante", "Reducir las enfermedades por acumulación de residuos", "Emitir la opinión técnica y vigilar el relleno"),
    ("Recicladores informales", "Local", "Perjudicado", "Mantener su fuente de ingresos", "Formalizarse como asociación e integrarse al servicio")]
TERRENO = "El predio Huayllapampa, de 6 ha, está inscrito en Registros Públicos a nombre de la municipalidad provincial."
RELLENO = "Está en el sector Huayllapampa, a 9 km de la ciudad, y sus vecinos más próximos están a 1,4 km."
CONCLUSION = "Se recomienda aprobar el proyecto porque mejora los siete procesos del servicio de limpieza pública de Coracora, elimina el botadero de Pampahuasi y su operación la pueden pagar los arbitrios y los recursos municipales."
ACCIONES = [251, 252, 253, 254, 255, 256, 257, 259, *range(261, 265), *range(266, 270), *range(271, 280), 280, 282, 285, 287, 289, 290]
DETALLES = {372: "papeleras y contenedores superficiales", 373: "BARRIDO MANUAL", 374: "kit de barrido MANUAL", 383: "planta MANUAL", 388: "MANUAL dentro", 390: "MANUAL (> 2 - 4", 393: "sanitario MANUAL", 394: "(> 2 - 6", 395: "eléctrico - MANUAL", 398: "MANUAL (> 2 - 6"}
OMITE = {405, 408}
PLANTAS = {"C353": "MANUAL", "C358": 3, "C366": 1, "C367": 1, "C368": 1, "C369": 1, "C387": 60, "J353": "MANUAL", "J363": "> 2 - 4 t/día", "J358": 3, "J366": 1, "J367": 1, "J368": 1, "J369": 1, "J370": 1, "J398": 12}
DATOS = {
    "": {"B17": "MEJORAMIENTO Y AMPLIACIÓN", "AU6": F(2026, 9, 14), "AC29": "NO", "AC34": "NO", "S40": "Gobierno Local", "S41": "Municipalidad Provincial de Parinacochas", "S42": "Unidad Formuladora de la Gerencia de Desarrollo Territorial", "S43": "Ing. Rómulo Huaytalla Pariona", "S44": "Ing. Yesenia Quispe Llamocca",
         "S47": "Consultora Ambiental Sara Sara S.R.L.", "S48": 34500, "S56": "Gobierno Local", "S57": "Municipalidad Provincial de Parinacochas", "S58": "Gerencia de Infraestructura", "S59": "Ing. Edilberto Ccencho Rojas", "Q70": 640512, "AA70": 8339874, "AN70": 3190, "O71": "SIERRA",
         "AE115": 1.4, "P124": 638210, "W124": 8341150, "AE124": 18500, "P125": 641020, "W125": 8338460, "AE125": 4200, "AE128": 3.1, "AE130": 2, "AE131": 11, "AE132": 268000, "AE133": 244400, "AE135": 3, "AE136": "64 %", "B190": "X", "B191": "X", "B193": "X", "U190": "X", "U191": "X",
         "U299": "X", **{f"Y{f}": "X" for f in (305, 306, 307, 308, 309, 313, 315, 316, 318, 320)}, "H326": 12, "O658": 1, "R658": 2028, "Q651": 0, "W651": 0, "AC651": 18500, "AO651": 21200,
         "B685": "Subgerencia de Gestión Ambiental y Limpieza Pública", "B690": "SI", "S693": "Acta de compromiso de operación y mantenimiento", "X693": "Municipalidad Provincial de Parinacochas", "AG693": "Asignar cada año el presupuesto de operación y mantenimiento", "S694": "Convenio de segregación", "X694": "Asociación de Recicladores Apu Sara Sara", "AG694": "Recoger y vender los residuos aprovechables",
         "L702": "NO", "L703": "SI", "O703": "Medio", "S703": "Bajo", "W703": "Vuelo de bolsas y papeles en la plataforma", "AF703": "Malla perimétrica y cobertura diaria", "L704": "SI", "O704": "Alta", "S704": "Medio", "W704": "Aumento de lixiviados y daño del acceso", "AF704": "Drenaje pluvial perimetral", "L705": "NO", "L706": "SI", "O706": "Alta", "S706": "Medio", "W706": "Retraso del compostaje", "AF706": "Techado del patio de compostaje", "L707": "SI", "O707": "Bajo", "S707": "Medio", "W707": "Agrietamiento de losas y muros", "AF707": "Diseño sismorresistente según norma E.030",
         "R712": "Administración Indirecta - Por Contrata", "R714": "RECURSOS DETERMINADOS", "B720": "Generación de polvo por el movimiento de tierras", "N720": "Riego de los frentes de trabajo", "AA720": 6500, "B721": "Ruido de la maquinaria", "N721": "Mantenimiento de equipos y horario diurno", "AA721": 3200, "B724": "Generación de lixiviados", "N724": "Impermeabilización, captación y recirculación", "AA724": 14800, "B725": "Emisión de gases del relleno", "N725": "Chimeneas de ventilación", "AA725": 7400,
         "Z744": 100, "Z747": 95, "Z748": 100, "Z749": 100, "Z750": 40, "Z751": 100, "Z752": 100, "Z753": 80, "Q781": 24, "Q782": 6, "Q783": 6200, "Q785": 1, "Q786": 1, "Q787": 1, "Q788": 1},
    "DAT": {"N7": 2017, "N8": 2026, "N9": 2027, "Q14": 15378, "Q15": 7820, "Q16": 2140, "Q18": "1.1 %", "AQ14": 1450, "AQ16": 4.5, "AQ17": 9.8, "AQ18": 4.2, "AQ19": 38, "Q23": 2025, "Q24": 0.52, "Q26": 198, "Q27": .31, "Q28": .22, "Q29": .06, "Q30": .09, "Q31": .14, "Q32": .48, "AQ24": .42, "AQ30": 74, "AQ31": "80 %", "AQ32": "85 %",
            "H40": .05, "L40": 12, "H56": .05, "L56": 6, "AF40": .77, "AJ40": 3, "N71": 5, "N72": 3, "N73": 0, "J78": 3200, "N78": 2, "J79": 2850, "N79": 2, "J80": 6400, "N80": 2, "J86": 620, "N86": 1, "J87": 480, "N87": 1, "AJ78": 1800, "AN78": 2, "AJ79": 1500, "AN79": 2, "AJ86": 620, "AN86": 1, "J99": 5200, "N99": 2, "J107": 310, "N107": 1,
            "G118": "Camión Baranda", "B118": 14, "K118": 4, "AF118": 1, "AI118": 1, "AL118": 1, "AO118": 4, "G119": "Trimóvil", "B119": 6, "K119": 1.2, "AF119": 1, "AI119": 2, "AL119": 1, "AO119": 5, "Y130": 2.9, "AU130": 1.5, "B134": 0, "V134": .1, "R185": 1, "V185": 5, "AA185": "SI", "AF185": "Regular", "AL185": "Solo para registro de arbitrios"},
    "PT": {"C11": .05, "D11": 38, "C24": .05, "D24": 18, "C15": 1.1, "D15": 6, "D37": 56, "E37": 56, "F37": 56, "D39": 6, "E39": 6, "F39": 6, "C50": 1.6, "C54": "X", "B69": "Locker de 12 casilleros", "C141": "X", "C148": 6, "C156": 6, "J156": 2, "G156": 1, "H156": 3, "L156": 26, "M156": 18, "C177": 1.1, "C178": "75 %", "C179": 3, "B184": "Camión Baranda", "C184": 4, "J184": 1, "G184": 1, "H184": 1, "L184": 18, "M184": 18, "C202": 2,
           "C344": 2.1, "C345": .45, "C346": "50 %", "J344": .9, "J345": .35, "J346": "60 %", **PLANTAS, "C424": "MANUAL", "C434": 3, "C439": 1, "C440": 1, "C441": 1, "C445": 1, "F458": 1, "F459": 1, "F460": 1, "F461": 1, "F462": 4, "F463": 1, "C479": 3,
           "D597": 1, "D598": 1, "D599": 1, "D600": 1, "D601": 2, "D602": 1, "D605": 1, "D609": 1, "D615": 4, "D616": 40, "D618": 2, "D620": 1},
    "PVO": {"J162": "10 %", "J163": "8 %", "J164": "18 %"}, "PVI": {"C164": "10 %", "C165": "8 %", "C166": "18 %"}, "PRS": {"C260": "12 %", "C261": "8 %", "C262": "18 %"},
    "RE": {"D96": 1200, "E96": 42, "H130": 96500, "K130": 98800}}
OBRAS = {"PVO.2": .22, "PVI.1": .16, "PRS.1": .25, "PRS.2": .25}
EXP = {9: (None, "100 %", 2, 9500), 12: (None, "100 %", 1, 3800), 14: (None, "100 %", 2, 4200), 28: (1, "100 %", 3, 7500), 29: (1, "100 %", 3, 7000), 41: (1, "50 %", 3, 6500), 45: (2, "100 %", 3, 2500), 48: (None, 1, None, 11800), 51: (None, 1, None, 14500), 52: (None, 1, None, 9600), 63: (1, "50 %", 2, 7500),
       77: (1, "100 %", 8, 7500), 78: (1, "100 %", 8, 7000), 84: (1, "100 %", 8, 2600), 93: (1, "100 %", 1, 6500), 98: (1, "100 %", 1, 2400)}
OM = {152: 1, 153: 1, 154: 1, 155: 1, 269: 12, 270: 1, 274: 12, 275: 12, 315: 3, 317: 6, 318: 12, 329: 6, 330: 6, 335: 12, 336: 12, 341: 12, 347: 12, 348: 12, 378: 1, 380: 1, 393: 3, 396: 2, 397: 3, 398: 1, 404: 6, 405: 6, 410: 12, 411: 6, 415: 12, 419: 240, 420: (900, 930, 960, 960), 444: 2, 445: 2, 446: 1, 448: 2, 471: 1, 474: 180}
SIN = {194: 138600, 195: 26400, 197: 320, 198: 1450, 200: 540, 201: 410, 204: 380, 207: 460, 213: 1320, 215: 2650, 218: 1080, 219: 960, 223: 2900, 225: 690, 229: 1740, 230: 1560, 236: 1880, 235: 520, 242: 840, 244: 650, 251: 380, 252: 1240, 261: 38600, 266: 14300, 273: 2880, 274: 1650}
INICIO, MESES, MESES_ET, PERIODO, PERIODOS = F(2027, 1, 1), 12, 3, "Bimestres", 6
CONFLICTOS = {"AE131": [11, 14]}
CORRIGE = {"AE136": "61 %"}
PROHIBIDOS = {"AE136": ["64 %"], "DAT!Q14": [7820], "DAT!Q15": [15378]}
DOCUMENTOS = [("01_Perfil_Parte_1_Diagnostico.docx", "Estudio de preinversión: identificación y diagnóstico", [s_nombre, s_responsables, s_situacion, s_poblacion, s_existente, s_problema, s_involucrados]),
              ("02_Perfil_Parte_2_Formulacion.pdf", "Estudio de preinversión: formulación", [s_terreno, s_periodo, s_detalles, s_planteamiento, s_valorizacion, s_disposicion, s_metas]),
              ("03_Presupuesto_de_Obras.xlsx", "Presupuesto de obras", [s_obras]),
              ("04_Equipamiento_y_Consultorias.xlsx", "Presupuesto de equipamiento, consultorías y estudios", [s_equipos, s_gestion, s_estudios]),
              ("05_Operacion_y_Mantenimiento.xlsx", "Costos de operación y mantenimiento y reposición", [s_sin_proyecto, s_operacion, s_reposicion]),
              ("06_Cronogramas.xlsx", "Cronogramas", [s_metas_fechas, s_cronogramas]),
              ("07_Sostenibilidad_y_Riesgos.pptx", "Sostenibilidad, riesgos e impacto ambiental", [s_sostenibilidad, s_riesgos, s_ejecucion, s_impactos, s_conclusiones]),
              ("08_Fe_de_Erratas_scan.pdf", "Fe de erratas del estudio de preinversión", ["FE DE ERRATAS N° 01-2026. En el cuadro de indicadores del servicio actual del diagnóstico, donde dice: «Morosidad en el pago de arbitrios: 64 %», debe decir: «Morosidad en el pago de arbitrios: 61 %».", "Lo demás queda igual."]),
              ("09_Informe_de_Personal.txt", "Informe de la Oficina de Personal", ["A la fecha del informe, el servicio de limpieza pública de Coracora trabaja con 14 operarios entre barrido y recolección."])]
LEEME = """Qué prueba: todos los procesos del servicio con plantas y relleno manuales, documentos por tema, fe de erratas escaneada (morosidad 61 %), conflicto en el número de operarios (11 y 14), áreas en hectáreas (la ficha las pide en m2) y recipientes en litros (la ficha los pide en m3).
Sin dato: convenio de formulación, terreno privado, barredora mecánica, planta fuera del relleno."""
