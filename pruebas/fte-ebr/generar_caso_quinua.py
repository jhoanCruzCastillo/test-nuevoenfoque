"""Segundo caso de prueba FICTICIO de la FTE EBR: I.E. N° 38037 "Libertad de América", Quinua, Huamanga, Ayacucho.

Distinto del caso Tinta a propósito, para ver otras ramas de la ficha:
  - solo MEJORAMIENTO (sin ampliación), formulado por un gobierno local (Municipalidad Provincial de Huamanga);
  - sin red pública de agua ni desagüe (pilón y tanque séptico);
  - predio NO saneado: es de la Municipalidad Distrital de Quinua y necesita cesión en uso (secciones 9.2.x);
  - administración directa, periodos en meses, fuente: recursos determinados (canon);
  - formatos variados: 4 PDF con texto, un Word (.docx), un Excel, una foto de celular (.jpg) y un PDF escaneado (sin texto).
Trae dos conflictos a propósito (área del terreno y fecha de inicio), anotados en LEEME.txt.

El código de local 076047 es real (Padron_web) para que las fórmulas de la ficha completen ubigeo, I.E. y códigos
modulares; todo lo demás es inventado.
Uso:  python pruebas/fte-ebr/generar_caso_quinua.py  ->  pruebas/fte-ebr/caso-quinua/
"""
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

SALIDA = Path(__file__).resolve().parent / "caso-quinua"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
IE = "I.E. N° 38037 \"Libertad de América\""
PIE = "I.E. N° 38037 - Quinua, Huamanga, Ayacucho"
PROYECTO = ("MEJORAMIENTO DEL SERVICIO EDUCATIVO DE PRIMARIA Y SECUNDARIA DE LA INSTITUCIÓN EDUCATIVA N° 38037 "
            "LIBERTAD DE AMÉRICA, DISTRITO DE QUINUA, PROVINCIA DE HUAMANGA, DEPARTAMENTO DE AYACUCHO")
random.seed(38037)

# ---------------------------------------------------------------- datos calculados
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
MATRICULA = {
    "Primaria": {"1°": [27, 28, 26, 27, 26], "2°": [26, 27, 27, 25, 26], "3°": [28, 26, 27, 27, 25],
                 "4°": [25, 27, 26, 26, 26], "5°": [26, 25, 27, 26, 25], "6°": [27, 26, 25, 26, 26]},
    "Secundaria": {"1°": [29, 30, 30, 31, 32], "2°": [28, 29, 30, 30, 31], "3°": [27, 28, 29, 30, 30],
                   "4°": [26, 27, 28, 29, 29], "5°": [25, 26, 27, 28, 29]},
}
TASA = {"Primaria": -0.004, "Secundaria": 0.006}
MAX_AULA = {"Primaria": 30, "Secundaria": 35}
AULAS_EXIST = {"Primaria": 6, "Secundaria": 5}
AULAS_OPT = {"Primaria": 2, "Secundaria": 2}  # de concreto (2015), sin intervención
HORIZONTE = 10


def total(nivel, i):
    return sum(v[i] for v in MATRICULA[nivel].values())


def proyeccion(nivel):
    base = total(nivel, -1)
    return [round(base * (1 + TASA[nivel]) ** t) for t in range(HORIZONTE + 1)]


def secciones(nivel, alumnos):
    grados = len(MATRICULA[nivel])
    return grados * max(1, math.ceil(alumnos / grados / MAX_AULA[nivel]))


PROY = {n: proyeccion(n) for n in MATRICULA}
SECC = {n: secciones(n, max(PROY[n])) for n in MATRICULA}
NUEVAS = {n: SECC[n] - AULAS_OPT[n] for n in MATRICULA}  # se reemplazan (mejoramiento)
BENEF = total("Primaria", -1) + total("Secundaria", -1)

