"""Caso 2: CSMC Bella Esmeralda (sierra, Huanta – Ayacucho), mejoramiento y ampliación en 27 meses (trimestres), terreno nuevo. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "CSMC Bella Esmeralda – Huanta (sierra)"
PROYECTO = "Mejoramiento y ampliación de los servicios de salud del Centro de Salud Mental Comunitario Bella Esmeralda, distrito de Huanta, provincia de Huanta, departamento de Ayacucho"
NATURALEZA, ESPACIO = "MEJORAMIENTO Y AMPLIACIÓN", "PROVINCIAL"
_S = "GOBIERNOS REGIONALES"
OPMI = (_S, "Gobierno Regional de Ayacucho", "Oficina Regional de Programación Multianual", "Econ. Percy Huamaní Curo")
UF = (_S, "Gobierno Regional de Ayacucho", "Unidad Formuladora de la Sede Central", "Ing. Yudith Cárdenas Rimachi", "Arq. Wilber Ñaupa Tineo")
UEI = ("GOBIERNOS LOCALES", "Municipalidad Provincial de Huanta", "Gerencia de Infraestructura", "Ing. Rubén Oré Lapa")
PREVIO = (2, 5, 8, 0, 0)
_D, _L = ("Huanta", "Huanta", "Ayacucho"), ("Luricocha", "Huanta", "Ayacucho")
RIS = ("Estructurada", "RIS Huanta", "", "el Oficio 077-2025-GRA/DIRESA", "Hospital de Apoyo de Huanta", _D, "sectores 1 al 5 de la zona sanitaria Huanta", [_D, _L])
CSMC = ("00026014", "CSMC Bella Esmeralda", "Barrio Hospital Baja", (-12.9372, -74.2448), None)
REFIEREN = [("00027666", "Jerusalén", "Centro poblado Jerusalén", (-12.932, -74.2554), 9640), ("00003658", "Huancayocc", "Comunidad de Huancayocc", (-12.937, -74.2288), 7215), ("00003659", "Maynay", "Centro poblado de Maynay", (-12.9552, -74.2518), 6480), ("00003660", "Quinrapa", "Quinrapa Alta", (-12.9419, -74.2688), 4105)]
DESTINOS = [("00003655", "Hospital de Apoyo de Huanta")]
REGION, ZONA, TASA, POBLACION_EN_FILAS = "SIERRA", "URBANA", .0074, True
ANIOS = ["Año -5", "Año -4", "Año -3", "Año -2", "Año -1"]
PRODUCCION = {75: (3310, 4025, 4870, 5516, 6048), 76: (380, 455, 590, 672, 748), 77: (96, 118, 144, 171, 189), 79: (2105, 2480, 2966, 3310, 3584), 90: (402, 517, 633, 708, 795)}
MEDICOS = [(702, 811, 954, 1072, 1183), (0, 206, 318, 402, 466)]
ESTADO = {0: [(5, 0, 2, 3, "Cinco ambientes de adobe reforzado con grietas en los muros"), (28, 6, 10, 12, "Doce equipos ya no funcionan y no tienen repuestos"), (7, "Un psiquiatra viene dos veces por semana")], 1: [None, (4, 0, 1, 3, "Se usan mesas prestadas por la municipalidad"), (1, "Una psicóloga conduce los talleres")],
          6: [(1, 0, 1, 0, "Se comparte la oficina de la jefatura"), None, (2, "Dos técnicos hacen las visitas domiciliarias")]}
OFERTA = {122: (.2, 2, 1, 2, 1, 2, 499), 123: (.2, 2, 1, 2, 1, 2, 499), 126: (1, 3, 1, 3, 1, 3, 3744), 130: (2, 1.5, 1, 1.5, 1, 1.5, 3744), 132: (1, 2, 1, 2, 0, 2, 0), 142: (2, 1, 1, 1, 1, 1, 2496)}
LIMITANTE = "la infraestructura"
AMBIENTE = {9: "Consultorio de psiquiatría de adultos y adultos mayores", 16: "Consultorio de psicología de adultos y adultos mayores", 28: "Ambiente de salud familiar y comunitaria"}
AMBIENTES = {8: ("Funcional", "Consultorio de adultos", 1, 10.2), 9: ("Exclusivo", None, 1, 11.8), 12: ("Exclusivo", None, 1, 11), 16: ("Exclusivo", None, 1, 12.1), 18: ("Exclusivo", None, 1, 9.6), 22: ("NA", None, 0, 0), 28: ("Funcional", "Jefatura", 1, 14.5)}
SEGURIDAD_CON_X = True
SEGURIDAD = {"Consultorios de consulta externa": (0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1), "Salas de consulta externa (acogida, seguimiento, evaluación)": (0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 1), "Salud familiar y comunitaria": (0, 1, 0, 0, 0, 2, 1, 1, 0, 0, 1)}
INVOLUCRADOS = [("DIRESA Ayacucho", "Cooperante", "Brecha de atención en víctimas de violencia", "Cumplir el plan de reforma de salud mental", "Emitir la opinión favorable al programa médico funcional"), ("Municipalidad Provincial de Huanta", "Cooperante", "El local actual es alquilado", "Mejorar los servicios de la ciudad", "Transferir el terreno y ejecutar la obra"),
                ("Comunidad de Huancayocc", "Beneficiario", "No hay intérprete de quechua en la consulta", "Ser atendidos en su lengua", "Difundir los servicios en asamblea")]
PROBLEMA = "Pobladores del ámbito del CSMC Bella Esmeralda acceden a limitados servicios de salud mental."
OBJETIVO = "Pobladores del ámbito del CSMC Bella Esmeralda acceden a adecuados servicios de salud mental."
INDICADOR = ("Población atendida", 1290, 2475, "Boletín anual de la Red de Salud Huanta")
_M, _K, _I = "Mutuamente excluyente", "Complementaria", "Independiente"
ACCIONES = [([(5, _M), (0, _K)], [(0, _K), (1, _K), (3, _I), (4, _K), (5, _K), (6, _K), (7, _I)]), ([(5, _M), (0, _K)], [(0, _K), (1, _K), (3, _I), (4, _K), (5, _K), (6, _K), (7, _I)])]
DESCRIPCION = ["Construcción de tres bloques de un piso en albañilería confinada sobre el terreno transferido por la municipalidad.", "Construcción de un solo bloque de dos pisos con estructura metálica y muros de drywall estructural."]
HORIZONTE = {219: (2, 2), 220: (6, 5), 221: (2, 2), 224: (3, 3), 225: (12, 13), 226: (2, 2), 228: (10, 10)}
PMF = {346: 1, 348: 1, 352: 1, 354: 2, 358: 1, 377: 1, 378: 2, 380: 1, 381: 1, 382: 1, 384: 1, 385: 1, 390: 1, 394: 1, 395: 1, 397: 1, 404: 1, 408: 1}
TECNICA = [{"terreno": "Terreno Nuevo 1", "descripcion": "Lote municipal en ladera suave, con pendiente de 7 % y suelo de grava arcillosa firme.", "sistema": "CONVENCIONAL", "tecnologia": "Muros de albañilería confinada, cobertura de teja andina y pararrayos."},
           {"terreno": "Terreno Nuevo 1", "descripcion": "Lote municipal con dos plataformas unidas por una rampa.", "sistema": "NO CONVENCIONAL", "tecnologia": "Estructura metálica con cerramiento de placas de fibrocemento y aislamiento térmico."}]
IMPACTO = [{0: (0, 1, "Reforestación del talud con especies nativas"), 1: (0, 0, "Emisiones menores de la maquinaria"), 3: (1, 0, "Prioridad a la mano de obra de la comunidad"), 5: (0, 1, "Cerco provisional con malla verde"), 6: (0, 1, "Segregación y traslado al relleno sanitario")},
           {0: (0, 1, "Muro de contención en el corte"), 2: (0, 1, "Corte de metal en taller cerrado"), 6: (0, 1, "Segregación y traslado al relleno sanitario")}]
RIESGOS = [[("Lluvias intensas", "Paralización de la obra entre enero y marzo", "Alta", "Medio", "Programar los techos antes de diciembre"), ("Conflicto social", "Bloqueo de la vía por paros", "Media", "Medio", "Mesa de diálogo con las comunidades"), ("Desabastecimiento", "Falta de cemento en la zona", "Baja", "Bajo", "Almacén para un mes de obra")],
           [("Lluvias intensas", "Oxidación de perfiles expuestos", "Media", "Medio", "Pintura epóxica en taller")]]
METAS = [{461: (12, 268.4), 462: (2, 88.6), 463: (1, 26), 464: (1, 21.5), 465: (1, 24.8), 466: (5, 84.2), 467: (4, 91.7), 468: (2, 36), 470: 412.6, 472: 42, 473: 9, 474: 118, 475: 146, 476: 88, 477: 36, 478: 1, 479: 57, 481: 1, 482: 6}, {461: (12, 255), 462: (2, 85), 463: (1, 25), 464: (1, 20), 465: (1, 24), 466: (5, 80), 467: (4, 88), 468: (2, 34), 470: 380.4, 472: 42, 473: 9, 474: 118, 475: 146, 476: 88, 477: 36, 478: 1, 479: 57, 481: 1, 482: 6}]
_c = {489: 858880, 490: 274660, 491: 83200, 492: 66650, 493: 76880, 494: 252600, 495: 284270, 496: 104400, 498: 288820, 500: 92400, 501: 238600, 502: 41300, 503: 268350, 504: 71280, 505: 118440, 506: 214900, 507: 436720, 509: 22000, 510: 36000, 512: 214300, 514: 186900, 516: 34500}
COSTOS = [_c, {**_c, 489: 943500, 490: 314500, 494: 280000, 495: 308000, 498: 266280, 512: 221800, 514: 198600}]
_et, _ob = (F(2027, 3, 1), F(2027, 10, 29)), (F(2028, 2, 1), F(2029, 1, 31))
_f = {489: (*_et, *_ob), 500: (*_et, F(2028, 9, 1), F(2029, 1, 31)), 509: (None, None, F(2028, 11, 2), F(2029, 1, 31)), 510: (None, None, F(2028, 11, 2), F(2029, 3, 30)), 512: (None, None, *_et), 514: (None, None, *_ob), 516: (None, None, F(2029, 2, 1), F(2029, 3, 30))}
FECHAS = [_f, {**_f, 489: (F(2027, 3, 1), F(2027, 9, 30), F(2028, 1, 3), F(2029, 1, 31)), 512: (None, None, F(2027, 3, 1), F(2027, 9, 30))}]
_p = {0: (0, 0, 0, 0, 25, 30, 30, 15, 0), 2: (0, 0, 0, 0, 0, 0, 35, 65, 0), 3: (0, 0, 0, 0, 0, 0, 0, 1, 0), 4: (0, 0, 0, 0, 0, 0, 0, 1, 0), 5: (0, 0, 0, 0, 0, 0, 0, 50, 50), 6: (0, 30, 40, 30, 0, 0, 0, 0, 0), 8: (0, 0, 0, 0, 25, 25, 25, 25, 0), 10: (0, 0, 0, 0, 0, 0, 0, 0, 1)}
CRONOGRAMA = [("trimestres", 9, F(2027, 1, 4), _p), ("trimestres", 9, F(2027, 1, 4), {**_p, 0: (0, 0, 0, 10, 30, 30, 20, 10, 0)})]
OYM = ((318400, 21960, 44800, 0), (6800, 4200))
BENEFICIOS = ["Las personas afectadas por la violencia reciben acompañamiento en quechua", "Las familias gastan menos en viajes a Huamanga", "Disminuye el abandono del tratamiento", "Se detectan antes los trastornos en escolares"]
SOSTENIBLE = [("Red de Salud Huanta", "Acta de compromiso 009-2026-RSH firmada el 20 de mayo de 2026", .64), ("Red de Salud Huanta", "Acta de compromiso 009-2026-RSH firmada el 20 de mayo de 2026", .59)]
MITIGA = [[("Cambio Climático", "Lluvias que erosionan el talud posterior", "Medio", "Siembra de árboles", 8700), ("Legal", "Demora en inscribir el terreno", "Alto", "Cesión en uso", 4500), ("Social", "Estigma hacia los usuarios", "Medio", "Sensibilización", 12600)], []]
MODALIDAD, FUENTE = (3, None, 0), "RECURSOS ORDINARIOS"
ACTA = ["ACUERDO DE CONCEJO N° 046-2026-MPH/CM", "Huanta, 12 de mayo de 2026. El concejo municipal ACUERDA:", "PRIMERO.- Aprobar la transferencia a título gratuito del terreno de 1 480.50 m2 a favor del Gobierno Regional de Ayacucho para el CSMC Bella Esmeralda.", "SEGUNDO.- Encargar a la Gerencia de Infraestructura la ejecución del proyecto."]
CONCLUSIONES = ["La alternativa 1 es la seleccionada y el proyecto se declara VIABLE: cierra la brecha de un CSMC con capacidad inadecuada, tiene menor costo por atención y la Red de Salud Huanta se compromete a financiar la operación.", "Se recomienda actualizar el estudio de suelos en el expediente técnico."]
NO_ADJUNTA, CULMINA = {698, 703, 704}, F(2026, 6, 30)
REF_ACTUAL = (["00003655"], [("00026014", {0: ("10 minutos", "1.2 km", [0, 4, 5])}), ("00027666", {0: ("20 minutos", "3.4 km", [0, 3, 5])}), ("00003658", {0: ("25 minutos", "4 km", [0, 5])}), ("00003659", {0: ("30 minutos", "5.8 km", [0, 3])}), ("00003660", {0: ("35 minutos", "6.5 km", [0, 5])})],
              {0: (VIA["afirmado"], COM["radio"], TRAS["muni"])})
REF_PROYECTADA = (["00026014", "00003655"], [("00026014", {1: ("10 minutos", "1.2 km", [4, 5])}), ("00027666", {0: ("15 minutos", "2.9 km", [1, 2])}), ("00003658", {0: ("20 minutos", "3.7 km", [1, 2])}), ("00003659", {0: ("25 minutos", "5.1 km", [1, 2])}), ("00003660", {0: ("30 minutos", "6 km", [1, 2])})],
                  {0: (VIA["afirmado"], COM["personal"], TRAS["publico"]), 1: (VIA["pista"], COM["fijo"], TRAS["es"])})
CAUSAS = [("Trastorno de estrés postraumático", 46), ("Depresión con riesgo suicida", 33), ("Psicosis aguda", 21), ("Intoxicación alcohólica", 17), ("Epilepsia descompensada", 9)]
MORBILIDAD = [("Trastorno de estrés postraumático (F43.1)", 702), ("Episodio depresivo moderado (F32.1)", 655), ("Ansiedad generalizada (F41.1)", 598), ("Síndrome de maltrato (T74)", 417), ("Dependencia del alcohol (F10.2)", 266), ("Retraso del lenguaje (F80.1)", 201), ("Trastorno de conducta (F91)", 144), ("Esquizofrenia (F20)", 132),
              ("Insomnio no orgánico (F51)", 97), ("Demencia (F03)", 58), 388]
CARTERA = {"00003655": [102, 105, 106, 128, 130, 131, 132, 134, 135, 138, 143], "00026014": [103, 104, 126, 128], "00027666": [102, 114, 115, 117, 144], "00003658": [102, 115, 117], "00003659": [102, 114, 115], "00003660": [102, 115]}
CERCANO = None
PERSONAL_POR_ANIO = False
PERSONAL = {0: (1, 11200, [(1, 1), (4, 2)]), 1: (1, 9400, [(1, 1), (5, 2)]), 2: (1, 4600, [(1, 1), (4, 2), (7, 3)]), 3: (2, 4500, [(1, 2), (4, 4)]), 4: (1, 4350, [(1, 1)]), 6: (0, 4200, [(1, 0), (4, 1)]), 8: (2, 2300, [(1, 2), (4, 3), (8, 4)]), 9: (1, 2200, [(1, 1)]), 10: (0, 2200, [(1, 0), (6, 1)]), 11: (1, 4000, [(1, 1)]), 12: (1, 2100, [(1, 1), (4, 3)])}
TERRENO = {"clave": "San Martín", "cual": "Terreno Nuevo 1", "descripcion": "Está en la avenida San Martín, cuadra 14, y se prefirió porque el local actual es alquilado y no admite ampliación.", "libre": 1, "partida": ("40018562", "Zona Registral XIV – Ayacucho, a nombre de la Municipalidad Provincial de Huanta"), "arreglo": "Acuerdo de Concejo 046-2026-MPH/CM del 12 de mayo de 2026",
           "saneamiento": "inscribir la transferencia a favor del Gobierno Regional en cuatro meses; responsable, la Oficina de Patrimonio Regional.", "area": 1480.5, "perimetro": 158.2, "linderos": ("42.10 m con la avenida San Martín", "41.60 m con la quebrada seca", "37.00 m con propiedad de la familia vecina", "37.50 m con el jirón Los Molles"),
           "servicios": (1, 1, 1, 0), "propuesta": "Se conectará el desagüe al colector de la avenida con una línea de 85 m."}
CONDICIONES = {40: (1, "Otros usos, compatible según el certificado municipal"), 41: (1, "Avenida afirmada, en proceso de asfaltado"), 42: (1, "Retiro de 6 m hacia la quebrada"), 77: (0, "CIRA en trámite"), 78: (0, None), 79: (0, None), 80: (0, None), 82: (0, None), 84: (1, "A 90 m del mercado de abastos"), 85: (1, "Colinda con una quebrada seca"), 88: (1, "Grava arcillosa de 2.4 kg/cm2")}
PELIGROS = {48: (1, "Medio", 1, "Una vez, en 1980", 1, "Zona sísmica 3", None, "IGP", "Diseño sismorresistente"), 50: (1, "Bajo", 1, "Cada año, entre junio y agosto", 1, "Mínimas de 2 °C", "Más días con temperaturas extremas", "SENAMHI", "Muros con aislamiento térmico"), 57: (1, "Medio", 1, "Dos veces; la última en febrero de 2019", 1, "Flujo por la quebrada seca con 40 cm de altura", "Lluvias más concentradas", "INGEMMET", "Muro de encauzamiento y retiro de 6 m"),
            58: (0, None, 0, None, None, None, None, None, None), 55: (1, "Alto", 1, "Todos los años, de enero a marzo", 1, "Precipitación de 90 mm al mes", None, "SENAMHI", "Cunetas y drenaje pluvial")}
CONFLICTOS = {"K!E23": [1480.5, 1465]}
CORRIGE, PROHIBIDOS = {"G!E92": 24, "I573": 23460}, {"G!E92": [21], "I573": [21960]}
DOCUMENTOS = [("01_Perfil_Tecnico_Parte_1.pdf", "Estudio de preinversión – parte 1", [s_general, s_previo, s_ris, s_ubicacion, s_produccion, s_problema]), ("02_Poblacion_y_Referencias.docx", "Población asignada y referencias", [s_poblacion, s_referencias, s_causas]), ("03_Diagnostico.xlsx", "Diagnóstico de la unidad productora", [s_upss, s_oferta, s_ambientes, s_seguridad]),
              ("04_Perfil_Epidemiologico_y_Cartera.pdf", "Perfil epidemiológico y cartera", [s_morbilidad, s_cartera]), ("05_Plan_de_Personal.docx", "Plan de personal", [s_personal]), ("06_Perfil_Tecnico_Parte_2.pdf", "Estudio de preinversión – parte 2", [s_alternativas, s_horizonte, s_pmf, s_tecnica, s_impactos, s_riesgos]),
              ("07_Metas_y_Costos.xlsx", "Metas y costos", [s_metas, s_costos, s_fechas, s_cronograma]), ("08_Terreno.pptx", "Terreno elegido y peligros", [s_terreno, s_peligros]), ("09_Sostenibilidad.docx", "Sostenibilidad", [s_oym, s_sostenible, s_gestion, "El levantamiento topográfico de abril dio un área de terreno de 1 465 m2.", s_conclusion, s_anexos]),
              ("10_Matriz_de_Involucrados.png", "Matriz de involucrados", [s_involucrados]), ("11_Acuerdo_de_Concejo_scan.pdf", "Acuerdo de concejo", [s_acta]), ("12_Fe_de_Erratas.txt", "FE DE ERRATAS", ["Estudio de preinversión del CSMC Bella Esmeralda.", "1. En el documento 02, principales causas de referencia: donde dice psicosis aguda 21 referencias, debe decir 24 referencias.",
                                                                                                                                                                                      "2. En el documento 09, operación y mantenimiento actual sin proyecto: donde dice servicios (luz, agua, internet, limpieza) 21 960 soles al año, debe decir 23 460 soles al año."])]
LEEME = """Qué prueba: sierra, 27 meses en 9 trimestres (3 años de ejecución), terreno nuevo sin desagüe, entidades distintas en UF y UEI, grado de seguridad con X, personal por tramos, presentación, foto y acuerdo escaneado.
Conflictos: área del terreno (08 y 11: 1 480.50; 09: 1 465).
Fe de erratas: referencias por psicosis aguda (21 -> 24) y gasto actual en servicios (21 960 -> 23 460).
Sin dato: plan de contingencia, otros gastos de operación, infraestructura de rehabilitación, segundo destino de las referencias actuales, riesgos de sostenibilidad de la alternativa 2, otro CSMC cercano."""
