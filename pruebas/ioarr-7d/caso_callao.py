"""Comisaría: reposición de patrulleros (más de 75 UIT) y rehabilitación de la sede, con radios y cámaras de 75 UIT o menos."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, cont, fil, z

TITULO = "Callao: reposición de patrulleros y rehabilitación de una comisaría en la emergencia por inseguridad"
NOMBRE = "Adquisición de camionetas policiales, radios portátiles y cámaras corporales; reparación de ambientes de atención; en la Comisaría PNP Puerto Nuevo, distrito del Callao, provincia constitucional del Callao, departamento del Callao"
CODIGO = 2741906
DECRETO = ("318-2026-PCM", "344-2026-PCM", "Lima Metropolitana y la Provincia Constitucional del Callao por la perturbación del orden interno, en el marco del artículo 137 de la Constitución Política")
FUNCION = ("05 Orden público y seguridad", "014 Orden interno", "0028 Operaciones policiales", "Interior", "Servicio policial de prevención y patrullaje", "Comisarías")
OPMI = ("Gobierno Nacional", "Ministerio del Interior", "Oficina de Programación Multianual de Inversiones", "Econ. Silvia Garro Medrano")
UF = ("Gobierno Nacional", "Ministerio del Interior", "Unidad Formuladora de la Dirección General de Infraestructura", "Ing. Omar Tello Bravo")
UEI = ("Gobierno Nacional", "Ministerio del Interior", "Oficina General de Infraestructura", "Arq. Patricia Luján Ferro")
UE = "032 Dirección General de Infraestructura"
UP, UP_CODIGO = "Comisaría PNP Puerto Nuevo", ("Código de comisaría", "CPNP-0711")
UBICACION = [("Callao", "Callao", "Callao", "Puerto Nuevo", "267 940 E, 8 667 215 N, zona 18S")]
ACTIVOS = [A(3, "Adquisición", "Radios portátiles digitales", "Equipo", "Unidad", 60, 198000, F(2027, 4, 1), F(2027, 4, 30), z(3), None),
           A(3, "Adquisición", "Camionetas policiales", "Vehículo", "Unidad", 8, 1384000, F(2027, 4, 1), F(2027, 6, 30), z(3, 5), None),
           A(3, "Adquisición", "Cámaras corporales", "Equipo", "Unidad", 90, 126000, F(2027, 5, 3), F(2027, 5, 31), z(4), None),
           A(4, "Reparación", "Ambientes de atención al ciudadano", "Infraestructura", "m2", 286, 543400, F(2027, 4, 5), F(2027, 7, 30), z(3, 6), None)]
APARTE, APARTE_PESOS = ((38400, 45600, 12800), (6800, 0, 3400)), (z(1, 2), z(3, 6), z(7))
INICIO, PLAZO = (2, 2027), 7
MANTIENE = ("002 Dirección de Economía y Finanzas de la PNP", None, None)
REPOSICION = dict(sustento="Las ocho camionetas de la comisaría tienen más de 300 000 kilómetros de recorrido y su vida útil terminó en 2024: cinco están inoperativas por falla de motor y tres salen un turno al día. Con la emergencia el patrullaje debe cubrir las 24 horas en cuatro sectores.",
                  activos=[("Camionetas policiales", "Camioneta 4x4 de doble cabina, motor diésel de 2 755 centímetros cúbicos, con barra de luces, sirena, jaula y blindaje de puertas nivel III"), ("Radios portátiles digitales", "Radio troncalizado TETRA con GPS, dos baterías y cargador"),
                           ("Cámaras corporales", "Cámara de 1080p con 12 horas de grabación y estación de descarga")], fuera=("Radios portátiles digitales", "Cámaras corporales"),
                  otras="Instalación de los soportes de radio en las camionetas y capacitación de 24 efectivos en conducción policial.", datos=(9, "Irrecuperable", 312000, 8, 148000))
REHAB_OBRA = ("El ataque con explosivos del 14 de noviembre de 2026 rompió el muro frontal, las mamparas y el cielo raso de la sala de denuncias, y dañó el tablero eléctrico del primer piso. La estructura no fue afectada, según el informe del área de infraestructura.",
              "Reconstrucción del muro frontal con concreto armado de 25 centímetros, mamparas de vidrio laminado, cielo raso, tablero eléctrico, pintura y mobiliario fijo de la sala de denuncias y de la oficina de familia.")
REHAB_DATOS = (22, "Malo", 18600, 20, 24300)
GESTION = ((1, [0]), (0, [0, 3]))
CONFLICTOS = {f"H{fil(265)}": [20, 25]}
CORRIGE = {f"I{B.F1}": 1416000, f"{B.MES[4]}{B.F2}": 493333.34}
SUBE = {f"I{B.TOTAL}": 32000}
PROHIBIDOS = {f"F{fil(56)}": [CODIGO], f"D{fil(87)}": [cont("Junta")], f"H{fil(90)}": [cont("Junta")]}
DOCUMENTOS = [("01_Informe_de_Sustento.docx", "Informe de sustento de la IOARR de emergencia", [s_nombre, s_emergencia, s_funcion, s_organos, s_up]),  # noqa: F405
              ("02_Diagnostico_Vehicular.pdf", "Diagnóstico de las unidades móviles", [s_reposicion, "La Junta Vecinal de Puerto Nuevo apoya el patrullaje a pie, pero no asume costos."]),  # noqa: F405
              ("03_Informe_de_Danos.docx", "Informe de daños de la sede", [s_rehabilita_obra, s_rehabilita_datos, s_mantiene]), ("04_Costos.xlsx", "Estructura de costos", [s_costos]),  # noqa: F405
              ("05_Cronogramas.pdf", "Cronogramas", [s_cronograma, s_metas]), ("06_Acta_scan.pdf", "Acta de coordinación", [s_gestion, "El área de infraestructura estima que los ambientes rehabilitados tendrán una vida útil de 25 años."]),  # noqa: F405
              ("07_Fe_de_Erratas.txt", "Fe de erratas", ["En la estructura de costos, el costo de inversión de las camionetas policiales no es S/ 1 384 000 sino S/ 1 416 000.", "En la programación financiera, el mes 5 de las camionetas policiales no es S/ 461 333.34 sino S/ 493 333.34. Los demás datos no cambian."])]
LEEME = """Qué prueba: dos tipos de IOARR y los dos registros en un mismo formato, decreto de emergencia con prórroga, un conflicto (vida útil), fe de erratas, modalidades distintas por registro, una junta vecinal que no paga ni opera.
Sin dato: registro fuera de plazo, control concurrente, entidad privada, supervisión del registro simplificado."""