# Programa arquitectónico (Anexo 2): edificaciones y ambientes. Los costos salen de aquí, así cuadran
# el Word (05), el Excel de anexos y el PDF de anexos (08).
EDIFICACIONES = [  # (N°, nombre, pisos, niveles)
    (1, "Pabellón A - Aulas de primaria", 2, "P"),
    (2, "Pabellón B - Aulas de secundaria, laboratorio y AIP", 2, "S"),
    (3, "Pabellón C - Biblioteca, dirección y SS.HH.", 1, "PS"),
]
CU_DIRECTO = {  # S/ por m2, costo directo (sin GG, utilidad ni IGV), por activo estratégico del Anexo 01
    "Aula de Educación Primaria": 2480,
    "Aula de Educación Secundaria": 2480,
    "Aula de Innovación Pedagógica": 2760,
    "Laboratorios y/o Talleres (Laboratorio y/o taller pesado)": 2810,
    "Biblioteca Escolar": 2760,
    "Ambiente de Administración y/o Gestión Pedagógica": 2700,
    "SS.HH. y/o vestidores (SS.HH.)": 2950,
    "Espacios de circulación interior (escalera)": 2300,
}
AMBIENTES = []  # (edificación, piso, nombre, m2, activo, niveles)
for _i in range(NUEVAS["Primaria"]):
    AMBIENTES.append((1, 1 + _i // 2, f"Aula de primaria {_i + 1}", 60, "Aula de Educación Primaria", "P"))
AMBIENTES.append((1, 1, "Escalera pabellón A", 18, "Espacios de circulación interior (escalera)", "P"))
for _i in range(NUEVAS["Secundaria"]):
    AMBIENTES.append((2, 1 + (_i + 1) // 2, f"Aula de secundaria {_i + 1}", 60, "Aula de Educación Secundaria", "S"))
AMBIENTES += [
    (2, 1, "Laboratorio de ciencias", 90, "Laboratorios y/o Talleres (Laboratorio y/o taller pesado)", "S"),
    (2, 2, "Aula de innovación pedagógica", 70, "Aula de Innovación Pedagógica", "PS"),
    (2, 1, "Escalera pabellón B", 18, "Espacios de circulación interior (escalera)", "S"),
    (3, 1, "Biblioteca escolar", 96, "Biblioteca Escolar", "PS"),
    (3, 1, "Dirección y secretaría", 85, "Ambiente de Administración y/o Gestión Pedagógica", "PS"),
    (3, 1, "SS.HH. alumnos varones", 36, "SS.HH. y/o vestidores (SS.HH.)", "PS"),
    (3, 1, "SS.HH. alumnas mujeres", 36, "SS.HH. y/o vestidores (SS.HH.)", "PS"),
]
EXTERIORES = [  # (nombre, unidad, metrado, CU directo, activo del Anexo 02)
    ("Cerco perimétrico de albañilería", "ml", 232, 395, "Cercos y/o Portadas"),
    ("Muro de contención de concreto armado", "ml", 48, 1150, "Muro de contención"),
    ("Patio, veredas y rampas", "m2", 640, 115, "Espacios Exteriores"),
]
PROVISIONALES = [  # (nombre, unidad, metrado, CU directo)
    ("Cartel de obra 3.60 x 2.40 m", "und", 1, 2400),
    ("Almacén, caseta de guardianía y oficina de obra", "glb", 1, 14500),
    ("Trazo, nivelación y replanteo", "m2", 3260, 1.8),
    ("Equipos de protección y señalización (seguridad y salud)", "glb", 1, 12800),
]
CONTINGENCIA = [("Aulas provisionales prefabricadas", 4, "amb", 240, "m2", 185)]  # (nombre, cant, und, metrado, um, CU)
# Mobiliario y equipo (Anexo 03): (tipo de ambiente, artículo, ¿estratégico?, M/E, n° ambientes, cantidad, precio con IGV)
MOB_EQ = [
    ("Aula de Educación Primaria", "Mesa unipersonal para primaria", "Si", "M", NUEVAS["Primaria"], 30, 210),
    ("Aula de Educación Primaria", "Silla para primaria", "Si", "M", NUEVAS["Primaria"], 30, 115),
    ("Aula de Educación Primaria", "Pizarra acrílica 3.60 m", "Si", "M", NUEVAS["Primaria"], 1, 690),
    ("Aula de Educación Primaria", "Escritorio y silla del docente", "Si", "M", NUEVAS["Primaria"], 1, 980),
    ("Aula de Educación Secundaria", "Mesa unipersonal para secundaria", "Si", "M", NUEVAS["Secundaria"], 35, 230),
    ("Aula de Educación Secundaria", "Silla para secundaria", "Si", "M", NUEVAS["Secundaria"], 35, 125),
    ("Aula de Educación Secundaria", "Pizarra acrílica 3.60 m", "Si", "M", NUEVAS["Secundaria"], 1, 690),
    ("Aula de Educación Secundaria", "Escritorio y silla del docente", "Si", "M", NUEVAS["Secundaria"], 1, 980),
    ("Aula de Educación Secundaria", "Proyector multimedia con ecran", "Si", "E", NUEVAS["Secundaria"], 1, 3450),
    ("Aula de Innovación Pedagógica", "Mesa para computadora", "Si", "M", 1, 30, 380),
    ("Aula de Innovación Pedagógica", "Laptop educativa", "Si", "E", 1, 30, 3150),
    ("Aula de Innovación Pedagógica", "Pantalla interactiva 75 pulgadas", "Si", "E", 1, 1, 14800),
    ("Laboratorio", "Mesa de laboratorio con lavadero", "Si", "M", 1, 6, 4200),
    ("Laboratorio", "Kit de microscopios y material de ciencias", "Si", "E", 1, 1, 38500),
    ("Otros Espacios", "Estante metálico para biblioteca", "No", "M", 1, 12, 890),
    ("Otros Espacios", "Escritorio de dirección y archivadores", "No", "M", 1, 1, 6400),
    ("Otros Espacios", "Computadora de escritorio para dirección", "No", "E", 1, 3, 3900),
]
KITS = {  # Anexo 03: kits según n° de ambientes
    "Kit de Mobiliario de Aula de Educación Primaria": NUEVAS["Primaria"],
    "Kit de Mobiliario de Aula de Educación Secundaria": NUEVAS["Secundaria"],
    "Kit de Mobiliario de Aula de Innovación Pedagógica": 1,
    "Kit de Mobiliario de Laboratorio": 1,
    "Kit de Equipamiento de Aula de Educación Secundaria": NUEVAS["Secundaria"],
    "Kit de Equipamiento de Aula de Innovación Pedagógica": 1,
    "Kit de Equipamiento de Laboratorio": 1,
}
TRANSPORTE = 0.05  # transporte y embalaje del mobiliario y equipo
# Mobiliario y equipo sin IGV (el detalle del Anexo 03 trae precios con IGV) y con transporte.
MOBILIARIO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "M") * (1 + TRANSPORTE) / 1.18, 2)
EQUIPO = round(sum(n * q * pu for *_, me, n, q, pu in MOB_EQ if me == "E") * (1 + TRANSPORTE) / 1.18, 2)
INTANGIBLE = 18_000
GG, UT, IGV = 0.10, 0.08, 0.18  # administración directa: sin utilidad real; se usa 8 % como en el expediente modelo


def con_indirectos(cd):
    return round(cd * (1 + GG + UT) * (1 + IGV), 2)


CD_EDIF = sum(m2 * CU_DIRECTO[act] for _, _, _, m2, act, _ in AMBIENTES)
CD_EXT = sum(q * cu for _, _, q, cu, _ in EXTERIORES)
CD_PROV = round(sum(q * cu for _, _, q, cu in PROVISIONALES), 2)
CD_CONT = sum(m * cu for _, _, _, m, _, cu in CONTINGENCIA)
CD_INFRA_1 = round(CD_EDIF + CD_EXT + CD_PROV + CD_CONT, 2)
# Por activo (para el Word y la hoja de presupuesto): (activo, n° ambientes, m2, CU directo)
INFRA = []
for act, cu in CU_DIRECTO.items():
    amb = [x for x in AMBIENTES if x[4] == act]
    if amb:
        INFRA.append((act, len(amb), sum(x[3] for x in amb), cu))
FACTOR_ALT2 = 1.11  # sistema de construcción industrializado (paneles de concreto)
CD_INFRA_2 = round(CD_INFRA_1 * FACTOR_ALT2, 2)


def costos(cd_infra):
    infra = con_indirectos(cd_infra)
    mob, eq, intg = round(MOBILIARIO * 1.18, 2), round(EQUIPO * 1.18, 2), round(INTANGIBLE * 1.18, 2)
    comp = infra + mob + eq + intg
    gestion, et, sup, liq = (round(comp * p, 2) for p in (0.025, 0.035, 0.045, 0.005))
    ccc = round((comp + gestion + et + sup + liq) * 0.005, 2)
    return dict(infra=infra, mob=mob, eq=eq, intg=intg, gestion=gestion, et=et, sup=sup, liq=liq, ccc=ccc,
                total=round(comp + gestion + et + sup + liq + ccc, 2))


C1, C2 = costos(CD_INFRA_1), costos(CD_INFRA_2)
FC_PS = 0.82


def miles(x):
    return f"{x:,.2f}"


# ---------------------------------------------------------------- PDF
EST = getSampleStyleSheet()
H1, H2, P = EST["Title"], EST["Heading2"], EST["BodyText"]
H1.fontSize = 15


def tabla(filas, anchos=None):
    t = Table([[Paragraph(str(c), P) for c in f] for f in filas], colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef3e8")),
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


def doc01():
    pdf("01_Diagnostico_y_Datos_Generales_IE_38037.pdf", "Diagnóstico y datos generales del proyecto",
        f"{IE} - UGEL Huamanga - noviembre 2026", [
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Naturaleza de la intervención", "MEJORAMIENTO (no se amplía la capacidad: se reemplazan aulas inadecuadas)"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Servicio educativo intervenido", "Educación Primaria y Educación Secundaria (EBR)"],
             ["Grupo funcional", "0104 Educación Primaria (nivel con mayor inversión); también atiende 0105 Secundaria"],
             ["Código de local educativo", "076047 (real, del Padron_web; el resto de datos es ficticio)"],
             ["Ubicación", "Quinua, distrito de Quinua (UBIGEO 050108), provincia de Huamanga, departamento de Ayacucho"],
             ["Dirección", "Av. Libertadores s/n, cuadra 3, Quinua"],
             ["Altitud", "3,262 msnm"],
             ["Coordenadas (WGS84)", "Latitud -13.0532, Longitud -74.1407"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"],
             ["OPMI", "Gobierno Local", "Municipalidad Provincial de Huamanga",
              "Oficina de Programación Multianual de Inversiones", "Econ. Rocío Elena Quispe Huamaní (ficticio)"],
             ["UF", "Gobierno Local", "Municipalidad Provincial de Huamanga",
              "Subgerencia de Estudios y Proyectos", "Ing. Edwin Alfredo Cárdenas Palomino (ficticio)"],
             ["UEI", "Gobierno Local", "Municipalidad Provincial de Huamanga",
              "Gerencia de Infraestructura y Desarrollo Urbano", "Ing. Gladys Mendoza Ayala (ficticio)"],
             ["UEP", "-", "-", "Municipalidad Provincial de Huamanga (pliego 050101)", "-"]],
            "## 3. Brecha que atiende (PMI 2027-2029)",
            [["Indicador", "Espacio geográfico", "Año base", "Valor (%)", "Contribución del proyecto"],
             ["Porcentaje de instalaciones educativas que brindan el servicio de educación primaria con capacidad "
              "instalada inadecuada", "Provincia", "2025", "71.40", "1 (una instalación educativa)"],
             ["Porcentaje de instalaciones educativas que brindan el servicio de educación secundaria con capacidad "
              "instalada inadecuada", "Provincia", "2025", "74.90", "1 (una instalación educativa)"]],
            "Tipo de brecha: brecha de calidad. No hay brecha de cobertura: todos los niños en edad escolar del área de "
            "influencia están matriculados.",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito", "UBIGEO"],
             ["1", "Quinua", "Ayacucho", "Huamanga", "Quinua", "050108"],
             ["2", "Muruncancha", "Ayacucho", "Huamanga", "Quinua", "050108"]],
            "Área de influencia: localidades de Quinua y Muruncancha (93 % de los estudiantes según el padrón 2025). "
            "Acceso por la carretera asfaltada Ayacucho-Quinua (37 km, 50 minutos desde Huamanga).",
            "## 5. Población afectada",
            # Conflicto a propósito con el estudio de mercado: aquí se usa la matrícula de 2024.
            f"Población afectada: {total('Primaria', -2) + total('Secundaria', -2)} estudiantes (matrícula 2024), "
            "18 docentes y 4 administrativos.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"],
             ["Estudiantes", "Local", "I.E. N° 38037", "Beneficiario", "Aulas seguras y abrigadas", "Cuidado de la infraestructura"],
             ["Padres de familia (APAFA)", "Local", "APAFA I.E. N° 38037", "Cooperante", "Mejor educación para sus hijos",
              "Faenas comunales de limpieza del terreno"],
             ["Municipalidad Distrital de Quinua", "Local", "Municipalidad Distrital de Quinua", "Cooperante",
              "Ordenar el uso del predio municipal", "Cesión en uso del predio a favor del MINEDU"],
             ["UGEL Huamanga", "Regional", "Gobierno Regional de Ayacucho", "Cooperante", "Cerrar brechas",
              "Plazas docentes y operación del servicio"],
             ["Municipalidad Provincial de Huamanga", "Local", "Municipalidad Provincial de Huamanga", "Cooperante",
              "Ejecutar la inversión", "Financiamiento con canon y sobrecanon"]],
        ])


