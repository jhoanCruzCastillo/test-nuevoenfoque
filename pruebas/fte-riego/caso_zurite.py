"""Caso 2: canal Qoriyacu (sierra, Anta – Cusco), por administración directa. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Canal de riego Qoriyacu – Zurite (sierra)"
EN_LITROS = True
PROYECTO = "Mejoramiento del servicio de provisión de agua para riego en el sistema Qoriyacu, distrito de Zurite, provincia de Anta, departamento de Cusco"
INSTITUCION, SISTEMAS = ('GOBIERNO LOCAL', 'Municipalidad Distrital de Zurite', 'Unidad Formuladora de Desarrollo Económico', 'Econ. Hilario Quispe Ttito'), 1
UP, CODIGO = "Sistema de riego Qoriyacu", None
_L = ("Cusco", "Anta", "Zurite")
ESTUDIO = [(*_L, "Tambo Real Alto"), (*_L, "San Nicolás de Bari")]
INFLUENCIA = [(*_L, "Tambo Real Alto")]
CROQUIS = "carta nacional 27-r y GPS diferencial"
SUELOS = [("Franco", 1850000, "Suelo oscuro con buena materia orgánica, apto para papa y haba", "Análisis de suelos 2026"), ("Franco arcilloso", 960000, "Suelo pesado de la pampa, con pastos", "Análisis de suelos 2026"), ("Pedregoso", 310000, "Laderas con afloramiento rocoso", "Análisis de suelos 2026")]
CLIMA = (3398, 11.2, 63, 790, "Senamhi, estación Pampa Zurite")
ACCESO = "Carretera asfaltada Cusco – Izcuchaca – Zurite (44 km) y camino de herradura de 3 km hasta la toma. Los productores venden papa, haba y cebada en la feria dominical de Izcuchaca."
SERVICIOS = [("Agua potable", "Sistema por gravedad administrado por la JASS"), ("Energía eléctrica", "Cobertura de 93 % de las viviendas")]
RECURSOS = [("Piedra y arena", "Lecho de la quebrada a 1.5 km de la obra"), ("Mano de obra comunal", "Cien comuneros disponibles por faena entre mayo y agosto"), ("Agua para construcción", "Manante Qoriyacu, de caudal permanente")]
PELIGROS = {"Inundaciones": (0, "Sigrid", 0), "Movimientos en masa": (1, "Ingemmet, boletín 74 de la región Cusco", 1), "Lluvias intensas": (1, "Senamhi, umbrales de lluvia", 0), "Helada": (1, "Senamhi, atlas de heladas", 0), "Nevadas": (0, "Senamhi", 0), "Friaje": (0, "Senamhi", 0),
            "Sismos": (1, "IGP, catálogo sísmico", 0), "Sequías": (0, "ANA", 0), "Incendios forestales": (0, "Serfor, reporte de focos de calor", 1), "Vientos fuertes": (0, "Senamhi", 0)}
FRECUENCIA = {"Movimientos en masa": (3, 4, "Ingemmet 2025"), "Lluvias intensas": (2, 6, "Senamhi 2026"), "Helada": (1, 11, "Senamhi 2026"), "Sismos": (10, 1, "IGP 2026")}
INTENSIDAD = {"Movimientos en masa": ("Por más de 3 meses", "Comité de riego"), "Lluvias intensas": ("De 1 a 3 semanas", "Comité de riego"), "Helada": ("Solo por algunos días", "Comité de riego"), "Sismos": ("De 1 a 3 semanas", "Indeci")}
IMPACTO = {"Movimientos en masa": ("Ingemmet, mapa de susceptibilidad", "Entre las progresivas 0+900 y 1+350 el canal cruza una ladera inestable")}
UBICACION = [(*_L, "Tambo Real Alto", 801560, 8512340)]
UPGEN = (268, 214, 0.012, "Resolución Administrativa 118-2025-ANA-ALA CUSCO", 0.34, 4.18)
PROCESOS = ("Bocatoma de piedra con mortero que filtra por la base", "Canal de mampostería fisurado en 2 960 m", "Reparto en tierra con tomas de champa")
ACTIVOS = [("c", "Estructura de Captación (Bocatoma)", "RM 0494-2022-MIDAGRI", 0, "Filtración por la base y compuerta oxidada", "Reconstruir solado y cambiar compuerta", ("12/05/2026", "P", "Resane de mortero en el solado", 3400, 0, 1, "No hay presupuesto para cemento", "Comité de riego Qoriyacu")),
           ("d", "Canal de conducción", "RM 0494-2022-MIDAGRI", 0, "Fisuras y asentamientos en 2 960 m", "Remodelar con concreto armado los tramos inestables", ("02/08/2026", "R", "Escarda y limpieza por faena comunal", 1900, 1, 1, "Ninguna", "Comité de riego Qoriyacu")),
           ("t", "Reservorio", "RM 0494-2022-MIDAGRI", 0, "Geomembrana rota, pierde la mitad del agua", "Cambiar geomembrana y válvulas", None),
           ("g", "Capacidades del usuario referente a la gestión de la U.P.", "Ley 29338", 0, "Los turnos se fijan de palabra y sin registro", "Capacitar en gestión y padrón de usuarios", None)]
PLAN = None
VOLUMEN = [4120000, 3985000, 4210000, 3640000, 3890000]
_B, _C = "Estructura de Captación (Bocatoma)", "Canal de conducción"
EXPUESTOS = [(_B, {"Movimientos en masa": (0, 0), "Lluvias intensas": (1, 1), "Helada": (1, 0), "Sismos": (1, 0)}, "Se asienta en roca firme de la quebrada"), (_C, {"Movimientos en masa": (1, 1), "Lluvias intensas": (1, 1), "Helada": (1, 0), "Sismos": (1, 0)}, "Cruza la ladera inestable entre 0+900 y 1+350")]
MAPA = [(_B, 801560, 8512340), (_C, 802010, 8511480)]
MAPA_FUENTE = "Geocatmin de Ingemmet y visita de campo"
FRAGILIDAD = {"Movimientos en masa": [("Piedra con mortero sobre roca", 1, "Resane cada año", 1), ("Mampostería fisurada en ladera", 2, "Solo limpieza por faena", 2)], "Lluvias intensas": [("Solado con filtración", 2, "Resane cada año", 1), ("Bordes bajos que rebosan", 2, "Solo limpieza por faena", 2)],
              "Helada": [("Mortero pobre que se descascara", 1, "Sin curado ni sellado", 1), ("Juntas abiertas por congelamiento", 2, "Sin sellado de juntas", 2)], "Sismos": [("Muros bajos sin refuerzo", 1, "Sin inspección", 1), ("Mampostería sin refuerzo", 1, "Sin inspección", 1)]}
RESILIENCIA = {"Movimientos en masa": ("Comuneros sin equipos", 0, "No existe plan de contingencia", 0), "Lluvias intensas": ("Limpieza rápida por faena", 1, "Avisos por radio comunal", 1), "Helada": ("Sin técnica de sellado", 0, "Sin protocolo", 0), "Sismos": ("Comuneros con primeros auxilios", 1, "Simulacro anual", 1)}
DANOS = {("Movimientos en masa", _C): (450, 2960, "Pérdida de 450 m de canal, S/ 268 000")}
MEDIDAS = "Sección cerrada de concreto armado y zanjas de coronación en la ladera inestable, además de aditivo incorporador de aire contra las heladas."
EXP_CP = {_B: {"Movimientos en masa": (0, 0, "Apoyada en roca firme"), "Lluvias intensas": (1, 0, "Aliviadero lateral de seguridad"), "Helada": (1, 0, "Concreto con aire incorporado"), "Sismos": (1, 0, "Diseño sismorresistente")},
          _C: {"Movimientos en masa": (1, 0, "No hay otro trazo posible, se cierra la sección"), "Lluvias intensas": (1, 0, "Se eleva el borde libre"), "Helada": (1, 0, "Juntas con sellante elástico"), "Sismos": (1, 0, "Diseño sismorresistente")}}
FRAGILIDAD_CP = {"Movimientos en masa": [("Concreto armado anclado a roca", 0, "Plan anual del comité", 0), ("Canal cerrado de concreto armado", 1, "Inspección mensual de la ladera", 0)], "Lluvias intensas": [("Solado nuevo con aliviadero", 0, "Limpieza de rejilla semanal", 0), ("Borde libre de 0.25 m", 0, "Limpieza trimestral", 0)],
                 "Helada": [("Concreto con aditivo", 0, "Sellado anual", 0), ("Concreto con aditivo y juntas selladas", 0, "Sellado anual", 1)], "Sismos": [("Norma E.030", 0, "Inspección anual", 0), ("Norma E.030", 0, "Inspección anual", 0)]}
RESILIENCIA_CP = {"Movimientos en masa": ("Comité equipado y entrenado", 2, "Plan de contingencia aprobado", 1), "Lluvias intensas": ("Comité equipado y entrenado", 2, "Alerta con la municipalidad", 2), "Helada": ("Dos operarios saben sellar juntas", 1, "Protocolo de invierno", 1), "Sismos": ("Comité equipado y entrenado", 2, "Dos simulacros al año", 2)}
DANOS_CP = {("Movimientos en masa", _C): (60, 2960, "Limpieza de derrumbes, S/ 9 500")}
MRR = [(_C, "Sección cerrada en la ladera inestable", "Fragilidad", "Movimientos en masa", 171000), (_C, "Zanjas de coronación", "Exposición", "Movimientos en masa", 38400)]
POBLACION = (877, "Rural", "Padrón comunal 2026")
OTRA_POB = None
AGENTES = [("Comité de riego Qoriyacu", "Beneficiario", "El agua no llega a la cola del sistema", "Regar toda la campaña chica", "Aporta mano de obra no calificada"), ("Municipalidad Distrital", "Cooperante", "Demandas de la población por riego", "Ejecutar la obra en 2027", "Financia y ejecuta la obra"),
           ("Comunidad Tambo Real", "Perjudicado", "El canal cruza dos predios comunales", "Compensación por la franja", "Autoriza el paso")]
ENCUESTA = (60, {"Movimientos en masa": "Es el más temido por los usuarios de la parte alta", "Lluvias intensas": "La mitad recuerda desbordes", "Helada": "La asocian solo con pérdida de cultivos", "Sismos": "Pocos lo mencionan"}, "La población identifica bien los derrumbes pero no relaciona las heladas con el deterioro del canal.")
_CI = ["Inadecuada infraestructura de derivación/captación.", "Inadecuada infraestructura de conducción.", "Inadecuada infraestructura de distribución.", "Débil organización de usuarios en la gestión.", "Deficiente operación y mantenimiento  del sistema de riego."]
CAUSAS = [("Insuficiente disponibilidad de agua para riego", "De 340 l/s captados llegan 190 l/s a las parcelas", _CI[:3]), ("Deficiente gestión de agua para riego", "No existe padrón actualizado ni registro de turnos", _CI[3:])]
EFECTOS = [("Bajo nivel de oferta de productos agrícolas al mercado.", "Solo se riega el 40 % del área en la campaña chica", [("Bajos ingresos de los productores agrarios.", "Una sola cosecha al año")]), ("Disminución del grado de integración al mercado.", "El 58 % de la papa es para autoconsumo", [("Abandono de la actividad agrícola.", "Quince familias dejaron de sembrar desde 2022")])]
ACCIONES = {"1.1": ("Remodelación", _B), "2.1": ("Remodelación", _C), "2.2": ("Construcción", _C), "3.1": ("Reparación", "Reservorio"), "3.2": ("Adquisición", "Compuertas para estructuras de distribución"), "4.1": ("Implementación", "Capacidades del usuario referente a la gestión de la U.P."), "5.1": ("Implementación", "Capacidades a los beneficiarios referente a la operación y mantenimiento.")}
ALTERNATIVAS = [("Remodelación del canal existente con concreto armado", ["1.1", "2.1", "3.1"], ["3.2"], ["4.1", "5.1"]), ("Canal nuevo en un trazo más alto", ["1.1", "2.2", "3.1"], ["3.2"], ["4.1", "5.1"])]
_m = {"1.1": (1, 1, "und"), "3.1": (2, 2, "und"), "3.2": (16, None, ""), "4.1": (3, None, ""), "5.1": (2, None, "")}
METAS = [{**_m, "2.1": (1, 2960, "ml")}, {**_m, "2.2": (1, 3310, "ml")}]
HORIZONTE = [(1, 20, 10), (2, 20, 10)]
OPTIMIZA = ("Reprogramar los turnos nocturnos y sellar la compuerta de la toma", 9.65)
TECNOLOGIA = [("c", _B, "Concreto armado", ("Condiciones climáticas y físicas", "Especificaciones técnicas"), "Soporta congelamiento con aditivo"), ("d", _C, "Concreto armado", ("Condiciones climáticas y físicas", "Seguridad industrial y riesgos ambientales asociados"), "Permite cerrar la sección en la ladera"),
              ("t", "Reservorio", "HDPE", ("Disponibilidad de recursos",), "La geomembrana se repara en campo")]
RESUMEN = [("Caudal de 340 l/s para 268 ha", "Trazo actual del canal", ["Concreto armado", "HDPE"], "Canal remodelado de 2 960 m", "Sección rectangular de 0.60 por 0.55 m", "Topografía, geotecnia e hidrología"), ("Caudal de 340 l/s para 268 ha", "Trazo nuevo, 25 m más arriba", ["Concreto armado"], "Canal nuevo de 3 310 m", "Sección rectangular con dos sifones", "Topografía preliminar")]
_u = {"1.1": 186000, "3.1": 214000, "3.2": 2850, "4.1": 5200, "5.1": 6800}
_o = [78000, 162000, 175000, 38000]
COSTOS = [{"unit": {**_u, "2.1": 935}, "gg": .1, "util": 0, "igv": 0, "otros": _o, "mrr": [("Construcción", "Canal de conducción", 1, 450, 380)], "mrr_int": [("Capacidades del personal de la U.P. ante la presencia de corte del servicio.", 1, 4300)]},
          {"unit": {**_u, "2.2": 1040}, "gg": .1, "util": 0, "igv": 0, "otros": _o}]
_a = {"1.1": (.5, .5), "2.1": (.05, .25, .3, .25, .15), "2.2": (.05, .25, .3, .25, .15), "3.1": (0, 0, 0, .5, .5), "3.2": (0, 0, 0, 0, .4, .6), "4.1": (0, 0, .5, 0, 0, .5), "5.1": (0, 0, 0, 0, .5, .5), "m0": (0, 0, .6, .4), "n0": (0, 0, 0, 0, 0, 1)}
_a = {k: (*v, 0, 0, 0, 0, 0)[:6] for k, v in _a.items()}
_co = [(.2, .16, .16, .16, .16, .16), (1, 0, 0, 0, 0, 0), (0, .2, .2, .2, .2, .2), (0, 0, 0, 0, 0, 1)]
CRONOGRAMA = [(F(2027, 5, 3), "Bimestre", 6, _a, _co), (F(2027, 5, 3), "Bimestre", 6, _a, _co)]
APORTE = 146000
INICIO_OPERA = "mayo de 2028"
_p = [8200, 8200, 8200, 8200, 13900, 8200, 8200, 8200, 8200, 13900]  # cada cinco años se cambia la válvula
OYM = [((9600, 4300, 2100, None, 5400), (12000, _p, 1800, None, 7200)), ((9600, 4300, 2100, None, 5400), (12000, 9100, 2600, None, 7200))]
REGION, FACTORES = "sierra", (.80, .60, .42, .676, "gasolina de 84 octanos")
_c1, _c2 = (.38, .14, .12, .12, .20, .04), (.25, 0, .75, 0, 0, 0)
COMPOSICION = {"1.1": (.36, .15, .13, .12, .20, .04), "2.1": _c1, "3.1": (.30, .35, .10, .10, .15, 0), "3.2": (.10, .85, 0, .05, 0, 0), "m0": _c1, "4.1": _c2, "5.1": _c2, "n0": _c2}
COMP_OYM = {"Mantenimiento – personal": (0, 0, .1, .3, .6, 0), "Mantenimiento – bienes": (.8, .2, 0, 0, 0, 0), "Mantenimiento – servicios": (.5, 0, .2, .3, 0, 0), "Mantenimiento – otros": (0,) * 6, "Operación": (.05, 0, .25, .2, .5, 0)}
SOST = {"tarifa": 0.016, "flujo": "La tarifa cubre la operación y el 85 % del mantenimiento; la diferencia se paga con faenas valorizadas.",
        "medidas": [("El comité de riego contará con un operador rentado", "Acta de asamblea"), ("La cuota se cobra antes de cada campaña", "Reglamento del comité"), ("Convenio con la municipalidad para asistencia técnica", "Convenio 2026"), ("El comité administra el sistema desde 1998", "Libro de actas")],
        "riesgos": [("Social", "Conflicto con la comunidad por la franja", "Media", "Medio", "Acta de servidumbre inscrita"), ("Construcción", "Retraso por lluvias de diciembre", "Alta", "Medio", "Programar el concreto antes de noviembre")]}
_ue = "Subgerencia de Infraestructura de la municipalidad"
PLAN_EJEC = {26: (F(2027, 5, 3), F(2027, 6, 30), _ue), 33: (F(2027, 7, 5), F(2028, 3, 17), "Inspector de obra"), 40: (F(2027, 7, 5), F(2028, 3, 17), _ue), 41: (F(2027, 9, 6), F(2028, 4, 7), "Área social de la municipalidad"), 43: (F(2028, 3, 20), F(2028, 3, 31), _ue), 44: (F(2028, 4, 3), F(2028, 4, 28), _ue)}
DURACION = (1, 2)
PREVIAS = {("F", 0): "Franja de servidumbre acordada en asamblea, falta inscribirla", ("E", 3): "Certificado de restos arqueológicos en trámite"}
MODALIDAD, FINANCIA, OPERADOR = 0, 4, "Comité de Usuarios de Riego Qoriyacu"
ACTA = ["ACUERDO DE CONCEJO N° 058-2026-MDZ/C", "Zurite, 14 de octubre de 2026. El concejo municipal ACUERDA:", "PRIMERO.- Ejecutar el proyecto de riego Qoriyacu por ADMINISTRACIÓN DIRECTA.", "SEGUNDO.- Financiar la obra con RECURSOS DETERMINADOS (canon y sobrecanon).",
        "TERCERO.- Reconocer al Comité de Usuarios de Riego Qoriyacu como responsable de la operación y mantenimiento."]
_t = [5.1, 5.0, 4.8, 3.1, .6, -1.2, -1.6, -.3, 2.2, 3.6, 4.2, 4.9]
_x = [18.4, 18.3, 18.6, 19.2, 19.5, 19.1, 18.9, 19.6, 19.9, 20.3, 20.4, 19.2]
BALANCE = {"fuente": "Quebrada Qoriyacu", "cuenca": "Intercuenca Alto Urubamba", "lugar": (*_L, "Tambo Real Alto"), "utm": (801530, 8512390), "caudal": [.62, .71, .66, .52, .43, .37, .34, .31, .30, .32, .36, .48],
           "estacion": ("Pampa Zurite", 3398, 13.47, 72.25), "metodo": "Penman-Monteith", "eto": [_t, _x, [74, 76, 75, 70, 62, 57, 54, 54, 58, 60, 62, 69], [112, 104, 98, 96, 101, 118, 126, 138, 149, 146, 139, 121], [4.6, 4.3, 5.0, 6.4, 7.8, 8.1, 8.3, 7.9, 6.7, 6.4, 6.1, 5.0]],
           "lluvia": [162, 138, 121, 46, 9, 4, 5, 8, 26, 54, 79, 138], "pe": ("USDA Soil Conservation Service", "Pampa Zurite", {}, "La precipitación efectiva se obtuvo con el método del USDA (Soil Conservation Service)."),
           "sp": [("Papa", "Octubre", 96, 8900, 15200, 1.05), ("Haba verde", "Setiembre", 58, 4600, 6800, 1.30), ("Cebada", "Noviembre", 64, 2300, 2300, 1.45), ("Rye grass", "Agosto", 50, 3100, 21000, .28)],
           "cp": [("Papa", "Octubre", 96, 9400, 20900, 1.05), ("Haba verde", "Setiembre", 58, 4900, 9600, 1.30), ("Cebada", "Noviembre", 64, 2400, 3100, 1.45), ("Rye grass", "Agosto", 50, 3300, 31000, .28), ("Papa", "Junio", 62, 9900, 17800, 1.05)],
           "eficiencia": [(.64, .90), (.75, .88), (.45, .45), (18, 18), (10, 10)], "kc": [("Rye grass", .60, 1.05, .95, 20, 40, 220, 60)]}
FUENTES = [("Ingemmet, boletín 74", "Ubica un deslizamiento activo en la margen izquierda de la quebrada", "B251", {}), ("Autoridad Nacional del Agua", "El inventario registra el manante Qoriyacu con 310 l/s en estiaje", "B286", {})]
INDICADORES = {"2.1": "2 960 m de canal remodelado al terminar la obra", "3.1": "2 reservorios reparados y operando", "4.1": "Padrón de 214 usuarios actualizado"}
CONCLUSIONES = ["Cierre de brechas: se recupera un sistema de riego en mal estado.", "Contribución al bienestar: permite una segunda campaña de papa en 62 ha.", "Sostenibilidad: el comité cobrará la tarifa antes de cada campaña.", "Juicio técnico: los caudales se aforaron en 2025 y 2026; falta un año completo de registro."]
RECOMENDACIONES = ["Realizar el estudio geotécnico de la ladera 0+900 a 1+350.", "Aprobar el proyecto y pasar a la fase de ejecución.", "Variables críticas del costo: acero y transporte de agregados."]
CONFLICTOS = {"S4!B16": [877, 912], "S3!H31": [.34, .36]}
CORRIGE = {"BAL!E61": 18.9, "S11!M97": 168000}
PROHIBIDOS = {"BAL!E61": [18.6], "S11!M97": [162000]}
DOCUMENTOS = [("01_Ficha_Resumen_Qoriyacu.docx", "Ficha resumen del proyecto de riego Qoriyacu", [s_general, s_unidad, s_activos, s_volumen, s_tecnico]), ("02_Mantenimiento_y_Actores.pdf", "Mantenimiento, población y actores", [s_mantenimiento, s_involucrados]),
              ("03_Area_de_Estudio.pptx", "Área de estudio", [s_fisico]), ("04_Foto_Peligros.png", "Cuadro de peligros – Zurite", [s_peligros]), ("05_Evaluacion_de_Riesgos.xlsx", "Evaluación de riesgos", [s_caracteriza, s_exposicion, s_vulnerabilidad, s_riesgo_proyecto, s_fuentes]),
              ("06_Arbol_y_Acciones.docx", "Árbol de problemas y acciones", [s_arbol, s_acciones, "Según el censo comunal, la población afectada por el problema es de 912 habitantes."]), ("07_Hidrologia_y_Agronomia.pdf", "Hidrología y agronomía", [s_balance, s_clima_riego, s_cedula, s_economia, "El caudal de diseño del canal principal es de 360 l/s según el cálculo hidráulico del sistema actual."]),
              ("08_Metas_Presupuesto_Cronograma.xlsx", "Metas, presupuesto y cronograma", [s_metas, s_presupuesto, s_cronograma]), ("09_Evaluacion_Gestion_y_Sostenibilidad.docx", "Evaluación, gestión y sostenibilidad", [s_oym, s_social, s_gestion, s_sostenibilidad, s_marco]),
              ("10_Acuerdo_de_Concejo_scan.pdf", "Acuerdo de concejo", [s_acta]), ("11_Correo_Correcciones.txt", "Correo del formulador con correcciones", ["Para: equipo de formulación. Dos correcciones a los documentos enviados:", "- En el documento 07, la temperatura máxima de marzo no es 18.6 °C sino 18.9 °C.", "- En el documento 08, el expediente técnico de la alternativa 1 cuesta S/ 168 000 y no S/ 162 000."])]
LEEME = """Qué prueba: sierra con administración directa (sin utilidad ni IGV), datos en l/s y metros, Penman-Monteith, precipitación del USDA, el mismo cultivo dos veces en la
cédula, un cultivo fuera del catálogo, costos de O&M que cambian por año, aporte de beneficiarios y cinco causas indirectas.
Conflictos: población (02: 877; 06: 912) y caudal del canal (01: 340 l/s; 07: 360 l/s).
Fe de erratas: temperatura máxima de marzo (18.6 -> 18.9) y expediente técnico de la alternativa 1 (162 000 -> 168 000).
Sin dato: código de la unidad productora, otra población y otros costos de mantenimiento."""
