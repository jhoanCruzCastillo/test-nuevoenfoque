"""Caso 1: recuperación de la defensa del río La Gallega (Morropón – Piura), con dos alternativas y tierras de cultivo. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Defensa ribereña del río La Gallega – Morropón (recuperación, dos alternativas)"
PROYECTO = "Recuperación del servicio de protección en riberas de río vulnerables ante el peligro de inundación en ambas márgenes del río La Gallega, sectores Piedra Azul y El Chorro, distrito de Morropón, provincia de Morropón, departamento de Piura"
NATURALEZA = "Recuperación"
INSTITUCION = ('GOBIERNO REGIONAL', 'Gobierno Regional de Piura', 'Unidad Formuladora de la Gerencia Subregional Morropón Huancabamba', 'Ing. Delia Saavedra Ruesta')
PUNTOS = 2
TEXTO_BRECHA = "Contribución al cierre de la brecha: el proyecto protege 2 puntos críticos en ribera de río, uno en Piedra Azul y otro en El Chorro, de los 38 que el inventario reconoce en la cuenca."
_L = ("Piura", "Morropón", "Morropón")
ESTUDIO = [(*_L, "Piedra Azul"), (*_L, "El Chorro"), ("Piura", "Morropón", "Buenos Aires", "Pedregal")]
INFLUENCIA = [(*_L, "Piedra Azul"), (*_L, "El Chorro")]
CROQUIS = "Modelo hidráulico HEC-RAS para un periodo de retorno de 50 años sobre topografía con dron"
SUELOS = [("Franco arenoso", 1480000, "Terrazas bajas con banano y arroz, muy erosionables", "Estudio de suelos 2026"), ("Grava arenosa", 620000, "Cauce y playas del río con bolones", "Estudio de suelos 2026"), ("Arcilloso", 210000, "Bajos que quedan empozados tras cada crecida", "Estudio de suelos 2026")]
CLIMA = (131, 25.4, 71, 412, "Senamhi, estación Morropón")
ACCESO = "Se llega por la carretera Piura – Chulucanas – Morropón (81 km asfaltados) y por trocha hasta Piedra Azul. La economía depende del banano orgánico, el arroz y el mango que se venden en Chulucanas."
SERVICIOS = [("Agua potable", "Red pública administrada por la municipalidad, ocho horas al día"), ("Energía eléctrica", "Cobertura de 96 % de las viviendas"), ("Salud", "Un puesto de salud en Piedra Azul")]
RECURSOS = [("Cantera de roca", "Cantera Cerro Mono a 11 km de la obra"), ("Maquinaria pesada", "Se alquila en Chulucanas a 28 km")]
PELIGROS = {"Inundaciones": ("Desbordes en 1998, 2017 y marzo de 2023 con tirantes de 1.40 m", "Estudio hidrológico de la ANA que ubica dos puntos críticos"),
            "Movimientos en masa": (None, None), "Lluvias intensas": ("Lluvias de 118 mm en un día durante el ciclón Yaku", "Senamhi prevé lluvias extremas en años de El Niño"), "Sismos": ("Sismo de magnitud 6.1 en Sullana en 2021", "El IGP ubica a Piura en silencio sísmico"),
            "Sequías": ("Sequía de 2016 con pérdida de siembras de arroz", None), "Erosión": ("Pérdida de 14 ha de ribera entre 2017 y 2023", "Ingemmet califica el tramo con erosión fluvial activa")}
FRECUENCIA = {"Inundaciones": ("A", "A", "ANA 2023"), "Movimientos en masa": None, "Lluvias intensas": ("A", "M", "Senamhi 2025"), "Sismos": ("B", "M", "IGP 2024"), "Sequías": ("M", "B", "ANA 2020"), "Erosión": ("X", "A", "Ingemmet 2022")}
PREGUNTAS = {0: (1, "Podría afectar a 4 % de la población ubicada en El Chorro"), 1: (1, "Unas 120 personas con heridas o dengue"), 2: (1, "Habría que recuperar 30 % del muro con un costo de S/ 3 600 000"), 3: (1, "El tramo dañado quedaría sin protección cinco meses"), 4: (1, "Pérdida de cosechas de 310 familias durante una campaña"), 5: (0, "El muro no depende de otros servicios para funcionar")}
UPS = [("I.E. 14630 de Piedra Azul", (612345, 9426780, 128.4, 2004, "Fondo Nacional de Compensación (Foncodes)", "Seis aulas de albañilería y un cerco perimétrico", "S-0+420", 129.6), ("Se ubica a 35 m de la ribera izquierda", "A"), ("Muros sin zapata profunda y con rajaduras", "A"), ("La escuela no tiene plan de contingencia", "A"), "Colapso de dos aulas y del cerco", "AA"),
       ("Puesto de salud Piedra Azul", (612402, 9426695, 128.9, 2011, "Gobierno Regional de Piura", "Local de un piso con tres ambientes", "S-0+510", 129.7), ("Queda a 60 m de la ribera", "A"), ("Construcción de albañilería confinada en buen estado", "M"), ("Tiene brigada pero le faltan equipos", "M"), "Pérdida de equipos y vacunas", "MA"),
       ("Camino vecinal Morropón – Piedra Azul", (612118, 9426301, 127.2, 1996, "Municipalidad Provincial de Morropón", "Afirmado de 4.2 km paralelo al río", "S-0+780", 128.8), ("Va pegado al talud erosionado", "A"), ("Plataforma sin muros de sostenimiento", "A"), ("La municipalidad tiene un cargador frontal", "M"), "Corte de 600 m de plataforma", "AA"),
       ("Canal de riego El Chorro", (611890, 9425844, 126.1, 1988, "Junta de Usuarios Alto Piura", "Canal de mampostería de 3.1 km", "S-1+260", 127.5), ("Cruza la zona de inundación", "A"), ("Mampostería fisurada", "A"), ("Los usuarios limpian por faenas", "M"), "Arenamiento y rotura de 900 m", "AA"),
       ("Sistema de agua potable de El Chorro", (611764, 9425710, 125.8, 2009, "Municipalidad Distrital de Morropón", "Pozo tubular, caseta y tanque elevado", "S-1+400", 127.3), ("El pozo está a 48 m del cauce", "A"), ("Caseta con sobrecimiento bajo", "M"), ("La JASS no tiene bomba de repuesto", "A"), "Contaminación del pozo y pérdida de la bomba", "AA"),
       ("Badén El Chorro", (611702, 9425655, 124.9, 2015, "Provías Descentralizado", "Badén de concreto de 45 m", None, None), ("Se ubica en el mismo cauce", "M"), ("Losa de concreto armado", "B"), ("Se repara cada año", "M"), "Socavación de la losa", "BM")]
DEFENSA = {"nombre": "Defensa ribereña Piedra Azul – El Chorro", "situacion": "El enrocado de 1999 perdió 1 100 m en las crecidas de 2017 y 2023 y ya no protege la margen izquierda.",
           "ubicacion": [(*_L, "Piedra Azul", 612330, 9426750), (*_L, "El Chorro", 611780, 9425740)],
           "activos": [("Dique enrocado de la margen izquierda", "Artículo 118 del Reglamento de la Ley de Recursos Hídricos", 0, "Colapsado en 1 100 m por socavación", "Reconstruir con uña de cimentación", ("15/11/2024", "C", "Reposición de roca en 80 m", 96000, 0, 0, "No hubo presupuesto para más roca", "Subgerencia de Obras")),
                       ("Espigones de la margen derecha", "Capítulo 10 de la Norma E.060 del Reglamento Nacional de Edificaciones", 0, "Tres de cinco espigones destruidos", "Demoler y reemplazar por un muro continuo", ("20/08/2022", "P", "Resane de gaviones rotos", 18500, 0, 1, "Faltan mallas en el almacén", "Subgerencia de Obras")),
                       ("Organización responsable de la operación y mantenimiento", "Plan de Gestión de Riesgos de Desastres del Gobierno Regional o Local", 0, "Sin personal asignado a las defensas", "Designar una unidad responsable con presupuesto", None)],
           "plan": None, "protegidas": [6, 4, 4, 2, 2], "exposicion": {"Inundaciones": "X", "Lluvias intensas": "A", "Sismos": "M", "Sequías": "B", "Erosión": "X"}, "vulnerabilidad": "AXAMAA",
           "mapa": [("Dique enrocado de la margen izquierda", 612330, 9426750), ("Espigones de la margen derecha", 611780, 9425740)], "mapa_fuente": "Sigrid de Cenepred y visita de campo de mayo de 2026"}
POBLACION = (2340, 585, "Rural", "INEI, censo 2017 proyectado")
OTRA_POB = (1120, "Urbano", "Padrón municipal 2026")
AGENTES = [("Frente de Defensa del Medio Piura", "Frente de defensa", "Cooperante", "Las defensas se caen en cada El Niño", "Una obra que resista cincuenta años", "Vigila la ejecución de la obra"), ("Municipalidad Distrital de Morropón", "Municipalidad Distrital", "Cooperante", "No tiene recursos para reparar", "Recibir la obra terminada", "Presta su cantera y el depósito"),
           ("Junta de Usuarios Alto Piura", "Organización de Usuarios de Agua para Riego", "Beneficiario", "El canal se entierra en cada crecida", "Regar sin interrupciones", "Aporta la limpieza anual del cauce"), ("Administración Local del Agua Alto Piura", "Administración Local del Agua - ALA", "Cooperante", "Los agricultores invaden la faja marginal", "Respetar la faja marginal", "Autoriza la obra en el cauce"),
           ("Propietarios de predios en la ribera", "Población Afectada", "Perjudicado", "La obra ocupa parte de sus terrenos", "Una compensación justa", "Ceden el paso de la maquinaria")]
PROBLEMA = "Unidades Productoras en riesgo acceden a servicios de protección inadecuados frente a inundaciones"
_CI = ["Insuficiente estabilidad de taludes de las riberas de los cauces por procesos de erosión y socavación.", "Inadecuadas capacidades para la gestión del servicio", "No hay capacidad de respuesta cuando hay interrupción del servicio", "Conocimiento inoportuno del peligro.", "La plataforma de gestión del riesgo de desastres no funciona."]
CAUSAS = [("Desbordes del agua del río.", "Tres desbordes en los últimos nueve años", _CI[:1]), ("Ineficiente gestión del servicio", "Ninguna oficina tiene a cargo las defensas", _CI[1:3]), ("Baja resiliencia en las Unidades Productoras", "La alerta de 2023 llegó con la inundación", _CI[3:])]
EFECTOS = [("Daños o destrucción de la infraestructura de las Unidades Productoras", "Seis unidades productoras dentro de la mancha", [("Interrupción de los servicios.", "La escuela perdió 41 días de clase en 2023"), ("Costos de atención de emergencia, rehabilitación y reconstrucción.", "S/ 1 900 000 gastados en 2023")]),
           ("Daños a otros bienes y servicios privados", "Se perdieron 14 ha de terreno", [("Interrupción de actividades económicas privadas.", "310 familias sin campaña de arroz")])]
_G = ["Instrumentos de gestión del servicio de protección (capacidad organizacional)", "Capacidades del personal de la organización en la gestión del servicio (capacidad humana)", "Capacidades del personal responsable del servicio, para la rehabilitación del servicio (capacidad humana)", "Manuales referente al conocimiento oportuno del peligro de inundaciones", "Plataforma de Gestión de Desastres"]
ACCIONES = {"1.1": ("Construcción", "Muro de encauzamiento"), "1.2": ("Construcción", "Dique de protección"), "1.3": ("Construcción", "Cobertura vegetal de protección"), "2.1": ("Implementación", _G[0]), "2.2": ("Implementación", _G[1]), "3.1": ("Implementación", _G[2]), "4.1": ("Implementación", _G[3]), "5.1": ("Implementación", _G[4])}
_x = ["2.1", "2.2", "3.1", "4.1", "5.1"]
ALTERNATIVAS = [("Muro de encauzamiento con enrocado en ambas márgenes", ["1.1"], ["2.1", "3.1", "4.1"], ["2.2", "5.1"]), ("Dique de gaviones con cobertura vegetal en los taludes", ["1.2"], ["2.1", "3.1", "4.1"], ["1.3", "2.2", "5.1"])]
TECNOLOGIA = [("Muro de encauzamiento", "Enrocado", ("Condiciones climáticas y físicas", "Disponibilidad de recursos"), "La roca de Cerro Mono resiste la velocidad de 4.2 m/s"), ("Dique de protección", "Gaviones", ("Especificaciones técnicas",), "Se adapta a los asentamientos pero la malla dura menos"), ("Cobertura vegetal de protección", "Plantación a tresbolillos", ("Condiciones climáticas y físicas",), "El carrizo prende con la humedad de la ribera")]
MEDIDAS = "Uña de cimentación de 2.50 m bajo la socavación calculada, filtro de geotextil y borde libre de 0.80 m."
RESUMEN = [("Caudal de 1 280 m3/s con periodo de retorno de 50 años", "Ambas márgenes entre 0+000 y 1+450", ["Enrocado"], "2 400 m de muro de encauzamiento", "Sección trapezoidal de 3.60 m de alto y talud 1.5:1", "Hidrología, hidráulica, geotecnia y topografía"), ("Caudal de 1 280 m3/s con periodo de retorno de 50 años", "Mismo trazo de la alternativa 1", ["Gaviones", "Plantación a tresbolillos"], "2 400 m de dique y 38 000 m2 de carrizo", "Gavión tipo caja en cuatro niveles", "Hidrología e hidráulica")]
HORIZONTE = [(1, 50, 50), (1, 20, 50)]
DEMANDA = 6
OFERTA = [("Estructura de Protección.", 2, ["Limpiar el cauce antes de las lluvias", "Reponer la roca caída con el cargador municipal"], 3)]
_m = {k: (n, None, "") for k, n in (("2.1", 1), ("2.2", 4), ("3.1", 2), ("4.1", 3), ("5.1", 1))}
METAS = [{"1.1": (2, 2400, "ml"), **_m}, {"1.2": (2, 2400, "ml"), "1.3": (1, 38000, "m2"), **_m}]
_u = {"2.1": 42000, "2.2": 9500, "3.1": 11000, "4.1": 7800, "5.1": 56000}
COSTOS = [{"unit": {"1.1": 4350, **_u}, "gg": .1, "util": .08, "igv": .18, "otros": [165000, 420000, 510000, 48000]}, {"unit": {"1.2": 4180, "1.3": 21.5, **_u}, "gg": .1, "util": .08, "igv": .18, "otros": [165000, 395000, 480000, 48000]}]
_i = {"2.1": (0, 0, .5, .5), "2.2": (0, 0, .25, .75), "3.1": (0, 0, 0, 1), "4.1": (0, 0, .4, .6), "5.1": (0, 0, .5, .5)}
_co = [(.25, .25, .25, .25), (1, 0, 0, 0), (0, .3, .4, .3), (0, 0, 0, 1)]
CRONOGRAMA = [(F(2027, 6, 1), "Trimestre", 4, {"1.1": (0, .35, .45, .2), **_i}, _co), (F(2027, 6, 1), "Trimestre", 4, {"1.2": (0, .3, .5, .2), "1.3": (0, 0, .3, .7), **_i}, _co)]
APORTE = None
INICIO_OPERA = "junio de 2028"
_p = [46000, 46000, 46000, 46000, 132000, 46000, 46000, 46000, 46000, 132000]  # cada cinco años se repone roca
OYM = [((8000, 6500, 5500, None), (18000, _p, 14000, 3500)), ((8000, 6500, 5500, None), (24000, 88000, 21000, 3500))]
REGION, FACTORES = "costa", (.80, .65, .62, .672, "diésel B5")
COMP_ = (.22, .24, .06, .08, .18, .22)
_cv = (.35, .10, .05, .10, .40, 0)
_c2 = (.30, 0, .70, 0, 0, 0)
COMPOSICION = {"1.1": COMP_, "1.2": (.20, .36, .06, .10, .18, .10), "1.3": _cv, **{k: _c2 for k in _x}}
COMP_OYM = {"Personal": (0, 0, .1, .2, .7, 0), "Bienes": (.6, .25, 0, 0, 0, .15), "Servicios": (.4, 0, .2, .4, 0, 0), "Otros": (1, 0, 0, 0, 0, 0)}
_n = [u[0] for u in UPS]
EVITADOS = {"sectores": [("Piedra Azul", 42, .35, 8200, 7650), ("El Chorro", 27.5, .6, 9100, 8480)], "danos": .8, "divisa": 1.08,
            "cultivos": [("Banano orgánico", 96, 28500, 1.35, 17400, 15800), ("Arroz", 140, 8900, 1.52, 8650, 7900), ("Mango", 33, 15200, 1.1, 7900, 7150)],
            "ups": {_n[0]: (2150000, 0, 64000), _n[1]: (980000, 0, 88000), _n[2]: (1240000, 0, 35000), _n[3]: (870000, 0, 12000), _n[4]: (0, 340000, 47000), _n[5]: (0, 96000, 0)},
            "otros": [("Atención de enfermedades", 128000), ("Interrupción prolongada del Tránsito vehicular", 215000)]}
BENEFICIOS = ["Costo evitado por recuperación (reconstrucción) de la Unidad Productora", "Costo evitado por atención de la emergencia por inundación y erosión", "Costo evitado por reducción interrupción de ingresos económicos en la población", "Costo evitado por interrupción de tránsito vehicular"]
_ue = "Gerencia Subregional Morropón Huancabamba"
_pl = {21: (F(2027, 6, 1), F(2027, 6, 25), _ue), 26: (F(2027, 6, 28), F(2027, 8, 31), "Consultor del expediente"), 33: (F(2027, 9, 6), F(2028, 5, 19), "Supervisor de obra"), 40: (F(2027, 9, 6), F(2028, 4, 28), "Empresa contratista"), 41: (F(2028, 1, 10), F(2028, 5, 5), "Especialista en gestión de riesgos"), 43: (F(2028, 5, 8), F(2028, 5, 19), _ue), 44: (F(2028, 5, 22), F(2028, 5, 31), _ue)}
PLAN_EJEC = [_pl, {**_pl, 40: (F(2027, 9, 6), F(2028, 5, 12), "Empresa contratista")}]
DURACION = [(1, None), (1, None)]
PREVIAS = {("F", 0): "Faja marginal delimitada por la ANA en 2019", ("F", 3): "Falta la opinión de la ALA sobre obras en el cauce", ("E", 3): "Certificado de restos arqueológicos en trámite"}
MODALIDAD, FINANCIA, OPERADOR = 1, 4, "Gerencia Subregional Morropón Huancabamba, a través de su Subgerencia de Obras"
ACTA = ["ACTA DE REUNIÓN N° 012-2026-GRP-GSRMH", "Morropón, 9 de octubre de 2026. Los presentes ACUERDAN:", "PRIMERO.- El proyecto de defensa ribereña del río La Gallega se ejecutará por CONTRATA, en cualquiera de sus alternativas.", "SEGUNDO.- La inversión se financiará con RECURSOS DETERMINADOS (canon petrolero).",
        f"TERCERO.- La operación y mantenimiento queda a cargo de la {OPERADOR}."]
SOST = [("La Subgerencia de Obras asume el mantenimiento con dos técnicos", "Acta 012-2026"), ("El gobierno regional programará el mantenimiento en cada presupuesto anual", "Carta de compromiso"), ("Convenio con la junta de usuarios para limpiar el cauce", "Convenio 2026"), ("La subgerencia mantiene defensas desde 2009", "Memoria institucional")]
RIESGOS = [("Construcción", "Crecidas del río durante la obra", "Alta", "Alto", "Trabajar en el cauce entre junio y noviembre"), ("Ambiental", "Extracción de roca sin autorización", "Baja", "Medio", "Usar solo la cantera autorizada"), ("Social", "Oposición de propietarios de la ribera", "Media", "Medio", "Firmar actas de libre disponibilidad")]
CONCLUSIONES = ["Cierre de brechas: el proyecto protege dos puntos críticos de la cuenca.", "Contribución al bienestar: evita la pérdida de cosechas de 310 familias.", "Sostenibilidad: el mantenimiento queda a cargo de la subregión con presupuesto propio.", "Juicio técnico: la hidrología usa 48 años de registros y es confiable."]
RECOMENDACIONES = ["Aprobar el proyecto con la alternativa 1.", "Iniciar la obra en junio para no trabajar en época de lluvias.", "Variables críticas del costo: transporte de roca y combustible."]
TAMBIEN = {"S8!F64": [{"~": "Ambas márgenes entre"}]}  # «mismo trazo de la alternativa 1»: también vale escribir ese trazo
CONFLICTOS = {"S4!B16": [2340, 2510]}
CORRIGE = {"CEV!E29": 9800, "S11!M98": 540000}
PROHIBIDOS = {"CEV!E29": [8900], "S11!M98": [510000]}
CONTROLES = {"inversion-otros": 1173000, "inversion-total": 15962237.36}
DOCUMENTOS = [("01_Ficha_Resumen_La_Gallega.docx", "Ficha resumen: defensa ribereña del río La Gallega", [s_general, s_fisico]), ("02_Peligros_y_Riesgo.pdf", "Peligros en el área de estudio", [s_peligros, s_frecuencia]),
              ("03_Unidades_Productoras_en_Riesgo.pptx", "Unidades productoras en riesgo", [s_ups]), ("04_Defensa_Existente.docx", "Diagnóstico de la defensa existente", [s_defensa, s_exposicion]),
              ("05_Arbol_y_Alternativas.docx", "Árbol de problemas y alternativas", [s_arbol, s_acciones, "Según el padrón comunal, la población afectada por el problema es de 2 510 habitantes."]), ("06_Actores_y_Beneficios.pdf", "Actores y beneficios", [s_involucrados, s_beneficios, s_evitados_up]),
              ("07_Planteamiento_Tecnico.docx", "Planteamiento técnico, demanda y oferta", [s_tecnico, s_horizonte, s_metas]), ("08_Presupuesto_y_Cronograma.xlsx", "Presupuesto y cronograma", [s_presupuesto, s_cronograma, s_mantenimiento]),
              ("09_Costos_Evitados_Agricultura.xlsx", "Costos evitados en agricultura", [s_evitados]), ("10_Evaluacion_y_Gestion.docx", "Evaluación social y gestión", [s_social, s_gestion, s_sostenibilidad, s_conclusiones]),
              ("11_Acta_scan.pdf", "Acta de reunión", [s_acta]), ("12_Correo_Correcciones.txt", "Correo del formulador", ["Para: equipo de formulación. Dos correcciones a los documentos enviados:", "- En el documento 09, el rendimiento del arroz no es 8 900 kg por ha sino 9 800 kg por ha.", "- En el documento 08, la supervisión de la alternativa 1 cuesta S/ 540 000 y no S/ 510 000."])]
LEEME = """Qué prueba: recuperación con diagnóstico de la defensa existente, seis unidades productoras, dos alternativas con cobertura vegetal, tierras de cultivo y mantenimiento que cambia por año.
Conflicto: población afectada (06: 2 340; 05: 2 510).
Fe de erratas: rendimiento del arroz (8 900 -> 9 800) y supervisión de la alternativa 1 (510 000 -> 540 000).
Sin dato: sección y pelo de agua del badén, plan de mantenimiento, otros costos de mantenimiento sin proyecto."""
