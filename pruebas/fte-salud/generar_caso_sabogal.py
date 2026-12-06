"""Caso de prueba FICTICIO de la FTE Salud (establecimiento de 12 horas con rol Puerta de Entrada):
"Mejoramiento y ampliación de los servicios de salud del Centro de Salud José Sabogal (I-3), distrito de José
Sabogal, provincia de San Marcos, Cajamarca".

Los códigos RENIPRESS y UBIGEO son reales (los trae la hoja ES/UBIGEO de la ficha) para que las fórmulas
completen nombre, categoría y ubicación; todo lo demás (población, atenciones, costos, personas, documentos) es
inventado.

Documentos (formatos distintos a propósito):
  01 PDF  Resumen del estudio (A, B, C, D, E1.1.1, E1.1.2, E1.2, E1.3, E2.1, E3, F)
  02 XLSX Población asignada por edades (G1.2, G1.3) y producción/atenciones 2021-2025 (E1.1.3.2, G3)
  03 PDF  Oficio de la DIRESA: RIS, zona y sectores sanitarios, referencias, cartera, morbilidad (G1.1, G2.x)
          - la tabla de morbilidad va como IMAGEN (solo está ahí)
  04 PDF  Diagnóstico del establecimiento: NTS 113, oferta (H1-E4), Sección H (ambientes y seguridad)
  05 PDF  Terreno: partida registral, linderos, servicios, peligros (A4, A5, J)
  06 JPG  Foto de celular de la tabla de peligros del 05
  07 DOCX Planteamiento técnico: PMF (I, E2.4.1), metas (E2.4.3), costos (E2.4.4.2), cronograma (E2.4.4.3),
          O&M (E2.4.4.5), alternativa 2 (Alt 2)
Tres conflictos a propósito, anotados en LEEME.txt.

Uso:  python pruebas/fte-salud/generar_caso_sabogal.py  ->  pruebas/fte-salud/caso-sabogal/
"""
import io
import random
from pathlib import Path

import openpyxl
from docx import Document
from docx.shared import Pt
from openpyxl.styles import Font
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-sabogal"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE SALUD (no es un documento oficial)"
random.seed(4500)

ES = {"renipress": "00004500", "nombre": "Centro de Salud José Sabogal", "cat": "I-3", "ubigeo": "061007",
      "distrito": "José Sabogal", "localidad": "Venecia", "lat": -7.25159655, "lon": -78.03733593, "altitud": 2785}
ZONA = {"renipress": "00004501", "nombre": "Centro de Salud San Marcos (I-4, 24 horas)", "ubigeo": "061001"}
VINCULADOS = [  # (renipress, nombre, categoría, distancia km, tiempo min)
    ("00004497", "Puesto de Salud Malat", "I-2", 14.5, 45),
    ("00004498", "Puesto de Salud Liclíconga", "I-2", 18.0, 60),
    ("00004496", "Puesto de Salud Tinyayoc", "I-1", 7.2, 25),
    ("00004495", "Puesto de Salud Huagal", "I-1", 9.8, 35),
    ("00004499", "Puesto de Salud Matibamba", "I-1", 21.4, 75),
]
PROYECTO = ("MEJORAMIENTO Y AMPLIACIÓN DE LOS SERVICIOS DE SALUD DEL CENTRO DE SALUD JOSÉ SABOGAL - I-3 DEL "
            "DISTRITO DE JOSÉ SABOGAL - PROVINCIA DE SAN MARCOS - DEPARTAMENTO DE CAJAMARCA")
ANIOS = [2021, 2022, 2023, 2024, 2025]

# ------------------------------------------------------------------ población (G1.2 / G1.3)
EDADES = [str(e) for e in range(20)] + ["20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
                                       "60-64", "65-69", "70-74", "75-79", "80 y +"]


def piramide(total):
    """Reparte una población en edades simples 0-19 y quinquenios 20-80+ (forma de pirámide rural)."""
    pesos = [2.3 - e * 0.02 for e in range(20)] + [8.6, 7.9, 7.2, 6.5, 5.8, 5.2, 4.5, 3.9, 3.3, 2.7, 2.1, 1.5, 1.3]
    s = sum(pesos)
    vals = [round(total * p / s) for p in pesos]
    vals[0] += total - sum(vals)
    return vals


POB_ES = 6120  # población asignada al sector sanitario del C.S. José Sabogal (2026)
POB_VINC = [1480, 1215, 860, 940, 735]
POBLACIONES = {ES["renipress"]: piramide(POB_ES), **{v[0]: piramide(p) for v, p in zip(VINCULADOS, POB_VINC)}}
POB_TOTAL = POB_ES + sum(POB_VINC)  # 11 350
POB_OFICIO = 11420  # CONFLICTO 1: el oficio de la DIRESA redondea otra cifra
ESPECIALES = {  # del ES (edades especiales, nacimientos, población femenina, gestantes)
    "28 días": 9, "0-5 meses": 54, "6-11 meses": 56, "Nacimientos": 112, "Población femenina": 3090,
    "Fem. 10-14": 322, "Fem. 15-19": 301, "Fem. 20-49": 1385, "Gestantes esperadas": 135}
TASA = 0.0085

# ------------------------------------------------------------------ producción histórica (E1.1.3.2 / G3)
PRODUCCION = {  # servicio: (unidad, [2021..2025])
    "Medicina General": ("Atenciones", [7840, 8215, 8630, 8902, 9318]),
    "Obstetricia (control prenatal y planificación familiar)": ("Atenciones", [3120, 3245, 3301, 3410, 3528]),
    "Odontología General": ("Atenciones", [1865, 2010, 2144, 2239, 2306]),
    "CRED (crecimiento y desarrollo)": ("Atenciones", [2950, 3012, 3105, 3188, 3240]),
    "Inmunizaciones": ("Atenciones", [4120, 3988, 4205, 4310, 4389]),
    "Psicología": ("Atenciones", [610, 702, 780, 845, 912]),
    "Nutrición": ("Atenciones", [540, 588, 640, 690, 731]),
    "Tópico de urgencias y emergencias": ("Atenciones", [1430, 1512, 1604, 1688, 1745]),
    "Laboratorio (toma de muestras)": ("Exámenes", [5210, 5480, 5795, 6012, 6380]),
}

