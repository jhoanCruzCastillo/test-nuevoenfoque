"""Caso 3: seguridad ciudadana en Yarinacocha, Ucayali (selva). Creación, 18 meses por mes que la ficha junta en trimestres, una alternativa, pocos datos. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Central de videovigilancia de Yarinacocha (selva)"
UF = ("Gobierno Regional", "Gobierno Regional de Ucayali", "Subgerencia de Formulación de Inversiones", "Ing. Dévora Pacaya Ruiz")
FUNCION = ("05 Orden Público y Seguridad", "014 Orden interno", "0031 Seguridad vecinal y comunal", "Interior", "Seguridad ciudadana regional y local")
LUGAR = "distrito de Yarinacocha"
NOMBRE = ("Creación", "del servicio de seguridad ciudadana mediante una central de videovigilancia y patrullaje integrado", "en el distrito de Yarinacocha, provincia de Coronel Portillo, departamento de Ucayali")
SERVICIO = "Servicio de seguridad ciudadana local"
INDICADORES = [("Porcentaje de unidades de serenazgo municipal que operan en condiciones inadecuadas", "Porcentaje", "Departamento de Ucayali", 2025, 93.3)]
CONTRIBUCION = (5475, "intervenciones por año")
ESTUDIO = [("Ucayali", "Coronel Portillo", "Yarinacocha", "Puerto Callao"), ("Ucayali", "Coronel Portillo", "Yarinacocha", "San José de Yarinacocha")]
INFLUENCIA = ESTUDIO
CROQUIS = ("los puntos rojos son las cámaras; la estrella, la central", "Mapa del delito de la comisaría de Yarinacocha, 2025")
UP, UP_CODIGO = "Central de videovigilancia de Yarinacocha", None
UBICACION = [("Ucayali", "Coronel Portillo", "Yarinacocha", "Puerto Callao", "-8.3519, -74.5776")]
DIAGNOSTICO = ["La unidad productora todavía no existe. Hoy el serenazgo patrulla con dos motocicletas, sin radio ni cámaras, y atiende 1 095 intervenciones por año. El local previsto es un terreno de 420 m2 del gobierno regional, en el jirón 2 de Mayo, sobre la cota de inundación."]
CLAVE_DIAG = "dos motocicletas"
PROBLEMA = ("Población de Yarinacocha con limitado acceso al servicio de seguridad ciudadana.", "Tasa de victimización", "Personas de 15 años a más víctimas de algún delito en los últimos doce meses", "Porcentaje", 34.7)
CAUSAS = [("Limitada capacidad de vigilancia y respuesta", "Dos motocicletas para 103 000 habitantes; el tiempo de respuesta es de 38 minutos.", ["Inexistencia de una central de videovigilancia", "Insuficientes vehículos de patrullaje", "Falta de equipos de comunicación"]),
          ("Escasa organización vecinal", "Solo 6 de 41 juntas vecinales están activas, según el plan de seguridad 2026.", ["Desconocimiento de los protocolos de alerta"])]
EFECTOS = [("Incremento de los delitos contra el patrimonio", "Las denuncias pasaron de 812 en 2023 a 1 146 en 2025.", ["Reducción de la actividad comercial nocturna"])]
OBJETIVO = "Población de Yarinacocha con adecuado acceso al servicio de seguridad ciudadana."
MEDIOS = [("Adecuada capacidad de vigilancia y respuesta", ["Construcción de la central de videovigilancia", "Adquisición de vehículos y equipos"]), ("Adecuada organización vecinal", ["Capacitación de juntas vecinales"])]
FINES = [("Disminución de los delitos contra el patrimonio", ["Aumento de la actividad comercial nocturna"])]
ALTERNATIVAS = ["Construcción de una central elevada sobre pilotes, con 48 cámaras enlazadas por fibra óptica, tres camionetas, ocho motocicletas y capacitación de 41 juntas vecinales. Es la única alternativa: el enlace por radio se descartó por las lluvias, que cortan la señal."]
HORIZONTE, HORIZONTE_EN_MESES = [(18, 10)], True
CARACTERIZACION = "El servicio detecta por cámaras los hechos que afectan la seguridad, los comunica a la Policía Nacional y envía patrullas las 24 horas. Se mide en intervenciones por año."
DEMANDA = [("Vigilancia y patrullaje", "Intervenciones de serenazgo", "Intervenciones/año", [6570, 6688, 6809, 6931, 7056, 7183, 7312, 7444, 7578, 7714])]
OFERTA = [("Vigilancia y patrullaje", "Intervenciones de serenazgo", "Intervenciones/año", [1095] * 10)]
SUPUESTOS = ("Se proyecta con la tasa de crecimiento del distrito, 1.8 % anual, y 18 intervenciones diarias en el primer año. Fuente: registro de la comisaría, 2025.", "Se mantiene la capacidad de las dos motocicletas: tres intervenciones diarias. Fuente: parte diario del serenazgo.")
TECNICO = ("La central tendrá 12 puestos de operador para 48 cámaras, a razón de 4 cámaras por operador, en tres turnos.", "Se ubica en Puerto Callao, a 300 metros de la comisaría, en terreno del gobierno regional que no se inunda.", "Construcción sobre pilotes de concreto con muros de panel ligero y techo ventilado; fibra óptica aérea con cable autosoportado.")
COMPONENTES = [("Central de videovigilancia", [("Construcción de la central", "Edificio", "Infraestructura", "Módulo", 1, "m2", 236, 2915), ("Instalación de cámaras de vigilancia", "Cámaras", "Equipamiento", "Cámara", 48, None, None, 7350), ("Tendido de fibra óptica", "Red de fibra", "Infraestructura", "Red", 1, "km", 27.4, 21800)]),
               ("Patrullaje integrado", [("Adquisición de camionetas", "Camionetas", "Vehículo", "Vehículo", 3, None, None, 148500), ("Adquisición de motocicletas", "Motocicletas", "Vehículo", "Vehículo", 8, None, None, 17900), ("Adquisición de radios portátiles", "Radios", "Equipamiento", "Equipo", 40, None, None, 1980)]),
               ("Organización vecinal", [("Capacitación de juntas vecinales", "Capacidades", "Intangible", "Taller", 41, None, None, 1250)])]
MEDIDAS = []
SIN_UNITARIO = (148500, 17900, 1980)
OTROS = [72000, 81600, 96400, 24000, 0]
REINVERSION = []
OPERA, OYM = (11, 2028), (118600, 9400, 684300, 97200)
CRONOGRAMA, ORDEN = ("Meses", 18, (5, 2027)), None
_z = lambda a, b=None: [1 if a <= i <= (b or a) else 0 for i in range(1, 19)]  # noqa: E731
PESOS = {"Construcción de la central": _z(6, 12), "Instalación de cámaras de vigilancia": _z(13, 15), "Tendido de fibra óptica": _z(10, 13), "Adquisición de camionetas": _z(14), "Adquisición de motocicletas": _z(14), "Adquisición de radios portátiles": _z(15), "Capacitación de juntas vecinales": _z(12, 15),
         "Gestión del proyecto": _z(1, 18), "Expediente técnico": _z(2, 4), "Supervisión": _z(6, 15), "Liquidación": _z(17, 18)}
APORTE = APORTE_EN = None
MODALIDAD, FUENTES = 4, [4]
REQUISITOS = "El terreno está saneado e inscrito a nombre del Gobierno Regional de Ucayali. Falta la autorización de Electro Ucayali para usar los postes en el tendido de fibra."
ALT_COSTO, BENEFICIO, CAPACIDAD, BENEFICIARIOS = (1,), 0, 5475, 103400
SOSTIENE = [("Gerencia de Seguridad Ciudadana de la Municipalidad Distrital de Yarinacocha", "Convenio interinstitucional 012-2026"), ("La municipalidad asumirá S/ 781 500 al año, con cargo a su presupuesto", "Acuerdo de concejo 061-2026-MDY"), ("Convenio con la Policía Nacional para el patrullaje integrado", "Convenio marco 2025"), ("La gerencia cuenta con 34 serenos y un jefe de operaciones", "Cuadro de personal 2026")]
RIESGOS = [("Operacional", "Corte del fluido eléctrico en la central", "Alta", "Mayor", "Grupo electrógeno y baterías de respaldo"), ("Contexto de cambio climático", "Tormentas que dañan la fibra aérea", "Media", "Moderado", "Cable autosoportado y cuadrilla de reparación")]
DURACION = (1, 6)
_PEOT = "Empresa privada financista"
PLAN = {"ET": (None, (F(2027, 6, 1), F(2027, 8, 31), _PEOT)), "SUP": (None, (F(2027, 10, 1), F(2028, 7, 31), "Entidad privada supervisora")), "EJE": (None, None),
        "ACC": [("Construcción de la central", F(2027, 10, 1), F(2028, 4, 28), _PEOT), ("Fibra óptica y cámaras", F(2028, 2, 1), F(2028, 7, 31), _PEOT), ("Vehículos y radios", F(2028, 6, 1), F(2028, 7, 31), _PEOT)],
        "CIERRE": [(F(2028, 8, 1), F(2028, 8, 15), "Comité de recepción"), (F(2028, 9, 1), F(2028, 10, 16), "Gerencia Regional de Infraestructura"), (F(2028, 10, 17), F(2028, 10, 31), "Gerencia Regional de Infraestructura")]}
IMPACTOS = [[("Retiro de vegetación", "Reposición de 30 árboles en el malecón", None)], [("Residuos electrónicos", "Entrega a un operador autorizado", 1500)]]
CONCLUSIONES = ["El resultado es VIABLE: el proyecto cierra 5 475 intervenciones por año, a un costo por beneficiario aceptable, y la municipalidad se compromete a operarlo."]
CLAVE_CONC = "cierra 5 475 intervenciones"
CONFLICTOS, CORRIGE = {}, {}
PROHIBIDOS = {"R11": [cont("Municipalidad Distrital de Yarinacocha")]}
DOCUMENTOS = [("01_Ficha_del_Proyecto.pdf", "Ficha resumen", [s_general, s_nombre, s_brecha_ind, s_localidades, s_up, s_diagnostico, s_croquis]), ("02_Planteamiento.pdf", "Planteamiento", [s_problema, s_causas, s_objetivos, s_alternativas, s_horizonte, s_servicio]),
              ("03_Oferta_y_Demanda.jpg", "Oferta y demanda", [s_demanda, s_oferta, s_balance]), ("04_Propuesta_Tecnica.docx", "Propuesta técnica y costos", [s_tecnico, s_costos, s_reinversion, s_oym]), ("05_Programacion.xlsx", "Programación", [s_financiero, s_fisico]),
              ("06_Evaluacion_y_Gestion.docx", "Evaluación y gestión", [s_social, s_aporte, s_gestion, s_plan]), ("07_Sostenibilidad_y_Ambiente.pdf", "Sostenibilidad y ambiente", [s_sostenible, s_riesgos, s_ambiente, s_conclusion])]
LEEME = """Qué prueba: proyecto de creación (la unidad productora no existe), una sola alternativa, cronograma de 18 meses que la ficha debe juntar en 6 trimestres, foto con cuadros, costos unitarios que faltan, operación a cargo de otra entidad.
Sin dato: código de la unidad productora, medidas de mitigación, reinversiones, línea de base, procesos de selección, costo de la reposición de árboles."""
