"""Hospital dañado por un sismo: muchos equipos que se reponen y una obra de reparación."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Ilo: reposición de equipos de un hospital dañado por un sismo"
NOMBRE = "Adquisición de equipos biomédicos, mobiliario clínico y ambulancia; reparación de sala de operaciones y red de oxígeno; en el Hospital II-1 Ilo, distrito de Ilo, provincia de Ilo, departamento de Moquegua"
CODIGO = 2753381
DECRETO = ("333-2026-PCM", None, "en las provincias de Ilo y Mariscal Nieto por impacto de daños a consecuencia de movimiento sísmico")
FUNCION = ("20 Salud", "044 Salud individual", "0097 Atención médica especializada", "Salud")
OPMI = ("Gobierno Regional", "Gobierno Regional de Moquegua", "Oficina de Programación Multianual de Inversiones", "Econ. Raúl Coayla Mamani")
UF = ("Gobierno Regional", "Gobierno Regional de Moquegua", "Unidad Formuladora de la Dirección Regional de Salud", "Ing. Biom. Silvia Zeballos Cori")
UEI = ("Gobierno Regional", "Gobierno Regional de Moquegua", "Unidad Ejecutora Hospital Ilo", "M.C. Alberto Flor Vizcarra")
UEP = "402 Salud Ilo"
UP, UP_CODIGO = "Hospital II-1 Ilo", ("Código RENIPRESS", "00002843")
UBICACION = [("Moquegua", "Ilo", "Ilo", "Ilo", "251 960 E, 8 046 730 N, zona 19S")]
MANTIENE = ("la Unidad de Servicios Generales y Mantenimiento", " del Hospital Ilo")
SITUACION = [("Situación operativa antes del sismo", "El hospital atendía en promedio 5 200 consultas y 140 cirugías por mes con 62 camas, dos salas de operaciones y equipamiento de 2018, con mantenimiento al día."),
             ("Daños que dejó el sismo", "El sismo de magnitud 7,2 del 26 de noviembre de 2026 hizo caer el falso techo y las lámparas de la sala de operaciones 1, rompió la red de oxígeno en 180 metros y volcó los estantes del almacén de equipos. Once tipos de equipo quedaron irreparables según el informe de baja del área de ingeniería clínica. Se operan solo emergencias y las cirugías programadas se derivan a Tacna. Hay riesgo de tsunami en el malecón, pero el hospital está a 38 metros de altitud.")]
SOLUCION = "Se repone cada equipo con uno de iguales prestaciones, con anclaje sísmico y capacitación de los usuarios. En la sala de operaciones 1 se rehace el falso techo con perfilería arriostrada, el piso vinílico conductivo y las instalaciones eléctricas; la red de oxígeno se tiende en cobre tipo K con uniones flexibles en las juntas."
ACTIVOS = [A(1, "Adquisición", "Máquina de anestesia", "Equipamiento", "Unidad", 2, 398000, z(4)), A(1, "Adquisición", "Monitor multiparámetro", "Equipamiento", "Unidad", 14, 322000, z(3)), A(1, "Adquisición", "Ventilador volumétrico", "Equipamiento", "Unidad", 5, 465000, z(4)),
           A(1, "Adquisición", "Desfibrilador", "Equipamiento", "Unidad", 4, 118000, z(3)), A(1, "Adquisición", "Lámpara cialítica de techo", "Equipamiento", "Unidad", 2, 156000, z(4)), A(1, "Adquisición", "Mesa de operaciones eléctrica", "Equipamiento", "Unidad", 1, 142500, z(4)),
           A(1, "Adquisición", "Autoclave de 250 litros", "Equipamiento", "Unidad", 1, 287000, z(5)), A(1, "Adquisición", "Ecógrafo Doppler", "Equipamiento", "Unidad", 2, 356000, z(3)), A(1, "Adquisición", "Bomba de infusión", "Equipamiento", "Unidad", 30, 174000, z(3)),
           A(1, "Adquisición", "Camas hospitalarias mecánicas", "Mobiliario", "Unidad", 18, 97200, z(3)), A(1, "Adquisición", "Ambulancia tipo II", "Vehículo", "Unidad", 1, 386000, z(5)),
           A(0, "Reparación", "Sala de operaciones 1", "Infraestructura", "m2", 64, 268800, z(2, 4)), A(0, "Reparación", "Red de oxígeno medicinal", "Infraestructura", "m", 180, 99000, z(2, 3))]
APARTE, APARTE_PESOS = (28400, 36700, 9300), (z(1), z(2, 5), z(6))
INICIO, PLAZO, MODALIDAD = (1, 2027), 6, 1
PROHIBIDOS = {f"I{B.CONTROL}": [65000]}
DOCUMENTOS = [("01_Informe_de_Danos.pdf", "Informe de daños", [s_emergencia, s_situacion]), ("02_Propuesta.pptx", "Propuesta de la IOARR", [s_nombre, s_solucion, s_up, s_mantiene]), ("03_Institucional.docx", "Datos institucionales", [s_organos, s_funcion, s_modalidad]),  # noqa: F405
              ("04_Metas_y_Costos.xlsx", "Metas y costos", [s_costos]), ("05_Cronogramas.xlsx", "Cronogramas", [s_cronograma, s_metas])]  # noqa: F405
LEEME = """Qué prueba: trece activos (reposición de equipos, mobiliario y un vehículo, y rehabilitación), presentación de diapositivas, metas y cronogramas en libros distintos, el código RENIPRESS con ceros a la izquierda.
Sin dato: control concurrente, registro fuera de plazo."""