def doc02():
    filas = [["Nivel / grado"] + [str(a) for a in ANIOS_HIST]]
    for nivel, grados in MATRICULA.items():
        for g, v in grados.items():
            filas.append([f"{nivel} {g}"] + v)
        filas.append([f"<b>Total {nivel}</b>"] + [f"<b>{total(nivel, i)}</b>" for i in range(5)])
    balance = [["Año"] + [str(t) for t in range(HORIZONTE + 1)]]
    for n in MATRICULA:
        balance.append([f"Demanda {n}"] + PROY[n])
        balance.append([f"Oferta optimizada {n}"] + [AULAS_OPT[n] * MAX_AULA[n]] * (HORIZONTE + 1))
    pdf("02_Estudio_de_Mercado_Demanda_Oferta.pdf", "Estudio de mercado: demanda, oferta y tamaño",
        f"{IE} - Subgerencia de Estudios y Proyectos MPH", [
            "## 1. Supuestos",
            f"Fuente: ESCALE - Censo Educativo 2021-2025 (valores ficticios). Horizonte: {HORIZONTE} años. Tasas de "
            f"crecimiento de la matrícula: {TASA['Primaria'] * 100:.1f} % anual (primaria) y "
            f"{TASA['Secundaria'] * 100:.1f} % anual (secundaria). La I.E. funciona en un turno (mañana).",
            "## 2. Matrícula histórica", filas,
            "## 3. Balance oferta - demanda", balance,
            "## 4. Tamaño",
            [["Concepto", "Primaria", "Secundaria"],
             ["Estudiantes matriculados 2025", total("Primaria", -1), total("Secundaria", -1)],
             ["Máximo de estudiantes por aula", MAX_AULA["Primaria"], MAX_AULA["Secundaria"]],
             ["Aulas existentes", AULAS_EXIST["Primaria"], AULAS_EXIST["Secundaria"]],
             ["Aulas que no requieren intervención", AULAS_OPT["Primaria"], AULAS_OPT["Secundaria"]],
             ["Secciones requeridas (año de mayor demanda)", SECC["Primaria"], SECC["Secundaria"]],
             ["Aulas a construir (reemplazo)", NUEVAS["Primaria"], NUEVAS["Secundaria"]]],
            f"Beneficiarios directos: {BENEF} estudiantes (matrícula 2025).",
        ])


