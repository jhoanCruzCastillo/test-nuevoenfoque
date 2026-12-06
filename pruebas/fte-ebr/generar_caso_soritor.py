"""Tercer caso de prueba FICTICIO de la FTE EBR: I.E.I. N° 310 "Mis Pequeños Exploradores", Soritor, Moyobamba, San Martín.

Distinto de Tinta (gobierno regional, primaria y secundaria, trimestres) y de Quinua (gobierno local, mejoramiento,
administración directa), para recorrer otras ramas de la ficha:
  - solo NIVEL INICIAL (ciclo II: 3, 4 y 5 años); MEJORAMIENTO Y AMPLIACIÓN con brecha de calidad y de cobertura;
  - GOBIERNO NACIONAL: OPMI del MINEDU, UF y UEI del PRONIED;
  - ejecución POR CONTRATA, FTE elaborada por una consultora (sección 21.3), fuente: recursos ordinarios;
  - selva alta: lluvias intensas, inundación pluvial y vientos fuertes; todo en un solo piso (norma de inicial);
  - agua de red pública pero SIN red de desagüe (pozo percolador); predio YA SANEADO a favor del MINEDU;
  - formatos: PDF con texto, CSV exportado del SIAGIE, dos Word, Excel, foto de celular (.jpg) y PDF escaneado.
Trae tres conflictos a propósito (área del terreno, matrícula 2025 y fecha de inicio), anotados en LEEME.txt.

El código de local 470779 es real (Padron_web: I.E.I. 310, Inicial - Jardín, Soritor, código modular 1119015) para
que las fórmulas de la ficha completen ubigeo, I.E. y códigos modulares; todo lo demás es inventado.
Uso:  python pruebas/fte-ebr/generar_caso_soritor.py  ->  pruebas/fte-ebr/caso-soritor/
"""
import csv
import io
import math
import random
from pathlib import Path

import fitz  # PyMuPDF: para la foto y el escaneo
import openpyxl
from docx import Document
from docx.shared import Pt
from openpyxl.styles import Font
from PIL import Image, ImageChops, ImageEnhance, ImageFilter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-soritor"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
IE = "I.E.I. N° 310 \"Mis Pequeños Exploradores\""
PIE = "I.E.I. N° 310 - Soritor, Moyobamba, San Martín"
PROYECTO = ("MEJORAMIENTO Y AMPLIACIÓN DEL SERVICIO DE EDUCACIÓN INICIAL DE LA INSTITUCIÓN EDUCATIVA INICIAL N° 310 "
            "MIS PEQUEÑOS EXPLORADORES, DISTRITO DE SORITOR, PROVINCIA DE MOYOBAMBA, DEPARTAMENTO DE SAN MARTÍN")
random.seed(470779)

# ---------------------------------------------------------------- demanda y tamaño
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
EDADES = ["3 años", "4 años", "5 años"]
MATRICULA = {"3 años": [36, 39, 41, 43, 45], "4 años": [38, 37, 42, 44, 46], "5 años": [35, 39, 38, 43, 45]}
MATRICULA_MARZO_2025 = 131  # nómina de inicio de año (doc 01): conflicto a propósito con el SIAGIE de octubre (136)
TASA = 0.008  # crecimiento anual de la demanda (población de 3 a 5 años + captación de no matriculados)
MAX_AULA = 25
AULAS_EXIST = 4  # 3 de madera (2008) + 1 de concreto (2014)
AULAS_OPT = 1  # la de concreto, se asigna a 5 años
HORIZONTE = 10
POB_3_5 = 162  # niños de 3 a 5 años en el área de influencia (2025)
EN_PRONOEI = 8  # atendidos por el PRONOEI "Semillitas" del caserío Nuevo Edén


def total(i):
    return sum(v[i] for v in MATRICULA.values())


MAT_2025 = total(-1)
PROY = {e: [round(MATRICULA[e][-1] * (1 + TASA) ** t) for t in range(HORIZONTE + 1)] for e in EDADES}
SECC = {e: max(1, math.ceil(max(PROY[e]) / MAX_AULA)) for e in EDADES}
OFERTA_OPT = {"3 años": 0, "4 años": 0, "5 años": AULAS_OPT}
NUEVAS = sum(SECC.values()) - AULAS_OPT
NO_MATRIC = POB_3_5 - MAT_2025 - EN_PRONOEI
BENEF = MAT_2025

# ---------------------------------------------------------------- programa arquitectónico (Anexo 2)
EDIFICACIONES = [  # (N°, nombre, pisos, niveles) - inicial siempre en un piso
    (1, "Pabellón A - Aulas de inicial y SS.HH.", 1, "I"),
    (2, "Pabellón B - Sala de psicomotricidad, dirección y servicios", 1, "I"),
]
CU_DIRECTO = {  # S/ por m2, costo directo, por activo estratégico del Anexo 01 (precios de Moyobamba)
    "Aula de Educación Inicial": 2390,
    "Sala de Psicomotricidad": 2510,
    "Ambiente de Administración y/o Gestión Pedagógica": 2330,
    "Ambiente de preparación y expendio de alimentos": 2620,
    "Depósito": 1980,
    "SS.HH. y/o vestidores (SS.HH.)": 2870,
}
AMBIENTES = []  # (edificación, piso, nombre, m2, activo, niveles)
for _i in range(NUEVAS):
    AMBIENTES.append((1, 1, f"Aula de inicial {_i + 1}", 62, "Aula de Educación Inicial", "I"))
