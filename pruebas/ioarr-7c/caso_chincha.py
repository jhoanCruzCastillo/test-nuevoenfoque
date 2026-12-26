"""Mercado de abastos: tres tipos de IOARR y cinco activos desordenados en los dos registros."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, cont, z

TITULO = "Chincha: techo, muro perimétrico y cámaras frigoríficas de un mercado de abastos"
NOMBRE = "Reparación de cobertura; construcción de muro perimétrico; adquisición de cámaras frigoríficas, balanzas y grupo electrógeno; en el Mercado de Abastos San Isidro Labrador, distrito de Pueblo Nuevo, provincia de Chincha, departamento de Ica"
CODIGO = 2729415
FUNCION = ("08 Comercio", "021 Comercio", "0043 Promoción del comercio interno", "Producción", "Mercados de abastos")
SERVICIO = "Servicio de comercialización de productos de primera necesidad en mercados de abastos"
CALIDAD = [("Porcentaje de mercados de abastos que operan en condiciones inadecuadas", "Mercado de abastos", 1)]
ESPACIO = "Distrital: Pueblo Nuevo"
OPMI = ("Gobierno Local", "Municipalidad Distrital de Pueblo Nuevo", "Oficina de Programación Multianual", "Econ. Julia Magallanes Tasayco")
UF = ("Gobierno Local", "Municipalidad Distrital de Pueblo Nuevo", "Unidad Formuladora de la Gerencia de Desarrollo Urbano", "Ing. Percy Almeyda Saravia")
UEI = ("Gobierno Local", "Municipalidad Distrital de Pueblo Nuevo", "Subgerencia de Obras Públicas", "Arq. Gladys Yataco Félix")
UEP = "301064 Municipalidad Distrital de Pueblo Nuevo"
UP, UP_CODIGO = "Mercado de Abastos San Isidro Labrador", None
UBICACION = [("Ica", "Chincha", "Pueblo Nuevo", "Pueblo Nuevo", "376 940 E, 8 517 220 N, zona 18S")]
ACTIVOS = [A(5, "Adquisición", "Balanzas electrónicas", "Equipo", "Unidad", 64, 57600, F(2028, 2, 1), F(2028, 2, 29), z(13), 3200),
           A(6, "Reparación", "Cobertura de la nave de ventas", "Infraestructura", "m2", 1860, 1450800, F(2027, 6, 1), F(2027, 11, 30), z(5, 10), 21700),
           A(5, "Adquisición", "Cámaras frigoríficas", "Equipo", "Unidad", 3, 618000, F(2027, 12, 1), F(2028, 1, 31), z(11, 12), 34500),
           A(5, "Adquisición", "Grupo electrógeno", "Equipo", "Unidad", 1, 184000, F(2028, 1, 3), F(2028, 1, 31), z(12), 7600),
           A(2, "Construcción", "Muro perimétrico", "Infraestructura", "m", 238, 547400, F(2027, 8, 2), F(2027, 11, 30), z(7, 10), 4100)]
APARTE, APARTE_PESOS = ((96400, 114200, 31300), (6100, 4800, 0)), (z(1, 4), z(5, 13), z(14))
INICIO, PLAZO, OPERA, ANIOS = (2, 2027), 14, (4, 2028), 8
SITUACION = [("Rehabilitación de la cobertura de la nave de ventas", "Cobertura", ("40027715", "Chincha"), None, "MDPN-MER-004"), ("Reposición de las cámaras frigoríficas", "cámaras frigoríficas", None, None, "MDPN-EQF-018"),
             ("Muro perimétrico del mercado", "Muro", ("40027715", "Chincha"), None, None)]
MANTIENE = (None, "Asociación de Comerciantes del Mercado San Isidro Labrador")
AME = ("El mercado está abierto por dos de sus lados hacia un descampado: en 2026 hubo once robos nocturnos y los perros entran a los puestos de carne. El reglamento sanitario de mercados exige un cerco que impida el paso de animales.",
       "Muro de albañilería confinada de 2.80 metros de alto y 238 metros de largo, con columnas cada 3 metros, cimiento corrido y dos portones metálicos para la carga.")
REPOSICION = dict(sustento="Las tres cámaras frigoríficas tienen 16 años, consumen el doble de energía que las actuales y en verano no bajan de 9 grados: la autoridad sanitaria observó la cadena de frío en 2025 y 2026. Terminaron su vida útil en 2021.",
                  activos=[("Balanzas electrónicas", "Balanza de 30 kilos con doble pantalla y batería recargable"), ("Cámaras frigoríficas", "Cámara modular de 18 metros cúbicos, panel de poliuretano de 100 milímetros, rango de 0 a 4 grados y registrador de temperatura"),
                           ("Grupo electrógeno", "Grupo de 60 kVA con tablero de transferencia automática")], fuera=("Balanzas electrónicas", "Grupo electrógeno"), otras="Adecuación de los tomacorrientes trifásicos y capacitación de los comerciantes en el manejo de la cadena de frío.", datos=(16, "Muy malo", 58900, 12, 34500))
REHAB_OBRA = dict(sustento="Las planchas de fibrocemento de la nave tienen 31 años, están fisuradas y gotean sobre 74 puestos; ocho correas metálicas perdieron sección por el óxido. Las columnas y tijerales están en buen estado según el informe estructural de 2026.",
                  intervencion="Retiro de las planchas de fibrocemento, cambio de ocho correas, protección anticorrosiva de los tijerales y colocación de cobertura termoacústica con canaletas nuevas.", dimension=("m2", 5240, 1860))
REHAB_DATOS = (31, "Malo", 12600, 20, 21700)
GESTION = ((1, [1, 2]), (0, [1]))
PROHIBIDOS = {f"F{fil(67)}": [CODIGO], f"H{fil(113)}": [cont("Asociación")]}  # noqa: F405
DOCUMENTOS = [("01_Costos_del_Mercado.pdf", "Costos y plazos de la intervención en el mercado", [s_costos, s_mantenimiento]), ("02_Programacion.xlsx", "Programación", [s_cronograma, s_metas]),  # noqa: F405
              ("03_Memoria_Descriptiva.docx", "Memoria descriptiva", [s_nombre, s_up, s_brecha, s_organos, s_situacion]),  # noqa: F405
              ("04_Informe_Tecnico.docx", "Informe técnico de los activos", [s_rehabilita_obra, s_rehabilita_datos, s_reposicion, s_edificacion]),  # noqa: F405
              ("05_Acuerdo_scan.pdf", "Acuerdo de sostenibilidad", [s_mantiene, s_gestion])]  # noqa: F405
LEEME = """Qué prueba: tres tipos de IOARR y cinco activos desordenados en los dos registros, con 14 meses de cronograma, ocho años de mantenimiento y una organización privada que lo paga.
Sin dato: código de la unidad productora, decreto supremo, control concurrente, liquidación del registro simplificado."""
