"""Caso 3: creación rural pequeña en el río Vilcanota (Lamay – Cusco), con cultivos en toneladas y documentos en prosa. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Defensa ribereña de Huayllafara – Lamay (creación rural, dos alternativas)"
PROYECTO = "Creación del servicio de protección en riberas de río vulnerables ante el peligro de inundación en el río Vilcanota, comunidad campesina de Huayllafara, distrito de Lamay, provincia de Calca, departamento de Cusco"
NATURALEZA = "Creación"
INSTITUCION = ('GOBIERNO LOCAL', 'Municipalidad Distrital de Lamay', 'Unidad Formuladora de la Subgerencia de Obras', 'Arq. Nilda Huamán Ccori')
PUNTOS = 1
TEXTO_BRECHA = "Con el proyecto se atiende un punto crítico en ribera de río, el de Huayllafara."
_L = ("Cusco", "Calca", "Lamay")
ESTUDIO = [(*_L, "Huayllafara"), (*_L, "Poques")]
INFLUENCIA = [(*_L, "Huayllafara")]
CROQUIS = "Plano de inundación del estudio hidráulico de 2026"
SUELOS = [("Limo arenoso", 730000, "Llanura agrícola de fondo de valle, muy fértil", "Calicatas de junio de 2026")]
CLIMA = (2941, 14.1, 66, 560, "Senamhi, estación Calca")
ACCESO = "Carretera asfaltada Cusco – Pisac – Lamay (46 km). Los comuneros siembran maíz blanco y hortalizas para el mercado de Calca y atienden restaurantes de cuy al pie de la vía."
SERVICIOS = [("Agua entubada", "Sistema por gravedad a cargo de la JASS"), ("Transporte", "Combis cada quince minutos entre Calca y Pisac")]
RECURSOS = [("Bolonería de río", "Playas del Vilcanota a 700 m"), ("Mano de obra comunal", "Noventa comuneros inscritos")]
PELIGROS = {"Inundaciones": ("Crecida de enero de 2010 con 1.8 m de agua en las chacras", "Estudio hidráulico de 2026"), "Lluvias intensas": ("Lluvias de enero de 2010 y febrero de 2024", None), "Helada": ("Heladas cada junio en la parte alta", "Senamhi, mapa de heladas"), "Sismos": (None, "IGP, mapa de intensidades"), "Erosión": ("La ribera retrocedió 11 m en catorce años", None)}
FRECUENCIA = {"Inundaciones": ("M", "A", "Municipalidad 2026"), "Lluvias intensas": ("A", "M", "Senamhi 2024"), "Helada": ("X", "B", "Senamhi 2024"), "Sismos": ("B", "A", "IGP 2024"), "Erosión": ("A", "A", "Municipalidad 2026")}
PREGUNTAS = {0: (0, "Las viviendas están en la parte alta"), 2: (1, "Un 15 % del dique, unos S/ 700 000"), 3: (1, "Unos dos meses hasta reponer el tramo")}
UPS = [("I.E. 50178 de Huayllafara", (187420, 8521340, 2938.6, 1999, "Municipalidad Distrital de Lamay", "Cuatro aulas de adobe reforzado", "S-0+350", 2939.9), ("Está a 70 m de la ribera", "A"), ("Adobe sin sobrecimiento impermeable", "A"), ("La brigada hizo un simulacro en 2025", "M"), "Humedecimiento y caída de muros", "AA"),
       ("Canal Huayllafara", (187388, 8521295, 2937.9, 2006, "Plan Meriss Inka", "Canal de concreto de 1.7 km", "S-0+410", 2939.7), ("La toma está en la misma ribera", "A"), ("Concreto simple con juntas abiertas", "M"), ("El comité de riego limpia en dos días", "M"), "Colmatación de la toma y 260 m de canal", "MM")]
SIN_DEFENSA = "La comunidad nunca tuvo una defensa ribereña: solo hileras de sauces que el río se llevó en 2010."
POBLACION = (684, 171, "Rural", "Padrón comunal 2026")
OTRA_POB = None
AGENTES = [("Comunidad campesina de Huayllafara", "Comunidades  Nativas y Campesinas", "Beneficiario", "El río se lleva las chacras", "Conservar sus tierras", "Aporta noventa jornales de faena"), ("Municipalidad Distrital de Lamay", "Municipalidad Distrital", "Cooperante", "Atiende la emergencia sin maquinaria", "Terminar la obra en 2027", "Ejecuta y mantiene la obra")]
PROBLEMA = "Unidades Productoras en riesgo frente a inundaciones"
CAUSAS = [("Desbordes del agua del río.", "La ribera es más baja que la crecida de diez años", ["Insuficiente estabilidad de taludes de las riberas de los cauces por procesos de erosión y socavación."]), ("Baja resiliencia en las Unidades Productoras", "Nadie avisa cuando sube el río", ["Conocimiento inoportuno del peligro.", "Usuarios de los servicios no están organizados."])]
EFECTOS = [("Daños a otros bienes y servicios privados", "En 2010 se perdieron 38 ha de maíz", [("Interrupción de actividades económicas privadas.", "Una campaña completa sin ingresos")])]
ACCIONES = {"1.1": ("Construcción", "Dique de protección"), "1.2": ("Construcción", "Espigón"), "2.1": ("Implementación", "Capacidades de la población referente al peligro de inundaciones"), "3.1": ("Implementación", "Grupo de trabajo de gestión de riesgos de desastres")}
ALTERNATIVAS = [("Dique de material propio revestido con bolonería", ["1.1"], ["2.1", "3.1"], []), ("Batería de espigones de gaviones", ["1.2"], ["2.1", "3.1"], [])]
TECNOLOGIA = [("Dique de protección", "Material propio", ("Disponibilidad de recursos",), "El río ofrece bolonería suficiente a 700 m"), ("Espigón", "Gaviones", ("Especificaciones técnicas", "Disponibilidad de recursos"), "Aleja la corriente de la ribera")]
MEDIDAS = "Se revestirá la cara húmeda con bolonería asentada y se sembrarán sauces detrás del dique."
RESUMEN = [("Caudal de 790 m3/s con retorno de 50 años", "Margen izquierda frente a la comunidad", ["Material propio"], "Dique de 1 180 m", "Corona de 4 m y altura de 2.9 m", "Hidráulica y calicatas"), ("Caudal de 790 m3/s con retorno de 50 años", "Margen izquierda frente a la comunidad", ["Gaviones"], "24 espigones", "Espigones de 14 m cada 50 m", "Hidráulica")]
HORIZONTE = [(1, 25, 30), (1, 15, 30)]
DEMANDA = 2
OFERTA = None
METAS = [{"1.1": (1, 1180, "ml"), "2.1": (3, None, ""), "3.1": (1, None, "")}, {"1.2": (24, 336, "ml"), "2.1": (3, None, ""), "3.1": (1, None, "")}]
COSTOS = [{"unit": {"1.1": 3390.5, "2.1": 4200, "3.1": 9800}, "gg": .09, "util": 0, "igv": 0, "otros": [72000, 146000, 168000, 25000]}, {"unit": {"1.2": 14350, "2.1": 4200, "3.1": 9800}, "gg": .09, "util": 0, "igv": 0, "otros": [72000, 158000, 181000, 25000]}]
_i = {"2.1": (0, 0, 1, 0), "3.1": (0, 0, 0, 1)}
_co = [(.25,) * 4, (1, 0, 0, 0), (0, .4, .4, .2), (0, 0, 0, 1)]
CRONOGRAMA = [(F(2027, 5, 3), "Bimestre", 4, {"1.1": (0, .4, .45, .15), **_i}, _co), (F(2027, 5, 3), "Bimestre", 4, {"1.2": (0, .35, .45, .2), **_i}, _co)]
APORTE = 40500
INICIO_OPERA = "febrero de 2028"
OYM = [(None, (9000, 7200, 4800, None)), (None, (9000, 15600, 4800, None))]
REGION, FACTORES = "sierra", (.79, .60, .42, .672, "diésel B5")
_g = (.25, 0, .75, 0, 0, 0)
COMPOSICION = {"1.1": (.12, .18, .06, .14, .3, .2), "1.2": (.2, .34, .06, .12, .2, .08), "2.1": _g, "3.1": _g}
COMP_OYM = {"Personal": (0, 0, 0, .25, .75, 0), "Bienes": (.8, .2, 0, 0, 0, 0), "Servicios": (.5, 0, 0, .5, 0, 0)}
EVITADOS = {"toneladas": True, "sectores": [("Pampa Huayllafara", 38, .5, 12600, 11400)], "danos": .9, "divisa": 1.08, "cultivos": [("Maíz blanco gigante", 46, 5400, 4.8, 9300, 8200), ("Cebolla", 12, 26000, .95, 13900, 12500)],
            "ups": {UPS[0][0]: (640000, 0, 21000), UPS[1][0]: (0, 118000, 6500)}, "otros": []}
BENEFICIOS = ["Costo evitado por reducción interrupción de ingresos económicos en la población", "Costo evitado por recuperación (reconstrucción) de la Unidad Productora"]
_ue = "Subgerencia de Obras"
_pl = {26: (F(2027, 5, 3), F(2027, 6, 30), "Consultor externo"), 33: (F(2027, 7, 5), F(2027, 12, 17), "Supervisor externo"), 40: (F(2027, 7, 5), F(2027, 12, 10), _ue), 41: (F(2027, 9, 6), F(2027, 12, 17), "Oficina de Defensa Civil"), 44: (F(2027, 12, 20), F(2027, 12, 31), _ue)}
PLAN_EJEC = [_pl, _pl]
DURACION = [(0, 8), (0, 8)]
PREVIAS = {("F", 0): "La comunidad cedió la franja con acta de asamblea"}
MODALIDAD, FINANCIA, OPERADOR = 0, 3, "Municipalidad Distrital de Lamay, con apoyo de la comunidad"
SOST = [("La Subgerencia de Obras inspeccionará el dique cada abril", "Resolución de alcaldía"), ("El presupuesto anual incluye el mantenimiento", "Informe de presupuesto"), ("Acuerdo de faenas con la comunidad", "Acta comunal"), ("La municipalidad mantiene la maquinaria del distrito", "Inventario de equipos")]
RIESGOS = [("Ambiental", "Crecida extraordinaria antes de terminar", "Media", "Alto", "Cerrar el dique antes de diciembre"), ("Operacionales", "Falta de operador para la maquinaria", "Baja", "Bajo", "Capacitar a dos operadores")]
CONCLUSIONES = ["Cierre de brechas: se atiende el punto crítico de Huayllafara.", "Contribución al bienestar: 171 familias conservan sus tierras de cultivo.", "Sostenibilidad: la comunidad aporta faenas cada año.", "Juicio técnico: el caudal de diseño se tomó de la estación Pisac."]
RECOMENDACIONES = ["Ejecutar la obra en la temporada seca.", "Inscribir la cesión de la franja en registros públicos."]
CONFLICTOS = {}
CORRIGE = {}
PROHIBIDOS = {"CEV!E28": [5.4], "CEV!E29": [26]}
_acuerdo = f"La obra se ejecutará por administración directa y se financiará con una donación de la cooperación suiza (donaciones y transferencias). La operación y mantenimiento estará a cargo de la {OPERADOR}."


def s_acuerdo(c, D, E):
    D.p(_acuerdo)
    E.pon("S9", {"XFD151": True, "XFD214": True, "B204": inicio(c.OPERADOR, 3)})
    E.vacio("S9", "XFD", [152, 153, 154, 155, 211, 212, 213, 215])


DOCUMENTOS = [("01_Memoria_Descriptiva.docx", "Memoria descriptiva: defensa ribereña de Huayllafara", [s_general, s_fisico, s_sin_defensa, s_peligros, s_frecuencia, s_ups, s_involucrados, s_arbol, s_acciones, s_tecnico, s_horizonte, s_metas]),
              ("02_Costos_y_Cronograma.xlsx", "Costos y cronograma", [s_presupuesto, s_cronograma, s_mantenimiento, s_evitados, s_evitados_up]), ("03_Evaluacion_y_Gestion.pdf", "Evaluación y gestión", [s_social, s_beneficios, s_gestion, s_acuerdo, s_sostenibilidad, s_conclusiones])]
LEEME = """Qué prueba: creación rural con solo tres documentos, dos alternativas, rendimientos en toneladas (la ficha pide kg), administración directa sin utilidad ni IGV, aporte de beneficiarios y financiamiento por donación.
Sin dato: defensa previa (sección 3), otros involucrados, oferta sin proyecto, mantenimiento sin proyecto y otros costos evitados."""