# ------------------------------------------------------------------ oferta (E1.1.3.4)
OFERTA = [  # servicio, oferta sin PI, H1, H2, H3, H4, H5, I1, I2, I3, I4, E1, E2, E3, E4
    ("Medicina General", 9984, 2, 1578, 0.8, 1262, 4, 1, 12, 3744, 4, 1, 12, 3744, 4),
    ("Control Pre Natal", 3787, 1, 1578, 0.8, 1262, 3, 1, 12, 3744, 3, 1, 12, 3744, 3),
    ("Odontología General", 2524, 1, 1578, 0.8, 1262, 2, 1, 6, 1872, 2, 1, 6, 1872, 2),
    ("Consultorio CRED", 3787, 1, 1578, 0.8, 1262, 3, 1, 12, 3744, 3, 1, 12, 3744, 3),
]

# ------------------------------------------------------------------ costos (E2.4.4.2)
COSTOS = [  # componente, precio de mercado, precio social, inicio, fin
    ("Construcción Consulta Externa (UPSS)", 3_412_580),
    ("Construcción Atención de Urgencias y Emergencias", 1_284_310),
    ("Construcción Patología Clínica (toma de muestras y laboratorio)", 812_440),
    ("Construcción Farmacia (dispensación)", 356_920),
    ("Construcción Salud Familiar y Comunitaria", 298_150),
    ("Construcción Desinfección y Esterilización", 241_700),
    ("Construcción Servicios generales y administración", 1_103_870),
    ("Obras exteriores (cerco, veredas, estacionamiento)", 486_230),
    ("Plan de contingencia (habilitación temporal)", 318_500),
]
INFRA = sum(c for _, c in COSTOS[:-1])  # 7 996 200 sin contingencia
EQUIPOS = [("Equipos biomédicos", 1_486_300), ("Equipos complementarios", 214_900), ("Equipos electromecánicos", 268_450),
           ("Instrumental", 96_120), ("Mobiliario clínico", 184_700), ("Mobiliario administrativo", 102_380),
           ("Equipos informáticos", 158_600), ("Vehículo (ambulancia rural tipo I)", 389_000)]
INTANGIBLES = [("Plan de mantenimiento preventivo y correctivo", 42_000), ("Campañas de difusión de la cartera de servicios", 28_500)]
EXPEDIENTE, EXP_CONT, SUPERVISION, SUP_CONT, LIQUIDACION = 398_400, 15_900, 512_300, 12_700, 58_600
FACTOR_SOCIAL = 0.8474
TOTAL = INFRA + COSTOS[-1][1] + sum(c for _, c in EQUIPOS) + sum(c for _, c in INTANGIBLES) + \
    EXPEDIENTE + EXP_CONT + SUPERVISION + SUP_CONT + LIQUIDACION
INFRA_RESUMEN = 8_046_200  # CONFLICTO 2: el resumen (01) da otro costo de infraestructura que el detalle (07)
INICIO_ET = "02/03/2027"
INICIO_OBRA = "01/10/2027"   # en 07
INICIO_OBRA_RESUMEN = "noviembre de 2027"  # CONFLICTO 3: el resumen dice otro mes
MESES = {"Contratación del ET": 2, "Elaboración del ET": 4, "Revisión y aprobación del ET": 1,
         "Contratación de la ejecución": 2, "Ejecución del proyecto": 12, "Recepción y liquidación": 2}
OM = {"Remuneraciones": 214_800, "Servicios (luz, agua, internet)": 46_300, "Insumos": 62_150, "Otros": 11_900}
MANT = {"Infraestructura": 51_200, "Equipamiento": 73_600}

PMF = [  # ambiente, cantidad (programa médico funcional / E2.4.1 / Sección I)
    ("Consultorio de Medicina General", 2), ("Teleconsultorio", 1), ("Consultorio CRED", 1),
    ("Sala de Inmunizaciones", 1), ("Sala de Estimulación Temprana", 1), ("Prevención y Control de Tuberculosis", 1),
    ("Atención Integral y Consejería del Adolescente", 1), ("Control Prenatal", 1), ("Planificación Familiar", 1),
    ("Psicoprofilaxis", 1), ("Consultorio de Psicología", 1), ("Consultorio de Nutrición", 1),
    ("Consultorio de Odontología General", 1), ("Tópico de Procedimientos de Consulta Externa", 1),
    ("Tópico de Urgencias y Emergencias", 1), ("Sala de Procedimientos de Enfermería", 1), ("Sala de Observación", 1),
    ("Toma de Muestras", 1), ("Laboratorio de Hematología", 1), ("Laboratorio de Bioquímica", 1),
    ("Sala de Ecografía General", 1), ("Dispensación y Expendio", 1), ("Sala de Salud Familiar y Comunitaria", 1),
]

# ------------------------------------------------------------------ utilidades

estilos = getSampleStyleSheet()
P = lambda t, s="BodyText": Paragraph(t, estilos[s])


def tabla(filas, anchos=None, encabezado=True, fuente=8):
    t = Table(filas, colWidths=anchos, repeatRows=1 if encabezado else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), fuente),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
    if encabezado:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe8f1")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(st))
    return t


def pdf(nombre, elementos):
    def pie(c, d):
        c.saveState()
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.red)
        c.drawString(1.5 * cm, 1 * cm, AVISO)
        c.setFillColor(colors.black)
        c.drawRightString(19.5 * cm, 1 * cm, f"Página {d.page}")
        c.restoreState()
    SimpleDocTemplate(str(SALIDA / nombre), pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                      topMargin=1.5 * cm, bottomMargin=1.6 * cm).build(elementos, onFirstPage=pie, onLaterPages=pie)


