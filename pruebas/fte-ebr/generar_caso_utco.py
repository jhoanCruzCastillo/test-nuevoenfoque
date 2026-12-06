"""Quinto caso de prueba FICTICIO de la FTE EBR: I.E. N° 82987, caserío La Chilca, distrito de Utco, Celendín, Cajamarca.

Distinto de Tinta, Quinua, Soritor y Catacaos, para recorrer otras ramas de la ficha:
  - solo PRIMARIA (1° a 6°); AMPLIACIÓN Y MEJORAMIENTO: brecha de COBERTURA y de CALIDAD;
  - GOBIERNO REGIONAL (Gobierno Regional de Cajamarca): OPMI, UF y UEI regionales;
  - expediente técnico Y obra POR CONTRATA; FTE elaborada por una CONSULTORA (21.3 lleno);
    fuente: RECURSOS ORDINARIOS; gastos generales 12 % y utilidad 8 %;
  - sierra (2,890 msnm): heladas, lluvias intensas y deslizamientos (el talud afectó al local); no El Niño;
  - predio INSCRITO a favor del MINEDU (saneado);
  - profesionales con DNI que empieza en cero.

Prueba los PDF CON IMÁGENES y el PDF ESCANEADO:
  - 01: logo y croquis (decorativos);
  - 03: matrícula histórica como captura de ESCALE (también en el Excel 02);
  - 05: la tabla de SERVICIOS BÁSICOS y la de ACTIVOS EXISTENTES solo como imágenes escaneadas, y una foto;
  - 07: PDF MIXTO: oficio de la UGEL con texto + partida registral escaneada (número, oficina y área solo ahí);
  - 10: PDF TOTALMENTE ESCANEADO: acta de compromiso de operación y mantenimiento (número del acta solo ahí);
  - 06: foto de celular (JPG) de la página de peligros del 04.
Trae conflictos a propósito (población afectada, fecha de inicio, área del terreno), anotados en LEEME.txt.

El código de local 104333 es real (Padron_web: I.E. 82987, Primaria, Utco, Celendín, Cajamarca, código modular 0518001)
para que las fórmulas de la ficha completen ubigeo, I.E. y códigos modulares; lo demás es inventado.
Uso:  python pruebas/fte-ebr/generar_caso_utco.py  ->  pruebas/fte-ebr/caso-utco/
"""
import io
import math
import random
from pathlib import Path

import fitz  # PyMuPDF
import openpyxl
from docx import Document
from docx.shared import Pt
from openpyxl.styles import Font
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-utco"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
IE = "I.E. N° 82987"
PIE = "I.E. N° 82987 - caserío La Chilca, Utco, Celendín, Cajamarca"
PROYECTO = ("AMPLIACIÓN Y MEJORAMIENTO DEL SERVICIO DE EDUCACIÓN PRIMARIA DE LA I.E. N° 82987 DEL CASERÍO LA CHILCA, "
            "DISTRITO DE UTCO, PROVINCIA DE CELENDÍN, DEPARTAMENTO DE CAJAMARCA")
random.seed(104333)

# ---------------------------------------------------------------- demanda y tamaño
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
GRADOS = ["1er Grado", "2do Grado", "3er Grado", "4to Grado", "5to Grado", "6to Grado"]
MATRICULA = {
    "1er Grado": [33, 35, 36, 38, 40],
    "2do Grado": [31, 33, 35, 35, 37],
    "3er Grado": [27, 28, 27, 29, 28],
    "4to Grado": [26, 27, 28, 27, 29],
    "5to Grado": [25, 26, 27, 28, 29],
    "6to Grado": [24, 25, 26, 28, 29],
}
NOMINA_MARZO_2025 = 187  # nómina de inicio de año (doc 01): conflicto a propósito con el SIAGIE de octubre (192)
TASA = 0.005
MAX_AULA = 30
HORIZONTE = 10
AULAS_EXIST = 6  # 3 de adobe (1978) + 3 de concreto (2012)
AULAS_OPT = 3  # las de concreto: 4°, 5° y 6°
OFERTA_OPT = {"1er Grado": 0, "2do Grado": 0, "3er Grado": 0, "4to Grado": 1, "5to Grado": 1, "6to Grado": 1}


def total(i):
    return sum(v[i] for v in MATRICULA.values())


MAT_2025 = total(-1)
PROY = {g: [round(MATRICULA[g][-1] * (1 + TASA) ** t) for t in range(HORIZONTE + 1)] for g in GRADOS}
SECC = {g: max(1, math.ceil(max(PROY[g]) / MAX_AULA)) for g in GRADOS}
NUEVAS = sum(SECC.values()) - AULAS_OPT  # 3 de reposición + 2 de ampliación
BENEF = MAT_2025
POB_6_11 = 241  # niños de 6 a 11 años en el área de influencia (2025)

# ---------------------------------------------------------------- programa arquitectónico (Anexo 2)
EDIFICACIONES = [  # (N°, nombre, pisos, niveles)
    (1, "Pabellón 1 - Aulas de primaria", 1, "P"),
    (2, "Pabellón 2 - Dirección, AIP, cocina y servicios", 1, "P"),
]
CU_DIRECTO = {  # S/ por m2, costo directo, precios de Celendín (sierra)
    "Aula de Educación Primaria": 2310,
    "Aula de Innovación Pedagógica": 2480,
    "Espacios de circulación interior": 1650,
    "Ambiente de Administración y/o Gestión Pedagógica": 2390,
    "Ambiente de preparación y expendio de alimentos": 2620,
    "Depósito": 1980,
    "SS.HH. y/o vestidores (SS.HH.)": 3450,
}
AMBIENTES = []  # (edificación, piso, nombre, m2, activo, niveles)
for _i in range(NUEVAS):
    AMBIENTES.append((1, 1, f"Aula de primaria {_i + 1}", 56, "Aula de Educación Primaria", "P"))