AMBIENTES += [
    (1, 1, "SS.HH. niños y niñas - bloque 1", 16, "SS.HH. y/o vestidores (SS.HH.)", "I"),
    (1, 1, "SS.HH. niños y niñas - bloque 2", 16, "SS.HH. y/o vestidores (SS.HH.)", "I"),
    (2, 1, "Sala de psicomotricidad", 88, "Sala de Psicomotricidad", "I"),
    (2, 1, "Dirección y sala de docentes", 42, "Ambiente de Administración y/o Gestión Pedagógica", "I"),
    (2, 1, "Cocina y almacén de alimentos (Qali Warma)", 34, "Ambiente de preparación y expendio de alimentos", "I"),
    (2, 1, "Depósito de material educativo", 15, "Depósito", "I"),
    (2, 1, "SS.HH. docentes y personal", 9, "SS.HH. y/o vestidores (SS.HH.)", "I"),
]
EXTERIORES = [  # (nombre, unidad, metrado, CU directo, activo del Anexo 02)
    ("Cerco perimétrico de albañilería con portada", "ml", 198, 410, "Cercos y/o Portadas"),
    ("Patio y área de juegos con piso de caucho", "m2", 380, 165, "Espacios Exteriores"),
    ("Veredas techadas y rampas", "m2", 210, 240, "Espacios Exteriores"),
    ("Drenaje pluvial con canaletas y cunetas", "ml", 165, 185, "Instalaciones exteriores de Servicios Básicos"),
    ("Biodigestor y pozo de percolación", "glb", 1, 18500, "Instalaciones exteriores de Servicios Básicos"),
]
PROVISIONALES = [  # (nombre, unidad, metrado, CU directo)
    ("Cartel de obra 3.60 x 2.40 m", "und", 1, 2350),
    ("Almacén y caseta de guardianía", "glb", 1, 11800),
    ("Demolición de 3 aulas de madera y SS.HH. existentes", "m2", 215, 38),
    ("Trazo, nivelación y replanteo", "m2", 2452.3, 1.6),
    ("Seguridad y salud en obra", "glb", 1, 9600),
]
CONTINGENCIA = [("Alquiler y acondicionamiento de local temporal para aulas", 3, "amb", 180, "m2", 95)]
# Mobiliario y equipo (Anexo 03): (tipo de ambiente, artículo, ¿estratégico?, M/E, n° ambientes, cantidad, precio con IGV)
MOB_EQ = [
    ("Aula de Educación Inicial", "Mesa trapezoidal para niños de 3 a 5 años", "Si", "M", NUEVAS, 8, 265),
    ("Aula de Educación Inicial", "Silla apilable para inicial", "Si", "M", NUEVAS, 25, 78),
    ("Aula de Educación Inicial", "Estante bajo de sectores de juego", "Si", "M", NUEVAS, 4, 520),
    ("Aula de Educación Inicial", "Pizarra acrílica baja 2.40 m", "Si", "M", NUEVAS, 1, 480),
    ("Aula de Educación Inicial", "Escritorio y silla de la docente", "Si", "M", NUEVAS, 1, 890),
    ("Aula de Educación Inicial", "Equipo de sonido con micrófono", "Si", "E", NUEVAS, 1, 1150),
    ("Aula de Educación Inicial", "Laptop para la docente", "Si", "E", NUEVAS, 1, 3050),
    ("Sala de psicomotricidad", "Módulos de psicomotricidad de espuma (juego de 24)", "Si", "M", 1, 1, 6800),
    ("Sala de psicomotricidad", "Colchonetas de 1.20 x 0.60 m", "Si", "M", 1, 20, 165),
    ("Sala de psicomotricidad", "Espejo de seguridad con baranda", "Si", "M", 1, 1, 2400),
    ("Sala de psicomotricidad", "Proyector multimedia con parlantes", "Si", "E", 1, 1, 3600),
    ("Cocina", "Mesa de trabajo de acero inoxidable", "No", "M", 1, 2, 1450),
    ("Cocina", "Cocina industrial de 3 hornillas", "No", "E", 1, 1, 1980),
    ("Cocina", "Refrigeradora de 14 pies", "No", "E", 1, 1, 2650),
    ("Otros Espacios", "Escritorio de dirección y archivadores", "No", "M", 1, 1, 4300),
    ("Otros Espacios", "Computadora e impresora multifuncional para dirección", "No", "E", 1, 1, 4100),
]
KITS = {  # Anexo 03: kits según n° de ambientes
    "Kit de Mobiliario de Aula de Educación Inicial": NUEVAS,
    "Kit de Mobiliario de Sala de psicomotricidad": 1,
    "Kit de Mobiliario de Cocina": 1,
    "Kit de Mobiliario de Otros Espacios": 1,
    "Kit de Equipamiento de Aula de Educación Inicial": NUEVAS,
    "Kit de Equipamiento de Sala de psicomotricidad": 1,
    "Kit de Equipamiento de Cocina": 1,
    "Kit de Equipamiento de Otros Espacios": 1,
}
TRANSPORTE = 0.06  # Moyobamba: flete desde Lima/Chiclayo
MOBILIARIO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "M") * (1 + TRANSPORTE) / 1.18, 2)
EQUIPO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "E") * (1 + TRANSPORTE) / 1.18, 2)
INTANGIBLE = 15_500  # plan de capacitación docente en el uso de los nuevos espacios
GG, UT, IGV = 0.10, 0.10, 0.18  # por contrata: utilidad real del contratista


def con_indirectos(cd):
    return round(cd * (1 + GG + UT) * (1 + IGV), 2)


CD_EDIF = sum(m2 * CU_DIRECTO[act] for _, _, _, m2, act, _ in AMBIENTES)
CD_EXT = sum(q * cu for _, _, q, cu, _ in EXTERIORES)
CD_PROV = round(sum(q * cu for _, _, q, cu in PROVISIONALES), 2)
CD_CONT = sum(m * cu for _, _, _, m, _, cu in CONTINGENCIA)
CD_INFRA_1 = round(CD_EDIF + CD_EXT + CD_PROV + CD_CONT, 2)
INFRA = []  # (activo, n° ambientes, m2, CU directo)
for act, cu in CU_DIRECTO.items():
    amb = [x for x in AMBIENTES if x[4] == act]
    if amb:
        INFRA.append((act, len(amb), sum(x[3] for x in amb), cu))
FACTOR_ALT2 = 1.08  # módulos prefabricados de estructura metálica y paneles termoacústicos
CD_INFRA_2 = round(CD_INFRA_1 * FACTOR_ALT2, 2)


def costos(cd_infra):
    infra = con_indirectos(cd_infra)
    mob, eq, intg = round(MOBILIARIO * 1.18, 2), round(EQUIPO * 1.18, 2), round(INTANGIBLE * 1.18, 2)
    comp = infra + mob + eq + intg
    gestion, et, sup, liq = (round(comp * p, 2) for p in (0.03, 0.04, 0.05, 0.005))
    ccc = round((comp + gestion + et + sup + liq) * 0.005, 2)
    return dict(infra=infra, mob=mob, eq=eq, intg=intg, gestion=gestion, et=et, sup=sup, liq=liq, ccc=ccc,
                total=round(comp + gestion + et + sup + liq + ccc, 2))


