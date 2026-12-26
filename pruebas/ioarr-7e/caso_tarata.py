"""Mercado municipal con el techo colapsado por una nevada (caso de control), con archivos poco comunes."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Tarata: mercado municipal con techo colapsado por una nevada"
NOMBRE = "Reparación de cobertura metálica, instalaciones eléctricas y puestos de venta; adquisición de cámara frigorífica, balanzas y grupo electrógeno; en el Mercado Municipal de Tarata, distrito y provincia de Tarata, departamento de Tacna"
DECRETO = ("330-2026-PCM", None, "en 22 distritos de Tacna, Puno y Moquegua por impacto de daños a consecuencia de nevadas y granizadas")
FUNCION = ("08 Comercio", "021 Comercio", "0043 Promoción del comercio interno", "Producción")
OPMI = ("Gobierno Local", "Municipalidad Provincial de Tarata", "Oficina de Programación Multianual de Inversiones", "Ing. Com. Wilfredo Ticona Copaja")
UF = ("Gobierno Local", "Municipalidad Provincial de Tarata", "Unidad Formuladora", "Arq. Milagros Cutipa Ale")
UEI = ("Gobierno Local", "Municipalidad Provincial de Tarata", "Gerencia de Infraestructura y Desarrollo Urbano", "Ing. Efraín Copa Huanca")
UP, UP_CODIGO = "Mercado Municipal de Tarata", None
UBICACION = [("Tacna", "Tarata", "Tarata", "Tarata", "392 480 E, 8 066 150 N, zona 19S")]
MANTIENE = ("la Gerencia de Servicios Públicos y Gestión Ambiental", ", con los derechos que pagan los comerciantes")
SITUACION = [("Características del servicio antes de la nevada", "El mercado, de 2004, tiene 1 260 m2 techados con plancha metálica sobre tijerales, 74 puestos, una cámara frigorífica de 12 m3 y energía de la red pública. Atendía a unas 900 personas por día."),
             ("Daños ocurridos", "La noche del 30 de noviembre de 2026 cayeron 55 centímetros de nieve. Cedieron cinco tijerales y 730 m2 de cobertura, que al caer rompieron el tendido eléctrico, 31 puestos, la cámara frigorífica y las balanzas. Los comerciantes venden en la calle, sin refrigeración para carnes y lácteos. Se esperan más nevadas hasta marzo y heladas todo el año.")]
SOLUCION = "La cobertura se rehace con tijerales reforzados para una carga de nieve de 100 kg/m2, con mayor pendiente y panel aislante. El tendido eléctrico se renueva con tubería conduit y tableros con diferencial. Los puestos se reconstruyen en acero inoxidable y melamina. La cámara frigorífica nueva trabaja a dos temperaturas y el grupo electrógeno la sostiene durante los cortes."
ACTIVOS = [A(0, "Reparación", "Cobertura metálica", "Infraestructura", "m2", 730, 401500, z(2, 4)), A(0, "Reparación", "Instalaciones eléctricas", "Infraestructura", "Punto", 118, 64900, z(4)), A(0, "Reparación", "Puestos de venta", "Infraestructura", "Unidad", 31, 130200, z(4, 5)),
           A(1, "Adquisición", "Cámara frigorífica de 12 m3", "Equipamiento", "Unidad", 1, 89700, z(5)), A(1, "Adquisición", "Balanzas electrónicas", "Equipamiento", "Unidad", 40, 25600, z(5)), A(1, "Adquisición", "Grupo electrógeno de 60 kW", "Equipamiento", "Unidad", 1, 78300, z(5))]
FACTOR_EN_DOC = {"Equipamiento": "Equipos"}
APARTE, APARTE_PESOS = (21500, 33800, 8200), (z(1), z(2, 5), z(6))
INICIO, PLAZO, MODALIDAD = (2, 2027), 6, 0
PROHIBIDOS = {f"H{B.D2}": [1260], f"H{B.D2 + 2}": [74]}
DOCUMENTOS = [("01_Resumen_de_la_Inversion.pptx", "Resumen de la inversión", [s_nombre, s_emergencia, s_up, s_funcion]), ("02_Organos_y_Gestion.csv", "Órganos y gestión", [s_organos]), ("03_Memoria.pdf", "Memoria descriptiva", [s_solucion, s_situacion, s_mantiene, s_modalidad]),  # noqa: F405
              ("04_Costos_scan.pdf", "Costos", [s_costos]), ("05_Cronogramas.docx", "Cronogramas", [s_cronograma, s_metas])]  # noqa: F405
LEEME = """Qué prueba: CASO DE CONTROL. Presentación, CSV, costos escaneados, la solución antes que la situación, cantidades totales que no son la meta.
Sin dato: código único, UEP, código de la unidad productora, control concurrente, registro fuera de plazo."""
