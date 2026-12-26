"""Caso 2: creación de defensa ribereña urbana del río Huertas (Ambo – Huánuco), una sola alternativa y costos en la fecha. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Defensa ribereña urbana del río Huertas – Ambo (creación, una alternativa)"
PROYECTO = "Creación del servicio de protección en riberas de río vulnerables ante el peligro de inundación en la margen derecha del río Huertas, zona urbana de la ciudad de Ambo, distrito de Ambo, provincia de Ambo, departamento de Huánuco"
NATURALEZA = "Creación"
INSTITUCION = ('GOBIERNO LOCAL', 'Municipalidad Provincial de Ambo', 'Unidad Formuladora de la Gerencia de Infraestructura', None)
PUNTOS = 1
TEXTO_BRECHA = "El inventario de la ANA registra un punto crítico en la ciudad de Ambo, que quedará protegido con el proyecto (contribución al cierre de brecha: 1 punto crítico)."
_L = ("Huánuco", "Ambo", "Ambo")
ESTUDIO = [(*_L, "Ambo")]
INFLUENCIA = [(*_L, "Barrio Huertas"), (*_L, "Asociación 16 de Noviembre")]
CROQUIS = "Mapa de inundación del plan de prevención de la municipalidad"
SUELOS = [("Aluvial gravoso", 184000, "Terraza del río con grava y arena, suelta en superficie", "Calicatas de abril de 2026"), ("Relleno urbano", 52000, "Desmonte compactado bajo las viviendas ribereñas", "Calicatas de abril de 2026")]
CLIMA = (2064, 18.7, 62, 486, "Senamhi, estación Huánuco")
ACCESO = "Ambo está a 24 km de Huánuco por la carretera central. Es un centro de comercio y servicios, con mercado y terminal de buses frente al río."
SERVICIOS = [("Agua potable y desagüe", "Red pública de la empresa Seda Huánuco"), ("Limpieza pública", "Recojo diario a cargo de la municipalidad")]
RECURSOS = [("Agregados", "Cantera Andabamba a 9 km"), ("Concreto premezclado", "Planta en Huánuco a 26 km")]
PELIGROS = {"Inundaciones": ("Desborde de febrero de 2009 que inundó 84 viviendas", "Plan de prevención 2024 con zonas de riesgo muy alto"), "Movimientos en masa": ("Huaico de la quebrada Aco en 2019", "Ingemmet identifica seis quebradas activas"), "Lluvias intensas": ("Lluvia de 47 mm en enero de 2020", "Aviso anual del Senamhi para la sierra central"),
            "Helada": (None, None), "Sismos": ("Sismo leve en 2018 sin daños", None), "Erosión": ("Retroceso de 6 m de la ribera desde 2009", "Estudio de fluviomorfología de 2025")}
FRECUENCIA = {"Inundaciones": ("M", "X", "Cenepred 2024"), "Movimientos en masa": ("M", "A", "Ingemmet 2019"), "Lluvias intensas": ("A", "A", "Senamhi 2025"), "Helada": None, "Sismos": ("B", "B", "IGP 2023"), "Erosión": ("A", "M", "Municipalidad 2025")}
PREGUNTAS = {}
UPS = [("Mercado Municipal de Ambo", (367215, 8880342, 2062.5, 1994, "Municipalidad Provincial de Ambo", "Mercado de dos pisos con 210 puestos", "S-0+180", 2063.8), ("Colinda con el malecón sin muro", "A"), ("Sótano y tableros eléctricos en el primer piso", "A"), ("Comité de comerciantes sin capacitación", "M"), "Inundación del primer piso y pérdida de mercadería", "AA"),
       ("Terminal terrestre", (367301, 8880455, 2062.9, 2008, "Municipalidad Provincial de Ambo", "Edificio de una planta con ocho andenes", "S-0+320", 2063.9), ("Se ubica a 22 m del cauce", "A"), ("Estructura metálica bien anclada", "M"), ("Cuenta con plan de evacuación", "B"), "Paralización del servicio por diez días", "MA"),
       ("Colector de desagüe de la avenida Malecón", (367190, 8880298, 2060.7, 1987, "Seda Huánuco", "Tubería de concreto de 12 pulgadas en 640 m", "S-0+260", 2063.6), ("Enterrado al borde de la ribera", "A"), ("Tubería de casi cuarenta años", "A"), ("La empresa repara en tres días", "M"), "Rotura y vertimiento de aguas servidas", "AA")]
SIN_DEFENSA = "Diagnóstico del servicio: en la margen derecha del río Huertas no existe ninguna obra de defensa ribereña, solo desmonte arrojado por los vecinos. Por eso el proyecto es de creación."
POBLACION = (3875, 1006, "Urbano", "INEI, censo 2017 por manzanas")
OTRA_POB = None
AGENTES = [("Municipalidad Provincial de Ambo", "Municipaliad Provincial", "Cooperante", "Gasta cada año en sacos de arena", "Construir un malecón seguro", "Financia y ejecuta el proyecto"), ("Vecinos del barrio Huertas", "Población Afectada", "Beneficiario", "Temen perder sus casas", "Vivir sin miedo a las crecidas", "Forman el comité de vigilancia"),
           ("Vendedores informales del malecón", "Sociedad Civil", "Oponente", "Tendrán que salir durante la obra", "Reubicación en el mercado", "Aceptan mudarse por etapas"), ("Autoridad Nacional del Agua", "Autoridad Nacional del Agua - ANA", "Cooperante", "La faja marginal está ocupada", "Recuperar la faja marginal", "Otorga la autorización de obra")]
PROBLEMA = "Unidades Productoras en riesgo frente a inundaciones"
CAUSAS = [("Desbordes del agua del río.", "El cauce perdió 1.10 m de profundidad por sedimentos", ["Insuficiente estabilidad de taludes de las riberas de los cauces por procesos de erosión y socavación."]),
          ("Ineficiente gestión del servicio", "No hay presupuesto ni personal para las riberas", ["Inadecuadas capacidades para la gestión del servicio", "En la gestión de los servicios públicos no se considera la ocurrencia de emergencias e interrupción de los servicios."])]
EFECTOS = [("Daños o destrucción de la infraestructura de las Unidades Productoras", "El mercado cerró 18 días en 2009", [("Interrupción del servicio de las Unidades Productoras", "El terminal dejó de operar diez días")]), ("Daños a otros bienes y servicios privados", "84 viviendas inundadas en 2009", [("Costos de rehabilitación de viviendas y otros bienes y servicios privados", "S/ 12 400 por vivienda en promedio"), ("Costos en atenciones de salud por daños personales y/o presencia de Epidemias.", "163 casos de enfermedades respiratorias")])]
ACCIONES = {"1.1": ("Construcción", "Muro de protección"), "2.1": ("Implementación", "Instrumentos de gestión del servicio de protección (capacidad organizacional)"), "2.2": ("Implementación", "Plan de matenimiento preventivo y correctivo"), "3.1": ("Implementación", "Instrumentos de gestión para la respuesta ante interrupción del servicio (capacidad organizacional)")}
ALTERNATIVAS = [("Muro de concreto armado en la margen derecha", [], ["1.1", "2.1"], ["2.2", "3.1"])]
TECNOLOGIA = [("Muro de protección", "Concreto armado", ("Disponibilidad de recursos", "Seguridad industrial y riesgos ambientales asociados", "Especificaciones técnicas"), "El espacio entre las viviendas y el río no admite un dique con talud")]
MEDIDAS = "Zapata con dentellón a 3.10 m, juntas con water stop y drenes para aliviar la subpresión."
RESUMEN = [("Caudal de 236 m3/s con periodo de retorno de 100 años", "Margen derecha, desde el puente Huertas hasta la quebrada Aco", ["Concreto armado"], "Muro de 865 m con parapeto", "Pantalla de 4.20 m de alto y 0.35 m de espesor", "Hidráulica, mecánica de suelos y levantamiento catastral")]
HORIZONTE = [(1, 50, 30)]
DEMANDA = 3
OFERTA = None
METAS = [{"1.1": (1, 865, "ml"), "2.1": (1, None, ""), "2.2": (1, None, ""), "3.1": (2, None, "")}]
COSTOS = [{"unit": {"1.1": 7240, "2.1": 38500, "2.2": 26000, "3.1": 17250}, "gg": .12, "util": .07, "igv": .18, "otros": [94000, 288000, 352000, 0]}]
CRONOGRAMA = [(F(2027, 4, 5), "Mes", 8, {"1.1": (0, 0, .1, .2, .25, .25, .15, .05), "2.1": (0, 0, 0, .5, 0, .5, 0, 0), "2.2": (0, 0, 0, 0, 0, 0, 1, 0), "3.1": (0, 0, 0, 0, 0, .5, 0, .5)}, [(.125,) * 8, (.6, .4, 0, 0, 0, 0, 0, 0), (0, 0, .1, .2, .25, .25, .15, .05), (0, 0, 0, 0, 0, 0, 0, 1)])]
APORTE = None
INICIO_OPERA = "enero de 2028"
OYM = [(None, (12600, 8400, 15800, None))]
REGION, FACTORES = "sierra", (.79, .60, .42, .676, "gasolina de 84 octanos")
COMPOSICION = {"1.1": (.28, .34, .08, .12, .13, .05), "2.1": (.2, 0, .8, 0, 0, 0), "2.2": (.2, 0, .8, 0, 0, 0), "3.1": (.4, 0, .6, 0, 0, 0)}
COMP_OYM = {"Personal": (0, 0, .2, .3, .5, 0), "Bienes": (.75, .25, 0, 0, 0, 0), "Servicios": (.55, 0, .15, .3, 0, 0)}
EVITADOS = {"sectores": [], "cultivos": [], "ups": {UPS[0][0]: (3450000, 0, 118000), UPS[1][0]: (0, 420000, 26000), UPS[2][0]: (715000, 0, 39500)},
            "otros": [("Daños a viviendas (zona urbana)", 1041600), ("Daños a Propiedad Privada (zona urbana)", 388000), ("Atención de enfermedades", 57200)]}
BENEFICIOS = ["Costo evitado por recuperación (reconstrucción) de la Unidad Productora", "Costo evitado por atención de la emergencia por inundación y erosión", "Costo evitado por daños a la propiedad privada", "Costo evitado por atenciones de salud de la población"]
_ue = "Gerencia de Infraestructura"
PLAN_EJEC = [{26: (F(2027, 4, 5), F(2027, 5, 31), _ue), 33: (F(2027, 6, 7), F(2027, 11, 30), "Inspector municipal"), 40: (F(2027, 6, 7), F(2027, 11, 19), _ue), 41: (F(2027, 7, 5), F(2027, 11, 26), "Oficina de Defensa Civil"), 43: (F(2027, 11, 22), F(2027, 11, 26), _ue), 44: (F(2027, 11, 29), F(2027, 12, 3), _ue), 45: (F(2027, 12, 3), F(2027, 12, 3), _ue)}]
DURACION = [(0, 8)]
PREVIAS = {("F", 0): "Doce viviendas ocupan la faja marginal y deben reubicarse", ("F", 4): "Convenio con Seda Huánuco para mover el colector", ("E", 3): "Autorización de la ANA solicitada en setiembre"}
MODALIDAD, FINANCIA, OPERADOR = 0, 0, "Subgerencia de Defensa Civil de la municipalidad"
ACTA = ["ACUERDO DE CONCEJO N° 071-2026-MPA", "Ambo, 21 de octubre de 2026. El concejo municipal, por unanimidad, ACUERDA:", "1. Ejecutar la defensa ribereña del río Huertas por ADMINISTRACIÓN DIRECTA.", "2. Solicitar RECURSOS ORDINARIOS al Ministerio de Economía y Finanzas para su financiamiento.", f"3. Encargar la operación y mantenimiento a la {OPERADOR}."]
SOST = [("Defensa Civil contará con una cuadrilla permanente", "Acuerdo de concejo"), ("El mantenimiento se pagará con el fondo de compensación municipal", "Informe de presupuesto"), ("Seda Huánuco revisará el colector cada año", "Convenio 2026"), ("Defensa Civil mantiene hoy tres muros en otras quebradas", "Inventario municipal")]
RIESGOS = [("Social", "Protesta de vendedores del malecón", "Alta", "Medio", "Reubicarlos antes de iniciar la obra"), ("Administrativos", "Demora en la autorización de la ANA", "Media", "Alto", "Presentar el expediente en enero")]
CONCLUSIONES = ["Cierre de brechas: se protege el único punto crítico de la ciudad.", "Contribución al bienestar: el mercado y el terminal dejan de paralizarse.", "Sostenibilidad: el mantenimiento anual equivale a 0.4 % del fondo municipal.", "Juicio técnico: falta actualizar la topografía tras la crecida de marzo."]
RECOMENDACIONES = ["Reubicar las doce viviendas antes de la obra.", "Actualizar la topografía en el expediente técnico.", "Variables críticas del costo: acero y cemento."]
TAMBIEN = {"S4!B32": ["Población Afectada"]}  # los vendedores del malecón
CONFLICTOS = {"IUP!D55": [2062.9, 2061.2]}
CORRIGE = {"S9!G40": "26/11/2027"}
PROHIBIDOS = {"S9!G40": ["19/11/2027"]}
DOCUMENTOS = [("01_Perfil_Defensa_Huertas.pdf", "Perfil: defensa ribereña del río Huertas", [s_general, s_fisico, s_sin_defensa, s_peligros]), ("02_Riesgo_de_las_Unidades_Productoras.docx", "Riesgo de las unidades productoras", [s_frecuencia, s_ups]),
              ("03_Problema_y_Actores.docx", "Problema, actores y alternativa", [s_involucrados, s_arbol, s_acciones]), ("04_Foto_Beneficios.png", "Beneficios", [s_beneficios, s_evitados_up]), ("05_Memoria_Tecnica.pdf", "Memoria técnica", [s_tecnico, s_horizonte, s_metas, "Según la topografía de marzo, la cota del terminal terrestre es 2 061.2 msnm."]),
              ("06_Costos.xlsx", "Presupuesto y cronograma", [s_presupuesto, s_cronograma, s_mantenimiento]), ("07_Gestion_y_Evaluacion.docx", "Gestión y evaluación social", [s_social, s_gestion, s_sostenibilidad, s_conclusiones]),
              ("08_Acuerdo_de_Concejo_scan.pdf", "Acuerdo de concejo", [s_acta]), ("09_Nota_del_Formulador.txt", "Nota del formulador", ["Corrección al documento 07: la ejecución contractual de la infraestructura termina el 26/11/2027 y no el 19/11/2027."])]
LEEME = """Qué prueba: creación urbana sin defensa previa (la sección 3 queda vacía), una sola alternativa (la 2 queda vacía), sin tierras de cultivo, cronograma de ocho meses y liquidación sin costo.
Conflicto: cota del terminal terrestre (02: 2 062.9; 05: 2 061.2).
Fe de erratas: fin de la ejecución contractual (19/11/2027 -> 26/11/2027).
Sin dato: responsable de la unidad formuladora, otros involucrados, oferta sin proyecto, mantenimiento sin proyecto, preguntas sobre los efectos de un desastre."""
