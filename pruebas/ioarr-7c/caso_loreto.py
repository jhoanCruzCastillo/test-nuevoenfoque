"""Reposición masiva de cocinas y filtros en escuelas."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, z

TITULO = "Loreto: reposición masiva de cocinas y purificadores en instituciones educativas"
NOMBRE = "Adquisición de cocinas mejoradas y purificadores de agua en instituciones educativas de nivel primaria de la provincia de Requena, departamento de Loreto"
CODIGO = 2720551
FUNCION = ("22 Educación", "047 Educación básica", "0104 Educación primaria", "Educación", "Educación primaria")
SERVICIO = "Servicio de educación primaria"
CALIDAD = [("Porcentaje de locales educativos con el servicio de educación primaria con capacidad instalada inadecuada", "Local educativo", 16)]
ESPACIO = "Provincial: Requena"
OPMI = ("Gobierno Local", "Municipalidad Provincial de Requena", "Oficina de Programación Multianual de Inversiones", "Econ. Percy Tamani Pacaya")
UF = ("Gobierno Local", "Municipalidad Provincial de Requena", "Unidad Formuladora", "Ing. Gladys Murayari Yuyarima")
UEI = ("Gobierno Local", "Municipalidad Provincial de Requena", "Gerencia de Infraestructura y Desarrollo Territorial", "Ing. Elmer Icahuate Silvano")
_DIST = ["Requena", "Saquena", "Capelo", "Emilio San Martín", "Puinahua"]
_NOM = ["San Isidro", "Nuevo Pumacahua", "Victoria", "Bretaña", "Santa Elena", "Flor de Punga", "Genaro Herrera", "Monte Bello", "Sapuena", "Jenaro", "Bagazán", "Tamanco", "Nueva Alianza", "Huacrachiro", "Obrero", "Urco Miraño"]
_UPS = [(str(601204 + 37 * k).zfill(7), f"I.E. N° 60{310 + 7 * k} {n}", f"{612400 + 1310 * k} E, {9441200 - 2740 * k} N", f"{n}, {_DIST[k % 5]}, Requena, Loreto", "Cocina y purificador" if k % 3 else "Cocina") for k, n in enumerate(_NOM)]
ACTIVOS = [A(5, "Adquisición", "Cocina mejorada", "Equipo", "Unidad", 16, 390400, F(2027, 7, 1), F(2027, 9, 30), z(3, 5), 12800),
           A(5, "Adquisición", "Purificador de agua por ósmosis", "Equipo", "Unidad", 10, 224000, F(2027, 8, 2), F(2027, 9, 30), z(4, 5), 15600)]
APARTE, APARTE_PESOS = ((18500, 21900, 6400), None), (z(1, 2), z(3, 5), z(6))
INICIO, PLAZO, OPERA, ANIOS = (5, 2027), 6, (11, 2027), 5
SITUACION = [("Reposición de las cocinas", "cocinas", None, None, "MPR-COC-2014")]
MANTIENE = ("Unidad de Gestión Educativa Local Requena", None)
MASIVA = dict(sustento="Las cocinas entregadas en 2014 cumplieron su vida útil de diez años: 13 de 16 tienen la plancha perforada y queman leña dentro del aula. Se eligieron las escuelas del programa de alimentación escolar que se ubican a menos de seis horas del río Ucayali y tienen un ambiente techado. El informe del área técnica es el N° 041-2026-MPR/GIDT, firmado por los ingenieros Elmer Icahuate Silvano y Rosa Ahuanari Mori.",
              activos=[("Cocina mejorada", "Cocina de acero inoxidable de tres hornillas a gas licuado, con campana y chimenea de 4 pulgadas"), ("Purificador de agua por ósmosis", "Equipo de ósmosis inversa de 1 500 litros por día, con panel solar de 550 W y tanque de 600 litros")],
              generico="instituciones educativas", ambito="Provincial", ups=_UPS)
UBICACION = []
GESTION = ((0, [4]), None)
PROHIBIDOS = {f"F{fil(71)}": [cont("Municipalidad"), cont("Requena")]}  # noqa: F405
DOCUMENTOS = [("01_Informe_Tecnico.pdf", "Informe técnico", [s_nombre, s_brecha, s_organos, s_situacion, s_mantiene]), ("02_Sustento_Masivo.docx", "Sustento de la inversión masiva", [s_masiva]),  # noqa: F405
              ("03_Listado_de_IIEE_1_scan.pdf", "Listado de instituciones educativas, hoja 1", [s_lista_up]), ("03_Listado_de_IIEE_2_scan.pdf", "Listado de instituciones educativas, hoja 2", [s_lista_up_2]), ("04_Presupuesto_y_Cronograma.xlsx", "Presupuesto y cronograma", [s_costos, s_cronograma, s_metas, s_mantenimiento]), ("05_Gestion.pptx", "Gestión de la inversión", [s_gestion])]  # noqa: F405
LEEME = """Qué prueba: inversión masiva (los activos van en el registro completo aunque cuesten menos de 75 UIT), lista de 16 escuelas en dos hojas escaneadas (la segunda sigue la numeración de la primera), C.1 vacío porque las unidades productoras van en E.5, E.3 vacío.
Sin dato: decreto supremo, control concurrente, registro simplificado."""
