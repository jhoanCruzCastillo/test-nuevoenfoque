"""Institución educativa inundada: rehabilitación de aulas y reposición de mobiliario y equipos."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Piura: colegio inundado, rehabilitación de aulas y reposición de mobiliario y equipos"
NOMBRE = "Reparación de pabellón de aulas, servicios higiénicos y cobertura; adquisición de mobiliario de aula, computadoras portátiles y proyectores; en la Institución Educativa 14132 Víctor Raúl, distrito de Catacaos, provincia de Piura, departamento de Piura"
CODIGO = 2751204
DECRETO = ("318-2026-PCM", "345-2026-PCM", "en 41 distritos de los departamentos de Piura y Tumbes por impacto de daños a consecuencia de intensas precipitaciones pluviales")
SINPAD = 238417
FUNCION = ("22 Educación", "047 Educación básica", "0104 Educación primaria", "Educación")
OPMI = ("Gobierno Local", "Municipalidad Provincial de Piura", "Oficina de Programación Multianual de Inversiones", "Econ. Marlene Yarlequé Sosa")
UF = ("Gobierno Local", "Municipalidad Provincial de Piura", "Unidad Formuladora de Estudios y Proyectos", "Ing. Orlando Chero Ipanaqué")
UEI = ("Gobierno Local", "Municipalidad Provincial de Piura", "Gerencia de Infraestructura y Proyectos", "Arq. Lucía Palacios Nole")
UEP = "301529 Municipalidad Provincial de Piura"
UP, UP_CODIGO = "Institución Educativa 14132 Víctor Raúl", ("Código modular", "0418236")
UBICACION = [("Piura", "Piura", "Catacaos", "Pedregal Chico", "533 418 E, 9 414 260 N, zona 17S")]
MANTIENE = ("la Unidad de Gestión Educativa Local La Unión", ", con el apoyo de la asociación de padres de familia en la limpieza de techos")
SITUACION = [("Situación antes del desastre", "El colegio tenía tres pabellones de un piso, de albañilería confinada, con 14 aulas en uso, un aula de innovación y dos baterías de baños para 462 alumnos de primaria. Los techos aligerados y las coberturas livianas estaban en estado regular y el mobiliario tenía cuatro años de uso."),
             ("Situación después del desastre", "El 9 de noviembre de 2026 el dren Sechura se desbordó y el agua llegó a 1,10 metros dentro del pabellón B. Se levantaron los pisos de seis aulas, se desprendió el tarrajeo, colapsó la red de desagüe de una batería y el viento arrancó 310 m2 de cobertura. Se perdieron las carpetas de esas aulas y los equipos del aula de innovación. Las clases se dictan en dos turnos en el pabellón A."),
             ("Otros peligros existentes", "El terreno está en zona sísmica 4 y tiene napa freática a 1,8 metros.")]
SOLUCION = "Se renuevan los pisos con losa de concreto de 10 centímetros sobre afirmado, se repone el tarrajeo con mortero impermeabilizado hasta 1,50 metros y se rehace la red de desagüe de la batería con tubería de PVC de 4 pulgadas. La cobertura nueva es de panel termoacústico sobre correas de acero galvanizado. El mobiliario es de polipropileno y estructura metálica, resistente a la humedad, y los equipos se guardan en un gabinete elevado."
ACTIVOS = [A(0, "Reparación", "Pabellón de aulas", "Infraestructura", "m2", 428, 684800, z(3, 6)), A(0, "Reparación", "Batería de servicios higiénicos", "Infraestructura", "m2", 46, 138000, z(3, 4)),
           A(0, "Reparación", "Cobertura liviana del pabellón", "Infraestructura", "m2", 310, 93000, z(5, 6)), A(1, "Adquisición", "Mobiliario de aula", "Mobiliario", "Módulo", 180, 61200, z(6)),
           A(1, "Adquisición", "Computadoras portátiles", "Equipamiento", "Unidad", 24, 67200, z(6)), A(1, "Adquisición", "Proyectores multimedia", "Equipamiento", "Unidad", 6, 19800, z(6))]
FACTOR_EN_DOC = {"Equipamiento": "Equipo"}
APARTE, APARTE_PESOS = (38600, 51400, 12500), (z(1, 2), z(3, 6), z(7))
INICIO, PLAZO, MODALIDAD = (1, 2027), 7, 1
CONFLICTOS = {f"H{B.D2 + 4}": [24, 20]}
PROHIBIDOS = {f"H{B.D2}": [620], f"I{B.D2}": [1240000]}
DOCUMENTOS = [("01_Ficha_de_la_Inversion.pdf", "Ficha de la inversión", [s_nombre, s_emergencia, s_funcion, s_organos, s_up]),  # noqa: F405
              ("02_Evaluacion_de_Danos_EDAN.pdf", "Evaluación de daños (EDAN)", [s_situacion, ("Daños registrados en el formulario EDAN", ["Elemento", "Área afectada (m2)", "Pérdida estimada (S/)"], [["Aulas, patios y veredas", 620, 1240000], ["Cobertura", 310, 105000], ["Mobiliario", "", 73000]])]),  # noqa: F405
              ("03_Propuesta_Tecnica.docx", "Propuesta técnica", [s_solucion, s_mantiene, s_modalidad]), ("04_Costos_y_Cronogramas.xlsx", "Costos y cronogramas", [s_costos, s_cronograma, s_metas]),  # noqa: F405
              ("05_Acta_de_la_Direccion.txt", "Acta de la dirección", ["La directora informa que se perdieron 20 computadoras portátiles del aula de innovación, que deben reponerse."])]
LEEME = """Qué prueba: rehabilitación y reposición por un desastre, situación en tres partes, prórroga, código SINPAD que no es el código único, áreas y pérdidas del EDAN que no son metas ni costos, un conflicto (cantidad de computadoras).
Sin dato: control concurrente, registro fuera de plazo."""