C1, C2 = costos(CD_INFRA_1), costos(CD_INFRA_2)
FC_PS, FC_OM = 0.79, 0.81
OYM_SIN, MANT_SIN = 286_000, 9_800
OYM_CON = 341_000  # dos docentes y una auxiliar más por las secciones nuevas
MANT_CON = round(0.012 * C1["infra"] + 0.03 * (MOBILIARIO + EQUIPO), 2)


def miles(x):
    return f"{x:,.2f}"


# ---------------------------------------------------------------- PDF
EST = getSampleStyleSheet()
H1, H2, P = EST["Title"], EST["Heading2"], EST["BodyText"]
H1.fontSize = 15


def tabla(filas, anchos=None):
    t = Table([[Paragraph(str(c), P) for c in f] for f in filas], colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6f2ef")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def pdf(nombre, titulo, subtitulo, bloques, destino=None):
    def pie(c, d):
        c.saveState()
        c.setFont("Helvetica-Oblique", 7.5)
        c.drawString(1.8 * cm, A4[1] - 1.1 * cm, AVISO)
        c.drawString(1.8 * cm, 1.0 * cm, f"{PIE}   ·   Página {d.page}")
        c.restoreState()

    destino = destino or SALIDA / nombre
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.7 * cm, bottomMargin=1.6 * cm)
    story = [Paragraph(titulo, H1), Paragraph(subtitulo, P), Spacer(1, 8)]
    for b in bloques:
        if isinstance(b, str):
            story.append(Paragraph(b[3:], H2) if b.startswith("## ") else Paragraph(b, P))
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


# ---------------------------------------------------------------- documentos
def doc01():
    pdf("01_Diagnostico_y_Datos_Generales_IEI_310.pdf", "Diagnóstico y datos generales del proyecto",
        f"{IE} - UGEL Moyobamba - noviembre 2026", [
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Naturaleza de la intervención", "MEJORAMIENTO Y AMPLIACIÓN (se reemplazan 3 aulas de madera y se amplía "
              "la capacidad para atender a los niños de 3 a 5 años que hoy no se matriculan)"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Servicio educativo intervenido", "Educación Inicial - ciclo II (3, 4 y 5 años), Inicial - Jardín (EBR)"],
             ["Función / división / grupo funcional", "22 Educación / 047 Educación Básica / 0103 Educación Inicial"],
             ["Sector responsable", "Educación"],
             ["Código de local educativo", "470779 (real, del Padron_web; el resto de datos es ficticio)"],
             ["Código modular", "1119015"],
             ["Ubicación", "Soritor, distrito de Soritor (UBIGEO 220105), provincia de Moyobamba, departamento de San Martín"],
             ["Dirección", "Jr. Las Orquídeas cuadra 4 s/n, Soritor"],
             ["Altitud", "874 msnm"],
             ["Coordenadas (WGS84)", "Latitud -6.1358, Longitud -77.0953"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"],
             ["OPMI", "Gobierno Nacional", "Ministerio de Educación",
              "Oficina de Programación Multianual de Inversiones del MINEDU", "Econ. Luis Alberto Paredes Ruiz (ficticio)"],
             ["UF", "Gobierno Nacional", "Ministerio de Educación",
              "Unidad Formuladora del Programa Nacional de Infraestructura Educativa - PRONIED",
              "Arq. Milagros Tapullima Saavedra (ficticio)"],
             ["UEI", "Gobierno Nacional", "Ministerio de Educación",
              "Unidad Gerencial de Estudios y Obras - PRONIED", "Ing. Raúl Enrique Vásquez Pinedo (ficticio)"],
             ["UEP", "-", "-", "Programa Nacional de Infraestructura Educativa - PRONIED (pliego 010, UE 108)", "-"]],
            "## 3. Brechas que atiende (PMI 2027-2029 del Sector Educación)",
            [["Indicador", "Espacio geográfico", "Año base", "Valor (%)", "Contribución del proyecto"],
             ["Porcentaje de instalaciones educativas que brindan el servicio de educación inicial con capacidad "
              "instalada inadecuada", "Distrito", "2025", "68.20", "1 (una instalación educativa)"],
             ["Porcentaje de personas no matriculadas en el nivel inicial respecto a la población en edad de recibir "
              "el servicio", "Distrito", "2025", "14.80", f"{NO_MATRIC} niños que se incorporan al servicio"]],
            "Tipo de brecha: brecha de calidad (aulas de madera sin condiciones) y brecha de cobertura (niños de 3 a 5 años "
            "del área de influencia que no están matriculados en ningún servicio).",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito", "UBIGEO"],
             ["1", "Soritor", "San Martín", "Moyobamba", "Soritor", "220105"],
             ["2", "Nuevo Edén", "San Martín", "Moyobamba", "Soritor", "220105"],
             ["3", "La Libertad", "San Martín", "Moyobamba", "Soritor", "220105"]],
            "Área de influencia: barrios del sector sur de Soritor y los caseríos Nuevo Edén y La Libertad (a 2.5 y 4 km por "
            "trocha carrozable). Soritor está a 34 km de Moyobamba por la carretera Fernando Belaunde Terry.",
            "## 5. Población afectada",
            # Conflicto a propósito: la nómina de marzo (131) frente al SIAGIE de octubre (136, archivo 02).
            f"Población afectada: {MATRICULA_MARZO_2025} niños y niñas (nómina de matrícula a marzo de 2025), "
            "6 docentes, 2 auxiliares y 1 directora sin aula a cargo.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"],
             ["Niños y niñas de 3 a 5 años", "Local", "I.E.I. N° 310", "Beneficiario",
              "Aulas seguras, frescas y sin goteras", "Asistencia regular"],
             ["Padres de familia (APAFA)", "Local", "APAFA I.E.I. N° 310", "Cooperante",
              "Que sus hijos estudien cerca de casa", "Vigilancia comunal de la obra"],
             ["Municipalidad Distrital de Soritor", "Local", "Municipalidad Distrital de Soritor", "Cooperante",
              "Ordenar el drenaje pluvial del barrio", "Factibilidad de agua y limpieza pública"],
             ["UGEL Moyobamba", "Regional", "Gobierno Regional de San Martín", "Cooperante", "Cerrar brechas de inicial",
              "Plazas docentes y de auxiliares para las secciones nuevas"],
             ["PRONIED", "Nacional", "Ministerio de Educación", "Cooperante", "Ejecutar la inversión",
              "Financiamiento con recursos ordinarios"]],
        ])


