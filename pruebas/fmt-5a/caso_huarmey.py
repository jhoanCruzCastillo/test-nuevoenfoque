"""Comisaría contada de corrido, con el test respondido dentro del texto. De control: la IA no lo vio mientras se afinaba."""
from motor_casos import *  # noqa: F403

TITULO = "Huarmey: ampliación de una comisaría (documentos en prosa, test respondido en el texto, ficha de baja y mediana complejidad, sector del Gobierno Nacional)"
TIPO = "PI"
NOMBRE = "Mejoramiento y ampliación del servicio policial operativo básico en la Comisaría PNP Puerto Grande, distrito de Huarmey, provincia de Huarmey, departamento de Áncash"
COMPETENCIA = "-"
_m = ("Gobierno Nacional", "Interior", "Ministerio del Interior")
OPMI = (*_m, "Oficina de Programación Multianual de Inversiones", "Econ. Tatiana Beltrán Ormeño")
UF = (*_m, "Oficina General de Infraestructura", "Arq. Renzo Malpica Ñaupas")
UEI = (*_m, "Dirección de Ejecución de Obras", "Ing. Lourdes Cahua Peves")
UE = ("Ministerio del Interior", "032", "Oficina General de Infraestructura")
FUNCION = ("05 Orden público y seguridad", "014 Orden interno", "0028 Operaciones policiales", "Interior", "Servicio policial operativo básico", "Comisarías")
NATURALEZA = "mejoramiento y ampliación"
AREA = [("Áncash", "Huarmey", "Huarmey", "Puerto Grande", "-10.0712, -78.1583")]
UPS = [("C-1187", "Comisaría PNP Puerto Grande", "NO LINEAL", "Áncash", "Huarmey", "Huarmey", "Puerto Grande", "-10.0705, -78.1569")]
PELIGRO = [("la Comisaría PNP Puerto", "sismos"), ("la Comisaría PNP Puerto", "arenamiento")]
DIRECTA = [("Pobladores de la jurisdicción de la comisaría", "Personas", 31480, 2026, "Áncash", "Huarmey", "Huarmey", "Puerto Grande")]
BRECHAS = [("Servicio policial operativo básico", "Porcentaje de comisarías básicas que operan en condiciones inadecuadas", "CALIDAD", "87.3", "Comisaría", 1)]
PLANES = [(1, "L1.2", "OEI.01", "AEI.01.05")]
HIPOTESIS = [("La población de Puerto Grande recibe un servicio policial limitado.", "El local fue una vivienda, tiene 210 m2 para 64 efectivos y un solo calabozo.")]
ALTERNATIVAS = ["Demoler el local y construir uno nuevo de tres pisos en el mismo terreno.", "Reforzar el local y construir un pabellón al costado."]
COSTOS = [8640000, 913500, 388200, 540000, 0, 95000, 0]
OTROS = [214000, 377600, 452300, 58000]
OYM_SI = True
OYM = "-"
ENTIDAD = ("007", "Ministerio del Interior", "")
UE_OYM = ("002", "Dirección de Economía y Finanzas de la PNP")
RIESGOS = {1: "El suelo arenoso puede obligar a cimentar más hondo y encarecer la obra.", 6: "Los vecinos reclaman que la comisaría no se traslade durante la obra.", 8: "El Sector podría recortar la asignación del segundo año."}
BENEFICIOS = {1: "Más denuncias atendidas en el día.", 3: "Mejora la seguridad de los comercios del puerto."}
TEST = [1, 0, 2, 1, 1, 1, 1, 0, 2, 0, 1, 1, 1]
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 2, 132800, 2, [1], [0], [2]
CORRIGE = {f"B{B.DIR[0]}": cont("jurisdicción de la")}  # noqa: F405
PROHIBIDOS = {c("H320"): [377600], c("J12"): ["C-1187"], c("W21"): ["X"]}  # noqa: F405


class _Mudo:
    h = p = t = lambda self, *x: None  # noqa: E731


def _espera(k, E, *secciones):
    for s in secciones:
        s(k, _Mudo(), E)