def doc03(destino=None):
    return pdf("03_Topografia_Suelos_y_Peligros.pdf", "Topografía, mecánica de suelos y peligros",
               "Informe técnico N° 027-2026-SGEP-MPH (ficticio)", [
                   "## 1. Levantamiento topográfico (Terreno 01)",
                   [["Campo", "Dato"],
                    ["¿Se adjunta estudio topográfico?", "Sí"],
                    ["Área del terreno (levantamiento topográfico)", "3,260.00 m2"],
                    ["Área del terreno útil", "2,890.00 m2 (se descuenta la ladera del lado sur)"],
                    ["Perímetro", "232.00 m"],
                    ["Forma del terreno", "Irregular"],
                    ["Pendiente promedio", "9 % (ladera moderada hacia el sur)"],
                    ["Cerco perimétrico", "Sí cuenta, incompleto (falta el lado sur)"],
                    ["Cota de nivel", "3,262 msnm"]],
                   "## 2. Mecánica de suelos",
                   [["Campo", "Dato"],
                    ["¿Se adjunta informe de mecánica de suelos?", "Sí (3 calicatas a 3.0 m)"],
                    ["Tipo de suelo predominante", "Arcilla de baja plasticidad con arena (CL)"],
                    ["Capacidad portante admisible", "1.05 kg/cm2 a 1.80 m de profundidad"],
                    ["Nivel freático", "No detectado hasta 3.0 m"],
                    ["Recomendación", "Cimentación con cimientos corridos y vigas de cimentación; muro de contención de 48 ml en el lado sur"]],
                   "## 3. Peligros identificados",
                   [["Peligro", "¿Existe?", "Nivel", "Detalle", "Año del último evento"],
                    ["Sismos", "Sí", "Alto", "Zona sísmica 3 (Norma E.030)", "2019"],
                    ["Lluvias intensas", "Sí", "Alto", "Enero a marzo; la ladera sur se erosiona", "2025"],
                    ["Granizadas", "Sí", "Medio", "Daños en coberturas de calamina", "2024"],
                    ["Flujos de lodo (huaycos)", "Sí", "Bajo", "Quebrada a 600 m; no ha llegado al terreno", "2017"],
                    ["Heladas", "Sí", "Medio", "Hasta -3 °C en julio", "2025"],
                    ["Inundaciones", "No", "-", "-", "-"]],
                   "Peligro que ha causado daño a la I.E.: lluvias intensas (colapso parcial del cerco sur en 2025).",
               ], destino)


