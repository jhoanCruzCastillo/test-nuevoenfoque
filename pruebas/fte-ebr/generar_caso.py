"""Caso de prueba FICTICIO para validar el llenado de la FTE EBR con IA.

Genera 5 PDF y un Excel de anexos de un proyecto inventado (I.E. N° 56042, Tinta, Canchis, Cusco),
con los datos que pide la FICHA y sus Anexos 1 a 5. Los montos se calculan aquí para que sean coherentes
entre documentos. Uso:  python pruebas/fte-ebr/generar_caso.py  ->  pruebas/fte-ebr/caso-tinta/
"""
from pathlib import Path

import openpyxl
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-tinta"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
PROYECTO = ("MEJORAMIENTO Y AMPLIACIÓN DEL SERVICIO EDUCATIVO DE PRIMARIA Y SECUNDARIA DE LA INSTITUCIÓN "
            "EDUCATIVA N° 56042, DISTRITO DE TINTA, PROVINCIA DE CANCHIS, DEPARTAMENTO DE CUSCO")

# ---------------------------------------------------------------- datos calculados
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
MATRICULA = {  # por grado, 2021-2025
    "Primaria": {"1°": [31, 30, 29, 28, 28], "2°": [30, 30, 29, 28, 27], "3°": [31, 29, 29, 28, 28],
                 "4°": [30, 29, 28, 28, 27], "5°": [30, 29, 28, 28, 28], "6°": [30, 29, 28, 28, 27]},
    "Secundaria": {"1°": [45, 46, 47, 48, 49], "2°": [43, 45, 46, 47, 48], "3°": [43, 44, 45, 46, 47],
                   "4°": [42, 43, 45, 45, 46], "5°": [41, 42, 43, 45, 46]},
}
TASA = {"Primaria": -0.012, "Secundaria": 0.018}  # crecimiento anual de la matrícula (tendencia 2021-2025)
MAX_AULA = {"Primaria": 30, "Secundaria": 35}
AULAS_EXIST = {"Primaria": 6, "Secundaria": 7}  # existentes
AULAS_OPT = {"Primaria": 2, "Secundaria": 3}  # existentes que NO requieren intervención (oferta optimizada)
HORIZONTE = 10  # años de funcionamiento


def total(nivel, i):
    return sum(v[i] for v in MATRICULA[nivel].values())


def proyeccion(nivel):
    base = total(nivel, -1)
    return [round(base * (1 + TASA[nivel]) ** t) for t in range(HORIZONTE + 1)]


