"""Cuarto caso de prueba FICTICIO de la FTE EBR: I.E. "José Carlos Mariátegui Lachira", Monte Castillo, Catacaos, Piura.

Distinto de Tinta, Quinua y Soritor, para recorrer otras ramas de la ficha:
  - solo SECUNDARIA (1° a 5°); MEJORAMIENTO (sin ampliación): brecha de CALIDAD solamente;
  - GOBIERNO LOCAL (Municipalidad Distrital de Catacaos): OPMI, UF y UEI municipales;
  - modalidad MIXTA: expediente técnico por contrata y obra por ADMINISTRACIÓN DIRECTA; FTE elaborada por la propia
    UF (sin consultora); fuente: RECURSOS DETERMINADOS; utilidad 0 (administración directa);
  - costa norte: lluvias intensas y El Niño costero (2017, 2023), inundación por desborde del río Piura;
  - una edificación de DOS PISOS (con escalera) y otra de un piso; mobiliario con meses propios en el cronograma;
  - predio inscrito a favor del GORE Piura con afectación en uso a favor de la I.E. (no está a nombre del MINEDU).

Prueba sobre todo los PDF CON IMÁGENES:
  - 01: croquis del área de influencia y logo (imágenes decorativas; los datos también están en el texto);
  - 03: la matrícula histórica va como captura de pantalla de ESCALE (imagen) - también está en el Excel 02;
  - 05: fotos de las aulas (decorativas) y la tabla de ACTIVOS EXISTENTES como imagen pegada (solo está ahí);
  - 07: PDF MIXTO: página 1 con texto (oficio) y página 2 con la partida registral escaneada (solo está ahí);
  - 06: foto de celular (JPG) de la página de peligros del 04.
Trae tres conflictos a propósito (área del terreno, matrícula 2025 y fecha de inicio), anotados en LEEME.txt.

El código de local 413618 es real (Padron_web: I.E. José Carlos Mariátegui Lachira, Secundaria, Monte Castillo, Catacaos,
código modular 0635615) para que las fórmulas de la ficha completen ubigeo, I.E. y códigos modulares; lo demás es inventado.
Uso:  python pruebas/fte-ebr/generar_caso_catacaos.py  ->  pruebas/fte-ebr/caso-catacaos/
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

SALIDA = Path(__file__).resolve().parent / "caso-catacaos"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
IE = "I.E. \"José Carlos Mariátegui Lachira\""
PIE = "I.E. José Carlos Mariátegui Lachira - Monte Castillo, Catacaos, Piura"
PROYECTO = ("MEJORAMIENTO DEL SERVICIO DE EDUCACIÓN SECUNDARIA DE LA INSTITUCIÓN EDUCATIVA JOSÉ CARLOS MARIÁTEGUI LACHIRA "
            "DEL CENTRO POBLADO MONTE CASTILLO, DISTRITO DE CATACAOS, PROVINCIA DE PIURA, DEPARTAMENTO DE PIURA")
random.seed(413618)

# ---------------------------------------------------------------- demanda y tamaño
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
GRADOS = ["1er Grado", "2do Grado", "3er Grado", "4to Grado", "5to Grado"]
MATRICULA = {
    "1er Grado": [62, 64, 63, 65, 66],
    "2do Grado": [60, 61, 64, 63, 65],
    "3er Grado": [61, 60, 62, 65, 67],
    "4to Grado": [58, 61, 60, 62, 64],
    "5to Grado": [57, 58, 61, 60, 63],
}
NOMINA_MARZO_2025 = 318  # nómina de inicio de año (doc 01): conflicto a propósito con el SIAGIE de octubre
TASA = 0.002
MAX_AULA = 35
HORIZONTE = 10
AULAS_EXIST = 10  # 6 de adobe (1985) + 4 de concreto (2010)
AULAS_OPT = 4  # las de concreto: se asignan a 1° y 2°
OFERTA_OPT = {"1er Grado": 2, "2do Grado": 2, "3er Grado": 0, "4to Grado": 0, "5to Grado": 0}  # aulas


def total(i):
    return sum(v[i] for v in MATRICULA.values())


MAT_2025 = total(-1)
PROY = {g: [round(MATRICULA[g][-1] * (1 + TASA) ** t) for t in range(HORIZONTE + 1)] for g in GRADOS}
SECC = {g: max(1, math.ceil(max(PROY[g]) / MAX_AULA)) for g in GRADOS}
NUEVAS = sum(SECC.values()) - AULAS_OPT  # reposición de las 6 aulas de adobe (no aumenta la capacidad)
BENEF = MAT_2025
POB_12_16 = 418  # adolescentes de 12 a 16 años en el área de influencia (2025)

# ---------------------------------------------------------------- programa arquitectónico (Anexo 2)
EDIFICACIONES = [  # (N°, nombre, pisos, niveles)
    (1, "Pabellón A - Aulas de secundaria (dos pisos)", 2, "S"),
    (2, "Pabellón B - Laboratorio, AIP, biblioteca y dirección", 1, "S"),
]
CU_DIRECTO = {  # S/ por m2, costo directo, precios de Piura
    "Aula de Educación Secundaria": 2180,
    "Laboratorios y/o Talleres (Laboratorio y/o taller pesado)": 2460,
    "Aula de Innovación Pedagógica": 2390,
    "Biblioteca Escolar": 2350,
    "Espacios de circulación interior (escalera)": 3120,
    "Ambiente de Administración y/o Gestión Pedagógica": 2290,
    "Depósito": 1940,
    "SS.HH. y/o vestidores (SS.HH.)": 3380,
}
AMBIENTES = []  # (edificación, piso, nombre, m2, activo, niveles)
for _i in range(NUEVAS):
    AMBIENTES.append((1, 1 if _i < 3 else 2, f"Aula de secundaria {_i + 1}", 56, "Aula de Educación Secundaria", "S"))
AMBIENTES += [
    (1, 1, "SS.HH. estudiantes - piso 1", 24, "SS.HH. y/o vestidores (SS.HH.)", "S"),
    (1, 2, "SS.HH. estudiantes - piso 2", 24, "SS.HH. y/o vestidores (SS.HH.)", "S"),
    (1, 1, "Escalera de concreto", 18, "Espacios de circulación interior (escalera)", "S"),
    (2, 1, "Laboratorio de ciencias", 90, "Laboratorios y/o Talleres (Laboratorio y/o taller pesado)", "S"),
    (2, 1, "Aula de innovación pedagógica", 72, "Aula de Innovación Pedagógica", "S"),
    (2, 1, "Biblioteca escolar", 80, "Biblioteca Escolar", "S"),
    (2, 1, "Dirección y sala de docentes", 45, "Ambiente de Administración y/o Gestión Pedagógica", "S"),
    (2, 1, "Depósito de material", 12, "Depósito", "S"),
    (2, 1, "SS.HH. docentes", 10, "SS.HH. y/o vestidores (SS.HH.)", "S"),
]
AMBIENTES.sort(key=lambda a: (a[0], a[1]))
EXTERIORES = [  # (nombre, unidad, metrado, CU directo, activo del Anexo 02)
    ("Losa deportiva multiuso de concreto", "m2", 608, 145, "Espacios Deportivos - sin cobertura"),
    ("Cerco perimétrico de albañilería con portada", "ml", 282, 395, "Cercos y/o Portadas"),
    ("Patio cívico y veredas", "m2", 520, 118, "Espacios Exteriores"),
    ("Cisterna de 15 m3 y tanque elevado", "glb", 1, 42800, "Instalaciones exteriores de Servicios Básicos"),
    ("Drenaje pluvial con cunetas y rejillas", "ml", 140, 210, "Instalaciones exteriores de Servicios Básicos"),
]
PROVISIONALES = [  # (nombre, unidad, metrado, CU directo)
    ("Cartel de obra 7.20 x 3.60 m", "und", 1, 3900),
    ("Almacén, oficina y caseta de guardianía", "glb", 1, 14500),
    ("Demolición de 6 aulas de adobe y laboratorio existente", "m2", 430, 34),
    ("Trazo, nivelación y replanteo", "m2", 4815.6, 1.4),
    ("Seguridad y salud en obra", "glb", 1, 12800),
]
CONTINGENCIA = [("Módulos prefabricados temporales para aulas", 6, "amb", 336, "m2", 120)]
# Mobiliario y equipo (Anexo 03): (tipo de ambiente, artículo, ¿estratégico?, M/E, n° ambientes, cantidad, precio con IGV)
MOB_EQ = [
    ("Aula de Educación Secundaria", "Mesa unipersonal para secundaria", "Si", "M", NUEVAS, 35, 210),
    ("Aula de Educación Secundaria", "Silla de polipropileno para secundaria", "Si", "M", NUEVAS, 35, 95),
    ("Aula de Educación Secundaria", "Pizarra acrílica 4.80 m", "Si", "M", NUEVAS, 1, 690),
    ("Aula de Educación Secundaria", "Escritorio y silla del docente", "Si", "M", NUEVAS, 1, 920),
    ("Aula de Educación Secundaria", "Proyector multimedia con ecran", "Si", "E", NUEVAS, 1, 2850),
    ("Aula de Innovación Pedagógica", "Mesa para computadora bipersonal", "Si", "M", 1, 15, 480),
    ("Aula de Innovación Pedagógica", "Computadora de escritorio", "Si", "E", 1, 30, 3200),
    ("Aula de Innovación Pedagógica", "Pantalla interactiva de 75 pulgadas", "Si", "E", 1, 1, 14900),
    ("Laboratorio", "Mesa de laboratorio con poza y tablero de granito", "Si", "M", 1, 6, 4100),
    ("Laboratorio", "Taburete de laboratorio", "Si", "M", 1, 36, 160),
    ("Laboratorio", "Microscopio binocular", "Si", "E", 1, 12, 1350),
    ("Laboratorio", "Kit de equipos de física y química", "Si", "E", 1, 1, 18500),
    ("Otros Espacios", "Estante metálico para biblioteca", "No", "M", 1, 12, 760),
    ("Otros Espacios", "Mesa de lectura para 6 estudiantes", "No", "M", 1, 6, 980),
    ("Otros Espacios", "Escritorio de dirección y archivadores", "No", "M", 1, 1, 4600),
    ("Otros Espacios", "Computadora e impresora multifuncional para dirección", "No", "E", 1, 1, 4350),
]
KITS = {
    "Kit de Mobiliario de Aula de Educación Secundaria": NUEVAS,
    "Kit de Mobiliario de Aula de Innovación Pedagógica": 1,
    "Kit de Mobiliario de Laboratorio": 1,
    "Kit de Mobiliario de Otros Espacios": 1,
    "Kit de Equipamiento de Aula de Educación Secundaria": NUEVAS,
    "Kit de Equipamiento de Aula de Innovación Pedagógica": 1,
    "Kit de Equipamiento de Laboratorio": 1,
    "Kit de Equipamiento de Otros Espacios": 1,
}
TRANSPORTE = 0.03  # Piura: flete desde Lima por la Panamericana
MOBILIARIO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "M") * (1 + TRANSPORTE) / 1.18, 2)
EQUIPO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "E") * (1 + TRANSPORTE) / 1.18, 2)
INTANGIBLE = 22_000  # capacitación docente en el uso del laboratorio y del AIP
GG, UT, IGV = 0.08, 0.0, 0.18  # obra por administración directa: sin utilidad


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
FACTOR_ALT2 = 1.06  # estructura de acero con muros de drywall termoacústico


def costos(cd_infra):
    infra = con_indirectos(cd_infra)
    mob, eq, intg = round(MOBILIARIO * 1.18, 2), round(EQUIPO * 1.18, 2), round(INTANGIBLE * 1.18, 2)
    comp = infra + mob + eq + intg
    gestion, et, sup, liq = (round(comp * p, 2) for p in (0.025, 0.035, 0.045, 0.005))
    ccc = round((comp + gestion + et + sup + liq) * 0.005, 2)
    return dict(infra=infra, mob=mob, eq=eq, intg=intg, gestion=gestion, et=et, sup=sup, liq=liq, ccc=ccc,
                total=round(comp + gestion + et + sup + liq + ccc, 2))


C1, C2 = costos(CD_INFRA_1), costos(round(CD_INFRA_1 * FACTOR_ALT2, 2))
FC_PS, FC_OM, VR = 0.83, 0.80, 0.05
OP_SIN, MANT_SIN = 512_000, 14_500
OP_CON = 538_000  # un laboratorista y un responsable del AIP
MANT_CON = round(0.011 * C1["infra"] + 0.03 * (MOBILIARIO + EQUIPO), 2)
# Cronograma (meses): el mobiliario y equipo se compra al final de la obra (meses propios)
FASES = [("Contratación del expediente técnico", 2), ("Elaboración del expediente técnico", 4),
         ("Revisión y aprobación del expediente técnico", 1), ("Preparación de la ejecución (adquisiciones)", 1),
         ("Ejecución de la obra", 9), ("Recepción y liquidación", 2)]
N_PERIODOS = sum(m for _, m in FASES)
MOB_MESES = "16-17"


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
        img = ImageChops.multiply(img.convert("L"), papel).rotate(0.5, expand=True, fillcolor=245)
    out = io.BytesIO()
    img.convert("RGB").save(out, "PNG")
    return out.getvalue()


def foto_aula(adobe):
    """Foto sintética de un pabellón (decorativa)."""
    w, h = 900, 560
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h // 2):
        c = 170 + y * 60 // (h // 2)
        d.line([(0, y), (w, y)], fill=(c - 40, c - 10, 235))
    d.rectangle([0, h // 2, w, h], fill=(196, 178, 140))  # suelo arenoso
    muro = (176, 132, 92) if adobe else (214, 214, 206)
    d.rectangle([60, 170, 840, 430], fill=muro)
    d.polygon([(40, 175), (450, 95), (860, 175)], fill=(120, 120, 128) if adobe else (150, 40, 40))
    for x in range(110, 800, 180):
        d.rectangle([x, 220, x + 90, 300], fill=(60, 80, 96))
        d.rectangle([x + 100, 300, x + 150, 430], fill=(92, 60, 40))
    if adobe:
        for _ in range(9):
            x, y = random.randint(80, 820), random.randint(180, 420)
            pts = [(x, y)]
            for _ in range(5):
                x, y = x + random.randint(-14, 14), y + random.randint(6, 16)
                pts.append((x, y))
            d.line(pts, fill=(70, 50, 34), width=3)
        d.rectangle([60, 400, 840, 430], fill=(150, 120, 90))  # humedad en la base
    img = Image.blend(img, Image.effect_noise((w, h), 30).convert("RGB"), 0.08).filter(ImageFilter.GaussianBlur(0.8))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=80)
    return out.getvalue()


def croquis():
    """Croquis del área de influencia (decorativo: los nombres también están en el texto)."""
    w, h = 900, 600
    img = Image.new("RGB", (w, h), (246, 243, 232))
    d = ImageDraw.Draw(img)
    d.line([(0, 470), (250, 430), (520, 470), (900, 400)], fill=(80, 140, 210), width=16)  # río Piura
    d.text((610, 410), "Río Piura", fill=(40, 90, 160), font=fuente(22))
    d.line([(120, 0), (180, 600)], fill=(150, 150, 150), width=10)
    d.text((190, 40), "Carretera Piura - Catacaos", fill=(90, 90, 90), font=fuente(18))
    d.polygon([(300, 120), (720, 90), (780, 330), (330, 360)], outline=(200, 60, 60), width=4)
    d.text((470, 100), "Área de influencia", fill=(200, 60, 60), font=fuente(20))
    for (x, y), n in [((480, 220), "Monte Castillo (I.E.)"), ((360, 300), "Casarana"), ((650, 160), "Pedregal Chico")]:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(30, 30, 30))
        d.text((x + 14, y - 12), n, fill=(20, 20, 20), font=fuente(20))
    d.text((20, 560), "Croquis sin escala - UF Municipalidad Distrital de Catacaos", fill=(90, 90, 90), font=fuente(16))
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def logo():
    img = Image.new("RGB", (220, 220), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, 210, 210], fill=(18, 84, 150))
    d.text((48, 85), "MDC", fill=(255, 255, 255), font=fuente(44))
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
    fondo = Image.new("RGB", (int(img.width * 1.18), int(img.height * 1.1)), (92, 72, 58))  # mesa de madera
    hoja = img.rotate(-3.1, expand=True, fillcolor=(92, 72, 58), resample=Image.BICUBIC)
    fondo.paste(hoja, ((fondo.width - hoja.width) // 2, (fondo.height - hoja.height) // 2))
    g = Image.linear_gradient("L").resize(fondo.size).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sombra = g.point(lambda v: min(255, int(v * 1.5 + 40)))
    fondo = Image.composite(fondo, ImageEnhance.Brightness(fondo).enhance(0.68), sombra)
    fondo = ImageEnhance.Color(fondo.filter(ImageFilter.GaussianBlur(0.8)), ).enhance(0.92)
    fondo.save(destino, quality=74)


# ---------------------------------------------------------------- documentos
def doc01():
    pdf("01_Diagnostico_y_Datos_Generales_IE_Mariategui.pdf", "Diagnóstico y datos generales del proyecto",
        f"{IE} - Municipalidad Distrital de Catacaos - Unidad Formuladora - noviembre 2026", [
            ("img", logo(), 2.2),
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Naturaleza de la intervención", "MEJORAMIENTO (se reponen 6 aulas de adobe y el laboratorio dañados por "
              "El Niño costero; la capacidad de atención no cambia)"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Servicio educativo intervenido", "Educación Secundaria (1° a 5° grado), EBR, turno mañana"],
             ["Función / división / grupo funcional", "22 Educación / 047 Educación Básica / 0105 Educación Secundaria"],
             ["Sector responsable", "Educación"],
             ["Código de local educativo", "413618 (real, del Padron_web; el resto de datos es ficticio)"],
             ["Código modular", "0635615"],
             ["Ubicación", "Centro poblado Monte Castillo, distrito de Catacaos (UBIGEO 200105), provincia y "
              "departamento de Piura"],
             ["Altitud", "27 msnm"],
             ["Coordenadas (WGS84)", "Latitud -5.2806, Longitud -80.7147"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"],
             ["OPMI", "Gobierno Local", "Municipalidad Distrital de Catacaos",
              "Oficina de Programación Multianual de Inversiones de la Municipalidad Distrital de Catacaos",
              "Econ. Rosa Elvira Chunga Sosa (ficticio)"],
             ["UF", "Gobierno Local", "Municipalidad Distrital de Catacaos",
              "Unidad Formuladora - Subgerencia de Estudios y Proyectos", "Ing. César Augusto Yarlequé Ipanaqué (ficticio)"],
             ["UEI", "Gobierno Local", "Municipalidad Distrital de Catacaos",
              "Gerencia de Infraestructura y Desarrollo Urbano", "Ing. Martín Eduardo Sernaqué Pazo (ficticio)"],
             ["UEP", "-", "-", "Municipalidad Distrital de Catacaos (UE 300936)", "-"]],
            "## 3. Brecha que atiende (PMI 2027-2029 de la Municipalidad)",
            [["Indicador", "Espacio geográfico", "Año base", "Valor (%)", "Contribución del proyecto"],
             ["Porcentaje de locales educativos con el servicio de educación secundaria con capacidad instalada "
              "inadecuada", "Distrito", "2025", "61.40", "1 (un local educativo)"]],
            "Tipo de brecha: solo brecha de CALIDAD. No hay brecha de cobertura: la I.E. atiende a todos los "
            "adolescentes del área de influencia que se matriculan y la capacidad no se amplía.",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito", "UBIGEO"],
             ["1", "Monte Castillo", "Piura", "Piura", "Catacaos", "200105"],
             ["2", "Casarana", "Piura", "Piura", "Catacaos", "200105"],
             ["3", "Pedregal Chico", "Piura", "Piura", "Catacaos", "200105"]],
            ("img", croquis(), 14),
            "~~ Figura 1. Croquis del área de influencia (sin escala).",
            "Área de influencia: centros poblados Monte Castillo, Casarana y Pedregal Chico, en la margen izquierda del "
            "río Piura, a 6 km de la ciudad de Catacaos por la carretera Piura - Catacaos - La Arena.",
            "## 5. Población afectada",
            # Conflicto a propósito: la nómina de marzo (318) frente al SIAGIE de octubre (archivo 02).
            f"Población afectada: {NOMINA_MARZO_2025} estudiantes de secundaria (nómina de matrícula a marzo de 2025), "
            "17 docentes, 1 auxiliar de educación y el director.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"],
             ["Estudiantes de 1° a 5° de secundaria", "Local", "I.E. José Carlos Mariátegui Lachira", "Beneficiario",
              "Aulas seguras que no se inunden", "Asistencia y cuidado de la infraestructura"],
             ["Padres de familia (APAFA)", "Local", "APAFA de la I.E.", "Cooperante",
              "Que sus hijos no pierdan clases en temporada de lluvias", "Vigilancia y faenas de limpieza"],
             ["Municipalidad Distrital de Catacaos", "Local", "Municipalidad Distrital de Catacaos", "Cooperante",
              "Cerrar la brecha de infraestructura educativa", "Formulación, financiamiento y ejecución de la obra"],
             ["UGEL Piura", "Regional", "Gobierno Regional de Piura", "Cooperante", "Mejorar los logros de aprendizaje",
              "Operación y mantenimiento; plazas de laboratorista y del AIP"],
             ["EPS Grau S.A.", "Regional", "EPS Grau S.A.", "Cooperante", "Usuarios con conexión formal",
              "Factibilidad de agua y alcantarillado"]],
        ])


def doc02_excel():
    """Exportación del SIAGIE en Excel: matrícula por año, grado y sección."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Matricula"
    ws.append([AVISO])
    ws.append(["Reporte de matrícula por sección - SIAGIE - corte al 31/10 de cada año - código modular 0635615 - "
               "código de local 413618"])
    ws.append(["Año", "Nivel", "Grado", "Sección", "Turno", "Matriculados", "Hombres", "Mujeres"])
    for i, anio in enumerate(ANIOS_HIST):
        for g in GRADOS:
            n = MATRICULA[g][i]
            a = n // 2 + n % 2
            for sec, cant in zip("AB", (a, n - a)):
                h = cant // 2 + random.choice((0, 1))
                ws.append([anio, "Secundaria", g, sec, "Mañana", cant, h, cant - h])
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
    pdf("03_Estudio_de_Mercado_Demanda_Oferta_Secundaria.pdf", "Estudio de mercado: demanda, oferta y tamaño",
        f"{IE} - Unidad Formuladora de la Municipalidad Distrital de Catacaos", [
            "## 1. Fuentes, metodología y supuestos",
            f"Fuentes: SIAGIE (matrícula 2021-2025, archivo 02), ESCALE e INEI (población estimada de 12 a 16 años). "
            f"Horizonte de evaluación: {HORIZONTE} años. La demanda crece {TASA * 100:.1f} % anual (población de 12 a 16 "
            f"años casi estable). Máximo {MAX_AULA} estudiantes por aula (norma técnica de secundaria). Un solo turno "
            "(mañana). Las secciones se calculan con el año de mayor demanda, por grado.",
            "## 2. Población de referencia",
            [["Concepto", "Adolescentes de 12 a 16 años (2025)"],
             ["Población del área de influencia", POB_12_16],
             ["Matriculados en la I.E. (SIAGIE, octubre)", MAT_2025],
             ["Matriculados en otras I.E. de Catacaos", POB_12_16 - MAT_2025]],
            "## 3. Matrícula histórica",
            "La tabla siguiente es una captura del portal ESCALE del MINEDU:",
            ("img", tabla_como_imagen("ESCALE - Matrícula por grado - código modular 0635615", hist, gris=False), 15),
            "## 4. Balance oferta - demanda (secundaria)", balance,
            "La oferta optimizada son las 4 aulas de concreto de 2010, que no requieren intervención: 2 se asignan a "
            "1er grado y 2 a 2do grado. Las 6 aulas de adobe se demuelen y no cuentan como oferta.",
            "## 5. Tamaño",
            [["Concepto"] + GRADOS + ["Total"],
             ["Aulas optimizadas"] + [OFERTA_OPT[g] for g in GRADOS] + [AULAS_OPT],
             ["Máximo de estudiantes por aula"] + [MAX_AULA] * 5 + ["-"],
             ["Secciones turno mañana (año de mayor demanda)"] + [SECC[g] for g in GRADOS] + [sum(SECC.values())],
             ["Aulas a reponer"] + [SECC[g] - OFERTA_OPT[g] for g in GRADOS] + [NUEVAS]],
            f"Beneficiarios directos: {BENEF} estudiantes de Educación Secundaria, unidad de medida: estudiantes "
            "(matrícula SIAGIE 2025). Inicial, primaria y básica alternativa: 0.",
        ])


