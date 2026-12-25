"""Caso 1: CSMC Nuevo Horizonte (costa, Sunampe – Ica), mejoramiento por contrata en 12 meses, dos alternativas. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "CSMC Nuevo Horizonte – Sunampe (costa)"
PROYECTO = "Mejoramiento de los servicios de salud mental del Centro de Salud Mental Comunitario Nuevo Horizonte, distrito de Sunampe, provincia de Chincha, departamento de Ica"
NATURALEZA, ESPACIO = "MEJORAMIENTO", "DISTRITAL"
_S = "GOBIERNOS REGIONALES"
OPMI = (_S, "Gobierno Regional de Ica", "Subgerencia de Programación Multianual de Inversiones", "Econ. Teodoro Lévano Quispitupa")
UF = (_S, "Gobierno Regional de Ica", "Unidad Formuladora de la Red de Salud Chincha Pisco", "Arq. Noemí Magallanes Tasayco", "Econ. Julián Almeyda Saravia")
UEI = (_S, "Gobierno Regional de Ica", "Gerencia Regional de Infraestructura", "Ing. Óscar Pachas Yataco")
PREVIO = (3, 5, 0, 1, 0)
_D, _A = ("Sunampe", "Chincha", "Ica"), ("Chincha Alta", "Chincha", "Ica")
RIS = ("Conformada", "RIS Chincha Norte", "", "la Resolución Directoral 118-2025-DIRESA-ICA", "Hospital San José de Chincha", _A, "sectores 1, 2 y 3 de Sunampe y sector 4 de Chincha Alta", [_D, _A])
CSMC = ("00027199", "CSMC Nuevo Horizonte", "Urbanización Keiko Sofía", (-13.4143, -76.1509), None)
REFIEREN = [("00007015", "Cruz Blanca", "Cruz Blanca", (-13.4282, -76.1188), 18240), ("00003442", "San Agustín", "Barrio San Agustín", (-13.4117, -76.1163), 14905), ("00003422", "Condorillo Alto", "Condorillo Alto", (-13.4367, -76.1151), 11380)]
DESTINOS = [("00003414", "Hospital San José de Chincha"), ("00003358", "Hospital Regional de Ica")]
REGION, ZONA, TASA, POBLACION_EN_FILAS = "COSTA", "URBANA", .0128, False
ANIOS = [2021, 2022, 2023, 2024, 2025]
PRODUCCION = {75: (6120, 7345, 8210, 8964, 9377), 76: (840, 965, 1130, 1248, 1302), 77: (212, 254, 301, 338, 365), 78: (415, 498, 560, 604, 641), 79: (3890, 4415, 5020, 5437, 5718), 90: (720, 811, 905, 962, 1014)}
MEDICOS = [(1480, 1695, 1902, 2064, 2151), (610, 702, 788, 841, 893)]
ESTADO = {0: [(8, 1, 4, 3, "Ocho ambientes de albañilería con humedad en muros y techos de calamina"), (46, 12, 19, 15, "Quince equipos superaron su vida útil"), (11, "Falta un psiquiatra y dos psicólogos para cubrir los turnos")],
          1: [(1, 0, 0, 1, "Una sala de 18 m2 compartida con el archivo"), (9, 2, 3, 4, "Mesas y material de terapia incompletos"), (2, "Solo hay un tecnólogo en terapia ocupacional")],
          2: [(1, 0, 1, 0, "Tópico sin lavamanos ni salida directa"), (7, 3, 2, 2, "El monitor de signos vitales está malogrado"), (1, "Un técnico cubre el tópico por horas")],
          4: [(1, 0, 1, 0, "Dispensación en un ambiente de 9 m2 sin control de temperatura"), (5, 1, 3, 1, "Falta un refrigerador para medicamentos"), (2, "El personal es suficiente para un turno")]}
OFERTA = {122: (.25, 2, 1, 2, 1, 2, 624), 123: (.5, 2, 1, 2, 1, 2, 1248), 124: (.25, 2, 1, 2, 0, 2, 0), 125: (.5, 3, 1, 3, 1, 3, 1872), 129: (1, 1.5, 1, 1.5, 1, 1.5, 1872), 130: (2, 1.5, 1, 1.5, 1, 1.5, 3744), 132: (1, 2, 1, 2, 1, 2, 2496),
          136: (1, 4, 1, 4, 1, 4, 4992), 138: (.5, 1, 1, 1, 1, 1, 624), 140: (1, 8, 1, 8, 1, 8, 9984)}
LIMITANTE = "el factor recursos humanos"
AMBIENTE = {}
AMBIENTES = {8: ("Exclusivo", None, 1, 11.5), 9: ("Exclusivo", None, 1, 12), 11: ("Funcional", "Teleconsultorio", 1, 10.8), 15: ("Exclusivo", None, 1, 12.4), 16: ("Exclusivo", None, 1, 12.6), 18: ("Exclusivo", None, 1, 14.2), 22: ("Funcional", "Archivo de historias", 1, 18),
             23: ("NA", None, 0, 0), 24: ("Exclusivo", None, 1, 13.5), 26: ("Exclusivo", None, 1, 9), 27: ("NA", None, 0, 0)}
SEGURIDAD_CON_X = False
SEGURIDAD = {"Consultorios de consulta externa": (1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1), "Rehabilitación psicosocial": (0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1), "Farmacia": (1, 0, 1, 1, 1, 2, 1, 1, 0, 1, 2)}
INVOLUCRADOS = [("Red de Salud Chincha Pisco", "Cooperante", "El local no cumple la norma técnica de infraestructura", "Ampliar la cobertura de salud mental", "Asumir los costos de operación y mantenimiento"),
                ("Municipalidad Distrital de Sunampe", "Cooperante", "Crece el consumo de alcohol entre los jóvenes", "Contar con un centro digno en el distrito", "Facilitar las licencias y el retiro de desmonte"),
                ("Asociación de familiares de usuarios", "Beneficiario", "Esperan más de tres semanas por una cita", "Atención oportuna cerca de su casa", "Participar en el comité de vigilancia"),
                ("Vecinos de la calle Los Nogales", "Perjudicado", "Temen el ruido y el polvo de la obra", "Que la obra termine a tiempo", "Respetar el horario de trabajo acordado")]
PROBLEMA = "Población del área de influencia del CSMC Nuevo Horizonte accede a inadecuados y limitados servicios de salud mental."
OBJETIVO = "Población del área de influencia del CSMC Nuevo Horizonte accede a adecuados servicios de salud mental."
INDICADOR = ("Pacientes atendidos", 2140, 3385, "Reporte anual del sistema HIS de la Red de Salud")
_M, _K, _I = "Mutuamente excluyente", "Complementaria", "Independiente"
ACCIONES = [([(4, _M), (0, _K), (2, _K)], [(0, _K), (1, _K), (4, _K), (5, _K), (6, _I)]), ([(4, _M), (0, _K), (1, _K)], [(0, _K), (1, _K), (4, _K), (5, _K), (6, _I)])]
DESCRIPCION = ["Construcción de un edificio de dos pisos en concreto armado y albañilería confinada en el terreno actual, con equipamiento completo.", "Construcción con módulos de paneles termoaislantes sobre losa de cimentación, con el mismo equipamiento."]
HORIZONTE = {219: (1, 1), 220: (3, 3), 221: (1, 1), 224: (1, 1), 225: (5, 5), 226: (1, 1), 228: (12, 12)}
PMF = {346: 1, 348: 2, 352: 1, 354: 1, 358: 1, 377: 1, 378: 2, 380: 1, 381: 1, 382: 1, 384: 1, 385: 2, 390: 1, 394: 1, 397: 1, 408: 1}
TECNICA = [{"terreno": "Terreno Actual", "descripcion": "El terreno es plano, de forma rectangular, con suelo de arena limosa y napa a 4 m.", "sistema": "CONVENCIONAL", "tecnologia": "Pórticos de concreto armado, losa aligerada, tabiques de ladrillo y tableros eléctricos trifásicos."},
           {"terreno": "Terreno Actual", "descripcion": "Usa el mismo lote, con demolición total del local existente.", "sistema": "NO CONVENCIONAL", "tecnologia": "Paneles de acero con núcleo de poliuretano sobre losa de cimentación, montaje en seco."}]
_imp = {0: (0, 1, "Se nivela y repone el terreno al terminar"), 1: (0, 1, "Riego del frente y mantenimiento de la maquinaria"), 2: (0, 1, "Trabajo solo de 8 a 17 horas"), 3: (1, 0, "Unos 35 empleos temporales para la zona"), 6: (0, 1, "Contenedores por tipo de residuo y recojo autorizado"), 7: (0, 1, "Descarga a la red pública con trampa de sólidos")}
IMPACTO = [_imp, _imp]
RIESGOS = [[("Sismo", "Daño a las estructuras durante la obra", "Media", "Alto", "Diseño según la norma E.030 y seguro de obra"), ("Retraso de proveedores", "Demora en la entrega de equipos importados", "Media", "Medio", "Compra anticipada y penalidades")],
           [("Sismo", "Desplazamiento de módulos por mal anclaje", "Media", "Medio", "Anclajes certificados")]]
METAS = [{461: (10, 214.5), 462: (3, 96.4), 463: (1, 22.8), 464: (1, 18.6), 465: (1, 20.2), 466: (4, 62.3), 467: (3, 48.7), 470: 182.5, 471: 160, 472: 34, 473: 6, 475: 128, 476: 74, 477: 29, 479: 41, 481: 1, 482: 4},
         {461: (10, 208), 462: (3, 94), 463: (1, 22), 464: (1, 18), 465: (1, 20), 466: (4, 60), 467: (3, 46), 470: 182.5, 471: 160, 472: 34, 473: 6, 475: 128, 476: 74, 477: 29, 479: 41, 481: 1, 482: 4}]
_c = {489: 643500, 490: 289200, 491: 71820, 492: 55800, 493: 60600, 494: 180670, 495: 146100, 498: 118625, 499: 96000, 500: 68400, 501: 142300, 503: 214750, 504: 58460, 505: 97650, 507: 312840, 509: 18500, 510: 24000, 512: 128400, 513: 9600, 514: 104300, 515: 7200, 516: 21500}
COSTOS = [_c, {**_c, 489: 707200, 490: 319600, 491: 74800, 492: 61200, 493: 68000, 494: 204000, 495: 156400, 512: 136200, 514: 109800}]
_et, _ob = (F(2026, 9, 1), F(2026, 12, 30)), (F(2027, 2, 1), F(2027, 6, 30))
_f = {489: (*_et, *_ob), 499: (F(2026, 9, 1), F(2026, 10, 30), F(2027, 1, 4), F(2027, 1, 29)), 500: (*_et, F(2027, 4, 1), F(2027, 6, 30)), 509: (F(2026, 11, 2), F(2026, 12, 30), F(2027, 5, 3), F(2027, 6, 30)), 510: (F(2026, 11, 2), F(2026, 12, 15), F(2027, 5, 3), F(2027, 7, 30)),
      512: (None, None, *_et), 513: (None, None, F(2026, 9, 1), F(2026, 10, 30)), 514: (None, None, *_ob), 515: (None, None, F(2027, 1, 4), F(2027, 1, 29)), 516: (None, None, F(2027, 7, 1), F(2027, 7, 30))}
FECHAS = [{k: tuple(v) for k, v in _f.items()}] * 2
_p = {0: (0, 0, 0, 0, 0, 0, 20, 25, 25, 20, 10, 0), 1: (0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0), 2: (0, 0, 0, 0, 0, 0, 0, 0, 0, 40, 60, 0), 3: (0, 0, 0, 0, 0, 0, 0, 0, 0, 30, 70, 0), 4: (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0), 5: (0, 0, 0, 0, 0, 0, 0, 0, 0, 25, 25, 50),
      6: (0, 30, 30, 40, 0, 0, 0, 0, 0, 0, 0, 0), 7: (0, 50, 50, 0, 0, 0, 0, 0, 0, 0, 0, 0), 8: (0, 0, 0, 0, 0, 0, 20, 20, 20, 20, 20, 0), 9: (0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0), 10: (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1)}
CRONOGRAMA = [("meses", 12, F(2026, 8, 3), _p)] * 2
OYM = ((486200, 38640, 71300, 12500), (14200, 9800))
BENEFICIOS = ["Menos recaídas y hospitalizaciones de personas con trastornos mentales graves", "Ahorro de tiempo y dinero de las familias que hoy viajan a Ica", "Mejor inclusión laboral de los usuarios en rehabilitación"]
SOSTENIBLE = [("Red de Salud Chincha Pisco", "Oficio 342-2026-GORE-ICA-DRSA/DG del 14 de abril de 2026", .72), ("Red de Salud Chincha Pisco", "Oficio 342-2026-GORE-ICA-DRSA/DG del 14 de abril de 2026", .68)]
MITIGA = [[("Desastre", "Sismo de gran magnitud durante la operación", "Alto", "Sensibilización", 6400), ("Uso del ES", "Falta de mantenimiento de los equipos", "Medio", "Convenio", 3800)], [("Desastre", "Sismo de gran magnitud durante la operación", "Alto", "Sensibilización", 6400)]]
MODALIDAD, FUENTE = (1, 1, 1), "RECURSOS DETERMINADOS"
CONCLUSIONES = ["El proyecto es VIABLE. Se elige la alternativa 1 porque logra el mismo número de atenciones con menor costo por atención, el terreno está saneado y la Red de Salud asume la operación y el mantenimiento.", "Cierra la brecha de centros de salud mental con capacidad instalada inadecuada."]
NO_ADJUNTA, CULMINA = {698}, F(2026, 5, 29)
REF_ACTUAL = (["00003414", "00003358"], [("00027199", {0: ("15 min", "4.5 km", [4, 5]), 1: ("90 min", "102 km", [1, 4])}), ("00007015", {0: ("12 min", "3 km", [0, 3, 5])}), ("00003442", {0: ("10 min", "2.6 km", [0, 3, 5])}), ("00003422", {0: ("18 min", "5 km", [3, 5])})],
              {0: (VIA["pista"], COM["celular"], TRAS["es"]), 1: (VIA["pista"], COM["fijo"], TRAS["samu"])})
REF_PROYECTADA = (["00027199", "00003414"], [("00027199", {1: ("15 min", "4.5 km", [4, 5])}), ("00007015", {0: ("14 min", "3.8 km", [1, 2])}), ("00003442", {0: ("16 min", "4.1 km", [1, 2])}), ("00003422", {0: ("20 min", "5.6 km", [1, 2])})],
                  {0: (VIA["pista"], COM["celular"], TRAS["publico"]), 1: (VIA["pista"], COM["celular"], TRAS["es"])})
CAUSAS = [("Episodio depresivo grave", 74), ("Esquizofrenia paranoide", 51), ("Intento de suicidio", 38), ("Trastorno por consumo de alcohol", 29)]
MORBILIDAD = [("Trastorno de ansiedad (F41)", 1284), ("Episodio depresivo (F32)", 1106), ("Violencia familiar (T74)", 612), ("Esquizofrenia (F20)", 388), ("Trastornos hipercinéticos (F90)", 341), ("Trastorno del habla y del lenguaje (F80)", 297), ("Consumo de alcohol (F10)", 263), ("Trastorno bipolar (F31)", 184),
              ("Autismo en la niñez (F84)", 171), ("Trastorno de adaptación (F43)", 158), 905]
CARTERA = {"00003414": [102, 104, 106, 108, 128, 130, 131, 132, 134, 135, 136, 140, 143], "00027199": [103, 104, 112, 126, 128, 142, 144], "00007015": [102, 114, 115, 117, 118, 127, 129, 138, 144], "00003442": [102, 114, 115, 117, 118, 144], "00003422": [102, 114, 115, 118, 144]}
CERCANO = ("00025933", "CSMC Túpac Amaru", "35 minutos")
PERSONAL_POR_ANIO = True
PERSONAL = {0: (1, 9800, [(1, 1), (2, 2), (4, 3)]), 1: (1, 8600, [(1, 1), (3, 2)]), 2: (2, 4300, [(1, 2), (2, 3), (5, 4)]), 3: (3, 4250, [(1, 3), (2, 4), (4, 6)]), 4: (1, 4100, [(1, 1)]), 5: (0, 4050, [(1, 0), (2, 1)]), 6: (1, 4050, [(1, 1), (3, 2)]), 8: (2, 2150, [(1, 2), (2, 4)]), 9: (1, 2050, [(1, 1)]),
            11: (1, 3900, [(1, 1), (3, 2)]), 12: (2, 1950, [(1, 2), (2, 3)])}
TERRENO = {"clave": "esquina", "cual": "Terreno Actual", "descripcion": "Es el lote que ocupa el CSMC, plano, en esquina y con dos frentes; se eligió porque está saneado y tiene todos los servicios.", "libre": 1, "partida": ("11023847", "Oficina Registral de Chincha, a nombre del Gobierno Regional de Ica"), "arreglo": None, "saneamiento": None,
           "area": 612.4, "perimetro": 101.8, "linderos": ("20.40 m con la calle Los Nogales", "20.10 m con propiedad de terceros", "30.80 m con el parque Keiko Sofía", "30.50 m con el pasaje 3"), "servicios": (1, 1, 1, 1), "propuesta": None}
CONDICIONES = {40: (1, "Zona de equipamiento de salud H1 según el plan urbano"), 41: (1, "Calle asfaltada de 9 m de ancho"), 42: (0, None), 77: (0, "Se tramitará el CIRA con el expediente"), 78: (0, None), 79: (0, None), 80: (1, "Licuación moderada según el estudio de suelos"), 81: (0, None), 82: (0, "El grifo más cercano está a 240 m"), 83: (0, None),
               84: (0, None), 85: (0, None), 86: (0, None), 88: (0, None), 89: (1, "Suelo de 0.9 kg/cm2, pide losa de cimentación")}
PELIGROS = {48: (1, "Alto", 1, "Dos veces; la última en agosto de 2007", 1, "Intensidad VIII en la escala de Mercalli", None, "INDECI, informe del sismo de Pisco", "Placas de concreto y junta sísmica"), 49: (0, None, 0, None, None, None, None, None, None), 55: (1, "Medio", 1, "Tres veces; la última en marzo de 2017", 1, "Lluvias de 20 mm en dos horas", "Más frecuentes con El Niño", "SENAMHI", "Techo con pendiente y canaletas"),
            60: (0, None, 0, None, None, None, None, None, None), 68: (1, None, None, None, 1, "Humo de la quema de basura en la acequia", None, "Municipalidad de Sunampe", "Coordinar el recojo diario de residuos")}
CONFLICTOS = {"S635": ["72 %", "75 %"]}
CORRIGE = {"U507": 321480, "J!C31": 3}
PROHIBIDOS = {"U507": [312840], "J!C31": [2]}
DOCUMENTOS = [("01_Resumen_Ejecutivo.docx", "Resumen ejecutivo – CSMC Nuevo Horizonte", [s_general, s_previo, s_problema, s_alternativas, s_horizonte]), ("02_Red_y_Referencias.pdf", "Red de salud y referencias", [s_ris, s_ubicacion, s_referencias, s_causas]), ("03_Poblacion_Asignada_2025.xlsx", "Población asignada 2025", [s_poblacion]),
              ("04_Diagnostico_del_CSMC.docx", "Diagnóstico del CSMC", [s_produccion, s_upss, s_oferta]), ("05_Informe_de_Infraestructura.pdf", "Informe de infraestructura", [s_ambientes, s_seguridad]), ("06_Cartera_y_Morbilidad.xlsx", "Cartera de servicios y morbilidad", [s_cartera, s_morbilidad]),
              ("07_Programa_de_Recursos_Humanos.xlsx", "Programa de recursos humanos", [s_personal]), ("08_Propuesta_Tecnica.pdf", "Propuesta técnica", [s_pmf, s_tecnica, s_impactos, s_riesgos, s_metas]), ("09_Costos.xlsx", "Costos de inversión", [s_costos, s_fechas]), ("10_Cronograma.xlsx", "Cronograma", [s_cronograma]),
              ("11_Terreno_y_Peligros.docx", "Terreno y peligros", [s_terreno, s_peligros]), ("12_Sostenibilidad_y_Conclusiones.docx", "Sostenibilidad y conclusiones", [s_oym, s_sostenible, s_gestion, s_conclusion, s_anexos]), ("13_Foto_Taller_Involucrados.jpg", "Taller de involucrados – 6 de marzo", [s_involucrados]),
              ("14_Correo_Correcciones.txt", "Correo del formulador con correcciones", ["Hola a todos. Van dos correcciones a lo que envié:", "- En el archivo 09, la adquisición de equipos biomédicos de la alternativa 1 cuesta S/ 321 480 a precio de mercado y no S/ 312 840.", "- En el programa de recursos humanos (07), hoy trabajan 3 enfermeras y no 2.",
                                                                                                       "Aparte, la Red de Salud calcula para la alternativa 1 un índice de cobertura de los costos incrementales de operación y mantenimiento de 75 %; hay que definir cuál queda."])]
LEEME = """Qué prueba: costa, ejecución de 12 meses (cronograma mensual completo), dos alternativas costeadas, población por edades en Excel, foto del taller y personal por año.
Conflictos: índice de cobertura de la alternativa 1 (12: 72 %; 14: 75 %).
Fe de erratas: equipos biomédicos de la alternativa 1 (312 840 -> 321 480) y enfermeras de hoy (2 -> 3).
Sin dato: toma de muestras y esterilización en varios cuadros, tecnólogo de laboratorio, dos riesgos de sostenibilidad, documento de arreglo institucional."""