def fuente(tam):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def imagen_tabla(filas, anchos, titulo, escala=2):
    """Dibuja una tabla como imagen (simula una captura o un escaneo)."""
    alto_f = 26 * escala
    W = sum(anchos) * escala + 20 * escala
    H = (len(filas) + 2) * alto_f + 20 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(12 * escala), fuente(14 * escala)
    d.text((10 * escala, 6 * escala), titulo, fill="black", font=fb)
    y = 10 * escala + alto_f
    for i, fila in enumerate(filas):
        x = 10 * escala
        for w, celda in zip(anchos, fila):
            d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala,
                        fill=(225, 232, 241) if i == 0 else None)
            d.text((x + 4 * escala, y + 6 * escala), str(celda), fill="black", font=f)
            x += w * escala
        y += alto_f
    return im


def miles(n):
    return f"{n:,.0f}".replace(",", " ")


def soles(n):
    return f"S/ {n:,.2f}"


# ------------------------------------------------------------------ 01 resumen del estudio

def doc01():
    e = [P("GOBIERNO REGIONAL DE CAJAMARCA – DIRECCIÓN REGIONAL DE SALUD", "Title"),
         P("RESUMEN EJECUTIVO DEL ESTUDIO DE PREINVERSIÓN A NIVEL DE FICHA TÉCNICA ESTÁNDAR", "Heading2"),
         P(f"<b>Nombre del proyecto:</b> {PROYECTO}"),
         P("<b>Naturaleza de la intervención:</b> Mejoramiento y ampliación."),
         P("<b>Unidad productora:</b> " + f"{ES['nombre']} (categoría {ES['cat']}), código único RENIPRESS N° {ES['renipress']}, "
           f"establecimiento de 12 horas con rol Puerta de Entrada de la RIS San Marcos, ubicado en la localidad de "
           f"{ES['localidad']}, distrito de {ES['distrito']}, provincia de San Marcos, región Cajamarca (sierra, zona rural, "
           f"{ES['altitud']} m s.n.m.)."),
         P("<b>Espacio geográfico de la unidad productora:</b> distrital (atiende a la población del distrito de José Sabogal)."),
         Spacer(1, 6),
         P("1. Análisis previo de la intervención (Sección A)", "Heading3"),
         P("El alcance de la intervención comprende TODO EL ESTABLECIMIENTO DE SALUD: la infraestructura actual (adobe, 1988, "
           "con ampliaciones de material noble de 2004) no permite incrementar la capacidad de atención y el área a intervenir "
           "supera el 40 % del área total. Se verificó en el Banco de Inversiones que la inversión no se duplica con otro PI o "
           "IOARR (consulta del 12/05/2026). El establecimiento SÍ es de 12 horas con rol Puerta de Entrada según el documento "
           "de estructuración de la RIS. El terreno cuenta con partida registral a nombre del Gobierno Regional de Cajamarca "
           "(ver documento 05) y cumple con las disposiciones para terreno en uso; la zonificación es compatible: terreno "
           "destinado a salud."),
         P("2. Responsables (Sección D)", "Heading3"),
         tabla([["Órgano", "Sector", "Pliego", "Nombre", "Responsable"],
                ["OPMI", "GOBIERNOS REGIONALES", "Gobierno Regional de Cajamarca", "Oficina de Programación Multianual de Inversiones – GORE Cajamarca", "Econ. Lucía Fernanda Paredes Huamán"],
                ["UF", "GOBIERNOS REGIONALES", "Gobierno Regional de Cajamarca", "Unidad Formuladora de la Dirección Regional de Salud Cajamarca", "Ing. Marco Antonio Chávez Rojas"],
                ["UEI", "GOBIERNOS REGIONALES", "Gobierno Regional de Cajamarca", "Programa Regional de Infraestructura en Salud – PRIS Cajamarca", "Arq. Daniela Rocío Terrones Vigo"]],
               [1.3 * cm, 3.2 * cm, 3.2 * cm, 6 * cm, 4 * cm], fuente=7),
         P("Responsable de la formulación de la FTE: Econ. Javier Enrique Alcántara Mendoza (CEP 08452)."),
         P("3. Área de estudio y área de influencia (E1.1.1)", "Heading3"),
         P(f"Área de estudio: zona sanitaria San Marcos (RIS San Marcos). Área de influencia: sector sanitario José Sabogal, "
           f"localidades de {ES['localidad']} (capital distrital, coordenadas {ES['lat']}, {ES['lon']}), Malat (-7.1494699, "
           f"-78.06018346), Liclíconga (-7.27189469, -77.91045089), Tinyayoc (-7.19671903, -78.04436809), Huagal (-7.30187383, "
           f"-78.02057603) y Matibamba (-7.35684375, -77.89182955). Región natural: SIERRA. Zona: RURAL."),
         P(f"Tasa de crecimiento poblacional intercensal del distrito: {TASA * 100:.2f} % anual (INEI, censos 2007-2017)."),
         P(f"Población total del área de influencia 2026: {miles(POB_TOTAL)} habitantes (detalle por edades en el documento 02)."),
         P("4. Problema central, objetivo y alternativas", "Heading3"),
         P("<b>Problema central:</b> Inadecuada e insuficiente prestación de los servicios de salud del primer nivel de atención "
           "en el C.S. José Sabogal para la población del sector sanitario José Sabogal."),
         P("<b>Objetivo central:</b> Adecuada y suficiente prestación de los servicios de salud del primer nivel de atención en "
           "el C.S. José Sabogal para la población de su área de influencia."),
         tabla([["Indicador del objetivo", "Línea base (2025)", "Valor al final del PI", "Fuente de verificación"],
                ["Población atendida", "8 640 personas", "11 350 personas", "Reportes HIS-MINSA del establecimiento"]],
               [5 * cm, 3.5 * cm, 3.5 * cm, 5.5 * cm]),
         P("<b>Alternativa 1:</b> construcción de infraestructura en terreno actual (demolición de los bloques de adobe y "
           "construcción de dos bloques de dos niveles en concreto armado, sistema CONVENCIONAL), habilitación temporal "
           "(contingencia) en el local comunal de Venecia, adquisición de equipos biomédicos, complementarios, electromecánicos, "
           "instrumental, mobiliario clínico y administrativo, equipos informáticos y una ambulancia rural."),
         P("<b>Alternativa 2:</b> mismas acciones pero con sistema constructivo NO CONVENCIONAL (estructura metálica liviana "
           "con paneles termoacústicos) y edificación temporal en el terreno actual."),
         P("5. Horizonte, costos y sostenibilidad", "Heading3"),
         P(f"Horizonte: fase de ejecución de {sum(MESES.values())} meses (expediente técnico {sum(list(MESES.values())[:3])} meses y "
           f"ejecución física {sum(list(MESES.values())[3:])} meses) y fase de funcionamiento de 120 meses (10 años)."),
         P(f"Costo de inversión total a precios de mercado: {soles(TOTAL)}, de los cuales infraestructura {soles(INFRA_RESUMEN)}. "
           f"Inicio previsto de la obra: {INICIO_OBRA_RESUMEN}."),
         P("La operación y mantenimiento estará a cargo de la Unidad Ejecutora 401 – Salud Cajamarca (Red de Salud San Marcos), "
           "que se compromete mediante Acta de Compromiso N° 018-2026-GR.CAJ/DIRESA-RSSM del 20/07/2026. Índice de cobertura de "
           "los costos de O&M: 1.12. Modalidad de ejecución: Administración Indirecta – por contrata para infraestructura, plan de "
           "contingencia y equipamiento. Fuente de financiamiento: RECURSOS ORDINARIOS."),
         tabla([["Tipo de riesgo", "Descripción", "Impacto", "Medida", "Costo (S/)"],
                ["Desastre", "Sismo de gran magnitud (zona sísmica 3)", "Alto", "Muro de contención", "64 800"],
                ["Cambio Climático", "Lluvias intensas que saturan el talud posterior", "Medio", "Drenaje fluvial", "38 500"],
                ["Social", "Oposición temporal de pobladores al traslado de servicios", "Bajo", "Sensibilización", "6 000"]],
               [3 * cm, 6.5 * cm, 1.6 * cm, 3.4 * cm, 2.2 * cm], fuente=7),
         P("6. Conclusión", "Heading3"),
         P("El proyecto es VIABLE: la alternativa 1 tiene el menor costo por beneficiario, cierra la brecha de capacidad "
           "instalada del primer nivel en el sector sanitario José Sabogal y cuenta con sostenibilidad asegurada por la "
           "Red de Salud San Marcos. Fecha de culminación de la formulación: 14/08/2026."),
         ]
    pdf("01_Resumen_Ejecutivo_FTE_CS_Jose_Sabogal.pdf", e)