def doc04(destino=None):
    return pdf("04_Topografia_Suelos_y_Peligros.pdf", "Estudio de topografía, mecánica de suelos y peligros",
               f"{IE} - Informe técnico N° 018-2026-SGEP-MDC", [
                   "## 1. Levantamiento topográfico (Terreno 01)",
                   [["Campo", "Dato"],
                    ["¿Se adjunta estudio topográfico?", "Sí, con plano perimétrico y curvas de nivel cada 0.20 m"],
                    ["Área del terreno (levantamiento topográfico)", "4,815.60 m2"],
                    ["Área útil", "4,602.00 m2 (se descuenta el retiro municipal sobre la carretera)"],
                    ["Perímetro", "282.40 m"],
                    ["Forma del terreno", "Rectangular"],
                    ["Pendiente promedio", "1 % (plano); el terreno está 0.40 m por debajo de la carretera"],
                    ["Cota", "27 msnm"]],
                   "## 2. Mecánica de suelos",
                   [["Campo", "Dato"],
                    ["¿Se adjunta informe de mecánica de suelos?", "Sí (5 calicatas a 3.0 m)"],
                    ["Tipo de suelo", "Arena limosa (SM), medianamente densa"],
                    ["Capacidad portante admisible", "1.05 kg/cm2 a 1.80 m de profundidad"],
                    ["Nivel freático", "A 3.10 m (sube en años de El Niño)"],
                    ["Recomendación", "Platea o zapatas conectadas; elevar el piso terminado 0.60 m sobre la "
                     "carretera; sales agresivas moderadas: cemento tipo MS"]],
                   "## 3. Peligros identificados",
                   [["Peligro", "¿Existe?", "Nivel", "¿Antecedentes?", "Año del último evento", "¿Afectó al local?"],
                    ["Sismos", "Sí", "Alto", "Sí", "2021", "No"],
                    ["Lluvias intensas (El Niño costero)", "Sí", "Muy Alto", "Sí", "2023", "Sí"],
                    ["Inundaciones (desborde del río Piura)", "Sí", "Alto", "Sí", "2017", "Sí"],
                    ["Sequías", "Sí", "Medio", "Sí", "2020", "No"],
                    ["Tsunamis", "No", "-", "-", "-", "-"],
                    ["Heladas", "No", "-", "-", "-", "-"],
                    ["Huaycos", "No", "-", "-", "-", "-"],
                    ["Deslizamientos", "No", "-", "-", "-", "-"]],
                   "El local fue afectado por El Niño costero de 2017: el desborde del río Piura dejó 0.80 m de agua en las "
                   "aulas de adobe durante 9 días y colapsó el laboratorio. En 2023 (ciclón Yaku) se perdieron 3 semanas "
                   "de clases. El riesgo se puede mitigar elevando el nivel de piso y con drenaje pluvial.",
               ], destino)