AMBIENTES += [
    (1, 1, "Corredor techado del pabellón 1", 48, "Espacios de circulación interior", "P"),
    (1, 1, "SS.HH. estudiantes", 30, "SS.HH. y/o vestidores (SS.HH.)", "P"),
    (2, 1, "Aula de innovación pedagógica", 68, "Aula de Innovación Pedagógica", "P"),
    (2, 1, "Dirección y sala de docentes", 40, "Ambiente de Administración y/o Gestión Pedagógica", "P"),
    (2, 1, "Cocina y comedor escolar (Qali Warma)", 62, "Ambiente de preparación y expendio de alimentos", "P"),
    (2, 1, "Depósito de alimentos y material", 14, "Depósito", "P"),
    (2, 1, "SS.HH. docentes", 9, "SS.HH. y/o vestidores (SS.HH.)", "P"),
]
AMBIENTES.sort(key=lambda a: (a[0], a[1]))
EXTERIORES = [  # (nombre, unidad, metrado, CU directo, activo del Anexo 02)
    ("Cerco perimétrico de adobe estabilizado con portada", "ml", 236, 340, "Cercos y/o Portadas"),
    ("Patio de formación y veredas de concreto", "m2", 410, 125, "Espacios Exteriores"),
    ("Losa deportiva de concreto", "m2", 560, 150, "Espacios Deportivos - sin cobertura"),
    ("Muro de contención de concreto ciclópeo en el talud posterior", "m3", 96, 610, "Espacios Exteriores"),
    ("Canal de drenaje pluvial y cunetas", "ml", 165, 190, "Instalaciones exteriores de Servicios Básicos"),
]
PROVISIONALES = [  # (nombre, unidad, metrado, CU directo)
    ("Cartel de obra 3.60 x 2.40 m", "und", 1, 2400),
    ("Almacén y caseta de guardianía", "glb", 1, 11800),
    ("Demolición de 3 aulas de adobe, dirección y cocina", "m2", 310, 38),
    ("Trazo, nivelación y replanteo", "m2", 3212.4, 1.6),
    ("Seguridad y salud en obra", "glb", 1, 9600),
]
CONTINGENCIA = [("Aulas temporales de madera y calamina", 3, "amb", 168, "m2", 135)]
# Mobiliario y equipo (Anexo 03): (tipo de ambiente, artículo, ¿estratégico?, M/E, n° ambientes, cantidad, precio con IGV)
MOB_EQ = [
    ("Aula de Educación Primaria", "Mesa bipersonal para primaria", "Si", "M", NUEVAS, 15, 260),
    ("Aula de Educación Primaria", "Silla de madera para primaria", "Si", "M", NUEVAS, 30, 85),
    ("Aula de Educación Primaria", "Pizarra acrílica 3.60 m", "Si", "M", NUEVAS, 1, 560),
    ("Aula de Educación Primaria", "Estante de madera para material", "Si", "M", NUEVAS, 1, 690),
    ("Aula de Educación Primaria", "Laptop para el docente", "Si", "E", NUEVAS, 1, 2900),
    ("Aula de Innovación Pedagógica", "Mesa para computadora bipersonal", "Si", "M", 1, 12, 470),
    ("Aula de Innovación Pedagógica", "Computadora de escritorio", "Si", "E", 1, 24, 3150),
    ("Aula de Innovación Pedagógica", "Proyector multimedia con ecran", "Si", "E", 1, 1, 2800),
    ("Cocina", "Mesa de trabajo de acero inoxidable", "Si", "M", 1, 2, 1850),
    ("Cocina", "Cocina industrial de 3 hornillas", "Si", "E", 1, 1, 2400),
    ("Cocina", "Refrigeradora de 300 litros", "Si", "E", 1, 1, 2650),
    ("Otros Espacios", "Escritorio de dirección y archivadores", "No", "M", 1, 1, 4200),
    ("Otros Espacios", "Computadora e impresora multifuncional para dirección", "No", "E", 1, 1, 4300),
]
KITS = {
    "Kit de Mobiliario de Aula de Educación Primaria": NUEVAS,
    "Kit de Mobiliario de Aula de Innovación Pedagógica": 1,
    "Kit de Mobiliario de Cocina": 1,
    "Kit de Mobiliario de Otros Espacios": 1,
    "Kit de Equipamiento de Aula de Educación Primaria": NUEVAS,
    "Kit de Equipamiento de Aula de Innovación Pedagógica": 1,
    "Kit de Equipamiento de Cocina": 1,
    "Kit de Equipamiento de Otros Espacios": 1,
}
TRANSPORTE = 0.06  # flete Lima - Cajamarca - Celendín - Utco (trocha en el último tramo)
MOBILIARIO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "M") * (1 + TRANSPORTE) / 1.18, 2)
EQUIPO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "E") * (1 + TRANSPORTE) / 1.18, 2)
INTANGIBLE = 18_500  # capacitación docente en el uso del AIP y gestión del riesgo
GG, UT, IGV = 0.12, 0.08, 0.18  # obra por contrata


def con_indirectos(cd):
    return round(cd * (1 + GG + UT) * (1 + IGV), 2)


CD_EDIF = sum(m2 * CU_DIRECTO[act] for _, _, _, m2, act, _ in AMBIENTES)
CD_EXT = sum(q * cu for _, _, q, cu, _ in EXTERIORES)
CD_PROV = round(sum(q * cu for _, _, q, cu in PROVISIONALES), 2)
CD_CONT = sum(m * cu for _, _, _, m, _, cu in CONTINGENCIA)
CD_INFRA_1 = round(CD_EDIF + CD_EXT + CD_PROV + CD_CONT, 2)
INFRA = []
for act, cu in CU_DIRECTO.items():
    amb = [x for x in AMBIENTES if x[4] == act]
    if amb:
        INFRA.append((act, len(amb), sum(x[3] for x in amb), cu))
FACTOR_ALT2 = 1.08  # muros de adobe reforzado con geomalla y cobertura de teja (más mano de obra)


def costos(cd_infra):
    infra = con_indirectos(cd_infra)
    mob, eq, intg = round(MOBILIARIO * 1.18, 2), round(EQUIPO * 1.18, 2), round(INTANGIBLE * 1.18, 2)
    comp = infra + mob + eq + intg
    gestion, et, sup, liq = (round(comp * p, 2) for p in (0.03, 0.04, 0.05, 0.005))
    ccc = round((comp + gestion + et + sup + liq) * 0.005, 2)
    return dict(infra=infra, mob=mob, eq=eq, intg=intg, gestion=gestion, et=et, sup=sup, liq=liq, ccc=ccc,
                total=round(comp + gestion + et + sup + liq + ccc, 2))


C1, C2 = costos(CD_INFRA_1), costos(round(CD_INFRA_1 * FACTOR_ALT2, 2))
FC_PS, FC_OM, VR = 0.84, 0.82, 0.04
OP_SIN, MANT_SIN = 398_000, 8_600
OP_CON = 431_000  # dos docentes más (ampliación) y un responsable del AIP a medio tiempo
MANT_CON = round(0.012 * C1["infra"] + 0.03 * (MOBILIARIO + EQUIPO), 2)
FASES = [("Contratación del expediente técnico", 2), ("Elaboración del expediente técnico", 3),
         ("Revisión y aprobación del expediente técnico", 1), ("Selección del contratista de obra", 2),
         ("Ejecución de la obra", 8), ("Recepción y liquidación", 2)]
N_PERIODOS = sum(m for _, m in FASES)
MOB_MESES = "15-16"
PROFESIONALES = [  # (nombre, DNI con cero inicial, especialidad, colegiatura)
    ("Ing. Rosa María Chávez Llanos", "04512378", "Ingeniero Civil", "CIP 98214"),
    ("Arq. Jorge Luis Huamán Tafur", "07894512", "Arquitecto", "CAP 17432"),
    ("Econ. Patricia Elena Silva Rojas", "41236587", "Economista", "CEP 06127"),
]


def miles(x):
    return f"{x:,.2f}"


# ---------------------------------------------------------------- PDF e imágenes
EST = getSampleStyleSheet()
H1, H2, P = EST["Title"], EST["Heading2"], EST["BodyText"]
H1.fontSize = 15
CAP = EST["Italic"]
CAP.fontSize = 8


def fuente(tam):
    for nombre in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            pass
    return ImageFont.load_default()


def tabla(filas, anchos=None):
    t = Table([[Paragraph(str(c), P) for c in f] for f in filas], colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef7")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def imagen(png, ancho_cm):
    w, h = Image.open(io.BytesIO(png)).size
    return RLImage(io.BytesIO(png), width=ancho_cm * cm, height=ancho_cm * cm * h / w)


def tabla_como_imagen(titulo, filas, gris=True):
    """Una tabla rasterizada, como captura o recorte de un escaneo pegado en el documento (sin texto seleccionable)."""
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=1 * cm, rightMargin=1 * cm, topMargin=1 * cm, bottomMargin=1 * cm
                      ).build([Paragraph(titulo, H2), tabla(filas)])
    pix = fitz.open("pdf", buf.getvalue())[0].get_pixmap(dpi=125, colorspace=fitz.csGRAY if gris else fitz.csRGB)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    bbox = ImageChops.invert(img.convert("L")).getbbox()
    img = img.crop((bbox[0] - 14, bbox[1] - 14, bbox[2] + 14, bbox[3] + 14))
    if gris:
        papel = Image.effect_noise(img.size, 18).point(lambda v: 255 if v > 100 else 232)
        img = ImageChops.multiply(img.convert("L"), papel).rotate(-0.6, expand=True, fillcolor=245)
    out = io.BytesIO()
    img.convert("RGB").save(out, "PNG")
    return out.getvalue()


