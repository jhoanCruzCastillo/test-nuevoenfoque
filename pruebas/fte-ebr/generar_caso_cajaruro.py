"""Sexto caso de prueba FICTICIO de la FTE EBR: I.E. N° 16327, caserío Nuevo Horizonte, Cajaruro, Utcubamba, Amazonas.

Distinto de Tinta, Quinua, Soritor, Catacaos y Utco, para recorrer otras ramas de la ficha:
  - DOS NIVELES en el mismo local: INICIAL (ciclo II: 3, 4 y 5 años) y PRIMARIA (1° a 6°);
    MEJORAMIENTO Y AMPLIACIÓN: inicial con brecha de COBERTURA y de CALIDAD, primaria solo de CALIDAD;
  - GOBIERNO LOCAL PROVINCIAL (Municipalidad Provincial de Utcubamba): OPMI, UF y UEI municipales;
  - expediente técnico y obra por OBRAS POR IMPUESTOS; FTE elaborada por la propia UF (administración directa);
    fuente: RECURSOS DETERMINADOS (canon y CIPRL); gastos generales 10 % y utilidad 8 %;
  - selva alta (520 msnm): el SISMO de Amazonas de noviembre de 2021 dañó las aulas de madera; lluvias intensas;
  - predio de un PRIVADO (donación por minuta, NO inscrita): requiere inscripción / aclaración de dominio;
  - sin red de agua ni de desagüe (pozo propio y zanja de filtración); profesional con DNI que empieza en cero.

Formatos variados a propósito:
  - 01 PDF con texto + foto de dron y logo (decorativos);
  - 02 CSV exportado del SIAGIE (punto y coma);
  - 03 WORD con IMÁGENES: el balance y el tamaño de INICIAL solo están en una captura pegada en el Word;
  - 04 PDF con IMÁGENES: servicios básicos solo en el recorte escaneado de la ficha de campo, y fotos;
  - 05 JPG: foto de celular del informe de evaluación de riesgo (peligros: solo ahí con detalle);
  - 06 PNG: captura del padrón del MINEDU (ESCALE) con los códigos del local;
  - 07 PDF TOTALMENTE ESCANEADO: minuta de donación y certificado de búsqueda catastral (predio: solo ahí);
  - 08 WORD con IMÁGENES: el cronograma por fases solo está en un diagrama de Gantt pegado en el Word;
  - 09 XLSX: anexos (costos unitarios, edificaciones, ambientes, obras exteriores, mobiliario, cronograma);
  - 10 TXT: correo de la directora que corrige la matrícula de 3 años;
  - 11 PDF MIXTO: oficio de la UGEL con texto + acta de compromiso de O&M escaneada.
Trae conflictos a propósito (matrícula de 3 años, fecha de inicio, área del terreno, población afectada), en LEEME.txt.

El código de local 012574 es real (Padron_web: I.E. 16327, Inicial - Jardín 1685957 y Primaria 0489559, Cajaruro,
Utcubamba, Amazonas) para que las fórmulas de la ficha completen ubigeo, I.E. y códigos modulares; lo demás es inventado.
Uso:  py -3.14 pruebas/fte-ebr/generar_caso_cajaruro.py  ->  pruebas/fte-ebr/caso-cajaruro/
"""
import csv
import io
import math
import random
from pathlib import Path

import fitz  # PyMuPDF
import openpyxl
from docx import Document
from docx.shared import Cm, Pt
from openpyxl.styles import Font
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-cajaruro"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
IE = "I.E. N° 16327"
PIE = "I.E. N° 16327 - caserío Nuevo Horizonte, Cajaruro, Utcubamba, Amazonas"
PROYECTO = ("MEJORAMIENTO Y AMPLIACIÓN DEL SERVICIO DE EDUCACIÓN INICIAL Y PRIMARIA DE LA I.E. N° 16327 DEL CASERÍO "
            "NUEVO HORIZONTE, DISTRITO DE CAJARURO, PROVINCIA DE UTCUBAMBA, DEPARTAMENTO DE AMAZONAS")
random.seed(12574)

# ---------------------------------------------------------------- demanda y tamaño
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
EDADES = ["3 años", "4 años", "5 años"]
MAT_INI = {"3 años": [11, 12, 14, 15, 16], "4 años": [13, 13, 15, 14, 16], "5 años": [14, 15, 14, 16, 15]}
MAT_3_CORREGIDA = 18  # correo 10: dos traslados registrados tarde; el CSV dice 16 (conflicto a propósito)
GRADOS = ["1er Grado", "2do Grado", "3er Grado", "4to Grado", "5to Grado", "6to Grado"]
MAT_PRI = {
    "1er Grado": [27, 28, 26, 29, 28],
    "2do Grado": [26, 27, 28, 25, 29],
    "3er Grado": [25, 26, 27, 28, 25],
    "4to Grado": [24, 25, 26, 27, 28],
    "5to Grado": [23, 24, 25, 26, 27],
    "6to Grado": [22, 23, 24, 25, 26],
}
TASA = 0.005
HORIZONTE = 10
MAX_INI, MAX_PRI = 25, 30
# Oferta actual: inicial = 1 aula de madera (multiedad 4 y 5 años) que se demuele; 3 años estudia en el comedor.
# Primaria = 6 aulas: 4 de concreto (2008) sin intervención y 2 de madera dañadas por el sismo de 2021 (se demuelen).
OFERTA_INI = {"3 años": 0, "4 años": 0, "5 años": 0}
OFERTA_PRI = {"1er Grado": 0, "2do Grado": 0, "3er Grado": 1, "4to Grado": 1, "5to Grado": 1, "6to Grado": 1}


def tot(d, i):
    return sum(v[i] for v in d.values())


INI_2025, PRI_2025 = tot(MAT_INI, -1), tot(MAT_PRI, -1)
PROY_INI = {e: [round(MAT_INI[e][-1] * (1 + TASA) ** t) for t in range(HORIZONTE + 1)] for e in EDADES}
PROY_PRI = {g: [round(MAT_PRI[g][-1] * (1 + TASA) ** t) for t in range(HORIZONTE + 1)] for g in GRADOS}
SECC_INI = {e: max(1, math.ceil(max(PROY_INI[e]) / MAX_INI)) for e in EDADES}
SECC_PRI = {g: max(1, math.ceil(max(PROY_PRI[g]) / MAX_PRI)) for g in GRADOS}
NUEVAS_INI = sum(SECC_INI.values()) - sum(OFERTA_INI.values())
NUEVAS_PRI = sum(SECC_PRI.values()) - sum(OFERTA_PRI.values())
POB_3_5, POB_6_11 = 58, 181  # niños del área de influencia (2025)
POB_AFECTADA_RESUMEN = 205  # doc 01 (nómina de marzo) frente a {INI_2025 + PRI_2025} del SIAGIE

# ---------------------------------------------------------------- programa arquitectónico (Anexo 2)
EDIFICACIONES = [  # (N°, nombre, pisos, niveles)
    (1, "Pabellón A - Inicial", 1, "I"),
    (2, "Pabellón B - Aulas de primaria", 1, "P"),
    (3, "Pabellón C - Dirección, cocina y servicios", 1, "I/P"),
]
CU_DIRECTO = {  # S/ por m2, costo directo, precios de Bagua Grande (selva alta)
    "Aula de Educación Inicial": 2480,
    "Aula de Educación Primaria": 2290,
    "Espacios de circulación interior": 1580,
    "Ambiente de Administración y/o Gestión Pedagógica": 2350,
    "Ambiente de preparación y expendio de alimentos": 2560,
    "SS.HH. y/o vestidores (SS.HH.)": 3380,
    "Depósito": 1920,
}
AMBIENTES = []  # (edificación, piso, nombre, m2, activo, niveles)
for _e in EDADES:
    AMBIENTES.append((1, 1, f"Aula de inicial {_e}", 60, "Aula de Educación Inicial", "I"))