def doc05():
    activos = [["Activo", "Total existente", "No requieren intervención", "Requieren demolición", "Comentario"],
               ["Aula de Educación Secundaria", AULAS_EXIST, AULAS_OPT, AULAS_EXIST - AULAS_OPT,
                "6 de adobe (1985) con fisuras y humedad; 4 de concreto (2010) en buen estado"],
               ["Laboratorios y/o Talleres", 1, 0, 1, "Laboratorio de adobe colapsado en 2017"],
               ["Biblioteca Escolar", 0, 0, 0, "Funciona en un aula"],
               ["Aula de Innovación Pedagógica", 0, 0, 0, "No existe"],
               ["SS.HH. y/o Vestidores", 2, 0, 2, "Pozo séptico colmatado; se conectan a la red"],
               ["Ambiente de Administración y/o Gestión Pedagógica", 1, 1, 0, "Dirección de concreto, se mantiene"]]
    pdf("05_Infraestructura_Servicios_y_Predio.pdf", "Diagnóstico de infraestructura, servicios y predio",
        f"{IE} - visita de campo del 14/10/2026", [
            "## 1. Servicios básicos",
            [["Servicio", "¿Red pública?", "Si no: cómo se abastece", "Comentario"],
             ["Agua", "Sí", "-", "EPS Grau; servicio de 6 a 10 de la mañana, sin cisterna"],
             ["Desagüe", "Sí", "-", "Conexión a la red de EPS Grau desde 2019; los SS.HH. aún usan pozo séptico"],
             ["Electricidad", "Sí", "-", "Enosa; tablero sin interruptores diferenciales"],
             ["Alumbrado público", "Sí", "-", "-"],
             ["Telefonía", "Sí", "-", "-"],
             ["Internet", "Sí", "-", "Fibra óptica de 100 Mbps contratada por la APAFA"],
             ["Gestión de residuos sólidos", "Sí", "-", "Recolección municipal lunes, miércoles y viernes"],
             ["Gas natural", "No", "(1) Balón de Gas", "Para el laboratorio"]],
            "## 2. Condición de la infraestructura",
            [["Especialidad", "Descripción"],
             ["Arquitectura", "6 aulas de adobe (1985) con techo de calamina, fisuras y humedad hasta 0.80 m; 4 aulas de "
              "concreto (2010) en buen estado; el piso del local está por debajo de la carretera y se inunda."],
             ["Estructuras", "Muros de adobe con fisuras diagonales y erosión en la base: no son reforzables, demoler."],
             ["Instalaciones eléctricas", "Tablero sin diferenciales y cableado expuesto en las aulas de adobe."],
             ["Instalaciones sanitarias", "2 baterías de SS.HH. con pozo séptico colmatado."]],
            ("img", foto_aula(adobe=True), 11),
            "~~ Foto 1. Pabellón de aulas de adobe (1985): fisuras y humedad en la base.",
            ("img", foto_aula(adobe=False), 11),
            "~~ Foto 2. Pabellón de aulas de concreto (2010): no requiere intervención.",
            "## 3. Activos existentes",
            "Cuadro levantado en la visita de campo (escaneado de la ficha de campo firmada por el director):",
            ("img", tabla_como_imagen("Ficha de campo - Activos existentes", activos), 16.5),
            "Activos complementarios: cerco perimétrico (sí existe, de adobe, se demuele y se construye uno nuevo), "
            "losa deportiva (no existe), espacios exteriores (patio de tierra, se interviene), instalaciones exteriores "
            "de servicios básicos (sin cisterna ni drenaje, se interviene).",
            "## 4. Predio (Predio 01)",
            [["Campo", "Dato"],
             ["¿Inscrito a favor del MINEDU?", "No"],
             ["Titular registral", "Gobierno Regional de Piura"],
             ["Acto a favor de la I.E.", "Afectación en uso permanente a favor de la I.E. (inscrita)"],
             ["¿Se requieren arreglos institucionales?", "No: la afectación en uso está vigente y permite la inversión"],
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
    """PDF mixto: página 1 con texto (oficio de remisión) y página 2 con la partida escaneada (solo imagen)."""
    tmp_oficio, tmp_partida = SALIDA / "_tmp07a.pdf", SALIDA / "_tmp07b.pdf"
    pdf("_tmp07a.pdf", "OFICIO N° 0412-2026-GRP-ORA-OPSAL", "Piura, 03 de noviembre de 2026", [
        "Señor: Ing. César Augusto Yarlequé Ipanaqué, responsable de la Unidad Formuladora de la Municipalidad "
        "Distrital de Catacaos (ficticio).",
        "Asunto: remite copia literal de la partida del local de la I.E. José Carlos Mariátegui Lachira.",
        "Tengo el agrado de dirigirme a usted para remitirle, en la página siguiente, la copia literal de la partida "
        "registral del predio donde funciona la I.E. José Carlos Mariátegui Lachira del centro poblado Monte Castillo, "
        "solicitada para la formulación del proyecto de inversión. El predio es de titularidad del Gobierno Regional de "
        "Piura y se encuentra afectado en uso, en forma permanente, a favor de la institución educativa. No existe "
        "inconveniente para que la Municipalidad ejecute la inversión en el predio.",
        "Atentamente,",
        "Abog. Lucía Fernanda Ramírez Vilela (ficticio) - Oficina de Patrimonio y Saneamiento Legal, Gobierno Regional de Piura",
    ], tmp_oficio)
    pdf("_tmp07b.pdf", "Copia literal de partida registral", "Publicidad N° 2026-7710452 (ficticio) - SUNARP", [
        "## Zona Registral N° I - Sede Piura - Oficina Registral de Piura",
        [["Campo", "Dato"],
         ["Partida electrónica", "N° 11098765"],
         ["Ubicación", "Centro poblado Monte Castillo s/n, Catacaos, Piura"],
         ["Titular", "Gobierno Regional de Piura"],
         ["Área inscrita", "4,850.00 m2"],
         ["Perímetro inscrito", "284.00 ml"],
         ["Asiento B00001", "Inmatriculación a favor del Gobierno Regional de Piura"],
         ["Asiento D00001", "Afectación en uso permanente a favor de la I.E. José Carlos Mariátegui Lachira"],
         ["Cargas y gravámenes", "Ninguno"]],
        "Se expide a solicitud del Gobierno Regional de Piura.",
    ], tmp_partida)
    pix = fitz.open(tmp_partida)[0].get_pixmap(dpi=110, colorspace=fitz.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).rotate(0.7, expand=False, fillcolor=255)
    papel = Image.effect_noise(img.size, 22).point(lambda v: 255 if v > 110 else 224)
    img = ImageChops.multiply(img.convert("L"), papel)
    tmp_partida.unlink()
    out = fitz.open(tmp_oficio)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=70)
    page = out.new_page(width=A4[0], height=A4[1])
    page.insert_image(page.rect, stream=buf.getvalue())
    out.save(SALIDA / "07_Oficio_GORE_y_Partida_registral_ESCANEADA.pdf")
    out.close()
    tmp_oficio.unlink()


def doc08_word(inicio="abril de 2027"):
    vacs1, vacs2 = round(C1["total"] * FC_PS, 2), round(C2["total"] * FC_PS, 2)
    d = word()
    d.add_heading("Planteamiento técnico, costos, cronograma y evaluación social", level=1)
    d.add_paragraph(f"{IE} - Unidad Formuladora de la Municipalidad Distrital de Catacaos")
    d.add_heading("1. Problema, causas y medios", level=2)
    d.add_paragraph("Problema central: los estudiantes de secundaria de la I.E. José Carlos Mariátegui Lachira reciben el "
                    "servicio educativo en condiciones inadecuadas y con riesgo frente a lluvias e inundaciones.")
    word_tabla(d, [["Causa directa", "¿Aplica?"],
                   ["Insuficiente e inadecuada infraestructura educativa", "Sí"],
                   ["Alto riesgo de la integridad física de los alumnos y personal", "Sí"],
                   ["Insuficiente e inadecuado mobiliario educativo", "Sí"],
                   ["Insuficiente e inadecuado equipo educativo", "Sí"],
                   ["Bajo nivel del servicio educativo", "Sí"],
                   ["Baja cobertura del servicio educativo", "No (no hay brecha de cobertura)"]])
    d.add_paragraph("Los medios fundamentales son las causas en positivo; no incluye el incremento de la cobertura.")
    d.add_heading("2. Alternativas", level=2)
    d.add_paragraph("Alternativa 1 (recomendada): pabellón A de dos pisos de concreto armado y albañilería con losa "
                    "aligerada, y pabellón B de un piso; piso terminado elevado 0.60 m. Alternativa 2: estructura de acero "
                    f"con muros de drywall termoacústico (infraestructura {round((FACTOR_ALT2 - 1) * 100)} % más cara).")
    d.add_heading("3. Costos de inversión a precios de mercado (S/)", level=2)
    filas = [["Componente", "Alternativa 1", "Alternativa 2"]]
    for k, n in [("infra", "Infraestructura (GG 8 %, sin utilidad por administración directa, IGV)"),
                 ("mob", "Mobiliario (inc. IGV)"), ("eq", "Equipo (inc. IGV)"),
                 ("intg", "Intangibles: capacitación docente (inc. IGV)"),
                 ("gestion", "Gestión del proyecto (2.5 %)"), ("et", "Expediente técnico (3.5 %)"),
                 ("sup", "Supervisión (4.5 %)"), ("liq", "Liquidación (0.5 %)"), ("ccc", "Control concurrente (0.5 %)"),
                 ("total", "COSTO TOTAL DE INVERSIÓN")]:
        filas.append([n, miles(C1[k]), miles(C2[k])])
    word_tabla(d, filas)
    d.add_heading("4. Cronograma (Alternativa 1)", level=2)
    # Conflicto a propósito: el Excel de anexos dice mayo de 2027.
    d.add_paragraph(f"Fecha prevista de inicio de la ejecución: {inicio}. Tipo de periodo: meses. Número de periodos: "
                    f"{N_PERIODOS}. Obras civiles definitivas: 9 periodos; obras de contingencia: 10 periodos (los módulos "
                    "temporales se instalan un mes antes de demoler).")
    word_tabla(d, [["Fase", "Meses"]] + [[f, m] for f, m in FASES])
    d.add_paragraph(f"El mobiliario y el equipamiento se adquieren e instalan en los meses {MOB_MESES} del cronograma, "
                    "al final de la obra.")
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
                   ["Modalidad de ejecución de la obra", "Administración directa (la Municipalidad, con su maquinaria y "
                    "personal de obra)"],
                   ["Fuente de financiamiento", "Recursos determinados (canon y sobrecanon petrolero)"],
                   ["¿Aporte de los beneficiarios?", "No. Financiado íntegramente con recursos públicos"],
                   ["Unidad ejecutora presupuestal que asume la operación y mantenimiento", "UGEL Piura"],
                   ["Órgano técnico responsable de la O&M", "UGEL Piura - Acta de compromiso N° 114-2026-UGEL-P (ficticio)"],
                   ["Modalidad de elaboración de la FTE", "Administración directa (la propia Unidad Formuladora)"]])
    d.add_paragraph("Profesionales responsables de la formulación (personal de la Unidad Formuladora):")
    word_tabla(d, [["Profesional", "DNI", "Especialidad", "Colegiatura"],
                   ["Ing. César Augusto Yarlequé Ipanaqué", "02870011", "Ingeniero Civil", "CIP 104552"],
                   ["Arq. Diana Carolina Zapata Ruiz", "02870012", "Arquitecto", "CAP 21503"],
                   ["Econ. Luis Fernando Nima Querevalú", "02870013", "Economista", "CEP 03318"]])
    d.add_paragraph("La FTE fue elaborada por la propia UF: no hubo consultora.")
    d.add_heading("8. Conclusión", level=2)
    d.add_paragraph("Resultado: VIABLE. El predio está afectado en uso a favor de la I.E. y la afectación permite la "
                    "inversión; la UGEL Piura se compromete a la operación y el mantenimiento.")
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
        f"{IE} - Unidad Formuladora de la Municipalidad Distrital de Catacaos - noviembre 2026", [
            "## 1. Costos unitarios referenciales (Anexo 01)",
            "Fuente de los costos unitarios: presupuestos de obras de la Municipalidad liquidadas en 2025 y cotizaciones "
            "de insumos en Piura. Fecha de actualización de los costos unitarios: 31/10/2026.",
            [["Concepto", "Porcentaje"], ["Gastos generales", "8 %"],
             ["Utilidad", "0 % (obra por administración directa)"], ["IGV", "18 %"]],
            filas_cu,
            "## 2. Edificaciones de la propuesta (Anexo 02)",
            f"La propuesta tiene {len(EDIFICACIONES)} edificaciones: el pabellón A de dos pisos (aulas en el 1er y 2do piso "
            "y escalera) y el pabellón B de un piso. El detalle de ambientes está en el Excel de anexos.",
            [["N°", "Edificación", "Pisos", "Niveles"]] + [[e[0], e[1], e[2], e[3]] for e in EDIFICACIONES],
            "Obras exteriores (naturaleza (1) construcción, nivel S): losa deportiva, cerco con portada, patio cívico, "
            "cisterna con tanque elevado y drenaje pluvial. Contingencia: módulos prefabricados temporales para 6 aulas.",
            "## 3. Mobiliario y equipamiento (Anexo 03)",
            f"Precios con IGV puestos en Lima. Transporte y embalaje hasta Catacaos: {round(TRANSPORTE * 100)} % del costo "
            "del mobiliario y equipo.",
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


def excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Resumen"
    ws.append([AVISO])
    ws.append(["Concepto", "Dato"])
    for fila in [("Código de local", "413618"), ("Código modular", "0635615"), ("Nivel", "Secundaria"),
                 ("Matrícula 2025 (SIAGIE)", MAT_2025), ("Aulas a reponer", NUEVAS), ("Beneficiarios", BENEF),
                 ("Costo total alternativa 1 (S/)", C1["total"]), ("Costo total alternativa 2 (S/)", C2["total"])]:
        ws.append(list(fila))
    ws = wb.create_sheet("Presupuesto_Alt1")
    ws.append(["Componente", "Tipo", "Cantidad", "Metrado", "UM", "CU directo", "CD", "Total con GG e IGV"])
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
        ws.append([1, n, q, um, act, "S", cu])
    ws.append([])
    ws.append(["Obras provisionales, trabajos preliminares, seguridad y salud (tipo de activo: otros)"])
    ws.append(["Naturaleza", "Actividad", "Metrado", "Unidad", "Tipo de activo", "Niveles", "CU directo (S/)"])
    for n, um, q, cu in PROVISIONALES:
        ws.append([5 if n.startswith("Demolición") else 1, n, q, um, "otros", "S", cu])
    ws.append([])
    ws.append(["Obras de contingencia"])
    ws.append(["Actividad", "Cantidad", "Unidad física", "Metrado", "Unidad de medida", "Niveles", "CU directo (S/)"])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, cant, und, m, um, "S", cu])
    ws = wb.create_sheet("Mobiliario_Equipo")
    ws.append(["Tipo de ambiente", "Artículo", "¿Activo estratégico?", "M/E", "N° ambientes", "Cantidad por ambiente",
               "Precio unitario con IGV (S/)"])
    for f in MOB_EQ:
        ws.append(list(f))
    ws = wb.create_sheet("Cronograma")
    ws.append(["Concepto", "Dato"])
    ws.append(["Fecha de inicio de ejecución", "mayo de 2027"])  # conflicto a propósito con el Word (abril)
    ws.append(["Tipo de periodo", "meses"])
    ws.append(["Número de periodos", N_PERIODOS])
    ws.append(["Fecha de inicio de operaciones", "marzo de 2029"])
    for w in wb.worksheets:
        for col in "ABCDEFGH":
            w.column_dimensions[col].width = 24
        for c in w[2 if w.title == "Resumen" else 1]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "Anexo_Datos_IE_Mariategui.xlsx")