def foto_aula():
    """Foto sintética de las aulas de adobe con techo de calamina en la sierra (decorativa)."""
    w, h = 900, 560
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h // 2):
        c = 150 + y * 80 // (h // 2)
        d.line([(0, y), (w, y)], fill=(c - 30, c, 230))
    d.polygon([(0, 300), (220, 150), (420, 280), (650, 120), (900, 260), (900, 300)], fill=(84, 110, 70))  # cerros
    d.rectangle([0, h // 2, w, h], fill=(120, 98, 70))  # tierra
    d.rectangle([80, 200, 820, 430], fill=(168, 124, 86))
    d.polygon([(60, 205), (450, 140), (840, 205)], fill=(140, 140, 146))
    for x in range(130, 800, 220):
        d.rectangle([x, 250, x + 80, 320], fill=(50, 60, 70))
        d.rectangle([x + 100, 310, x + 150, 430], fill=(90, 60, 38))
    for _ in range(8):
        x, y = random.randint(90, 810), random.randint(210, 420)
        pts = [(x, y)]
        for _ in range(5):
            x, y = x + random.randint(-12, 12), y + random.randint(6, 15)
            pts.append((x, y))
        d.line(pts, fill=(66, 46, 30), width=3)
    img = Image.blend(img, Image.effect_noise((w, h), 30).convert("RGB"), 0.08).filter(ImageFilter.GaussianBlur(0.8))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=80)
    return out.getvalue()


def croquis():
    w, h = 900, 600
    img = Image.new("RGB", (w, h), (244, 241, 230))
    d = ImageDraw.Draw(img)
    d.line([(0, 520), (300, 470), (600, 500), (900, 430)], fill=(80, 140, 210), width=12)
    d.text((620, 440), "Río Utco", fill=(40, 90, 160), font=fuente(22))
    d.line([(80, 0), (160, 600)], fill=(150, 120, 90), width=8)
    d.text((170, 40), "Trocha Celendín - Utco", fill=(90, 70, 50), font=fuente(18))
    d.polygon([(280, 110), (740, 80), (790, 360), (320, 380)], outline=(200, 60, 60), width=4)
    d.text((460, 90), "Área de influencia", fill=(200, 60, 60), font=fuente(20))
    for (x, y), n in [((480, 230), "La Chilca (I.E.)"), ((360, 320), "Pampa Grande"), ((660, 170), "Quinuapampa")]:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(30, 30, 30))
        d.text((x + 14, y - 12), n, fill=(20, 20, 20), font=fuente(20))
    d.text((20, 565), "Croquis sin escala - Consultores Andinos S.A.C.", fill=(90, 90, 90), font=fuente(16))
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def logo():
    img = Image.new("RGB", (220, 220), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 210, 210], fill=(150, 30, 40))
    d.text((40, 85), "GRC", fill=(255, 255, 255), font=fuente(48))
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def pdf(nombre, titulo, subtitulo, bloques, destino=None):
    def pie(c, dd):
        c.saveState()
        c.setFont("Helvetica-Oblique", 7.5)
        c.drawString(1.8 * cm, A4[1] - 1.1 * cm, AVISO)
        c.drawString(1.8 * cm, 1.0 * cm, f"{PIE}   ·   Página {dd.page}")
        c.restoreState()

    destino = destino or SALIDA / nombre
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.7 * cm, bottomMargin=1.6 * cm)
    story = [Paragraph(titulo, H1), Paragraph(subtitulo, P), Spacer(1, 8)]
    for b in bloques:
        if isinstance(b, str):
            story.append(Paragraph(b[3:], H2) if b.startswith("## ") else
                         Paragraph(b[3:], CAP) if b.startswith("~~ ") else Paragraph(b, P))
        elif isinstance(b, tuple) and b[0] == "img":
            story.append(imagen(b[1], b[2]))
        else:
            story.append(tabla(b))
        story.append(Spacer(1, 6))
    doc.build(story, onFirstPage=pie, onLaterPages=pie)
    return destino


def escaneado(pdf_origen, gris=True, giro=0.7, dpi=110):
    """Cada página de un PDF como imagen escaneada (sin texto seleccionable): [JPEG]."""
    paginas = []
    for pg in fitz.open(pdf_origen):
        pix = pg.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY if gris else fitz.csRGB)
        img = Image.open(io.BytesIO(pix.tobytes("png"))).rotate(giro, expand=False, fillcolor=255)
        papel = Image.effect_noise(img.size, 22).point(lambda v: 255 if v > 110 else 224)
        img = ImageChops.multiply(img.convert("L"), papel)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=70)
        paginas.append(buf.getvalue())
    return paginas


def word():
    d = Document()
    d.styles["Normal"].font.size = Pt(10)
    d.add_paragraph(AVISO).runs[0].italic = True
    return d


def word_tabla(d, filas):
    tb = d.add_table(rows=0, cols=len(filas[0]))
    tb.style = "Table Grid"
    for f in filas:
        for c, v in zip(tb.add_row().cells, f):
            c.text = str(v)
    d.add_paragraph()