# ------------------------------------------------------------------ 02 excel de población y producción

def doc02():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Población asignada 2026"
    ws.append([AVISO])
    ws.append(["Población asignada por establecimiento y edad – 2026 (DIRESA Cajamarca, Oficina de Estadística)"])
    ws.append([])
    ws.append(["RENIPRESS", "Establecimiento", "Rol"] + EDADES + ["TOTAL"])
    for c in ws[4]:
        c.font = Font(bold=True)
    filas = [(ES["renipress"], ES["nombre"], "Puerta de Entrada (12 h)")] + [(v[0], v[1], "Vinculado") for v in VINCULADOS]
    for ren, nom, rol in filas:
        ws.append([ren, nom, rol] + POBLACIONES[ren] + [sum(POBLACIONES[ren])])
    ws.append([])
    ws.append(["Edades especiales y grupos del C.S. José Sabogal (00004500)"])
    for k, v in ESPECIALES.items():
        ws.append([k, v])
    for row in ws.iter_rows(min_row=5, max_row=10, max_col=1):
        for c in row:
            c.number_format = "@"

    ws2 = wb.create_sheet("Producción HIS 2021-2025")
    ws2.append([AVISO])
    ws2.append(["Producción de servicios del C.S. José Sabogal (fuente: HIS-MINSA)"])
    ws2.append(["Servicio", "Unidad de medida"] + ANIOS)
    for c in ws2[3]:
        c.font = Font(bold=True)
    for s, (u, v) in PRODUCCION.items():
        ws2.append([s, u] + v)
    ws2.append([])
    ws2.append(["Atenciones de servicios médicos (para el cálculo de la demanda, G3)"])
    ws2.append(["Servicio médico"] + ANIOS)
    ws2.append(["MEDICINA GENERAL"] + PRODUCCION["Medicina General"][1])
    ws2.append(["MEDICINA FAMILIAR", 0, 0, 0, 0, 0])
    wb.save(SALIDA / "02_Poblacion_y_Produccion_HIS_2021_2025.xlsx")


# ------------------------------------------------------------------ 03 oficio DIRESA (RIS, referencias, morbilidad)

MORBILIDAD = [("Infecciones agudas de las vías respiratorias superiores", 2184), ("Caries dental", 1530),
              ("Enfermedades de la cavidad bucal y glándulas salivales", 912), ("Desnutrición y anemias nutricionales", 846),
              ("Enfermedades infecciosas intestinales", 702), ("Dorsopatías", 615), ("Infección de vías urinarias", 548),
              ("Gastritis y duodenitis", 501), ("Obesidad y otros de hiperalimentación", 377), ("Trastornos de ansiedad", 296)]
OTRAS_CAUSAS = 3120