AMBIENTES += [
    (1, 1, "SS.HH. de inicial (integrado a las aulas)", 18, "SS.HH. y/o vestidores (SS.HH.)", "I"),
    (1, 1, "Depósito de material de inicial", 10, "Depósito", "I"),
]
for _i in range(NUEVAS_PRI):
    AMBIENTES.append((2, 1, f"Aula de primaria {_i + 1}", 56, "Aula de Educación Primaria", "P"))
AMBIENTES += [
    (2, 1, "Corredor techado del pabellón B", 36, "Espacios de circulación interior", "P"),
    (2, 1, "SS.HH. estudiantes de primaria", 28, "SS.HH. y/o vestidores (SS.HH.)", "P"),
    (3, 1, "Dirección y sala de docentes", 38, "Ambiente de Administración y/o Gestión Pedagógica", "I/P"),
    (3, 1, "Cocina y comedor escolar (Qali Warma)", 58, "Ambiente de preparación y expendio de alimentos", "I/P"),
    (3, 1, "SS.HH. docentes", 8, "SS.HH. y/o vestidores (SS.HH.)", "I/P"),
]
EXTERIORES = [  # (nombre, unidad, metrado, CU directo, activo del Anexo 02)
    ("Cerco perimétrico de albañilería con portada", "ml", 198, 360, "Cercos y/o Portadas"),
    ("Patio de juegos de inicial con piso de caucho", "m2", 120, 210, "Espacios Exteriores"),
    ("Losa deportiva multiusos con cobertura metálica", "m2", 540, 310, "Espacios Deportivos - con cobertura"),
    ("Veredas y rampas de concreto", "m2", 260, 118, "Espacios Exteriores"),
    ("Canaletas de drenaje pluvial", "ml", 210, 175, "Instalaciones exteriores de Servicios Básicos"),
]
PROVISIONALES = [  # (nombre, unidad, metrado, CU directo)
    ("Cartel de obra 3.60 x 2.40 m", "und", 1, 2300),
    ("Almacén, oficina y caseta de guardianía", "glb", 1, 10900),
    ("Demolición de 3 aulas de madera", "m2", 168, 32),
    ("Trazo, nivelación y replanteo", "m2", 2356.8, 1.5),
    ("Seguridad y salud en obra", "glb", 1, 8800),
]
CONTINGENCIA = [("Aulas temporales prefabricadas (módulos)", 3, "amb", 162, "m2", 160)]
MOB_EQ = [  # (tipo de ambiente, artículo, ¿estratégico?, M/E, n° ambientes, cantidad por ambiente, precio con IGV)
    ("Aula de Educación Inicial", "Mesa trapezoidal para inicial", "Si", "M", NUEVAS_INI, 6, 240),
    ("Aula de Educación Inicial", "Silla de madera para inicial", "Si", "M", NUEVAS_INI, 25, 70),
    ("Aula de Educación Inicial", "Módulo de sectores (estante bajo)", "Si", "M", NUEVAS_INI, 2, 780),
    ("Aula de Educación Inicial", "Equipo de sonido con micrófono", "Si", "E", NUEVAS_INI, 1, 950),
    ("Aula de Educación Primaria", "Mesa bipersonal para primaria", "Si", "M", NUEVAS_PRI, 15, 255),
    ("Aula de Educación Primaria", "Silla de madera para primaria", "Si", "M", NUEVAS_PRI, 30, 82),
    ("Aula de Educación Primaria", "Pizarra acrílica 3.60 m", "Si", "M", NUEVAS_PRI, 1, 540),
    ("Aula de Educación Primaria", "Laptop para el docente", "Si", "E", NUEVAS_PRI, 1, 2850),
    ("Cocina", "Cocina industrial de 2 hornillas", "Si", "E", 1, 1, 1950),
    ("Cocina", "Mesa de trabajo de acero inoxidable", "Si", "M", 1, 2, 1780),
    ("Otros Espacios", "Escritorio y archivadores de dirección", "No", "M", 1, 1, 3900),
    ("Otros Espacios", "Computadora e impresora para dirección", "No", "E", 1, 1, 4100),
]
KITS = {
    "Kit de Mobiliario de Aula de Educación Inicial": NUEVAS_INI,
    "Kit de Equipamiento de Aula de Educación Inicial": NUEVAS_INI,
    "Kit de Mobiliario de Aula de Educación Primaria": NUEVAS_PRI,
    "Kit de Equipamiento de Aula de Educación Primaria": NUEVAS_PRI,
    "Kit de Mobiliario de Cocina": 1,
    "Kit de Equipamiento de Cocina": 1,
    "Kit de Mobiliario de Otros Espacios": 1,
    "Kit de Equipamiento de Otros Espacios": 1,
}
TRANSPORTE = 0.07  # flete Lima - Chiclayo - Bagua Grande - Cajaruro
MOBILIARIO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "M") * (1 + TRANSPORTE) / 1.18, 2)
EQUIPO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "E") * (1 + TRANSPORTE) / 1.18, 2)
INTANGIBLE = 15_800  # taller de gestión del riesgo sísmico y plan de mantenimiento
GG, UT, IGV = 0.10, 0.08, 0.18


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
FACTOR_ALT2 = 0.93  # alternativa 2: estructura de madera tratada (más barata, menor vida útil)


def costos(cd_infra):
    infra = con_indirectos(cd_infra)
    mob, eq, intg = round(MOBILIARIO * 1.18, 2), round(EQUIPO * 1.18, 2), round(INTANGIBLE * 1.18, 2)
    comp = infra + mob + eq + intg
    gestion, et, sup, liq = (round(comp * p, 2) for p in (0.025, 0.035, 0.045, 0.005))
    ccc = round((comp + gestion + et + sup + liq) * 0.005, 2)
    return dict(infra=infra, mob=mob, eq=eq, intg=intg, gestion=gestion, et=et, sup=sup, liq=liq, ccc=ccc,
                total=round(comp + gestion + et + sup + liq + ccc, 2))


C1, C2 = costos(CD_INFRA_1), costos(round(CD_INFRA_1 * FACTOR_ALT2, 2))
FC_PS, FC_OM, VR = 0.84, 0.83, 0.05
OP_SIN, MANT_SIN = 296_000, 5_900
OP_CON = 338_400  # una docente de inicial y una auxiliar más
MANT_CON = round(0.011 * C1["infra"] + 0.03 * (MOBILIARIO + EQUIPO), 2)
FASES = [("Selección de la empresa privada (OxI)", 2), ("Elaboración del expediente técnico", 3),
         ("Revisión y aprobación del expediente técnico", 1), ("Ejecución de la obra", 9),
         ("Recepción, conformidad y liquidación", 2)]
N_PERIODOS = sum(m for _, m in FASES)
MOB_MESES = "14-15"
INICIO_WORD, INICIO_EXCEL = "junio de 2027", "julio de 2027"
AREA_MINUTA, AREA_TOPO = "2,400.00 m2", "2,356.80 m2"
PROFESIONALES = [  # (nombre, DNI, especialidad, colegiatura) - ficticios
    ("Arq. Lucía Fernanda Díaz Vallejos", "40871236", "Arquitecto", "CAP 21458"),
    ("Econ. Martín Alonso Requejo Tafur", "06125489", "Economista", "CEP 09812"),
    ("Ing. Kevin Jhonatan Mego Bustamante", "45632178", "Ingeniero Civil", "CIP 187654"),
]


def miles(x):
    return f"{x:,.2f}"


# ---------------------------------------------------------------- utilidades de formato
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


def png(img):
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def tabla(filas, anchos=None):
    t = Table([[Paragraph(str(c), P) for c in f] for f in filas], colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef7")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def imagen(data, ancho_cm):
    w, h = Image.open(io.BytesIO(data)).size
    return RLImage(io.BytesIO(data), width=ancho_cm * cm, height=ancho_cm * cm * h / w)


def tabla_como_imagen(titulo, filas, gris=True, giro=-0.6):
    """Una tabla rasterizada, como captura o recorte escaneado (sin texto seleccionable)."""
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=1 * cm, rightMargin=1 * cm, topMargin=1 * cm, bottomMargin=1 * cm
                      ).build([Paragraph(titulo, H2), tabla(filas)])
    pix = fitz.open("pdf", buf.getvalue())[0].get_pixmap(dpi=125, colorspace=fitz.csGRAY if gris else fitz.csRGB)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    bbox = ImageChops.invert(img.convert("L")).getbbox()
    img = img.crop((bbox[0] - 14, bbox[1] - 14, bbox[2] + 14, bbox[3] + 14))
    if gris:
        papel = Image.effect_noise(img.size, 18).point(lambda v: 255 if v > 100 else 232)
        img = ImageChops.multiply(img.convert("L"), papel).rotate(giro, expand=True, fillcolor=245)
    return png(img.convert("RGB"))


