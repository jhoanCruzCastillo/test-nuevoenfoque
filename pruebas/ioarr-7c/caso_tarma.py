"""Colegio: rehabilitación de aulas y reposición de mobiliario (más de 75 UIT) con equipos de 75 UIT o menos en el mismo formato."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, cont, z

TITULO = "Tarma: rehabilitación de aulas y reposición de mobiliario y equipos en una institución educativa"
NOMBRE = "Reparación de aulas; adquisición de mobiliario de aula, equipos de cómputo y proyectores; en la I.E. José Gálvez Moreno, distrito de Acobamba, provincia de Tarma, departamento de Junín"
CODIGO = 2714083
FUNCION = ("22 Educación", "047 Educación básica", "0105 Educación secundaria", "Educación", "Educación secundaria")
SERVICIO = "Servicio de educación secundaria"
CALIDAD = [("Porcentaje de locales educativos con el servicio de educación secundaria con capacidad instalada inadecuada", "Local educativo", 1)]
ESPACIO = "Distrital: Acobamba"
OPMI = ("Gobierno Local", "Municipalidad Provincial de Tarma", "Oficina de Programación Multianual de Inversiones", "Econ. Lidia Arroyo Camac")
UF = ("Gobierno Local", "Municipalidad Provincial de Tarma", "Subgerencia de Estudios y Proyectos", "Ing. Saúl Palian Ricse")
UEI = ("Gobierno Local", "Municipalidad Provincial de Tarma", "Gerencia de Obras y Desarrollo Urbano", "Ing. Nora Baldeón Inga")
UEP = "300852 Municipalidad Provincial de Tarma"
UP, UP_CODIGO = "Institución Educativa José Gálvez Moreno", ("Código modular", "0374128")
UBICACION = [("Junín", "Tarma", "Acobamba", "Acobamba", "427 316 E, 8 744 905 N, zona 18S")]
ACTIVOS = [A(6, "Reparación", "Aulas del pabellón B", "Infraestructura", "m2", 512, 921600, F(2027, 5, 3), F(2027, 8, 27), z(3, 6), 14200),
           A(5, "Adquisición", "Equipos de cómputo", "Equipo", "Unidad", 40, 168000, F(2027, 8, 2), F(2027, 8, 27), z(6), 6400),
           A(5, "Adquisición", "Mobiliario de aula", "Mobiliario", "Juego", 960, 447360, F(2027, 7, 1), F(2027, 9, 30), z(5, 7), 8900),
           A(5, "Adquisición", "Proyectores multimedia", "Equipo", "Unidad", 16, 73600, F(2027, 8, 2), F(2027, 8, 27), z(6), 2100)]
APARTE, APARTE_PESOS = ((46200, 41800, 15400), (5200, 0, 2600)), (z(1, 2), z(3, 7), z(8))
INICIO, PLAZO, OPERA, ANIOS = (3, 2027), 8, (11, 2027), 5
SITUACION = [("Rehabilitación de las aulas del pabellón B", "aulas del pabellón B", ("11038542", "Tarma"), None, "IE-0374128-B"), ("Reposición del mobiliario de aula", "mobiliario de aula", None, None, "7464-0831")]
MANTIENE = ("300 Educación Tarma", None)
REPOSICION = dict(sustento="El mobiliario de aula tiene 14 años de uso y cumplió su vida útil en 2023: 640 de las 960 carpetas están rotas o sin tablero y los alumnos comparten asiento. Las aulas donde se colocará quedan aptas con la reparación del pabellón B.",
                  activos=[("Mobiliario de aula", "Juego de mesa y silla unipersonal de tubo de acero y polipropileno, talla 5 y 6, según la norma técnica de mobiliario educativo"), ("Equipos de cómputo", "Computadora portátil de 14 pulgadas, 16 GB de memoria y disco sólido de 512 GB"),
                           ("Proyectores multimedia", "Proyector de 4 000 lúmenes con soporte de techo")], fuera=("Equipos de cómputo", "Proyectores multimedia"), otras="Retiro y baja del mobiliario antiguo y capacitación de los docentes de aula en el cuidado del mobiliario.", datos=(14, "Muy malo", 21300, 10, 8900))
REHAB_OBRA = dict(sustento="Las filtraciones del techo desprendieron el cielo raso y el tarrajeo de seis aulas del pabellón B y corroyeron las tuberías eléctricas. El informe de Defensa Civil de 2026 recomienda no usarlas en época de lluvias; la estructura está en buen estado.",
                  intervencion="Cambio de la cobertura de teja por panel termoacústico, resane y tarrajeo de muros, cielo raso nuevo, pintura e instalaciones eléctricas empotradas en seis aulas.", dimension=("m2", 2140, 512))
REHAB_DATOS = (27, "Malo", 9800, 15, 14200)
GESTION = ((1, [4]), (0, [4, 1]))
B1 = B.D1  # noqa: F405
CONFLICTOS = {f"H{fil(361)}": [15, 20]}  # noqa: F405
CORRIGE = {f"I{B.F1}": 934600, f"{B.MES[5]}{B.F2}": 243400}  # noqa: F405
SUBE = {f"I{B.TOTAL}": 13000}  # noqa: F405
PROHIBIDOS = {f"F{fil(67)}": [CODIGO], f"H{fil(115)}": [cont("APAFA")]}  # noqa: F405
DOCUMENTOS = [("01_Informe_de_Sustento.docx", "Informe de sustento de la IOARR", [s_nombre, s_brecha, s_organos, s_up]),  # noqa: F405
              ("02_Diagnostico_de_Activos.pdf", "Diagnóstico de los activos", [s_situacion, s_mantiene, s_rehabilita_obra, s_rehabilita_datos, "La APAFA colaborará con la limpieza de las aulas, pero no asume costos."]),  # noqa: F405
              ("03_Reposicion.docx", "Sustento de la reposición", [s_reposicion]), ("04_Costos.xlsx", "Estructura preliminar de costos", [s_costos]),  # noqa: F405
              ("05_Cronogramas.pdf", "Cronogramas", [s_cronograma, s_metas, s_mantenimiento]),  # noqa: F405
              ("06_Acta_de_Coordinacion_scan.pdf", "Acta de coordinación", [s_gestion, "La Subgerencia estima que las aulas rehabilitadas tendrán una vida útil de 20 años."]),  # noqa: F405
              ("07_Fe_de_Erratas.txt", "Fe de erratas", ["En la estructura preliminar de costos, el costo de inversión de la reparación de las aulas del pabellón B no es S/ 921 600 sino S/ 934 600.", "En la programación financiera, el mes 6 de las aulas del pabellón B no es S/ 230 400 sino S/ 243 400. Los demás datos no cambian."])]
LEEME = """Qué prueba: dos tipos de IOARR y los dos registros en un mismo formato (el cuadro de costos trae los cuatro activos juntos y desordenados), un conflicto (vida útil), fe de erratas, modalidades distintas por registro, código modular distinto del código único.
Sin dato: decreto supremo, control concurrente, organización privada, supervisión del registro simplificado."""
