"""Caso 4 (control): cacao por microaspersión en El Parco, Bagua (selva). Casi todo en un solo Word. Datos ficticios.

No se usa para afinar las indicaciones de la ficha: mide si lo afinado con los otros tres sirve para otro proyecto."""
from motor_casos import *  # noqa: F403

TITULO = "Microaspersión en cacao La Tranquilla – El Parco, Bagua (selva)"
NOMBRE, CODIGO, HA = ("Mejoramiento", "del servicio de provisión de agua para riego tecnificado en parcelas de cacao", "en el caserío La Tranquilla, distrito de El Parco, provincia de Bagua, departamento de Amazonas"), 2715530, 28
UF = ("Gobierno Nacional", "Ministerio de Desarrollo Agrario y Riego", "Unidad Formuladora del Programa Subsectorial de Irrigaciones", ("Lizbeth Tarrillo Coronel", "Ingeniera Agrícola"), ("Óscar Vílchez Bances", "Ingeniero Civil"))
UEI = ("Gobierno Nacional", "Ministerio de Desarrollo Agrario y Riego", "Programa Subsectorial de Irrigaciones", ("Marlene Guevara Díaz", "Ingeniera Agrícola"), "Dirección de Gestión de Riego Tecnificado")
LUGAR, UTM, ALTURA, REGION = ("Amazonas", "Bagua", "El Parco", "La Tranquilla"), (772630, 9376150, "17 - M"), 584, "Selva"
HIDRO = ("Atlántico", "Marañón", "Utcubamba", None)
VIAS = [("Bagua", "El Parco", 11, .4, "Carretera asfaltada", "R"), ("El Parco", "La Tranquilla", 4.3, .2, "Carretera afirmada", "R")]
OUA, FORMAL = ("Marañón", "Bagua Santiago", "Junta de Usuarios Bagua", "Comisión de Usuarios El Parco", "Comité de Usuarios La Tranquilla", None), True
FUENTES = {"Quebrada": ("Amojao", 773210, 9377420, "17 - M", 655)}
SITUACION = ["El caserío La Tranquilla tiene 28 ha con turno de riego de la quebrada Amojao, que se riegan por inundación.", "En la época seca el turno se alarga hasta 20 días y las flores del cacao se caen. El rendimiento es de 620 kg por hectárea, la mitad del promedio de Bagua."]
CLAVE_SITUACION = "las flores del cacao se caen"
PROBLEMA, OBJETIVO = "Bajo rendimiento de los cultivos en el caserío La Tranquilla.", "Mejora del rendimiento de los cultivos en el caserío La Tranquilla."
AFECTADA = ("Rural", ("Junta de Usuarios Bagua", "Comisión de Usuarios El Parco", None), 148, 592, "Registro de la comisión de usuarios, 2025")
OBJETIVA = ("Rural", ("Comité de Usuarios La Tranquilla", None, None), 31, 127, "Encuesta a los beneficiarios, febrero de 2026")
INDICADORES = [("Rendimiento agrícola del cacao", 620, 1350, "Registro de acopio de la cooperativa"), ("Eficiencia de aplicación del riego", 40, 80, "Medición en campo del programa")]
INVOLUCRADOS = [("Comité de Usuarios La Tranquilla", "Local", "Organización de usuarios", "Beneficiario", "Producir cacao de calidad todo el año", "Paga su parte y cuida los equipos"), ("Programa Subsectorial de Irrigaciones", "Nacional", "MIDAGRI", "Cooperante", "Ampliar el riego tecnificado en la selva alta", "Ejecuta la obra y capacita"),
                ("Cooperativa cacaotera", "Regional", "Organización privada", "Cooperante", "Tener más volumen de cacao", "Compra la cosecha a precio pactado")]
