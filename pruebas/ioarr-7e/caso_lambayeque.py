"""Drenaje pluvial de una ciudad (caso de control): se llena cuando la ficha ya está afinada con los otros seis."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Lambayeque: drenaje pluvial y estaciones de bombeo ante peligro inminente, por obras por impuestos"
NOMBRE = "Construcción de sardineles de protección y muros parapeto; rehabilitación de colectores pluviales, sumideros y casetas de bombeo; en el sistema de drenaje pluvial de la ciudad de Lambayeque, distrito y provincia de Lambayeque, departamento de Lambayeque"
CODIGO = 2755470
DECRETO = ("302-2026-PCM", "349-2026-PCM", "en 128 distritos por peligro inminente ante intensas precipitaciones pluviales asociadas al Fenómeno El Niño")
SINPAD = 240113
FUERA_DE_PLAZO = "La prórroga terminó el 12 de febrero de 2027 y el registro se hace el 1 de marzo. La empresa que financia la obra por impuestos entregó la conformidad de los costos el 22 de febrero; antes de esa fecha la Unidad Formuladora no podía cerrar el monto de la inversión."
FUNCION = ("18 Saneamiento", "040 Saneamiento", "0088 Saneamiento urbano", "Vivienda, Construcción y Saneamiento")
OPMI = ("Gobierno Local", "Municipalidad Provincial de Lambayeque", "Oficina de Programación Multianual de Inversiones", "Econ. Doris Chapoñán Santisteban")
UF = ("Gobierno Local", "Municipalidad Provincial de Lambayeque", "Unidad Formuladora de la Gerencia de Desarrollo Urbano", "Ing. Percy Inoñán Bances")
UEI = ("Gobierno Local", "Municipalidad Provincial de Lambayeque", "Gerencia de Infraestructura y Urbanismo", "Ing. Karina Siesquén Damián")
UEP = "301234 Municipalidad Provincial de Lambayeque"
UP, UP_CODIGO = "Sistema de drenaje pluvial de la ciudad de Lambayeque", ("Código de la unidad productora", "DP-140301")
UBICACION = [("Lambayeque", "Lambayeque", "Lambayeque", "Lambayeque", "619 755 E, 9 258 930 N, zona 17S")]
MANTIENE = ("la Subgerencia de Servicios Públicos", " de la municipalidad provincial")
SITUACION = [("Estado actual del sistema", "La ciudad cuenta con 6,8 kilómetros de colectores pluviales de concreto, 214 sumideros y tres casetas de bombeo construidas en 1999. El 35 % de los colectores tiene la clave hundida, 88 sumideros no tienen rejilla y los techos de las casetas gotean sobre los tableros."),
             ("Peligro inminente y daño probable", "El Enfen prevé lluvias de hasta 90 milímetros en un día entre marzo y abril de 2027. Con esa lluvia el centro quedaría con 70 centímetros de agua por tres días, como en 2017 y 2023: 4 900 viviendas, el mercado modelo y el hospital Belén."),
             ("Otros peligros", "Licuación de suelos en caso de sismo.")]
SOLUCION = "Los colectores hundidos se cambian por tubería de HDPE corrugada de 36 pulgadas; los sumideros se rehacen con rejilla de fierro fundido y trampa de sólidos; en las casetas se renueva la cubierta y se sellan los muros. Los sardineles peraltados y los muros parapeto encauzan el agua hacia los sumideros y protegen el hospital y el mercado."
ACTIVOS = [A(0, "Rehabilitación", "Colectores pluviales", "Infraestructura", "m", 2380, 3332000, z(3, 8)), A(0, "Rehabilitación", "Sumideros con rejilla", "Infraestructura", "Unidad", 88, 228800, z(5, 8)), A(0, "Rehabilitación", "Casetas de bombeo", "Infraestructura", "Unidad", 3, 174600, z(4, 5)),
           A(2, "Construcción", "Sardineles peraltados de protección", "Infraestructura", "m", 1950, 351000, z(6, 8)), A(2, "Construcción", "Muros parapeto", "Infraestructura", "m", 260, 299000, z(6, 7))]
TIPO_EN_DOC = {B.TIPOS[2]: "Ampliación marginal de la edificación"}
APARTE, APARTE_PESOS = (118300, 204500, 33900), (z(1, 2), z(3, 8), z(9))
INICIO, PLAZO, MODALIDAD = (4, 2027), 9, 3
CONFLICTOS = {f"H{B.D2 + 1}": [88, 96]}
CORRIGE = {f"I{B.D2 + 4}": 312000, f"{B.MES[6]}{B.D3 + 4}": 162500}
SUBE = {f"I{B.TOTAL}": 13000}
PROHIBIDOS = {f"H{B.D2}": [6800, 6.8]}
DOCUMENTOS = [("01_Informe_de_la_UF.pdf", "Informe de la Unidad Formuladora", [s_nombre, s_emergencia, s_organos, s_up, s_funcion]), ("02_Diagnostico_scan.pdf", "Diagnóstico del drenaje", [s_situacion, s_mantiene]), ("03_Propuesta_Tecnica.docx", "Propuesta técnica", [s_solucion, s_modalidad]),  # noqa: F405
              ("04_Metas_Costos_y_Plazos.xlsx", "Metas, costos y plazos", [s_costos, s_cronograma, s_metas]), ("05_Acta_de_Inspeccion.docx", "Acta de inspección", [("Metas verificadas en campo", ["Activo", "Unidad", "Cantidad por rehabilitar"], [["Sumideros con rejilla", "Unidad", 96]])]),  # noqa: F405
              ("06_Fe_de_Erratas.txt", "Fe de erratas", ["El costo de inversión de los muros parapeto no es S/ 299 000 sino S/ 312 000; por eso su monto en el mes 7 del cronograma financiero no es S/ 149 500 sino S/ 162 500. Lo demás no cambia."])]
LEEME = """Qué prueba: CASO DE CONTROL. Peligro inminente con rehabilitación y ampliación marginal, prórroga, registro fuera de plazo, obras por impuestos, un conflicto (sumideros), fe de erratas, longitudes totales que no son la meta.
Sin dato: control concurrente."""