def foto_de(png_pagina, destino):
    """Página fotografiada con el celular: torcida, con sombra y algo borrosa."""
    img = Image.open(io.BytesIO(png_pagina)).convert("RGB")
    fondo = Image.new("RGB", (int(img.width * 1.18), int(img.height * 1.1)), (70, 74, 82))  # mesa
    hoja = img.rotate(2.6, expand=True, fillcolor=(70, 74, 82), resample=Image.BICUBIC)
    fondo.paste(hoja, ((fondo.width - hoja.width) // 2, (fondo.height - hoja.height) // 2))
    g = Image.linear_gradient("L").resize(fondo.size)
    sombra = g.point(lambda v: min(255, int(v * 1.5 + 40)))
    fondo = Image.composite(fondo, ImageEnhance.Brightness(fondo).enhance(0.7), sombra)
    fondo = ImageEnhance.Color(fondo.filter(ImageFilter.GaussianBlur(0.8))).enhance(0.92)
    fondo.save(destino, quality=74)


# ---------------------------------------------------------------- documentos
def doc01():
    pdf("01_Diagnostico_y_Datos_Generales_IE_82987.pdf", "Diagnóstico y datos generales del proyecto",
        f"{IE} - Gobierno Regional de Cajamarca - Consultores Andinos S.A.C. - octubre 2026", [
            ("img", logo(), 2.2),
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Naturaleza de la intervención", "AMPLIACIÓN Y MEJORAMIENTO (se reponen 3 aulas de adobe y se construyen 2 "
              "aulas nuevas para atender la demanda de 1er y 2do grado)"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Servicio educativo intervenido", "Educación Primaria (1° a 6° grado), EBR, polidocente completo, turno mañana"],
             ["Función / división / grupo funcional", "22 Educación / 047 Educación Básica / 0104 Educación Primaria"],
             ["Sector responsable", "Educación"],
             ["Código de local educativo", "104333 (real, del Padron_web; el resto de datos es ficticio)"],
             ["Código modular", "0518001"],
             ["Ubicación", "Caserío La Chilca, distrito de Utco (UBIGEO 060311), provincia de Celendín, departamento de "
              "Cajamarca"],
             ["Altitud", "2,890 msnm"],
             ["Coordenadas (WGS84)", "Latitud -6.861708, Longitud -78.111754"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"],
             ["OPMI", "Gobierno Regional", "Gobierno Regional de Cajamarca",
              "Oficina de Programación Multianual de Inversiones del Gobierno Regional de Cajamarca",
              "Econ. Walter Hugo Cueva Mendoza (ficticio)"],
             ["UF", "Gobierno Regional", "Gobierno Regional de Cajamarca",
              "Sub Gerencia de Estudios - Gerencia Regional de Infraestructura", "Ing. Carmen Rosa Vásquez Cabrera (ficticio)"],
             ["UEI", "Gobierno Regional", "Gobierno Regional de Cajamarca", "Gerencia Regional de Infraestructura",
              "Ing. Luis Alberto Sánchez Terán (ficticio)"],
             ["UEP", "-", "-", "Gobierno Regional Cajamarca - Sede Central (UE 0733)", "-"]],
            "## 3. Brecha que atiende (PMI 2027-2029 del Gobierno Regional)",
            [["Indicador", "Espacio geográfico", "Año base", "Valor (%)", "Contribución del proyecto"],
             ["Porcentaje de locales educativos con el servicio de educación primaria con capacidad instalada "
              "inadecuada", "Departamento", "2025", "58.70", "1 (un local educativo)"]],
            "Tipo de brecha: brecha de COBERTURA (faltan 2 aulas para 1er y 2do grado, que hoy estudian con 37 y 40 "
            "niños en un aula para 30) y brecha de CALIDAD (3 aulas de adobe, la dirección y la cocina en mal estado).",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito", "UBIGEO"],
             ["1", "La Chilca", "Cajamarca", "Celendín", "Utco", "060311"],
             ["2", "Pampa Grande", "Cajamarca", "Celendín", "Utco", "060311"],
             ["3", "Quinuapampa", "Cajamarca", "Celendín", "Utco", "060311"]],
            ("img", croquis(), 14),
            "~~ Figura 1. Croquis del área de influencia (sin escala).",
            "Área de influencia: caseríos La Chilca, Pampa Grande y Quinuapampa, en la margen derecha del río Utco, a 38 km "
            "de Celendín por trocha carrozable (1 h 40 min en camioneta).",
            "## 5. Población afectada",
            # Conflicto a propósito: la nómina de marzo (187) frente al SIAGIE de octubre (192, archivos 02, 03 y Excel).
            f"Población afectada: {NOMINA_MARZO_2025} estudiantes de primaria según la nómina de matrícula de marzo de "
            "2025, además de 8 docentes y el director.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"],
             ["Estudiantes de 1° a 6° de primaria", "Local", "I.E. N° 82987", "Beneficiario",
              "Aulas seguras, abrigadas y sin hacinamiento", "Asistencia y cuidado de la infraestructura"],
             ["Padres de familia (APAFA)", "Local", "APAFA de la I.E. N° 82987", "Cooperante",
              "Que sus hijos estudien en aulas que no se agrieten", "Faenas comunales y vigilancia de la obra"],
             ["Rondas campesinas de La Chilca", "Local", "Ronda campesina de La Chilca", "Cooperante",
              "Seguridad del local y de los materiales", "Resguardo de la obra"],
             ["Gobierno Regional de Cajamarca", "Regional", "Gobierno Regional de Cajamarca", "Cooperante",
              "Cerrar la brecha de infraestructura educativa", "Financiamiento y ejecución del proyecto"],
             ["UGEL Celendín", "Provincial", "Dirección Regional de Educación Cajamarca", "Cooperante",
              "Mejorar los logros de aprendizaje", "Operación y mantenimiento; 2 plazas docentes nuevas"]],
        ])


def doc02_excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Matricula"
    ws.append([AVISO])
    ws.append(["Reporte de matrícula por grado - SIAGIE - corte al 31/10 de cada año - código modular 0518001 - "
               "código de local 104333"])
    ws.append(["Año", "Nivel", "Grado", "Sección", "Turno", "Matriculados", "Hombres", "Mujeres"])
    for i, anio in enumerate(ANIOS_HIST):
        for g in GRADOS:
            n = MATRICULA[g][i]
            h = n // 2 + random.choice((0, 1))
            ws.append([anio, "Primaria", g, "Única", "Mañana", n, h, n - h])
    ws.append([])
    ws.append(["Total 2025", None, None, None, None, MAT_2025])
    for col in "ABCDEFGH":
        ws.column_dimensions[col].width = 14
    for c in ws[3]:
        c.font = Font(bold=True)
    wb.save(SALIDA / "02_Matricula_SIAGIE_2021_2025.xlsx")


def doc03():
    hist = [["Grado"] + [str(a) for a in ANIOS_HIST]]
    for g in GRADOS:
        hist.append([g] + MATRICULA[g])
    hist.append(["Total"] + [total(i) for i in range(5)])
    balance = [["Año"] + [str(t) for t in range(HORIZONTE + 1)]]
    for g in GRADOS:
        balance.append([f"Demanda {g}"] + PROY[g])
        balance.append([f"Oferta optimizada {g}"] + [OFERTA_OPT[g] * MAX_AULA] * (HORIZONTE + 1))
    pdf("03_Estudio_de_Mercado_Demanda_Oferta_Primaria.pdf", "Estudio de mercado: demanda, oferta y tamaño",
        f"{IE} - Consultores Andinos S.A.C. para el Gobierno Regional de Cajamarca", [
            "## 1. Fuentes, metodología y supuestos",
            f"Fuentes: SIAGIE (matrícula 2021-2025, archivo 02), ESCALE e INEI (población de 6 a 11 años, censo 2017 "
            f"proyectado). Horizonte de evaluación: {HORIZONTE} años. La demanda crece {TASA * 100:.1f} % anual. Máximo "
            f"{MAX_AULA} estudiantes por aula (norma técnica de primaria, zona rural). Un solo turno (mañana). Las secciones "
            "se calculan con el año de mayor demanda, por grado.",
            "## 2. Población de referencia",
            [["Concepto", "Niños de 6 a 11 años (2025)"],
             ["Población del área de influencia", POB_6_11],
             ["Matriculados en la I.E. (SIAGIE, octubre)", MAT_2025],
             ["Matriculados en otras I.E. o fuera del sistema", POB_6_11 - MAT_2025]],
            "## 3. Matrícula histórica",
            "Captura del portal ESCALE del MINEDU:",
            ("img", tabla_como_imagen("ESCALE - Matrícula por grado - código modular 0518001", hist, gris=False), 15),
            "## 4. Balance oferta - demanda (primaria)", balance,
            "La oferta optimizada son las 3 aulas de concreto de 2012, que no requieren intervención: se asignan a 4to, 5to "
            "y 6to grado. Las 3 aulas de adobe se demuelen y no cuentan como oferta.",
            "## 5. Tamaño (nivel primaria)",
            [["Concepto"] + GRADOS + ["Total"],
             ["Aulas optimizadas"] + [OFERTA_OPT[g] for g in GRADOS] + [AULAS_OPT],
             ["Máximo de estudiantes por aula"] + [MAX_AULA] * 6 + ["-"],
             ["Secciones turno mañana (año de mayor demanda)"] + [SECC[g] for g in GRADOS] + [sum(SECC.values())],
             ["Aulas nuevas"] + [SECC[g] - OFERTA_OPT[g] for g in GRADOS] + [NUEVAS]],
            f"Beneficiarios directos: {BENEF} estudiantes de Educación Primaria matriculados en el SIAGIE 2025 (unidad de "
            "medida: estudiantes). Inicial, secundaria y básica alternativa: 0.",
        ])


