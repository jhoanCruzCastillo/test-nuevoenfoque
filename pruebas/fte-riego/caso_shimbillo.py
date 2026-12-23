"""Caso 3: canal Shimbillo (selva, Rioja – San Martín), con una sola alternativa y documentos incompletos. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Canal de riego Shimbillo – Rioja (selva)"
EN_LITROS = True
PROYECTO = "Mejoramiento del servicio de provisión de agua para riego en el canal Shimbillo, distrito de Elías Soplín Vargas, provincia de Rioja, departamento de San Martín"
INSTITUCION, SISTEMAS = ('GOBIERNO LOCAL', 'Municipalidad Provincial de Rioja', 'Unidad Formuladora de Infraestructura', None), 1
UP, CODIGO = "Sistema de riego Shimbillo", None
_L = ("San Martín", "Rioja", "Elías Soplín Vargas")
ESTUDIO = INFLUENCIA = [(*_L, "Segunda Jerusalén")]
CROQUIS = "ortofoto municipal de 2025"
SUELOS = [("Arcilloso", 3900000, "Suelo de aguajal drenado, dedicado al arroz", "Estudio de suelos municipal")]
CLIMA = (872, 22.8, 83, 1510, "Senamhi, estación Rioja Sur")
ACCESO = "Se ubica junto a la carretera Fernando Belaunde Terry, a 14 km de Rioja. El arroz en cáscara se vende a los molinos de la zona."
SERVICIOS = [("Agua potable", "Red pública por horas"), ("Salud", "Un puesto de salud")]
RECURSOS = [("Hormigón", "Cantera del río a 11 km")]
PELIGROS = {"Inundaciones": (0, "Sigrid", 0), "Movimientos en masa": (0, "Ingemmet", 0), "Lluvias intensas": (1, "Senamhi", 0), "Sismos": (1, "IGP", 0), "Sequías": (0, "ANA", 0), "Erosión": (1, "Inspección de campo", 1)}
FRECUENCIA = {"Lluvias intensas": (1, 11, "Senamhi"), "Sismos": (8, 1, "IGP"), "Erosión": (2, 5, "Comisión de regantes")}
INTENSIDAD = {"Lluvias intensas": ("Solo por algunos días", "Comisión de regantes"), "Sismos": ("De 1 a 3 semanas", "IGP"), "Erosión": ("De 1 a 3 meses", "Comisión de regantes")}
IMPACTO = {}
UBICACION = [(*_L, "Segunda Jerusalén", 247310, 9337420)]
UPGEN = (390, 126, 0.009, "Resolución Directoral 0077-2024-ANA-AAA HUALLAGA", 0.78, 5.4)
PROCESOS = ("Toma directa sin barraje, con sacos de arena", "Canal de tierra con taludes caídos en 4 100 m", "Reparto de parcela a parcela")
ACTIVOS = [("c", "Estructura de Captación (Bocatoma)", "RM 0494-2022-MIDAGRI", 0, "No hay barraje fijo, solo sacos de arena", "Construir barraje fijo", None), ("d", "Canal de conducción", "RM 0494-2022-MIDAGRI", 0, "Taludes caídos y sección colmatada", "Revestir el canal", ("10/02/2026", "R", "Limpieza con retroexcavadora alquilada", 22500, 0, 0, "No hay maquinaria", "Comisión de regantes"))]
PLAN = None
VOLUMEN = [9120000, 8870000, 9340000, 9055000]
_B, _C = "Estructura de Captación (Bocatoma)", "Canal de conducción"
EXPUESTOS = [(_B, {"Lluvias intensas": (1, 1), "Sismos": (1, 0), "Erosión": (1, 1)}, "La toma se pierde en cada creciente"), (_C, {"Lluvias intensas": (1, 1), "Sismos": (1, 0), "Erosión": (1, 1)}, "Los taludes de tierra se socavan")]
MAPA = [(_B, 247310, 9337420)]
MAPA_FUENTE = "Visor Sigrid"
FRAGILIDAD = {"Lluvias intensas": [("Sacos de arena apilados", 2, "Reposición tras cada creciente", 2), ("Tierra sin revestir", 2, "Una limpieza al año", 1)], "Sismos": [("Sacos sueltos sin estructura", 0, "No aplica inspección", 1), ("Tierra compactada", 0, "Sin inspección", 1)], "Erosión": [("Fondo sin protección", 2, "Sin mantenimiento preventivo", 2), ("Taludes verticales", 2, "Una limpieza al año", 2)]}
RESILIENCIA = {"Lluvias intensas": ("Un tomero sin capacitación", 0, "Sin organización de respuesta", 0), "Sismos": ("Un tomero sin capacitación", 0, "Sin organización de respuesta", 0), "Erosión": ("Un tomero sin capacitación", 0, "Faenas cuando se corta el agua", 1)}
DANOS, DANOS_CP, MRR = {}, {}, []
MEDIDAS = "Barraje fijo con poza disipadora, enrocado de protección y canal revestido con borde libre de 0.30 m."
EXP_CP = {_B: {"Lluvias intensas": (1, 0, "Barraje fijo con aliviadero"), "Sismos": (1, 0, "Peligro regional"), "Erosión": (1, 0, "Poza disipadora y enrocado")}, _C: {"Lluvias intensas": (1, 0, "Borde libre mayor"), "Sismos": (1, 0, "Peligro regional"), "Erosión": (0, 0, "El revestimiento evita la socavación")}}
FRAGILIDAD_CP = {"Lluvias intensas": [("Barraje de concreto ciclópeo", 0, "Inspección trimestral", 0), ("Concreto simple", 0, "Dos limpiezas al año", 0)], "Sismos": [("Norma E.030", 0, "Inspección anual", 0), ("Juntas cada 3 m", 0, "Resane anual", 0)], "Erosión": [("Poza disipadora", 0, "Reposición de enrocado", 1), ("Canal revestido", 0, "Dos limpiezas al año", 0)]}
RESILIENCIA_CP = {"Lluvias intensas": ("Dos tomeros capacitados", 2, "Brigada de riego formada", 1), "Sismos": ("Dos tomeros capacitados", 2, "Brigada de riego formada", 1), "Erosión": ("Dos tomeros capacitados", 2, "Brigada de riego formada", 1)}
POBLACION = (529, "Rural", "Padrón de regantes 2025")
OTRA_POB = None
AGENTES = [("Comisión de regantes Shimbillo", "Beneficiario", "Pierde la toma en cada creciente", "Tener agua para dos campañas de arroz", "Opera y mantiene el canal"), ("Empresa privada (Obras por Impuestos)", "Cooperante", "Baja calidad del arroz que compra", "Mejorar su proveeduría", "Financia y ejecuta la obra")]
ENCUESTA = None
CAUSAS = [("Insuficiente disponibilidad de agua para riego", "El caudal cae a la mitad cuando se pierde la toma", ["Inadecuada infraestructura de derivación/captación.", "Inadecuada infraestructura de conducción."]), ("Deficiente gestión de agua para riego", "El 60 % de los usuarios no paga la tarifa", ["Deficiente operación y mantenimiento  del sistema de riego."])]
EFECTOS = [("Bajo nivel de oferta de productos agrícolas al mercado.", "Solo se logra una campaña completa de arroz", [("Bajos ingresos de los productores agrarios.", "El 47 % alquila su parcela")])]
ACCIONES = {"1.1": ("Construcción", "Barraje fijo"), "1.2": ("Construcción", "Muro de encauzamiento"), "2.1": ("Remodelación", _C), "2.2": ("Construcción", "Canal de conducción - Aforador"), "3.1": ("Implementación", "Capacidades al personal responsable de la U.P. en operación y mantenimiento.")}
ALTERNATIVAS = [("Barraje fijo y canal revestido con concreto simple", ["1.1", "1.2", "2.1", "2.2"], [], ["3.1"])]
METAS = [{"1.1": (1, 1, "und"), "1.2": (2, 140, "ml"), "2.1": (1, 4100, "ml"), "2.2": (3, 3, "und"), "3.1": (4, None, "")}]
HORIZONTE = [(1, 20, 10)]
OPTIMIZA = None
TECNOLOGIA = [("c", "Barraje fijo", "Concreto ciclópeo", ("Condiciones climáticas y físicas",), "Hay piedra grande en el río"), ("d", _C, "Concreto simple", ("Disponibilidad de recursos",), "Se puede vaciar en paños")]
RESUMEN = [("Caudal de 780 l/s para 390 ha", "Trazo actual del canal", ["Concreto ciclópeo", "Concreto simple"], "Barraje y canal de 4 100 m operativos", "Sección trapezoidal con talud 1:1", "Topografía y estudio hidrológico")]
COSTOS = [{"unit": {"1.1": 338000, "1.2": 1650, "2.1": 688, "2.2": 7400, "3.1": 6200}, "gg": .1, "util": .1, "igv": 0, "otros": [62000, 148000, 171000, 29000]}]
_a = {"1.1": (0, .5, .5), "1.2": (0, 0, .4, .6), "2.1": (0, .1, .2, .2, .2, .2, .1), "2.2": (0, 0, 0, 0, 0, .5, .5), "3.1": (0, 0, 0, 0, .25, .25, .25, .25)}
CRONOGRAMA = [(F(2027, 6, 1), "Mes", 8, {k: (*v, *[0] * 8)[:8] for k, v in _a.items()}, [(.125,) * 8, (1, *[0] * 7), (0, .15, .15, .15, .15, .15, .15, .1), (*[0] * 7, 1)])]
APORTE = None
INICIO_OPERA = "febrero de 2028"
OYM = [((7200, 26500, None, None, 6000), (14400, 11800, 5200, None, 9600))]
REGION, FACTORES = "selva", (.80, .61, .50, .735, "diésel")
_c = (.40, .12, .10, .12, .20, .06)
COMPOSICION = {"1.1": _c, "1.2": _c, "2.1": _c, "2.2": (.35, .40, .10, .10, .05, 0), "3.1": (.2, 0, .8, 0, 0, 0)}
COMP_OYM = {"Mantenimiento – personal": (0, 0, .2, .2, .6, 0), "Mantenimiento – bienes": (.6, .2, 0, 0, 0, .2), "Mantenimiento – servicios": (.7, 0, .1, .2, 0, 0), "Mantenimiento – otros": (0,) * 6, "Operación": (.1, 0, .3, .2, .4, 0)}
SOST = {"tarifa": 0.014, "flujo": "Con 85 % de cobranza la tarifa cubre todos los costos anuales.", "medidas": [("La comisión de regantes con dos tomeros rentados", "Acta de compromiso"), ("La tarifa se cobra en el molino al vender el arroz", "Convenio con molinos"), ("Convenio entre comisión y molinos", "Convenio con molinos"), ("La comisión tiene cuatro años de gestión", "Libro de actas")],
        "riesgos": [("Mercado", "Caída del precio del arroz", "Media", "Alto", "Contratos de venta anticipada")]}
_e = "Empresa privada"
PLAN_EJEC = {26: (F(2027, 6, 1), F(2027, 6, 30), _e), 40: (F(2027, 7, 1), F(2027, 12, 31), _e), 41: (F(2027, 10, 1), F(2028, 1, 28), _e), 44: (F(2028, 1, 3), F(2028, 1, 31), _e)}
DURACION = (0, 8)
PREVIAS = {("F", 3): "Autorización del ANA en trámite"}
MODALIDAD, FINANCIA, OPERADOR = 4, 3, "Comisión de Regantes Shimbillo"
ACTA = ["ACTA DE ASAMBLEA Y CONVENIO", "Segunda Jerusalén, 4 de setiembre de 2026.", "El proyecto se ejecutará mediante OBRAS POR IMPUESTOS (administración indirecta – Ley 29230).", "La fuente de financiamiento es DONACIONES Y TRANSFERENCIAS.", "La Comisión de Regantes Shimbillo operará y mantendrá el sistema."]
BALANCE = {"fuente": "Río Shimbillo", "cuenca": "Cuenca Mayo", "lugar": (*_L, "Segunda Jerusalén"), "utm": (247290, 9337455), "caudal": [1.62, 1.75, 2.10, 1.95, 1.54, 1.22, .98, .86, .91, 1.13, 1.38, 1.51],
           "estacion": ("Rioja Sur", 872, 6.08, 77.17), "metodo": "Tanque Evaporimetro", "tanque": .75, "eto": [[4.2, 4.1, 3.9, 3.7, 3.6, 3.5, 3.9, 4.4, 4.6, 4.5, 4.4, 4.3]],
           "lluvia": [138, 152, 181, 158, 112, 78, 66, 71, 109, 151, 148, 146], "pe": ("Precipitación Confiable", "Rioja Sur", {}, "La precipitación efectiva es la precipitación confiable de la FAO."),
           "sp": [("Arroz", "Enero", 240, 5900, 5600, 1.12), ("Maíz grano", "Julio", 150, 3300, 3900, .98)], "cp": [("Arroz", "Enero", 240, 6300, 7500, 1.12), ("Arroz", "Julio", 150, 6300, 7100, 1.12), ("Vainita", "Julio", 30, 4100, 5200, 1.90)],
           "eficiencia": [(.58, .90), (.72, .85), (.40, .40), (24, 24), (5, 5)], "kcm_sp": {"Arroz": [1.05, 1.10, 1.20, 1.10, .95, None, None, None, None, None, None, None]}, "kcm_cp": {}}
FUENTES = [("Senamhi, mapas hidrometeorológicos", "Clasifica la zona como de lluvias abundantes todo el año", "B112", {})]
INDICADORES = {"2.1": "4 100 m de canal revestido a los siete meses"}
CONCLUSIONES = ["Cierre de brechas: se recupera un sistema de riego.", "Contribución al bienestar: se pasa a dos campañas de arroz.", "Sostenibilidad: la tarifa se cobra en los molinos."]
RECOMENDACIONES = ["Completar el aforo del río en setiembre y octubre.", "Aprobar el proyecto."]
CONFLICTOS = {"S11!M21": [338000, 352000]}
CORRIGE = {"S8!K90": 150}
PROHIBIDOS = {"S8!K90": [140], "S3!J16": ["SR-20-0418"]}
DOCUMENTOS = [("01_Memoria_Descriptiva.pdf", "Memoria descriptiva – canal Shimbillo", [s_general, s_fisico, s_unidad, s_activos, s_mantenimiento, s_volumen, s_involucrados, s_tecnico]), ("02_Planilla_Peligros.csv", "Peligros y riesgo", [s_peligros, s_caracteriza, s_exposicion, s_vulnerabilidad, s_riesgo_proyecto, s_fuentes]),
              ("03_Arbol_y_Alternativa.pptx", "Problema, acciones y metas", [s_arbol, s_acciones, s_metas]), ("04_Balance_Hidrico.xlsx", "Balance hídrico y economía agrícola", [s_balance, s_clima_riego, s_cedula, s_economia]),
              ("05_Costos.docx", "Costos, cronograma y evaluación", [s_presupuesto, s_cronograma, s_oym, s_social, s_gestion]), ("06_Sostenibilidad_y_Marco.docx", "Sostenibilidad y marco lógico", [s_sostenibilidad, s_marco, "La cotización más reciente del barraje fijo es de S/ 352 000 por unidad (costo unitario directo)."]),
              ("07_Acta_scan.pdf", "Acta de asamblea", [s_acta]), ("08_Nota_de_Correccion.txt", "Nota de corrección", ["En el documento 03 (Problema, acciones y metas), la longitud total de los muros de encauzamiento es de 150 ml, no de 140 ml."])]
LEEME = """Qué prueba: selva, una sola alternativa, Obras por Impuestos, exoneración del IGV, cronograma mensual, duración menor de un año, tanque evaporímetro con un solo
coeficiente, precipitación confiable, Kc mensual del estudio y pocos documentos.
Conflicto: costo unitario del barraje fijo (05: 338 000; 06: 352 000).  Fe de erratas: longitud de los muros (140 -> 150 ml).
Sin dato: código, otra población, encuesta, área de impacto, daños y medidas de riesgo con costo, volumen de hace cinco años y alternativa 2 (todo queda vacío)."""