def doc03():
    e = [P("DIRECCIÓN REGIONAL DE SALUD CAJAMARCA", "Title"),
         P("OFICIO N° 0731-2026-GR.CAJ/DRS-DESP", "Heading2"),
         P("Cajamarca, 03 de junio de 2026"),
         P("Señor: Ing. Marco Antonio Chávez Rojas – Responsable de la Unidad Formuladora DIRESA Cajamarca"),
         P("Asunto: Información de la RIS San Marcos para la FTE del C.S. José Sabogal"),
         P("Por el presente le comunico que la RIS San Marcos se encuentra <b>ESTRUCTURADA</b> (Acta de talleres de "
           "estructuración del 15/11/2025, remitida con Oficio N° 1190-2025-GR.CAJ/DRS). Su zona sanitaria es la del "
           f"{ZONA['nombre']}, RENIPRESS {ZONA['renipress']}, UBIGEO {ZONA['ubigeo']} (distrito de Pedro Gálvez). El "
           f"C.S. José Sabogal (RENIPRESS {ES['renipress']}) es el establecimiento de 12 horas con rol Puerta de Entrada del "
           f"sector sanitario José Sabogal, UBIGEO {ES['ubigeo']}."),
         P(f"La población del área de influencia validada por esta Dirección asciende a {miles(POB_OFICIO)} habitantes."),
         P("Establecimientos vinculados que refieren al C.S. José Sabogal:", "Heading3"),
         tabla([["N°", "RENIPRESS", "Establecimiento", "Categoría", "Distancia (km)", "Tiempo (min)"]] +
               [[i + 1, v[0], v[1], v[2], v[3], v[4]] for i, v in enumerate(VINCULADOS)],
               [1 * cm, 2.4 * cm, 5.6 * cm, 2 * cm, 2.6 * cm, 2.4 * cm]),
         P("Referencias actuales del C.S. José Sabogal (G2.1)", "Heading3"),
         tabla([["ES de referencia", "RENIPRESS", "Tiempo", "Distancia", "Vía de acceso", "Comunicación", "Traslado", "UPSS que refiere"],
                ["C.S. San Marcos (I-4)", "00004501", "1 h 40 min", "48 km", "Afirmado", "Celular del ES", "Ambulancia ES", "Partos, emergencias, ecografía, rayos X"],
                ["Hospital Regional Docente de Cajamarca (II-2)", "00004535", "3 h 30 min", "112 km", "Pista", "Celular del ES", "Ambulancia ES", "Especialidades, internamiento"],
                ["Hospital II-1 Cajabamba", "00004418", "4 h 10 min", "125 km", "Afirmado", "Radio", "Ambulancia Municipal", "Consulta de especialidades"]],
               [3.4 * cm, 1.7 * cm, 1.5 * cm, 1.4 * cm, 1.5 * cm, 1.9 * cm, 2.1 * cm, 4 * cm], fuente=6),
         P("Principales causas de referencia 2025: (1) Parto institucional – 64; (2) Dolor abdominal agudo – 41; "
           "(3) Traumatismos – 37; (4) Neumonía en menores de 5 años – 22; (5) Hipertensión inducida por el embarazo – 15."),
         P("Laboratorio referencial más cercano: Laboratorio del C.S. San Marcos (RENIPRESS 00004501), a 1 h 40 min. Centro de "
           "salud mental comunitario: CSMC San Marcos (RENIPRESS 00034461), a 1 h 45 min."),
         P("Referencias proyectadas con el proyecto (G2.2)", "Heading3"),
         P("Con el proyecto, los cinco establecimientos vinculados referirán al C.S. José Sabogal (puerta de entrada) la consulta "
           "de medicina general, las emergencias y la ecografía, con los tiempos y distancias de la tabla de vinculados; el C.S. "
           "José Sabogal seguirá refiriendo partos e internamiento al C.S. San Marcos (zona sanitaria, 1 h 40 min, 48 km)."),
         P("Cartera de servicios actual (G2.3)", "Heading3"),
         tabla([["Servicio", "C.S. San Marcos", "P.S. Malat", "P.S. Liclíconga", "P.S. Tinyayoc", "P.S. Huagal", "P.S. Matibamba", "C.S. José Sabogal"],
                ["Medicina general", "X", "", "", "", "", "", "X"], ["Pediatría", "X", "", "", "", "", "", ""],
                ["Tópico de procedimientos de consulta externa", "X", "X", "X", "X", "X", "X", "X"],
                ["Inmunizaciones", "X", "X", "X", "X", "X", "X", "X"], ["Control prenatal", "X", "X", "X", "X", "X", "X", "X"],
                ["Psicoprofilaxis", "X", "", "", "", "", "", "X"], ["Atención integral del adulto mayor", "X", "", "", "", "", "", "X"],
                ["Prevención y control de TBC", "X", "X", "X", "", "", "", "X"], ["Nutrición", "X", "", "", "", "", "", "X"],
                ["Odontología con soporte radiológico", "X", "", "", "", "", "", ""], ["Sala de observación", "X", "", "", "", "", "", "X"],
                ["Internamiento", "X", "", "", "", "", "", ""], ["Radiografía convencional simple", "X", "", "", "", "", "", ""],
                ["Laboratorio I-3", "X", "", "", "", "", "", "X"], ["Botiquín", "", "X", "X", "X", "X", "X", ""]],
               [5 * cm, 1.8 * cm, 1.6 * cm, 1.8 * cm, 1.8 * cm, 1.6 * cm, 1.8 * cm, 2 * cm], fuente=6),
         PageBreak(),
         P("Perfil epidemiológico 2025 del C.S. José Sabogal (captura del reporte HIS – ver imagen)", "Heading3")]
    im = imagen_tabla([["N°", "Causa de morbilidad (consulta externa)", "Casos", "%"]] +
                      [[i + 1, c, n, f"{n / (sum(x for _, x in MORBILIDAD) + OTRAS_CAUSAS) * 100:.1f}"] for i, (c, n) in enumerate(MORBILIDAD)] +
                      [["", "Otras causas", OTRAS_CAUSAS, f"{OTRAS_CAUSAS / (sum(x for _, x in MORBILIDAD) + OTRAS_CAUSAS) * 100:.1f}"]],
                      [40, 420, 80, 60], "Reporte HIS – 10 primeras causas de morbilidad 2025 – C.S. José Sabogal")
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    b = io.BytesIO()
    im.save(b, "PNG")
    b.seek(0)
    e += [RLImage(b, width=17 * cm, height=17 * cm * im.height / im.width),
          Spacer(1, 10), P("Atentamente,"), P("M.C. Rosa Elvira Cabanillas Díaz – Directora Ejecutiva de Salud de las Personas")]
    pdf("03_Oficio_DIRESA_RIS_Referencias_Morbilidad.pdf", e)