def foto_dron():
    """Vista aérea sintética del local entre cultivos de arroz y cacao (decorativa)."""
    w, h = 900, 560
    img = Image.new("RGB", (w, h), (78, 128, 62))
    d = ImageDraw.Draw(img)
    for i in range(0, w, 60):
        d.rectangle([i, 0, i + 55, h], fill=(96 + (i % 120) // 4, 150, 70))  # parcelas
    d.rectangle([250, 140, 650, 420], fill=(150, 130, 100))  # terreno
    d.rectangle([290, 170, 420, 230], fill=(200, 200, 205))
    d.rectangle([460, 170, 620, 230], fill=(130, 90, 60))  # aulas de madera
    d.rectangle([290, 300, 620, 350], fill=(200, 200, 205))
    d.line([(0, 470), (900, 440)], fill=(170, 150, 120), width=16)  # trocha
    img = Image.blend(img, Image.effect_noise((w, h), 30).convert("RGB"), 0.06).filter(ImageFilter.GaussianBlur(0.7))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=80)
    return out.getvalue()


def foto_fisura():
    """Foto sintética de un muro de madera con piezas desprendidas y una fisura en el sobrecimiento (decorativa)."""
    w, h = 800, 520
    img = Image.new("RGB", (w, h), (150, 110, 70))
    d = ImageDraw.Draw(img)
    for y in range(0, 380, 26):
        d.line([(0, y), (w, y)], fill=(110, 78, 48), width=3)
    d.rectangle([0, 380, w, h], fill=(170, 170, 165))
    x, y = 120, 380
    pts = [(x, y)]
    for _ in range(14):
        x, y = x + random.randint(25, 45), y + random.randint(-4, 9)
        pts.append((x, min(y, h - 5)))
    d.line(pts, fill=(40, 40, 40), width=4)
    d.polygon([(520, 120), (610, 110), (600, 160), (515, 170)], fill=(60, 45, 30))  # tabla desprendida
    img = Image.blend(img, Image.effect_noise((w, h), 28).convert("RGB"), 0.08).filter(ImageFilter.GaussianBlur(0.8))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=78)
    return out.getvalue()


def logo():
    img = Image.new("RGB", (220, 220), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, 210, 210], fill=(20, 110, 70))
    d.text((52, 85), "MPU", fill=(255, 255, 255), font=fuente(46))
    return png(img)


def gantt():
    """Diagrama de Gantt del cronograma (imagen): las fases y sus meses solo están aquí."""
    w, h = 1100, 120 + 46 * (len(FASES) + 1)
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 15), f"Cronograma de ejecución - Alternativa 1 (meses; inicio: {INICIO_WORD})", fill=(20, 20, 20),
           font=fuente(24))
    x0, col = 500, (w - 520) / N_PERIODOS
    for m in range(N_PERIODOS):
        d.rectangle([x0 + m * col, 60, x0 + (m + 1) * col, 95], outline=(150, 150, 150), fill=(232, 238, 247))
        d.text((x0 + m * col + 6, 66), str(m + 1), fill=(20, 20, 20), font=fuente(18))
    filas = [(f, a, b) for f, a, b in rangos_meses()] + [("Adquisición de mobiliario y equipo", 14, 15)]
    for i, (f, a, b) in enumerate(filas):
        y = 105 + i * 46
        d.text((20, y + 8), f, fill=(20, 20, 20), font=fuente(19))
        d.rectangle([x0 + (a - 1) * col + 2, y + 6, x0 + b * col - 2, y + 34], fill=(46, 117, 182))
        d.text((x0 + (a - 1) * col + 8, y + 9), f"{a}-{b}" if a != b else f"{a}", fill=(255, 255, 255), font=fuente(17))
    return png(img)


def captura_padron():
    """Captura de pantalla del padrón de I.E. (ESCALE) con los datos del local."""
    w, h = 1000, 380
    img = Image.new("RGB", (w, h), (246, 248, 251))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 54], fill=(0, 82, 147))
    d.text((20, 14), "ESCALE - Padrón de Instituciones Educativas", fill=(255, 255, 255), font=fuente(24))
    cols = ["Código de local", "Código modular", "Nombre de la I.E.", "Nivel / Modalidad", "Gestión", "Área"]
    filas = [["012574", "1685957", "16327", "Inicial - Jardín", "Pública", "Rural"],
             ["012574", "0489559", "16327", "Primaria", "Pública", "Rural"]]
    xs = [20, 190, 360, 540, 730, 870]
    d.rectangle([10, 80, w - 10, 120], fill=(222, 230, 240))
    for x, c in zip(xs, cols):
        d.text((x, 90), c, fill=(20, 20, 20), font=fuente(17))
    for i, f in enumerate(filas):
        y = 130 + i * 44
        for x, c in zip(xs, f):
            d.text((x, y), c, fill=(30, 30, 30), font=fuente(18))
    d.text((20, 240), "Ubicación: caserío Nuevo Horizonte - Cajaruro - Utcubamba - Amazonas (UBIGEO 010702)",
           fill=(30, 30, 30), font=fuente(18))
    d.text((20, 275), "Coordenadas: latitud -5.7871, longitud -78.3296 · Altitud: 520 msnm", fill=(30, 30, 30),
           font=fuente(18))
    d.text((20, 330), "Fuente: ESCALE - MINEDU (consulta del 05/10/2026)", fill=(110, 110, 110), font=fuente(15))
    return png(img)


def pdf(titulo, subtitulo, bloques, destino):
    def pie(c, dd):
        c.saveState()
        c.setFont("Helvetica-Oblique", 7.5)
        c.drawString(1.8 * cm, A4[1] - 1.1 * cm, AVISO)
        c.drawString(1.8 * cm, 1.0 * cm, f"{PIE}   ·   Página {dd.page}")
        c.restoreState()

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


def escaneado(pdf_origen, giro=0.7, dpi=110):
    paginas = []
    for pg in fitz.open(pdf_origen):
        pix = pg.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
        img = Image.open(io.BytesIO(pix.tobytes("png"))).rotate(giro, expand=False, fillcolor=255)
        papel = Image.effect_noise(img.size, 22).point(lambda v: 255 if v > 110 else 224)
        img = ImageChops.multiply(img.convert("L"), papel)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=70)
        paginas.append(buf.getvalue())
    return paginas


def a_pdf_escaneado(jpgs, destino, base=None):
    out = fitz.open(base) if base else fitz.open()
    for jpg in jpgs:
        page = out.new_page(width=A4[0], height=A4[1])
        page.insert_image(page.rect, stream=jpg)
    out.save(destino)
    out.close()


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


def word_imagen(d, data, ancho_cm, pie_txt):
    d.add_picture(io.BytesIO(data), width=Cm(ancho_cm))
    d.add_paragraph(pie_txt).runs[0].italic = True


