"""Terreno e interferencias para un proyecto futuro."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, cont, z

TITULO = "Ilo: adquisición anticipada de terreno y liberación de interferencias para un terminal terrestre"
NOMBRE = "Adquisición de terreno y reubicación de redes de servicios para el Terminal Terrestre de Ilo, distrito y provincia de Ilo, departamento de Moquegua"
CODIGO = 2718846
FUNCION = ("15 Transporte", "033 Transporte terrestre", "0067 Vías urbanas", "Transportes y Comunicaciones", "Terminales terrestres")
SERVICIO = "Servicio de embarque y desembarque terrestre de pasajeros"
CALIDAD = [("Porcentaje de terminales terrestres que operan en condiciones inadecuadas", "Terminal terrestre", 1)]
ESPACIO = "Provincial: Ilo"
OPMI = ("Gobierno Local", "Municipalidad Provincial de Ilo", "Oficina de Programación Multianual de Inversiones", "Econ. Marco Ticona Chata")
UF = ("Gobierno Local", "Municipalidad Provincial de Ilo", "Subgerencia de Preinversión", "Arq. Fiorella Mamani Calizaya")
UEI = ("Gobierno Local", "Municipalidad Provincial de Ilo", "Gerencia de Inversión Pública", "Ing. Renzo Cutipa Flores")
UEP = "301297 Municipalidad Provincial de Ilo"
UP = "Terminal Terrestre de Ilo"
UBICACION = [("Moquegua", "Ilo", "Ilo", "Ilo", "251 480 E, 8 046 730 N, zona 19S")]
ACTIVOS = [A(3, "Adquisición", "Terreno para el nuevo terminal", "Terreno", "m2", 14800, 3256000, F(2027, 4, 1), F(2027, 9, 30), z(3, 8), None),
           A(4, "Reubicación de redes eléctricas y de agua", None, "Infraestructura", "m", 1260, 819000, F(2027, 8, 2), F(2027, 11, 30), z(7, 10), None)]
APARTE, APARTE_PESOS = ((61200, 38400, 14600), None), (z(1, 3), z(7, 10), z(11))
INICIO, PLAZO, OPERA, ANIOS = (2, 2027), 11, (1, 2028), 0
SITUACION = [("Terreno para el nuevo terminal, por adquirir", "Terreno", ("11007319", "Ilo"), None, None)]
_PI = "Mejoramiento y ampliación del servicio de embarque y desembarque terrestre de pasajeros en la ciudad de Ilo, distrito y provincia de Ilo, departamento de Moquegua"
TERRENO = dict(plan="el Programa Multianual de Inversiones 2027-2029 de la Municipalidad Provincial de Ilo, aprobado con la Resolución de Alcaldía N° 088-2026-MPI", codigo=("código único", 2690417),
               principal="Construcción de un terminal de 22 rampas con patio de maniobras, salas de embarque y estacionamiento, que reemplaza al local actual del centro de la ciudad.", area=14800, donde=[("Moquegua", "Ilo", "Ilo", "Pampa Inalámbrica", "255 910 E, 8 048 265 N, zona 19S")],
               sustento="El programa arquitectónico necesita 9 600 m2 techados y de patio más 5 200 m2 de vías de acceso y áreas verdes. El terreno es plano, está fuera de la quebrada y tiene factibilidad de agua, desagüe y electricidad.", normas="Norma A.110 Transportes y Comunicaciones del Reglamento Nacional de Edificaciones, artículos 5 y 6; plan de desarrollo urbano de Ilo, zonificación OU.")
INTERFERENCIAS = (_PI, [("Red eléctrica de media tensión", "255 874 E, 8 048 190 N; 256 020 E, 8 048 240 N"), ("Red de agua potable de 160 mm", "255 902 E, 8 048 301 N"), ("Buzones de telecomunicaciones", "255 948 E, 8 048 277 N"), ("Canal de riego lateral 4", "256 011 E, 8 048 322 N")])
GESTION = ((1, [1, 2]), None)
PROHIBIDOS = {f"K{fil(220)}": [CODIGO], "E10": [2690417], f"F{B.PI_INT}": [cont("Adquisición de terreno")]}  # noqa: F405
DOCUMENTOS = [("01_Memoria.docx", "Memoria descriptiva", [s_nombre, s_brecha, s_organos, s_up, s_situacion]), ("02_Informe_de_la_UF_Terreno.pdf", "Informe de la UF sobre el terreno", [s_terreno]),  # noqa: F405
              ("03_Interferencias.xlsx", "Interferencias", [s_interferencias]), ("04_Costos.docx", "Costos y programación", [s_costos, s_cronograma, s_metas, s_gestion, "Esta inversión no requiere costo de mantenimiento propio: lo tendrá el terminal cuando se construya."])]  # noqa: F405
LEEME = """Qué prueba: adquisición anticipada de terrenos y liberación de interferencias para un proyecto futuro (dos códigos y dos nombres que se pueden confundir), un activo sin nombre porque la liberación de interferencias no lo lleva, sin mantenimiento.
Sin dato: código de la unidad productora, responsable del mantenimiento, costo de mantenimiento, registro simplificado."""
