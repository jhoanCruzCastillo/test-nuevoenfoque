"""Planta de tratamiento de aguas residuales (caso de control): se llenó cuando la ficha ya estaba afinada con los otros ocho."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, cont, z

TITULO = "Juliaca: ampliación marginal del tratamiento de aguas residuales y reposición de equipos de bombeo"
NOMBRE = "Ampliación marginal del servicio de tratamiento de aguas residuales; adquisición de electrobombas, laboratorio portátil y tableros; en la Planta de Tratamiento de Aguas Residuales Chilla, distrito de Juliaca, provincia de San Román, departamento de Puno"
CODIGO = 2731068
FUNCION = ("18 Saneamiento", "040 Saneamiento", "0088 Saneamiento urbano", "Vivienda, Construcción y Saneamiento", "Tratamiento de aguas residuales")
SERVICIO = "Servicio de tratamiento de aguas residuales para disposición final"
CALIDAD = [("Porcentaje de volumen de aguas residuales tratadas en condiciones inadecuadas", "m3/día", 1400)]
COBERTURA = [("Porcentaje de volumen de aguas residuales no tratadas", "m3/día", 1250)]
ESPACIO = "Provincial: San Román"
OPMI = ("Gobierno Local", "Municipalidad Provincial de San Román", "Oficina General de Programación Multianual de Inversiones", "Econ. Fredy Mamani Coaquira")
UF = ("Gobierno Local", "Empresa Municipal de Saneamiento de San Román S.A.", "Gerencia de Ingeniería", "Ing. Yenny Condori Ticona")
UEI = ("Gobierno Local", "Empresa Municipal de Saneamiento de San Román S.A.", "Gerencia Operacional", "Ing. Rolando Apaza Quispe")
UEP = "501422 Empresa Municipal de Saneamiento de San Román S.A."
UP, UP_CODIGO = "Planta de Tratamiento de Aguas Residuales Chilla", ("Código de la planta en el registro del Sector", "PTAR-21-0007")
UBICACION = [("Puno", "San Román", "Juliaca", "Chilla", "378 215 E, 8 285 640 N, zona 19S")]
ACTIVOS = [A(1, "Instalación", "Reactor biológico compacto", "Infraestructura", "Unidad", 1, 1986000, F(2027, 5, 3), F(2027, 10, 29), z(4, 9), 88400),
           A(5, "Adquisición", "Laboratorio portátil de calidad del agua", "Equipo", "Unidad", 2, 97800, F(2027, 9, 1), F(2027, 9, 30), z(8), 5600),
           A(5, "Adquisición", "Electrobombas sumergibles de aguas residuales", "Equipo", "Unidad", 6, 742500, F(2027, 7, 1), F(2027, 8, 31), z(6, 7), 31200),
           A(5, "Adquisición", "Tableros eléctricos de control", "Equipo", "Unidad", 4, 213600, F(2027, 8, 2), F(2027, 8, 31), z(7), 9300)]
APARTE, APARTE_PESOS = ((128500, 163200, 42700), (7300, 0, 3100)), (z(1, 3), z(4, 9), z(10))
INICIO, PLAZO, OPERA, ANIOS = (2, 2027), 10, (12, 2027), 7
SITUACION = [("Ampliación marginal del servicio de tratamiento", "tratamiento", None, "el Oficio de primera inscripción N° 0231-2026 presentado a la SUNARP", "EMS-PT-0004"), ("Reposición de las electrobombas sumergibles", "electrobombas", None, None, "EMS-EB-0112")]
MANTIENE = ("Empresa Municipal de Saneamiento de San Román S.A.", None)
AMS = dict(sustento="La planta recibe 1 250 metros cúbicos por día más de los que puede tratar, y ese caudal llega al río Coata sin tratamiento. Con un reactor compacto en el terreno libre de la planta se atiende a los barrios que ya están conectados a la red.",
           poblacion=(118000, 131400), capacidad=("Metros cúbicos por día", 14600, 14100, 15850))
REPOSICION = dict(sustento="Cuatro de las seis electrobombas están fuera de servicio y las otras dos trabajan sin relevo desde 2024; el rebobinado de los motores ya no es posible porque el fabricante dejó de producir los repuestos. Su vida útil terminó en 2022.",
                  activos=[("Laboratorio portátil de calidad del agua", "Maleta con medidor multiparámetro, turbidímetro y colorímetro"), ("Electrobombas sumergibles de aguas residuales", "Electrobomba de 45 kW para sólidos de 80 milímetros, con camisa de enfriamiento, sensor de humedad y pedestal de acople rápido"),
                           ("Tableros eléctricos de control", "Tablero con variador de velocidad y pantalla de operación")], fuera=("Laboratorio portátil de calidad del agua", "Tableros eléctricos de control"), otras="Cambio de las guías de izaje de la cámara de bombeo y capacitación de los operadores en mantenimiento preventivo.", datos=(15, "Muy malo", 74800, 10, 31200))
GESTION = ((1, [1, 2]), (1, [1]))
PROHIBIDOS = {f"F{fil(67)}": [CODIGO], f"H{fil(188)}": [14600]}  # noqa: F405
DOCUMENTOS = [("01_Expediente_de_la_IOARR.docx", "Expediente de la IOARR", [s_nombre, s_organos, s_brecha, s_up, s_mantiene]),  # noqa: F405
              ("02_Informe_Operativo.pdf", "Informe operativo de la planta", [s_servicio, s_reposicion, "En el año 2024 la planta gastó S/ 212 000 en energía eléctrica."]),  # noqa: F405
              ("03_Situacion_Legal_scan.pdf", "Situación legal y patrimonial", [s_situacion]), ("04_Mantenimiento_y_Metas.docx", "Metas y mantenimiento", [s_metas, s_mantenimiento]),  # noqa: F405
              ("05_Costos_y_Cronograma.xlsx", "Costos y cronograma", [s_costos, s_cronograma, s_gestion])]  # noqa: F405
LEEME = """Qué prueba: CASO DE CONTROL. Ampliación marginal del servicio (con población, no conexiones) y reposición, con los dos registros, brecha de calidad y de cobertura, saneamiento físico legal en trámite y siete años de mantenimiento.
Sin dato: decreto supremo, control concurrente, organización privada, supervisión del registro simplificado."""