def doc04(destino=None):
    return pdf("04_Topografia_Suelos_y_Peligros.pdf", "Estudio de topografía, mecánica de suelos y peligros",
               f"{IE} - Consultores Andinos S.A.C. - informe N° 07-2026-CA", [
                   "## 1. Levantamiento topográfico (Terreno 01)",
                   [["Campo", "Dato"],
                    ["¿Se adjunta estudio topográfico?", "Sí, con plano perimétrico y curvas de nivel cada 0.50 m"],
                    ["Área del terreno (levantamiento topográfico)", "3,212.40 m2"],
                    ["Área útil", "2,955.00 m2 (se descuenta la franja del talud posterior)"],
                    ["Perímetro", "236.80 m"],
                    ["Forma del terreno", "Irregular (trapecio)"],
                    ["Pendiente promedio", "9 % (ondulado); talud de 4 m de alto en el lindero posterior"],
                    ["Cota", "2,890 msnm"]],
                   "## 2. Mecánica de suelos",
                   [["Campo", "Dato"],
                    ["¿Se adjunta informe de mecánica de suelos?", "Sí (4 calicatas a 3.0 m)"],
                    ["Tipo de suelo", "Arcilla de baja plasticidad con grava (CL)"],
                    ["Capacidad portante admisible", "1.32 kg/cm2 a 1.50 m de profundidad"],
                    ["Nivel freático", "No se encontró hasta 3.00 m"],
                    ["Recomendación", "Cimientos corridos de concreto ciclópeo; muro de contención y drenaje en el talud"]],
                   "## 3. Peligros identificados",
                   [["Peligro", "¿Existe?", "Nivel", "¿Antecedentes?", "Año del último evento", "¿Afectó al local?"],
                    ["Sismos", "Sí", "Medio", "Sí", "2019", "No"],
                    ["Heladas", "Sí", "Alto", "Sí", "2024", "Sí"],
                    ["Lluvias intensas", "Sí", "Alto", "Sí", "2023", "Sí"],
                    ["Deslizamientos (talud posterior)", "Sí", "Alto", "Sí", "2022", "Sí"],
                    ["Huaycos", "Sí", "Medio", "Sí", "2017", "No"],
                    ["Sequías", "Sí", "Bajo", "Sí", "2016", "No"],
                    ["Inundaciones", "No", "-", "-", "-", "-"],
                    ["Tsunamis", "No", "-", "-", "-", "-"]],
                   "En febrero de 2022 el talud posterior se deslizó sobre el aula de 3er grado (de adobe) y la dejó "
                   "inservible: es el peligro que más afectó al local. Las heladas de junio a agosto bajan la temperatura "
                   "en las aulas a 4 °C. El local NO fue afectado por el Fenómeno El Niño. El riesgo se puede mitigar con "
                   "muro de contención, drenaje y aulas con aislamiento térmico.",
               ], destino)


def doc05():
    servicios = [["Servicio", "En la localidad: ¿hay red pública?", "¿La I.E. tiene conexión?", "Si no: cómo se abastece",
                  "Comentario"],
                 ["Agua", "Sí", "Sí", "-", "JASS La Chilca; agua clorada 4 horas al día"],
                 ["Desagüe", "No", "No", "(2) Biodigestor", "Biodigestor de 2014 colmatado"],
                 ["Electricidad", "Sí", "Sí", "-", "Hidrandina; monofásica"],
                 ["Alumbrado público", "No", "No", "-", "-"],
                 ["Telefonía", "Sí", "Sí", "-", "Señal móvil débil"],
                 ["Internet", "No", "No", "-", "Sin cobertura de fibra; se propone antena satelital"],
                 ["Gestión de residuos sólidos", "No", "No", "-", "Microrrelleno escolar"],
                 ["Gas natural", "No", "No", "(1) Balón de Gas", "Para la cocina de Qali Warma"]]
    activos = [["Activo", "Total existente", "No requieren intervención", "Requieren demolición", "Comentario"],
               ["Aula de Educación Primaria", AULAS_EXIST, AULAS_OPT, AULAS_EXIST - AULAS_OPT,
                "3 de adobe (1978), una dañada por el deslizamiento de 2022; 3 de concreto (2012) en buen estado"],
               ["Aula de Innovación Pedagógica", 0, 0, 0, "No existe"],
               ["Ambiente de Administración y/o Gestión Pedagógica", 1, 0, 1, "Dirección de adobe con techo de paja"],
               ["Ambiente de preparación y expendio de alimentos", 1, 0, 1, "Cocina de adobe sin ventilación"],
               ["SS.HH. y/o Vestidores", 1, 0, 1, "Letrinas con biodigestor colmatado"]]
    pdf("05_Infraestructura_Servicios_y_Predio.pdf", "Diagnóstico de infraestructura, servicios y predio",
        f"{IE} - visita de campo del 22/09/2026", [
            "## 1. Servicios básicos",
            "Cuadro levantado en la visita de campo (escaneado de la ficha firmada por la directora):",
            ("img", tabla_como_imagen("Ficha de campo - Servicios básicos", servicios), 16.5),
            "## 2. Condición de la infraestructura",
            [["Especialidad", "Descripción"],
             ["Arquitectura", "3 aulas de adobe (1978) con techo de calamina, sin cielo raso ni aislamiento: frías y con "
              "goteras; el aula de 3er grado quedó inservible por el deslizamiento de 2022 y los niños estudian en la "
              "dirección. 3 aulas de concreto (2012) en buen estado."],
             ["Estructuras", "Muros de adobe sin refuerzo, con fisuras en las esquinas: no son reforzables, demoler."],
             ["Instalaciones eléctricas", "Instalación monofásica precaria, sin pozo a tierra."],
             ["Instalaciones sanitarias", "Letrinas con biodigestor colmatado; no hay lavaderos."]],
            ("img", foto_aula(), 11),
            "~~ Foto 1. Aulas de adobe (1978): fisuras en los muros y techo de calamina.",
            "## 3. Activos existentes",
            "Cuadro de la ficha de campo (escaneado):",
            ("img", tabla_como_imagen("Ficha de campo - Activos existentes", activos), 16.5),
            "Activos complementarios: cerco perimétrico (sí existe, de alambre de púas, se reemplaza), espacios deportivos "
            "(no existen), espacios exteriores (patio de tierra, se interviene), instalaciones exteriores de servicios "
            "básicos (sí existen, se intervienen con drenaje pluvial).",
            "## 4. Predio (Predio 01)",
            [["Campo", "Dato"],
             ["¿Inscrito a favor del MINEDU?", "Sí"],
             ["¿Saneado a favor del MINEDU?", "Sí"],
             ["¿Se requieren arreglos institucionales?", "No"],
             ["Disponibilidad física", "Sí, libre de ocupantes"]],
            "Los datos de la partida (número, oficina registral y área inscrita) están en la copia literal del archivo 07.",
        ])


def doc06_foto():
    tmp = SALIDA / "_tmp04.pdf"
    doc04(tmp)
    d = fitz.open(tmp)
    pix = d[d.page_count - 1].get_pixmap(dpi=130)
    d.close()
    tmp.unlink()
    foto_de(pix.tobytes("png"), SALIDA / "06_Foto_peligros_informe_topografia.jpg")


