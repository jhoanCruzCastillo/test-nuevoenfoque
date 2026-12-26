"""Puesto de salud: solo registro simplificado, en emergencia."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, z

TITULO = "Ayabaca: reposición de equipos y reparación menor en un puesto de salud (solo registro simplificado)"
NOMBRE = "Adquisición de congeladora de vacunas, grupo electrógeno y camillas; construcción de cerco perimétrico; en el Puesto de Salud Yanchalá, distrito y provincia de Ayabaca, departamento de Piura"
CODIGO = 2733960
DECRETO = ("Decreto Supremo N° 118-2027-PCM", "que declara el estado de emergencia por lluvias en distritos de Piura")
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud", "Establecimientos de salud del primer nivel de atención")
SERVICIO = "Atención de servicios de salud básicos"
CALIDAD = [("Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada", "Establecimientos de salud", 1)]
ESPACIO = "Distrital: Ayabaca"
OPMI = ("Gobierno Regional", "Gobierno Regional de Piura", "Subgerencia Regional de Programación e Inversiones", "Econ. Hilda Calle Jaramillo")
UF = ("Gobierno Regional", "Gobierno Regional de Piura", "Unidad Formuladora de la Subregión de Salud Luciano Castillo", "Ing. Jaime Rentería Abad")
UEI = ("Gobierno Regional", "Gobierno Regional de Piura", "Gerencia Subregional Morropón Huancabamba", "Ing. Tania Guerrero Elera")
UEP = "1021 Gerencia Subregional Morropón Huancabamba"
UP, UP_CODIGO = "Puesto de Salud Yanchalá", ("Código RENIPRESS", "00002071")
UBICACION = [("Piura", "Ayabaca", "Ayabaca", "Yanchalá", "643 870 E, 9 486 220 N, zona 17S")]
ACTIVOS = [A(5, "Adquisición", "Congeladora de vacunas", "Equipo", "Unidad", 1, 28700, F(2027, 6, 1), F(2027, 6, 30), z(3), 1150),
           A(5, "Adquisición", "Grupo electrógeno", "Equipo", "Unidad", 1, 46800, F(2027, 6, 1), F(2027, 6, 30), z(3), 2300),
           A(5, "Adquisición", "Camillas de examen", "Mobiliario", "Unidad", 4, 11200, F(2027, 6, 1), F(2027, 6, 30), z(3), 300),
           A(2, "Construcción", "Cerco perimétrico", "Infraestructura", "m", 126, 157500, F(2027, 5, 3), F(2027, 7, 30), z(2, 4), 900)]
APARTE = (None, (8400, 9450, 3150))
INICIO, PLAZO, OPERA, ANIOS = (4, 2027), 5, (9, 2027), 5
GESTION = (None, (0, [3]))
PROHIBIDOS = {f"E{fil(424)}": ["abril de 2027"], f"C{B.F1}": B.TIPOS}  # noqa: F405
DOCUMENTOS = [("01_Informe_IOARR.docx", "Informe de la IOARR", [s_nombre, s_brecha, s_organos, s_up, "La congeladora dejó de funcionar en enero de 2027, el grupo electrógeno tiene 19 años y las camillas están oxidadas. El puesto no tiene cerco y los animales entran al patio de espera."]),  # noqa: F405
              ("02_Costos_y_Cronograma.pdf", "Costos y cronograma", [s_costos, s_cronograma, s_mantenimiento]), ("03_Acuerdo_scan.pdf", "Acuerdo de financiamiento", [s_gestion])]  # noqa: F405
LEEME = """Qué prueba: solo el registro simplificado (D, E y F vacíos aunque el informe comente el estado de los activos), marco de un decreto supremo de emergencia, dos tipos de IOARR, costos pequeños.
Sin dato: todo el registro completo, control concurrente."""