# ------------------------------------------------------------------ 04 diagnóstico del establecimiento

def doc04():
    nts = [["UPSS / actividad", "Factor", "Norma", "N°", "B", "R", "M", "Estado situacional"],
           ["UPSS Consulta Externa", "Infraestructura", "NTS 113-MINSA/DGIEM", 9, 1, 3, 5, "Adobe 1988, fisuras en muros y humedad; consultorios de 9 a 11 m2 (norma 13.5 m2)"],
           ["UPSS Consulta Externa", "Equipamiento", "NTS 113-MINSA/DGIEM", 46, 12, 18, 16, "Equipos con más de 10 años; falta mesa ginecológica y unidad dental operativa"],
           ["UPSS Consulta Externa", "Recursos humanos", "R.M. N°176-2014/MINSA", 14, 14, 0, 0, "2 médicos, 2 obstetras, 3 enfermeras, 1 odontólogo, 1 psicólogo, 5 técnicos"],
           ["Atención de Urgencia y Emergencia", "Infraestructura", "NTS 113-MINSA/DGIEM", 2, 0, 1, 1, "Tópico compartido con procedimientos, sin sala de observación"],
           ["Actividad de pruebas rápidas y toma de muestras", "Infraestructura", "NTS 113-MINSA/DGIEM", 1, 0, 0, 1, "Ambiente improvisado en pasadizo"],
           ["Actividad de Atención de medicamentos", "Infraestructura", "NTS 113-MINSA/DGIEM", 1, 0, 1, 0, "Farmacia de 8 m2 sin almacén"]]
    ofe = [["Servicio", "Oferta sin PI", "H1", "H2", "H3", "H4", "H5", "I1", "I2", "I3", "I4", "E1", "E2", "E3", "E4"]] + \
          [[o[0]] + [str(x) for x in o[1:]] for o in OFERTA]
    amb = [["UPSS", "Ambiente", "Exclusivo / Funcional", "Funcional con", "Cantidad", "Área actual (m2)"],
           ["Consulta Externa", "Medicina general", "Funcional", "Salud mental", 1, 11.0],
           ["Consulta Externa", "Teleconsultorio", "Funcional", "Medicina general", 0, 0],
           ["Consulta Externa", "Sala de inmunizaciones", "Funcional", "CRED", 1, 9.5],
           ["Consulta Externa", "Control prenatal", "Funcional", "Planificación familiar", 1, 10.2],
           ["Consulta Externa", "Odontología general", "Exclusivo", "", 1, 12.0],
           ["Urgencia y Emergencia", "Sala de procedimientos de enfermería", "Funcional", "Tópico", 1, 10.0],
           ["Desinfección y Esterilización", "Zona azul", "Funcional", "", 1, 6.0]]
    seg = [["Criterio (bloque de adobe, 1988)", "Bajo", "Medio", "Alto"],
           ["Materiales constructivos", "X", "", ""], ["Antigüedad", "X", "", ""], ["Bioseguridad", "X", "", ""],
           ["Zonificación", "", "X", ""], ["Confort", "X", "", ""], ["Servicios generales", "", "X", ""],
           ["Zonificación sísmica", "X", "", ""], ["Tipo de cimentación", "X", "", ""], ["Pertinencia / ubicación", "", "X", ""],
           ["Estado de conservación", "X", "", ""], ["Espacios para personas con discapacidad", "X", "", ""]]
    e = [P("DIAGNÓSTICO DEL ESTABLECIMIENTO DE SALUD – C.S. JOSÉ SABOGAL (I-3)", "Title"),
         P("Elaborado por: Arq. Pedro Luis Rabanal Sánchez (CAP 11207) e Ing. Civil Ana Cecilia Mostacero León (CIP 98411), "
           "julio de 2026."),
         P("1. Cumplimiento de normas técnicas (E1.1.3.3)", "Heading3"),
         tabla(nts, [3.6 * cm, 2.2 * cm, 2.8 * cm, 0.8 * cm, 0.7 * cm, 0.7 * cm, 0.7 * cm, 6 * cm], fuente=6),
         P("2. Oferta sin proyecto (E1.1.3.4)", "Heading3"),
         P("Factor productivo que se está optimizando: recursos humanos (se reprograman turnos para cubrir 12 horas). La oferta "
           "sin proyecto es el mínimo de la oferta de recursos humanos (OH), infraestructura (OI) y equipamiento (OE) de cada "
           "servicio. H2 = 1 578 horas anuales por profesional; H3 = 0.8; H4 = H2 × H3."),
         tabla(ofe, [3.2 * cm] + [1 * cm] * 14, fuente=6),
         P("3. Sección H – Diagnóstico de infraestructura", "Heading3"),
         tabla(amb, [3.6 * cm, 4.6 * cm, 2.8 * cm, 3.2 * cm, 1.4 * cm, 2 * cm], fuente=7),
         Spacer(1, 6),
         P("Grado de seguridad por criterio (evaluación del bloque principal de consulta externa):"),
         tabla(seg, [8 * cm, 2 * cm, 2 * cm, 2 * cm], fuente=7)]
    pdf("04_Diagnostico_ES_NTS113_Oferta_SeccionH.pdf", e)


# ------------------------------------------------------------------ 05 terreno y 06 foto

PELIGROS = [["Peligro", "¿Existe?", "Nivel", "¿Antecedentes?", "Medida de mitigación"],
            ["Sismos", "Sí", "Alto", "Sí", "Diseño sismorresistente E.030, muro de contención"],
            ["Lluvias intensas", "Sí", "Medio", "Sí", "Drenaje pluvial y canaletas"],
            ["Deslizamientos", "Sí", "Medio", "No", "Muro de contención en talud posterior"],
            ["Heladas", "Sí", "Bajo", "Sí", "Aislamiento térmico de cubiertas"],
            ["Inundaciones", "No", "Bajo", "No", "-"],
            ["Huaicos", "No", "Bajo", "No", "-"]]