def doc07_mixto():
    tmp_oficio, tmp_partida = SALIDA / "_tmp07a.pdf", SALIDA / "_tmp07b.pdf"
    pdf("_tmp07a.pdf", "OFICIO N° 0389-2026-GR.CAJ/DRE/UGEL-C", "Celendín, 18 de septiembre de 2026", [
        "Señora: Ing. Carmen Rosa Vásquez Cabrera, Sub Gerente de Estudios del Gobierno Regional de Cajamarca (ficticio).",
        "Asunto: remite copia literal de la partida del local de la I.E. N° 82987 - La Chilca.",
        "Me dirijo a usted para remitirle, en la página siguiente, la copia literal de la partida registral del predio de "
        "la I.E. N° 82987 del caserío La Chilca, distrito de Utco. El predio está inscrito a favor del Ministerio de "
        "Educación y se encuentra saneado; no se requieren arreglos institucionales para ejecutar la inversión.",
        "Atentamente,",
        "Lic. Segundo Abel Rojas Chávez (ficticio) - Director de la UGEL Celendín",
    ], tmp_oficio)
    pdf("_tmp07b.pdf", "Copia literal de partida registral", "Publicidad N° 2026-5521847 (ficticio) - SUNARP", [
        "## Zona Registral N° II - Sede Chiclayo - Oficina Registral de Cajamarca",
        [["Campo", "Dato"],
         ["Partida electrónica", "N° 02113456"],
         ["Ubicación", "Caserío La Chilca s/n, distrito de Utco, provincia de Celendín, Cajamarca"],
         ["Titular", "Ministerio de Educación"],
         ["Área inscrita", "3,250.00 m2"],
         ["Perímetro inscrito", "238.00 ml"],
         ["Asiento C00001", "Dominio a favor del Ministerio de Educación por donación de la comunidad (1975)"],
         ["Cargas y gravámenes", "Ninguno"]],
        "Se expide a solicitud de la UGEL Celendín.",
    ], tmp_partida)
    jpg = escaneado(tmp_partida)[0]
    tmp_partida.unlink()
    out = fitz.open(tmp_oficio)
    page = out.new_page(width=A4[0], height=A4[1])
    page.insert_image(page.rect, stream=jpg)
    out.save(SALIDA / "07_Oficio_UGEL_y_Partida_registral_ESCANEADA.pdf")
    out.close()
    tmp_oficio.unlink()


def doc08_word(inicio="marzo de 2027"):
    vacs1, vacs2 = round(C1["total"] * FC_PS, 2), round(C2["total"] * FC_PS, 2)
    d = word()
    d.add_heading("Planteamiento técnico, costos, cronograma y evaluación social", level=1)
    d.add_paragraph(f"{IE} - Consultores Andinos S.A.C. para el Gobierno Regional de Cajamarca")
    d.add_heading("1. Problema, causas y medios", level=2)
    d.add_paragraph("Problema central: los niños de primaria de la I.E. N° 82987 reciben el servicio educativo en aulas "
                    "insuficientes, frías y en riesgo por el deslizamiento del talud.")
    word_tabla(d, [["Causa directa", "¿Aplica?"],
                   ["Insuficiente e inadecuada infraestructura educativa", "Sí"],
                   ["Alto riesgo de la integridad física de los alumnos y personal", "Sí"],
                   ["Insuficiente e inadecuado mobiliario educativo", "Sí"],
                   ["Insuficiente e inadecuado equipo educativo", "Sí"],
                   ["Baja cobertura del servicio educativo (1er y 2do grado hacinados)", "Sí"],
                   ["Bajo nivel del servicio educativo", "No"]])
    d.add_heading("2. Alternativas", level=2)
    d.add_paragraph("Alternativa 1 (recomendada): aulas de concreto armado y albañilería con cobertura de calamina "
                    "termoacústica, cielo raso y aislamiento térmico; muro de contención en el talud. Alternativa 2: muros "
                    f"de adobe reforzado con geomalla y teja (infraestructura {round((FACTOR_ALT2 - 1) * 100)} % más cara).")
    d.add_heading("3. Costos de inversión a precios de mercado (S/)", level=2)
    filas = [["Componente", "Alternativa 1", "Alternativa 2"]]
    for k, n in [("infra", "Infraestructura (GG 12 %, utilidad 8 %, IGV)"),
                 ("mob", "Mobiliario (inc. IGV)"), ("eq", "Equipo (inc. IGV)"),
                 ("intg", "Intangibles: capacitación docente (inc. IGV)"),
                 ("gestion", "Gestión del proyecto (3 %)"), ("et", "Expediente técnico (4 %)"),
                 ("sup", "Supervisión (5 %)"), ("liq", "Liquidación (0.5 %)"), ("ccc", "Control concurrente (0.5 %)"),
                 ("total", "COSTO TOTAL DE INVERSIÓN")]:
        filas.append([n, miles(C1[k]), miles(C2[k])])
    word_tabla(d, filas)
    d.add_heading("4. Cronograma (Alternativa 1)", level=2)
    # Conflicto a propósito: el Excel de anexos dice abril de 2027.
    d.add_paragraph(f"Fecha prevista de inicio de la ejecución: {inicio}. Tipo de periodo: meses. Número de periodos: "
                    f"{N_PERIODOS}.")
    word_tabla(d, [["Fase", "Meses"]] + [[f, m] for f, m in FASES])
    d.add_paragraph(f"El mobiliario y el equipamiento se adquieren e instalan en los meses {MOB_MESES} del cronograma.")
    d.add_paragraph(f"Fecha prevista de inicio de operaciones: marzo de 2029. Horizonte de funcionamiento: {HORIZONTE} años.")
    d.add_heading("5. Operación y mantenimiento anual (S/)", level=2)
    word_tabla(d, [["Concepto", "Sin proyecto", "Con proyecto"],
                   ["Operación", miles(OP_SIN), miles(OP_CON)],
                   ["Mantenimiento", miles(MANT_SIN), miles(MANT_CON)]])
    d.add_heading("6. Evaluación social (costo-eficiencia)", level=2)
    word_tabla(d, [["Indicador", "Alternativa 1", "Alternativa 2"],
                   ["Costo de inversión a precios sociales (S/)", miles(vacs1), miles(vacs2)],
                   ["Beneficiarios", BENEF, BENEF],
                   ["Costo por beneficiario (S/)", miles(round(vacs1 / BENEF, 2)), miles(round(vacs2 / BENEF, 2))]])
    d.add_heading("7. Ejecución, financiamiento y sostenibilidad", level=2)
    word_tabla(d, [["Campo", "Dato"],
                   ["Modalidad de ejecución del expediente técnico", "Administración indirecta - por contrata"],
                   ["Modalidad de ejecución de la obra", "Administración indirecta - por contrata"],
                   ["Fuente de financiamiento", "Recursos ordinarios"],
                   ["¿Aporte de los beneficiarios?", "No. Financiado íntegramente con recursos públicos"],
                   ["Unidad ejecutora presupuestal que asume la operación y mantenimiento", "UGEL Celendín"],
                   ["Órgano técnico responsable de la O&M", "UGEL Celendín (ver acta de compromiso escaneada, archivo 10)"],
                   ["Modalidad de elaboración de la FTE", "Administración indirecta - por contrata (consultora)"]])
    d.add_paragraph("Consultora que elaboró la FTE: Consultores Andinos S.A.C., RUC 20601234571, contrato N° "
                    "045-2026-GR.CAJ/GRI del 15/07/2026.")
    d.add_paragraph("Profesionales responsables de la formulación:")
    word_tabla(d, [["Profesional", "DNI", "Especialidad", "Colegiatura"]] + [list(p) for p in PROFESIONALES])
    d.add_heading("8. Conclusión", level=2)
    d.add_paragraph("Resultado: VIABLE. El predio está inscrito y saneado a favor del MINEDU; la UGEL Celendín se "
                    "compromete a la operación y el mantenimiento y a gestionar 2 plazas docentes.")
    d.save(SALIDA / "08_Planteamiento_Costos_y_Evaluacion.docx")