def doc02_csv():
    """Exportación del SIAGIE: matrícula por año, edad y sección (separador ';', como sale del sistema)."""
    ruta = SALIDA / "02_Matricula_SIAGIE_2021_2025.csv"
    with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["# " + AVISO])
        w.writerow(["# Reporte de matrícula por sección - SIAGIE - corte al 30/10 de cada año - código modular 1119015 - "
                    "código de local 470779"])
        w.writerow(["anio", "nivel", "edad", "seccion", "turno", "matriculados", "hombres", "mujeres"])
        secciones = {"3 años": ["Ositos", "Patitos"], "4 años": ["Girasoles", "Loritos"], "5 años": ["Estrellitas", "Delfines"]}
        for i, anio in enumerate(ANIOS_HIST):
            for e in EDADES:
                n = MATRICULA[e][i]
                a = n // 2 + n % 2
                for sec, cant in zip(secciones[e], (a, n - a)):
                    h = cant // 2 + random.choice((0, 1)) if cant > 1 else cant
                    w.writerow([anio, "Inicial - Jardín", e, sec, "Mañana", cant, h, cant - h])
        w.writerow([])
        w.writerow(["# Total 2025", "", "", "", "", MAT_2025, "", ""])
    return ruta


def doc03():
    hist = [["Edad"] + [str(a) for a in ANIOS_HIST]]
    for e in EDADES:
        hist.append([e] + MATRICULA[e])
    hist.append(["<b>Total</b>"] + [f"<b>{total(i)}</b>" for i in range(5)])
    balance = [["Año"] + [str(t) for t in range(HORIZONTE + 1)]]
    for e in EDADES:
        balance.append([f"Demanda {e}"] + PROY[e])
        balance.append([f"Oferta optimizada {e}"] + [OFERTA_OPT[e] * MAX_AULA] * (HORIZONTE + 1))
    ciclo1 = [["Edad", "Oferta", "Demanda", "Comentario"],
              ["De 0 a 1 año", 0, 0, "Ciclo I: no se interviene (lo atiende el programa Cuna Más)"],
              ["De 1 a 2 años", 0, 0, "Ciclo I: no se interviene"],
              ["De 2 a menos de 3 años", 0, 0, "Ciclo I: no se interviene"]]
    pdf("03_Estudio_de_Mercado_Demanda_Oferta_Inicial.pdf", "Estudio de mercado: demanda, oferta y tamaño",
        f"{IE} - Unidad Formuladora del PRONIED", [
            "## 1. Fuentes, metodología y supuestos",
            f"Fuentes: SIAGIE (matrícula 2021-2025, archivo 02), ESCALE, INEI (población estimada de 3 a 5 años) y padrón "
            f"del PRONOEI Semillitas. Horizonte de evaluación: {HORIZONTE} años. La demanda crece "
            f"{TASA * 100:.1f} % anual por el crecimiento de la población de 3 a 5 años y la captación de los niños que hoy "
            f"no se matriculan. Máximo {MAX_AULA} estudiantes por aula (norma técnica de inicial). Un solo turno (mañana). "
            "Las secciones se calculan con el año de mayor demanda, por edad.",
            "## 2. Población de referencia",
            [["Concepto", "Niños de 3 a 5 años (2025)"],
             ["Población del área de influencia", POB_3_5],
             ["Matriculados en la I.E.I. N° 310 (SIAGIE, octubre)", MAT_2025],
             ["Atendidos por el PRONOEI Semillitas", EN_PRONOEI],
             ["No matriculados en ningún servicio", NO_MATRIC]],
            "## 3. Matrícula histórica (SIAGIE)", hist,
            "## 4. Ciclo I (0 a menos de 3 años)", ciclo1,
            "## 5. Balance oferta - demanda (ciclo II)", balance,
            "## 6. Tamaño",
            [["Concepto", "3 años", "4 años", "5 años", "Total"],
             ["Aulas optimizadas (existentes que no requieren intervención)", 0, 0, AULAS_OPT, AULAS_OPT],
             ["Máximo de estudiantes por aula", MAX_AULA, MAX_AULA, MAX_AULA, "-"],
             ["Secciones turno mañana (año de mayor demanda)", SECC["3 años"], SECC["4 años"], SECC["5 años"],
              sum(SECC.values())],
             ["Aulas nuevas a construir", SECC["3 años"], SECC["4 años"], SECC["5 años"] - AULAS_OPT, NUEVAS]],
            f"Beneficiarios directos: {BENEF} estudiantes de Educación Inicial (ciclo 2), unidad de medida: estudiantes "
            "(matrícula SIAGIE 2025). Ciclo 1, primaria, secundaria y básica alternativa: 0.",
        ])