ALTERNATIVAS = ("Presurizado: microaspersión y aspersión fija", None)
HORIZONTE, CLAVE_HORIZONTE = (10, "Coincide con la vida útil de las redes y con la edad productiva de la plantación de cacao."), "vida útil de las redes"
ACREDITA, CAUDAL = ("SI", "NO", "la Resolución Administrativa N° 0255-2020-ANA-ALA BAGUA SANTIAGO"), 36
OFERTA = ([36, 36, 36, 36, 32, 28, 24, 22, 24, 28, 32, 36], [6] * 12, [28] * 12, [12, 12, 12, 12, 10, 8, 8, 8, 8, 10, 12, 12])
FUENTE_OFERTA = "Aforos mensuales de la quebrada Amojao, 2024-2025"
ETO, PEF = [4, 3.9, 3.8, 3.7, 3.6, 3.5, 3.8, 4.2, 4.4, 4.4, 4.3, 4.1], [1.6, 2.2, 2.6, 2.1, 1.1, .7, .5, .4, .8, 1.5, 1.5, 1.5]
SIN = ("GRAVEDAD POR INUNDACIÓN", .4)
CEDULA_SIN = [("GRAVEDAD", "CACAO", [20] * 12), ("GRAVEDAD", "PASTO ELEFANTE", [8] * 12)]
KC_SIN = [[1, 1, 1, 1, 1.05, 1.05, 1.05, 1.05, 1.05, 1.05, 1, 1], [.9] * 12]
FUENTE_SIN = "Encuesta parcelaria del programa, 2025"
CON = [(20, "MICROASPERSIÓN", 85), (8, "ASPERSIÓN", 75)]
CEDULA_CON = [("MICROASPERSIÓN", "CACAO", [20] * 12), ("ASPERSIÓN", "PASTO ELEFANTE", [8] * 12)]
KC_CON = KC_SIN
FUENTE_CON = "Misma encuesta; los productores mantienen sus cultivos"
TECNICO = ("El sistema riega 28 ha en dos sectores, uno de 20 ha y otro de 8 ha, con turnos de seis horas.", "El reservorio existente queda 48 metros sobre las parcelas, a 600 metros del caserío.", "Se eligió la microaspersión porque moja la zona de raíces del cacao y mejora la humedad que necesita la flor.")
DESCRIPCION = "Toma en la quebrada Amojao, sedimentador, línea de aducción de HDPE, filtro de anillos, redes enterradas, microaspersores en 20 ha de cacao y aspersores fijos en 8 ha de pasto."
EXPEDIENTE = 41700
COMUNES = {22: ("Toma en quebrada o río", 1, 19600, 36), 23: ("Tubería de HDPE", 970, 84.7, 22), 24: ("Concreto", 1, 12900, 22), 28: ("Cabezal de filtrado", 2, 15800, 40), 29: ("Tubería de PVC", 1315, 52.3, 22), 30: ("Tubería de PVC", 3890, 28.9, 8), 33: ("Varios", 1, 22600, None)}
PARCELARIA, CAPACITACION, ASISTENCIA = ("Riego por microaspersión", 10900), (1, 14900), (2, 18700)
FUENTE_COSTOS, HP = "Costos de proyectos del programa liquidados en 2025", None
PLAZOS = [(F(2027, 3, 1), F(2027, 5, 14)), (F(2027, 6, 14), F(2027, 11, 12)), (F(2027, 11, 15), F(2027, 12, 10)), (F(2028, 1, 10), F(2028, 12, 15))]
AVANCE = [[1, 0, 0, 0, 0, 0], [0, .15, .5, .35, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0]]
PUBLICO, MODALIDAD = .8, ("administración directa", "ADMINISTRACIÓN DIRECTA")
REPOSICION, REPONE = None, ""
OYM_SIN, OYM_CON, BOMBEO_SIN, BOMBEO_CON = (4300, 350, 520), (5800, 2900, 640), None, None
BENEF_SIN = [], [("CACAO", 20, 620, 21.5, 5900), ("PASTO ELEFANTE", 8, 90000, .12, 4200)]
BENEF_CON = [], [("CACAO", 20, [700, 950, 1200, 1350, 1350, 1350, 1350, 1350, 1350, 1350], 21.5, [7200, 7800, 8400, 8900, 8900, 8900, 8900, 8900, 8900, 8900]), ("PASTO ELEFANTE", 8, 150000, .12, 5600)]
OPERADOR, ACUERDOS = "Comité de Usuarios La Tranquilla, con un gasfitero capacitado por el programa", [("Convenio N° 044-2026 con el programa", "Mantener el sistema durante diez años")]
PELIGROS, CERTIFICADO, IMPACTOS, FECHA = None, False, [[("Ruido de la excavadora", "Trabajo solo de día", None), ("Remoción de suelo en la línea de aducción", "Reposición de la capa orgánica", 5200)], [("Envases de fertilizantes", "Triple lavado y acopio en la cooperativa", 800)]], F(2026, 9, 11)
CONFLICTOS, CORRIGE, PROHIBIDOS = {}, {}, {}
DOCUMENTOS = [("01_Estudio_de_Preinversion.docx", "Estudio de preinversión", [*IDENTIDAD, *DIAGNOSTICO, *AGUA, s_tecnico, s_descripcion, s_ambiente, s_fecha]),
              ("02_Costos_y_Beneficios.xlsx", "Costos y beneficios", [s_presupuesto, s_plazos, s_avance, s_oym, s_benef_sin, s_benef_con]),
              ("03_Informe_de_Gestion.pdf", "Informe de gestión", [s_financiamiento, s_sostenibilidad, s_riesgos, s_rentabilidad])]
LEEME = """Qué prueba: caso de CONTROL, no usado para afinar. Casi todo en un Word largo, cultivos permanentes con dato por año y con dato único, entidad del gobierno nacional, zona segura (sin peligros), sin reposición.
Sin dato: alternativa 2, microcuenca, bombeo, reposición, peligros."""