def foto_de(png_pagina, destino):
    """Página fotografiada con el celular: torcida, con sombra y algo borrosa."""
    img = Image.open(io.BytesIO(png_pagina)).convert("RGB")
    fondo = Image.new("RGB", (int(img.width * 1.16), int(img.height * 1.09)), (96, 72, 52))  # mesa de madera
    hoja = img.rotate(-2.2, expand=True, fillcolor=(96, 72, 52), resample=Image.BICUBIC)
    fondo.paste(hoja, ((fondo.width - hoja.width) // 2, (fondo.height - hoja.height) // 2))
    g = Image.linear_gradient("L").rotate(90).resize(fondo.size)
    sombra = g.point(lambda v: min(255, int(v * 1.4 + 50)))
    fondo = Image.composite(fondo, ImageEnhance.Brightness(fondo).enhance(0.72), sombra)
    fondo = ImageEnhance.Color(fondo.filter(ImageFilter.GaussianBlur(0.9))).enhance(0.9)
    fondo.save(destino, quality=72)


def rangos_meses():
    out, ini = [], 1
    for f, m in FASES:
        out.append((f, ini, ini + m - 1))
        ini += m
    return out


# ---------------------------------------------------------------- documentos
def doc01():
    pdf("Diagnóstico y datos generales del proyecto",
        f"{IE} - Municipalidad Provincial de Utcubamba - Sub Gerencia de Estudios y Proyectos - octubre 2026", [
            ("img", logo(), 2.0),
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Naturaleza de la intervención", "MEJORAMIENTO Y AMPLIACIÓN: se construyen 3 aulas de inicial (hoy hay una "
              "sola aula multiedad de madera y los niños de 3 años estudian en el comedor) y se reponen 2 aulas de "
              "primaria de madera dañadas por el sismo de 2021"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Servicios educativos intervenidos", "Educación Inicial ciclo II (3, 4 y 5 años) y Educación Primaria (1° a "
              "6°), EBR, turno mañana"],
             ["Código de local educativo", "012574 (real, del padrón del MINEDU; el resto de datos es ficticio)"],
             ["Códigos modulares", "Inicial - Jardín 1685957 · Primaria 0489559"],
             ["Ubicación", "Caserío Nuevo Horizonte, distrito de Cajaruro (UBIGEO 010702), provincia de Utcubamba, "
              "departamento de Amazonas"],
             ["Altitud", "520 msnm (selva alta)"],
             ["Coordenadas (WGS84)", "Latitud -5.7871, Longitud -78.3296"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"],
             ["OPMI", "Gobierno Local", "Municipalidad Provincial de Utcubamba",
              "Oficina de Programación Multianual de Inversiones de la Municipalidad Provincial de Utcubamba",
              "Econ. Rosa Elvira Campos Delgado (ficticio)"],
             ["UF", "Gobierno Local", "Municipalidad Provincial de Utcubamba", "Sub Gerencia de Estudios y Proyectos",
              "Ing. Carlos Enrique Vílchez Saldaña (ficticio)"],
             ["UEI", "Gobierno Local", "Municipalidad Provincial de Utcubamba", "Gerencia de Infraestructura y Desarrollo "
              "Urbano", "Ing. Óscar Raúl Gonzales Pérez (ficticio)"],
             ["UEP", "-", "-", "Municipalidad Provincial de Utcubamba - Bagua Grande", "-"]],
            "## 3. Brechas que atiende (PMI 2027-2029 de la Municipalidad)",
            [["Servicio", "Tipo de brecha", "Indicador", "Valor (%)"],
             ["Educación Inicial", "Cobertura y calidad", "Porcentaje de locales educativos con el servicio de educación "
              "inicial con capacidad instalada inadecuada", "61.40"],
             ["Educación Primaria", "Calidad", "Porcentaje de locales educativos con el servicio de educación primaria "
              "con capacidad instalada inadecuada", "54.20"]],
            "Inicial: brecha de COBERTURA (no hay aula para los niños de 3 años) y de CALIDAD (el aula de madera está "
            "dañada). Primaria: solo brecha de CALIDAD (2 aulas de madera inhabitables desde el sismo de 2021).",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito", "UBIGEO"],
             ["1", "Nuevo Horizonte", "Amazonas", "Utcubamba", "Cajaruro", "010702"],
             ["2", "San Juan de la Libertad", "Amazonas", "Utcubamba", "Cajaruro", "010702"],
             ["3", "El Porvenir", "Amazonas", "Utcubamba", "Cajaruro", "010702"],
             ["4", "Santa Rosa de Huarangopampa", "Amazonas", "Utcubamba", "Cajaruro", "010702"]],
            ("img", foto_dron(), 13),
            "~~ Foto 1. Vista con dron del local y de los arrozales del entorno (septiembre de 2026).",
            "## 5. Población afectada",
            f"Según la nómina de inicio de año, la población afectada es de {POB_AFECTADA_RESUMEN} estudiantes (inicial y "
            "primaria), además de 10 docentes, una auxiliar y el director.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"],
             ["Niños de inicial y primaria", "Local", "I.E. N° 16327", "Beneficiario", "Aulas seguras y frescas",
              "Asistencia y cuidado"],
             ["APAFA", "Local", "APAFA de la I.E. N° 16327", "Cooperante", "Que las aulas no se caigan con otro sismo",
              "Faenas y vigilancia de la obra"],
             ["Municipalidad Provincial de Utcubamba", "Provincial", "Municipalidad Provincial de Utcubamba",
              "Cooperante", "Cerrar la brecha educativa", "Formulación, financiamiento (canon y CIPRL)"],
             ["Empresa privada (Obras por Impuestos)", "Regional", "Agroindustrial del Marañón S.A.C. (ficticio)",
              "Cooperante", "Deducir el impuesto a la renta", "Financia y ejecuta el expediente y la obra"],
             ["UGEL Utcubamba", "Provincial", "Dirección Regional de Educación Amazonas", "Cooperante",
              "Mejorar los aprendizajes", "Operación y mantenimiento; plaza docente de inicial"]],
        ], SALIDA / "01_Diagnostico_y_Datos_Generales_IE_16327.pdf")