def doc04():
    pdf("04_Infraestructura_y_Saneamiento_del_Predio.pdf", "Diagnóstico de infraestructura y del predio",
        f"{IE} - visita de campo del 03/11/2026", [
            "## 1. Servicios básicos",
            [["Servicio", "¿Red pública?", "Si no: cómo se abastece", "Comentario"],
             ["Agua", "No", "(4) Pilón de uso público (agua potable)", "Pilón a 80 m; se acarrea en bidones"],
             ["Desagüe", "No", "(1) Tanque Séptico/Tanque Imhoff", "Tanque séptico de 2009 colmatado"],
             ["Electricidad", "Sí", "-", "Electrocentro; tablero sin interruptor diferencial"],
             ["Telefonía / Internet", "No", "(2) Señal de Celular", "Solo datos móviles, señal débil"],
             ["Gestión de residuos sólidos", "No", "(1) Recolección y quemado en la IE", "-"]],
            "## 2. Condición de la infraestructura",
            [["Especialidad", "Descripción"],
             ["Arquitectura", "Pabellón 1 (7 aulas de adobe, 1985): muros con humedad y fisuras. Pabellón 2 (4 aulas de concreto, 2015) en buen estado."],
             ["Estructuras", "El pabellón 1 no es sismorresistente; se recomienda demolerlo."],
             ["Instalaciones sanitarias", "Una batería de 4 inodoros para toda la I.E.; sin lavaderos de manos."]],
            "## 3. Activos existentes",
            [["Activo", "Total", "No requieren intervención", "Requieren demolición"],
             ["Aula de Educación Primaria", AULAS_EXIST["Primaria"], AULAS_OPT["Primaria"], AULAS_EXIST["Primaria"] - AULAS_OPT["Primaria"]],
             ["Aula de Educación Secundaria", AULAS_EXIST["Secundaria"], AULAS_OPT["Secundaria"], AULAS_EXIST["Secundaria"] - AULAS_OPT["Secundaria"]],
             ["Servicios Higiénicos", 1, 0, 1],
             ["Ambientes Administrativos", 1, 0, 1],
             ["Biblioteca Escolar", 0, 0, 0],
             ["Laboratorio de Ciencias", 0, 0, 0]],
            "## 4. Predio (Predio 01)",
            [["Campo", "Dato"],
             ["Titular registral", "Municipalidad Distrital de Quinua"],
             ["Partida registral", "N° 11023847 - Zona Registral N° XIV, Sede Ayacucho (ficticio)"],
             # Conflicto a propósito con el levantamiento topográfico (3,260 m2).
             ["Área según partida registral", "3,180.00 m2"],
             ["¿Saneado a favor del MINEDU?", "No"],
             ["Saneamiento requerido", "(A2) Municipalidad - Cesión en uso a favor del MINEDU"],
             ["¿Se requieren arreglos institucionales?", "Si: acuerdo de concejo de cesión en uso (en trámite)"],
             ["Disponibilidad física", "Sí, libre de ocupantes"]],
            "El certificado de búsqueda catastral se adjunta escaneado (archivo 07).",
        ])