def doc04_word():
    d = word()
    d.add_heading("Estudio de topografía, mecánica de suelos y evaluación de peligros", level=1)
    d.add_paragraph(f"{IE} - Informe técnico N° 112-2026-CAA/PRONIED (Consultores Andinos Amazónicos S.A.C., ficticio)")
    d.add_heading("1. Levantamiento topográfico (Terreno 01)", level=2)
    word_tabla(d, [["Campo", "Dato"],
                   ["¿Se adjunta estudio topográfico?", "Sí, con plano perimétrico y curvas de nivel cada 0.25 m"],
                   ["Área del terreno (levantamiento topográfico)", "2,452.30 m2"],
                   ["Área del terreno útil", "2,310.00 m2 (se descuenta la franja de la cuneta del Jr. Las Orquídeas)"],
                   ["Perímetro del terreno", "198.40 m"],
                   ["Forma del terreno", "Rectangular"],
                   ["Pendiente promedio", "2 % (plano); el patio se aniega en lluvias fuertes"],
                   ["Cerco perimétrico", "Sí cuenta, de malla y madera, deteriorado"],
                   ["Cota de nivel", "874 msnm"]])
    d.add_heading("2. Mecánica de suelos", level=2)
    word_tabla(d, [["Campo", "Dato"],
                   ["¿Se adjunta informe de mecánica de suelos?", "Sí (4 calicatas a 3.0 m)"],
                   ["Tipo de suelo predominante", "Limo arcilloso de mediana plasticidad (ML-CL)"],
                   ["Capacidad portante admisible", "0.92 kg/cm2 a 1.50 m de profundidad"],
                   ["Nivel freático", "A 2.40 m en época de lluvias"],
                   ["Recomendación", "Cimentación con zapatas y vigas de cimentación, falso piso elevado 0.30 m sobre la "
                    "vereda y drenaje pluvial perimetral"]])
    d.add_heading("3. Peligros identificados", level=2)
    word_tabla(d, [["Peligro", "¿Existe?", "Nivel", "Detalle", "Año del último evento"],
                   ["Sismos", "Sí", "Alto", "Zona sísmica 3 (Norma E.030); sismos de Moyobamba 1990-1991 y Lagunas 2019", "2019"],
                   ["Lluvias intensas", "Sí", "Alto", "Noviembre a abril, más de 1,400 mm al año", "2025"],
                   ["Inundaciones (pluviales)", "Sí", "Medio", "El patio y las aulas de madera se inundan 10-15 cm", "2025"],
                   ["Vientos fuertes", "Sí", "Medio", "Se volaron calaminas de dos aulas", "2023"],
                   ["Deslizamientos", "Sí", "Bajo", "Talud del jirón posterior, de 1.2 m", "2021"],
                   ["Heladas", "No", "-", "-", "-"],
                   ["Huaycos", "No", "-", "-", "-"]])
    d.add_paragraph("Peligro que ha causado daño a la I.E.: inundación pluvial de febrero de 2025 (se suspendieron clases "
                    "4 días y se perdió material educativo de dos aulas).")
    d.save(SALIDA / "04_Topografia_Suelos_y_Peligros.docx")


def doc05(destino=None):
    return pdf("05_Infraestructura_Servicios_y_Predio.pdf", "Diagnóstico de infraestructura, servicios y predio",
               f"{IE} - visita de campo del 21/10/2026", [
                   "## 1. Servicios básicos",
                   [["Servicio", "¿Red pública?", "Si no: cómo se abastece", "Comentario"],
                    ["Agua", "Sí", "-", "EPS Moyobamba; solo 2 caños en el patio, sin lavaderos a la altura de los niños"],
                    ["Desagüe", "No", "(2) Pozo Percolador", "La red pública no llega al jirón; el pozo colapsa en lluvias"],
                    ["Electricidad", "Sí", "-", "Electro Oriente; instalación expuesta en las aulas de madera"],
                    ["Alumbrado público", "Sí", "-", "-"],
                    ["Telefonía", "No", "(2) Señal de Celular", "-"],
                    ["Internet", "No", "(2) Señal de Celular", "Plan de datos de la directora"],
                    ["Gestión de residuos sólidos", "Sí", "-", "Recolección municipal martes y viernes"],
                    ["Gas natural", "No", "(1) Balón de Gas", "Para la cocina de Qali Warma"]],
                   "## 2. Condición de la infraestructura",
                   [["Especialidad", "Descripción"],
                    ["Arquitectura", "3 aulas de madera (2008) con piso de cemento pulido rajado, sin cielo raso y con "
                     "goteras; 1 aula de concreto (2014) en buen estado."],
                    ["Estructuras", "Las aulas de madera tienen pies derechos con pudrición en la base: demoler."],
                    ["Instalaciones eléctricas", "Cableado expuesto, sin pozo a tierra ni interruptor diferencial."],
                    ["Instalaciones sanitarias", "Un solo SS.HH. con 2 inodoros de adulto; no hay aparatos para niños."]],
                   "## 3. Activos existentes",
                   [["Activo", "Total", "No requieren intervención", "Requieren demolición"],
                    ["Aula de Educación Inicial", AULAS_EXIST, AULAS_OPT, AULAS_EXIST - AULAS_OPT],
                    ["Sala de Psicomotricidad", 0, 0, 0],
                    ["SS.HH. y/o vestidores", 1, 0, 1],
                    ["Ambiente de Administración y/o Gestión Pedagógica", 0, 0, 0],
                    ["Ambiente de preparación y expendio de alimentos", 0, 0, 0]],
                   "Activos complementarios: cerco perimétrico (sí existe, se interviene: construcción), espacios exteriores "
                   "(patio de tierra, se interviene), instalaciones exteriores de servicios básicos (pozo percolador, se "
                   "reemplaza por biodigestor).",
                   "## 4. Predio (Predio 01)",
                   [["Campo", "Dato"],
                    ["¿Saneado a favor del MINEDU?", "Sí"],
                    ["Titular registral", "Ministerio de Educación"],
                    ["Partida registral", "N° 11045678 - Zona Registral N° III, Sede Moyobamba (ficticio)"],
                    # Conflicto a propósito con el levantamiento topográfico (2,452.30 m2).
                    ["Área según partida registral", "2,500.00 m2"],
                    ["¿Se requieren arreglos institucionales?", "No"],
                    ["Disponibilidad física", "Sí, libre de ocupantes y sin cargas"]],
                   "Se adjunta copia literal de la partida, escaneada (archivo 07).",
               ], destino)