def doc02_csv():
    with open(SALIDA / "02_SIAGIE_matricula_2021_2025.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow([AVISO])
        w.writerow(["Reporte de matrícula SIAGIE - corte al 31/10 - código de local 012574"])
        w.writerow(["Anio", "Cod_modular", "Nivel", "Grado_edad", "Seccion", "Matriculados", "Hombres", "Mujeres"])
        for i, anio in enumerate(ANIOS_HIST):
            for e in EDADES:
                n = MAT_INI[e][i]
                h = n // 2 + random.choice((0, 1))
                w.writerow([anio, "1685957", "Inicial - Jardín", e, "Única" if e != "3 años" else "Comedor", n, h, n - h])
            for g in GRADOS:
                n = MAT_PRI[g][i]
                h = n // 2 + random.choice((0, 1))
                w.writerow([anio, "0489559", "Primaria", g, "Única", n, h, n - h])


def doc03_word():
    """Estudio de mercado en Word: primaria en tablas de texto; el balance y el tamaño de INICIAL, solo en imagen."""
    d = word()
    d.add_heading("Estudio de mercado: demanda, oferta y tamaño", level=1)
    d.add_paragraph(f"{IE} - Sub Gerencia de Estudios y Proyectos de la Municipalidad Provincial de Utcubamba")
    d.add_heading("1. Fuentes, metodología y supuestos", level=2)
    d.add_paragraph(f"Fuentes: SIAGIE (archivo 02), ESCALE e INEI (censo 2017 proyectado). Horizonte: {HORIZONTE} años. "
                    f"Tasa de crecimiento de la demanda: {TASA * 100:.1f} % anual. Máximo {MAX_INI} niños por aula en "
                    f"inicial y {MAX_PRI} en primaria (zona rural). Un turno (mañana). Las secciones se calculan con el "
                    "año de mayor demanda.")
    d.add_heading("2. Población de referencia (2025)", level=2)
    word_tabla(d, [["Concepto", "Inicial (3 a 5 años)", "Primaria (6 a 11 años)"],
                   ["Población del área de influencia", POB_3_5, POB_6_11],
                   ["Matriculados en la I.E. (SIAGIE, octubre)", INI_2025, PRI_2025]])
    d.add_heading("3. Educación Inicial: balance y tamaño", level=2)
    d.add_paragraph("Cuadros copiados de la hoja de cálculo del estudio (captura):")
    bal = [["Edad / Año"] + [str(t) for t in range(HORIZONTE + 1)]]
    for e in EDADES:
        bal.append([f"Demanda {e}"] + PROY_INI[e])
        bal.append([f"Oferta optimizada {e}"] + [OFERTA_INI[e] * MAX_INI] * (HORIZONTE + 1))
    word_imagen(d, tabla_como_imagen("Balance oferta - demanda - Educación Inicial (estudiantes)", bal, gris=False), 16,
                "Figura 1. Balance de inicial (captura de la hoja de cálculo).")
    tam = [["Concepto", "3 años", "4 años", "5 años", "Total"],
           ["Aulas optimizadas"] + [OFERTA_INI[e] for e in EDADES] + [0],
           ["Máximo de estudiantes por aula"] + [MAX_INI] * 3 + ["-"],
           ["Secciones turno mañana"] + [SECC_INI[e] for e in EDADES] + [sum(SECC_INI.values())],
           ["Aulas nuevas"] + [SECC_INI[e] - OFERTA_INI[e] for e in EDADES] + [NUEVAS_INI]]
    word_imagen(d, tabla_como_imagen("Tamaño - Educación Inicial", tam, gris=False), 12,
                "Figura 2. Tamaño de inicial (captura).")
    d.add_paragraph("El aula de madera de inicial se demuele: la oferta optimizada de inicial es 0.")
    d.add_heading("4. Educación Primaria: balance y tamaño", level=2)
    bal = [["Grado / Año"] + [str(t) for t in range(HORIZONTE + 1)]]
    for g in GRADOS:
        bal.append([f"Demanda {g}"] + PROY_PRI[g])
        bal.append([f"Oferta optimizada {g}"] + [OFERTA_PRI[g] * MAX_PRI] * (HORIZONTE + 1))
    word_tabla(d, bal)
    word_tabla(d, [["Concepto"] + GRADOS + ["Total"],
                   ["Aulas optimizadas"] + [OFERTA_PRI[g] for g in GRADOS] + [sum(OFERTA_PRI.values())],
                   ["Máximo de estudiantes por aula"] + [MAX_PRI] * 6 + ["-"],
                   ["Secciones turno mañana"] + [SECC_PRI[g] for g in GRADOS] + [sum(SECC_PRI.values())],
                   ["Aulas nuevas"] + [SECC_PRI[g] - OFERTA_PRI[g] for g in GRADOS] + [NUEVAS_PRI]])
    d.add_paragraph("Las 4 aulas de concreto (2008) no requieren intervención y se asignan a 3er, 4to, 5to y 6to grado.")
    d.add_heading("5. Beneficiarios directos", level=2)
    d.add_paragraph(f"Estudiantes de Educación Inicial (ciclo II): {INI_2025}. Estudiantes de Educación Primaria: "
                    f"{PRI_2025}. Inicial ciclo I, secundaria y básica alternativa: 0.")
    d.save(SALIDA / "03_Estudio_de_Mercado_Inicial_y_Primaria.docx")


def doc04():
    servicios = [["Servicio", "¿Hay red pública en la localidad?", "¿La I.E. tiene conexión?", "Si no: cómo se abastece",
                  "Comentario"],
                 ["Agua", "No", "No", "(1) Pozo Propio", "Pozo tubular con electrobomba y tanque elevado de 2,500 l"],
                 ["Desagüe", "No", "No", "(3) Zanja de Filtración", "Tanque séptico con zanja de filtración (2008)"],
                 ["Electricidad", "Sí", "Sí", "-", "Electro Oriente; monofásica"],
                 ["Alumbrado público", "Sí", "No", "-", "Solo en la trocha principal"],
                 ["Telefonía", "No", "No", "(2) Señal de Celular", "Señal móvil irregular"],
                 ["Internet", "No", "No", "-", "Sin cobertura"],
                 ["Gestión de residuos sólidos", "No", "No", "(1) Recolección y quemado en la IE", "-"],
                 ["Gas natural", "No", "No", "(1) Balón de Gas", "Para la cocina de Qali Warma"]]
    pdf("Diagnóstico de infraestructura y servicios", f"{IE} - visita de campo del 16/09/2026", [
        "## 1. Servicios básicos",
        "Cuadro de la ficha de campo firmada por la directora (recorte escaneado):",
        ("img", tabla_como_imagen("Ficha de campo - Servicios básicos", servicios), 16.5),
        "## 2. Activos existentes",
        [["Activo", "Total existente", "No requieren intervención", "Requieren demolición", "Comentario"],
         ["Aula de Educación Inicial", 1, 0, 1, "Aula multiedad de madera (2004) con piezas desprendidas desde el sismo"],
         ["Aula de Educación Primaria", 6, 4, 2, "4 de concreto (2008) en buen estado; 2 de madera inhabitables"],
         ["Ambiente de Administración y/o Gestión Pedagógica", 1, 0, 1, "Dirección de madera"],
         ["Ambiente de preparación y expendio de alimentos", 1, 0, 1, "Comedor de madera donde hoy estudia 3 años"],
         ["SS.HH. y/o Vestidores", 1, 1, 0, "SS.HH. de concreto (2008), se mantienen"]],
        "Activos complementarios: cerco perimétrico (existe, de malla, se reemplaza), espacios deportivos (losa sin "
        "cobertura deteriorada, se reemplaza), espacios exteriores (patio de tierra, se interviene) e instalaciones "
        "exteriores de servicios básicos (existen; se agregan canaletas de drenaje).",
        "## 3. Condición de la infraestructura",
        [["Especialidad", "Descripción"],
         ["Arquitectura", "Aulas de madera con piso de tierra apisonada, sin cielo raso: calurosas (hasta 34 °C)."],
         ["Estructuras", "El sismo M 7.5 del 28/11/2021 desplazó las aulas de madera sobre sus dados de concreto y "
          "fisuró los sobrecimientos: no son reparables."],
         ["Instalaciones eléctricas", "Tablero sin diferencial; cableado expuesto."],
         ["Instalaciones sanitarias", "Tanque séptico operativo; faltan lavaderos en inicial."]],
        ("img", foto_fisura(), 11),
        "~~ Foto 2. Aula de primaria de madera: sobrecimiento fisurado y tablas desprendidas.",
        "## 4. Terreno",
        [["Campo", "Dato"],
         ["¿Se adjunta estudio topográfico?", "Sí, plano perimétrico con curvas de nivel cada 0.25 m"],
         ["Área del terreno (levantamiento topográfico)", AREA_TOPO],
         ["Perímetro (levantamiento)", "196.40 m"],
         ["Topografía", "Plana (pendiente menor a 2 %)"],
         ["¿Se adjunta estudio de mecánica de suelos?", "Sí (3 calicatas a 3.0 m)"],
         ["Capacidad portante admisible", "0.95 kg/cm2 a 1.20 m; suelo limo arcilloso (ML)"]],
        "Los peligros del terreno están en el informe de evaluación de riesgo de la Oficina de Defensa Civil (foto, "
        "archivo 05). El área inscrita/documentada del predio está en la minuta de donación (archivo 07).",
    ], SALIDA / "04_Diagnostico_Infraestructura_y_Servicios.pdf")


def doc05_foto_riesgo():
    tmp = SALIDA / "_tmp05.pdf"
    pdf("Informe de evaluación de riesgo N° 112-2026-MPU/ODC",
        "Oficina de Defensa Civil - Municipalidad Provincial de Utcubamba - 20/09/2026", [
            "## Peligros identificados en el terreno de la I.E. N° 16327",
            [["Peligro", "¿Existe?", "Nivel", "¿Antecedentes?", "Año del último evento", "¿Afectó al local?"],
             ["Sismos", "Sí", "Alto", "Sí", "2021", "Sí"],
             ["Lluvias intensas", "Sí", "Alto", "Sí", "2023", "Sí"],
             ["Inundaciones (pluvial)", "Sí", "Medio", "Sí", "2023", "No"],
             ["Vientos fuertes", "Sí", "Medio", "Sí", "2022", "No"],
             ["Deslizamientos", "Sí", "Bajo", "No", "-", "No"],
             ["Heladas", "No", "-", "-", "-", "-"],
             ["Friaje", "No", "-", "-", "-", "-"]],
            "El peligro que más afectó al local es el SISMO del 28 de noviembre de 2021 (M 7.5, epicentro en Amazonas). "
            "El local no fue afectado por el Fenómeno El Niño. Medidas: estructura sismorresistente de concreto armado, "
            "drenaje pluvial y cobertura con canaletas.",
            "Firma: Ing. Jaime Ernesto Torres Rubio (ficticio), evaluador del riesgo.",
        ], tmp)
    d = fitz.open(tmp)
    pix = d[0].get_pixmap(dpi=130)
    d.close()
    tmp.unlink()
    foto_de(pix.tobytes("png"), SALIDA / "05_Foto_Informe_Riesgo_Defensa_Civil.jpg")


def doc06_captura():
    (SALIDA / "06_Captura_ESCALE_padron_local_012574.png").write_bytes(captura_padron())


def doc07_escaneado():
    tmp = SALIDA / "_tmp07.pdf"
    pdf("MINUTA DE DONACIÓN DE TERRENO", "Cajaruro, 14 de marzo de 2009 (copia legalizada)", [
        "Conste por el presente documento la DONACIÓN que otorgan los esposos Sr. Teófilo Guevara Rojas y Sra. María "
        "Dolores Tapia de Guevara (ficticios), propietarios del predio rústico \"La Palmera\" del caserío Nuevo "
        "Horizonte, distrito de Cajaruro, a favor de la Escuela N° 16327 y del Ministerio de Educación.",
        [["Campo", "Dato"],
         ["Área donada", AREA_MINUTA],
         ["Perímetro", "198.00 ml"],
         ["Linderos", "Norte: trocha a San Juan de la Libertad; Sur: parcela de la familia Tapia; Este: canal de riego "
          "Huarangopampa; Oeste: parcela de la familia Guevara"],
         ["Firmas legalizadas", "Notario de Bagua Grande, 16/03/2009"],
         ["Inscripción en SUNARP", "NO inscrita"]],
        "## CERTIFICADO DE BÚSQUEDA CATASTRAL N° 2026-3318245 (ficticio) - SUNARP, Oficina Registral de Bagua",
        "Resultado: el polígono del terreno de la I.E. N° 16327 NO se superpone con predios inscritos. Situación del "
        "predio: NO inscrito. Titular según la minuta: privados (esposos Guevara Tapia). Se recomienda la inscripción y/o "
        "aclaración de dominio a favor del MINEDU, a cargo de la UGEL Utcubamba.",
    ], tmp)
    a_pdf_escaneado(escaneado(tmp, giro=0.8, dpi=105), SALIDA / "07_Minuta_donacion_y_Busqueda_catastral_ESCANEADO.pdf")
    tmp.unlink()


def doc08_word():
    vacs1, vacs2 = round(C1["total"] * FC_PS, 2), round(C2["total"] * FC_PS, 2)
    benef = INI_2025 + PRI_2025
    d = word()
    d.add_heading("Planteamiento técnico, costos, cronograma y evaluación social", level=1)
    d.add_paragraph(f"{IE} - Sub Gerencia de Estudios y Proyectos de la Municipalidad Provincial de Utcubamba")
    d.add_heading("1. Problema y causas", level=2)
    d.add_paragraph("Problema central: los niños de inicial y primaria de la I.E. N° 16327 reciben el servicio educativo "
                    "en aulas insuficientes y vulnerables a sismos.")
    word_tabla(d, [["Causa directa", "¿Aplica?"],
                   ["Insuficiente e inadecuada infraestructura educativa", "Sí"],
                   ["Alto riesgo de la integridad física de los alumnos y personal", "Sí"],
                   ["Insuficiente e inadecuado mobiliario educativo", "Sí"],
                   ["Insuficiente e inadecuado equipo educativo", "Sí"],
                   ["Baja cobertura del servicio educativo (inicial de 3 años sin aula)", "Sí"],
                   ["Bajo nivel del servicio educativo", "No"]])
    d.add_heading("2. Alternativas", level=2)
    d.add_paragraph("Alternativa 1 (recomendada): pabellones de concreto armado y albañilería, cobertura de calamina "
                    "termoacústica con aleros amplios y ventilación cruzada. Alternativa 2: estructura de madera tratada "
                    f"sobre plataforma de concreto (infraestructura {round((1 - FACTOR_ALT2) * 100)} % más barata, pero "
                    "con menor vida útil y peor comportamiento sísmico).")
    d.add_heading("3. Costos de inversión a precios de mercado (S/)", level=2)
    filas = [["Componente", "Alternativa 1", "Alternativa 2"]]
    for k, n in [("infra", "Infraestructura (GG 10 %, utilidad 8 %, IGV)"),
                 ("mob", "Mobiliario (inc. IGV)"), ("eq", "Equipo (inc. IGV)"),
                 ("intg", "Intangibles: gestión del riesgo y plan de mantenimiento (inc. IGV)"),
                 ("gestion", "Gestión del proyecto (2.5 %)"), ("et", "Expediente técnico (3.5 %)"),
                 ("sup", "Supervisión (4.5 %)"), ("liq", "Liquidación (0.5 %)"), ("ccc", "Control concurrente (0.5 %)"),
                 ("total", "COSTO TOTAL DE INVERSIÓN")]:
        filas.append([n, miles(C1[k]), miles(C2[k])])
    word_tabla(d, filas)
    d.add_heading("4. Cronograma (Alternativa 1)", level=2)
    d.add_paragraph(f"Fecha prevista de inicio de la ejecución: {INICIO_WORD}. Tipo de periodo: meses. Número de "
                    f"periodos: {N_PERIODOS}. Las fases y sus meses están en el diagrama:")
    word_imagen(d, gantt(), 16.5, "Figura 3. Diagrama de Gantt de la alternativa 1.")
    d.add_paragraph(f"Fecha prevista de inicio de operaciones: marzo de 2029. Horizonte de funcionamiento: {HORIZONTE} años.")
    d.add_heading("5. Operación y mantenimiento anual (S/)", level=2)
    word_tabla(d, [["Concepto", "Sin proyecto", "Con proyecto"],
                   ["Operación", miles(OP_SIN), miles(OP_CON)],
                   ["Mantenimiento", miles(MANT_SIN), miles(MANT_CON)]])
    d.add_heading("6. Evaluación social (costo-eficiencia)", level=2)
    word_tabla(d, [["Indicador", "Alternativa 1", "Alternativa 2"],
                   ["Costo de inversión a precios sociales (S/)", miles(vacs1), miles(vacs2)],
                   ["Beneficiarios", benef, benef],
                   ["Costo por beneficiario (S/)", miles(round(vacs1 / benef, 2)), miles(round(vacs2 / benef, 2))]])
    d.add_heading("7. Ejecución, financiamiento y sostenibilidad", level=2)
    word_tabla(d, [["Campo", "Dato"],
                   ["Modalidad de ejecución del expediente técnico", "Administración indirecta - Obras por Impuestos"],
                   ["Modalidad de ejecución de la obra", "Administración indirecta - Obras por Impuestos"],
                   ["Empresa privada", "Agroindustrial del Marañón S.A.C. (ficticio)"],
                   ["Fuente de financiamiento", "Recursos determinados (canon y sobrecanon; CIPRL)"],
                   ["¿Aporte de los beneficiarios?", "No"],
                   ["Unidad ejecutora presupuestal que asume la operación y mantenimiento", "UGEL Utcubamba"],
                   ["Órgano técnico responsable de la O&M", "UGEL Utcubamba (acta de compromiso, archivo 11)"],
                   ["Modalidad de elaboración de la FTE", "Administración directa (la propia UF de la Municipalidad)"]])
    d.add_paragraph("Profesionales responsables de la formulación:")
    word_tabla(d, [["Profesional", "DNI", "Especialidad", "Colegiatura"]] + [list(p) for p in PROFESIONALES])
    d.add_heading("8. Conclusión", level=2)
    d.add_paragraph("Resultado: VIABLE. El predio requiere inscripción y aclaración de dominio a favor del MINEDU (ver "
                    "archivo 07); la UGEL Utcubamba asume la operación y el mantenimiento.")
    d.save(SALIDA / "08_Planteamiento_Costos_Cronograma_Evaluacion.docx")


def doc09_excel():
    k = (1 + GG + UT) * (1 + IGV)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Costos_unitarios"
    ws.append([AVISO])
    ws.append(["Fuente: expedientes de I.E. rurales de Utcubamba aprobados en 2025 y cotizaciones en Bagua Grande. "
               "Fecha de actualización: 30/09/2026"])
    ws.append(["Gastos generales", GG])
    ws.append(["Utilidad", UT])
    ws.append(["IGV", IGV])
    ws.append([])
    ws.append(["Activo estratégico", "CU directo (S/ por m2)", "CU total (CD + GG + U + IGV)"])
    for act, cu in CU_DIRECTO.items():
        ws.append([act, cu, round(cu * k, 2)])
    ws = wb.create_sheet("Edificaciones")
    ws.append(["N° edificación", "Nombre", "N° de pisos", "Niveles educativos (I/P/S)"])
    for e in EDIFICACIONES:
        ws.append(list(e))
    ws = wb.create_sheet("Programa_Arquitectonico")
    ws.append(["N° edificación", "Piso", "Naturaleza (1=construcción)", "Ambiente", "Área (m2)",
               "Activo estratégico (Anexo 01)", "Niveles"])
    for ed, piso, nom, m2, act, niv in sorted(AMBIENTES, key=lambda a: (a[0], a[1])):
        ws.append([ed, piso, 1, nom, m2, act, niv])
    ws = wb.create_sheet("Obras_Exteriores")
    ws.append(["Naturaleza (1=construcción)", "Obra", "Metrado", "Unidad", "Activo (Anexo 02)", "Niveles",
               "CU directo (S/)"])
    for n, um, q, cu, act in EXTERIORES:
        ws.append([1, n, q, um, act, "I/P", cu])
    ws.append([])
    ws.append(["Obras provisionales, trabajos preliminares, seguridad y salud (tipo de activo: otros)"])
    ws.append(["Naturaleza", "Actividad", "Metrado", "Unidad", "Tipo de activo", "Niveles", "CU directo (S/)"])
    for n, um, q, cu in PROVISIONALES:
        ws.append([5 if n.startswith("Demolición") else 1, n, q, um, "otros", "I/P", cu])
    ws.append([])
    ws.append(["Obras de contingencia"])
    ws.append(["Actividad", "Cantidad", "Unidad física", "Metrado", "Unidad de medida", "Niveles", "CU directo (S/)"])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, cant, und, m, um, "I/P", cu])
    ws = wb.create_sheet("Mobiliario_Equipo")
    ws.append([f"Precios con IGV puestos en Lima; transporte y embalaje hasta Cajaruro: {TRANSPORTE}"])
    ws.append(["Kit", "Cantidad"])
    for n, q in KITS.items():
        ws.append([n, q])
    ws.append([])
    ws.append(["Tipo de ambiente", "Artículo", "¿Activo estratégico?", "M/E", "N° ambientes", "Cantidad por ambiente",
               "Precio unitario con IGV (S/)"])
    for f in MOB_EQ:
        ws.append(list(f))
    ws = wb.create_sheet("Evaluacion")
    ws.append(["Parámetro", "Alternativa 1", "Alternativa 2"])
    for fila in [("Tasa social de descuento", 0.08, 0.08), ("Factor de corrección de la inversión", FC_PS, FC_PS),
                 ("Valor residual", VR, VR), ("Factor de corrección de O&M", FC_OM, FC_OM),
                 ("Costo sin proyecto por año (S/)", OP_SIN + MANT_SIN, OP_SIN + MANT_SIN),
                 ("Operación con proyecto por año (S/)", OP_CON, OP_CON),
                 ("Mantenimiento con proyecto por año (S/)", MANT_CON, MANT_CON)]:
        ws.append(list(fila))
    ws = wb.create_sheet("Cronograma")
    ws.append(["Concepto", "Dato"])
    ws.append(["Fecha de inicio de ejecución", INICIO_EXCEL])  # conflicto a propósito con el Word (junio)
    ws.append(["Tipo de periodo", "meses"])
    ws.append(["Número de periodos", N_PERIODOS])
    for w in wb.worksheets:
        for col in "ABCDEFG":
            w.column_dimensions[col].width = 26
    for w, fila in ((wb["Costos_unitarios"], 7), (wb["Edificaciones"], 1), (wb["Programa_Arquitectonico"], 1),
                    (wb["Evaluacion"], 1), (wb["Cronograma"], 1)):
        for c in w[fila]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "09_Anexos_Costos_y_Programa_IE_16327.xlsx")


