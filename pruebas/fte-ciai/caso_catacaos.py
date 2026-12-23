"""Caso 1: CIAI Los Algarrobos (costa, Catacaos – Piura), mejoramiento y ampliación por contrata, dos alternativas costeadas. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "CIAI Los Algarrobos – Catacaos (costa)"
PROYECTO = "Mejoramiento y ampliación del servicio de cuidado diurno en el CIAI Los Algarrobos, distrito de Catacaos, provincia de Piura, departamento de Piura"
UF = ("Gobierno Local", "Municipalidad Distrital de Catacaos", "Unidad Formuladora de Desarrollo Social", "Econ. Milagros Yarlequé Sandoval")
UEI = ("Gobierno Local", "Municipalidad Distrital de Catacaos", "Gerencia de Infraestructura y Obras", "Ing. Rolando Chero Vílchez")
NATURALEZA, BRECHA, CIAI_N = "Mejoramiento y ampliación", (.6125, 2024), 1
_D = ("Catacaos", "Piura", "Piura")
CIAI = ("CIAI Los Algarrobos", "20104417", _D, "Asentamiento Humano Nuevo Catacaos", "-5.2688, -80.6741")
ESTUDIO = [(_D, "Asentamiento Humano Nuevo Catacaos")]
INFLUENCIA = [(_D, "Asentamiento Humano Nuevo Catacaos"), (_D, "Simbilá"), (("Cura Mori", "Piura", "Piura"), "Cucungará")]
MAPAS = "Google Earth y el plano catastral municipal"
CLIMA = (24, "24.6 °C", .68, "95 mm", "-5.2661, -80.6750")
ACCESO = "Se llega por la carretera Panamericana Norte y la avenida Cayetano Heredia, a 12 km de la ciudad de Piura, en 25 minutos."
POBREZA = "El 31.4 % de la población está en pobreza monetaria (INEI, mapa de pobreza 2018), en el segundo quintil."
SOCIAL = "Las familias trabajan en alfarería, sombreros de paja toquilla y agricultura de algodón; la mayoría de las madres trabaja fuera de casa."
VIVIENDAS = [(.714, 2017, "INEI, censo 2017"), (.538, 2017, "INEI, censo 2017"), (.902, 2017, "INEI, censo 2017"), (.183, 2017, "INEI, censo 2017")]
ALIAS = {"Lluvias intensas": "Lluvias intensas (Fenómeno El Niño)", "Sismos": "Terremotos"}
PELIGROS = {"Inundaciones": (1, "Desborde del río Piura en 2017, con agua a 1.20 m en el local", 1, "La ANA prevé crecidas mayores a 3 000 m3/s"), "Lluvias intensas": (1, "Lluvias extraordinarias en 1983, 1998 y 2017", 1, "Senamhi prevé eventos más frecuentes"),
                 "Sismos": (1, "Zona sísmica 4 según la norma E.030", 0, None), "Sequías": (0, None, 0, None), "Tsunamis": (0, None, 0, None)}
PROCESOS = ("Las sesiones de juego se hacen por turnos porque las dos salas no alcanzan para los grupos", "El control de crecimiento se lleva en cuadernos, sin ambiente para la balanza", "La cocina atiende en un espacio de 9 m2 sin ventilación",
            "Las reuniones con las familias se hacen en la calle por falta de un ambiente")
_N = "RDE 1780-2024-MIDIS/PNCM-DE"
ACTIVOS = {0: (_N, 0, "Dos salas de 28 m2 con techo de calamina y piso de cemento quebrado"), 1: (_N, 0, "No existe; se usa el pasadizo"), 2: (_N, 0, "Patio de tierra de 20 m2 sin sombra"), 3: (_N, 0, "Un solo baño sin bañera ni cambiador"),
            4: (_N, 0, "Ambiente de 9 m2 con humedad en los muros"), 5: (_N, 0, "No existe; los víveres se guardan en la cocina"), 6: (_N, 0, "Cerco de caña con tramos caídos"), 8: (_N, 0, "Doce cunas oxidadas y mesas incompletas"),
            9: (_N, 0, "Una mesa de madera rajada"), 10: (_N, 0, "Cocina de dos hornillas y refrigeradora malograda")}
LOCAL = (1, 1, 1, 0, 1, 0, 1, 1, 1)
LEGAL = (0, 2, "El terreno es propiedad del Estado; la municipalidad lo entregó en afectación en uso al PNCM con la Resolución de Alcaldía 214-2022-MDC/A, después del acuerdo de concejo.")
MESES, MENSUAL = 12, True
OYM_SIN = ({0: (4, 7800), 1: (1, 8400), 3: (2, 5400), 5: (1, 4800), 6: (1, 42000)}, {0: (1, 1450), 1: (1, 1980), 3: (1, 3600), 4: (1, 1200)})
PRACTICAS = "El comité de gestión organiza los turnos de las cuidadoras y rinde cuentas cada mes al Programa Nacional Cuna Más."
MANTIENE = "Solo se pinta una vez al año y se repara el techo antes de las lluvias; no hay servicio de internet."
ATENDIDOS = [30, 32, 28, 32, 32]
EXPOSICION = {"Inundaciones": ("Alto", "Alto", 0), "Lluvias intensas": ("Alto", "Medio", 0), "Sismos": ("Medio", "Alto", 1)}
POBLACION = (75870, 4212, 1140, 96, 60, .0135, "INEI, proyección del distrito de Catacaos al año 2025")
NINOS = {0: (208, 197, "Padrón nominal 2025"), 1: (702, 688, "Padrón nominal 2025"), 2: (1215, 1202, "Padrón nominal 2025"), 3: (2125, 2087, "Padrón nominal 2025"), 4: (212, 188, "ENDES 2024"), 5: (872, 834, "ENDES 2024"), 6: (17, 15, "PNCM, registro del CIAI"),
         7: (17, 15, "PNCM, registro del CIAI"), 9: (1360, 1377, "Red de Salud Piura")}
INVOLUCRADOS = [("Municipalidad Distrital de Catacaos", "Cooperante", "Local precario que genera quejas de las familias", "Reducir la anemia infantil en el distrito", "Coordinar el seguimiento de los compromisos", "Financiar el expediente técnico"),
                ("Programa Nacional Cuna Más", "Cooperante", "El local no cumple los estándares del servicio", "Atender a más niñas y niños en condiciones seguras", "Diseñar con los estándares del programa", "Asumir la operación y mantenimiento"),
                ("Familias usuarias", "Beneficiario", "Sus hijos pasan calor y se enferman seguido", "Un local seguro cerca de su trabajo", "Reuniones mensuales de información", "Participar en el comité de gestión"),
                ("Vecinos de la manzana C", "Perjudicado", "Ruido y polvo durante la obra", "Que la obra termine pronto", "Horario de trabajo y riego del frente", "Aceptar el cierre parcial de la calle")]
EVIDENCIAS = ("Las dos salas suman 56 m2 y no tienen ventilación cruzada", "La refrigeradora no funciona desde 2023", "Doce cunas tienen óxido y barrotes sueltos", "Tres de las cuatro cuidadoras no han recibido el curso de actualización")
EFECTOS = ("El 41 % de los usuarios no alcanza los hitos de desarrollo de su edad", "El 38 % de los usuarios tiene anemia según el control de marzo")
ACCIONES = (["Construcción de infraestructura"], ["Adquisición de equipos"], ["Adquisición de mobiliario"], ["Implementación de capacidades humanas"])
FECHAS = {"viable": F(2026, 3, 16), "cet": (F(2026, 4, 1), F(2026, 5, 29)), "et": (F(2026, 6, 1), F(2026, 10, 30)), "cobra": (F(2026, 11, 2), F(2027, 1, 29)), "obra": (F(2027, 2, 1), F(2027, 10, 29)), "func": F(2027, 11, 15)}
OFERTA = (0, 0, "Por las condiciones de la infraestructura no se puede optimizar la oferta actual.", [], 0)
CONDICIONES_PI = (1,) * 8
LEGAL_PI = (0, 2, "El terreno seguirá siendo propiedad del Estado, con la afectación en uso a favor del PNCM aprobada por resolución de alcaldía y acuerdo de concejo.")
INCLUYE = {**{k: (1, _N) for k in (0, 1, 2, 3, 4, 5, 8)}, 6: (1, "Norma E.070 del RNE"), 7: (0, None), 9: (1, _N), 10: (1, _N), 11: (1, _N), 12: (1, "RDE 1218-2023-MIDIS/PNCM-DE")}
OTROS = "cuarto de bombas y cisterna de agua"
MEDIDAS = {"Inundaciones": "Plataforma elevada 1.30 m sobre el nivel de la calle", "Lluvias intensas": "Techos con pendiente de 20 % y canaletas", "Sismos": "Placas de concreto armado con diseño según la norma E.030"}
TECNOLOGIA = ["Sistema de albañilería confinada con losa aligerada y cobertura ligera de teja andina", "Módulos prefabricados de paneles termoaislantes sobre plataforma de concreto"]
METAS = {0: ("C", 3, 151.8, "m2"), 1: ("C", 1, 46.5, "m2"), 2: ("C", 1, 62, "m2"), 3: ("C", 4, 38.4, "m2"), 4: ("C", 1, 29.5, "m2"), 5: ("C", 1, 13.2, "m2"), 6: ("C", 1, 96, "ml"), 8: ("C", 1, 28.6, "m2")}
OTRAS_METAS = (("A", 9), ("A", 48), ("A", 11), 4)
_u = {0: 2850, 1: 2850, 2: 640, 3: 3120, 4: 3240, 5: 2680, 6: 485, 8: 2450}
COSTOS = [{"unit": _u, "equipo": 38600, "mobiliario": (57400, 14200), "capacita": 22000, "medidas": {"Inundaciones": ("m3", 210, 165), "Lluvias intensas": ("ml", 84, 145), "Sismos": ("glb", 1, 18500)}, "indirectos": [48000, 72500, 61000, 18000, 118000]},
          {"unit": {**_u, 0: 3080, 1: 3080, 3: 3390, 4: 3510, 5: 2890}, "equipo": 38600, "mobiliario": (57400, 14200), "capacita": 22000, "medidas": {"Inundaciones": ("m3", 210, 165), "Lluvias intensas": ("ml", 84, 145), "Sismos": ("glb", 1, 9800)},
           "indirectos": [48000, 76000, 64500, 18000, 124500]}]
REPOSICION = [[("Mobiliario de sala", "glb", 1, {5: 28700}), ("Refrigeradora industrial", "und", 2, {4: 7400, 8: 7400})], [("Mobiliario de sala", "glb", 1, {5: 28700}), ("Paneles de cobertura", "m2", 380, {6: 41800})]]
_per = {0: (8, 7800), 1: (1, 8400), 3: (3, 5400), 5: (1, 4800), 6: (1, 42000)}
OYM_CON = [(_per, {0: (1, 2860), 1: (1, 4320), 2: (1, 1440), 3: (1, 7200), 4: (1, 12500)}), (_per, {0: (1, 2860), 1: (1, 5160), 2: (1, 1440), 3: (1, 7200), 4: (1, 16800)})]
_cr = [(0, 0, 0, .35, .4, .25, 0, 0), (0, 0, 0, 0, 0, 1, 0, 0), (0, 0, 0, 0, 0, 1, 0, 0), (0, 0, 0, 0, .5, .5, 0, 0), (0, 0, 0, .6, .4, 0, 0, 0),
       (.125,) * 8, (.4, .6, 0, 0, 0, 0, 0, 0), (0, 0, 0, .35, .35, .3, 0, 0), (0, 0, 0, 0, 0, 0, 1, 0), (0, 0, 0, .4, .3, .3, 0, 0)]
CRONOGRAMA = [_cr, _cr]
CONCURRENTE = 24600
SOSTENIBLE = [("La Unidad Territorial Piura del PNCM conducirá la operación y el mantenimiento", "Oficio 412-2025-MIDIS/PNCM-UTP"), ("El PNCM transfiere cada mes los recursos al comité de gestión", "Informe 088-2025-MIDIS/PNCM-UOAI"),
              ("Convenio de cooperación entre la municipalidad y el PNCM por cinco años", "Convenio 031-2025-PNCM")]
RIESGOS = {0: (.1, .4), 1: (.3, .2), 2: (.3, .1), 3: (.5, .4), 5: (.7, .4), 6: (.1, .2), 7: (.3, .1)}
_g = "Gerencia de Infraestructura y Obras"
PLAN = {"Expediente técnico": [("Términos de referencia y contratación del consultor", F(2026, 4, 1), F(2026, 5, 29), "Unidad de Logística", (1,)), ("Elaboración y aprobación del expediente técnico", F(2026, 6, 1), F(2026, 10, 30), _g, (1, 2, 3))],
        "Supervisión": [("Contratación del supervisor", F(2026, 11, 16), F(2027, 1, 29), "Unidad de Logística", (3, 4)), ("Supervisión de la obra y del equipamiento", F(2027, 2, 1), F(2027, 10, 29), "Supervisor externo", (4, 5, 6, 7))],
        "Ejecución": [("Licitación de la obra", F(2026, 11, 2), F(2027, 1, 29), "Comité de selección", (3, 4)), ("Construcción de los ambientes y del cerco", F(2027, 2, 1), F(2027, 9, 30), "Contratista", (4, 5, 6)),
                      ("Entrega de equipos y mobiliario", F(2027, 8, 2), F(2027, 10, 15), "Contratista", (6, 7)), ("Talleres para actores comunales", F(2027, 5, 3), F(2027, 9, 30), "Unidad Territorial Piura del PNCM", (5, 6))]}
MODALIDAD, FUENTE = 1, 4
REQUISITOS = ("Afectación en uso vigente a favor del PNCM", "Factibilidad emitida por EPS Grau y Enosa en 2025", "Certificado vigente hasta julio de 2026", "Se tramitará con el expediente técnico")
ACTA = ["ACUERDO DE CONCEJO N° 071-2025-MDC/CM", "Catacaos, 21 de noviembre de 2025. El concejo municipal ACUERDA:", "PRIMERO.- Ejecutar el proyecto del CIAI Los Algarrobos por administración indirecta, por CONTRATA.",
        "SEGUNDO.- Financiar la inversión con RECURSOS DETERMINADOS (canon y sobrecanon petrolero)."]
AMBIENTAL = ([("Polvo por el movimiento de tierras", "Riego del frente dos veces al día", 6200), ("Residuos de demolición del local actual", "Traslado a la escombrera autorizada", 8900)], [("Residuos sólidos de la cocina y pañales", "Contenedores separados y recojo diario", 1500)])
MARCO = (85, 100)
CONCLUSIONES = ["Se selecciona la alternativa 1 porque cierra la misma brecha con el menor costo por beneficiario. El proyecto se alinea con la brecha de calidad de los CIAI, contribuye al bienestar de 60 niñas y niños y es sostenible porque el PNCM asume la operación.",
                "Las cotizaciones y las visitas de campo son de este año y se consideran suficientes para la viabilidad. Se recomienda verificar el nivel de la calle antes del expediente técnico."]
ANEXOS = (1, 1, 1, 1, 1, 1, 1, 1)
CONFLICTOS = {"INVO!I11": [96, 104]}
CORRIGE = {"COS1!E71": 74800, "UP!F121": 31}
PROHIBIDOS = {"COS1!E71": [72500], "UP!F121": [30]}
DOCUMENTOS = [("01_Resumen_del_Proyecto.docx", "Resumen del proyecto CIAI Los Algarrobos", [s_general, s_lugar, s_problema, s_acciones, s_alternativas]), ("02_Diagnostico_Territorial.pdf", "Diagnóstico del territorio", [s_territorio, s_poblacion, s_ninos]),
              ("03_Peligros_y_Riesgos.xlsx", "Peligros y riesgos", [s_peligros, s_exposicion, s_medidas]), ("04_Informe_Situacional_CIAI.docx", "Informe situacional del CIAI", [s_procesos, s_activos, s_local, s_atendidos, s_oferta]),
              ("05_Operacion_y_Mantenimiento.xlsx", "Operación y mantenimiento", [s_oym_sin, s_oym_con, s_reposicion]), ("06_Foto_Involucrados.jpg", "Matriz de involucrados – taller del 14 de agosto", [s_involucrados]),
              ("07_Propuesta_Tecnica.pdf", "Propuesta técnica", [s_tecnico, s_incluye, s_metas]), ("08_Costos_y_Cronograma.xlsx", "Costos y cronograma", [s_presupuesto, s_cronograma, s_social]),
              ("09_Gestion_y_Sostenibilidad.docx", "Gestión y sostenibilidad", [s_fechas, s_plan, s_gestion, s_sostenible, s_ambiental, "En el taller de validación el PNCM estimó una población demandante efectiva de 104 niñas y niños.", s_marco, s_anexos]),
              ("10_Acuerdo_de_Concejo_scan.pdf", "Acuerdo de concejo", [s_acta]),
              ("11_Correo_Correcciones.txt", "Correo del formulador con correcciones", ["Hola a todos. Dos correcciones a los documentos que envié:", "- En el archivo 08, el expediente técnico de la alternativa 1 cuesta S/ 74 800 y no S/ 72 500.",
                                                                                           "- En el informe situacional (04), en 2021 el CIAI atendió a 31 niñas y niños, no a 30."])]
LEEME = """Qué prueba: costa con dos alternativas costeadas, estipendios mensuales y anuales juntos, peligros con otros nombres, trimestres con celdas vacías, foto y acta escaneada.
Conflictos: población demandante efectiva (02: 96; 09: 104).
Fe de erratas: expediente técnico de la alternativa 1 (72 500 -> 74 800) y usuarios del año -5 (30 -> 31).
Sin dato: muro de contención, desarrollo cognitivo, riesgo de núcleos ejecutores y tercera alternativa."""
