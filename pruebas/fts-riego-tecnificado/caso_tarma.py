"""Caso 1: aspersión y goteo en Acobamba, Tarma (sierra). Carga por gravedad, licencia, 11 archivos, fe de erratas. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Riego tecnificado Muylo – Acobamba, Tarma (sierra)"
NOMBRE, CODIGO, HA = ("MEJORAMIENTO", "DEL SERVICIO DE PROVISIÓN DE AGUA PARA RIEGO TECNIFICADO", "EN EL SECTOR MUYLO, DISTRITO DE ACOBAMBA, PROVINCIA DE TARMA, DEPARTAMENTO DE JUNÍN"), 2684417, 42
UF = ("Gobierno Local", "Municipalidad Distrital de Acobamba", "Unidad Formuladora de la Municipalidad Distrital de Acobamba", ("Rosaura Quinto Meza", "Ingeniera Agrícola"), ("Edmer Lázaro Yupanqui", "Economista"))
UEI = ("Gobierno Local", "Municipalidad Distrital de Acobamba", "Gerencia de Infraestructura y Desarrollo Urbano", ("Nilton Capcha Ordaya", "Ingeniero Civil"), "Subgerencia de Obras Públicas")
LUGAR, UTM, ALTURA, REGION = ("Junín", "Tarma", "Acobamba", "Muylo"), (427310, 8744820, "18 - L"), 2985, "Sierra"
HIDRO = ("Atlántico", "Perené", "Tarma", "Palcamayo")
VIAS = [("Tarma", "Acobamba", 9.4, .25, "Carretera asfaltada", "B"), ("Acobamba", "Muylo", 6.2, .3, "Trocha carrozable", "R"), ("Muylo", "Cámara de carga", 1.8, .4, "Camino de herradura", "M")]
OUA, FORMAL = ("Mantaro", "Tarma", "Junta de Usuarios del Sector Hidráulico Tarma", "Comisión de Usuarios Acobamba", "Comité de Usuarios Muylo", None), True
FUENTES = {"Río": ("Palcamayo", 427905, 8746110, "18 - L", 3120)}
SITUACION = ["El Comité de Usuarios Muylo agrupa a 96 familias que conducen parcelas de 0.44 ha en promedio y riegan por gravedad, en surcos y por inundación.",
             "El canal lateral de tierra pierde agua por filtración y el turno llega cada 14 días. La papa y la alcachofa rinden menos de la mitad que en las parcelas vecinas que ya tienen aspersión.",
             "El 71 % de las familias vive en situación de pobreza y su ingreso depende de dos campañas al año."]
CLAVE_SITUACION = "pierde agua por filtración"
PROBLEMA, OBJETIVO = "Baja productividad de los cultivos agrícolas en el sector Muylo.", "Incremento de la productividad de los cultivos agrícolas en el sector Muylo."
AFECTADA = ("Rural", ("Junta de Usuarios del Sector Hidráulico Tarma", "Comisión de Usuarios Acobamba", None), 412, 1730, "Padrón de usuarios de la comisión, 2026")
OBJETIVA = ("Rural", ("Comité de Usuarios Muylo", None, None), 96, 403, "Padrón del comité Muylo, 2026")
INDICADORES = [("Rendimiento agrícola de la papa", 12800, 22000, "Encuesta agropecuaria y registro de cosecha"), ("Eficiencia de aplicación del riego parcelario", 35, 75, "Pruebas de riego en parcela")]
INVOLUCRADOS = [("Municipalidad Distrital de Acobamba", "Local", "Gobierno Local", "Cooperante", "Mejorar el ingreso de los productores del distrito", "Formula, financia y ejecuta el proyecto"),
                ("Comité de Usuarios Muylo", "Local", "Organización de usuarios", "Beneficiario", "Regar más área con la misma agua", "Aporta el 20 % de las obras parcelarias y opera el sistema"),
                ("Agencia Agraria Tarma", "Regional", "Gobierno Regional de Junín", "Cooperante", "Difundir el riego tecnificado en la provincia", "Brinda asistencia técnica en los cultivos")]
ALTERNATIVAS = ("Presurizado: aspersión semifijo y goteo", None)
HORIZONTE, CLAVE_HORIZONTE = (10, "Los cultivos son de campaña corta y los equipos tienen una vida útil de diez años."), "campaña corta"
ACREDITA, CAUDAL = ("SI", "NO", "la Resolución Administrativa N° 0187-2019-ANA-ALA TARMA"), 58
OFERTA = ([58, 58, 58, 55, 50, 46, 44, 42, 44, 48, 52, 56], [5] * 12, [42] * 12, [14, 14, 14, 14, 10, 10, 10, 10, 10, 10, 14, 14])
FUENTE_OFERTA = "Aforos de la Comisión de Usuarios Acobamba, 2025"
ETO, PEF = [3.9, 3.8, 3.7, 3.6, 3.4, 3.2, 3.3, 3.6, 3.9, 4.2, 4.3, 4.1], [2.6, 2.9, 2.5, 1.1, .3, .1, .1, .2, .7, 1.2, 1.4, 2.1]
SIN = ("GRAVEDAD", .35)
CEDULA_SIN = [("GRAVEDAD", "PAPA", [18, 18, 18, 18, 0, 0, 0, 14, 14, 14, 14, 14]), ("GRAVEDAD", "MAÍZ CHOCLO", [12, 12, 12, 0, 0, 0, 0, 0, 12, 12, 12, 12]), ("GRAVEDAD", "ALCACHOFA", [8] * 12)]
KC_SIN = [[1.1, 1.1, .85, .7, 0, 0, 0, .5, .75, 1.05, 1.1, 1.1], [1.15, 1.1, .8, 0, 0, 0, 0, 0, .4, .7, 1, 1.15], [.9, .9, .95, .95, .9, .8, .7, .7, .8, .9, .95, .95]]
FUENTE_SIN = "Plan de cultivo y riego de la Comisión de Usuarios, campaña 2025-2026"
CON = [(30, "ASPERSIÓN", 75), (12, "GOTEO", 90)]
CEDULA_CON = [("ASPERSIÓN", "PAPA", [20, 20, 20, 20, 0, 0, 16, 16, 16, 16, 16, 16]), ("ASPERSIÓN", "MAÍZ CHOCLO", [10, 10, 10, 0, 0, 0, 0, 0, 10, 10, 10, 10]), ("GOTEO", "ALCACHOFA", [12] * 12)]
KC_CON = [[1.1, 1.1, .85, .7, 0, 0, .5, .75, 1.05, 1.15, 1.1, .8], [1.15, 1.1, .8, 0, 0, 0, 0, 0, .4, .7, 1, 1.15], [.9, .9, .95, .95, .9, .8, .7, .7, .8, .9, .95, .95]]
FUENTE_CON = "Propuesta de cédula acordada en asamblea del 14 de mayo de 2026"
TECNICO = ("El sistema atenderá 42 ha con un caudal de diseño de 31 l/s, que es la demanda del mes de mayor consumo.", "Las parcelas están en la margen derecha del río Palcamayo, con pendientes de 8 a 22 % y fuera de la faja marginal.",
           "Se eligió la aspersión semifija para papa y maíz porque el desnivel da 32 metros de presión sin bomba, y el goteo para la alcachofa por su siembra en hileras.")
DESCRIPCION = "Captación en el río Palcamayo, desarenador, tubería de aducción de 1 450 m, dos cámaras de carga, red de conducción y distribución de PVC, y equipos parcelarios de aspersión para 30 ha y de goteo para 12 ha."
EXPEDIENTE = 62000
COMUNES = {22: ("Toma en quebrada o río", 1, 38600, 58), 23: ("Tubería de PVC", 1450, 96.5, 31), 24: ("Concreto", 1, 21800, 31), 25: ("Revestimiento con concreto", 2, 33750, 90), 28: ("Cabezal de filtrado", 1, 28400, 45),
           29: ("Tubería de PVC", 2380, 71.2, 31), 30: ("Tubería de PVC", 5640, 34.8, 12), 33: ("Varios", 1, 47300, None), 34: ("Varios", 1, 29500, None), 35: ("Válvulas esféricas", 1, 36800, None)}
PARCELARIA, CAPACITACION, ASISTENCIA = ("Riego por aspersión semifijo", 9850), (1, 24500), (2, 31200)
FUENTE_COSTOS, HP = "Cotizaciones de tres proveedores de Huancayo, marzo de 2026", None
PLAZOS = [(F(2027, 1, 11), F(2027, 3, 26)), (F(2027, 4, 12), F(2027, 11, 30)), (F(2027, 10, 4), F(2027, 12, 17)), (F(2027, 12, 1), F(2028, 11, 30))]
AVANCE = [[1, 0, 0, 0, 0, 0], [0, .3, .45, .25, 0, 0], [0, 0, 0, 1, 0, 0], [0, 0, 0, .1, .9, 0]]
PUBLICO, MODALIDAD = None, ("administración indirecta por contrata", "ADMINISTRACIÓN INDIRECTA – POR CONTRATA")
REPOSICION, REPONE = (38400, 5), "las cintas de goteo y los aspersores"
OYM_SIN, OYM_CON, BOMBEO_SIN, BOMBEO_CON = (8600, 1200, 900), (12400, 5300, 1500), None, None
BENEF_SIN = [("PAPA", 18, 12800, .9, 6900), ("MAÍZ CHOCLO", 12, 7600, 1.1, 4300), ("ALCACHOFA", 8, 9500, 1.4, 8100)], []
BENEF_CON = [("PAPA", 20, 22000, .9, 9400), ("MAÍZ CHOCLO", 10, 12400, 1.1, 5600), ("ALCACHOFA", 12, 17800, 1.4, 11200)], []
OPERADOR, ACUERDOS = "Comité de Usuarios Muylo, con apoyo de la Comisión de Usuarios Acobamba", [("Acta de compromiso de operación y mantenimiento del 14 de mayo de 2026", "Pagar la tarifa anual y nombrar un operador del sistema"), ("Acta de instalación de la cédula de cultivo", "Sembrar la cédula propuesta desde la primera campaña")]
PELIGROS = {"Heladas": ("ALTO", "Riego nocturno por aspersión en las noches de helada", 6500), "Deslizamientos": ("MEDIO", "Zanjas de coronación sobre la línea de aducción", 14200)}
CERTIFICADO, IMPACTOS, FECHA = False, [[("Generación de polvo por excavación de zanjas", "Humedecer las zanjas y los accesos", 3200), ("Pérdida de cobertura vegetal", "Revegetar la franja de la tubería con ichu", 4800)], [("Residuos de cintas de goteo", "Acopio y entrega a un reciclador autorizado", 1500)]], F(2026, 6, 22)
CONFLICTOS = {"D148": [96, 94]}
CORRIGE = {"D83": 5.7, "H163": 78}
PROHIBIDOS = {"BAL!E34": [340, 31], "COS!J64": ["20 %", .2]}
DOCUMENTOS = [
    ("01_Memoria_Descriptiva.docx", "Memoria descriptiva", [s_nombre, s_ubicacion, s_vias, s_situacion, "El río Palcamayo trae 340 l/s en promedio al año frente a la captación."]),
    ("02_Datos_Institucionales.pdf", "Datos de la formulación y la ejecución", [s_institucional, s_brecha]),
    ("03_Diagnostico_Social.docx", "Diagnóstico social", [s_poblacion, s_involucrados, s_problema, s_indicadores, s_alternativas]),
    ("04_Constancia_ALA_scan.pdf", "Constancia sobre el derecho de uso de agua", [s_acreditacion, s_oua]),
    ("05_Estudio_Hidrologico.xlsx", "Estudio hidrológico", [s_fuentes, s_oferta, s_clima]),
    ("06_Agrologia_y_Demanda.xlsx", "Estudio agrológico y demanda de agua", [s_cedula_sin, s_cedula_con, s_kc]),
    ("07_Planteamiento_Tecnico.pdf", "Planteamiento técnico", [s_horizonte, s_tecnico, s_descripcion]),
    ("08_Presupuesto.xlsx", "Presupuesto y cronograma", [s_presupuesto, s_plazos, s_avance]),
    ("09_Evaluacion.docx", "Costos de operación y beneficios", [s_financiamiento, s_oym, s_benef_sin, s_benef_con, s_rentabilidad]),
    ("10_Sostenibilidad_y_Riesgos.pptx", "Sostenibilidad", [s_sostenibilidad, s_riesgos, s_ambiente, s_fecha]),
    ("11_Acta_de_Asamblea.jpg", "Acta de asamblea", ["En Muylo, el 14 de mayo de 2026, se reunieron los productores que recibirán el riego tecnificado.", "Asisten y firman el compromiso 94 usuarios beneficiarios directos del proyecto.", "Acuerdan aportar mano de obra no calificada para las obras parcelarias."]),
    ("12_Fe_de_Erratas.txt", "Fe de erratas", ["En la memoria descriptiva, vías de acceso, tramo Acobamba – Muylo: la distancia dice 6.2 km y debe decir 5.7 km.", "En el diagnóstico social, indicador de eficiencia de aplicación del riego parcelario: la meta dice 75 % y debe decir 78 %."]),
]
LEEME = """Qué prueba: dos métodos de riego, cédulas y Kc por mes en Excel, licencia en un PDF escaneado, presupuesto con metrado y unidad en una misma celda,
una fe de erratas y un conflicto (96 usuarios en el padrón y 94 en el acta). El 340 l/s es el caudal del río y el 31 l/s el de diseño: ninguno es el autorizado.
Sin dato: alternativa 2, bombeo, porcentaje público de las obras parcelarias, otras organizaciones de usuarios."""
