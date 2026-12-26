"""Carretera cortada por un sismo: rehabilitación por más de 10 millones, con control concurrente."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Oyón: rehabilitación de una carretera departamental dañada por un sismo"
NOMBRE = "Rehabilitación de calzada, puentes, muros de contención y alcantarillas; en la carretera departamental LM-131 tramo Churín - Oyón, distritos de Pachangara y Oyón, provincia de Oyón, departamento de Lima"
CODIGO = 2752966
DECRETO = ("327-2026-PCM", "351-2026-PCM", "en 12 distritos del departamento de Lima por impacto de daños a consecuencia de movimiento sísmico")
SINPAD = 239880
FUNCION = ("15 Transporte", "033 Transporte terrestre", "0065 Vías departamentales", "Transportes y Comunicaciones")
OPMI = ("Gobierno Regional", "Gobierno Regional de Lima", "Oficina de Programación Multianual de Inversiones", "Econ. Percy Nicho Bazalar")
UF = ("Gobierno Regional", "Gobierno Regional de Lima", "Unidad Formuladora de la Dirección Regional de Transportes", "Ing. Gladys Changa Ortiz")
UEI = ("Gobierno Regional", "Gobierno Regional de Lima", "Gerencia Regional de Infraestructura", "Ing. Rolando Susanibar Tello")
UEP = "001 Sede Central Región Lima"
UP, UP_CODIGO = "Carretera departamental LM-131, tramo Churín - Oyón", ("Código de ruta", "LM-131")
UBICACION = [("Lima", "Oyón", "Pachangara", "Churín", "302 640 E, 8 803 115 N, zona 18S"), ("Lima", "Oyón", "Oyón", "Oyón", "310 275 E, 8 820 960 N, zona 18S")]
MANTIENE = ("la Dirección Regional de Transportes y Comunicaciones de Lima", ", con cargo a su presupuesto de mantenimiento vial")
SITUACION = [("Descripción de la situación del servicio", "La vía tiene 24,6 kilómetros de carpeta asfáltica de 5 centímetros, 6 metros de calzada, dos puentes de losa de 18 y 22 metros y 37 alcantarillas; por ella pasaban 640 vehículos por día antes del sismo. El sismo de magnitud 6,9 del 2 de diciembre de 2026 agrietó y hundió la calzada en 9,4 kilómetros, desplazó los apoyos de los dos puentes, derribó 420 metros de muros y aplastó 11 alcantarillas. Hoy solo pasan vehículos livianos, en un carril y con luz de día. Quedan taludes inestables en el kilómetro 14 y la zona es de huaicos.")]
SOLUCION = "Se recupera la calzada con reemplazo de 40 centímetros de base granular y carpeta asfáltica de 7,5 centímetros, conservando el ancho. En los puentes se cambian los apoyos de neopreno, se colocan topes sísmicos y se reparan los estribos con inyección de resina. Los muros se rehacen en concreto armado con drenaje y las alcantarillas, con tubería metálica corrugada de 48 pulgadas."
ACTIVOS = [A(0, "Rehabilitación", "Calzada asfaltada", "Infraestructura", "km", 9.4, 8648000, z(3, 9)), A(0, "Rehabilitación", "Puentes de losa", "Infraestructura", "Unidad", 2, 1376000, z(3, 6)),
           A(0, "Rehabilitación", "Muros de contención", "Infraestructura", "m", 420, 1932000, z(4, 8)), A(0, "Rehabilitación", "Alcantarillas metálicas", "Infraestructura", "Unidad", 11, 352000, z(4, 5))]
APARTE, APARTE_PESOS, CONTROL = (246200, 553900, 46500), (z(1, 2), z(3, 9), z(10)), 215000
INICIO, PLAZO, MODALIDAD = (2, 2027), 10, 1
CORRIGE = {f"I{B.D2 + 3}": 385000, f"{B.MES[4]}{B.D3 + 3}": 209000}
SUBE = {f"I{B.TOTAL}": 33000}
DOCUMENTOS = [("01_Informe_Tecnico.pdf", "Informe técnico", [s_nombre, s_emergencia, s_situacion, s_solucion]), ("02_Datos_Generales.xlsx", "Datos generales", [s_funcion, s_organos, s_up]),  # noqa: F405
              ("03_Costos.xlsx", "Costos", [s_costos, s_modalidad]), ("04_Cronogramas.pdf", "Cronogramas", [s_cronograma, s_metas]), ("05_Conservacion_Vial.docx", "Conservación vial", [s_mantiene]),  # noqa: F405
              ("06_Fe_de_Erratas.txt", "Fe de erratas", ["El costo de inversión de las alcantarillas metálicas no es S/ 352 000 sino S/ 385 000; por eso su monto en el mes 5 del cronograma financiero no es S/ 176 000 sino S/ 209 000. Lo demás no cambia."])]
LEEME = """Qué prueba: inversión de más de 10 millones con control concurrente, la situación en un solo párrafo, unidad productora lineal con dos localizaciones, costos y cronogramas en archivos distintos, fe de erratas de un costo y de su mes.
Sin dato: registro fuera de plazo."""