def doc09():
    k = (1 + GG + UT) * (1 + IGV)
    filas_cu = [["Activo estratégico", "CU directo (S/ por m2)", "CU total estimado por la UF (CD + GG + U + IGV, S/ por m2)"]]
    for act, cu in CU_DIRECTO.items():
        filas_cu.append([act, miles(cu), miles(round(cu * k, 2))])
    filas_mob = [["Tipo de ambiente", "Mobiliario / equipo", "¿Activo estratégico?", "Tipo (M/E)", "N° ambientes",
                  "Cantidad por ambiente", "Precio unitario con IGV (S/)"]]
    for f in MOB_EQ:
        filas_mob.append([f[0], f[1], f[2], f[3], f[4], f[5], miles(f[6])])
    pdf("09_Anexos_Costos_Unitarios_Mobiliario_y_Evaluacion.pdf", "Sustento de costos para los anexos de la FTE",
        f"{IE} - Consultores Andinos S.A.C. - octubre 2026", [
            "## 1. Costos unitarios referenciales (Anexo 01)",
            "Fuente de los costos unitarios: expedientes técnicos de instituciones educativas rurales de Celendín aprobados "
            "por el Gobierno Regional en 2025 y cotizaciones de insumos en Celendín. Fecha de actualización de los costos "
            "unitarios: 30/09/2026.",
            [["Concepto", "Porcentaje"], ["Gastos generales", "12 %"], ["Utilidad", "8 %"], ["IGV", "18 %"]],
            filas_cu,
            "## 2. Edificaciones de la propuesta (Anexo 02)",
            f"La propuesta tiene {len(EDIFICACIONES)} edificaciones de un piso. El detalle de ambientes está en el Excel de "
            "anexos.",
            [["N°", "Edificación", "Pisos", "Niveles"]] + [[e[0], e[1], e[2], e[3]] for e in EDIFICACIONES],
            "Obras exteriores (naturaleza (1) construcción, nivel P): cerco con portada, patio y veredas, losa deportiva, "
            "muro de contención y drenaje pluvial. Contingencia: 3 aulas temporales de madera.",
            "## 3. Mobiliario y equipamiento (Anexo 03)",
            f"Precios con IGV puestos en Lima. Transporte y embalaje hasta Utco: {round(TRANSPORTE * 100)} % del costo del "
            "mobiliario y equipo.",
            [["Kit", "Cantidad"]] + [[n, q] for n, q in KITS.items()],
            filas_mob,
            "## 4. Evaluación económica (Anexo 05)",
            [["Parámetro", "Alternativa 1", "Alternativa 2"],
             ["Tasa social de descuento", "8 %", "8 %"],
             ["Factor de corrección de la inversión", FC_PS, FC_PS],
             ["Valor residual", f"{round(VR * 100)} %", f"{round(VR * 100)} %"],
             ["Factor de corrección de O&M", FC_OM, FC_OM]],
            "Costos anuales del año 1 (los demás años son iguales), ambas alternativas:",
            [["Concepto", "S/ por año"],
             ["Costo sin proyecto (operación y mantenimiento actual)", miles(OP_SIN + MANT_SIN)],
             ["Operación con proyecto", miles(OP_CON)],
             ["Mantenimiento con proyecto", miles(MANT_CON)]],
        ])


def doc10_escaneado():
    """PDF totalmente escaneado (sin texto): acta de compromiso de operación y mantenimiento."""
    tmp = SALIDA / "_tmp10.pdf"
    pdf("_tmp10.pdf", "ACTA DE COMPROMISO N° 027-2026-GR.CAJ/DRE/UGEL-C", "Celendín, 25 de septiembre de 2026", [
        "En la ciudad de Celendín, la Unidad de Gestión Educativa Local de Celendín (Unidad Ejecutora 302 - Educación "
        "Celendín), representada por su director, Lic. Segundo Abel Rojas Chávez (ficticio), se compromete a:",
        "1. Asumir la operación y el mantenimiento de la infraestructura, mobiliario y equipamiento del proyecto "
        f"\"{PROYECTO}\", desde su entrega.",
        "2. Gestionar ante la Dirección Regional de Educación de Cajamarca 2 plazas docentes para las secciones nuevas de "
        "1er y 2do grado.",
        f"3. Programar en su presupuesto anual el mantenimiento con proyecto (S/ {miles(MANT_CON)} por año).",
        "Firman en señal de conformidad:",
        [["Cargo", "Nombre"],
         ["Director de la UGEL Celendín", "Lic. Segundo Abel Rojas Chávez (ficticio)"],
         ["Directora de la I.E. N° 82987", "Prof. Elena Margarita Tello Huamán (ficticio)"],
         ["Presidente de la APAFA", "Sr. Juan Gilberto Mego Quispe (ficticio)"]],
    ], tmp)
    out = fitz.open()
    for jpg in escaneado(tmp, giro=-0.9, dpi=105):
        page = out.new_page(width=A4[0], height=A4[1])
        page.insert_image(page.rect, stream=jpg)
    out.save(SALIDA / "10_Acta_compromiso_OyM_UGEL_ESCANEADA.pdf")
    out.close()
    tmp.unlink()


def excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Resumen"
    ws.append([AVISO])
    ws.append(["Concepto", "Dato"])
    for fila in [("Código de local", "104333"), ("Código modular", "0518001"), ("Nivel", "Primaria"),
                 ("Matrícula 2025 (SIAGIE)", MAT_2025), ("Aulas nuevas", NUEVAS), ("Beneficiarios", BENEF),
                 ("Costo total alternativa 1 (S/)", C1["total"]), ("Costo total alternativa 2 (S/)", C2["total"])]:
        ws.append(list(fila))
    ws = wb.create_sheet("Presupuesto_Alt1")
    ws.append(["Componente", "Tipo", "Cantidad", "Metrado", "UM", "CU directo", "CD", "Total con GG, U e IGV"])
    for n, q, m2, cu in INFRA:
        ws.append([n, "Infraestructura", q, m2, "m2", cu, m2 * cu, con_indirectos(m2 * cu)])
    for n, um, q, cu, _ in EXTERIORES:
        ws.append([n, "Obras exteriores", 1, q, um, cu, q * cu, con_indirectos(q * cu)])
    for n, um, q, cu in PROVISIONALES:
        ws.append([n, "Obras provisionales", 1, q, um, cu, round(q * cu, 2), con_indirectos(q * cu)])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, "Contingencia", cant, m, um, cu, m * cu, con_indirectos(m * cu)])
    ws.append(["Total CD infraestructura", None, None, None, None, None, CD_INFRA_1])
    ws = wb.create_sheet("Edificaciones")
    ws.append(["N° edificación", "Nombre", "N° de pisos", "Niveles educativos (I/P/S)"])
    for e in EDIFICACIONES:
        ws.append(list(e))
    ws = wb.create_sheet("Programa_Arquitectonico")
    ws.append(["N° edificación", "Piso", "Naturaleza (1=construcción)", "Ambiente", "Área (m2)",
               "Activo estratégico (Anexo 01)", "Niveles"])
    for ed, piso, nom, m2, act, niv in AMBIENTES:
        ws.append([ed, piso, 1, nom, m2, act, niv])
    ws = wb.create_sheet("Obras_Exteriores")
    ws.append(["Naturaleza (1=construcción)", "Obra", "Metrado", "Unidad", "Activo (Anexo 02)", "Niveles", "CU directo (S/)"])
    for n, um, q, cu, act in EXTERIORES:
        ws.append([1, n, q, um, act, "P", cu])
    ws.append([])
    ws.append(["Obras provisionales, trabajos preliminares, seguridad y salud (tipo de activo: otros)"])
    ws.append(["Naturaleza", "Actividad", "Metrado", "Unidad", "Tipo de activo", "Niveles", "CU directo (S/)"])
    for n, um, q, cu in PROVISIONALES:
        ws.append([5 if n.startswith("Demolición") else 1, n, q, um, "otros", "P", cu])
    ws.append([])
    ws.append(["Obras de contingencia"])
    ws.append(["Actividad", "Cantidad", "Unidad física", "Metrado", "Unidad de medida", "Niveles", "CU directo (S/)"])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, cant, und, m, um, "P", cu])
    ws = wb.create_sheet("Mobiliario_Equipo")
    ws.append(["Tipo de ambiente", "Artículo", "¿Activo estratégico?", "M/E", "N° ambientes", "Cantidad por ambiente",
               "Precio unitario con IGV (S/)"])
    for f in MOB_EQ:
        ws.append(list(f))
    ws = wb.create_sheet("Cronograma")
    ws.append(["Concepto", "Dato"])
    ws.append(["Fecha de inicio de ejecución", "abril de 2027"])  # conflicto a propósito con el Word (marzo)
    ws.append(["Tipo de periodo", "meses"])
    ws.append(["Número de periodos", N_PERIODOS])
    ws.append(["Fecha de inicio de operaciones", "marzo de 2029"])
    for w in wb.worksheets:
        for col in "ABCDEFGH":
            w.column_dimensions[col].width = 24
        for c in w[2 if w.title == "Resumen" else 1]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "Anexo_Datos_IE_82987.xlsx")


