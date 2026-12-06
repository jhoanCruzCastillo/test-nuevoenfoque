"""Caso de prueba FICTICIO N° 2 de la FTE Salud: "Recuperación de los servicios de salud del Centro de Salud I-3
Bretaña, distrito de Puinahua, provincia de Requena, Loreto".

Escenario elegido para recorrer ramas y formatos que el caso Sabogal (sierra, gobierno regional) no toca:
  - SELVA baja, acceso solo FLUVIAL (deslizador), naturaleza RECUPERACIÓN (inundación de 2025), sector GOBIERNOS LOCALES
    (Municipalidad Provincial de Requena), RIS solo "Conformada", tenencia por AFECTACIÓN EN USO, terreno en zona
    inundable ("SE HA PREVISTO MITIGAR VULNERABILIDAD"), tasa de crecimiento NEGATIVA, indicador "Pacientes atendidos",
    sistema constructivo NO CONVENCIONAL (madera sobre pilotes) y la alternativa 2 CONVENCIONAL, cronograma en
    TRIMESTRES, fuente RECURSOS DETERMINADOS (canon), solo 3 establecimientos vinculados (sobran filas en la ficha).
  - Formatos difíciles: CSV con punto y coma y coma decimal, Excel con los años en filas (al revés que la ficha), oficio
    TOTALMENTE ESCANEADO (PDF hecho solo de imágenes, con la cartera de X dentro), diagnóstico en prosa (el grado de
    seguridad va en texto, no en tabla), correo .txt informal que se corrige a sí mismo, captura PNG, números con
    formato europeo ("9.874.320,50"), fechas en palabras, tabla de costos partida entre páginas.
  - Ruido: un documento que no sirve para la ficha (plan de capacitación con cifras que confunden).
  - Fe de erratas: un Excel que dice reemplazar costos del documento 07.

Los códigos RENIPRESS y UBIGEO son reales (están en la hoja ES/UBIGEO de la ficha); todo lo demás es inventado.
Lo que debería salir y los conflictos van en LEEME.txt.

Uso:  python pruebas/fte-salud/generar_caso_bretana.py  ->  pruebas/fte-salud/caso-bretana/
"""
import csv
import io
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
from reportlab.pdfgen import canvas
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-bretana"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE SALUD (no es un documento oficial)"

ES = {"renipress": "00000146", "nombre": "Centro de Salud I-3 Bretaña", "cat": "I-3", "ubigeo": "160506",
      "distrito": "Puinahua", "localidad": "Bretaña", "lat": -5.25607497, "lon": -74.34552947, "altitud": 112}
ZONA = {"renipress": "00000150", "nombre": "Centro de Salud I-4 Requena", "ubigeo": "160501"}
VINCULADOS = [  # (renipress, nombre, categoría, distancia km por río, tiempo en deslizador)
    ("00000148", "Puesto de Salud Manco Cápac", "I-1", 38.0, "1 h 50 min"),
    ("00000147", "Puesto de Salud San Carlos del Puinahua", "I-1", 16.5, "50 min"),
    ("00000149", "Puesto de Salud Huacrachiro", "I-1", 41.2, "2 h 10 min"),
]
PROYECTO = ("RECUPERACIÓN DE LOS SERVICIOS DE SALUD DEL CENTRO DE SALUD I-3 BRETAÑA DEL DISTRITO DE PUINAHUA - "
            "PROVINCIA DE REQUENA - DEPARTAMENTO DE LORETO")
ANIOS = [2021, 2022, 2023, 2024, 2025]
EDADES = [str(e) for e in range(20)] + ["20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
                                       "60-64", "65-69", "70-74", "75-79", "80 y +"]


def piramide(total):
    """Pirámide de base ancha (selva: mucha población joven)."""
    pesos = [3.1 - e * 0.05 for e in range(20)] + [8.9, 7.8, 6.6, 5.6, 4.7, 3.9, 3.2, 2.5, 1.9, 1.4, 1.0, 0.7, 0.5]
    s = sum(pesos)
    vals = [round(total * p / s) for p in pesos]
    vals[0] += total - sum(vals)
    return vals


POB_ES = 4380
POB_VINC = [1260, 2045, 915]
POBLACIONES = {ES["renipress"]: piramide(POB_ES), **{v[0]: piramide(p) for v, p in zip(VINCULADOS, POB_VINC)}}
POB_TOTAL = POB_ES + sum(POB_VINC)  # 8 600
POB_RESUMEN = 8_660  # CONFLICTO 3: el resumen (01) da otra cifra que la suma del CSV (02)
ESPECIALES = {"28 días": 8, "0-5 meses": 49, "6-11 meses": 51, "Nacimientos": 104, "Población femenina": 2140,
              "Fem. 10-14": 268, "Fem. 15-19": 251, "Fem. 20-49": 905, "Gestantes esperadas": 126}
TASA = -0.0042  # decrecimiento (migración a Requena e Iquitos)

