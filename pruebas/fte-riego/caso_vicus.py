"""Caso 1: canal Vicús Alto (costa, Morropón – Piura). Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Canal de riego Vicús Alto – Chulucanas (costa)"
EN_LITROS = False
PROYECTO = "Mejoramiento del servicio de provisión de agua para riego en el canal Vicús Alto, distrito de Chulucanas, provincia de Morropón, departamento de Piura"
INSTITUCION, SISTEMAS = ('GOBIERNO REGIONAL', 'Gobierno Regional de Piura', 'Oficina de Estudios Agrarios', 'Ing. Rosaura Chiroque Nole'), 1
UP, CODIGO = "Sistema de riego Vicús Alto", "SR-20-0418"
_L = ("Piura", "Morropón", "Chulucanas")
ESTUDIO = [(*_L, "Vicús Alto"), (*_L, "Campanas Viejas"), (*_L, "Sol Naciente")]
INFLUENCIA = [(*_L, "Vicús Alto"), (*_L, "Campanas Viejas")]
CROQUIS = "imagen satelital y levantamiento con dron de la formuladora, 2026"
SUELOS = [("Franco arenoso", 4200000, "Suelo profundo, de buen drenaje, usado para limón y mango", "Estudio agrológico del proyecto"), ("Franco arcilloso", 2300000, "Suelo pesado de las partes bajas, dedicado al arroz", "Estudio agrológico del proyecto")]
CLIMA = (95, 25.4, 71, 340, "Senamhi, estación Alto Lindero")
ACCESO = "Se llega por la carretera Piura – Chulucanas (62 km asfaltados) y 9 km de trocha afirmada. La economía gira en torno al limón, el mango y el arroz que se venden en el mercado de Piura."
SERVICIOS = [("Agua potable", "Cubre al 71 % de las viviendas, con servicio de tres horas al día"), ("Energía eléctrica", "Conexión domiciliaria de la red en los dos caseríos"), ("Educación", "Una escuela primaria y un colegio secundario")]
RECURSOS = [("Mano de obra", "Jornaleros de la zona disponibles fuera de la campaña de limón"), ("Agregados", "Cantera de arena y piedra a 6 km de la obra")]
PELIGROS = {"Inundaciones": (1, "Sigrid, registro de emergencias 2017 y 2023", 0), "Movimientos en masa": (0, "Ingemmet, mapa de susceptibilidad", 0), "Lluvias intensas": (1, "Senamhi, avisos de El Niño costero", 0),
            "Helada": (0, "Senamhi, mapa de heladas", 0), "Sismos": (1, "IGP, mapa de zonificación sísmica", 1), "Sequías": (0, "ANA, boletín hidrológico", 0), "Tsunamis": (0, "Dirección de Hidrografía", 0), "Erosión": (0, "Ingemmet, mapa geológico", 0)}
FRECUENCIA = {"Inundaciones": (4, 3, "Sigrid 2026"), "Lluvias intensas": (5, 2, "Senamhi 2026"), "Sismos": (12, 1, "IGP 2026")}
INTENSIDAD = {"Inundaciones": ("De 1 a 3 meses", "Junta de usuarios"), "Lluvias intensas": ("De 1 a 3 semanas", "Junta de usuarios"), "Sismos": ("Solo por algunos días", "Defensa Civil")}
IMPACTO = {"Inundaciones": ("Sigrid, capa de zonas inundables", "La bocatoma y los primeros 600 m del canal quedan dentro de la zona inundable del río"), "Sismos": ("IGP, mapa sísmico", "Toda la zona está en la zona sísmica 4 del país")}
UBICACION = [(*_L, "Vicús Alto", 591240, 9436810), (*_L, "Campanas Viejas", 594105, 9434260)]
UPGEN = (642, 318, 0.021, "Resolución Directoral 0412-2025-ANA-AAA (tarifa 2026)", 0.95, 6.25)
PROCESOS = ("Toma rústica de enrocado que se pierde en cada avenida y capta de forma irregular", "Canal de tierra con filtraciones y taludes erosionados en 3 850 m", "Laterales de tierra sin compuertas, con reparto por turnos que no se cumple")
ACTIVOS = [("c", "Estructura de Captación (Bocatoma)", "RM 0494-2022-MIDAGRI", 0, "Barraje rústico deteriorado, sin compuertas operativas", "Reforzar el barraje y el muro de encauzamiento", ("15/03/2026", "C", "Reposición del enrocado tras la avenida de marzo", 18500, 1, 0, "No hay maquinaria propia", "Área técnica de la comisión de usuarios")),
           ("c", "Desarenador", "RM 0494-2022-MIDAGRI", 0, "Colmatado y con la compuerta de purga trabada", "Limpiar y cambiar la compuerta de purga", None),
           ("d", "Canal de conducción", "RM 0494-2022-MIDAGRI", 0, "Tramo de tierra de 3 850 m que pierde un tercio del agua", "Revestir con concreto los tramos con filtración", ("20/06/2026", "R", "Descolmatación manual y corte de maleza", 12400, 1, 1, "Falta cemento para resanes", "Tomeros del canal")),
           ("d", "Canal de conduccion - Obras de arte", "RM 0494-2022-MIDAGRI", 0, "Catorce pases y caídas con fisuras y socavación", "Reconstruir las obras de arte críticas", None),
           ("t", "Canal de distribución", "RM 0494-2022-MIDAGRI", 0, "Laterales de tierra de sección irregular", "Construir laterales revestidos", ("08/07/2026", "R", "Limpieza de laterales por faena", 6300, 0, 1, "El fondo se agotó en la emergencia", "Comité de canal"))]
PLAN = "Resolución de presidencia 009-2026 de la Junta de Usuarios"
VOLUMEN = [14850000, 13920000, 12100000, 13480000, 13210000]
_B, _C, _D = "Estructura de Captación (Bocatoma)", "Canal de conducción", "Canal de distribución"
EXPUESTOS = [(_B, {"Inundaciones": (1, 1), "Lluvias intensas": (1, 1), "Sismos": (1, 0)}, "Está en el cauce y recibe de lleno las avenidas"),
             (_C, {"Inundaciones": (1, 1), "Lluvias intensas": (1, 1), "Sismos": (1, 0)}, "Los primeros 600 m corren junto al río"),
             (_D, {"Inundaciones": (0, 0), "Lluvias intensas": (1, 1), "Sismos": (1, 0)}, "Se ubica en la terraza alta, fuera del alcance del río")]
MAPA = [(_B, 591240, 9436810), (_C, 592115, 9436020), (_D, 594105, 9434260)]
MAPA_FUENTE = "Visor Sigrid del Cenepred, consulta de octubre de 2026"
_f = lambda t, a, m, b: (t, a, m, b)  # noqa: E731
FRAGILIDAD = {"Inundaciones": [_f("Enrocado sin cemento ni cimentación", 2, "Solo se repara después de cada avenida", 2), _f("Canal de tierra sin revestir", 2, "Limpieza una vez al año", 1), _f("Laterales de tierra en zona alta", 1, "Limpieza por faenas de usuarios", 1)],
              "Lluvias intensas": [_f("Enrocado suelto que se desplaza", 2, "Atención solo en emergencia", 2), _f("Taludes de tierra erosionables", 2, "Limpieza anual de sedimentos", 1), _f("Secciones de tierra pequeñas", 2, "Faenas irregulares", 1)],
              "Sismos": [_f("Estructura baja y flexible", 1, "Sin inspección estructural", 1), _f("Canal enterrado de poca altura", 0, "Limpieza anual", 1), _f("Laterales de baja altura", 0, "Faenas de limpieza", 1)]}
RESILIENCIA = {"Inundaciones": ("Un solo técnico y sin maquinaria", 0, "No hay plan de respuesta ni brigadas", 0), "Lluvias intensas": ("Tomeros con experiencia empírica", 1, "Comité de emergencia sin funciones escritas", 0), "Sismos": ("Conocimiento básico de evacuación", 1, "Participan en simulacros del distrito", 1)}
DANOS = {("Inundaciones", _B): (1, 1, "Pérdida total del barraje rústico, S/ 95 000"), ("Inundaciones", _C): (600, 3850, "Colmatación y rotura de 600 m, S/ 210 000"), ("Lluvias intensas", _D): (350, 2400, "Erosión de taludes, S/ 42 000")}
MEDIDAS = "Muro de encauzamiento y dentellón en la bocatoma, canaletas de coronación junto al canal y protocolo de cierre de compuertas en avenidas."
EXP_CP = {_B: {"Inundaciones": (1, 0, "La captación debe seguir en el cauce"), "Lluvias intensas": (1, 0, "Se protege con muro de encauzamiento"), "Sismos": (1, 0, "Peligro regional")},
          _C: {"Inundaciones": (0, 0, "El trazo se aleja 40 m del río"), "Lluvias intensas": (1, 0, "Se agregan canaletas de coronación"), "Sismos": (1, 0, "Peligro regional")},
          _D: {"Inundaciones": (0, 0, "Fuera de la zona inundable"), "Lluvias intensas": (1, 0, "Laterales revestidos resisten la lluvia"), "Sismos": (1, 0, "Peligro regional")}}
FRAGILIDAD_CP = {"Inundaciones": [_f("Barraje de concreto armado con dentellón", 0, "Plan anual con fondo propio", 0), _f("Canal de concreto alejado del río", 0, "Limpieza semestral programada", 0), _f("Laterales revestidos", 0, "Limpieza semestral programada", 0)],
                 "Lluvias intensas": [_f("Muro de concreto que encauza el flujo", 0, "Inspección antes de cada verano", 0), _f("Concreto con canaleta de coronación", 0, "Limpieza semestral", 0), _f("Concreto simple con cunetas", 1, "Limpieza semestral", 0)],
                 "Sismos": [_f("Diseño con norma E.030", 0, "Inspección tras cada sismo", 0), _f("Juntas flexibles cada 3 m", 0, "Resane de juntas", 0), _f("Juntas flexibles cada 3 m", 0, "Resane de juntas", 0)]}
RESILIENCIA_CP = {"Inundaciones": ("Personal capacitado y equipado", 2, "Plan de respuesta aprobado y brigadas", 2), "Lluvias intensas": ("Personal capacitado en alerta temprana", 2, "Protocolo de cierre de compuertas", 2), "Sismos": ("Personal capacitado en inspección rápida", 2, "Simulacros semestrales", 1)}
DANOS_CP = {("Lluvias intensas", _B): (0.1, 1, "Resane menor del enrocado, S/ 8 000")}
MRR = [(_B, "Muro de encauzamiento de concreto ciclópeo", "Fragilidad", "Inundaciones", 86400), (_C, "Canaletas de coronación", "Fragilidad", "Lluvias intensas", 48000), ("Capacidades del personal de la U.P. ante la presencia de corte del servicio.", "Plan de respuesta y simulacros", "Resiliencia", "Inundaciones", 11000)]
POBLACION = (1336, "Rural", "Padrón de usuarios de la comisión y encuesta de 2026")
OTRA_POB = (83412, "Urbano-Rural", "INEI, proyección 2026")
AGENTES = [("Comisión de usuarios Vicús Alto", "Beneficiario", "Pierde agua en el canal y no puede cumplir los turnos", "Contar con riego seguro todo el año", "Asume la operación y el mantenimiento"),
           ("Gobierno Regional", "Cooperante", "Baja producción agrícola en el valle", "Ejecutar proyectos de riego en Morropón", "Financia y ejecuta la obra"),
           ("Administración Local del Agua - ALA", "Cooperante", "Conflictos por turnos de riego", "Ordenar el uso del agua", "Otorga la acreditación hídrica"),
           ("Propietarios ribereños", "Oponente", "Temen perder terreno por el nuevo trazo", "Recibir un trato justo por la franja", "Ceden el paso mediante acta")]
ENCUESTA = (96, {"Inundaciones": "El 82 % la considera el peligro más grave", "Lluvias intensas": "El 64 % recuerda daños en sus parcelas", "Sismos": "Solo el 21 % los percibe como amenaza al canal"}, "Los usuarios temen sobre todo a las avenidas del río, que ya cortaron el riego dos veces en diez años.")
_CI = ["Inadecuada infraestructura de derivación/captación.", "Inadecuada infraestructura de conducción.", "Inadecuada infraestructura de distribución.", "Débil organización de usuarios en la gestión.", "Deficiente operación y mantenimiento  del sistema de riego.", "Limitada capacidad de respuesta cuando se interrumpe el servicio."]
CAUSAS = [("Insuficiente disponibilidad de agua para riego", "El canal pierde 38 % del agua captada según el aforo de julio de 2026", _CI[:3]), ("Deficiente gestión de agua para riego", "La morosidad en el pago de la tarifa llega a 44 %", _CI[3:])]
EFECTOS = [("Bajo nivel de oferta de productos agrícolas al mercado.", "El rendimiento del limón es 22 % menor al promedio regional", [("Bajos ingresos de los productores agrarios.", "El ingreso neto familiar es de S/ 610 al mes"), ("Pérdida de capital de trabajo.", "El 31 % debe a cajas rurales")]),
           ("Disminución del grado de integración al mercado.", "Solo el 35 % vende directamente en Piura", [("Migración de la población a las ciudades.", "Los menores de 30 años son el 18 % del padrón")])]
ACCIONES = {"1.1": ("Reforzamiento Estructural", _B), "1.2": ("Adquisición", "Compuertas para estructura de derivación"), "2.1": ("Construcción", _C), "2.2": ("Reforzamiento Estructural", _C), "2.3": ("Construcción", "Canal de conduccion - Obras de arte"),
            "3.1": ("Construcción", _D), "3.2": ("Adquisición", "Compuertas para estructuras de distribución"), "4.1": ("Implementación", "Capacidades del usuario referente a la gestión de la U.P."),
            "5.1": ("Implementación", "Capacidades a los beneficiarios referente a la operación y mantenimiento."), "6.1": ("Implementación", "Capacidades del personal de la U.P. ante la presencia de corte del servicio.")}
ALTERNATIVAS = [("Canal nuevo revestido con concreto simple, bocatoma reforzada y laterales de concreto", ["1.1", "2.1", "2.3", "3.1"], ["1.2", "3.2", "6.1"], ["4.1", "5.1"]),
                ("Refuerzo del canal existente con mampostería de piedra, bocatoma reforzada y laterales de concreto", ["1.1", "2.2", "2.3", "3.1"], ["1.2", "3.2", "6.1"], ["4.1", "5.1"])]
_m = {"1.1": (1, 1, "und"), "2.3": (14, 14, "und"), "3.1": (6, 2400, "ml"), "1.2": (2, None, ""), "3.2": (22, None, ""), "6.1": (2, None, ""), "4.1": (4, None, ""), "5.1": (3, None, "")}
METAS = [{**_m, "2.1": (1, 3850, "ml")}, {**_m, "2.2": (1, 3850, "ml")}]
HORIZONTE = [(1, 20, 10), (1, 15, 10)]
OPTIMIZA = None
_T = ("Especificaciones técnicas", "Condiciones climáticas y físicas", "Disponibilidad de recursos")
TECNOLOGIA = [("c", _B, "Concreto armado", _T, "Resiste la socavación del río en avenidas"), ("d", _C, "Concreto simple", _T, "Los agregados están a 6 km y el suelo es estable"), ("d", "Canal de conduccion - Obras de arte", "Concreto armado", _T[:2], "Soporta el paso de maquinaria agrícola"),
              ("t", _D, "Concreto simple", _T[:1], "Permite secciones pequeñas de fácil mantenimiento")]
RESUMEN = [("Caudal de 0.95 m3/s para 642 ha", "Margen derecha del río, con trazo alejado 40 m", ["Concreto armado", "Concreto simple"], "Canal revestido de 3 850 m en funcionamiento", "Sección trapezoidal de 1.20 m de base y juntas cada 3 m", "Estudio topográfico, de suelos e hidrológico"),
           ("Caudal de 0.95 m3/s con el trazo actual", "Trazo actual del canal junto al río", ["Concreto armado", "Mampostería de piedra"], "Canal reforzado de 3 850 m en funcionamiento", "Mampostería de 0.20 m asentada con mortero", "Estudio topográfico y de canteras")]
_u = {"1.1": 412000, "2.3": 18400, "3.1": 295, "1.2": 9200, "3.2": 3650, "6.1": 5500, "4.1": 6400, "5.1": 7100}
_o = [96000, 214500, 246000, 45500]
COSTOS = [{"unit": {**_u, "2.1": 742}, "gg": .1, "util": .1, "igv": .18, "otros": _o, "mrr": [("Construcción", "Muro de encauzamiento", 1, 120, 720), ("Construcción", "Canal de conducción", 1, 600, 80)]},
          {"unit": {**_u, "2.2": 861}, "gg": .1, "util": .1, "igv": .18, "otros": _o, "mrr": [("Construcción", "Muro de encauzamiento", 1, 120, 720), ("Construcción", "Canal de conducción", 1, 600, 80)]}]
_a = {"1.1": (.4, .6), "2.1": (.1, .4, .35, .15), "2.2": (.1, .4, .35, .15), "2.3": (0, .3, .5, .2), "3.1": (0, 0, .5, .5), "1.2": (0, 0, 1), "3.2": (0, 0, .4, .6), "6.1": (0, 0, 0, 1), "4.1": (0, .5, 0, .5), "5.1": (0, 0, .5, .5), "m0": (0, 1), "m1": (0, 0, .5, .5)}
_a = {k: (*v, 0, 0, 0)[:4] for k, v in _a.items()}
_co = [(.25, .25, .25, .25), (1, 0, 0, 0), (0, .35, .35, .3), (0, 0, 0, 1)]
CRONOGRAMA = [(F(2027, 4, 1), "Trimestre", 4, _a, _co), (F(2027, 4, 1), "Trimestre", 4, _a, _co)]
APORTE = None
INICIO_OPERA = "abril de 2028"
OYM = [((21600, 14200, 9800, 3100, 12600), (26400, 11500, 7600, 2400, 15800))] * 2
REGION, FACTORES = "costa", (.80, .65, .62, .735, "diésel")
_c1 = (.42, .13, .10, .12, .18, .05)
_c2 = (.30, 0, .70, 0, 0, 0)
COMPOSICION = {"1.1": (.40, .18, .10, .12, .15, .05), "2.1": _c1, "2.3": _c1, "3.1": (.45, .08, .10, .12, .22, .03), "1.2": (.15, .80, 0, .05, 0, 0), "3.2": (.15, .80, 0, .05, 0, 0), "m0": (.48, .10, .08, .12, .20, .02), "m1": _c1, "6.1": _c2, "4.1": _c2, "5.1": _c2}
COMP_OYM = {"Mantenimiento – personal": (0, 0, .2, .3, .5, 0), "Mantenimiento – bienes": (.7, .2, 0, 0, 0, .1), "Mantenimiento – servicios": (.6, 0, .1, .1, .2, 0), "Mantenimiento – otros": (1, 0, 0, 0, 0, 0), "Operación": (.1, 0, .3, .2, .4, 0)}
SOST = {"tarifa": 0.028, "flujo": "La tarifa cubre todos los costos de operación y mantenimiento, de modo que el servicio se sostiene por sí mismo.",
        "medidas": [("La comisión de usuarios Vicús Alto, con un responsable técnico permanente", "Acta de compromiso"), ("El fondo de mantenimiento se deposita cada enero en cuenta propia", "Reglamento interno"), ("Convenio entre la junta y la comisión para supervisar la operación", "Convenio 2026"), ("Diez años operando el canal y contabilidad al día", "Informe del ALA")],
        "riesgos": [("Social", "Morosidad en el pago de la tarifa", "Media", "Alto", "Corte del turno y cobranza por campaña"), ("Ambiental", "Avenidas extraordinarias del río", "Media", "Alto", "Muro de encauzamiento y cierre de compuertas"), ("Operacionales", "Rotación de tomeros capacitados", "Baja", "Medio", "Capacitación anual y manual de operación")]}
_ue, _co_ = "Gerencia Regional de Infraestructura", "Comité de selección del gobierno regional"
PLAN_EJEC = {21: (F(2027, 4, 1), F(2027, 4, 10), _co_), 22: (F(2027, 4, 12), F(2027, 4, 20), _co_), 25: (F(2027, 5, 3), F(2027, 5, 7), _ue), 26: (F(2027, 5, 10), F(2027, 7, 9), _ue), 33: (F(2027, 8, 2), F(2028, 2, 25), _ue), 36: (F(2027, 7, 12), F(2027, 7, 20), _co_), 39: (F(2027, 7, 26), F(2027, 7, 30), _ue),
             40: (F(2027, 8, 2), F(2028, 2, 25), "Contratista"), 41: (F(2027, 10, 4), F(2028, 2, 18), "Consultor en capacitación"), 43: (F(2028, 2, 28), F(2028, 3, 10), _ue), 44: (F(2028, 3, 13), F(2028, 3, 24), _ue), 45: (F(2028, 3, 27), F(2028, 3, 31), _ue)}
DURACION = (1, 0)
PREVIAS = {("F", 0): "Libre disponibilidad de la franja con actas firmadas por 11 propietarios", ("F", 3): "Acreditación de disponibilidad hídrica en trámite ante el ALA", ("E", 3): "Autorización de obras en fuente natural por solicitar"}
MODALIDAD, FINANCIA, OPERADOR = 1, 2, "Comisión de Usuarios del Subsector Hidráulico Vicús Alto"
ACTA = ["Resolución Gerencial Regional N° 0231-2026-GRP-GRI", "Piura, 6 de noviembre de 2026. SE RESUELVE:",
        "ARTÍCULO 1.- Disponer que el proyecto del canal Vicús Alto se ejecute por administración indirecta – por contrata.",
        "ARTÍCULO 2.- Financiar la inversión con recursos por operaciones oficiales de crédito.",
        "ARTÍCULO 3.- Encargar la operación y el mantenimiento a la Comisión de Usuarios del Subsector Hidráulico Vicús Alto, que firmó el acta de compromiso el 19 de octubre de 2026.", "Regístrese, comuníquese y archívese."]
_K = [("Mango", .80, .95, .85, 60, 90, 120, 95)]
BALANCE = {"fuente": "Río Charanal", "cuenca": "Cuenca Piura", "lugar": (*_L, "Vicús Alto"), "utm": (591180, 9436905),
           "caudal": [2.10, 3.60, 4.80, 3.90, 2.60, 1.95, 1.62, 1.41, 1.28, 1.22, 1.25, 1.48],
           "estacion": ("Alto Lindero", 95, 5.12, 80.16), "metodo": "Hargreaves", "eto": [[27.1, 27.9, 27.6, 26.6, 25.0, 23.7, 22.9, 22.8, 23.3, 23.7, 24.4, 25.9], [68, 70, 72, 71, 72, 74, 74, 73, 71, 70, 69, 68]],
           "lluvia": [48, 96, 118, 41, 6, 1, 0, 0, 1, 3, 5, 21], "pe": ("Precipitación no considerada", "Alto Lindero", {}, "Como llueve casi solo de enero a abril y de forma irregular, la precipitación efectiva no se considera en el balance."),
           "sp": [("Arroz", "Enero", 185, 7100, 7600, 1.28), ("Citrico suelo con cobertura", "Enero", 210, 6900, 14200, .82), ("Mango", "Enero", 122, 5200, 12500, .74), ("Maíz grano", "Agosto", 125, 4300, 6100, 1.18)],
           "cp": [("Arroz", "Enero", 185, 7300, 9100, 1.28), ("Citrico suelo con cobertura", "Enero", 210, 7200, 18600, .82), ("Mango", "Enero", 122, 5400, 15800, .74), ("Maíz grano", "Agosto", 125, 4500, 7900, 1.18), ("Frijol castilla seco", "Agosto", 90, 2800, 1700, 3.60)],
           "eficiencia": [(.62, .92), (.70, .90), (.50, .50), (24, 24), (7, 7)], "kc": _K}
FUENTES = [("Sigrid (Cenepred)", "Registra inundaciones en 2017 y 2023 en el sector Vicús", "B32", {}), ("Senamhi, estación Alto Lindero", "La estación reporta lluvias diarias de hasta 96 mm en marzo de 2017", "B139", {"G117": "Alto Lindero"}),
           ("Ingemmet", "La zona tiene susceptibilidad baja a deslizamientos", "B251", {})]
INDICADORES = {"2.1": "3 850 m de canal revestido al primer año", "2.3": "14 obras de arte construidas al primer año", "3.1": "2 400 m de laterales revestidos al primer año", "4.1": "4 talleres de gestión con 80 % de asistencia", "5.1": "3 talleres de operación y mantenimiento realizados"}
CONCLUSIONES = ["Cierre de brechas: el proyecto recupera un sistema de riego que hoy funciona de forma inadecuada.", "Contribución al bienestar: el valor neto de la producción crece de forma sostenida y el VAN social es positivo.", "Sostenibilidad: la comisión de usuarios asume la operación y la tarifa cubre los costos.",
                "Juicio técnico: la información proviene de aforos, encuestas y entidades oficiales, por lo que es confiable."]
RECOMENDACIONES = ["Para el expediente técnico se recomienda ampliar los ensayos de suelo en los primeros 600 m del canal.", "Se recomienda aprobar el proyecto y continuar con la fase de ejecución.", "Variables críticas del costo: precio del cemento y distancia a la cantera.", "Condiciones que podrían afectar la sostenibilidad: morosidad de los usuarios y avenidas extraordinarias."]
CONFLICTOS = {"S3!E31": [318, 326], "S11!M23": [18400, 17900]}
CORRIGE = {"BAL!B28": 1.18, "VNP!C139": 8900}
PROHIBIDOS = {"BAL!B28": [1.28], "VNP!C139": [9100]}
DOCUMENTOS = [("01_Resumen_Ejecutivo_Vicus_Alto.pdf", "Resumen ejecutivo – canal de riego Vicús Alto", [s_general, s_balance, s_tecnico, s_marco, "La comisión de usuarios tiene 326 usuarios en el área del canal, según el resumen de la gerencia."]),
              ("02_Informe_de_Campo.docx", "Informe de campo: área de estudio y unidad productora", [s_fisico, s_unidad, s_activos, s_volumen]),
              ("03_Mantenimiento_y_Encuesta.xlsx", "Mantenimiento de activos, población e involucrados", [s_mantenimiento, s_involucrados]),
              ("04_Foto_Cuadro_de_Peligros.jpg", "Cuadro N° 4 – Peligros del área de estudio", [s_peligros]),
              ("05_Informe_de_Gestion_del_Riesgo.docx", "Informe de gestión del riesgo de desastres", [s_caracteriza, s_exposicion, s_vulnerabilidad, s_riesgo_proyecto, s_fuentes]),
              ("06_Arbol_de_Problemas.pptx", "Taller: árbol de problemas", [s_arbol]),
              ("07_Estudio_Agronomico.xlsx", "Estudio agronómico y balance hídrico", [s_clima_riego, s_cedula, s_economia]),
              ("08_Alternativas_y_Metas.docx", "Alternativas de solución y metas", [s_acciones, s_metas, "En la cotización de obras de arte cada pase vehicular (alternativa 1) figura con un costo unitario de S/ 17 900."]),
              ("09_Presupuesto_y_Cronograma.xlsx", "Presupuesto y cronograma", [s_presupuesto, s_cronograma]),
              ("10_OyM_Evaluacion_y_Sostenibilidad.pdf", "Operación, evaluación social, gestión y sostenibilidad", [s_oym, s_social, s_sostenibilidad, s_gestion]),
              ("11_Resolucion_scan.pdf", "Resolución Gerencial Regional", [s_acta]),
              ("12_Fe_de_Erratas.txt", "Fe de erratas", ["1. Resumen ejecutivo (documento 01): en los caudales mensuales del río Charanal, setiembre dice 1.28 m3/s; debe decir 1.18 m3/s.", "2. Estudio agronómico (documento 07): el rendimiento del arroz con proyecto dice 9 100 kg por ha; debe decir 8 900 kg por ha."])]
LEEME = """Qué prueba: caso completo de costa con dos alternativas, tres peligros, compuertas, un cultivo fuera del catálogo y otro que solo aparece con proyecto.
Conflictos: usuarios (02: 318; 01: 326) y costo unitario de las obras de arte (09: 18 400; 08: 17 900).
Fe de erratas: caudal de setiembre (1.28 -> 1.18) y rendimiento del arroz con proyecto (9 100 -> 8 900)."""