def rangos_meses():
    out, ini = [], 1
    for f, m in FASES:
        out.append((f, ini, ini + m - 1))
        ini += m
    return out


def leeme():
    return f"""CASO DE PRUEBA FICTICIO - FTE EBR - {IE}, caserío La Chilca, Utco, Celendín, Cajamarca
Código de local: 104333 (real, del Padron_web: Primaria, código modular 0518001; todo lo demás es inventado)

Archivos (súbelos a la pestaña Archivos de un proyecto NUEVO):
  01  PDF   Diagnóstico y datos generales + logo y CROQUIS (decorativos)
  02  XLSX  Matrícula por grado exportada del SIAGIE, 2021-2025
  03  PDF   Estudio de mercado: MATRÍCULA HISTÓRICA como CAPTURA (imagen); balance y tamaño en texto
  04  PDF   Topografía, mecánica de suelos y peligros (sierra: heladas, lluvias, deslizamientos)
  05  PDF   Infraestructura, servicios y predio: SERVICIOS BÁSICOS y ACTIVOS EXISTENTES solo como IMÁGENES escaneadas,
            y una foto decorativa
  06  JPG   Foto de celular de la página de peligros del 04
  07  PDF   MIXTO: oficio de la UGEL con texto + PARTIDA REGISTRAL ESCANEADA (número, oficina y área solo en la imagen)
  08  WORD  Planteamiento, costos, cronograma, O&M, evaluación, ejecución, financiamiento, consultora y responsables
  09  PDF   Sustento de costos de los anexos
  10  PDF   TOTALMENTE ESCANEADO: acta de compromiso de O&M de la UGEL (el número del acta solo está ahí)
  Anexo_Datos_IE_82987.xlsx  resumen, presupuesto, edificaciones, programa arquitectónico, obras exteriores,
                             mobiliario y cronograma

Qué debería pasar:
  - H100 = 104333: las fórmulas llenan ubigeo 060311, I.E. 82987 y código modular 0518001. Altitud 2890.
  - 1.3 Naturaleza = AMPLIACIÓN Y MEJORAMIENTO; 4.1 servicio de Educación PRIMARIA, brecha de CALIDAD y de COBERTURA.
  - Sección 3: Gobierno Regional, Gobierno Regional de Cajamarca (OPMI, UF y UEI regionales).
  - 8.1 (solo en la IMAGEN del 05): agua y electricidad con red; desagüe sin red: (2) Biodigestor; internet, alumbrado
    y residuos sin red; gas: (1) Balón de Gas.
  - 8.2.4 (solo en la IMAGEN del 05): aulas de primaria 6 existentes, 3 no requieren intervención, 3 a demoler;
    administración 1 a demoler; cocina 1 a demoler; SS.HH. 1 a demoler.
  - 8.3: sismos Medio, heladas Alto (afectó), lluvias intensas Alto (afectó), deslizamientos Alto (afectó, el de mayor
    afectación), huaycos Medio, sequías Bajo; El Niño = No.
  - 9: predio inscrito a favor del MINEDU = Sí, saneado = Sí, arreglos = No.
    De la IMAGEN del 07: partida N° 02113456, Zona Registral N° II - Sede Chiclayo / Oficina Registral de Cajamarca,
    área inscrita 3,250.00 m2. Área del levantamiento topográfico: 3,212.40 m2.
  - 14.2.2 (primaria): demanda por grado; oferta optimizada 0 en 1°-3° y 30 en 4°-6°.
  - 14.4 primaria: capacidad actual {MAT_2025}, {AULAS_OPT} aulas optimizadas de {MAX_AULA}, {sum(SECC.values())} aulas con proyecto de {MAX_AULA}.
  - 15.1 NIVEL PRIMARIA (filas 647-651, NO las de secundaria): aulas optimizadas 0,0,0,1,1,1; máximo 30;
    secciones {", ".join(str(SECC[g]) for g in GRADOS)}.
  - 15.2: fases {", ".join(f"{f.lower()} {a}-{b}" for f, a, b in rangos_meses())};
    mobiliario y equipo en los meses {MOB_MESES}. Tipo de periodo = meses ({N_PERIODOS}).
  - 18.4: UGEL Celendín; del acta ESCANEADA (10): Acta de compromiso N° 027-2026-GR.CAJ/DRE/UGEL-C.
  - 19: expediente técnico POR CONTRATA (K975) y obra POR CONTRATA (M975).
  - 20: Recursos ordinarios; 21.1: Administración indirecta (por contrata).
  - 21.2: DNI 04512378, 07894512 y 41236587 deben verse con el cero inicial.
  - 21.3: Consultores Andinos S.A.C., RUC 20601234571, contrato 045-2026-GR.CAJ/GRI, 15/07/2026.

Anexos:
  - Anexo 01: fuente y fecha (30/09/2026), GG 0.12 / utilidad 0.08 / IGV 0.18 y costo unitario total de {len(CU_DIRECTO)} activos.
  - Anexo 02: {len(EDIFICACIONES)} edificaciones de 1 piso, {len(AMBIENTES)} ambientes, {len(EXTERIORES)} obras exteriores,
    {len(PROVISIONALES)} provisionales (una es demolición) y 1 de contingencia.
  - Anexo 03: {len(KITS)} kits (incluye cocina), {len(MOB_EQ)} artículos de mobiliario y equipo, transporte {TRANSPORTE}.
  - Anexo 05: tasa 0.08, factor de inversión {FC_PS}, valor residual {VR}, factor de O&M {FC_OM} (ambas alternativas).

Conflictos puestos a propósito (la revisión debería mostrarlos):
  - Población afectada (7.1): {NOMINA_MARZO_2025} (doc 01, nómina de marzo) vs {MAT_2025} (SIAGIE de octubre, docs 02, 03 y Excel).
    Debe quedar primero {MAT_2025}, que tiene más respaldo aunque cada documento lo diga con otras palabras.
  - Inicio de la ejecución: marzo de 2027 (Word 08) vs abril de 2027 (Excel): el "Cronograma del proyecto" debe ofrecer
    los dos y la fecha de 16.2 debe seguir al elegido.
  - Área: 3,212.40 m2 (topografía) vs 3,250.00 m2 inscrita (IMAGEN del 07): van en celdas distintas (9.1 y 9.2),
    las dos deben llenarse.

Montos: costo total alternativa 1 S/ {miles(C1['total'])} · alternativa 2 S/ {miles(C2['total'])}
"""


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02_excel, doc03, doc04, doc05, doc06_foto, doc07_mixto, doc08_word, doc09, doc10_escaneado, excel):
        f()
    (SALIDA / "LEEME.txt").write_text(leeme(), encoding="utf-8")
    print(f"Secciones {SECC} · aulas nuevas {NUEVAS} · beneficiarios {BENEF} · ambientes {len(AMBIENTES)}")
    print(f"Costo total Alt1 S/ {miles(C1['total'])} · Alt2 S/ {miles(C2['total'])} · mant con proyecto {miles(MANT_CON)}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>8}  {p.name}")
