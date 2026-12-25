"""Caso 3: CSMC Moyobamba (selva, San Martín), recuperación en 15 meses programados por mes (la ficha los agrupa en trimestres), pocos datos. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "CSMC Moyobamba (selva)"
PROYECTO = "Recuperación de los servicios de salud mental comunitaria del CSMC Moyobamba, distrito de Moyobamba, provincia de Moyobamba, departamento de San Martín"
NATURALEZA, ESPACIO = "RECUPERACIÓN", "LOCAL"
_S = "GOBIERNOS REGIONALES"
OPMI = (_S, "Gobierno Regional de San Martín", "Oficina de Programación Multianual de Inversiones", "Econ. Silvia Tuesta Rengifo")
UF = (_S, "Gobierno Regional de San Martín", "Unidad Formuladora de la OGESS Alto Mayo", "Ing. Lenin Chujutalli Vela", "Econ. Karina Pinedo Saavedra")
UEI = (_S, "Gobierno Regional de San Martín", "Proyecto Especial Alto Mayo", "Ing. Hugo Culqui Trigozo")
PREVIO = (3, 5, 2, 1, 1)
_D = ("Moyobamba", "Moyobamba", "San Martín")
RIS = ("Simulada", "RIS Alto Mayo", "", "el Acta de telerreunión 05-2026-DIRESA-SM", "Hospital II-1 Moyobamba", _D, "sectores 3 y 4 de la ciudad de Moyobamba", [_D])
CSMC = ("00031275", "CSMC Moyobamba", "Barrio Lluyllucucha", (-6.0421, -76.9783), None)
REFIEREN = [("00006312", "Lluyllucucha", "Barrio Lluyllucucha", (-6.0273, -76.9828), 21360), ("00031276", "La Primavera", "Sector La Primavera", (-6.0485, -76.9771), 8745)]
DESTINOS = [("00006733", "Hospital II-1 Moyobamba"), ("00006918", "Hospital Tarapoto")]
REGION, ZONA, TASA, POBLACION_EN_FILAS = "SELVA", "URBANA", .0215, False
ANIOS = [2021, 2022, 2023, 2024, 2025]
PRODUCCION = {75: (4020, 4388, 4715, 5102, 4960), 76: (512, 566, 608, 655, 590), 78: (133, 151, 180, 204, 198), 79: (2660, 2915, 3127, 3402, 3290)}
MEDICOS = [(890, 955, 1012, 1096, 1040), (322, 358, 371, 419, 402)]
ESTADO = {0: [(6, 0, 1, 5, "Cinco ambientes con madera apolillada y goteras"), (31, 9, 8, 14, "Los equipos se dañan por la humedad"), (9, "Personal completo para un turno")], 1: [(1, 0, 0, 1, "Taller de madera clausurado por Defensa Civil"), (6, 1, 1, 4, "Material de terapia deteriorado"), (1, "Una terapeuta a medio tiempo")]}
OFERTA = {123: (.5, 2, 1, 2, 1, 2, 1248), 126: (.5, 3, 1, 3, 1, 3, 1872), 129: (1, 1, 1, 1, 1, 1, 1248), 130: (1, 1, 1, 1, 1, 1, 1248), 136: (.5, 5, 0, 5, 1, 5, 0)}
LIMITANTE = "la infraestructura"
AMBIENTE = {}
AMBIENTES = {9: ("Exclusivo", None, 1, 10.4), 12: ("Exclusivo", None, 1, 10.6), 15: ("Exclusivo", None, 1, 9.8), 16: ("Exclusivo", None, 1, 9.9), 22: ("Exclusivo", None, 1, 24.2), 26: ("Funcional", "Admisión", 1, 7.5)}
SEGURIDAD_CON_X = False
SEGURIDAD = {"Consultorios de consulta externa": (0, 1, 1, 0, 0, 1, 0, 0, 0, 1, 1)}
INVOLUCRADOS = [("OGESS Alto Mayo", "Cooperante", "Ambientes declarados en riesgo", "Reabrir el taller de rehabilitación", "Asignar personal y operación"), ("Usuarios y familiares", "Beneficiario", "Se suspendieron los talleres", "Retomar la rehabilitación", "Participar en los talleres")]
PROBLEMA = "Población usuaria del CSMC Moyobamba recibe inadecuados servicios de salud mental por ambientes en riesgo de colapso."
OBJETIVO = "Población usuaria del CSMC Moyobamba recibe adecuados servicios de salud mental."
INDICADOR = ("Pacientes atendidos", 1465, 2010, "Sala situacional de la OGESS Alto Mayo")
_M, _K, _I = "Mutuamente excluyente", "Complementaria", "Independiente"
ACCIONES = [([(4, _M), (1, _K)], [(0, _K), (4, _K)]), ([(5, _M)], [(0, _K), (4, _K)])]
DESCRIPCION = ["Demolición y reconstrucción de los ambientes en el terreno actual, con el servicio funcionando en un local temporal.", "Construcción del CSMC completo en un terreno nuevo del sector Uchuglla."]
HORIZONTE = {219: (1, 1), 220: (3, 4), 221: (1, 1), 224: (2, 2), 225: (7, 8), 226: (1, 1), 228: (11, 11)}
PMF = {348: 1, 352: 1, 354: 1, 377: 1, 378: 1, 380: 1, 382: 1, 385: 2, 390: 1, 397: 1}
TECNICA = [{"terreno": "Terreno Actual", "descripcion": "Terreno plano de 820 m2, con nivel freático alto y buen drenaje hacia la calle.", "sistema": "CONVENCIONAL", "tecnologia": "Pórticos de concreto, cobertura de aluzinc con cielo raso ventilado y piso elevado."},
           {"terreno": "Terreno Nuevo 1", "descripcion": "Terreno de 1 100 m2 en Uchuglla, con pendiente de 4 %.", "sistema": "CONVENCIONAL", "tecnologia": "Albañilería confinada con techo de aluzinc."}]
IMPACTO = [{0: (0, 1, "Retiro de la madera apolillada a un botadero autorizado"), 2: (0, 1, "Aviso previo a los vecinos"), 6: (0, 1, "Recojo semanal por una empresa autorizada")}, {0: (0, 1, "Reposición de la capa vegetal")}]
RIESGOS = [[("Lluvias", "Anegamiento de zanjas", "Alta", "Medio", "Bombas de agua en obra")], []]
METAS = [{461: (7, 138.6), 462: (2, 81.4), 463: (1, 19.8), 464: (1, 14), 466: (2, 31.2), 470: 96.5, 471: 140, 472: 14, 475: 62, 476: 25, 477: 12, 479: 22, 481: 1}, {461: (7, 138.6), 462: (2, 81.4), 463: (1, 19.8), 464: (1, 14), 466: (2, 31.2), 470: 240, 472: 14, 475: 62, 476: 25, 477: 12, 479: 22}]
COSTOS = [{489: 415800, 490: 244200, 491: 62370, 492: 42000, 494: 84240, 498: 57900, 499: 118500, 500: 31200, 503: 96400, 504: 18750, 505: 38400, 507: 156300, 509: 12000, 512: 82600, 513: 7500, 514: 71400, 516: 15800}, {489: 443520, 490: 260480, 491: 66330, 492: 44800, 494: 90480, 498: 168000, 500: 31200, 503: 96400, 504: 18750, 505: 38400, 507: 156300, 512: 94100, 514: 78200, 516: 15800}]
_et, _ob = (F(2026, 11, 2), F(2027, 1, 29)), (F(2027, 5, 3), F(2027, 11, 30))
FECHAS = [{489: (*_et, *_ob), 499: (*_et, F(2027, 4, 1), F(2027, 4, 30)), 500: (*_et, F(2027, 9, 1), F(2027, 11, 30)), 512: (None, None, *_et), 514: (None, None, *_ob), 516: (None, None, F(2027, 12, 1), F(2027, 12, 30))}]
_z = lambda **k: tuple(k.get(f"m{i}", 0) for i in range(1, 16))  # noqa: E731
_p = {0: _z(m8=10, m9=15, m10=20, m11=20, m12=15, m13=12, m14=8), 1: _z(m7=1), 2: _z(m12=30, m13=30, m14=40), 3: _z(m13=50, m14=50), 4: _z(m14=1), 6: _z(m2=30, m3=30, m4=40), 7: _z(m2=1), 8: _z(m8=1, m9=1, m10=1, m11=1, m12=1, m13=1, m14=1), 10: _z(m15=1)}
CRONOGRAMA = [("meses", 15, F(2026, 10, 1), _p)]
OYM = ((402700, 26300, 38900, 0), (9000, 5100))
BENEFICIOS = ["Los usuarios retoman la rehabilitación psicosocial y laboral", "Menos crisis que terminan en el hospital"]
SOSTENIBLE = [("OGESS Alto Mayo", "Carta de compromiso 031-2026-OGESS-AM del 8 de junio de 2026", .81)]
MITIGA = [[], []]
MODALIDAD, FUENTE = (0, 0, 1), "RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO"
CONCLUSIONES = ["El proyecto resulta VIABLE con la alternativa 1, que recupera la capacidad de atención en menos tiempo y a menor costo que trasladar el centro a Uchuglla."]
NO_ADJUNTA, CULMINA = {697, 698}, F(2026, 7, 15)
REF_ACTUAL = (["00006733", "00006918"], [("00031275", {0: ("8 min", "2 km", [4, 5]), 1: ("2 h 15 min", "116 km", [1, 4])}), ("00006312", {0: ("10 min", "2.7 km", [0, 3, 5])}), ("00031276", {0: ("7 min", "1.5 km", [0, 5])})], {0: (VIA["pista"], COM["celular"], TRAS["publico"]), 1: (VIA["pista"], COM["fijo"], TRAS["es"])})
REF_PROYECTADA = (["00031275"], [("00006312", {0: ("6 min", "1.4 km", [1, 2])}), ("00031276", {0: ("5 min", "0.9 km", [1, 2])})], {0: (VIA["afirmado"], COM["celular"], TRAS["privado"])})
CAUSAS = [("Crisis psicótica", 28), ("Intento suicida", 19), ("Síndrome de abstinencia", 11)]
MORBILIDAD = [("Trastornos de ansiedad (F41)", 890), ("Depresión (F32)", 744), ("Consumo de sustancias (F19)", 305), ("Violencia sexual (T74.2)", 212), ("Trastornos del aprendizaje (F81)", 176), ("Esquizofrenia (F20)", 141), 420]
CARTERA = {"00006733": [102, 104, 106, 128, 130, 134, 135, 143], "00031275": [103, 104, 126, 128, 142], "00006312": [102, 114, 115, 117, 138], "00031276": [102, 115]}
CERCANO = ("00032503", "CSMC Nueva Cajamarca", "1 hora")
PERSONAL_POR_ANIO = True
PERSONAL = {0: (1, 10400, [(1, 1)]), 1: (1, 9100, [(1, 1)]), 2: (2, 4450, [(1, 2), (3, 3)]), 3: (2, 4400, [(1, 2), (3, 4)]), 6: (0, 4150, [(1, 0), (3, 1)]), 8: (1, 2250, [(1, 1), (3, 3)]), 9: (1, 2100, [(1, 1)]), 12: (1, 2000, [(1, 1), (6, 2)])}
TERRENO = {"clave": "plaza", "cual": "Terreno Actual", "descripcion": "Es el terreno donde funciona el CSMC, a una cuadra de la plaza del barrio.", "libre": 0, "partida": None, "arreglo": "Resolución de afectación en uso 118-2024-SBN", "saneamiento": "renovar la afectación en uso antes de marzo de 2027; responsable, la oficina legal de la OGESS.", "area": 820, "perimetro": 116, "linderos": ("20 m con el jirón Alonso de Alvarado", "20 m con un lote baldío", "41 m con una vivienda", "41 m con la iglesia del barrio"),
           "servicios": (1, 0, 1, 1), "propuesta": "Se contratará el servicio de internet satelital."}
CONDICIONES = {40: (1, None), 41: (1, "Calle con adoquines"), 77: (0, None), 80: (1, "Arena suelta saturada bajo 3 m"), 85: (0, None), 89: (1, "Se propone una platea de cimentación")}
PELIGROS = {48: (1, "Alto", 1, "Tres veces; la última en noviembre de 2021", 1, "Magnitud 7.5 con epicentro lejano", None, "IGP", "Refuerzo con platea y placas"), 55: (1, "Muy Alto", 1, "Cada año", 1, "Tormentas de 60 mm", "Más intensas cada década", "SENAMHI", "Piso elevado 60 cm"), 60: (1, "Medio", 0, None, 1, "Acumulación de agua en la calle", None, "INDECI", "Canal de drenaje perimetral")}
CONFLICTOS, CORRIGE, PROHIBIDOS = {"N225": [7, 8]}, {}, {}
DOCUMENTOS = [("01_Ficha_del_Proyecto.pdf", "Ficha resumen del proyecto", [s_general, s_previo, s_problema, s_alternativas, s_horizonte, s_gestion]), ("02_Red_de_Salud.xlsx", "Red de salud y población", [s_ris, s_ubicacion, s_poblacion, s_referencias, s_causas, s_cartera]), ("03_Situacion_Actual.docx", "Situación actual", [s_produccion, s_upss, s_oferta, s_ambientes, s_seguridad, s_morbilidad, s_involucrados]),
              ("04_Propuesta.docx", "Propuesta", [s_pmf, s_tecnica, s_impactos, s_riesgos, s_metas]), ("05_Costos_y_Programacion.pdf", "Costos y programación", [s_costos, s_fechas, s_cronograma]), ("06_Personal_y_Operacion.pdf", "Personal y operación", [s_personal, s_oym, s_sostenible]), ("07_Terreno.jpg", "Terreno y peligros", [s_terreno, s_peligros]),
              ("08_Conclusiones.docx", "Conclusiones", ["Horizonte de la alternativa 1: la actividad «Ejecución del proyecto» debería durar 8 meses, por la temporada de lluvias.", s_conclusion, s_anexos])]
LEEME = """Qué prueba: selva, cronograma de 15 meses que la ficha debe juntar en 5 trimestres, un destino de referencia proyectada, terreno sin partida registral, foto con cuadros, expediente con pocos datos.
Conflictos: meses de ejecución de la alternativa 1 (01: 7; 08: 8).
Sin dato: fechas y cronograma de la alternativa 2, riesgos de la alternativa 2, riesgos para la sostenibilidad, supervisión de contingencia, sostenibilidad de la alternativa 2."""