def doc05():
    e = [P("INFORME DE TERRENO, SANEAMIENTO FÍSICO LEGAL Y PELIGROS", "Title"),
         P("1. Descripción del terreno (J1)", "Heading3"),
         P("El terreno es el que ocupa actualmente el C.S. José Sabogal, en el jr. Cajamarca s/n, localidad de Venecia. Es de "
           "forma trapezoidal, con pendiente suave (4 %) hacia la calle principal y un talud de 3 m en el lindero posterior."),
         P("2. Saneamiento físico legal (J2)", "Heading3"),
         P("El terreno tiene libre disponibilidad. Está inscrito en la Partida Registral N° 11028745 del Registro de Predios de "
           "la Zona Registral N° II – Sede Chiclayo, Oficina Registral Cajamarca, a favor del GOBIERNO REGIONAL DE CAJAMARCA, "
           "con un área inscrita de 3 412.50 m2 y un perímetro de 241.30 m."),
         P("3. Dimensiones y linderos (J3)", "Heading3"),
         tabla([["Lindero", "Colindante", "Metraje (m)"], ["Norte", "Jr. Cajamarca", "58.40"], ["Sur", "Propiedad de terceros", "62.10"],
                ["Este", "I.E. N° 82216", "57.30"], ["Oeste", "Pasaje Los Andes", "63.50"]], [3 * cm, 6 * cm, 3 * cm]),
         P("El levantamiento topográfico (junio 2026) arroja un área de 3 398.20 m2, concordante con la partida."),
         P("4. Servicios básicos (J4)", "Heading3"),
         P("Agua potable de la JASS Venecia (conexión de 1/2\"), desagüe a red pública, energía eléctrica de Hidrandina "
           "(suministro trifásico 220 V), internet satelital. Se propone tanque elevado y cisterna de 25 m3."),
         P("5. Zonificación, accesibilidad y otras variables (J5, J7)", "Heading3"),
         P("Zonificación compatible para salud según el Certificado de Parámetros Urbanísticos N° 014-2026-MDJS: Sí. El terreno "
           "prevé áreas de amortiguamiento: Sí (retiro de 5 m). No se evidencian restos arqueológicos (CIRA no requerido). "
           "Capacidad portante del suelo: 1.15 kg/cm2 (estudio de mecánica de suelos, julio 2026)."),
         P("6. Peligros del terreno (J6)", "Heading3"),
         tabla(PELIGROS, [3.2 * cm, 1.8 * cm, 1.6 * cm, 2.4 * cm, 7.6 * cm], fuente=7)]
    pdf("05_Terreno_Saneamiento_y_Peligros.pdf", e)
    im = imagen_tabla(PELIGROS, [150, 80, 70, 110, 380], "6. Peligros del terreno (J6)", escala=2)
    im = im.rotate(2.5, expand=True, fillcolor=(205, 200, 190)).filter(ImageFilter.GaussianBlur(1.1))
    fondo = Image.new("RGB", (im.width + 120, im.height + 160), (196, 188, 172))
    fondo.paste(im, (60, 80))
    fondo.convert("RGB").save(SALIDA / "06_Foto_tabla_peligros.jpg", quality=72)


# ------------------------------------------------------------------ 07 planteamiento técnico (Word)