def doc08_word():
    vacs1, vacs2 = round(C1["total"] * FC_PS, 2), round(C2["total"] * FC_PS, 2)
    d = word()
    d.add_heading("Planteamiento técnico, costos, cronograma y evaluación social", level=1)
    d.add_paragraph(f"{IE} - Unidad Formuladora del PRONIED - elaborado por Consultores Andinos Amazónicos S.A.C.")
    d.add_heading("1. Problema, causas y medios", level=2)
    d.add_paragraph("Problema central: limitado acceso de los niños y niñas de 3 a 5 años a un servicio de educación "
                    f"inicial en condiciones adecuadas en la {IE}.")
    word_tabla(d, [["Causa directa", "¿Aplica?"],
                   ["Insuficiente e inadecuada infraestructura educativa", "Sí"],
                   ["Alto riesgo de la integridad física de los alumnos y personal", "Sí"],
                   ["Insuficiente e inadecuado mobiliario educativo", "Sí"],
                   ["Insuficiente e inadecuado equipo educativo", "Sí"],
                   ["Baja cobertura del servicio educativo", "Sí"],
                   ["Bajo nivel del servicio educativo", "No"]])
    d.add_paragraph("Los medios fundamentales son los mismos que las causas, en positivo; incluye el incremento en la "
                    "cobertura del servicio educativo.")
    d.add_heading("2. Alternativas", level=2)
    d.add_paragraph("Alternativa 1 (recomendada): concreto armado y albañilería, techo inclinado de calamina "
                    "termoacústica con cielo raso. Alternativa 2: módulos prefabricados de estructura metálica y paneles "
                    f"termoacústicos (infraestructura {round((FACTOR_ALT2 - 1) * 100)} % más cara por el flete a Soritor).")
    d.add_heading("3. Costos de inversión a precios de mercado (S/)", level=2)
    filas = [["Componente", "Alternativa 1", "Alternativa 2"]]
    for k, n in [("infra", "Infraestructura (GG 10 %, utilidad 10 %, IGV)"), ("mob", "Mobiliario (inc. IGV)"),
                 ("eq", "Equipo (inc. IGV)"), ("intg", "Intangibles: capacitación docente (inc. IGV)"),
                 ("gestion", "Gestión del proyecto (3 %)"), ("et", "Expediente técnico (4 %)"),
                 ("sup", "Supervisión (5 %)"), ("liq", "Liquidación (0.5 %)"), ("ccc", "Control concurrente (0.5 %)"),
                 ("total", "COSTO TOTAL DE INVERSIÓN")]:
        filas.append([n, miles(C1[k]), miles(C2[k])])
    word_tabla(d, filas)
    d.add_heading("4. Cronograma (Alternativa 1)", level=2)
    # Conflicto a propósito: el Excel de anexos dice agosto de 2027.
    d.add_paragraph("Fecha prevista de inicio de la ejecución: julio de 2027. Tipo de periodo: meses. Número de periodos: 16. "
                    "Obras civiles definitivas: 7 periodos; obras de contingencia: 8 periodos (el local temporal se alquila "
                    "mientras dura la obra y el traslado).")
    word_tabla(d, [["Fase", "Alternativa 1 (meses)", "Alternativa 2 (meses)"],
                   ["Contratación del expediente técnico", 2, 2], ["Elaboración del expediente técnico", 3, 3],
                   ["Revisión y aprobación del expediente técnico", 1, 1], ["Contratación de la ejecución", 2, 2],
                   ["Ejecución del proyecto", 7, 5], ["Recepción y liquidación", 1, 1]])
    d.add_paragraph(f"Fecha prevista de inicio de operaciones: marzo de 2029. Horizonte de funcionamiento: {HORIZONTE} años.")
    d.add_heading("5. Operación y mantenimiento anual (S/)", level=2)
    word_tabla(d, [["Concepto", "Sin proyecto", "Con proyecto"],
                   ["Operación", miles(OYM_SIN), miles(OYM_CON)],
                   ["Mantenimiento", miles(MANT_SIN), miles(MANT_CON)]])
    d.add_heading("6. Evaluación social (costo-eficiencia)", level=2)
    word_tabla(d, [["Indicador", "Alternativa 1", "Alternativa 2"],
                   ["Costo de inversión a precios sociales (S/)", miles(vacs1), miles(vacs2)],
                   ["Beneficiarios", BENEF, BENEF],
                   ["Costo por beneficiario (S/)", miles(round(vacs1 / BENEF, 2)), miles(round(vacs2 / BENEF, 2))]])
    d.add_heading("7. Ejecución, financiamiento y sostenibilidad", level=2)
    word_tabla(d, [["Campo", "Dato"],
                   ["Modalidad de ejecución", "Administración indirecta - por contrata (expediente técnico y obra)"],
                   ["Fuente de financiamiento", "Recursos ordinarios"],
                   ["¿Aporte de los beneficiarios?", "No. Financiado íntegramente con recursos públicos"],
                   ["Unidad ejecutora presupuestal que financia", "Programa Nacional de Infraestructura Educativa - PRONIED"],
                   ["Operación y mantenimiento", "UGEL Moyobamba - Acta de compromiso N° 027-2026-UGEL-MOY (ficticio)"],
                   ["Modalidad de elaboración de la FTE", "Administración indirecta - por contrata"]])
    d.add_paragraph("Profesionales responsables de la formulación:")
    word_tabla(d, [["Profesional", "DNI", "Especialidad", "Colegiatura"],
                   ["Arq. Milagros Tapullima Saavedra", "45000011", "Arquitecto", "CAP 18734"],
                   ["Ing. Jorge Luis Fasabi Rengifo", "45000012", "Ingeniero Civil", "CIP 198442"],
                   ["Econ. Karina Isabel Del Águila Ríos", "45000013", "Economista", "CEP 07721"]])
    d.add_paragraph("Consultora que elaboró la FTE:")
    word_tabla(d, [["Razón social", "RUC", "N° de contrato", "Fecha de contrato"],
                   ["Consultores Andinos Amazónicos S.A.C. (ficticio)", "20612345671",
                    "Contrato N° 045-2026-MINEDU/VMGI-PRONIED", "12/08/2026"]])
    d.add_heading("8. Conclusión", level=2)
    d.add_paragraph("Resultado: VIABLE. El predio está saneado a favor del MINEDU, no requiere arreglos institucionales y "
                    "está libre; la UGEL Moyobamba se compromete a asignar las plazas de las secciones nuevas.")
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
        f"{IE} - Unidad Formuladora del PRONIED - noviembre 2026", [
            "## 1. Costos unitarios referenciales (Anexo 01)",
            "Fuente de los costos unitarios: análisis de precios unitarios de la consultora con cotizaciones de insumos en "
            "Moyobamba y Soritor. Fecha de actualización de los costos unitarios: 30/09/2026.",
            [["Concepto", "Porcentaje"], ["Gastos generales", "10 %"], ["Utilidad", "10 %"], ["IGV", "18 %"]],
            filas_cu,
            "## 2. Edificaciones de la propuesta (Anexo 02)",
            f"La propuesta tiene {len(EDIFICACIONES)} edificaciones de un piso (los ambientes de inicial van en el primer "
            "piso). El detalle de ambientes está en el Excel de anexos (hoja Programa_Arquitectonico).",
            [["N°", "Edificación", "Pisos", "Niveles"]] + [[e[0], e[1], e[2], e[3]] for e in EDIFICACIONES],
            "Obras exteriores (naturaleza (1) construcción, nivel I): cerco con portada, patio y área de juegos, veredas "
            "techadas, drenaje pluvial y biodigestor. Contingencia: alquiler de un local temporal para 3 aulas.",
            "## 3. Mobiliario y equipamiento (Anexo 03)",
            f"Precios con IGV puestos en Lima. Transporte y embalaje hasta Soritor: {round(TRANSPORTE * 100)} % del costo del "
            "mobiliario y equipo.",
            [["Kit", "Cantidad"]] + [[n, q] for n, q in KITS.items()],
            filas_mob,
            "## 4. Evaluación económica (Anexo 05)",
            f"Ambas alternativas: tasa social de descuento 8 %, valor residual 0 % (horizonte de 10 años igual a la vida útil "
            f"considerada), factor de corrección de la inversión {FC_PS} y de operación y mantenimiento {FC_OM}.",
            [["Parámetro", "Alternativa 1", "Alternativa 2"],
             ["Tasa social de descuento", "8 %", "8 %"],
             ["Factor de corrección de la inversión", FC_PS, FC_PS],
             ["Valor residual", "0 %", "0 %"],
             ["Factor de corrección de O&M", FC_OM, FC_OM]],
            "Costos anuales del año 1 (los demás años son iguales), ambas alternativas:",
            [["Concepto", "S/ por año"],
             ["Costo sin proyecto (operación y mantenimiento actual)", miles(OYM_SIN + MANT_SIN)],
             ["Operación con proyecto", miles(OYM_CON)],
             ["Mantenimiento con proyecto", miles(MANT_CON)]],
        ])


def excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Resumen"
    ws.append([AVISO])
    ws.append(["Concepto", "Dato"])
    for fila in [("Código de local", "470779"), ("Código modular", "1119015"), ("Nivel", "Inicial - Jardín"),
                 ("Matrícula 2025 (SIAGIE)", MAT_2025), ("Aulas nuevas", NUEVAS), ("Beneficiarios", BENEF),
                 ("Costo total alternativa 1 (S/)", C1["total"]), ("Costo total alternativa 2 (S/)", C2["total"])]:
        ws.append(list(fila))
    ws = wb.create_sheet("Presupuesto_Alt1")
    ws.append(["Componente", "Tipo", "Cantidad", "Metrado", "UM", "CU directo", "CD", "Total con indirectos e IGV"])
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
        ws.append([1, n, q, um, act, "I", cu])
    ws.append([])
    ws.append(["Obras provisionales, trabajos preliminares, seguridad y salud (tipo de activo: otros)"])
    ws.append(["Naturaleza", "Actividad", "Metrado", "Unidad", "Tipo de activo", "Niveles", "CU directo (S/)"])
    for n, um, q, cu in PROVISIONALES:
        ws.append([5 if n.startswith("Demolición") else 1, n, q, um, "otros", "I", cu])
    ws.append([])
    ws.append(["Obras de contingencia"])
    ws.append(["Actividad", "Cantidad", "Unidad física", "Metrado", "Unidad de medida", "Niveles", "CU directo (S/)"])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, cant, und, m, um, "I", cu])
    ws = wb.create_sheet("Mobiliario_Equipo")
    ws.append(["Tipo de ambiente", "Artículo", "¿Activo estratégico?", "M/E", "N° ambientes", "Cantidad por ambiente",
               "Precio unitario con IGV (S/)"])
    for f in MOB_EQ:
        ws.append(list(f))
    ws = wb.create_sheet("Cronograma")
    ws.append(["Concepto", "Dato"])
    ws.append(["Fecha de inicio de ejecución", "agosto de 2027"])  # conflicto a propósito con el Word (julio)
    ws.append(["Tipo de periodo", "meses"])
    ws.append(["Número de periodos", 16])
    ws.append(["Fecha de inicio de operaciones", "marzo de 2029"])
    for w in wb.worksheets:
        for col in "ABCDEFGH":
            w.column_dimensions[col].width = 24
        for c in w[2 if w.title == "Resumen" else 1]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "Anexo_Datos_IEI_310.xlsx")