def secciones(nivel, alumnos):
    grados = len(MATRICULA[nivel])
    por_grado = alumnos / grados
    return grados * max(1, -(-round(por_grado) // MAX_AULA[nivel]))


PROY = {n: proyeccion(n) for n in MATRICULA}
SECC = {n: secciones(n, max(PROY[n])) for n in MATRICULA}
NUEVAS = {n: SECC[n] - AULAS_OPT[n] for n in MATRICULA}

# Activos de infraestructura (Alternativa 1, convencional): nombre, und, cantidad, m2, costo unitario directo S//m2
INFRA = [
    ("Aula de Educación Primaria", "aulas", NUEVAS["Primaria"], 62 * NUEVAS["Primaria"], 2650),
    ("Aula de Educación Secundaria", "aulas", NUEVAS["Secundaria"], 62 * NUEVAS["Secundaria"], 2650),
    ("Sala de Usos Múltiples", "ambientes", 1, 180, 2950),
    ("Biblioteca Escolar", "ambientes", 1, 120, 2950),
    ("Aula de Innovación Pedagógica", "ambientes", 1, 72, 2950),
    ("Laboratorios y/o Talleres (Laboratorio de Ciencias)", "ambientes", 1, 96, 2980),
    ("Laboratorios y/o Talleres (Taller EPT)", "ambientes", 1, 96, 2730),
    ("Servicios Higiénicos", "ambientes", 2, 90, 3100),
    ("Ambientes Administrativos (Dirección y Secretaría)", "ambientes", 1, 110, 2900),
]
EXTERIORES = [
    ("Cercos y/o portadas", "ml", 286, 420),
    ("Espacios Deportivos - sin cobertura (losa multiuso)", "m2", 600, 180),
    ("Patios, veredas y rampas", "m2", 900, 120),
]
MOBILIARIO = 285_000
EQUIPO = 410_000
INTANGIBLE = 25_000  # capacitación en gestión del mantenimiento
GG, UT, IGV = 0.10, 0.10, 0.18


def con_indirectos(cd):
    return round(cd * (1 + GG + UT) * (1 + IGV), 2)


CD_INFRA_1 = sum(m2 * cu for *_, m2, cu in INFRA) + sum(q * cu for _, _, q, cu in EXTERIORES)
FACTOR_ALT2 = 1.14  # módulos prefabricados: más caros, menos plazo
CD_INFRA_2 = round(CD_INFRA_1 * FACTOR_ALT2, 2)


def costos(cd_infra):
    infra = con_indirectos(cd_infra)
    mob, eq, intg = round(MOBILIARIO * 1.18, 2), round(EQUIPO * 1.18, 2), round(INTANGIBLE * 1.18, 2)
    componentes = infra + mob + eq + intg
    gestion, et, sup, liq = (round(componentes * p, 2) for p in (0.02, 0.03, 0.04, 0.005))
    ccc = round((componentes + gestion + et + sup + liq) * 0.005, 2)
    tot = round(componentes + gestion + et + sup + liq + ccc, 2)
    return dict(infra=infra, mob=mob, eq=eq, intg=intg, gestion=gestion, et=et, sup=sup, liq=liq, ccc=ccc, total=tot)


C1, C2 = costos(CD_INFRA_1), costos(CD_INFRA_2)
BENEF = total("Primaria", -1) + total("Secundaria", -1)
FC_PS = 0.80  # factor de corrección a precios sociales (promedio ponderado, ficticio)


def miles(x):
    return f"{x:,.2f}"


# ---------------------------------------------------------------- PDF
EST = getSampleStyleSheet()
H1, H2, P = EST["Title"], EST["Heading2"], EST["BodyText"]
H1.fontSize = 15


def tabla(filas, anchos=None):
    filas = [[Paragraph(str(c), P) for c in f] for f in filas]
    t = Table(filas, colWidths=anchos, repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def pdf(nombre, titulo, subtitulo, bloques):
    def pie(c, d):
        c.saveState()
        c.setFont("Helvetica-Oblique", 7.5)
        c.drawString(1.8 * cm, A4[1] - 1.1 * cm, AVISO)
        c.drawString(1.8 * cm, 1.0 * cm, f"I.E. N° 56042 - Tinta, Canchis, Cusco   ·   Página {d.page}")
        c.restoreState()

    doc = SimpleDocTemplate(str(SALIDA / nombre), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.7 * cm, bottomMargin=1.6 * cm)
    story = [Paragraph(titulo, H1), Paragraph(subtitulo, P), Spacer(1, 8)]
    for b in bloques:
        if isinstance(b, str):
            story.append(Paragraph(b[3:], H2) if b.startswith("## ") else Paragraph(b, P))
        else:
            story.append(tabla(*b) if isinstance(b, tuple) else tabla(b))
        story.append(Spacer(1, 6))
    doc.build(story, onFirstPage=pie, onLaterPages=pie)


def doc01():
    pdf("01_Informe_Diagnostico_IE_y_Datos_Generales.pdf", "Informe de diagnóstico y datos generales del proyecto",
        "I.E. N° 56042 - UGEL Canchis - noviembre 2026", [
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Código del proyecto (Banco de Inversiones)", "Aún no asignado (se genera al registrar la FTE)"],
             ["Naturaleza de la intervención", "MEJORAMIENTO Y AMPLIACIÓN"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Servicio educativo intervenido", "Educación Primaria y Educación Secundaria (EBR)"],
             ["Grupo funcional", "0105 Educación Secundaria (nivel con mayor inversión); también atiende 0104 Primaria"],
             ["Código de local educativo", "156831 (real, del Padron_web; el resto de datos es ficticio)"],
             ["Códigos modulares", "Según Padron_web (local 156831)"],
             ["Ubicación", "Localidad de Tinta, distrito de Tinta (UBIGEO 080608), provincia de Canchis, departamento de Cusco"],
             ["Dirección", "Jr. Túpac Amaru N° 210, Tinta"],
             ["Altitud", "3,479 msnm"],
             ["Coordenadas (WGS84)", "Latitud -14.1447, Longitud -71.4078"],
             ["Ámbito", "Sierra / urbano-rural"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"],
             ["OPMI", "Gobierno Regional", "Gobierno Regional de Cusco", "Oficina de Programación Multianual de Inversiones",
              "Econ. Marco Antonio Huamán Ccori (ficticio)"],
             ["UF", "Gobierno Regional", "Gobierno Regional de Cusco", "Gerencia Regional de Educación Cusco - Unidad Formuladora",
              "Arq. Lucía Fernanda Paredes Quispe (ficticio)"],
             ["UEI", "Gobierno Regional", "Gobierno Regional de Cusco", "Gerencia Regional de Infraestructura",
              "Ing. Julio César Mamani Torres (ficticio)"],
             ["UEP", "-", "-", "Unidad Ejecutora 306 - Educación Canchis", "-"]],
            "## 3. Brecha que atiende (PMI 2027-2029)",
            [["Indicador", "Espacio geográfico", "Año base", "Valor (%)", "Contribución del proyecto"],
             ["Porcentaje de instalaciones educativas que brindan el servicio de educación primaria con capacidad instalada inadecuada",
              "Distrito", "2025", "78.50", "1 (una instalación educativa)"],
             ["Porcentaje de instalaciones educativas que brindan el servicio de educación secundaria con capacidad instalada inadecuada",
              "Distrito", "2025", "82.30", "1 (una instalación educativa)"]],
            "Tipo de brecha: brecha de calidad (la I.E. existe, pero su capacidad instalada es inadecuada). No hay brecha de cobertura.",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito", "UBIGEO"],
             ["1", "Tinta", "Cusco", "Canchis", "Tinta", "080608"],
             ["2", "Queromarca", "Cusco", "Canchis", "Tinta", "080608"],
             ["3", "Sallca", "Cusco", "Canchis", "Tinta", "080608"]],
            "Área de estudio: distrito de Tinta. Área de influencia: localidades de Tinta, Queromarca y Sallca, "
            "de donde provienen el 96 % de los estudiantes (padrón de matrícula 2025). El acceso es por la carretera "
            "asfaltada Cusco-Sicuani (PE-3S); los estudiantes de Queromarca y Sallca caminan entre 20 y 40 minutos.",
            "## 5. Población afectada",
            f"Población afectada: {BENEF} estudiantes matriculados en 2025 ({total('Primaria', -1)} de primaria y "
            f"{total('Secundaria', -1)} de secundaria), además de 24 docentes y 6 administrativos.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"],
             ["Estudiantes", "Local", "I.E. N° 56042", "Beneficiario", "Aulas seguras y adecuadas", "Uso adecuado de la infraestructura"],
             ["Padres de familia (APAFA)", "Local", "APAFA I.E. N° 56042", "Cooperante", "Mejor servicio educativo para sus hijos",
              "Mano de obra no calificada en mantenimiento"],
             ["Directivos y docentes", "Local", "I.E. N° 56042", "Beneficiario", "Ambientes pedagógicos adecuados", "Gestión del mantenimiento"],
             ["UGEL Canchis", "Regional", "Gobierno Regional de Cusco", "Cooperante", "Cerrar brechas de su jurisdicción",
              "Asignación de plazas docentes y supervisión"],
             ["Municipalidad Distrital de Tinta", "Local", "Municipalidad Distrital de Tinta", "Cooperante",
              "Desarrollo del distrito", "Acta de compromiso de apoyo con maquinaria"],
             ["Gobierno Regional de Cusco", "Regional", "Gobierno Regional de Cusco", "Cooperante", "Ejecutar la inversión",
              "Financiamiento de la inversión y de la O&M"]],
        ])


def doc02():
    filas_hist = [["Nivel / grado"] + [str(a) for a in ANIOS_HIST]]
    for nivel, grados in MATRICULA.items():
        for g, v in grados.items():
            filas_hist.append([f"{nivel} {g}"] + v)
        filas_hist.append([f"<b>Total {nivel}</b>"] + [f"<b>{total(nivel, i)}</b>" for i in range(5)])
    balance = [["Año"] + [str(t) for t in range(HORIZONTE + 1)]]
    for n in MATRICULA:
        balance.append([f"Demanda {n} (estudiantes)"] + PROY[n])
        balance.append([f"Oferta optimizada {n} (estudiantes)"] + [AULAS_OPT[n] * MAX_AULA[n]] * (HORIZONTE + 1))
    pdf("02_Estudio_Demanda_y_Oferta_Matricula.pdf", "Estudio de mercado: demanda, oferta y tamaño",
        "I.E. N° 56042 - Unidad Formuladora GRE Cusco", [
            "## 1. Fuentes y supuestos",
            "Fuente de la matrícula: ESCALE - Censo Educativo 2021-2025 (valores ficticios para esta prueba). "
            "Horizonte de evaluación: 10 años de funcionamiento. La demanda efectiva se proyecta con la tasa de crecimiento "
            "promedio de la matrícula 2021-2025 de la propia I.E.: "
            f"{TASA['Primaria'] * 100:.1f} % anual en primaria y {TASA['Secundaria'] * 100:.1f} % anual en secundaria. "
            "Supuestos: (1) se mantiene la tasa de crecimiento; (2) la I.E. sigue con un turno (mañana); "
            "(3) la oferta optimizada solo considera aulas que no requieren intervención.",
            "## 2. Matrícula histórica",
            filas_hist,
            "## 3. Balance oferta - demanda (estudiantes)",
            balance,
            "## 4. Tamaño: estimación de aulas",
            [["Concepto", "Primaria", "Secundaria"],
             ["Estudiantes matriculados 2025", total("Primaria", -1), total("Secundaria", -1)],
             ["Máximo de estudiantes por aula (criterios de diseño MINEDU)", MAX_AULA["Primaria"], MAX_AULA["Secundaria"]],
             ["Aulas existentes", AULAS_EXIST["Primaria"], AULAS_EXIST["Secundaria"]],
             ["Aulas optimizadas (existentes que no requieren intervención)", AULAS_OPT["Primaria"], AULAS_OPT["Secundaria"]],
             ["Secciones requeridas (año de mayor demanda)", SECC["Primaria"], SECC["Secundaria"]],
             ["Aulas nuevas a construir", NUEVAS["Primaria"], NUEVAS["Secundaria"]]],
            "Beneficiarios directos: estudiantes de educación primaria y secundaria de la I.E. N° 56042 (unidad de medida: estudiantes).",
        ])


def doc03():
    pdf("03_Informe_Topografia_Mecanica_Suelos_y_Peligros.pdf", "Levantamiento topográfico, mecánica de suelos y peligros",
        "Informe técnico preliminar N° 018-2026 (ficticio) - I.E. N° 56042", [
            "## 1. Levantamiento topográfico (Terreno 01)",
            [["Campo", "Dato"],
             ["¿Se adjunta estudio topográfico?", "Sí"],
             ["Área del terreno (levantamiento topográfico)", "4,850.00 m2"],
             ["Área del terreno útil", "4,320.00 m2 (descontando talud y franja de retiro de 3 m)"],
             ["Perímetro", "286.00 m"],
             ["Pendiente promedio", "4 % (terreno plano a ligeramente inclinado)"],
             ["Colindancias", "Frente: Jr. Túpac Amaru; derecha: Jr. Bolognesi; izquierda: propiedad de terceros; fondo: canal de regadío"],
             ["Cota de nivel", "3,479 msnm"]],
            "## 2. Mecánica de suelos (informe técnico preliminar)",
            [["Campo", "Dato"],
             ["¿Se adjunta informe de mecánica de suelos?", "Sí (4 calicatas a 3.0 m)"],
             ["Tipo de suelo predominante", "Grava y suelos gravosos (GP-GM, grava mal graduada con limo)"],
             ["Capacidad portante admisible", "1.45 kg/cm2 a 1.50 m de profundidad"],
             ["Nivel freático", "No detectado hasta 3.0 m"],
             ["Agresividad del suelo", "Baja (sulfatos 180 ppm, cloruros 95 ppm)"],
             ["Recomendación", "Cimentación corrida con zapatas aisladas; profundidad mínima de cimentación 1.50 m"]],
            "## 3. Peligros identificados en el terreno",
            [["Peligro", "¿Existe?", "Nivel", "Detalle", "Año del último evento"],
             ["Sismos", "Sí", "Alto", "Zona sísmica 3 (Norma E.030)", "2014"],
             ["Heladas", "Sí", "Muy Alto", "Temperaturas de hasta -8 °C entre junio y agosto (SENAMHI)", "2025"],
             ["Lluvias intensas", "Sí", "Medio", "Precipitaciones de diciembre a marzo; filtraciones en techos de adobe", "2024"],
             ["Inundaciones", "No", "-", "El canal de regadío del fondo no ha desbordado en los últimos 30 años", "-"],
             ["Huaicos / deslizamientos", "No", "-", "Terreno plano, lejos de quebradas", "-"],
             ["Tsunamis", "No", "-", "Zona andina", "-"]],
        ])


def doc04():
    pdf("04_Diagnostico_Infraestructura_y_Saneamiento_Fisico_Legal.pdf", "Diagnóstico de la infraestructura y saneamiento físico legal",
        "I.E. N° 56042 - visita de campo del 12/10/2026", [
            "## 1. Servicios básicos",
            [["Servicio", "¿Cuenta con red pública?", "Comentario"],
             ["Agua", "Sí", "Conexión de EPS Sicuani; servicio interrumpido 2 días por semana"],
             ["Desagüe", "Sí", "Conexión a red pública; buzón colapsado en temporada de lluvias"],
             ["Electricidad", "Sí", "Electro Sur Este; instalaciones internas deterioradas"],
             ["Internet", "Sí", "Fibra óptica, 40 Mbps"]],
            "## 2. Condición de la infraestructura existente",
            [["Especialidad", "Descripción"],
             ["Arquitectura", "Pabellón A (8 aulas de adobe, 1978) con muros fisurados y pisos de cemento pulido deteriorados. "
              "Pabellón B (5 aulas de concreto, 2012) en buen estado."],
             ["Estructuras", "Pabellón A sin sistema estructural sismorresistente; informe de evaluación recomienda demolición. "
              "Pabellón B cumple la Norma E.030."],
             ["Instalaciones eléctricas", "Cableado expuesto y sin pozo a tierra en el pabellón A."],
             ["Instalaciones sanitarias", f"Una batería de servicios higiénicos insuficiente (6 inodoros para {BENEF} estudiantes) y deteriorada."]],
            "## 3. Activos existentes de infraestructura",
            [["Activo", "Total existentes", "No requieren intervención", "Requieren demolición", "Comentario"],
             ["Aula de Educación Primaria", AULAS_EXIST["Primaria"], AULAS_OPT["Primaria"], AULAS_EXIST["Primaria"] - AULAS_OPT["Primaria"],
              "4 aulas en pabellón A (adobe)"],
             ["Aula de Educación Secundaria", AULAS_EXIST["Secundaria"], AULAS_OPT["Secundaria"],
              AULAS_EXIST["Secundaria"] - AULAS_OPT["Secundaria"], "4 aulas prestadas en pabellón A"],
             ["Sala de Usos Múltiples", 0, 0, 0, "No existe"],
             ["Biblioteca Escolar", 0, 0, 0, "Funciona en un rincón de la dirección"],
             ["Aula de Innovación Pedagógica", 0, 0, 0, "No existe"],
             ["Laboratorio de Ciencias", 0, 0, 0, "No existe"],
             ["Servicios Higiénicos", 1, 0, 1, "Batería única, deteriorada"],
             ["Ambientes Administrativos", 1, 0, 1, "Dirección en aula de adobe"]],
            "## 4. Obras exteriores",
            [["Activo", "¿Existe?", "¿Requiere intervención?", "Comentario"],
             ["Cercos y/o portadas", "Sí", "Sí", "Cerco de adobe parcialmente colapsado (286 ml)"],
             ["Muro de contención", "No", "No", "No se requiere"],
             ["Espacios Deportivos - sin cobertura", "Sí", "Sí", "Losa de tierra compactada, sin drenaje"],
             ["Patios, veredas y rampas", "Sí", "Sí", "Sin rampas de accesibilidad"]],
            "## 5. Mobiliario y equipos",
            "Mobiliario: 60 % de carpetas unipersonales deterioradas (más de 15 años de uso). "
            "Equipo: 8 computadoras obsoletas; no hay proyectores ni equipos de laboratorio.",
            "## 6. Predio y saneamiento físico legal (Predio 01)",
            [["Campo", "Dato"],
             ["¿Se adjunta informe técnico del diagnóstico del predio?", "Sí"],
             ["Código de predio (SINABIP)", "45871 (ficticio)"],
             ["Partida registral", "N° 02045871 - Zona Registral N° X, Sede Cusco (ficticio)"],
             ["Titular", "Ministerio de Educación (MINEDU)"],
             ["Área según partida registral", "4,780.00 m2"],
             ["¿Saneado a favor del MINEDU?", "Sí"],
             ["Arreglos institucionales", "No se requieren (el predio es del MINEDU)"],
             ["Disponibilidad física", "Sí: el predio está libre de ocupantes y de cargas"],
             ["¿Se adjunta certificado de búsqueda catastral?", "Sí"]],
            "Nota: el área del levantamiento topográfico (4,850.00 m2) difiere del área de la partida (4,780.00 m2). "
            "Para la FTE se usa el área del levantamiento topográfico; la rectificación de área está en trámite.",
        ])


def doc05():
    filas_c = [["Componente", "Alternativa 1 (S/)", "Alternativa 2 (S/)"]]
    for k, nombre in [("infra", "Infraestructura (inc. GG 10 %, utilidad 10 %, IGV)"), ("mob", "Mobiliario (inc. IGV)"),
                      ("eq", "Equipo (inc. IGV)"), ("intg", "Intangibles - capacitación (inc. IGV)"),
                      ("gestion", "Gestión del proyecto (2 %)"), ("et", "Expediente técnico (3 %)"),
                      ("sup", "Supervisión (4 %)"), ("liq", "Liquidación (0.5 %)"), ("ccc", "Control concurrente (0.5 %)"),
                      ("total", "<b>COSTO TOTAL DE INVERSIÓN</b>")]:
        filas_c.append([nombre, miles(C1[k]), miles(C2[k])])
    oym_sin, oym_op, oym_mant = 1_020_000, 1_065_000, 0.01 * C1["infra"]
    vacs1 = round(C1["total"] * FC_PS, 2)
    ce1, ce2 = round(vacs1 / BENEF, 2), round(C2["total"] * FC_PS / BENEF, 2)
    pdf("05_Planteamiento_Costos_Cronograma_y_Evaluacion.pdf", "Planteamiento, costos, cronograma y evaluación",
        "I.E. N° 56042 - Unidad Formuladora GRE Cusco", [
            "## 1. Problema, causas y medios",
            "Problema central: inadecuadas condiciones para la prestación del servicio educativo de primaria y secundaria de la I.E. N° 56042.",
            [["Causa directa (marcar en la FTE)", "¿Aplica?", "Medio fundamental"],
             ["Insuficiente e inadecuada infraestructura educativa", "Sí", "Infraestructura educativa que cumple con los estándares"],
             ["Alto riesgo de la integridad física de los alumnos", "Sí", "Seguridad para la integridad física de los alumnos"],
             ["Insuficiente e inadecuado mobiliario educativo", "Sí", "Mobiliario que cumple con los estándares normativos"],
             ["Insuficiente e inadecuado equipo educativo", "Sí", "Equipo que cumple con los estándares normativos"],
             ["Bajo nivel del servicio educativo", "No", "-"],
             ["Baja cobertura del servicio educativo", "No", "-"]],
            "## 2. Alternativas",
            "Alternativa 1 (recomendada): construcción convencional de concreto armado y albañilería confinada. "
            f"Alternativa 2: módulos prefabricados de estructura metálica (costo de infraestructura {round((FACTOR_ALT2 - 1) * 100)} % mayor, plazo menor).",
            "## 3. Horizonte de evaluación (meses)",
            [["Fase", "Alternativa 1", "Alternativa 2"],
             ["Contratación del expediente técnico", 2, 2], ["Elaboración del expediente técnico", 4, 3],
             ["Revisión y aprobación del expediente técnico", 1, 1], ["Contratación de la ejecución", 2, 2],
             ["Ejecución del proyecto", 12, 7], ["Recepción y liquidación", 2, 2],
             ["Fase de funcionamiento", HORIZONTE * 12, HORIZONTE * 12]],
            "## 4. Costos de inversión a precios de mercado",
            filas_c,
            "El detalle por activo está en Anexo_Datos_IE_56042.xlsx (hojas Costos_Unitarios y Presupuesto_Alt1).",
            "## 5. Cronograma (Alternativa 1)",
            "Fecha prevista de inicio de ejecución: marzo de 2027. Tipo de periodo: trimestres. Número de periodos: 6 "
            "(expediente técnico en el trimestre 1, obra del trimestre 2 al 5, mobiliario y equipo en el trimestre 5, liquidación en el 6). "
            "No hay aporte de los beneficiarios: todo se financia con recursos públicos.",
            "## 6. Operación y mantenimiento (anual, S/)",
            [["Concepto", "Sin proyecto", "Con proyecto"],
             ["Operación (remuneraciones, servicios, materiales)", miles(oym_sin), miles(oym_op)],
             ["Mantenimiento (infraestructura, mobiliario y equipo)", miles(38_000), miles(round(oym_mant + 0.03 * (MOBILIARIO + EQUIPO), 2))]],
            "Fecha prevista de inicio de operaciones: abril de 2029. Horizonte de funcionamiento: 10 años.",
            "## 7. Evaluación social (costo-eficiencia)",
            [["Indicador", "Alternativa 1", "Alternativa 2"],
             ["Costo de inversión a precios de mercado (S/)", miles(C1["total"]), miles(C2["total"])],
             ["Costo de inversión a precios sociales (S/)", miles(vacs1), miles(round(C2["total"] * FC_PS, 2))],
             ["Beneficiarios", BENEF, BENEF],
             ["Costo por beneficiario a precios sociales (S/)", miles(ce1), miles(ce2)]],
            "Se recomienda la Alternativa 1 por tener el menor costo por beneficiario.",
            "## 8. Sostenibilidad",
            "La UGEL Canchis (Unidad Ejecutora 306 - Educación Canchis) asume la operación y el mantenimiento con recursos del "
            "Programa de Mantenimiento de Locales Escolares. Documento: Acta de compromiso N° 041-2026-UGEL-C (ficticio). "
            "Medidas de reducción de riesgo: diseño sismorresistente (E.030), cobertura con aislamiento térmico contra heladas, "
            "canaletas y drenaje pluvial contra lluvias intensas.",
            "## 9. Ejecución, financiamiento y responsables",
            [["Campo", "Dato"],
             ["Modalidad de ejecución", "Administración indirecta - por contrata (expediente técnico y obra)"],
             ["Fuente de financiamiento", "Recursos ordinarios"],
             ["Modalidad de elaboración de la FTE", "Administración indirecta (por contrata)"],
             ["Consultor", "Consultores Andinos del Sur S.A.C. - RUC 20600000001 - Contrato N° 112-2026-GR CUSCO del 05/08/2026 (ficticio)"],
             ["Competencia", "Gobierno Regional de Cusco (competencia compartida en educación, Ley 27867)"]],
            [["Profesional", "DNI", "Especialidad", "Colegiatura"],
             ["Arq. Lucía Fernanda Paredes Quispe", "40000001", "Arquitecto", "CAP 13579"],
             ["Econ. Daniel Ccahuana Rojas", "40000002", "Economista", "CEC 2468"],
             ["Ing. Rosa Huillca Apaza", "40000003", "Ing. Civil", "CIP 112233"]],
            "## 10. Conclusión",
            "Resultado: VIABLE. Argumentos: el proyecto cierra la brecha de capacidad instalada inadecuada de una I.E. de primaria "
            "y una de secundaria en el distrito de Tinta, la alternativa 1 es la de menor costo por beneficiario y la "
            "operación y el mantenimiento están garantizados por la UGEL Canchis.",
            "Anexos que se adjuntan: Anexo 01 (costos unitarios), Anexo 02 (presupuesto de infraestructura), Anexo 03 "
            "(mobiliario y equipo), Anexo 04 (resumen de presupuesto), Anexo 05 (evaluación económica), informe de diagnóstico "
            "y análisis de oferta y demanda.",
        ])


# ---------------------------------------------------------------- Excel de anexos
def excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Matricula"
    ws.append([AVISO])
    ws.append(["Nivel", "Grado"] + ANIOS_HIST)
    for nivel, grados in MATRICULA.items():
        for g, v in grados.items():
            ws.append([nivel, g] + v)
    ws = wb.create_sheet("Proyeccion")
    ws.append(["Nivel", "Concepto"] + [f"Año {t}" for t in range(HORIZONTE + 1)])
    for n in MATRICULA:
        ws.append([n, "Demanda (estudiantes)"] + PROY[n])
        ws.append([n, "Secciones requeridas"] + [secciones(n, x) for x in PROY[n]])
    ws = wb.create_sheet("Costos_Unitarios")
    ws.append(["Fuente: costos referenciales RATDUE / MINEDU actualizados a octubre 2026 (ficticio)",
               None, None, "GG", GG, "Utilidad", UT, "IGV", IGV])
    ws.append(["Activo estratégico", "Unidad física", "UM", "Costo unitario directo (S//m2)", "Justificación"])
    for nombre, und, _, _, cu in INFRA:
        ws.append([nombre, und, "m2", cu, "Costo referencial MINEDU para zona sierra"])
    for nombre, um, _, cu in EXTERIORES:
        ws.append([nombre, "obras exteriores", um, cu, "Precio de mercado Sicuani 2026"])
    for titulo, cd_infra in (("Presupuesto_Alt1", CD_INFRA_1), ("Presupuesto_Alt2", CD_INFRA_2)):
        f = 1 if titulo.endswith("1") else FACTOR_ALT2
        ws = wb.create_sheet(titulo)
        ws.append(["Componente", "Tipo", "Cantidad", "Metrado", "UM", "CU directo", "CD", "GG", "Utilidad", "IGV", "Total"])
        for nombre, und, q, m2, cu in INFRA:
            cd = round(m2 * cu * f, 2)
            ws.append([nombre, "Infraestructura", q, m2, "m2", round(cu * f, 2), cd, round(cd * GG, 2), round(cd * UT, 2),
                       round(cd * (1 + GG + UT) * IGV, 2), con_indirectos(cd)])
        for nombre, um, q, cu in EXTERIORES:
            cd = round(q * cu, 2)
            ws.append([nombre, "Obras exteriores", 1, q, um, cu, cd, round(cd * GG, 2), round(cd * UT, 2),
                       round(cd * (1 + GG + UT) * IGV, 2), con_indirectos(cd)])
        ws.append(["Total CD infraestructura", None, None, None, None, None, round(cd_infra, 2)])
    ws = wb.create_sheet("Mobiliario_Equipo")
    ws.append(["Ambiente", "Tipo", "Descripción", "Cantidad", "Costo unitario (sin IGV)", "Subtotal"])
    items = [("Aulas de primaria", "Mobiliario", "Carpeta unipersonal y silla", 120, 420),
             ("Aulas de secundaria", "Mobiliario", "Carpeta unipersonal y silla", 245, 450),
             ("Aulas", "Mobiliario", "Escritorio y silla de docente", 11, 1200),
             ("Biblioteca y SUM", "Mobiliario", "Estantes, mesas y sillas", 1, 49_050),
             ("Aula de Innovación Pedagógica", "Equipo", "Computadora de escritorio", 30, 4200),
             ("Aulas", "Equipo", "Proyector multimedia y ecran", 11, 3800),
             ("Laboratorio de Ciencias", "Equipo", "Kit de laboratorio de ciencias", 1, 98_200),
             ("Taller EPT", "Equipo", "Equipamiento de taller", 1, 143_000)]
    for it in items:
        ws.append(list(it) + [it[3] * it[4]])
    ws = wb.create_sheet("OyM")
    ws.append(["Concepto", "Sin proyecto (anual)", "Con proyecto (anual)"])
    for fila in [("Remuneraciones", 912_000, 948_000), ("Servicios básicos", 46_000, 52_000),
                 ("Materiales educativos", 62_000, 65_000), ("Mantenimiento de infraestructura", 30_000, round(0.01 * C1["infra"], 2)),
                 ("Mantenimiento de mobiliario y equipo", 8_000, round(0.03 * (MOBILIARIO + EQUIPO), 2))]:
        ws.append(list(fila))
    for w in wb.worksheets:
        for c in w[1]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "Anexo_Datos_IE_56042.xlsx")


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02, doc03, doc04, doc05, excel):
        f()
    print(f"Secciones requeridas {SECC} · aulas nuevas {NUEVAS} · beneficiarios {BENEF}")
    print(f"Costo total Alt1 S/ {miles(C1['total'])} · Alt2 S/ {miles(C2['total'])}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>7}  {p.name}")
