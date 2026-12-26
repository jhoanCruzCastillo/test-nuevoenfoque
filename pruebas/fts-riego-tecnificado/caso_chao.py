"""Caso 2: goteo con bombeo desde un pozo en Chao, Virú (costa). Frutales permanentes con datos por año, un solo método. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Riego por goteo Buena Vista – Chao, Virú (costa)"
NOMBRE, CODIGO, HA = ("Mejoramiento", "del servicio de provisión de agua para riego tecnificado", "en el sector Buena Vista del distrito de Chao, provincia de Virú, departamento de La Libertad"), None, 60
UF = ("Gobierno Regional", "Gobierno Regional La Libertad", "Unidad Formuladora de la Gerencia Regional de Agricultura", ("Maruja Alcántara Ruiz", "Ingeniera Agrónoma"), ("Dante Cruzado Vera", "Ingeniero Economista"))
UEI = ("Gobierno Regional", "Gobierno Regional La Libertad", "Proyecto Especial Chavimochic", ("Hilda Paredes Llanos", "Ingeniera Civil"), "Subgerencia de Obras del proyecto especial")
LUGAR, UTM, ALTURA, REGION = ("La Libertad", "Virú", "Chao", "Buena Vista"), (756240, 9057480, "17 - L"), 118, "Costa"
HIDRO = ("Pacífico", "Huamansaña", "Chao", None)
MINUTOS, KC_AL_REVES, CEDULA_ACOSTADA = True, True, True
VIAS = [("Trujillo", "Chao", 65, 1.25, "Carretera asfaltada", "B"), ("Chao", "Buena Vista", 7.5, .25, "Carretera afirmada", "R")]
OUA, FORMAL = ("Huarmey Chicama", "Moche Virú Chao", "Junta de Usuarios Chao", "Comisión de Usuarios Buena Vista", None, "Asociación de Productores Agrarios Buena Vista"), True
FUENTES = {"Pozo": ("Pozo tubular BV-02", 756410, 9057905, "17 - L", 121)}
SITUACION = ["Los 38 productores de Buena Vista riegan con agua de pozo que bombean con una motobomba petrolera y llevan por surcos.", "El agua se pierde en acequias arenosas y el combustible es su mayor gasto. Por eso siembran solo maíz y camote, de bajo valor."]
CLAVE_SITUACION = "se pierde en acequias arenosas"
PROBLEMA, OBJETIVO = "Bajos niveles de productividad agrícola en el sector Buena Vista.", "Adecuados niveles de productividad agrícola en el sector Buena Vista."
AFECTADA = ("Rural", ("Junta de Usuarios Chao", "Comisión de Usuarios Buena Vista", None), 210, 861, "Padrón de la junta, enero de 2026")
OBJETIVA = ("Rural", (None, None, "Asociación de Productores Agrarios Buena Vista"), 38, 156, "Libro de socios de la asociación")
INDICADORES = [("Rendimiento agrícola del maíz amarillo duro", 7800, 11500, "Registro de cosecha de la asociación"), ("Eficiencia de aplicación del riego", 45, 90, "Informe de pruebas hidráulicas")]
INVOLUCRADOS = [("Asociación de Productores Agrarios Buena Vista", "Local", "Organización privada", "Beneficiario", "Cambiar a cultivos de exportación", "Cofinancia el 20 % de las obras parcelarias"),
                ("Junta de Usuarios Chao", "Regional", "Organización de usuarios", "Cooperante", "Cuidar el acuífero", "Controla los volúmenes de bombeo"),
                ("Productores aguas abajo", "Local", "Particulares", "Oponente", "Temor a que baje el nivel de sus pozos", "Participan en el monitoreo del acuífero"),
                ("Gobierno Regional La Libertad", "Regional", "Gobierno Regional", "Cooperante", "Ampliar el área con riego tecnificado", "Financia y ejecuta la obra")]
ALTERNATIVAS = ("Riego presurizado por goteo con bombeo eléctrico desde el pozo BV-02", "Riego por microaspersión con bombeo eléctrico desde el mismo pozo")
HORIZONTE, CLAVE_HORIZONTE = (10, "El palto alcanza su plena producción en el quinto año, dentro de ese periodo."), "plena producción en el quinto año"
ACREDITA, CAUDAL = ("NO", "SI", "la Resolución Directoral N° 0412-2025-ANA-AAA HCH"), 62
OFERTA = ([60] * 12, [6] * 12, [60] * 12, [18, 18, 18, 18, 18, 20, 20, 20, 20, 18, 18, 18])
OFERTA_EN_TEXTO = True
FUENTE_OFERTA = "Prueba de bombeo del pozo BV-02, agosto de 2025"
ETO, PEF = [5.2, 5.4, 5.1, 4.3, 3.4, 2.8, 2.6, 2.8, 3.2, 3.8, 4.3, 4.8], [.1, .1, .1, 0, 0, 0, 0, 0, 0, 0, 0, .1]
SIN = ("GRAVEDAD", .45)
CEDULA_SIN = [("GRAVEDAD", "MAÍZ AMARILLO DURO", [35, 35, 35, 35, 0, 0, 30, 30, 30, 30, 30, 0]), ("GRAVEDAD", "CAMOTE", [0, 0, 20, 20, 20, 20, 20, 0, 0, 0, 0, 0])]
KC_SIN = [[.6, 1, 1.15, .8, 0, 0, .4, .7, 1.05, 1.15, .75, 0], [0, 0, .5, .8, 1.15, 1.1, .7, 0, 0, 0, 0, 0]]
FUENTE_SIN = "Declaraciones de intención de siembra 2025, Comisión Buena Vista"
CON = [(60, "GOTEO", 90)]
CEDULA_CON = [("GOTEO", "PALTO", [40] * 12), ("GOTEO", "ESPÁRRAGO", [20] * 12)]
KC_CON = [[.75, .75, .72, .7, .7, .65, .65, .68, .7, .72, .75, .75], [.95, .95, .9, .6, .5, .8, .95, .95, .9, .5, .6, .9]]
FUENTE_CON = "Plan de reconversión de la asociación, 2026"
TECNICO = ("Un solo cabezal de 62 l/s atiende las 60 ha en cuatro turnos, con 16 horas de bombeo en los meses de verano.", "El cabezal se ubica junto al pozo BV-02, en terreno de la asociación, a 40 metros de la línea eléctrica de media tensión.",
           "Se eligió goteo porque el suelo es arenoso y el agua del pozo es escasa; permite aplicar los fertilizantes con el riego.")
DESCRIPCION = "Electrobomba sumergible de 75 Hp en el pozo BV-02, reservorio con geomembrana, cabezal de filtrado y fertirriego automático, redes de PVC y líneas de goteo en 60 ha."
EXPEDIENTE = 88000
COMUNES = {25: ("Revestimiento con geomembrana", 1, 186400, 2400), 26: ("Bomba accionada con motor eléctrico", 1, 142800, 62), 27: ("Inyector hidráulico", 1, 48600, 1200), 28: ("Cabezal de filtrado", 1, 97500, 223),
           29: ("Tubería de PVC", 1860, 118.4, 62), 30: ("Tubería de HDPE", 7400, 42.6, 15), 31: ("Material noble", 1, 39200, None), 32: ("Automático", 1, 84500, None), 33: ("Varios", 1, 63400, None)}
PARCELARIA, CAPACITACION, ASISTENCIA = ("Riego por goteo", 14300), (1, 32000), (1, 78500)
FUENTE_COSTOS, HP = "Proformas de proveedores de Trujillo y Lima, abril de 2026", 75
PLAZOS = [(F(2027, 2, 1), F(2027, 4, 30)), (F(2027, 6, 1), F(2028, 2, 29)), (F(2028, 1, 10), F(2028, 3, 10)), (F(2028, 3, 13), F(2029, 3, 12))]
AVANCE, AVANCE_EN_SOLES = [[.6, .4, 0, 0, 0, 0], [0, .1, .4, .3, .2, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, .8, .2]], True
PUBLICO, MODALIDAD = .8, ("obras por impuestos, según la Ley N° 29230", "ADMINISTRACIÓN INDIRECTA – ley 29230 (OBRAS POR IMPUESTOS)")
REPOSICION, REPONE = (216000, 6), "las líneas de goteo"
OYM_SIN, OYM_CON = (21600, 6400, 1100), (28800, 14500, 2600)
BOMBEO_SIN, BOMBEO_CON = (60, 14, 260, None, (.052, 17.4)), (75, 16, 300, .46, None)
BENEF_SIN = [("MAÍZ AMARILLO DURO", 35, 7800, 1.15, 5900), ("CAMOTE", 20, 21000, .6, 7400)], []
BENEF_CON = [], [("PALTO", 40, [0, 0, 4200, 8600, 13500, 14000, 14000, 14000, 14000, 14000], 5.2, [21000, 9800, 14200, 18600, 23400, 23800, 23800, 23800, 23800, 23800]), ("ESPÁRRAGO", 20, [2100, 7800, 9600, 10200, 10200, 10200, 9800, 9200, 8600, 8000], 4.6, [26500, 24800, 25600, 26100, 26100, 26100, 25800, 25200, 24600, 24000])]
OPERADOR, ACUERDOS = "Asociación de Productores Agrarios Buena Vista", [("Convenio de operación entre la asociación y la junta", "Cubrir la tarifa eléctrica y el mantenimiento del cabezal")]
PELIGROS = {"Sismos": ("ALTO", "Uniones flexibles en la caseta y el cabezal", 9800), "Sequías": ("MEDIO", "Reservorio de regulación y control del nivel del pozo", None), "Inundaciones": ("BAJO", "Dren perimetral alrededor del cabezal", 7600)}
CERTIFICADO, IMPACTOS, FECHA = True, [[], []], F(2026, 8, 5)
CONFLICTOS, CORRIGE, PROHIBIDOS = {}, {}, {}
DOCUMENTOS = [
    ("01_Perfil_Tomo_I.pdf", "Perfil, tomo I: identificación", [*IDENTIDAD, *DIAGNOSTICO]),
    ("02_Perfil_Tomo_II.docx", "Perfil, tomo II: agua y demanda", [*AGUA, s_tecnico]),
    ("03_Costos.xlsx", "Costos del proyecto", [s_descripcion, s_presupuesto, s_plazos, s_avance]),
    ("04_Operacion_y_Beneficios.pdf", "Operación, financiamiento y beneficios", [s_financiamiento, s_oym, s_benef_sin, s_benef_con, s_rentabilidad]),
    ("05_Gestion.docx", "Gestión del proyecto", [s_sostenibilidad, s_riesgos, s_ambiente, s_fecha]),
]
LEEME = """Qué prueba: un solo método de riego, frutales permanentes con rendimiento y costo por año, bombeo petrolero hoy y eléctrico con proyecto, acreditación (sin licencia),
cédulas con los cultivos en filas, Kc con los cultivos en otro orden, tiempos de viaje en minutos, cronograma en porcentajes y también en soles, certificación ambiental ya aprobada.
Sin dato: código único, microcuenca, comité de usuarios, segundo método de riego, impactos ambientales."""