def rangos_meses():
    out, ini = [], 1
    for f, m in FASES:
        out.append((f, ini, ini + m - 1))
        ini += m
    return out


LEEME = f"""CASO DE PRUEBA FICTICIO - FTE EBR - {IE}, Monte Castillo, Catacaos, Piura
Código de local: 413618 (real, del Padron_web: Secundaria, código modular 0635615; todo lo demás es inventado)

Archivos (súbelos a la pestaña Archivos de un proyecto NUEVO):
  01  PDF   Diagnóstico y datos generales + logo y CROQUIS (imágenes decorativas; los datos también están en el texto)
  02  XLSX  Matrícula por sección exportada del SIAGIE, 2021-2025
  03  PDF   Estudio de mercado: la MATRÍCULA HISTÓRICA va como CAPTURA DE PANTALLA (imagen); el balance y el tamaño en texto
  04  PDF   Topografía, mecánica de suelos y peligros (costa norte, El Niño costero)
  05  PDF   Infraestructura, servicios y predio: 2 FOTOS de aulas (decorativas) y la TABLA DE ACTIVOS EXISTENTES
            COMO IMAGEN escaneada (8.2.4 solo está ahí)
  06  JPG   Foto de celular de la página de peligros del 04 (torcida y con sombra)
  07  PDF   MIXTO: página 1 oficio del GORE con texto + página 2 PARTIDA REGISTRAL ESCANEADA (número de partida,
            oficina registral y área inscrita solo están en esa imagen)
  08  WORD  Planteamiento, costos, cronograma, O&M, evaluación, ejecución, financiamiento y responsables
  09  PDF   Sustento de costos de los anexos: costos unitarios, edificaciones, kits y mobiliario, factores de evaluación
  Anexo_Datos_IE_Mariategui.xlsx  resumen, presupuesto, edificaciones, programa arquitectónico, obras exteriores,
                                  mobiliario y cronograma

Qué debería pasar:
  - H100 = 413618: las fórmulas llenan ubigeo 200105, I.E. y código modular.
  - 1.3 Naturaleza = MEJORAMIENTO; 4.1 servicio de Educación SECUNDARIA y SOLO brecha de calidad (cobertura vacía).
  - Sección 3: Gobierno Local, Municipalidad Distrital de Catacaos (OPMI, UF y UEI municipales).
  - Servicios: todo con red pública salvo gas: (1) Balón de Gas.
  - 8.2.4 (solo en la IMAGEN del 05): aulas de secundaria 10 existentes, 4 no requieren intervención, 6 a demoler;
    laboratorio 1 a demoler; SS.HH. 2 a demoler; administración 1 que no requiere intervención.
  - 8.3: sismos Alto, lluvias intensas Muy Alto, inundaciones Alto (afectó al local), sequías Medio; afectado por El Niño = Sí.
  - 9: predio NO inscrito a favor del MINEDU: titular (A4) GORE, acto: Afectación de uso permanente; arreglos = No.
    De la IMAGEN del 07: partida N° 11098765, Zona Registral N° I - Sede Piura, área inscrita 4,850.00 m2.
  - 14.2.3 (secundaria): demanda por grado; oferta optimizada 70 en 1° y 2°, 0 en 3°-5°.
  - 14.4 secundaria: capacidad actual {MAT_2025}, 4 aulas optimizadas de 35, {sum(SECC.values())} aulas con proyecto de 35.
  - 13 y 15.2: fases {", ".join(f"{f.lower()} {a}-{b}" for f, a, b in rangos_meses())};
    mobiliario y equipo en los meses {MOB_MESES} (meses propios). Tipo de periodo = meses ({N_PERIODOS}).
  - 19: expediente técnico POR CONTRATA (K975) y obra por ADMINISTRACIÓN DIRECTA (M974).
  - 20: Recursos determinados; 21.1: Administración directa; 21.3 vacía (no hubo consultora).

Anexos:
  - Anexo 01: fuente y fecha, GG 0.08 / utilidad 0 / IGV 0.18 y costo unitario total de {len(CU_DIRECTO)} activos.
  - Anexo 02: {len(EDIFICACIONES)} edificaciones (una de 2 pisos), {len(AMBIENTES)} ambientes (aulas en piso 1 y 2, escalera),
    {len(EXTERIORES)} obras exteriores, {len(PROVISIONALES)} provisionales (una es demolición) y 1 de contingencia.
  - Anexo 03: {len(KITS)} kits, {len(MOB_EQ)} artículos de mobiliario y equipo, transporte {TRANSPORTE}.
  - Anexo 05: tasa 0.08, factor de inversión {FC_PS}, valor residual {VR}, factor de O&M {FC_OM} (ambas alternativas).

Conflictos puestos a propósito (la revisión debería mostrarlos):
  - Área del terreno: 4,815.60 m2 (topografía, docs 04 y 06) vs 4,850.00 m2 (partida, IMAGEN del doc 07).
    La FTE usa el levantamiento topográfico. Si la IA no lee la imagen del 07, este conflicto no aparece.
  - Población afectada: {NOMINA_MARZO_2025} (doc 01, nómina de marzo 2025) vs {MAT_2025} (SIAGIE de octubre, docs 02, 03 y Excel).
  - Inicio de la ejecución: abril de 2027 (Word 08) vs mayo de 2027 (Excel de anexos): el "Cronograma del proyecto"
    debe ofrecer los dos y la fecha de 16.2 debe seguir al elegido.

Montos: costo total alternativa 1 S/ {miles(C1['total'])} · alternativa 2 S/ {miles(C2['total'])}
"""

if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02_excel, doc03, doc04, doc05, doc06_foto, doc07_mixto, doc08_word, doc09, excel):
        f()
    (SALIDA / "LEEME.txt").write_text(LEEME, encoding="utf-8")
    print(f"Secciones {SECC} · aulas a reponer {NUEVAS} · beneficiarios {BENEF} · ambientes {len(AMBIENTES)}")
    print(f"Costo total Alt1 S/ {miles(C1['total'])} · Alt2 S/ {miles(C2['total'])} · mant con proyecto {miles(MANT_CON)}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>8}  {p.name}")
