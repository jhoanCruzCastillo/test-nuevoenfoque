"""Caso 2: CIAI Sumaq Wawa (sierra, Challhuahuacho – Apurímac), recuperación por núcleo ejecutor, 20 niños, una alternativa costeada. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "CIAI Sumaq Wawa – Challhuahuacho (sierra)"
PROYECTO = "Recuperación del servicio de cuidado diurno en el CIAI Sumaq Wawa, distrito de Challhuahuacho, provincia de Cotabambas, departamento de Apurímac"
UF = ("Gobierno Nacional", "Ministerio de Desarrollo e Inclusión Social – Programa Nacional Cuna Más", "Unidad de Atención Integral", None)
UEI = ("Gobierno Nacional", "Fondo de Cooperación para el Desarrollo Social (Foncodes)", "Unidad de Infraestructura Social", "Arq. Nélida Huamaní Ccori")
NATURALEZA, BRECHA, CIAI_N = "Recuperación", (.485, 2025), 1
_D = ("Challhuahuacho", "Cotabambas", "Apurimac")
CIAI = ("CIAI Sumaq Wawa", None, _D, "barrio Ch'uspiri", "-14.1192, -72.2478")
ESTUDIO = [(_D, "barrio Ch'uspiri")]
INFLUENCIA = [(_D, "barrio Ch'uspiri"), (_D, "comunidad campesina Quehuira")]
MAPAS = "la carta nacional 29-r y GPS navegador"
CLIMA = (3692, "8.4 °C", .57, "842 mm", "-14.1186, -72.2461")
ACCESO = "Desde Tambobamba se viaja 38 km por carretera afirmada, en una hora y media; en época de lluvias hay cortes."
POBREZA = "Distrito del quintil 1, con 47.8 % de pobreza total según el INEI."
SOCIAL = "Población quechuahablante dedicada a la ganadería, la papa nativa y los servicios a la mina."
VIVIENDAS = [(.412, 2017, "INEI, censo 2017"), (.356, 2017, "INEI, censo 2017"), (.787, 2017, "INEI, censo 2017"), None]
ALIAS = {"Movimientos en masa": "Deslizamientos", "Helada": "Heladas", "Lluvias intensas": "Granizadas y tormentas", "Sismos": "Sismo"}
PELIGROS = {"Movimientos en masa": (1, "Derrumbe de la ladera norte en febrero de 2023, a 60 m del local", 0, None), "Helada": (1, "Temperaturas de hasta -9 °C entre junio y agosto", 1, "Aumento de noches frías según Senamhi"),
            "Lluvias intensas": (1, "Granizo de enero a marzo, con techos perforados", 0, None), "Sismos": (1, "Zona sísmica 2 con sismos leves", 0, None), "Inundaciones": (0, None, 0, None), "Incendios forestales": (0, None, 1, "Quema de pastos cada vez más cercana")}
PROCESOS = ("El juego se interrumpe en los meses fríos porque la sala no tiene abrigo", "La toma de peso y talla es mensual y se hace en la posta", "Las raciones se preparan en la casa de una socia y llegan tibias", "Se visita a las familias una vez por semana")
_N = "Directiva 010-2019-MIDIS/PNCM"
ACTIVOS = {0: (_N, 0, "Muros de adobe rajados y ventana sin vidrio"), 1: (_N, 1, "En buen estado, requiere solo pintura"), 3: (_N, 0, "Inodoros de adulto con fugas"), 4: (_N, 0, "Cerrada desde 2024 por colapso del techo"),
           6: (_N, 0, "Malla metálica caída en 18 metros"), 7: (_N, 0, "No existe y la ladera empuja el muro norte"), 8: (_N, 1, "Renovado por el programa en 2024"), 10: (_N, 0, "Cocina a leña sin campana")}
LOCAL = (0, 1, 1, 0, 1, 0, 1, 0, 1)
LEGAL = (1, None, "El local es propiedad de particulares: lo presta una familia de la comunidad sin documento.")
MESES, MENSUAL = 11, False
OYM_SIN = ({0: (2, 6600), 1: (1, 7150), 3: (1, 4950)}, {0: (1, 320), 1: (1, 640)})
PRACTICAS = "Dos cuidadoras atienden en jornada de ocho horas con apoyo de la madre guía."
MANTIENE = "Las faenas comunales limpian el patio y reparan la malla; no hay presupuesto fijo."
ATENDIDOS = [18, 16, 17, 14, 12]
EXPOSICION = {"Movimientos en masa": ("Alto", "Alto", 0), "Helada": ("Alto", "Medio", 0), "Lluvias intensas": ("Medio", "Alto", 0), "Sismos": ("Bajo", "Alto", 0), "Incendios forestales": ("Bajo", "Bajo", 0)}
POBLACION = (3846, 311, 128, 34, 20, .0072, "Censo comunal 2025 de los dos centros poblados")
NINOS = {0: (24, 27, "Posta de Challhuahuacho"), 1: (55, 51, "Posta de Challhuahuacho"), 2: (74, 80, "Posta de Challhuahuacho"), 3: (153, 158, "Posta de Challhuahuacho"), 4: (31, 29, "Posta de Challhuahuacho"), 5: (86, 91, "Posta de Challhuahuacho"),
         6: (7, 5, "Cuaderno de asistencia")}
INVOLUCRADOS = [("Comunidad campesina Quehuira", "Cooperante", "Los niños quedan solos en la chacra", "Que el CIAI vuelva a abrir todos los días", "Asambleas bilingües cada mes", "Ceder el terreno de 160 m2"),
                ("Madres y padres usuarios", "Beneficiario", "El local es frío y peligroso", "Comida caliente y sala abrigada", "Sesiones demostrativas", "Integrar el núcleo ejecutor"),
                ("Familia dueña del local", "Oponente", "Dejará de recibir la propina mensual", "Conservar un ingreso", "Priorizarla en el empleo temporal", "Firmar el acta de salida")]
EVIDENCIAS = ("Grietas de hasta 2 cm en los muros de adobe y cocina colapsada", "La cocina a leña ahúma los alimentos", None, "Ninguna cuidadora recibió formación en 2025")
EFECTOS = ("Nueve de cada veinte niños muestran retraso en el lenguaje", "El 57 % de los niños evaluados tiene anemia")
ACCIONES = (["Reforzamiento de infraestructura", "Rehabilitación de infraestructura"], ["Adquisición de equipos"], [], ["Implementación de capacidades organizacionales"])
FECHAS = {"viable": F(2026, 5, 22), "cet": (F(2026, 6, 1), F(2026, 6, 26)), "et": (F(2026, 7, 1), F(2026, 9, 30)), "cobra": (F(2026, 10, 1), F(2026, 10, 30)), "obra": (F(2026, 11, 3), F(2027, 5, 28)), "func": F(2027, 6, 14)}
OFERTA = (1, 8, "La oferta actual se puede optimizar con acciones menores.", [("Infraestructura", "Sellar grietas y colocar vidrios en la sala"), ("Capacidades de Recursos Humanos", "Reprogramar los turnos de las dos cuidadoras")], 12)
CONDICIONES_PI = (1,) * 8
LEGAL_PI = (1, 4, "Para la ejecución, el terreno sigue siendo propiedad de particulares y se cuenta con una carta de intención del propietario, que ofrece vender 160 m2 a S/ 95 por m2.")
INCLUYE = {0: (1, _N), 1: (0, None), 3: (1, _N), 4: (1, _N), 6: (1, _N), 7: (1, "Norma E.050 de suelos"), 9: (1, _N), 10: (0, None), 12: (1, "Guía de formación del PNCM")}
OTROS = None
MEDIDAS = {"Movimientos en masa": "Muro de contención de gaviones al pie de la ladera", "Helada": "Doble ventana, cielo raso aislante y piso machihembrado", "Lluvias intensas": "Cobertura de calaminón con malla antigranizo", "Sismos": "Refuerzo de muros con geomalla"}
TECNOLOGIA = ["Reforzamiento de los muros de adobe con geomalla y vigas collar de madera", "Reemplazo de los muros por albañilería confinada"]
METAS = {0: ("R", 1, 54, "m2"), 3: ("H", 2, 14.6, "m2"), 4: ("H", 1, 12.8, "m2"), 6: ("H", 1, 18, "ml"), 7: ("C", 1, 26, "ml")}
OTRAS_METAS = (("P", 4), None, None, 2)
COSTOS = [{"unit": {0: 1180, 3: 1640, 4: 1890, 6: 210, 7: 920}, "equipo": 12750, "mobiliario": (0, 0), "capacita": 7600, "medidas": {"Helada": ("m2", 54, 138.5), "Lluvias intensas": ("m2", 82, 46)}, "indirectos": [9800, 14500, 11200, 4300, 19600]}]
REPOSICION = [[("Cocina mejorada", "und", 1, {5: 3850, 10: 3850})]]
OYM_CON = [({0: (3, 6600), 1: (1, 7150), 3: (1, 4950), 5: (1, 3300)}, {0: (1, 410), 1: (1, 980), 4: (1, 3650)})]
CRONOGRAMA = [[(0, .15, .45, .4, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0, 0, 0), (0,) * 8, (0, 0, .5, .5, 0, 0, 0, 0), (0, 0, .5, .5, 0, 0, 0, 0),
               (.25, .25, .25, .25, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0, 0), (0, .2, .4, .4, 0, 0, 0, 0), (0, 0, 0, 0, 1, 0, 0, 0), (0, .3, .4, .3, 0, 0, 0, 0)]]
CONCURRENTE = None
SOSTENIBLE = [("El comité de gestión Sumaq Wawa operará con asistencia del PNCM", "Informe 041-2026-MIDIS/PNCM-UTAP"), ("Transferencias mensuales del PNCM para estipendios y alimentos", "Informe 041-2026-MIDIS/PNCM-UTAP"), ("Convenio tripartito entre comunidad, Foncodes y PNCM", "Acta del 14 de abril de 2026")]
RIESGOS = {0: (.7, .8), 1: (.5, .4), 2: (.1, .05), 3: (.3, .2), 4: (.5, .2), 5: (.9, .4), 6: (.3, .4)}
PLAN = {"Expediente técnico": [("Elaboración del expediente técnico", F(2026, 7, 1), F(2026, 9, 30), "Proyectista de Foncodes", (1,))],
        "Supervisión": [("Supervisión del núcleo ejecutor", F(2026, 11, 3), F(2027, 5, 28), "Supervisor de Foncodes", (2, 3, 4))],
        "Ejecución": [("Constitución del núcleo ejecutor", F(2026, 10, 1), F(2026, 10, 30), "Foncodes Abancay", (2,)), ("Obras de reforzamiento y rehabilitación", F(2026, 11, 3), F(2027, 4, 30), "Núcleo ejecutor", (2, 3, 4)), ("Equipamiento de la cocina", F(2027, 5, 3), F(2027, 5, 28), "Núcleo ejecutor", (4,))]}
MODALIDAD, FUENTE = 3, 0
REQUISITOS = ("Carta de intención firmada, falta la compraventa", "Agua y luz disponibles; el desagüe se conectará con la obra", None, None)
ACTA = ["ACTA DE ASAMBLEA GENERAL", "Challhuahuacho, 14 de abril de 2026. La asamblea ACUERDA:", "1. Que el proyecto del CIAI Sumaq Wawa se ejecute mediante NÚCLEO EJECUTOR (administración indirecta).",
        "2. Tomar conocimiento de que Foncodes financiará el proyecto con RECURSOS ORDINARIOS."]
AMBIENTAL = ([("Desmonte de adobe y tejas", "Acopio cubierto y traslado al botadero comunal", 1850)], [("Humo de la cocina", "Mantenimiento semestral de la chimenea", 240)])
MARCO = (70, 90)
CONCLUSIONES = ["La alternativa 1 recupera la capacidad del CIAI con el uso de materiales de la zona y el menor costo. Aporta al cierre de la brecha de calidad, contribuye al bienestar de las familias y es sostenible por el convenio tripartito."]
ANEXOS = (1, 1, 1, 1, 1, 1, 0, 0)
CONFLICTOS = {"TECN!N110": [54, 58]}
CORRIGE = {"HORI!K16": "11/06/2027", "COS1!N14": 1710}
PROHIBIDOS = {"HORI!K16": ["28/05/2027"], "COS1!N14": [1640], "INVO!I8": [15250]}
DOCUMENTOS = [("01_Perfil_Sumaq_Wawa.pdf", "Proyecto CIAI Sumaq Wawa: identificación", [s_general, s_lugar, s_territorio, "El distrito completo tiene 15 250 habitantes; el estudio trabaja solo con los dos centros poblados del área de influencia."]),
              ("02_Peligros.pptx", "Peligros y riesgo del local", [s_peligros, s_exposicion, s_medidas]), ("03_Situacion_del_CIAI.docx", "Situación del CIAI", [s_procesos, s_activos, s_local, s_atendidos, s_oferta, s_oym_sin]),
              ("04_Poblacion_y_Actores.xlsx", "Población y actores", [s_poblacion, s_ninos, s_involucrados]), ("05_Problema_y_Alternativas.pdf", "Problema y alternativas", [s_problema, s_acciones, s_alternativas, s_tecnico, s_incluye]),
              ("06_Metas_y_Costos.xlsx", "Metas, costos y cronograma", [s_metas, s_presupuesto, s_cronograma, s_reposicion, s_oym_con]), ("07_Foto_Impactos.png", "Impactos ambientales – cuaderno de campo", [s_ambiental]),
              ("08_Ejecucion_y_Sostenibilidad.docx", "Ejecución y sostenibilidad", [s_fechas, s_plan, s_gestion, s_sostenible, "Según el plano A-01, la sala que se refuerza mide 58 m2 en total.", s_social, s_marco, s_anexos]),
              ("09_Acta_de_Asamblea_scan.pdf", "Acta de asamblea", [s_acta]),
              ("10_Fe_de_Erratas.txt", "Fe de erratas", ["Se corrige lo siguiente:", "- Documento 08, calendario: la ejecución física termina el 11/06/2027 (dice 28/05/2027).", "- Documento 06, presupuesto: el costo unitario de los servicios generales es S/ 1 710 por m2 (dice S/ 1 640)."])]
LEEME = """Qué prueba: CIAI pequeño con reforzamiento y rehabilitación, muro de contención, oferta que se puede optimizar, solo una alternativa costeada, columnas de trimestres vacías y peligros con nombres locales.
Conflictos: área de la sala (06: 54 m2; 08: 58 m2).
Fe de erratas: fin de la ejecución física (28/05/2027 -> 11/06/2027) y costo unitario de servicios generales (1 640 -> 1 710).
Sin dato: responsable de la UF, código del local, saneamiento actual, internet, varias características de los niños, mobiliario y control concurrente.
Trampa: la población del distrito (15 250) no es la del área de influencia."""