def doc10_correo():
    (SALIDA / "10_Correo_directora_matricula_inicial.txt").write_text(f"""{AVISO}

De: Prof. Gladys Marlene Rojas Cieza (directora de la I.E. N° 16327, ficticio)
Para: Sub Gerencia de Estudios y Proyectos - Municipalidad Provincial de Utcubamba
Fecha: 08/10/2026
Asunto: Corrección de la matrícula de inicial de 3 años (2025)

Ingeniero, buenas tardes:

Revisando el reporte del SIAGIE que les envié, la matrícula 2025 de inicial de 3 años NO es {MAT_INI['3 años'][-1]}:
son {MAT_3_CORREGIDA} niños. Dos niños llegaron por traslado en agosto y la UGEL los registró recién en noviembre,
después del corte. Por favor usen {MAT_3_CORREGIDA} para 3 años; las demás edades y los grados de primaria están bien.

También les confirmo que los niños de 3 años siguen estudiando en el comedor porque no tenemos aula para ellos.

Saludos,
Gladys Rojas
""", encoding="utf-8")


def doc11_mixto():
    tmp_oficio, tmp_acta = SALIDA / "_tmp11a.pdf", SALIDA / "_tmp11b.pdf"
    pdf("OFICIO N° 0517-2026-GRA/DREA/UGEL-U", "Bagua Grande, 30 de septiembre de 2026", [
        "Señor: Ing. Carlos Enrique Vílchez Saldaña, Sub Gerente de Estudios y Proyectos de la Municipalidad Provincial de "
        "Utcubamba (ficticio).",
        "Asunto: remite acta de compromiso de operación y mantenimiento - I.E. N° 16327.",
        "Me dirijo a usted para remitirle, en la página siguiente, el acta de compromiso firmada por la UGEL Utcubamba "
        "para la operación y el mantenimiento del proyecto, así como el compromiso de gestionar una plaza docente de "
        "inicial y una auxiliar.",
        "Atentamente,",
        "Mg. Wilder Hernán Altamirano Culqui (ficticio) - Director de la UGEL Utcubamba",
    ], tmp_oficio)
    pdf("ACTA DE COMPROMISO N° 041-2026-GRA/DREA/UGEL-U", "Bagua Grande, 29 de septiembre de 2026", [
        "La Unidad de Gestión Educativa Local de Utcubamba (Unidad Ejecutora 303 - Educación Utcubamba), representada por "
        "su director, se compromete a:",
        f"1. Asumir la operación y el mantenimiento de la infraestructura, mobiliario y equipamiento del proyecto \"{PROYECTO}\".",
        "2. Gestionar ante la DRE Amazonas una plaza docente de inicial y una auxiliar de educación.",
        f"3. Programar el mantenimiento con proyecto (S/ {miles(MANT_CON)} por año).",
        [["Cargo", "Nombre"],
         ["Director de la UGEL Utcubamba", "Mg. Wilder Hernán Altamirano Culqui (ficticio)"],
         ["Directora de la I.E. N° 16327", "Prof. Gladys Marlene Rojas Cieza (ficticio)"],
         ["Presidente de la APAFA", "Sr. Néstor Abel Guevara Tapia (ficticio)"]],
    ], tmp_acta)
    jpg = escaneado(tmp_acta, giro=-0.9, dpi=105)
    a_pdf_escaneado(jpg, SALIDA / "11_Oficio_UGEL_y_Acta_compromiso_OyM_ESCANEADA.pdf", base=tmp_oficio)
    tmp_oficio.unlink()
    tmp_acta.unlink()