def doc05_word():
    oym_sin, oym_con = 742_000, 768_000
    mant_con = round(0.012 * C1["infra"] + 0.03 * (MOBILIARIO + EQUIPO), 2)
    vacs1, vacs2 = round(C1["total"] * FC_PS, 2), round(C2["total"] * FC_PS, 2)
    d = Document()
    d.styles["Normal"].font.size = Pt(10)
    d.add_paragraph(AVISO).runs[0].italic = True
    d.add_heading("Planteamiento técnico, costos, cronograma y evaluación social", level=1)
    d.add_paragraph(f"{IE} - Subgerencia de Estudios y Proyectos de la Municipalidad Provincial de Huamanga")

    def t(filas):
        tb = d.add_table(rows=0, cols=len(filas[0]))
        tb.style = "Table Grid"
        for f in filas:
            celdas = tb.add_row().cells
            for c, v in zip(celdas, f):
                c.text = str(v)
        d.add_paragraph()

    d.add_heading("1. Problema y causas", level=2)
    d.add_paragraph("Problema central: inadecuadas condiciones para la prestación del servicio educativo de primaria y "
                    f"secundaria de la {IE}.")
    t([["Causa directa", "¿Aplica?"],
       ["Insuficiente e inadecuada infraestructura educativa", "Sí"],
       ["Alto riesgo de la integridad física de los alumnos", "Sí"],
       ["Insuficiente e inadecuado mobiliario educativo", "Sí"],
       ["Insuficiente e inadecuado equipo educativo", "Sí"],
       ["Baja cobertura del servicio educativo", "No"]])
    d.add_heading("2. Alternativas", level=2)
    d.add_paragraph("Alternativa 1 (recomendada): albañilería confinada y concreto armado. Alternativa 2: sistema "
                    f"industrializado de paneles de concreto (infraestructura {round((FACTOR_ALT2 - 1) * 100)} % más cara).")
    d.add_heading("3. Costos de inversión a precios de mercado (S/)", level=2)
    filas = [["Componente", "Alternativa 1", "Alternativa 2"]]
    for k, n in [("infra", "Infraestructura (GG 10 %, utilidad 8 %, IGV)"), ("mob", "Mobiliario (inc. IGV)"),
                 ("eq", "Equipo (inc. IGV)"), ("intg", "Intangibles (inc. IGV)"), ("gestion", "Gestión del proyecto (2.5 %)"),
                 ("et", "Expediente técnico (3.5 %)"), ("sup", "Supervisión (4.5 %)"), ("liq", "Liquidación (0.5 %)"),
                 ("ccc", "Control concurrente (0.5 %)"), ("total", "COSTO TOTAL DE INVERSIÓN")]:
        filas.append([n, miles(C1[k]), miles(C2[k])])
    t(filas)
    d.add_heading("4. Cronograma (Alternativa 1)", level=2)
    # Conflicto a propósito: el Excel de anexos dice abril de 2027.
    d.add_paragraph("Fecha prevista de inicio de la ejecución: mayo de 2027. Tipo de periodo: meses. Número de periodos: 14 "
                    "(expediente técnico meses 1 a 3, obra meses 4 a 12, mobiliario y equipo mes 13, liquidación mes 14).")
    t([["Fase", "Alternativa 1 (meses)", "Alternativa 2 (meses)"],
       ["Elaboración del expediente técnico", 3, 3], ["Ejecución de obra", 9, 6],
       ["Recepción y liquidación", 2, 2], ["Funcionamiento", HORIZONTE * 12, HORIZONTE * 12]])
    d.add_heading("5. Operación y mantenimiento anual (S/)", level=2)
    t([["Concepto", "Sin proyecto", "Con proyecto"],
       ["Operación", miles(oym_sin), miles(oym_con)],
       ["Mantenimiento", miles(21_500), miles(mant_con)]])
    d.add_heading("6. Evaluación social (costo-eficiencia)", level=2)
    t([["Indicador", "Alternativa 1", "Alternativa 2"],
       ["Costo de inversión a precios sociales (S/)", miles(vacs1), miles(vacs2)],
       ["Beneficiarios", BENEF, BENEF],
       ["Costo por beneficiario (S/)", miles(round(vacs1 / BENEF, 2)), miles(round(vacs2 / BENEF, 2))]])
    d.add_heading("7. Ejecución y financiamiento", level=2)
    t([["Campo", "Dato"],
       ["Modalidad de ejecución", "Administración directa (la Municipalidad Provincial de Huamanga ejecuta la obra)"],
       ["Fuente de financiamiento", "Recursos determinados - Canon y sobrecanon, regalías"],
       ["Modalidad de elaboración de la FTE", "Administración directa"],
       ["Operación y mantenimiento", "UGEL Huamanga, Acta de compromiso N° 019-2026-UGEL-H (ficticio)"]])
    t([["Profesional", "DNI", "Especialidad", "Colegiatura"],
       ["Ing. Edwin Alfredo Cárdenas Palomino", "41000001", "Ing. Civil", "CIP 145522"],
       ["Econ. Rocío Elena Quispe Huamaní", "41000002", "Economista", "CEA 0981"]])
    d.add_heading("8. Conclusión", level=2)
    d.add_paragraph("Resultado: VIABLE, condicionado a que la Municipalidad Distrital de Quinua apruebe la cesión en uso "
                    "del predio antes de la aprobación del expediente técnico.")
    d.save(SALIDA / "05_Planteamiento_Costos_y_Evaluacion.docx")