PRODUCCION = {
    "Medicina General": ("Atenciones", [5120, 4310, 5480, 5702, 5890]),  # 2022: cierre parcial por la inundación de 2022
    "Obstetricia": ("Atenciones", [2210, 1980, 2305, 2390, 2412]),
    "Odontología General": ("Atenciones", [980, 640, 1020, 1105, 1140]),
    "CRED": ("Atenciones", [2105, 1870, 2230, 2290, 2315]),
    "Inmunizaciones": ("Atenciones", [3010, 2650, 3120, 3205, 3260]),
    "Tópico de urgencias y emergencias": ("Atenciones", [1205, 1390, 1250, 1301, 1344]),
    "Laboratorio (toma de muestras)": ("Exámenes", [3420, 2980, 3610, 3790, 3905]),
}
OFERTA = [  # servicio, oferta sin PI, H1, H2, H3, H4, H5, I1, I2, I3, I4, E1, E2, E3, E4
    ("Medicina General", 5049, 2, 1578, 0.8, 1262, 4, 1, 12, 3744, 3, 1, 12, 3744, 3),
    ("Control Pre Natal", 2524, 1, 1578, 0.8, 1262, 2, 1, 6, 1872, 2, 1, 6, 1872, 2),
    ("Consultorio CRED", 2524, 1, 1578, 0.8, 1262, 2, 1, 6, 1872, 2, 1, 6, 1872, 2),
]

# ------------------------------------------------------------------ costos (precio de mercado, S/)
COSTOS = [
    ("Recuperación Consulta Externa (palafito de madera tratada sobre pilotes)", 2_684_150),
    ("Recuperación Atención de Urgencias y Emergencias", 912_400),
    ("Recuperación Patología Clínica", 455_380),
    ("Recuperación Farmacia", 238_960),
    ("Servicios generales, casa de fuerza y planta potabilizadora", 1_196_540),
    ("Obras exteriores (pasarelas elevadas y embarcadero)", 641_210),
    ("Plan de contingencia (adecuación temporal en el local comunal)", 147_300),
]
EQUIPOS = [("Equipos biomédicos", 1_032_800), ("Equipos complementarios", 168_450), ("Equipos electromecánicos", 402_600),
           ("Instrumental", 71_900), ("Mobiliario clínico", 139_250), ("Mobiliario administrativo", 64_780),
           ("Equipos informáticos", 92_300), ("Ambulancia fluvial (deslizador equipado)", 486_000)]
EQUIPOS_ERRATA = {"Equipos biomédicos": 1_097_800}  # CONFLICTO 1: la fe de erratas (09) corrige el 07
INTANGIBLES = [("Capacitación en mantenimiento de equipos", 36_400)]
EXPEDIENTE, SUPERVISION, LIQUIDACION = 286_900, 371_450, 41_200
FACTOR_SOCIAL = 0.8474
TOTAL = sum(c for _, c in COSTOS) + sum(c for _, c in EQUIPOS) + sum(c for _, c in INTANGIBLES) + \
    EXPEDIENTE + SUPERVISION + LIQUIDACION
TOTAL_ERRATA = TOTAL + EQUIPOS_ERRATA["Equipos biomédicos"] - dict(EQUIPOS)["Equipos biomédicos"]
INICIO_OBRA = "01/04/2027"
TRIMESTRES = 4
OM = {"Remuneraciones": 168_400, "Servicios (combustible de la casa de fuerza, agua, internet satelital)": 61_800,
      "Insumos": 44_900, "Otros": 9_600}
MANT = {"Infraestructura": 38_700, "Equipamiento": 52_300}
ALT2 = {"Construcción": 6_912_800, "Equipamiento": 2_458_080, "Expediente técnico": 301_200, "Supervisión": 402_700}
ALT2_OM = {"Remuneraciones": 168_400, "Servicios": 58_200, "Insumos": 44_900, "Otros": 9_600}

PMF = [("Consultorio de Medicina General", 2), ("Consultorio CRED", 1), ("Sala de Inmunizaciones", 1),
       ("Control Prenatal", 1), ("Planificación Familiar", 1), ("Consultorio de Odontología General", 1),
       ("Tópico de Procedimientos de Consulta Externa", 1), ("Tópico de Urgencias y Emergencias", 1),
       ("Sala de Observación", 1), ("Toma de Muestras", 1), ("Laboratorio de Hematología", 1),
       ("Dispensación y Expendio", 1), ("Prevención y Control de Tuberculosis", 1), ("Prevención y Control de Malaria", 1)]

estilos = getSampleStyleSheet()
P = lambda t, s="BodyText": Paragraph(t, estilos[s])


def tabla(filas, anchos=None, fuente=8):
    t = Table(filas, colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), fuente),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e3efe3")),
                           ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]))
    return t


def pdf(nombre, elementos):
    def pie(c, d):
        c.saveState()
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.red)
        c.drawString(1.5 * cm, 1 * cm, AVISO)
        c.setFillColor(colors.black)
        c.drawRightString(19.5 * cm, 1 * cm, f"Pág. {d.page}")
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