def doc07():
    d = Document()
    d.styles["Normal"].font.size = Pt(9.5)
    d.add_paragraph(AVISO)
    d.add_heading("PLANTEAMIENTO TÉCNICO, COSTOS Y CRONOGRAMA – FTE C.S. JOSÉ SABOGAL", 1)

    def t(filas):
        tb = d.add_table(rows=0, cols=len(filas[0]))
        tb.style = "Table Grid"
        for f in filas:
            cs = tb.add_row().cells
            for c, v in zip(cs, f):
                c.text = str(v)
        return tb

    d.add_heading("1. Programa médico funcional (ambientes con proyecto)", 2)
    t([["Ambiente", "Cantidad"]] + [[a, n] for a, n in PMF])
    d.add_paragraph("Sistema constructivo: CONVENCIONAL (concreto armado y albañilería confinada, cobertura de losa aligerada con "
                    "teja andina).")
    d.add_heading("2. Metas físicas", 2)
    t([["Acción", "Unidad", "Cantidad", "Dimensión"],
       ["Construcción de consultorios de consulta externa", "Consultorio", 17, "1 245 m2"],
       ["Construcción de ambientes de urgencias y emergencias", "Ambiente", 3, "186 m2"],
       ["Construcción de ambientes de patología clínica", "Ambiente", 3, "92 m2"],
       ["Obras exteriores", "m2", 1650, ""], ["Plan de contingencia", "m2", 320, ""],
       ["Adquisición de equipos biomédicos", "Equipo", 186, ""], ["Adquisición de mobiliario clínico y administrativo", "Mobiliario", 412, ""],
       ["Plan de mantenimiento", "Documento", 1, ""], ["Campañas de difusión", "Informe", 4, ""]])
    d.add_heading("3. Costos de inversión", 2)
    filas = [["Componente / acción", "Precio de mercado (S/)", "Precio social (S/)"]]
    filas += [[n, miles(c), miles(c * FACTOR_SOCIAL)] for n, c in COSTOS]
    filas += [[n, miles(c), miles(c * FACTOR_SOCIAL)] for n, c in EQUIPOS]
    filas += [[n, miles(c), miles(c * FACTOR_SOCIAL)] for n, c in INTANGIBLES]
    filas += [["Expediente técnico", miles(EXPEDIENTE), miles(EXPEDIENTE * FACTOR_SOCIAL)],
              ["Expediente técnico del plan de contingencia", miles(EXP_CONT), miles(EXP_CONT * FACTOR_SOCIAL)],
              ["Supervisión", miles(SUPERVISION), miles(SUPERVISION * FACTOR_SOCIAL)],
              ["Supervisión del plan de contingencia", miles(SUP_CONT), miles(SUP_CONT * FACTOR_SOCIAL)],
              ["Liquidación", miles(LIQUIDACION), miles(LIQUIDACION * FACTOR_SOCIAL)],
              ["TOTAL", miles(TOTAL), miles(TOTAL * FACTOR_SOCIAL)]]
    t(filas)
    d.add_paragraph(f"Subtotal infraestructura (sin plan de contingencia): S/ {miles(INFRA)}. Factor de corrección social: {FACTOR_SOCIAL}.")
    d.add_heading("4. Plazos y cronograma", 2)
    t([["Etapa", "Meses"]] + [[k, v] for k, v in MESES.items()] + [["Fase de funcionamiento", 120]])
    d.add_paragraph(f"Expediente técnico: inicio {INICIO_ET}, término 30/07/2027. Ejecución física: inicio {INICIO_OBRA}, término "
                    "30/09/2028. Supervisión: 01/10/2027 a 30/09/2028. Liquidación: 01/10/2028 a 30/11/2028.")
    d.add_paragraph(f"Cronograma de inversión: fecha prevista de inicio de ejecución {INICIO_OBRA}; tipo de periodo: meses; "
                    "número de periodos: 12. La infraestructura se ejecuta en 12 meses con avance de 6 % los meses 1-2, 9 % los "
                    "meses 3-10 y 8 % los meses 11-12; el equipamiento y el mobiliario se adquieren en los meses 10 a 12.")
    d.add_heading("5. Costos de operación y mantenimiento incrementales (S/ por año)", 2)
    t([["Rubro", "Año 1", "Años 2 a 10"]] + [[k, miles(v), miles(v)] for k, v in OM.items()] +
      [["Mantenimiento de infraestructura", miles(MANT["Infraestructura"]), miles(MANT["Infraestructura"])],
       ["Mantenimiento de equipamiento", miles(MANT["Equipamiento"]), miles(MANT["Equipamiento"])]])
    d.add_heading("6. Impactos ambientales", 2)
    t([["Impacto", "Fase", "Tipo", "Medidas de mitigación"],
       ["Deterioro del suelo", "Ejecución", "Negativo", "Sí"], ["Contaminación del aire por polvo y gases", "Ejecución", "Negativo", "Sí"],
       ["Molestias por ruido", "Ejecución", "Negativo", "Sí"], ["Generación de nuevos puestos de trabajo", "Ejecución", "Positivo", "No"],
       ["Generación de residuos sólidos", "Operación y mantenimiento", "Negativo", "Sí"],
       ["Generación de residuos líquidos", "Operación y mantenimiento", "Negativo", "Sí"]])
    d.add_heading("7. Alternativa 2", 2)
    d.add_paragraph("Sistema constructivo NO CONVENCIONAL (estructura metálica con paneles termoacústicos). Mismas metas físicas. "
                    "Costo de inversión total a precios de mercado: S/ 15 284 600; costo de O&M anual: S/ 418 700. Cronograma: "
                    "inicio 01/10/2027, 10 periodos mensuales.")
    d.save(SALIDA / "07_Planteamiento_Tecnico_Costos_Cronograma.docx")


def leeme():
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: {PROYECTO}
Plantilla: FTE Salud (fte-salud). Códigos reales para las fórmulas: RENIPRESS {ES['renipress']} (ES), vinculados
{', '.join(v[0] for v in VINCULADOS)}; zona sanitaria {ZONA['renipress']} (UBIGEO {ZONA['ubigeo']}); sector {ES['ubigeo']}.

Qué debería llenar:
  Sección A: todo el ES / no se duplica / es PE 12 h: Sí / partida a nombre del GORE / cumple disposiciones terreno en uso /
             terreno destinado a salud
  B-F: I5 MEJORAMIENTO Y AMPLIACIÓN; C69 = 00004500; D1-D3 (GOBIERNOS REGIONALES); E1.1.1 localidades y coordenadas,
       SIERRA / RURAL; E1.1.2 tasa {TASA * 100:.2f} %; E1.1.3.2 producción 2021-2025 (02); E1.1.3.3 y E1.1.3.4 (04);
       E1.2 problema; E1.3 objetivo, indicador "Población atendida" 8 640 -> 11 350, acciones A y B; E2.1 meses;
       E2.4.1 ambientes (07); E2.4.4.2 costos (07); E2.4.4.3 inicio {INICIO_OBRA}, meses, 12; E2.4.4.5 O&M; E3; F1 viable.
  Sección G: RIS Estructurada; zona {ZONA['ubigeo']}; sector {ES['ubigeo']}; G1.2 RENIPRESS 00004500 y su población por
       edades (02); G1.3 los 5 vinculados con su población; G2.1 referencias (03); G2.3 cartera; G2.4; G2.5 morbilidad
       (SOLO en la imagen del 03); G3 atenciones de medicina general.
  Sección H: ambientes y grado de seguridad (04).  Sección I: PMF (07).  Sección J: terreno y peligros (05/06).
  Alt 2: sistema no convencional, costo S/ 15 284 600.

Conflictos a propósito:
  1. Población del área de influencia: {miles(POB_TOTAL)} (suma del Excel 02 y resumen 01) vs {miles(POB_OFICIO)} (oficio 03).
  2. Costo de infraestructura: S/ {miles(INFRA)} (detalle 07) vs S/ {miles(INFRA_RESUMEN)} (resumen 01).
  3. Inicio de la obra: {INICIO_OBRA} (07) vs "{INICIO_OBRA_RESUMEN}" (01).
Costo total de inversión: {soles(TOTAL)}.
""", encoding="utf-8")


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    doc01(); doc02(); doc03(); doc04(); doc05(); doc07(); leeme()
    print("listo:", SALIDA, sorted(p.name for p in SALIDA.iterdir()))