def doc08():
    """Anexos de costos: costos unitarios por activo, kits y detalle de mobiliario, factores de evaluación."""
    k = (1 + GG + UT) * (1 + IGV)
    filas_cu = [["Activo estratégico", "CU directo (S/ por m2)", "CU total estimado por la UF (CD + GG + U + IGV, S/ por m2)"]]
    for act, cu in CU_DIRECTO.items():
        filas_cu.append([act, miles(cu), miles(round(cu * k, 2))])
    filas_mob = [["Tipo de ambiente", "Mobiliario / equipo", "¿Activo estratégico?", "Tipo (M/E)", "N° ambientes",
                  "Cantidad por ambiente", "Precio unitario con IGV (S/)"]]
    for f in MOB_EQ:
        filas_mob.append([f[0], f[1], f[2], f[3], f[4], f[5], miles(f[6])])
    mant_con = round(0.012 * C1["infra"] + 0.03 * (MOBILIARIO + EQUIPO), 2)
    pdf("08_Anexos_Costos_Unitarios_Mobiliario_y_Evaluacion.pdf", "Sustento de costos para los anexos de la FTE",
        f"{IE} - Subgerencia de Estudios y Proyectos de la Municipalidad Provincial de Huamanga - noviembre 2026", [
            "## 1. Costos unitarios referenciales (Anexo 01)",
            "Fuente de los costos unitarios: costos referenciales de la Subgerencia de Estudios y Proyectos de la "
            "Municipalidad Provincial de Huamanga, con precios de insumos de Huamanga. "
            "Fecha de actualización de los costos unitarios: 15/10/2026.",
            [["Concepto", "Porcentaje"], ["Gastos generales", "10 %"], ["Utilidad", "8 %"], ["IGV", "18 %"]],
            filas_cu,
            "## 2. Edificaciones de la propuesta (Anexo 02)",
            f"La propuesta tiene {len(EDIFICACIONES)} edificaciones. El detalle de ambientes está en el Excel de anexos "
            "(hoja Programa_Arquitectonico).",
            [["N°", "Edificación", "Pisos", "Niveles"]] + [[e[0], e[1], e[2], e[3]] for e in EDIFICACIONES],
            "Resumen de obras exteriores: cerco perimétrico, muro de contención y patio (espacios exteriores), todos en el "
            "piso 1, naturaleza (1) construcción, para primaria y secundaria (PS).",
            [["Costos indirectos", "Obras civiles", "Contingencia", "Mobiliario y equipo"],
             ["Gastos generales (S/)", miles(round((CD_EDIF + CD_EXT + CD_PROV) * GG, 2)), miles(round(CD_CONT * GG, 2)), "0.00"],
             ["Utilidad", "8 %", "8 %", "0 %"]],
            "## 3. Mobiliario y equipamiento (Anexo 03)",
            "Precios de mercado con IGV, sin transporte. Transporte y embalaje: 5 % del costo del mobiliario y equipo.",
            [["Kit", "Cantidad"]] + [[n, q] for n, q in KITS.items()],
            filas_mob,
            "## 4. Evaluación económica (Anexo 05)",
            "Se usan los mismos parámetros en las dos alternativas: tasa social de descuento 8 %, valor residual 10 %, "
            f"factor de corrección de la inversión {FC_PS} y factor de corrección de la operación y mantenimiento 0.75.",
            [["Parámetro", "Alternativa 1", "Alternativa 2"],
             ["Tasa social de descuento", "8 %", "8 %"],
             ["Factor de corrección de la inversión", FC_PS, FC_PS],
             ["Valor residual", "10 %", "10 %"],
             ["Factor de corrección de O&M", 0.75, 0.75]],
            "Alternativa 2, costos anuales del año 1 (los demás años son iguales):",
            [["Concepto", "S/ por año"],
             ["Costo sin proyecto (operación y mantenimiento actual)", miles(742_000 + 21_500)],
             ["Mantenimiento con proyecto", miles(round(mant_con * 1.15, 2))]],
        ])


def excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Matricula"
    ws.append([AVISO])
    ws.append(["Nivel", "Grado"] + ANIOS_HIST)
    for nivel, grados in MATRICULA.items():
        for g, v in grados.items():
            ws.append([nivel, g] + v)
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
        ws.append([1, n, q, um, act, "PS", cu])
    ws.append([])
    ws.append(["Obras provisionales, trabajos preliminares, seguridad y salud (tipo de activo: otros)"])
    ws.append(["Naturaleza", "Actividad", "Metrado", "Unidad", "Tipo de activo", "Niveles", "CU directo (S/)"])
    for n, um, q, cu in PROVISIONALES:
        ws.append([1, n, q, um, "otros", "PS", cu])
    ws.append([])
    ws.append(["Obras de contingencia"])
    ws.append(["Actividad", "Cantidad", "Unidad física", "Metrado", "Unidad de medida", "Niveles", "CU directo (S/)"])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, cant, und, m, um, "PS", cu])
    ws = wb.create_sheet("Cronograma")
    ws.append(["Concepto", "Dato"])
    ws.append(["Fecha de inicio de ejecución", "abril de 2027"])  # conflicto a propósito con el Word (mayo)
    ws.append(["Tipo de periodo", "meses"])
    ws.append(["Número de periodos", 14])
    for w in wb.worksheets:
        for col in "ABCDEFGH":
            w.column_dimensions[col].width = 22
        for c in w[1]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "Anexo_Datos_IE_38037.xlsx")