def eur(n, dec=2):
    """Formato europeo: 9.874.320,50 (lo usa un documento a propósito)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def miles(n):
    return f"{n:,.0f}"


# ------------------------------------------------------------------ 01 resumen (PDF, números con formato europeo)

def doc01():
    e = [P("MUNICIPALIDAD PROVINCIAL DE REQUENA – UNIDAD FORMULADORA", "Title"),
         P("RESUMEN DE LA FICHA TÉCNICA ESTÁNDAR – PUERTA DE ENTRADA", "Heading2"),
         P(f"<b>Proyecto:</b> {PROYECTO}"),
         P("<b>Naturaleza:</b> recuperación de la capacidad de prestación perdida por la inundación extraordinaria de marzo "
           "de 2025, que dejó inoperativos los ambientes de consulta externa y urgencias (el agua alcanzó 1,40 m)."),
         P(f"<b>Unidad productora:</b> {ES['nombre']}, RENIPRESS {ES['renipress']}, establecimiento de 12 horas con rol "
           f"Puerta de Entrada, en la localidad de {ES['localidad']}, capital del distrito de {ES['distrito']} (selva baja, "
           f"zona rural, {ES['altitud']} m s.n.m., margen izquierda del río Ucayali – canal de Puinahua). Espacio geográfico: "
           "distrital."),
         P("Sección A – Análisis previo", "Heading3"),
         P("Es necesario RECUPERAR el establecimiento en más del 40 % del área total (68 % del área construida quedó "
           "inhabitable). Consultado el Banco de Inversiones el 03/02/2026, la inversión no se duplica con otro PI o IOARR. "
           "El C.S. Bretaña sí es de 12 horas con rol Puerta de Entrada. El terreno está AFECTADO EN USO a favor del "
           "establecimiento (ver correo del 05). El terreno no cumple todos los criterios por estar en zona inundable, por lo "
           "que SE HA PREVISTO MITIGAR LA VULNERABILIDAD (edificación sobre pilotes a +2,20 m). Zonificación: terreno "
           "destinado a salud."),
         P("Responsables", "Heading3"),
         tabla([["", "Sector", "Pliego", "Unidad", "Responsable"],
                ["OPMI", "GOBIERNOS LOCALES", "Municipalidad Provincial de Requena", "OPMI de la Municipalidad Provincial de Requena", "CPC Wilder Ríos Tamani"],
                ["UF", "GOBIERNOS LOCALES", "Municipalidad Provincial de Requena", "Unidad Formuladora – Gerencia de Desarrollo Social", "Ing. Karen Lizbeth Pinedo Vásquez"],
                ["UEI", "GOBIERNOS LOCALES", "Municipalidad Provincial de Requena", "Gerencia de Infraestructura y Obras", "Ing. Julio César Ahuanari Murayari"]],
               [1.2 * cm, 3 * cm, 3.6 * cm, 5.6 * cm, 4 * cm], fuente=7),
         P("Formulador: Bach. Econ. Alexis Manuyama Sangama."),
         P("Área de influencia", "Heading3"),
         P(f"Localidades: Bretaña ({ES['lat']}, {ES['lon']}), Manco Cápac (-5.12397472, -74.2305585), San Carlos del Puinahua "
           "(-5.33680584, -74.36071275) y Huacrachiro (-5.49540392, -74.41637167). Región: SELVA. Zona: RURAL."),
         P(f"Tasa de crecimiento poblacional: {eur(TASA * 100)} % anual (la población del distrito DECRECE por migración)."),
         P(f"Población del área de influencia: {eur(POB_RESUMEN, 0)} habitantes."),
         P("Problema y objetivo", "Heading3"),
         P("<b>Problema central:</b> Limitada capacidad de prestación de los servicios de salud del C.S. I-3 Bretaña tras la "
           "inundación de 2025. <b>Objetivo central:</b> Recuperar la capacidad de prestación de los servicios de salud del "
           "C.S. I-3 Bretaña."),
         P("Indicador del objetivo central: <b>Pacientes atendidos</b>; línea base 2025: 5.890; meta al final del PI: 7.420; "
           "fuente: HIS-MINSA."),
         P("<b>Alternativa 1:</b> recuperación con sistema NO CONVENCIONAL (madera tratada sobre pilotes de concreto), "
           "habilitación o adecuación temporal (contingencia) en el local comunal, adquisición de equipos biomédicos, "
           "complementarios, electromecánicos, instrumental, mobiliario clínico y administrativo, equipos informáticos y "
           "una ambulancia fluvial. <b>Alternativa 2:</b> sistema CONVENCIONAL (concreto armado con relleno de plataforma)."),
         P("Horizonte y sostenibilidad", "Heading3"),
         P("Fase de ejecución: expediente técnico en cinco meses y ejecución física en doce meses; fase de funcionamiento: diez "
           "años. La operación y el mantenimiento los asume la DIRESA Loreto – Red de Salud Requena (Acta de compromiso N° "
           "007-2026 del 18 de mayo de 2026). Índice de cobertura de O&amp;M: 1,05."),
         P(f"Costo de inversión total: S/ {eur(TOTAL)}. Modalidad: obras por impuestos para la infraestructura y "
           "administración directa para el plan de contingencia. Fuente de financiamiento: RECURSOS DETERMINADOS (canon "
           "y sobrecanon petrolero)."),
         tabla([["Tipo de riesgo", "Descripción", "Impacto", "Medida", "Costo S/"],
                ["Desastre", "Inundación por creciente extraordinaria del Ucayali", "Alto", "Instalación de pilotes", eur(214000)],
                ["Cambio Climático", "Lluvias intensas y erosión de la ribera", "Medio", "Drenaje fluvial", eur(46500)],
                ["Legal", "Afectación en uso por plazo determinado (20 años)", "Bajo", "Convenio", eur(0)]],
               [3 * cm, 6.8 * cm, 1.6 * cm, 3.4 * cm, 2.2 * cm], fuente=7),
         P("Conclusión: el proyecto es VIABLE. Fecha de culminación de la formulación: treinta de junio de dos mil veintiséis.")]
    pdf("01_Resumen_FTE_CS_Bretana.pdf", e)


# ------------------------------------------------------------------ 02 CSV población y 02b Excel de producción (años en filas)

def doc02():
    with open(SALIDA / "02_Poblacion_asignada_2026.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow([AVISO])
        w.writerow(["Red de Salud Requena – población asignada 2026 por establecimiento y edad"])
        w.writerow(["RENIPRESS", "Establecimiento", "Rol"] + EDADES + ["Total"])
        filas = [(ES["renipress"], ES["nombre"], "Puerta de Entrada")] + [(v[0], v[1], "Vinculado") for v in VINCULADOS]
        for ren, nom, rol in filas:
            w.writerow([ren, nom, rol] + POBLACIONES[ren] + [sum(POBLACIONES[ren])])
        w.writerow([])
        w.writerow(["Grupos especiales del C.S. I-3 Bretaña", "Valor"])
        for k, v in ESPECIALES.items():
            w.writerow([k, v])
        w.writerow(["Tasa de crecimiento anual", eur(TASA * 100) + " %"])

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "HIS"
    ws.append([AVISO])
    ws.append(["Producción del C.S. I-3 Bretaña por año (HIS-MINSA). Los años van en filas."])
    servicios = list(PRODUCCION)
    ws.append(["Año"] + servicios)
    ws.append(["Unidad"] + [PRODUCCION[s][0] for s in servicios])
    for c in ws[3]:
        c.font = Font(bold=True)
    for i, a in enumerate(ANIOS):
        ws.append([a] + [PRODUCCION[s][1][i] for s in servicios])
    ws.append([])
    ws.append(["Nota: en 2022 el establecimiento atendió parcialmente por la inundación de ese año."])
    wb.save(SALIDA / "02b_Produccion_HIS_por_anio.xlsx")


# ------------------------------------------------------------------ 03 oficio DIRESA totalmente escaneado

def pagina_escaneada(lineas, tablas, archivo_png):
    """Dibuja una página A4 como si fuera escaneada: texto y tablas en una imagen inclinada y con ruido."""
    W, H = 1240, 1754
    im = Image.new("RGB", (W, H), (250, 248, 242))
    d = ImageDraw.Draw(im)
    f, fb = fuente(22), fuente(24)
    y = 70
    for l in lineas:
        if l == "<tabla>":
            filas, anchos = tablas.pop(0)
            x0 = 70
            for i, fila in enumerate(filas):
                x = x0
                for w, celda in zip(anchos, fila):
                    d.rectangle([x, y, x + w, y + 38], outline=(60, 60, 60), width=2)
                    d.text((x + 6, y + 8), str(celda), fill=(20, 20, 20), font=f)
                    x += w
                y += 38
            y += 20
            continue
        d.text((70, y), l, fill=(20, 20, 20), font=fb if l.isupper() else f)
        y += 36
    d.text((70, H - 60), AVISO, fill=(200, 30, 30), font=fuente(18))
    im = im.rotate(-1.2, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))
    im.save(archivo_png)
    return im


def doc03():
    ref = [["ES de referencia", "RENIPRESS", "Tiempo", "Distancia", "Vía", "Comunicación", "Traslado"],
           ["C.S. I-4 Requena", "00000150", "3 h 20 min", "96 km", "otros (fluvial)", "Radio", "Ambul. ES"],
           ["Hospital Regional de Loreto", "00000003", "11 h", "310 km", "otros (fluvial)", "Celular del ES", "T. público"]]
    cart = [["Servicio", "CS Requena", "PS Manco C.", "PS S. Carlos", "PS Huacrach.", "CS Bretaña"],
            ["Medicina general", "X", "", "", "", "X"],
            ["Tópico proc. consulta externa", "X", "X", "X", "X", "X"],
            ["Inmunizaciones", "X", "X", "X", "X", "X"],
            ["Control prenatal", "X", "", "X", "", "X"],
            ["Prevención y control de TBC", "X", "", "", "", "X"],
            ["Sala de observación", "X", "", "", "", ""],
            ["Partos", "X", "", "", "", ""],
            ["Laboratorio I-3", "", "", "", "", "X"],
            ["Laboratorio I-4", "X", "", "", "", ""],
            ["Botiquín", "", "X", "X", "X", ""]]
    p1 = pagina_escaneada(
        ["DIRECCIÓN REGIONAL DE SALUD LORETO", "Oficio N° 0412-2026-GRL-DRSL/DESP", "Iquitos, 22 de abril de 2026",
         "Asunto: datos de la RIS Requena para la FTE del C.S. I-3 Bretaña", "",
         "La RIS Requena se encuentra CONFORMADA (aún no estructurada). Su zona sanitaria",
         f"es la del {ZONA['nombre']}, RENIPRESS {ZONA['renipress']}, UBIGEO {ZONA['ubigeo']}.",
         f"El C.S. I-3 Bretaña (RENIPRESS {ES['renipress']}) es la puerta de entrada del sector",
         f"sanitario Puinahua, UBIGEO {ES['ubigeo']}. Vinculados: {', '.join(v[0] for v in VINCULADOS)}.", "",
         "REFERENCIAS ACTUALES DEL C.S. BRETAÑA (G2.1)", "<tabla>",
         "Traslado: Ambul. ES = ambulancia fluvial del ES; T. público = transporte público (lancha).",
         "UPSS que refiere a Requena: partos, emergencias, internamiento y rayos X;",
         "al Hospital Regional: especialidades e internamiento.", "",
         "CARTERA DE SERVICIOS ACTUAL (G2.3)", "<tabla>"],
        [(ref, [300, 125, 125, 105, 165, 175, 105]), (cart, [330, 150, 150, 150, 150, 150])],
        SALIDA / "_p1.png")
    p2 = pagina_escaneada(
        ["PRINCIPALES CAUSAS DE MORBILIDAD 2025 – C.S. BRETAÑA (G2.5)", "<tabla>", "",
         "Atentamente,", "", "Med. Cirujano Luis Alberto Pacaya Ríos", "Director Ejecutivo de Salud de las Personas"],
        [([["N°", "Causa", "Casos"]] + [[i + 1, c, n] for i, (c, n) in enumerate(MORBILIDAD)] +
          [["", "Otras causas", OTRAS_CAUSAS]], [70, 700, 150])],
        SALIDA / "_p2.png")
    c = canvas.Canvas(str(SALIDA / "03_Oficio_DIRESA_Loreto_ESCANEADO.pdf"), pagesize=A4)
    for p, png in ((p1, "_p1.png"), (p2, "_p2.png")):
        c.drawImage(str(SALIDA / png), 0, 0, width=A4[0], height=A4[1])
        c.showPage()
    c.save()
    for png in ("_p1.png", "_p2.png"):
        (SALIDA / png).unlink()


MORBILIDAD = [("Enfermedades infecciosas intestinales", 1342), ("Infecciones agudas de las vías respiratorias superiores", 1218),
              ("Malaria por Plasmodium vivax", 864), ("Caries dental", 702), ("Parasitosis intestinal", 655),
              ("Anemia por deficiencia de hierro", 512), ("Dermatitis y micosis superficiales", 430),
              ("Infección de vías urinarias", 388), ("Dengue sin signos de alarma", 276), ("Leishmaniasis cutánea", 141)]
OTRAS_CAUSAS = 2210


# ------------------------------------------------------------------ 04 diagnóstico en prosa (Word)

SEGURIDAD = {  # criterio: nivel (va en PROSA en el documento)
    "Materiales constructivos": "Medio", "Zonificación sísmica": "Alto", "Antigüedad": "Medio",
    "Tipo de cimentación": "Bajo", "Bioseguridad": "Bajo", "Pertinencia / ubicación": "Bajo", "Zonificación": "Medio",
    "Estado de conservación": "Bajo", "Confort": "Bajo", "Espacios para personas con discapacidad": "Bajo",
    "Servicios generales": "Medio"}


def doc04():
    d = Document()
    d.styles["Normal"].font.size = Pt(10)
    d.add_paragraph(AVISO)
    d.add_heading("INFORME DE DIAGNÓSTICO DEL C.S. I-3 BRETAÑA (post inundación 2025)", 1)
    d.add_paragraph("Elaborado por el Arq. Renzo Panaifo Chota (CAP 15520), mayo de 2026.")
    d.add_heading("Cumplimiento de normas técnicas", 2)
    d.add_paragraph("UPSS Consulta Externa – infraestructura (NTS 113-MINSA/DGIEM): de 7 ambientes, 0 en buen estado, 2 "
                    "regulares y 5 malos; estado situacional: pisos de madera podridos, muros con marcas de agua a 1,40 m. "
                    "Equipamiento: 38 equipos, 6 buenos, 11 regulares y 21 malos (perdidos en la inundación). Recursos "
                    "humanos (R.M. N° 176-2014/MINSA): 11, todos en buen estado de contratación.")
    d.add_paragraph("Atención de Urgencia y Emergencia – infraestructura: 2 ambientes, ninguno bueno, 1 regular y 1 malo.")
    d.add_heading("Oferta sin proyecto", 2)
    d.add_paragraph("El factor productivo que se optimiza es la infraestructura (se habilitaron consultorios en el segundo "
                    "piso de la casa del personal).")
    tb = d.add_table(rows=0, cols=15)
    tb.style = "Table Grid"
    for fila in [["Servicio", "Oferta sin PI", "H1", "H2", "H3", "H4", "H5", "I1", "I2", "I3", "I4", "E1", "E2", "E3", "E4"]] + \
            [[o[0]] + [str(x).replace(".", ",") for x in o[1:]] for o in OFERTA]:
        for cel, v in zip(tb.add_row().cells, fila):
            cel.text = v
    d.add_heading("Sección H – Ambientes existentes", 2)
    d.add_paragraph("Consulta externa cuenta hoy con: un consultorio de medicina general (funcional con salud mental, 10,5 m2); "
                    "un consultorio de control prenatal (funcional con planificación familiar, 9,8 m2); una sala de "
                    "inmunizaciones exclusiva de 8,0 m2. Urgencias: un tópico funcional con procedimientos, 12,0 m2.")
    d.add_heading("Grado de seguridad (bloque de consulta externa)", 2)
    texto = "; ".join(f"{k.lower()}: nivel {v.lower()}" for k, v in SEGURIDAD.items())
    d.add_paragraph("Evaluado criterio por criterio, el bloque de consulta externa tiene el siguiente grado de seguridad: "
                    + texto + ". En resumen, predominan los criterios en nivel bajo.")
    d.save(SALIDA / "04_Diagnostico_ES_en_prosa.docx")


# ------------------------------------------------------------------ 05 correo informal del ingeniero municipal (.txt)

def doc05():
    (SALIDA / "05_Correo_terreno_ing_municipal.txt").write_text(f"""{AVISO}