def nota(k, D, E):
    _espera(k, E, s_idea, s_competencia, s_organos, s_funcion, s_lugar, s_poblacion, s_problema, s_brecha)  # noqa: F405
    D.h("Asunto")
    D.p("Se presenta la idea del proyecto de inversión «" + NOMBRE + "», para su registro. El Ministerio del Interior es competente para formular y evaluar esta clase de proyectos en todo el país.")
    D.h("Situación")
    D.p("La población de Puerto Grande recibe un servicio policial limitado. El local fue una vivienda, tiene 210 m2 para 64 efectivos y un solo calabozo. La jurisdicción de la comisaría tiene 31 480 personas, según la proyección para 2026.")
    D.p("La Comisaría PNP Puerto Grande (código C-1187) queda en el centro poblado Puerto Grande, distrito y provincia de Huarmey, Áncash, en la coordenada -10.0705, -78.1569. Su jurisdicción tiene como centro -10.0712, -78.1583. Según el GeoInvierte, la Comisaría PNP Puerto Grande está en zona de peligro por sismos y arenamiento; no hay áreas protegidas ni ecosistemas cerca.")
    D.p("Se quiere mejorar el servicio y también ampliar su capacidad. Se interviene en una sola unidad productora, con un solo servicio.")
    D.h("Opciones")
    D.p("Se ven dos salidas. a) " + ALTERNATIVAS[0] + " b) " + ALTERNATIVAS[1])
    D.h("Clasificación y brecha")
    D.p("Función 05 Orden público y seguridad; división 014 Orden interno; grupo 0028 Operaciones policiales; Sector Interior; servicio policial operativo básico; tipología comisarías.")
    D.p("El indicador al que aporta es de calidad: porcentaje de comisarías básicas que operan en condiciones inadecuadas, que el Sector publicó en 87.3 %. El proyecto reduce la brecha en 1 comisaría; la unidad de medida es la comisaría.")
    D.p("En cuanto a planes, está en el " + B.EJES[0] + " Lineamiento L1.2, de presencia policial en las calles. En el PEI del Ministerio: objetivo OEI.01 Reducir los delitos que afectan a la población; acción AEI.01.05 Comisarías con condiciones adecuadas para el servicio.")
    D.h("Firmas y encargados")
    D.p("Formula la Oficina General de Infraestructura del Ministerio del Interior (Gobierno Nacional, Sector Interior); su responsable es el Arq. Renzo Malpica Ñaupas. Ejecutará la Dirección de Ejecución de Obras del mismo ministerio, unidad ejecutora de inversiones a cargo de la Ing. Lourdes Cahua Peves. Por la Oficina de Programación Multianual de Inversiones del ministerio responde la Econ. Tatiana Beltrán Ormeño.")


def gestion(k, D, E):
    _espera(k, E, s_test, s_riesgos, s_sostenible, s_documento)  # noqa: F405
    D.h("Riesgo e incertidumbre")
    D.p("Para estimar la demanda se necesitarán sobre todo encuestas y conteos propios, es decir, fuentes de información primaria. No se dispone de normas técnicas para el diseño de comisarías de este tamaño. Por su naturaleza se responde como ampliación. La unidad productora no es lineal: ocupa un solo terreno. Bastan hasta 3 estudios técnicos preliminares.")
    D.p("Solo se prevé uno de los tres casos de afectación: interferencias con una red de agua; no hay expropiación ni paso de servidumbre. No está en zonas protegidas ni de amortiguamiento. Sí tiene alta exposición y vulnerabilidad a peligros naturales. Los equipos de tecnología y los intangibles no llegan al 30 % del costo de inversión. No se dispone de un modelo de gestión del servicio.")
    D.p("No se necesitan insumos de costo muy variable ni estudios de mercado específicos. No hace falta la validación ni la aceptación de los usuarios. El horizonte de evaluación no supera los 10 años.")
    D.h("Riesgos del proyecto")
    D.p("Construcción: el suelo arenoso puede obligar a cimentar más hondo y encarecer la obra. Social: los vecinos reclaman que la comisaría no se traslade durante la obra. Financiero: el Sector podría recortar la asignación del segundo año.")
    D.h("Lo que gana la población")
    D.p("Beneficio directo, por mayor uso del servicio: más denuncias atendidas en el día. Externalidad positiva: mejora la seguridad de los comercios del puerto.")
    D.h("Después de la obra")
    D.p("El Ministerio del Interior (código de entidad 007) asumirá la operación y el mantenimiento con su propio presupuesto, por medio de la unidad ejecutora 002 – Dirección de Economía y Finanzas de la PNP.")
    D.h("Recursos")
    D.p("La inversión la paga el Ministerio del Interior con su unidad ejecutora 032 – Oficina General de Infraestructura, con recursos ordinarios asignados por el Sector Interior del Gobierno Nacional. La obra se contratará (administración indirecta, por contrata).")
    D.p("La viabilidad se sustentará con una ficha técnica para proyectos de baja y mediana complejidad. Prepararla costará S/ 132 800; la hará en parte el equipo de la Unidad Formuladora y en parte un consultor (modalidad mixta).")


def montos(k, D, E):
    _espera(k, E, s_costos)  # noqa: F405
    D.h("Estimado de inversión")
    D.p(f"Infraestructura S/ {num(COSTOS[0])}; equipamiento S/ {num(COSTOS[1])}; mobiliario S/ {num(COSTOS[2])}; dos patrulleros (vehículos) S/ {num(COSTOS[3])}; capacitación, que es un intangible, S/ {num(COSTOS[5])}. Esos montos ya incluyen costos directos e indirectos y suman S/ {num(sum(COSTOS))}.")  # noqa: F405
    D.p(f"Aparte: gestión del proyecto S/ {num(OTROS[0])}, expediente técnico S/ {num(OTROS[1])}, supervisión S/ {num(OTROS[2])} y liquidación S/ {num(OTROS[3])}. La inversión total llega a S/ {num(sum(COSTOS) + sum(OTROS))}.")  # noqa: F405


DOCUMENTOS = [("01_Nota_de_la_idea.pdf", "Nota sobre la comisaría de Puerto Grande", [nota]), ("02_Gestion_y_riesgos.docx", "Gestión, riesgos y sostenimiento", [gestion]), ("03_Estimado_scan.pdf", "Estimado de inversión", [montos])]
LEEME = """Qué prueba: de control. Todo en prosa, hasta los costos (escaneados) y las trece respuestas del test. Trampas: el ministerio es a la vez quien formula, ejecuta, paga y opera, con dos unidades ejecutoras; código de la comisaría; costo de la ficha y del expediente."""