def leeme():
    benef = INI_2025 + PRI_2025
    return f"""CASO DE PRUEBA FICTICIO - FTE EBR - {IE}, caserío Nuevo Horizonte, Cajaruro, Utcubamba, Amazonas
Código de local: 012574 (real, del padrón: Inicial - Jardín 1685957 y Primaria 0489559; todo lo demás es inventado)

Archivos (súbelos a la pestaña Archivos de una ficha EBR NUEVA):
  01  PDF   Datos generales, institucionalidad, brechas, área de influencia, población afectada, involucrados
            (+ logo y foto de dron decorativos)
  02  CSV   Matrícula SIAGIE 2021-2025 de inicial y primaria (separado por punto y coma)
  03  WORD  Estudio de mercado. OJO: el balance y el tamaño de INICIAL solo están en 2 IMÁGENES pegadas en el Word
  04  PDF   Infraestructura y servicios: SERVICIOS BÁSICOS solo en una IMAGEN escaneada; activos en texto; foto
  05  JPG   Foto de celular del informe de riesgo de Defensa Civil (PELIGROS: solo aquí con nivel y antecedentes)
  06  PNG   Captura del padrón ESCALE con el código de local y los dos códigos modulares
  07  PDF   TOTALMENTE ESCANEADO: minuta de donación + búsqueda catastral (PREDIO: solo aquí)
  08  WORD  Planteamiento, costos, O&M, evaluación, ejecución, financiamiento y responsables.
            OJO: las FASES del cronograma y sus meses solo están en un diagrama de Gantt (IMAGEN) pegado en el Word
  09  XLSX  Anexos: costos unitarios, edificaciones, ambientes, obras exteriores, mobiliario, evaluación, cronograma
  10  TXT   Correo de la directora: corrige la matrícula 2025 de 3 años ({MAT_INI['3 años'][-1]} -> {MAT_3_CORREGIDA})
  11  PDF   MIXTO: oficio de la UGEL con texto + ACTA DE COMPROMISO de O&M ESCANEADA (número del acta solo ahí)

NOTA: el servidor lee las imágenes de los PDF y también las pegadas en los Word (desde el 08/12/2026). Lo que está
solo en imágenes del 03 y del 08 (balance/tamaño de inicial y fases del cronograma) debe capturarse igual.

Qué debería pasar:
  - H100 = 012574: las fórmulas llenan ubigeo 010702, I.E. 16327 y los códigos modulares 1685957 y 0489559. Altitud 520.
  - 1.3 = MEJORAMIENTO Y AMPLIACIÓN. 4.1: INICIAL con brecha de calidad y de cobertura; PRIMARIA solo de calidad.
  - Sección 3: Gobierno Local, Municipalidad Provincial de Utcubamba (OPMI, UF y UEI municipales).
  - 7.1 población afectada: conflicto (ver abajo).
  - 8.1 (solo en la IMAGEN del 04): agua sin red -> (1) Pozo Propio; desagüe sin red -> (3) Zanja de Filtración;
    electricidad con red; telefonía -> (2) Señal de Celular; residuos -> (1) Recolección y quemado en la IE;
    gas -> (1) Balón de Gas; internet sin red.
  - 8.2.4: inicial 1 existente / 0 sin intervención / 1 a demoler; primaria 6 / 4 / 2; administración 1 a demoler;
    cocina 1 a demoler; SS.HH. 1 sin intervención.
  - 5.2: una sola institución educativa: «Se interviene» solo en la fila 1 (L107 y L108 vacías).
  - 8.2.5: la losa sin cobertura se reemplaza por una con cobertura: construcción en K324, no en K323.
  - 8.3, zonas afectadas: solo las aulas (Q339 = Sí, el sismo las desplazó); que el cerco o las redes existan y
    se reemplacen no es estar afectados. 9: ningún documento dice si se adjunta el informe técnico (H364 vacío).
  - 8.3 (solo en la FOTO 05): sismos Alto (afectó, 2021, el de mayor afectación), lluvias intensas Alto (afectó, 2023),
    inundación Medio, vientos fuertes Medio, deslizamientos Bajo; heladas y friaje no; El Niño = No.
  - 9 (solo en el ESCANEADO 07): predio NO inscrito, titular PRIVADOS ((C) Privados), área según minuta {AREA_MINUTA};
    requiere inscripción y/o aclaración de dominio a cargo de la DRE/UGEL.
    Área del levantamiento topográfico: {AREA_TOPO} (texto del 04). Van en celdas distintas de 9.1: las dos deben llenarse.
  - 14.2.1 inicial: demanda por edad (solo IMAGEN del Word 03); 14.2.2 primaria: demanda y oferta (0,0,30,30,30,30).
  - 14.3: beneficiarios inicial ciclo 2 = {INI_2025}, primaria = {PRI_2025}.
  - 15.1 NIVEL INICIAL (filas 633-637): aulas optimizadas 0, máximo {MAX_INI}, secciones 1,1,1 (solo IMAGEN del 03).
    15.1 NIVEL PRIMARIA (filas 647-651): optimizadas 0,0,1,1,1,1; máximo {MAX_PRI}; secciones 1 por grado.
  - 15.2 (solo en el GANTT del 08): {", ".join(f"{f.lower()} {a}-{b}" for f, a, b in rangos_meses())};
    mobiliario y equipo en los meses {MOB_MESES}. Tipo de periodo = meses ({N_PERIODOS}).
  - 18.4: UGEL Utcubamba; del acta ESCANEADA (11): Acta de compromiso N° 041-2026-GRA/DREA/UGEL-U.
  - 19: expediente técnico y obra por OBRAS POR IMPUESTOS (K976 y M976).
  - 20: Recursos determinados (K988). 21.1: Administración Directa (K995), sin consultora (21.3 vacío).
  - 21.2: DNI 40871236, 06125489 (con el cero inicial) y 45632178.

Anexos:
  - Anexo 01: fuente y fecha (30/09/2026), GG 0.10 / utilidad 0.08 / IGV 0.18 y CU total de {len(CU_DIRECTO)} activos.
  - Anexo 02: {len(EDIFICACIONES)} edificaciones de 1 piso, {len(AMBIENTES)} ambientes, {len(EXTERIORES)} obras exteriores,
    {len(PROVISIONALES)} provisionales (una es demolición) y 1 de contingencia.
  - Anexo 03: {len(KITS)} kits, {len(MOB_EQ)} artículos, transporte {TRANSPORTE}.
  - Anexo 05: tasa 0.08, factor de inversión {FC_PS}, valor residual {VR}, factor de O&M {FC_OM}.

Conflictos puestos a propósito (la revisión debería mostrarlos):
  - Matrícula 2025 de 3 años: {MAT_INI['3 años'][-1]} (CSV 02) vs {MAT_3_CORREGIDA} (correo 10, que la corrige).
  - Población afectada (7.1): {POB_AFECTADA_RESUMEN} (doc 01, nómina de marzo) vs {benef} (SIAGIE: {INI_2025} + {PRI_2025}).
  - Inicio de la ejecución: {INICIO_WORD} (Word 08) vs {INICIO_EXCEL} (Excel 09).

Análisis (cuadre): costo total de inversión alternativa 1 = S/ {miles(C1['total'])} (K815 debe cuadrar con el Word 08).
Alternativa 2: S/ {miles(C2['total'])}.
"""


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02_csv, doc03_word, doc04, doc05_foto_riesgo, doc06_captura, doc07_escaneado, doc08_word,
              doc09_excel, doc10_correo, doc11_mixto):
        f()
    (SALIDA / "LEEME.txt").write_text(leeme(), encoding="utf-8")
    print(f"Inicial: secciones {SECC_INI}, nuevas {NUEVAS_INI} · Primaria: secciones {SECC_PRI}, nuevas {NUEVAS_PRI}")
    print(f"Matrícula 2025: inicial {INI_2025}, primaria {PRI_2025} · ambientes {len(AMBIENTES)}")
    print(f"Costo total Alt1 S/ {miles(C1['total'])} · Alt2 S/ {miles(C2['total'])} · mant con proyecto {miles(MANT_CON)}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>8}  {p.name}")