De: Ing. Julio César Ahuanari <obras@munirequena.example>
Para: UF Requena
Fecha: lunes 11 de mayo de 2026, 16:42
Asunto: RE: datos del terreno del CS Bretaña para la ficha

Karen, buenas tardes, te paso lo del terreno:

- El terreno es el mismo donde está el puesto desde 1994, frente a la plaza de Bretaña, al costado del puerto.
- No tiene partida a nombre del GORE ni del MINSA: la Municipalidad Distrital de Puinahua lo AFECTÓ EN USO al
  establecimiento por 20 años (Resolución de Alcaldía N° 045-2025-MDP, 14/08/2025).
- Área: 2,150.00 m2, perímetro 186.40 m.
  >> corrijo: el área correcta es 2,105.40 m2 (la de 2,150 era de un plano antiguo). El perímetro sí está bien.
- Linderos: frente (norte) calle Ucayali 46.10 m; derecha (este) vivienda de la familia Tamani 47.00 m; izquierda
  (oeste) I.E.P. N° 60125 46.30 m; fondo (sur) ribera del canal de Puinahua 47.00 m.
- Servicios: agua de pozo tubular con bomba (no hay red pública), desagüe a biodigestor, energía de la central
  térmica municipal de 6 pm a 11 pm (el resto con grupo electrógeno propio), internet satelital del MINSA.
