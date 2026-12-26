"""Peligro inminente de huaicos: diques y muros nuevos (ampliación marginal) y rehabilitación de un canal."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Lurigancho-Chosica: defensas ante huaicos por peligro inminente"
NOMBRE = "Construcción de diques transversales y muro de encauzamiento; reparación de canal pluvial; en el sistema de protección contra huaicos de la quebrada Santa María, distrito de Lurigancho-Chosica, provincia de Lima, departamento de Lima"
DECRETO = ("302-2026-PCM", None, "en 128 distritos por peligro inminente ante intensas precipitaciones pluviales")
FUNCION = ("05 Orden público y seguridad", "016 Gestión de riesgos y emergencias", "0035 Prevención de desastres", "Presidencia del Consejo de Ministros")
OPMI = ("Gobierno Local", "Municipalidad Distrital de Lurigancho", "Oficina de Programación Multianual de Inversiones", "Lic. Hernán Tello Quispe")
UF = ("Gobierno Local", "Municipalidad Distrital de Lurigancho", "Unidad Formuladora de la Gerencia de Gestión del Riesgo", "Ing. Yolanda Rimac Páucar")
UEI = ("Gobierno Local", "Municipalidad Distrital de Lurigancho", "Subgerencia de Obras Públicas", "Ing. Dante Huaringa Solís")
UP = "Sistema de protección contra huaicos de la quebrada Santa María"
UBICACION = [("Lima", "Lima", "Lurigancho-Chosica", "Santa María Alta", "317 905 E, 8 681 340 N, zona 18S"), ("Lima", "Lima", "Lurigancho-Chosica", "Santa María Baja", "317 210 E, 8 680 455 N, zona 18S")]
MANTIENE = ("la Subgerencia de Gestión del Riesgo de Desastres", " de la municipalidad")
SITUACION = [("Situación actual y peligro inminente", "La quebrada tiene dos barreras dinámicas instaladas en 2016, colmatadas al 80 %, y un canal pluvial de mampostería de 540 metros con la losa de fondo rota en tres tramos. El Senamhi pronostica lluvias de más de 30 milímetros por día entre enero y marzo de 2027; el Ingemmet estima un flujo de 46 000 m3 de lodo y piedra, que pasaría sobre las barreras. Están expuestas 610 viviendas, un puesto de salud y la carretera Central."),
             ("Otros peligros existentes", "En los taludes de la margen izquierda hay caída de rocas.")]
SOLUCION = "Se construyen cuatro diques transversales de gaviones de 4 metros de alto, separados cada 90 metros, y un muro de encauzamiento de concreto ciclópeo en la curva donde el flujo se desborda. En el canal se reemplaza la losa de fondo por concreto de 280 kg/cm2 con piedra asentada y se resanan los muros."
ACTIVOS = [A(2, "Construcción", "Diques transversales de gaviones", "Infraestructura", "m3", 3360, 1512000, z(2, 4)), A(2, "Construcción", "Muro de encauzamiento", "Infraestructura", "m", 185, 832500, z(2, 5)), A(0, "Reparación", "Canal pluvial", "Infraestructura", "m", 540, 378000, z(4, 5))]
TIPO_EN_DOC = {B.TIPOS[2]: "Ampliación marginal (obra civil)"}
APARTE, APARTE_PESOS = (61800, 108900, 14200), (z(1), z(2, 5), z(6))
INICIO, PLAZO, MODALIDAD = (1, 2027), 6, 0
PROHIBIDOS = {f"H{B.D2}": [46000]}
DOCUMENTOS = [("01_Informe_de_Peligro_Inminente.docx", "Informe de peligro inminente", [s_emergencia, s_situacion, s_solucion, s_mantiene]), ("02_Datos_de_la_Inversion_scan.pdf", "Datos de la inversión", [s_nombre, s_organos, s_up]),  # noqa: F405
              ("03_Presupuesto_y_Cronogramas.pdf", "Presupuesto y cronogramas", [s_funcion, s_costos, s_cronograma, s_metas, s_modalidad, "Los recursos se solicitan al amparo del Decreto Supremo N° 234-2025-EF, que regula el FONDES."])]  # noqa: F405
LEEME = """Qué prueba: peligro inminente (ampliación marginal de obra civil y rehabilitación), datos generales en un escaneado, dos localizaciones, tipo escrito de otra forma, un decreto que no es el de la emergencia.
Sin dato: código único, UEP, código de la unidad productora, control concurrente, registro fuera de plazo."""