def foto_celular():
    """Página 1 del diagnóstico de infraestructura fotografiada con el celular: torcida, con sombra y algo borrosa."""
    tmp = SALIDA / "_tmp05.pdf"
    doc05(tmp)
    pix = fitz.open(tmp)[0].get_pixmap(dpi=130)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    tmp.unlink()
    fondo = Image.new("RGB", (int(img.width * 1.2), int(img.height * 1.12)), (64, 84, 70))  # carpeta verde
    hoja = img.rotate(2.6, expand=True, fillcolor=(64, 84, 70), resample=Image.BICUBIC)
    fondo.paste(hoja, ((fondo.width - hoja.width) // 2, (fondo.height - hoja.height) // 2))
    # Sombra diagonal suave (girar el degradado deja esquinas negras que se ven como un rombo).
    g = Image.linear_gradient("L").resize(fondo.size)
    sombra = Image.blend(g, g.transpose(Image.Transpose.ROTATE_90).resize(fondo.size), 0.5)
    sombra = sombra.point(lambda v: min(255, int(v * 1.6)))
    fondo = Image.composite(fondo, ImageEnhance.Brightness(fondo).enhance(0.7), sombra)
    fondo = fondo.filter(ImageFilter.GaussianBlur(0.7))
    fondo = ImageEnhance.Color(fondo).enhance(0.9)
    fondo.save(SALIDA / "06_Foto_diagnostico_servicios.jpg", quality=76)


def escaneo_partida():
    """Copia literal de la partida registral como PDF escaneado: solo imagen, sin texto seleccionable."""
    tmp = SALIDA / "_tmp07.pdf"
    pdf("_tmp07.pdf", "Copia literal de partida registral", "Publicidad N° 2026-5583019 (ficticio) - SUNARP", [
        "## Zona Registral N° III - Sede Moyobamba - Oficina Registral de Moyobamba",
        [["Campo", "Dato"],
         ["Partida electrónica", "N° 11045678"],
         ["Ubicación", "Jr. Las Orquídeas cuadra 4 s/n, Soritor, Moyobamba, San Martín"],
         ["Titular", "Ministerio de Educación"],
         ["Área inscrita", "2,500.00 m2"],
         ["Perímetro inscrito", "200.00 ml"],
         ["Acto inscrito", "Independización y transferencia de dominio a favor del Ministerio de Educación (asiento C00002)"],
         ["Cargas y gravámenes", "Ninguno"]],
        "Se expide a solicitud del Programa Nacional de Infraestructura Educativa para el trámite del proyecto de inversión.",
    ], tmp)
    pix = fitz.open(tmp)[0].get_pixmap(dpi=110, colorspace=fitz.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).rotate(-0.6, expand=False, fillcolor=255)
    papel = Image.effect_noise(img.size, 22).point(lambda v: 255 if v > 110 else 226)
    img = ImageChops.multiply(img.convert("L"), papel)
    tmp.unlink()
    out = fitz.open()
    buf = io.BytesIO()
    img.convert("L").save(buf, "JPEG", quality=70)
    page = out.new_page(width=A4[0], height=A4[1])
    page.insert_image(page.rect, stream=buf.getvalue())
    out.save(SALIDA / "07_Partida_registral_ESCANEADA.pdf")


LEEME = f"""CASO DE PRUEBA FICTICIO - FTE EBR - {IE}, Soritor, Moyobamba, San Martín
Código de local: 470779 (real, del Padron_web: I.E.I. 310, Inicial - Jardín, código modular 1119015; todo lo demás es inventado)

Archivos (súbelos al chat o a la pestaña Archivos de una ficha en blanco):
  01  PDF   Diagnóstico y datos generales (institucionalidad nacional, brechas, área de influencia, involucrados)
  02  CSV   Matrícula por sección exportada del SIAGIE, 2021-2025 (separador ';')
  03  PDF   Estudio de mercado de inicial (población 3-5 años, balance, tamaño, beneficiarios)
  04  WORD  Topografía, mecánica de suelos y peligros (selva alta)
  05  PDF   Infraestructura existente, servicios básicos y predio (saneado a favor del MINEDU)
  06  JPG   Foto de celular de la página 1 del documento 05 (torcida y con sombra)
  07  PDF   Copia literal de la partida registral ESCANEADA (sin texto: la IA la debe leer como imagen)
  08  WORD  Planteamiento, costos, cronograma, O&M, evaluación, ejecución por contrata, responsables y consultora
  09  PDF   Sustento de costos de los anexos: costos unitarios, edificaciones, kits y mobiliario, factores de evaluación
  Anexo_Datos_IEI_310.xlsx  resumen, presupuesto, edificaciones, programa arquitectónico, obras exteriores,
                            mobiliario y cronograma

Qué debería pasar:
  - H100 = 470779: las fórmulas llenan ubigeo 220105, I.E. y código modular.
  - 1.3 Naturaleza = MEJORAMIENTO Y AMPLIACIÓN; 4.1 servicio de Educación Inicial, brecha de calidad Y de cobertura.
  - Sección 3: Gobierno Nacional, Ministerio de Educación (OPMI del MINEDU, UF y UEI del PRONIED).
  - Agua con red pública; desagüe sin red: (2) Pozo Percolador; gas: (1) Balón de Gas.
  - Predio saneado a favor del MINEDU (sección 9.2.1 sin titular alternativo ni acto); arreglos institucionales = No.
  - 14.2.1: solo filas de 3, 4 y 5 años (ciclo I en 0); 14.4: ciclo 2 = {MAT_2025} estudiantes, 1 aula optimizada, {NUEVAS} nuevas.
  - 19: por contrata (expediente y obra); 20: Recursos ordinarios; 21.1: por contrata; 21.3: la consultora.
  - Tipo de periodo = meses (16).

Anexos:
  - Anexo 01: fuente y fecha de costos, GG 0.1 / utilidad 0.1 / IGV 0.18 y costo unitario total de {len(CU_DIRECTO)} activos.
  - Anexo 02: {len(EDIFICACIONES)} edificaciones de un piso, {len(AMBIENTES)} ambientes, {len(EXTERIORES)} obras exteriores, {len(PROVISIONALES)} provisionales (una es demolición) y 1 de contingencia.
  - Anexo 03: {len(KITS)} kits, {len(MOB_EQ)} artículos de mobiliario y equipo, transporte {TRANSPORTE}.
  - Anexo 05: tasa 0.08, factor de inversión {FC_PS}, valor residual 0, factor de O&M {FC_OM} (ambas alternativas).

Conflictos puestos a propósito (la revisión debería mostrarlos):
  - Área del terreno: 2,452.30 m2 (topografía, doc 04) vs 2,500.00 m2 (partida, docs 05 y 07).
    La FTE usa el levantamiento topográfico.
  - Población afectada: {MATRICULA_MARZO_2025} (doc 01, nómina de marzo 2025) vs {MAT_2025} (SIAGIE de octubre, docs 02, 03 y Excel).
  - Inicio de la ejecución: julio de 2027 (Word 08) vs agosto de 2027 (Excel de anexos).

Montos: costo total alternativa 1 S/ {miles(C1['total'])} · alternativa 2 S/ {miles(C2['total'])}
"""

if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02_csv, doc03, doc04_word, doc05, doc08_word, doc09, excel, foto_celular, escaneo_partida):
        f()
    (SALIDA / "LEEME.txt").write_text(LEEME, encoding="utf-8")
    print(f"Secciones {SECC} · aulas nuevas {NUEVAS} · beneficiarios {BENEF} · no matriculados {NO_MATRIC}")
    print(f"Costo total Alt1 S/ {miles(C1['total'])} · Alt2 S/ {miles(C2['total'])}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>8}  {p.name}")