def foto_celular():
    """Página 1 del informe de topografía fotografiada con el celular: torcida, con sombra y algo borrosa."""
    tmp = SALIDA / "_tmp03.pdf"
    doc03(tmp)
    pix = fitz.open(tmp)[0].get_pixmap(dpi=130)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    tmp.unlink()
    fondo = Image.new("RGB", (int(img.width * 1.18), int(img.height * 1.12)), (122, 104, 86))  # mesa de madera
    hoja = img.rotate(-3.2, expand=True, fillcolor=(122, 104, 86), resample=Image.BICUBIC)
    fondo.paste(hoja, ((fondo.width - hoja.width) // 2, (fondo.height - hoja.height) // 2))
    sombra = Image.linear_gradient("L").rotate(35, expand=True).resize(fondo.size)
    fondo = Image.composite(fondo, ImageEnhance.Brightness(fondo).enhance(0.72), sombra)
    fondo = fondo.filter(ImageFilter.GaussianBlur(0.6))
    fondo = ImageEnhance.Color(fondo).enhance(0.85)
    fondo.save(SALIDA / "06_Foto_informe_topografia.jpg", quality=78)


def escaneo_certificado():
    """Certificado de búsqueda catastral como PDF escaneado: solo imagen, sin texto seleccionable."""
    tmp = SALIDA / "_tmp07.pdf"
    pdf("_tmp07.pdf", "Certificado de búsqueda catastral", "Publicidad N° 2026-4471820 (ficticio) - SUNARP", [
        "## Datos del predio consultado",
        [["Campo", "Dato"],
         ["Ubicación", "Av. Libertadores s/n, cuadra 3, Quinua, Huamanga, Ayacucho"],
         ["Partida registral", "N° 11023847"],
         ["Titular", "Municipalidad Distrital de Quinua"],
         ["Área inscrita", "3,180.00 m2"],
         ["Resultado", "El polígono no se superpone con otros predios inscritos."]],
        "Se expide el presente certificado a solicitud de la Municipalidad Provincial de Huamanga, para el trámite de "
        "cesión en uso a favor del Ministerio de Educación.",
    ], tmp)
    pix = fitz.open(tmp)[0].get_pixmap(dpi=110, colorspace=fitz.csGRAY)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).rotate(0.8, expand=False, fillcolor=255)
    # Papel de escáner: grano gris en el fondo; el texto se conserva (multiplicar oscurece, no aclara).
    papel = Image.effect_noise(img.size, 22).point(lambda v: 255 if v > 110 else 228)
    img = ImageChops.multiply(img.convert("L"), papel)
    tmp.unlink()
    out = fitz.open()
    buf = io.BytesIO()
    img.convert("L").save(buf, "JPEG", quality=70)
    page = out.new_page(width=A4[0], height=A4[1])
    page.insert_image(page.rect, stream=buf.getvalue())
    out.save(SALIDA / "07_Certificado_busqueda_catastral_ESCANEADO.pdf")


LEEME = f"""CASO DE PRUEBA FICTICIO - FTE EBR - {IE}, Quinua, Huamanga, Ayacucho
Código de local: 076047 (real, del Padron_web; todo lo demás es inventado)

Archivos (súbelos al chat o a la pestaña Archivos del Excel en blanco):
  01  PDF   Diagnóstico y datos generales (institucionalidad, brecha, área de influencia, involucrados)
  02  PDF   Estudio de mercado (matrícula, proyección, tamaño)
  03  PDF   Topografía, mecánica de suelos y peligros
  04  PDF   Infraestructura existente, servicios básicos y predio (no saneado)
  05  WORD  Planteamiento, costos, cronograma, O&M, evaluación, ejecución y responsables
  06  JPG   Foto de celular de la página 1 del documento 03 (torcida y con sombra)
  07  PDF   Certificado de búsqueda catastral ESCANEADO (sin texto: la IA lo debe leer como imagen)
  08  PDF   Sustento de costos de los anexos: costos unitarios, edificaciones, kits y mobiliario, factores de evaluación
  Anexo_Datos_IE_38037.xlsx  matrícula, presupuesto, cronograma, edificaciones, programa arquitectónico y obras exteriores

Qué debería pasar:
  - H100 = 076047: las fórmulas llenan ubigeo 050108, I.E. y códigos modulares.
  - 1.3 Naturaleza = MEJORAMIENTO (no "Mejoramiento y ampliación").
  - Agua y desagüe sin red pública: (4) Pilón de uso público / (1) Tanque Séptico.
  - Predio no saneado: (A2) Municipalidad, Cesión en uso; arreglos institucionales = Si.
  - Tipo de periodo = meses.

Anexos (hojas que también se llenan):
  - Anexo 01: fuente y fecha de costos, GG 0.1 / utilidad 0.08 / IGV 0.18 y costo unitario total por activo.
  - Anexo 02: {len(EDIFICACIONES)} edificaciones, {len(AMBIENTES)} ambientes, {len(EXTERIORES)} obras exteriores, {len(PROVISIONALES)} provisionales y 1 de contingencia.
  - Anexo 03: {len(KITS)} kits, {len(MOB_EQ)} artículos de mobiliario y equipo, transporte 0.05.
  - Anexo 05: tasa 0.08, factor de inversión {FC_PS}, valor residual 0.1, factor de O&M 0.75 (ambas alternativas).

Conflictos puestos a propósito (la revisión debería mostrarlos):
  - Área del terreno: 3,260.00 m2 (topografía, docs 03 y 06) vs 3,180.00 m2 (partida, docs 04 y 07).
    La FTE usa el levantamiento topográfico.
  - Inicio de la ejecución: mayo de 2027 (Word 05) vs abril de 2027 (Excel de anexos).
  - Población afectada: {total('Primaria', -2) + total('Secundaria', -2)} (doc 01, matrícula 2024) vs beneficiarios {BENEF} (docs 02 y 05, matrícula 2025).

Montos: costo total alternativa 1 S/ {miles(C1['total'])} · alternativa 2 S/ {miles(C2['total'])}
"""

if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02, doc03, doc04, doc05_word, doc08, excel, foto_celular, escaneo_certificado):
        f()
    (SALIDA / "LEEME.txt").write_text(LEEME, encoding="utf-8")
    print(f"Secciones {SECC} · aulas a construir {NUEVAS} · beneficiarios {BENEF}")
    print(f"Costo total Alt1 S/ {miles(C1['total'])} · Alt2 S/ {miles(C2['total'])}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>8}  {p.name}")
