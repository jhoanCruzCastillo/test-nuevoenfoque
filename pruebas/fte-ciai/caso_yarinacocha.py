"""Caso 3: CIAI Semillitas (selva, Yarinacocha – Ucayali), mejoramiento por obras por impuestos, 40 niños, dos alternativas costeadas. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "CIAI Semillitas del Lago – Yarinacocha (selva)"
PROYECTO = "Mejoramiento del servicio de cuidado diurno en el CIAI Semillitas del Lago, distrito de Yarinacocha, provincia de Coronel Portillo, departamento de Ucayali"
UF = ("Gobierno Regional", "Gobierno Regional de Ucayali", "Unidad Formuladora de la Gerencia Regional de Desarrollo Social", "Lic. Teodoro Ríos Murayari")
UEI = ("Gobierno Regional", "Gobierno Regional de Ucayali", "Gerencia Regional de Infraestructura", "Ing. Karina Sangama Pezo")
NATURALEZA, BRECHA, CIAI_N = "Mejoramiento", (.734, 2023), 1
_D, _M = ("Yarinacocha", "Coronel Portillo", "Ucayali"), ("Manantay", "Coronel Portillo", "Ucayali")
CIAI = ("CIAI Semillitas del Lago", "25018806", _D, "Asentamiento Humano Las Palmeras", "-8.3547, -74.5762")
ESTUDIO = [(_D, "Asentamiento Humano Las Palmeras")]
INFLUENCIA = [(_D, "Asentamiento Humano Las Palmeras"), (_D, "San José de Tushmo"), (_D, "Caserío San Lorenzo"), (_M, "Asentamiento Humano Nueva Era")]
MAPAS = "imágenes de Google Earth de julio de 2025"
CLIMA = (154, "26.8 °C", .84, "1 652 mm", "-8.3500, -74.5667")
ACCESO = "A 7 km del centro de Pucallpa por la avenida Yarinacocha, en mototaxi o camioneta, 20 minutos."
POBREZA = "Quintil 2; el 22.9 % de los hogares tiene dos o más necesidades básicas insatisfechas."
SOCIAL = "Familias mestizas y shipibo-konibo que viven de la pesca, la artesanía, los aserraderos y el comercio en el puerto."
VIVIENDAS = [(.297, 2017, "INEI, censo 2017"), (.216, 2017, "INEI, censo 2017"), (.864, 2017, "INEI, censo 2017"), (.121, 2017, "INEI, censo 2017")]
ALIAS = {"Lluvias intensas": "Lluvias torrenciales", "Friaje": "Friajes", "Vientos fuertes": "Vendavales"}
PELIGROS = {"Inundaciones": (1, "Crecida de la laguna en 2019 con 45 cm de agua en la calle", 1, "Riberas más ocupadas y cota de agua en aumento"), "Lluvias intensas": (1, "De noviembre a marzo, hasta 90 mm en un día", 0, None),
            "Friaje": (1, "Tres a cinco descensos por año, hasta 14 °C", 0, None), "Vientos fuertes": (1, "Voladura de techos en setiembre de 2022", 1, "Ráfagas mayores a 70 km/h"), "Incendios urbanos": (1, "Incendio de seis viviendas de madera en 2021", 0, None),
            "Sismos": (0, None, 0, None), "Vulcanismo": (0, None, 0, None)}
PROCESOS = ("Se trabaja con cinco rincones de juego, con material incompleto", "El personal de salud visita el local cada dos meses", "El servicio alimentario entrega tres raciones diarias desde un local alquilado", "Hay reuniones familiares cada quince días, en castellano y shipibo")
_N = "RDE 1780-2024-MIDIS/PNCM-DE"
ACTIVOS = {0: (_N, 0, "Dos ambientes de madera con comején"), 1: (_N, 0, "Techo roto, se moja cuando llueve"), 2: (_N, 0, "Área libre inundable"), 3: (_N, 0, "Letrina de hoyo seco"), 4: (_N, 0, "Fogón fuera del local"), 5: (_N, 1, "Almacén elevado y ventilado"),
            6: (_N, 0, "Cerco de madera podrida"), 8: (_N, 0, "Mesas y sillas de tamaño escolar"), 9: (_N, 0, "Sin repisas ni lavadero"), 10: (_N, 0, "Congeladora con óxido")}
LOCAL = (1, 0, 1, 0, 1, 1, 0, 0, 1)
LEGAL = (0, 1, "El terreno es del Estado. El Gobierno Regional aprobó con acuerdo de consejo regional la transferencia a favor del PNCM en 2021.")
MESES, MENSUAL = 12, True
OYM_SIN = ({0: (3, 7200), 1: (1, 7920), 2: (1, 6600), 3: (2, 5160), 4: (1, 3000)}, {1: (1, 1260), 3: (1, 2400), 4: (1, 900)})
PRACTICAS = "Las cuidadoras rotan cada semana entre salas y registran la asistencia en una aplicación del programa."
MANTIENE = "Se cambia la cobertura de palma cada dos años con aporte de las familias; el agua se compra en bidones."
ATENDIDOS = [36, 34, 35, 30, 24]
EXPOSICION = {"Inundaciones": ("Medio", "Alto", 0), "Lluvias intensas": ("Alto", "Alto", 0), "Friaje": ("Medio", "Medio", 1), "Vientos fuertes": ("Medio", "Alto", 0), "Incendios urbanos": ("Alto", "Alto", 0)}
POBLACION = (18640, 1385, 602, 71, 40, .0218, "INEI y padrón municipal, año 2025, cuatro localidades")
NINOS = {0: (112, 118, "Red de Salud Coronel Portillo"), 1: (229, 236, "Red de Salud Coronel Portillo"), 2: (341, 349, "Red de Salud Coronel Portillo"), 3: (682, 703, "Red de Salud Coronel Portillo"), 4: (118, 109, "Red de Salud Coronel Portillo"),
         5: (402, 417, "Red de Salud Coronel Portillo"), 6: (13, 11, "Aplicación del PNCM"), 7: (13, 11, "Aplicación del PNCM"), 8: (6, 7, "Escala de desarrollo 2025"), 9: (318, 334, "Red de Salud Coronel Portillo")}
INVOLUCRADOS = [("Gobierno Regional de Ucayali", "Cooperante", "Baja ejecución en primera infancia", "Cerrar la brecha de calidad de los CIAI", "Priorizar el proyecto en la cartera de obras por impuestos", "Firmar el convenio con la empresa"),
                ("Empresa financista", "Cooperante", "Demoras en los certificados de inversión", "Obtener el certificado a tiempo", "Cronograma compartido de valorizaciones", "Financiar y ejecutar la obra"),
                ("Federación shipibo", "Beneficiario", "El servicio no considera la lengua originaria", "Materiales en shipibo", "Mediador intercultural en los talleres", "Difundir el servicio en las comunidades"),
                ("Comité de gestión", "Beneficiario", "No tiene ambientes para atender", "Local propio y seguro", "Capacitación en administración", "Cuidar los bienes entregados"),
                ("Dueños de puestos del frente", "Oponente", "Temen perder el estacionamiento", "Mantener la zona de descarga", "Rediseño del ingreso por el pasaje lateral", "Mover dos puestos")]
EVIDENCIAS = ("Las maderas de las dos salas tienen comején en más de la mitad de las columnas", "La congeladora y la licuadora no tienen repuestos", "Las mesas miden 72 cm de alto, para escolares", "Solo una de tres cuidadoras aprobó la evaluación del programa")
EFECTOS = ("La mitad de los usuarios no cumple los hitos de comunicación", "Cada mes hay unos nueve casos de diarrea entre los usuarios")
ACCIONES = (["Construcción de infraestructura", "Remodelación de infraestructura"], ["Adquisición de equipos"], ["Adquisición de mobiliario"], ["Implementación de capacidades humanas", "Implementación de capacidades organizacionales"])
FECHAS = {"viable": F(2026, 2, 27), "cet": (F(2026, 3, 9), F(2026, 6, 12)), "et": (F(2026, 6, 15), F(2026, 11, 13)), "cobra": (F(2026, 11, 16), F(2027, 2, 12)), "obra": (F(2027, 2, 15), F(2027, 12, 17)), "func": F(2028, 1, 10)}
OFERTA = (0, 0, "El local no se puede optimizar: la madera está dañada y se inunda.", [], 0)
CONDICIONES_PI = (1,) * 8
LEGAL_PI = (0, 0, "El terreno del Estado quedará inscrito en Registros Públicos a favor del PNCM antes del expediente técnico.")
INCLUYE = {**{k: (1, _N) for k in (0, 1, 2, 3, 4, 6, 8, 9, 10, 11)}, 5: (0, None), 7: (0, None), 12: (1, "Plan de formación 2025 del PNCM")}
OTROS = "lavandería, patio tendal y tópico"
MEDIDAS = {"Inundaciones": "Piso terminado a 1.10 m sobre la cota de la crecida", "Lluvias intensas": "Aleros de 1.50 m y drenaje perimetral", "Vientos fuertes": "Anclaje de la cobertura a vigas metálicas", "Incendios urbanos": "Muro cortafuego y extintores en cada ambiente",
           "Friaje": "Ventanas con persiana regulable"}
TECNOLOGIA = ["Estructura de concreto sobre pilotes con cobertura termoacústica", "Estructura metálica con tabiquería de fibrocemento"]
METAS = {0: ("C", 2, 104.4, "m2"), 1: ("M", 1, 33, "m2"), 2: ("C", 1, 41.6, "m2"), 3: ("C", 3, 28.2, "m2"), 4: ("C", 1, 24.8, "m2"), 6: ("C", 1, 78.5, "ml"), 8: ("C", 3, 31.9, "m2")}
OTRAS_METAS = (("A", 7), ("A", 36), ("A", 8), 6)
COSTOS = [{"unit": {0: 3360, 1: 1720, 2: 890, 3: 3580, 4: 3740, 6: 530, 8: 2980}, "equipo": 29850, "mobiliario": (41300, 11600), "capacita": 27400, "medidas": {"Inundaciones": ("und", 32, 1450), "Vientos fuertes": ("kg", 1260, 9.8), "Incendios urbanos": ("ml", 14, 760), "Lluvias intensas": ("ml", 96, 118)},
           "indirectos": [36000, 58000, 47500, 14000, 93600]},
          {"unit": {0: 3490, 1: 1810, 2: 890, 3: 3690, 4: 3820, 6: 530, 8: 3060}, "equipo": 29850, "mobiliario": (41300, 11600), "capacita": 27400, "medidas": {"Inundaciones": ("und", 32, 1690), "Vientos fuertes": ("kg", 1980, 9.8), "Incendios urbanos": ("ml", 14, 760), "Lluvias intensas": ("ml", 96, 118)},
           "indirectos": [36000, 61000, 49000, 14000, 97800]}]
REPOSICION = [[("Congeladora", "und", 1, {5: 4600}), ("Mobiliario de sala", "glb", 1, {6: 20650}), ("Persianas", "und", 18, {4: 5400, 8: 5400})], [("Congeladora", "und", 1, {5: 4600}), ("Planchas de fibrocemento", "m2", 240, {7: 16800})]]
_p = {0: (5, 7200), 1: (1, 7920), 2: (1, 6600), 3: (2, 5160), 4: (1, 3000), 5: (1, 4500), 7: (1, 38400)}
OYM_CON = [(_p, {0: (1, 1980), 1: (1, 3840), 2: (1, 1320), 3: (1, 4800), 4: (1, 9700)}), (_p, {0: (1, 1980), 1: (1, 4260), 2: (1, 1320), 3: (1, 4800), 4: (1, 15400)})]
_c = [(0, 0, 0, 0, .2, .35, .3, .15), (0, 0, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0, .5, .5), (0, 0, 0, 0, 0, .3, .3, .4), (0, 0, 0, 0, .4, .4, .2, 0),
      (.1, .1, .1, .1, .15, .15, .15, .15), (0, .5, .5, 0, 0, 0, 0, 0), (0, 0, 0, 0, .25, .25, .25, .25), (0, 0, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, .3, .3, .2, .2)]
CRONOGRAMA = [_c, _c]
CONCURRENTE = 19850
SOSTENIBLE = [("La Unidad Territorial Ucayali del PNCM operará el CIAI con el comité de gestión", "Oficio 230-2025-MIDIS/PNCM-UTUC"), ("El presupuesto de operación se programa cada año en el programa presupuestal", "Memorando 611-2025-MIDIS/PNCM-UPPM"),
              ("Acuerdo de consejo regional que transfiere el terreno", "Acuerdo 118-2021-GRU-CR")]
RIESGOS = {0: (.3, .8), 1: (.5, .2), 2: (.3, .2), 3: (.3, .4), 5: (.7, .8), 6: (.1, .1), 7: (.5, .1)}
_g = "Gerencia Regional de Infraestructura"
PLAN = {"Expediente técnico": [("Selección de la empresa y firma del convenio", F(2026, 3, 9), F(2026, 6, 12), "Comité especial de obras por impuestos", (1, 2)), ("Elaboración del expediente técnico", F(2026, 6, 15), F(2026, 10, 16), "Empresa financista", (2, 3)),
                               ("Aprobación del expediente técnico", F(2026, 10, 19), F(2026, 11, 13), _g, (3,))],
        "Supervisión": [("Selección de la entidad privada supervisora", F(2026, 11, 16), F(2027, 2, 12), "Comité especial de obras por impuestos", (3, 4)), ("Supervisión de la ejecución", F(2027, 2, 15), F(2027, 12, 17), "Entidad privada supervisora", (4, 5, 6, 7, 8))],
        "Ejecución": [("Pilotes y estructura", F(2027, 2, 15), F(2027, 7, 30), "Empresa financista", (4, 5, 6)), ("Acabados y cerco", F(2027, 8, 2), F(2027, 11, 12), "Empresa financista", (6, 7)), ("Equipamiento y mobiliario", F(2027, 10, 4), F(2027, 12, 3), "Empresa financista", (7, 8)),
                      ("Talleres interculturales", F(2027, 6, 1), F(2027, 11, 30), "PNCM Ucayali", (6, 7, 8))]}
MODALIDAD, FUENTE = 4, 3
REQUISITOS = ("Transferencia aprobada, inscripción en trámite", "Factibilidad de Emapacop y Electro Ucayali de 2025", "Solicitado a la municipalidad en enero de 2026", "La gestiona la empresa antes de la obra")
ACTA = ["ACUERDO DE CONSEJO REGIONAL N° 164-2025-GRU-CR", "Pucallpa, 11 de diciembre de 2025. El consejo regional ACUERDA:", "Artículo 1.- Priorizar el proyecto del CIAI Semillitas del Lago para su ejecución en el marco de la LEY 29230, Obras por Impuestos.",
        "Artículo 2.- Precisar que la fuente de financiamiento es DONACIONES Y TRANSFERENCIAS."]
AMBIENTAL = ([("Turbidez de la laguna por el hincado de pilotes", "Barreras de sedimento en la orilla", 5400), ("Ruido cerca de viviendas", "Trabajo solo de 8 a 17 horas", 900), ("Residuos de madera con plaga", "Quema controlada autorizada", 2100)],
             [("Aguas grises de la lavandería", "Trampa de grasa con limpieza mensual", 780), ("Residuos orgánicos", "Compostera del comité", 350)])
MARCO = (80, 95)
CONCLUSIONES = ["La alternativa seleccionada es la 1, de menor valor actual de costos y más resistente a la humedad. Contribuye a cerrar la brecha de CIAI en condición inadecuada, mejora el bienestar de 40 niñas y niños y es sostenible por el compromiso del PNCM.",
                "La información de costos proviene de tres cotizaciones por partida. Se recomienda iniciar los pilotes en época de vaciante."]
ANEXOS = (1, 1, 1, 1, 1, 1, 1, 0)
CONFLICTOS = {"COS1!M25": [29850, 31200]}
CORRIGE = {"TECN!N113": 29.4, "TERR!B42": 156}
PROHIBIDOS = {"TECN!N113": [28.2], "TERR!B42": [154]}
DOCUMENTOS = [("01_Datos_del_Proyecto.pdf", "CIAI Semillitas del Lago: datos del proyecto", [s_general, s_lugar, s_fechas, s_alternativas, s_acciones]), ("02_Territorio_y_Poblacion.docx", "Territorio y población", [s_territorio, s_poblacion, s_ninos]),
              ("03_Peligros.pdf", "Análisis de peligros", [s_peligros, s_exposicion, s_medidas]), ("04_Servicio_Actual.pdf", "El servicio actual", [s_procesos, s_activos, s_local, s_atendidos, s_oferta, s_problema]), ("05_Actores.pptx", "Actores del proyecto", [s_involucrados]),
              ("06_OyM.csv", "Operación, mantenimiento y reposición", [s_oym_sin, s_oym_con, s_reposicion]), ("07_Ingenieria.docx", "Ingeniería del proyecto", [s_tecnico, s_incluye, s_metas]), ("08_Presupuesto_y_Cronograma.xlsx", "Presupuesto y cronograma", [s_presupuesto, s_cronograma]),
              ("09_Gestion.xlsx", "Gestión del proyecto", [s_plan, s_gestion, s_sostenible]), ("10_Foto_Ambiental.jpg", "Matriz ambiental – pizarra", [s_ambiental]),
              ("11_Cierre.docx", "Evaluación y cierre", [s_social, "Una cotización posterior fija el costo del equipo de cocina en S/ 31 200 para la alternativa 1.", s_marco, s_anexos]), ("12_Acuerdo_Regional_scan.pdf", "Acuerdo de consejo regional", [s_acta]),
              ("13_Correcciones.txt", "Correcciones", ["Correcciones a los documentos enviados:", "- Documento 07, metas físicas: los servicios generales suman 29.4 m2 (dice 28.2).", "- Documento 02: la altitud del distrito es 156 m s. n. m. (dice 154)."])]
LEEME = """Qué prueba: selva con obras por impuestos, siete peligros con nombres locales, cinco grupos de involucrados, dos distritos en el área de influencia, archivo CSV y dos alternativas costeadas.
Conflictos: costo del equipo de cocina de la alternativa 1 (08: 29 850; 11: 31 200).
Fe de erratas: área de servicios generales (28.2 -> 29.4) y altitud (154 -> 156).
Sin dato: muro de contención, agua sin proyecto, acompañantes técnicos y riesgo de núcleos ejecutores."""