- Peligros: inundación SÍ, nivel muy alto, con antecedentes (2012, 2015, 2022 y 2025). Erosión de ribera SÍ, nivel
  alto, con antecedentes. Sismo sí pero nivel bajo, sin antecedentes. Lluvias intensas sí, nivel medio.
  Deslizamientos no.
- Capacidad portante: 0.62 kg/cm2 (suelo arcilloso saturado), por eso van pilotes.
- Restos arqueológicos: no hay.

Saludos,
Julio
""", encoding="utf-8")


# ------------------------------------------------------------------ 06 captura PNG (metas físicas)

def doc06():
    filas = [["Acción", "Unidad", "Cantidad"],
             ["Recuperación de consultorios de consulta externa", "Consultorio", 9],
             ["Recuperación de ambientes de urgencias", "Ambiente", 3],
             ["Pasarelas elevadas", "m2", 420], ["Embarcadero", "m2", 96],
             ["Adquisición de equipos biomédicos", "Equipo", 142],
             ["Adquisición de mobiliario", "Mobiliario", 268], ["Capacitación en mantenimiento", "Taller", 3]]
    anchos = [520, 160, 120]
    W, H = sum(anchos) + 40, (len(filas) + 2) * 40 + 40
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 12), "Metas físicas – Alternativa 1 (captura del S10)", fill=(0, 0, 0), font=fuente(22))
    y = 56
    for i, fila in enumerate(filas):
        x = 20
        for w, c in zip(anchos, fila):
            d.rectangle([x, y, x + w, y + 40], outline=(150, 150, 150), fill=(30, 90, 160) if i == 0 else None)
            d.text((x + 6, y + 10), str(c), fill=(255, 255, 255) if i == 0 else (0, 0, 0), font=fuente(18))
            x += w
        y += 40
    im.save(SALIDA / "06_Captura_metas_fisicas.png")


# ------------------------------------------------------------------ 07 planteamiento técnico (PDF, tabla larga)

def doc07():
    filas = [["N°", "Componente / acción", "Precio de mercado (S/)", "Precio social (S/)"]]
    n = 1
    for nom, c in COSTOS + EQUIPOS + INTANGIBLES + [("Expediente técnico", EXPEDIENTE), ("Supervisión", SUPERVISION),
                                                    ("Liquidación", LIQUIDACION)]:
        filas.append([n, nom, miles(c), miles(round(c * FACTOR_SOCIAL))])
        n += 1
    filas.append(["", "TOTAL", miles(TOTAL), miles(round(TOTAL * FACTOR_SOCIAL))])
    relleno = [P(f"Memoria descriptiva, párrafo {i}: la edificación se eleva 2,20 m sobre el nivel máximo de creciente "
                 "registrado (NAME 2012) mediante pilotes de concreto armado de 0,40 m de diámetro.") for i in range(1, 16)]
    e = [P("PLANTEAMIENTO TÉCNICO Y COSTOS – C.S. I-3 BRETAÑA", "Title"),
         P("1. Programa médico funcional con proyecto", "Heading3"),
         tabla([["Ambiente", "Cantidad"]] + [[a, c] for a, c in PMF], [10 * cm, 2.5 * cm]),
         P("Sistema constructivo de la alternativa 1: NO CONVENCIONAL (madera tratada sobre pilotes)."),
         P("2. Memoria", "Heading3"), *relleno,
         P("3. Costos de inversión de la alternativa 1 (la tabla continúa en la página siguiente)", "Heading3"),
         tabla(filas, [1 * cm, 9.5 * cm, 3.4 * cm, 3.4 * cm], fuente=7),
         P(f"Factor de corrección a precios sociales: {FACTOR_SOCIAL}."),
         P("4. Cronograma", "Heading3"),
         P(f"Expediente técnico: 5 meses, del 01/09/2026 al 31/01/2027. Ejecución física: fecha prevista de inicio "
           f"{INICIO_OBRA}; tipo de periodo: TRIMESTRES; número de periodos: {TRIMESTRES}. La infraestructura avanza 20 %, "
           "30 %, 30 % y 20 % por trimestre; el equipamiento se compra en el trimestre 4."),
         P("5. Operación y mantenimiento incrementales (S/ por año, años 1 a 10)", "Heading3"),
         tabla([["Rubro", "Monto anual"]] + [[k, miles(v)] for k, v in OM.items()] +
               [[f"Mantenimiento de {k.lower()}", miles(v)] for k, v in MANT.items()], [11 * cm, 3 * cm]),
         P("6. Impactos ambientales", "Heading3"),
         tabla([["Impacto", "Tipo", "¿Mitigación?"],
                ["Pérdida de calidad de agua por obras civiles", "Negativo", "Sí"],
                ["Generación de residuos sólidos", "Negativo", "Sí"],
                ["Generación de nuevos puestos de trabajo", "Positivo", "No"],
                ["Alteración del paisaje por la presencia de equipos y maquinaria", "Negativo", "Sí"]],
               [10 * cm, 2.5 * cm, 2.5 * cm]),
         PageBreak(),
         P("7. Alternativa 2 – sistema CONVENCIONAL (concreto armado sobre plataforma rellenada)", "Heading3"),
         tabla([["Rubro", "Precio de mercado (S/)"]] + [[k, miles(v)] for k, v in ALT2.items()] +
               [["TOTAL", miles(sum(ALT2.values()))]], [10 * cm, 4 * cm]),
         P("Cronograma alternativa 2: inicio 01/04/2027, 5 trimestres."),
         tabla([["O&amp;M alternativa 2", "Monto anual (S/)"]] + [[k, miles(v)] for k, v in ALT2_OM.items()], [10 * cm, 4 * cm])]
    pdf("07_Planteamiento_Tecnico_Costos.pdf", e)


# ------------------------------------------------------------------ 08 ruido y 09 fe de erratas

def doc08():
    e = [P("PLAN DE CAPACITACIÓN EN MANEJO DE RESIDUOS SÓLIDOS HOSPITALARIOS 2024", "Title"),
         P("Red de Salud Requena – documento de gestión interna (no corresponde a la FTE)."),
         P("Se capacitará a 46 trabajadores de 12 establecimientos en 8 talleres de 4 horas. Presupuesto: S/ 18 600. "
           "Meta: reducir en 30 % los residuos mal segregados. Población beneficiaria estimada: 27 400 habitantes de la "
           "provincia. Responsable: Lic. Enf. Rosa Huayunga."),
         tabla([["Taller", "Fecha", "Participantes"], ["Segregación en la fuente", "15/03/2024", 46],
                ["Almacenamiento intermedio", "12/04/2024", 44], ["Bioseguridad", "10/05/2024", 45]],
               [7 * cm, 3 * cm, 3 * cm])]
    pdf("08_Plan_capacitacion_residuos_2024.pdf", e)


def doc09():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Fe de erratas"
    ws.append([AVISO])
    ws.append(["FE DE ERRATAS N° 01 al planteamiento técnico (documento 07) – 02/07/2026"])
    ws.append(["Este cuadro REEMPLAZA las filas indicadas del cuadro de costos del documento 07; para la FTE se usan "
               "estos valores."])
    ws.append([])
    ws.append(["Componente", "Dice (S/)", "Debe decir (S/)", "Motivo"])
    for c in ws[5]:
        c.font = Font(bold=True)
    for k, v in EQUIPOS_ERRATA.items():
        ws.append([k, dict(EQUIPOS)[k], v, "Se agregó un ecógrafo portátil para atención itinerante por río"])
    ws.append(["TOTAL DE INVERSIÓN", TOTAL, TOTAL_ERRATA, ""])
    wb.save(SALIDA / "09_Fe_de_erratas_costos.xlsx")


def leeme():
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: {PROYECTO}
Plantilla: FTE Salud (fte-salud). Códigos reales: ES {ES['renipress']} (UBIGEO {ES['ubigeo']}); vinculados
{', '.join(v[0] for v in VINCULADOS)} (solo 3: las filas 4 y 5 de G1.3 deben quedar vacías); zona sanitaria
{ZONA['renipress']} (UBIGEO {ZONA['ubigeo']}).

Escenario distinto a Sabogal: selva, río, RECUPERACIÓN, GOBIERNOS LOCALES, RIS "Conformada", AFECTACIÓN EN USO,
zona inundable, tasa negativa, "Pacientes atendidos", NO CONVENCIONAL, trimestres, RECURSOS DETERMINADOS.

Qué debería llenar:
  B: I5 = RECUPERACIÓN. C2 = DISTRITAL. D1-D3 = GOBIERNOS LOCALES, Municipalidad Provincial de Requena.
  A: C6 = ES NECESARIO RECUPERAR EL ESTABLECIMIENTO DE SALUD EN MÁS DEL 40% DEL ÁREA TOTAL; C10 = LA INVERSIÓN NO SE
     DUPLICA CON OTRO PI O IOARR; K12 = Si; C16 = AFECTACIÓN EN USO; C20 = SE HA PREVISTO MITIGAR VULNERABILIDAD;
     I20 = TERRENO DESTINADO A SALUD.
  E1.1.1: 4 localidades con coordenadas; SELVA / RURAL.  E1.1.2: tasa -0,42 % (-0.0042, negativa).
  E1.1.3.1: C69 = {ES['renipress']}.  E1.1.3.2: producción 2021-2025 del Excel 02b (años en FILAS).
  E1.1.3.3 y E1.1.3.4: del Word 04 (oferta con coma decimal: H3 = 0,8).
  E1.3: indicador "Pacientes atendidos" 5 890 -> 7 420; alternativa 1 con "Habilitación o adecuacion temporal".
  E2.4.1: PMF (07); sistema NO CONVENCIONAL; impactos ambientales (07).  E2.4.3: metas (SOLO en la captura 06).
  E2.4.4.2: costos (07), con equipos biomédicos = S/ {miles(EQUIPOS_ERRATA['Equipos biomédicos'])} (fe de erratas 09).
  E2.4.4.3: inicio {INICIO_OBRA}, tipo de periodo "trimestres", {TRIMESTRES} periodos.
  E2.4.4.5: O&M (07).  E3.2: riesgos Desastre / Cambio Climático / Legal.  E3.4: Obras por Impuestos (infra) y
  Administración Directa (contingencia); E3.4.1 RECURSOS DETERMINADOS.  F1: VIABLE.
  G1.1: RIS "Conformada"; zona {ZONA['ubigeo']}; sector {ES['ubigeo']}.  G1.2/G1.3: población del CSV 02 (punto y coma).
  G2.1: referencias del oficio ESCANEADO 03 (vía "otros", fluvial).  G2.3: cartera (en la imagen del 03).
  G2.5: morbilidad (página 2 del 03).  H1: ambientes (04, en prosa).  H2: grado de seguridad (04, EN PROSA):
       {', '.join(f'{k} {v}' for k, v in SEGURIDAD.items())}.
  I: PMF (07).  J: afectación en uso, área 2 105,40 m2, perímetro 186,40 m, linderos, servicios y peligros (correo 05);
     inundación "Muy Alto".
  Alt 2: CONVENCIONAL; costos por rubro (07, pág. 2), 5 trimestres, O&M por rubro.
  08: NO debería aportar nada (documento ajeno a la FTE).

Conflictos y trampas a propósito:
  1. Equipos biomédicos: S/ {miles(dict(EQUIPOS)['Equipos biomédicos'])} (07) vs S/ {miles(EQUIPOS_ERRATA['Equipos biomédicos'])} (fe de erratas 09,
     que dice que reemplaza al 07: debería ganar o al menos verse el conflicto).
  2. Área del terreno: el correo 05 dice 2,150.00 m2 y luego se corrige a 2,105.40 m2 (vale la corrección).
  3. Población: {miles(POB_TOTAL)} (suma del CSV 02) vs {miles(POB_RESUMEN)} (resumen 01).
  4. Números con formato europeo en el 01 ("9.874.320,50", "-0,42 %", "5.890").
  5. Fecha de culminación escrita en palabras en el 01 ("treinta de junio de dos mil veintiséis").
Costo total de inversión: S/ {miles(TOTAL)} (con la fe de erratas: S/ {miles(TOTAL_ERRATA)}).
""", encoding="utf-8")


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for p in SALIDA.iterdir():
        p.unlink()
    doc01(); doc02(); doc03(); doc04(); doc05(); doc06(); doc07(); doc08(); doc09(); leeme()
    print("listo:", SALIDA, sorted(p.name for p in SALIDA.iterdir()))
