"""Genera los documentos del caso de prueba «Camino vecinal Namora – Matara» para la FTE de Carreteras Interurbanas
(MTC, R.M. N° 936-2023-MTC/01; plantilla conocimiento/plantillas/fte-mtc-carreteras).

Caso ficticio pero verosímil: la Municipalidad Provincial de Cajamarca formula el mejoramiento del camino vecinal
CA-1158, tramo Namora – Matara (14.2 km, sierra), a nivel de solución básica. IMDA con proyecto al año 0 = 110 veh/día
(≤ 200: costo-eficiencia), dos alternativas (estabilizado + TSB y estabilizado + slurry seal), un solo tramo.

Salida (caso-namora/): 8 documentos de formatos variados, cada uno con la marca «CASO DE PRUEBA – DATOS FICTICIOS», y
LEEME.txt. El esperado lo arma esperado_caso_namora.py con estos mismos datos.

Trampas puestas a propósito:
  - conflictos: población beneficiaria (resumen 01: 6 842, INEI; oficio 03: 7 115, padrón) y ancho de calzada sin
    proyecto (presentación 05: 3.80 m, medido en campo; documento 04: 4.20 m);
  - fe de erratas (08): conteo del jueves de camiones de 2 ejes (el Excel 02 dice 41, vale 14) y mantenimiento
    rutinario con proyecto de la alternativa 1 (el documento 04 dice 4 850 S/ por km, vale 5 480);
  - el responsable de la Unidad Ejecutora de Inversiones no está en ningún documento (la celda queda vacía).

Uso:  python pruebas/fte-mtc-carreteras/generar_caso_namora.py   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import io
import os
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())

SALIDA = Path(__file__).resolve().parent / "caso-namora"
AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE CARRETERAS (no es un documento oficial)"

# ================================================================== datos generales (01)
NATURALEZA = "MEJORAMIENTO"
GRUPO_FUNCIONAL = "066 VIAS VECINALES"
ENTIDAD = "Municipalidad Provincial de Cajamarca"
OPMI_NOMBRE = "Oficina de Programación Multianual de Inversiones (Gerencia de Planeamiento y Presupuesto)"
OPMI_RESPONSABLE = "Econ. Carmen Rosa Chávez Terrones"
UF_NOMBRE = "Subgerencia de Estudios de Preinversión"
UF_RESPONSABLE = "Ing. Julio César Huamán Llanos"
UEI_NOMBRE = "Gerencia de Desarrollo Territorial e Infraestructura"  # su responsable NO está en los documentos
UEP_NOMBRE = "Municipalidad Provincial de Cajamarca"

DEPARTAMENTO, PROVINCIA = "CAJAMARCA", "CAJAMARCA"
ORIGEN = {"distrito": "NAMORA", "cp": "Namora", "ubigeo": "060111", "lat": "7°12'08\" S", "lon": "78°19'25\" O", "dec": (-7.2022, -78.3236)}
DESTINO = {"distrito": "MATARA", "cp": "Matara", "ubigeo": "060110", "lat": "7°15'23\" S", "lon": "78°15'46\" O", "dec": (-7.2564, -78.2628)}
REGION = "SIERRA"
CODIGO_RUTA = "CA-1158"
VIA = f"Camino vecinal {CODIGO_RUTA}: Namora – Matara"
LONGITUD = 14.2
PROG_INI, PROG_FIN = "0+000", "14+200"
PROYECTO = ("MEJORAMIENTO DEL SERVICIO DE TRANSITABILIDAD VIAL DEL CAMINO VECINAL CA-1158, TRAMO NAMORA – MATARA, "
            "DISTRITOS DE NAMORA Y MATARA, PROVINCIA DE CAJAMARCA, DEPARTAMENTO DE CAJAMARCA")
POB_RESUMEN = 6842  # CONFLICTO: INEI, proyección 2026 de los 14 centros poblados (01)
POB_OFICIO = 7115  # CONFLICTO: padrón de las municipalidades distritales (03)
CENTROS_POBLADOS = [("Namora", "Namora", 2140), ("San José de Namora", "Namora", 612), ("Tuyupampa", "Namora", 488),
                    ("Lucmacucho", "Namora", 402), ("Cashapampa", "Namora", 365), ("El Tingo", "Namora", 318),
                    ("Matara", "Matara", 1215), ("Cochapampa", "Matara", 342), ("La Shita", "Matara", 296),
                    ("Huayllapampa", "Matara", 254), ("Shimpampa", "Matara", 141), ("Quinuamayo", "Matara", 120),
                    ("Pampa Larga", "Matara", 82), ("Alto Matara", "Matara", 67)]
assert sum(c[2] for c in CENTROS_POBLADOS) == POB_RESUMEN

# ================================================================== involucrados (05)
# (nombre, ámbito, entidad, posición, intereses, contribución)
INVOLUCRADOS = [
    ("Gerencia de Desarrollo Territorial e Infraestructura", "Local", "Municipalidad Provincial de Cajamarca", "Cooperante",
     "Ejecutar la obra en el plazo previsto y cerrar la brecha vial de la provincia", "Financia la inversión con recursos determinados y supervisa la obra"),
    ("Instituto Vial Provincial de Cajamarca (IVP)", "Local", "Municipalidad Provincial de Cajamarca", "Cooperante",
     "Recibir un camino en buen estado que reduzca el costo de conservación", "Asume la operación y el mantenimiento rutinario y periódico"),
    ("Municipalidades distritales de Namora y Matara", "Local", "Gobiernos locales distritales", "Cooperante",
     "Integrar sus centros poblados con la ciudad de Cajamarca", "Aportan maquinaria para el mantenimiento y gestionan la libre disponibilidad del terreno"),
    ("Población de los 14 centros poblados (productores de leche y papa)", "Local", "Comités de usuarios del camino vecinal", "Beneficiario",
     "Reducir el tiempo y el costo de viaje para sacar su producción", "Ceden franjas de terreno y participan en faenas comunales"),
    ("Asociación de Transportistas Namora – Matara", "Otros", "Transportistas de pasajeros y carga", "Beneficiario",
     "Menor desgaste de los vehículos y más viajes por día", "Respetan los desvíos y horarios de tránsito durante la obra"),
]

# ================================================================== problema (05): casillas marcadas
CAUSAS_MARCADAS = {119: True, 120: False, 121: True, 122: True, 123: True, 124: True}  # sin puentes: 120 no
EFECTOS_MARCADOS = {127: True, 128: True, 129: True, 130: True, 131: False}  # no hay registro de accidentes: 131 no
COV_SIN, COV_CON = 2845600, 2196300  # 9.1, costo de operación vehicular acumulado anual (01)

ALT1 = ("Mejoramiento a nivel de solución básica: base granular estabilizada con emulsión asfáltica y tratamiento superficial "
        "bicapa (TSB), calzada de 5.50 m y bermas de 0.50 m, cunetas revestidas, 32 alcantarillas, muros de contención, "
        "protección ribereña y señalización")
ALT2 = ("Mejoramiento a nivel de solución básica: base granular estabilizada con emulsión asfáltica y mortero asfáltico "
        "(slurry seal), con la misma sección, obras de arte, drenaje y señalización que la alternativa 1")

DOCS_GESTIONAR = {165: True, 166: False, 167: True, 168: False, 169: True, 170: False}
NORMAS = ("Manual de Carreteras: Diseño Geométrico DG-2018; Manual de Carreteras: Suelos, Geología, Geotecnia y Pavimentos "
          "(sección suelos y pavimentos, R.D. N° 10-2014-MTC/14); Manual de Carreteras: Especificaciones Técnicas Generales "
          "para Construcción EG-2013; Manual de Dispositivos de Control del Tránsito Automotor para Calles y Carreteras (2016); "
          "Manual de Hidrología, Hidráulica y Drenaje")
HORIZONTE = 10
N_TRAMOS = 1
ANALISIS_TECNICO = ("Las dos alternativas técnicas comparten el trazo existente (14.2 km, sin variantes), la sección (calzada de "
                    "5.50 m y bermas de 0.50 m), las obras de arte, el drenaje y la señalización; difieren en la capa de "
                    "rodadura sobre la base estabilizada: tratamiento superficial bicapa (alternativa 1) o slurry seal "
                    "(alternativa 2). Con 110 veh/día y 0.18 millones de ejes equivalentes en 10 años, el estudio de suelos "
                    "(CBR de subrasante entre 6 % y 9 %) admite las dos soluciones básicas; el slurry seal exige un "
                    "mantenimiento periódico más caro. Se elige la alternativa 1 por su menor VACS por km.")

# ================================================================== estudio de tráfico (02)
TIPOS = ["Automovil", "Station Wagon", "Camioneta (Pickup/Panel)", "C.Rural (Combi)", "Micro", "Bus 2E", "Bus 3E", "Bus 4E",
         "Camión 2E", "Camión 3E", "Camión 4E", "Semitrayler (T2S1 / T2S2)", "Semitrayler (T2S3)", "Semitrayler (T3S1 / T3S2)",
         "Semitrayler (T3S3)", "Trayler (C2R2)", "Trayler (C2R3)", "Trayler (C3R2)", "Trayler (C3R3)"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
CONTEO = {  # total del día, ambos sentidos (filas 18 a 36 de A2.Demanda)
    "Automovil": [6, 5, 6, 7, 8, 12, 10],
    "Station Wagon": [14, 12, 13, 15, 16, 22, 19],
    "Camioneta (Pickup/Panel)": [24, 22, 23, 25, 27, 31, 28],
    "C.Rural (Combi)": [18, 16, 17, 18, 19, 24, 21],
    "Micro": [2, 2, 2, 2, 2, 3, 3],
    "Bus 2E": [2, 2, 2, 2, 2, 2, 2],
    "Camión 2E": [12, 10, 11, 14, 13, 9, 6],
    "Camión 3E": [5, 4, 5, 6, 6, 4, 2],
}
CONTEO_JUEVES_C2E_DICE = 41  # FE DE ERRATAS: el Excel 02 dice 41; vale 14
FCE_LIGEROS, FCE_PESADOS = 1.0614, 0.9872
PEAJE = "Unidad de Peaje Chilete (red vial nacional PE-08)"
MES_CONTEO, ANIO_CONTEO = "Setiembre", 2026
FECHAS_CONTEO = "del lunes 14 al domingo 20 de setiembre de 2026"
TRAFICO_GENERADO = 10
ESTACION = "E-01, km 0+850 (salida de Namora)"
LIGEROS = TIPOS[:5]


def imd():
    """IMD por tipo como lo calcula A2.Demanda: ROUNDUP(promedio de los 7 días × FCE)."""
    import math
    out = {}
    for t in TIPOS:
        c = CONTEO.get(t)
        if not c:
            out[t] = 0
            continue
        f = FCE_LIGEROS if t in LIGEROS else FCE_PESADOS
        out[t] = math.ceil(round(sum(c) / 7 * f, 9))
    return out


IMD = imd()
IMD_TOTAL = sum(IMD.values())  # 96
IMDA_CP0 = IMD_TOTAL + sum(__import__("math").ceil(round(v * TRAFICO_GENERADO / 100, 9)) for v in IMD.values())  # 110

# ================================================================== situación de la UP (04, 05): hoja B
ESTADO_ACTUAL = "Malo: afirmado deteriorado con baches, ahuellamiento, erosión de la plataforma y cunetas colmatadas"
VELOCIDAD_DISENO = "30 km/h"
CALZADA_SIN_PPT, CALZADA_SIN_DOC = "3.80", "4.20"  # CONFLICTO (05 medido en campo / 04)
CARACTERISTICAS = [  # (fila de la hoja B, rótulo, sin proyecto, con proyecto)
    (13, "Orografía", "Ondulado", "Ondulado"),
    (14, "Velocidad directriz", "20 km/h", "30 km/h"),
    (16, "Radio mínimo", "12 m", "25 m"),
    (17, "Radio excepcional", "10 m", "15 m"),
    (18, "Número de curvas por kilómetro", "9", "7"),
    (19, "Grados acumulados por kilómetro", "420", "310"),
    (21, "Pendiente mínima", "0.5 %", "0.5 %"),
    (22, "Pendiente máxima", "12 %", "10 %"),
    (23, "Pendiente máxima excepcional", "14 %", "12 %"),
    (25, "Número de carriles", "1", "2"),
    (27, "Ancho de calzada (m)", None, "5.50"),
    (28, "Ancho de berma (m)", "0", "0.50"),
    (29, "Tipo de pavimento", "Afirmado", "Solución básica (estabilizado+TSB)"),
    (30, "Cunetas", "De tierra, colmatadas", "Triangulares revestidas de concreto de 0.75 m x 0.30 m"),
    (31, "Bombeo", "Sin bombeo definido", "2.5 %"),
    (32, "Sobreanchos", "No tiene", "Hasta 1.20 m en curvas"),
    (33, "Peralte máximo", "No tiene", "8 %"),
    (34, "Plazoletas de cruce", "3 plazoletas improvisadas", "No requiere (dos carriles)"),
    (35, "Talud en relleno", "1:1", "1.5:1"),
]
P1 = {"calzadas": 1, "sentidos": 2, "carriles": 1, "pavimento": "Flexible"}

# ================================================================== costos (04): hoja C, un solo tramo
# fila de la hoja C -> (activo, unidad física, dimensión, F cantidad, H dimensión, I precio alt. 1, I precio alt. 2)
METAS = [(10, "Derecho de vía", "Und", "m2", 1, 8520, 8.50, 8.50),
         (11, "Plataforma", "Und", "Km", 1, LONGITUD, 1045000, 1030000),
         (13, "Protección ribereña vial", "Und", "m", 1, 180, 1650, 1650),
         (14, "Talud / muro de contención", "Und", "m", 4, 30, 2450, 2450),
         (15, "Drenaje transversal (alcantarillas)", "Und", "m", 32, 7.5, 1320, 1320),
         (16, "Dispositivos de control de tránsito", "Und", "Km", 1, LONGITUD, 21500, 21500)]
GG = {1: 1612452, 2: 1591152}
UTILIDAD = {1: 1289962, 2: 1272922}
OTROS = {1: {"Supervisión": 967471, "Expediente técnico": 403113, "Gestión del proyecto": 161245, "Liquidación": 48374},
         2: {"Supervisión": 954691, "Expediente técnico": 397788, "Gestión del proyecto": 159115, "Liquidación": 47735}}
MANT = {1: {"sin": 6200, "rutinario": 5480, "periodico": 38500}, 2: {"sin": 6200, "rutinario": 5900, "periodico": 52000}}
MANT_RUTINARIO_ALT1_DICE = 4850  # FE DE ERRATAS: el documento 04 dice 4 850; vale 5 480
VALOR_RESIDUAL = 0.10


def costos(alt):
    filas = [(f, act, um, dim, F, H, pu, round(F * H * pu, 2))
             for f, act, um, dim, F, H, p1, p2 in METAS for pu in [p1 if alt == 1 else p2]]
    directo = round(sum(x[-1] for x in filas), 2)
    igv = round((directo + GG[alt] + UTILIDAD[alt]) * 0.18, 2)
    indirecto = round(GG[alt] + UTILIDAD[alt] + igv, 2)
    otros = sum(OTROS[alt].values())
    total = round(directo + indirecto + otros, 2)
    return {"filas": filas, "directo": directo, "igv": igv, "indirecto": indirecto, "otros": otros, "total": total,
            "concurrente": round(total * 0.02, 2) if total > 5_000_000 else 0}


ALT = {1: costos(1), 2: costos(2)}

# 15.2 / 15.3: trimestral, 4 trimestres (12 meses de obra)
PERIODICIDAD = "TRIMESTRAL"
AVANCE = [0.15, 0.30, 0.35, 0.20]
CRONOGRAMA = [p * ALT[1]["total"] for p in AVANCE]
METODOLOGIA = "Costo/Eficiencia"
# Línea de corte (hoja D2): sierra, IMDA 101-200; TSB para la alternativa 1 y slurry seal para la 2.
LINEA_ALT1 = 1627295.9850624718
LINEA_ALT2 = 1319321.1869958225

# Resultados de la evaluación (hoja D1, 15.4), calculados llenando la ficha en blanco con lo esperado y recalculándola
# con Collabora (los documentos los citan redondeados, como los escribe el formulador).
EVAL = {1: {"vacs": 17941615.3064782, "cae": 2673829.75552407, "vacs_km": 1263494.03566748},
        2: {"vacs": 18010937.3823977, "cae": 2684160.78905376, "vacs_km": 1268375.87199984}}

# ================================================================== sostenibilidad (07 escaneado)
OPERADOR = "Instituto Vial Provincial de Cajamarca (IVP Cajamarca)"
UEI_RESPONSABLE_OYM = "NO"
COMPROMISOS = [("Acta de Compromiso de Operación y Mantenimiento N° 014-2026-IVP-C", "Instituto Vial Provincial de Cajamarca",
                "Asumir el mantenimiento rutinario anual y el periódico cada 3 años desde la recepción de la obra"),
               ("Convenio de Cooperación Interinstitucional N° 021-2026-MPC", "Municipalidades distritales de Namora y Matara",
                "Aportar maquinaria y conformar microempresas de mantenimiento vial rutinario")]
ACUERDO = "Acuerdo de Concejo N° 058-2026-MPC"
FUENTE_FINANCIAMIENTO = "RECURSOS DETERMINADOS"
MODALIDAD = "ADMINISTRACIÓN INDIRECTA - POR CONTRATA"
AFECTADA_DESASTRE = "SÍ"

# 18.3 (foto 06): peligro -> (ocurrencia, nivel, probabilidad, medida); fila de la ficha
PELIGROS = {"Sismos": (309, "SI", "Medio", "Medio", "Muros y alcantarillas diseñados con la norma sismorresistente E.030"),
            "Heladas": (311, "SI", "Medio", "Alta", "Emulsión asfáltica modificada con polímeros, resistente a bajas temperaturas"),
            "Granizadas": (315, "NO", "", "", ""),
            "Lluvias intensas": (316, "SI", "Alto", "Alta", "Cunetas revestidas y alcantarillas dimensionadas para un periodo de retorno de 25 años"),
            "Flujos de lodo (Huaicos)": (318, "SI", "Alto", "Medio", "Protección ribereña de 180 m y alcantarilla tipo marco en la quebrada del km 9+100"),
            "Deslizamientos": (319, "SI", "Medio", "Medio", "Muros de contención y perfilado de taludes entre el km 6+200 y el 6+450"),
            "Inundaciones": (320, "NO", "", "", "")}

CLASIFICACION_AMBIENTAL = "NO"
IMPACTOS = [  # (fila, impacto, medida, verificación, frecuencia, costo)
    (343, "Emisión de material particulado por el movimiento de tierras", "Riego periódico de la plataforma con camión cisterna",
     "Registro diario de riego con fotos", "Diaria", 48000),
    (344, "Ruido de la maquinaria pesada", "Mantenimiento de los equipos y trabajo solo en horario diurno",
     "Informe mensual de monitoreo de ruido", "Mensual", 12000),
    (345, "Pérdida de cobertura vegetal en canteras y depósitos de material excedente", "Revegetación de canteras y depósitos con especies nativas",
     "Acta de cierre de canteras y depósitos", "Al cierre de la obra", 36000),
    (346, "Aumento de la velocidad y del riesgo de atropellos en los centros poblados", "Reductores de velocidad y señalización en zonas pobladas",
     "Informe de inspección del IVP", "Semestral", 8000),
    (347, "Residuos del mantenimiento de la vía", "Traslado de los residuos al relleno sanitario autorizado de Cajamarca",
     "Constancia de disposición final", "Anual", 3500)]
COMPETENCIA = "SI"
RESULTADO = "VIABLE"

# ================================================================== utilidades


def miles(n, dec=0):
    return f"{n:,.{dec}f}".replace(",", " ")


def _importar():
    global openpyxl, Font, PatternFill, Alignment, Document, Cm, Pt, Image, ImageDraw, ImageFilter, ImageFont, Presentation
    global PCm, PPt, colors, A4, ParagraphStyle, cm, ImageReader, canvas, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, estilos
    import openpyxl
    from docx import Document
    from docx.shared import Cm, Pt
    from openpyxl.styles import Alignment, Font, PatternFill
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    from pptx import Presentation
    from pptx.util import Cm as PCm, Pt as PPt
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    estilos = getSampleStyleSheet()
    # Fuente con «–», «°» y tildes para el PDF con texto.
    for ruta in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(ruta):
            pdfmetrics.registerFont(TTFont("Cuerpo", ruta))
            pdfmetrics.registerFont(TTFont("Cuerpo-B", ruta.replace("arial.ttf", "arialbd.ttf").replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf")))
            for s in estilos.byName.values():
                s.fontName = "Cuerpo-B" if "Heading" in s.name or s.name == "Title" else "Cuerpo"
            break


def P(t, s="BodyText"):
    return Paragraph(t.replace("&", "&amp;"), estilos[s])


def tabla(filas, anchos=None, fuente=8):
    celda = ParagraphStyle("celda", parent=estilos["BodyText"], fontSize=fuente, leading=fuente + 1.6)
    filas = [[Paragraph(str(v).replace("&", "&amp;"), celda) if isinstance(v, str) and len(v) > 14 else v for v in f] for f in filas]
    t = Table(filas, colWidths=[a * cm for a in anchos] if anchos else None, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), fuente),
                           ("FONTNAME", (0, 0), (-1, -1), estilos["BodyText"].fontName), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe8f1"))]))
    return t


def pdf(nombre, elementos):
    def pie(c, d):
        c.saveState()
        c.setFont(estilos["BodyText"].fontName, 7)
        c.setFillColor(colors.red)
        c.drawString(1.5 * cm, 1 * cm, AVISO)
        c.setFillColor(colors.black)
        c.drawRightString(19.5 * cm, 1 * cm, f"Página {d.page}")
        c.restoreState()
    SimpleDocTemplate(str(SALIDA / nombre), pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.5 * cm,
                      bottomMargin=1.6 * cm).build(elementos, onFirstPage=pie, onLaterPages=pie)


def fuente(tam, negrita=False):
    for n in (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if negrita else ["arial.ttf", "DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default(size=tam)


def imagen_tabla(filas, anchos, titulo, escala=2, notas=()):
    alto_f = 26 * escala
    W = sum(anchos) * escala + 20 * escala
    H = (len(filas) + 3 + len(notas)) * alto_f + 20 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(12 * escala), fuente(13 * escala, True)
    d.text((10 * escala, 6 * escala), titulo, fill="black", font=fb)
    y = 10 * escala + alto_f
    for i, fila in enumerate(filas):
        x = 10 * escala
        for w, c in zip(anchos, fila):
            d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala, fill=(223, 232, 241) if i == 0 else None)
            d.text((x + 4 * escala, y + 6 * escala), str(c), fill="black", font=fb if i == 0 else f)
            x += w * escala
        y += alto_f
    for n in notas:
        d.text((10 * escala, y + 6 * escala), n, fill="black", font=f)
        y += alto_f
    d.text((10 * escala, y + 8 * escala), AVISO, fill=(200, 30, 30), font=fuente(10 * escala))
    return im


def filas_presupuesto(alt):
    c = ALT[alt]
    filas = [["Tramo 1 (km 0+000 – 14+200)", "Unidad física", "Cantidad", "Dimensión física", "Cantidad", "Precio unitario (S/ por UM)", "Costo directo (S/)"]]
    for _f, act, um, dim, F, H, pu, tot in c["filas"]:
        filas.append([act, um, miles(F), dim, f"{H:,.2f}".replace(",", " ").replace(".00", ""), f"{pu:,.2f}".replace(",", " "), miles(tot, 2)])
    filas.append(["Subtotal costo directo (A)", "", "", "", "", "", miles(c["directo"], 2)])
    return filas


def x(b):
    return "X" if b else ""


# ================================================================== 01 resumen ejecutivo (PDF con texto)

def doc01():
    c1, c2 = ALT[1], ALT[2]
    e = [P("MUNICIPALIDAD PROVINCIAL DE CAJAMARCA – SUBGERENCIA DE ESTUDIOS DE PREINVERSIÓN", "Title"),
         P("RESUMEN EJECUTIVO – FICHA TÉCNICA ESTÁNDAR DE CARRETERAS INTERURBANAS (R.M. N° 936-2023-MTC/01)", "Heading2"),
         P(f"<b>Proyecto:</b> {PROYECTO}."),
         P("1. Aspectos generales", "Heading3"),
         tabla([["Dato", "Valor"],
                ["Naturaleza de la intervención", "Mejoramiento"],
                ["¿Pertenece a un programa de inversión?", "No"],
                ["Red vial / grupo funcional", "Red vial vecinal – grupo funcional 066 Vías vecinales (función 015 Transporte, división 033 Transporte terrestre)"],
                ["Servicio con brecha", "Servicio de transitabilidad vial interurbano"],
                ["Contribución al cierre de brecha", f"{LONGITUD} km de red vial vecinal en condiciones adecuadas"]], [6.5, 11.3]),
         P("2. Institucionalidad", "Heading3"),
         tabla([["Órgano", "Entidad", "Unidad orgánica", "Responsable"],
                ["OPMI", ENTIDAD, OPMI_NOMBRE, OPMI_RESPONSABLE],
                ["Unidad Formuladora (UF)", ENTIDAD, UF_NOMBRE, UF_RESPONSABLE],
                ["Unidad Ejecutora de Inversiones (UEI)", ENTIDAD, UEI_NOMBRE, ""],
                ["Unidad Ejecutora Presupuestal (UEP)", ENTIDAD, UEP_NOMBRE, ""]], [4.2, 4.2, 5.4, 4]),
         P("3. Ubicación y unidad productora", "Heading3"),
         tabla([["Punto", "Departamento", "Provincia", "Distrito", "Región", "Coordenadas (WGS84)", "Centro poblado", "Ubigeo"],
                ["Origen", "Cajamarca", "Cajamarca", "Namora", "Sierra", f"Lat. {ORIGEN['lat']}, Long. {ORIGEN['lon']}", ORIGEN["cp"], f"{ORIGEN['ubigeo']} (distrito)"],
                ["Destino", "Cajamarca", "Cajamarca", "Matara", "Sierra", f"Lat. {DESTINO['lat']}, Long. {DESTINO['lon']}", DESTINO["cp"], f"{DESTINO['ubigeo']} (distrito)"]],
               [1.5, 2.2, 2, 1.8, 1.5, 3.6, 2.2, 2.8], fuente=7.5),
         P(f"Unidad productora: {VIA} (código de ruta en el RENAC: {CODIGO_RUTA}), longitud {LONGITUD:.2f} km, de la progresiva "
           f"{PROG_INI} (plaza de Namora) a la {PROG_FIN} (plaza de Matara)."),
         P("4. Población beneficiaria", "Heading3"),
         P(f"La población beneficiaria directa es de {miles(POB_RESUMEN)} habitantes de los 14 centros poblados del área de "
           "influencia (proyección del INEI al año 2026 sobre el Censo 2017)."),
         P("5. Problema central, causas y efectos", "Heading3"),
         P("Problema central: inadecuadas condiciones de transitabilidad vial del camino vecinal Namora – Matara. Causas indirectas "
           "identificadas: inadecuadas condiciones del pavimento, inadecuadas obras de arte y drenaje, limitadas actividades de "
           "conservación vial, inadecuada geometría vial e inadecuada señalización (no hay puentes en el tramo). El detalle de los "
           "efectos está en la presentación del diagnóstico (05)."),
         P("6. Objetivo e indicadores", "Heading3"),
         tabla([["Indicador", "Unidad", "Sin proyecto", "Con proyecto", "Fuente"],
                ["IMD actual / IMDA con proyecto al año 0", "Veh/día", IMD_TOTAL, IMDA_CP0, "Estudio de tráfico (02)"],
                ["Costo de operación vehicular acumulado anual", "S/", miles(COV_SIN), miles(COV_CON), "Estudio de tráfico y evaluación económica"]],
               [6, 2, 2.6, 2.6, 4.6]),
         P("Medios fundamentales: mejoramiento del pavimento; adecuación y dotación de obras de arte y drenaje; adecuación y dotación de la señalización."),
         P("7. Alternativas de solución", "Heading3"),
         P(f"<b>Alternativa 1:</b> {ALT1}."), P(f"<b>Alternativa 2:</b> {ALT2}."),
         P("8. Horizonte y demanda", "Heading3"),
         P(f"Horizonte de evaluación: {HORIZONTE} años. Se analiza un solo tramo (la demanda es homogénea). IMD actual: {IMD_TOTAL} "
           f"veh/día; IMDA con proyecto al año 0 (tráfico normal + {TRAFICO_GENERADO} % de tráfico generado, sin tráfico desviado): "
           f"{IMDA_CP0} veh/día."),
         P("9. Costos de inversión a precios de mercado (S/)", "Heading3"),
         tabla([["Concepto", "Alternativa 1", "Alternativa 2"],
                ["Costo directo (A)", miles(c1["directo"], 2), miles(c2["directo"], 2)],
                ["Gastos generales, utilidad e IGV (B)", miles(c1["indirecto"], 2), miles(c2["indirecto"], 2)],
                ["Supervisión, expediente técnico, gestión y liquidación (C)", miles(c1["otros"], 2), miles(c2["otros"], 2)],
                ["Costo total de inversión (A + B + C)", miles(c1["total"], 2), miles(c2["total"], 2)],
                ["Control concurrente (2 %, Ley 31358; se presupuesta aparte)", miles(c1["concurrente"], 2), miles(c2["concurrente"], 2)]],
               [9.8, 4, 4]),
         P("10. Evaluación social", "Heading3"),
         P(f"Como el IMDA con proyecto al año 0 ({IMDA_CP0} veh/día) no supera 200 veh/día, la metodología es costo-eficiencia "
           f"(hoja D1), con tasa social de descuento de 8 % y valor residual de {VALOR_RESIDUAL:.0%}".replace("%", " %") +
           " (vía estabilizada). Líneas de corte de la hoja D2 para la sierra con IMDA de 101 a 200 veh/día: "
           f"S/ {miles(LINEA_ALT1)} por km para estabilizado + TSB y S/ {miles(LINEA_ALT2)} por km para estabilizado + slurry seal."),
         tabla([["Indicador a precios sociales", "Alternativa 1", "Alternativa 2"],
                ["Valor actual de los costos sociales, VACS (S/)", miles(EVAL[1]["vacs"]), miles(EVAL[2]["vacs"])],
                ["Costo anual equivalente, CAE (S/)", miles(EVAL[1]["cae"]), miles(EVAL[2]["cae"])],
                ["VACS por km (S/)", miles(EVAL[1]["vacs_km"]), miles(EVAL[2]["vacs_km"])],
                ["Línea de corte (S/ por km)", miles(LINEA_ALT1), miles(LINEA_ALT2)],
                ["¿Cumple la línea de corte?", "Sí", "Sí"]], [9.8, 4, 4]),
         P("Se selecciona la alternativa 1, de menor VACS por km."),
         P("11. Gestión y conclusión", "Heading3"),
         P("Modalidad de ejecución: administración indirecta por contrata (licitación pública de obra). La Unidad Formuladora "
           "declara que el proyecto es competencia de su nivel de gobierno (vía vecinal, gobierno local). Resultado de la "
           "formulación y evaluación: el proyecto es VIABLE."),
         P(f"Cajamarca, 27 de noviembre de 2026. {UF_RESPONSABLE}, responsable de la Unidad Formuladora.")]
    pdf("01_Resumen_Ejecutivo_FTE_Camino_Vecinal_Namora_Matara.pdf", e)


# ================================================================== 02 estudio de tráfico (XLSX)

def doc02():
    wb = openpyxl.Workbook()
    negrita, relleno = Font(bold=True), PatternFill("solid", fgColor="DFE8F1")

    def hoja(ws, titulo, filas, anchos, desde=4):
        ws["A1"] = titulo
        ws["A1"].font = Font(bold=True, size=12)
        ws["A2"] = AVISO
        ws["A2"].font = Font(color="C00000", size=8)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                c = ws.cell(row=desde + i, column=1 + j, value=v)
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if i == 0:
                    c.font, c.fill = negrita, relleno
        for j, a in enumerate(anchos):
            ws.column_dimensions[openpyxl.utils.get_column_letter(1 + j)].width = a

    ws = wb.active
    ws.title = "Estación"
    hoja(ws, "Estudio de tráfico – camino vecinal CA-1158 Namora – Matara",
         [["Dato", "Valor"], ["Estación de conteo", ESTACION], ["Departamento", "Cajamarca"], ["Provincia", "Cajamarca"],
          ["Distrito", "Namora"], ["Periodo del conteo", f"7 días, 24 horas, {FECHAS_CONTEO}"], ["Mes del conteo", MES_CONTEO],
          ["Año del conteo", ANIO_CONTEO], ["Peaje de referencia para los factores de corrección", PEAJE],
          ["Factor de corrección estacional – vehículos ligeros", FCE_LIGEROS],
          ["Factor de corrección estacional – vehículos pesados", FCE_PESADOS],
          ["¿Existe vía alterna?", "NO (el único acceso entre Namora y Matara es este camino)"],
          ["Tráfico generado (% del tráfico normal)", f"{TRAFICO_GENERADO} %"],
          ["Tráfico desviado", "No hay: no existe vía alterna"]], [52, 60])

    ws = wb.create_sheet("Resumen diario")
    filas = [["Tipo de vehículo"] + DIAS + ["Total semana"]]
    for t in TIPOS:
        c = list(CONTEO.get(t, [0] * 7))
        if t == "Camión 2E":
            c[3] = CONTEO_JUEVES_C2E_DICE  # el error de digitación que corrige la fe de erratas (08)
        filas.append([t] + c + [sum(c)])
    filas.append(["TOTAL"] + [sum(f[1 + k] for f in filas[1:]) for k in range(7)] + [sum(f[8] for f in filas[1:])])
    hoja(ws, f"Resumen del conteo vehicular por día y tipo de vehículo, ambos sentidos – estación {ESTACION}", filas, [30] + [11] * 8)

    ws = wb.create_sheet("Lunes por sentido")
    sube = {"Automovil": 3, "Station Wagon": 7, "Camioneta (Pickup/Panel)": 12, "C.Rural (Combi)": 9, "Micro": 1, "Bus 2E": 1, "Camión 2E": 7, "Camión 3E": 3}
    hoja(ws, "Conteo del lunes 14/09/2026 por sentido (muestra del formato de campo; el resumen diario ya suma los dos sentidos)",
         [["Tipo de vehículo", "Namora → Matara", "Matara → Namora", "Total del día"]] +
         [[t, sube[t], CONTEO[t][0] - sube[t], CONTEO[t][0]] for t in CONTEO], [30, 18, 18, 14])
    wb.save(SALIDA / "02_Estudio_de_Trafico_Conteo_7_dias.xlsx")


# ================================================================== 03 oficio de la municipalidad (PDF con texto)

def doc03():
    e = [P("MUNICIPALIDAD DISTRITAL DE NAMORA", "Title"),
         P("OFICIO N° 0187-2026-MDN/A", "Heading2"),
         P("Namora, 2 de octubre de 2026"),
         P(f"Señor {UF_RESPONSABLE}, responsable de la Unidad Formuladora de la {ENTIDAD}."),
         P("Asunto: área de influencia del camino vecinal Namora – Matara."),
         P("En atención a su solicitud y en coordinación con la Municipalidad Distrital de Matara, alcanzamos la información del "
           "área de influencia del camino vecinal CA-1158, que une las capitales de los distritos de Namora (ubigeo 060111) y "
           "Matara (ubigeo 060110), provincia y departamento de Cajamarca, en la región sierra (entre 2 750 y 2 830 msnm)."),
         P("1. Centros poblados del área de influencia", "Heading3"),
         tabla([["N°", "Centro poblado", "Distrito", "Habitantes (padrón municipal 2026)"]] +
               [[i + 1, n, d, miles(round(h * POB_OFICIO / POB_RESUMEN))] for i, (n, d, h) in enumerate(CENTROS_POBLADOS[:-1])] +
               [[len(CENTROS_POBLADOS), CENTROS_POBLADOS[-1][0], CENTROS_POBLADOS[-1][1],
                 miles(POB_OFICIO - sum(round(h * POB_OFICIO / POB_RESUMEN) for _n, _d, h in CENTROS_POBLADOS[:-1]))],
                ["", "Total", "", miles(POB_OFICIO)]], [1.2, 6, 4, 6.6]),
         P(f"Según los padrones de las dos municipalidades, la población beneficiaria directa del camino es de {miles(POB_OFICIO)} habitantes."),
         P("2. Actividad económica y servicios", "Heading3"),
         P("La población se dedica a la ganadería lechera (acopio diario de leche para la planta de Cajamarca) y al cultivo de "
           "papa, maíz y arveja. Los alumnos de secundaria de Matara estudian en Namora y los casos de salud que no atiende el "
           "puesto de salud de Matara se trasladan al centro de salud de Namora o al hospital regional de Cajamarca."),
         P("3. Situación del camino", "Heading3"),
         P("En temporada de lluvias (diciembre a marzo) el camino queda intransitable para camiones por tramos y en marzo de 2023 "
           "un huaico en la quebrada del km 9+100 lo cortó durante 11 días. Las municipalidades no tienen registro de accidentes "
           "de tránsito en este camino."),
         P("4. Compromisos", "Heading3"),
         P("Ambas municipalidades gestionarán las actas de libre disponibilidad del terreno con los propietarios de las franjas "
           "de ensanche y suscribirán el convenio de mantenimiento con la municipalidad provincial."),
         P("Atentamente, Prof. Segundo Abanto Cueva, alcalde de la Municipalidad Distrital de Namora.")]
    pdf("03_Oficio_Municipalidad_Namora_Area_de_Influencia.pdf", e)


# ================================================================== 04 planteamiento técnico y costos (DOCX)

def doc04():
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(1.8)

    def tabla_doc(filas, tam=8):
        t = d.add_table(rows=len(filas), cols=len(filas[0]))
        t.style = "Table Grid"
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                celda = t.cell(i, j)
                celda.text = str(v)
                for p in celda.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(tam)
                        r.font.bold = i == 0
        d.add_paragraph()

    d.add_heading("Planteamiento técnico, presupuesto y cronograma – camino vecinal Namora – Matara", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_paragraph(f"Proyecto: {PROYECTO}.")

    d.add_heading("1. Situación actual y características de la vía", 1)
    d.add_paragraph(f"Estado actual (visita de campo de setiembre de 2026): {ESTADO_ACTUAL}. Velocidad de diseño con proyecto: {VELOCIDAD_DISENO}.")
    filas = [["Característica", "Situación sin proyecto", "Situación con proyecto"]]
    for _f, rot, sin, con in CARACTERISTICAS:
        filas.append([rot, CALZADA_SIN_DOC if sin is None else sin, con])
    tabla_doc(filas)
    d.add_paragraph(f"Ejes equivalentes: {P1['calzadas']} calzada, {P1['sentidos']} sentidos de circulación, {P1['carriles']} carril por "
                    f"sentido; el diseño de la solución básica se trata como pavimento {P1['pavimento'].lower()}.")

    d.add_heading("2. Análisis técnico de las alternativas", 1)
    d.add_paragraph(ANALISIS_TECNICO)
    d.add_paragraph(f"Normas técnicas aplicadas: {NORMAS}.")

    for alt, desc in ((1, "estabilizado + tratamiento superficial bicapa (TSB)"), (2, "estabilizado + slurry seal")):
        c = ALT[alt]
        d.add_heading(f"{2 + alt}. Presupuesto de la alternativa {alt}: {desc} (precios de mercado, S/)", 1)
        d.add_paragraph(f"Un solo tramo de {LONGITUD:.2f} km. Los precios unitarios son de costo directo (sin gastos generales, "
                        "utilidad ni IGV). El costo de cada fila es cantidad × dimensión × precio unitario.")
        tabla_doc(filas_presupuesto(alt), tam=7.5)
        tabla_doc([["Concepto", "Monto (S/)"],
                   ["Costo directo (A)", miles(c["directo"], 2)], ["Gastos generales", miles(GG[alt], 2)], ["Utilidad", miles(UTILIDAD[alt], 2)],
                   ["IGV (18 %)", miles(c["igv"], 2)], ["Subtotal costos indirectos (B)", miles(c["indirecto"], 2)]] +
                  [[k, miles(v, 2)] for k, v in OTROS[alt].items()] +
                  [["Subtotal otros costos (C)", miles(c["otros"], 2)], [f"COSTO TOTAL DE INVERSIÓN ALTERNATIVA {alt} (A + B + C)", miles(c["total"], 2)],
                   ["Control concurrente (2 %, aparte)", miles(c["concurrente"], 2)]], tam=7.5)

    d.add_heading("5. Costos de mantenimiento referenciales (precios de mercado, S/ por km)", 1)
    m1 = dict(MANT[1], rutinario=MANT_RUTINARIO_ALT1_DICE)
    tabla_doc([["Descripción", "Política", "Alternativa 1 (S/ por km)", "Alternativa 2 (S/ por km)"],
               ["Mantenimiento periódico sin proyecto (conservación del afirmado)", "cada año", miles(m1["sin"]), miles(MANT[2]["sin"])],
               ["Mantenimiento rutinario con proyecto", "cada año", miles(m1["rutinario"]), miles(MANT[2]["rutinario"])],
               ["Mantenimiento periódico con proyecto", "cada 3 años", miles(m1["periodico"]), miles(MANT[2]["periodico"])]])
    d.add_paragraph(f"Valor residual en la evaluación: {VALOR_RESIDUAL:.0%}".replace("%", " %") + " de la inversión en las dos alternativas (vías estabilizadas, Tabla 8 del instructivo).")

    d.add_heading("6. Cronograma de la alternativa seleccionada (alternativa 1)", 1)
    d.add_paragraph("Plazo de ejecución de obra: 12 meses. Periodicidad de los cronogramas financiero y físico: trimestral.")
    tabla_doc([["Cronograma", "Trimestre 1", "Trimestre 2", "Trimestre 3", "Trimestre 4", "Total"],
               ["Avance físico del tramo 01 – carretera (% de la meta de 14.2 km)"] + [f"{p:.0%}".replace("%", " %") for p in AVANCE] + ["100 %"],
               ["Ejecución financiera (S/, costo total de inversión)"] + [miles(v, 2) for v in CRONOGRAMA] + [miles(ALT[1]["total"], 2)]])

    d.add_heading("7. Requerimientos y gestión ambiental", 1)
    d.add_paragraph("Documentos a gestionar en la fase de ejecución: acta de libre disponibilidad del terreno (acuerdo institucional con "
                    "las municipalidades distritales y los propietarios), el estudio ambiental que corresponda (Ficha Técnica Socio "
                    "Ambiental) y el Certificado de Inexistencia de Restos Arqueológicos (CIRA). No se requiere PACRI (no hay "
                    "reasentamiento) ni estudio de interferencias de servicios.")
    d.add_paragraph("Clasificación ambiental: el proyecto todavía NO cuenta con clasificación ambiental; se tramitará en la fase de ejecución.")
    tabla_doc([["Etapa", "Impacto negativo", "Medida de prevención, control o mitigación", "Medio de verificación", "Frecuencia", "Costo (S/)"]] +
              [["Ejecución" if f < 346 else "Funcionamiento", i, m, v, fr, miles(c)] for f, i, m, v, fr, c in IMPACTOS], tam=7)
    d.add_paragraph("Los costos de mitigación de la etapa de ejecución están incluidos en el costo directo.")
    d.save(SALIDA / "04_Planteamiento_Tecnico_Presupuesto_Cronograma.docx")


# ================================================================== 05 diagnóstico e involucrados (PPTX)

def doc05():
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.87), PCm(19.05)

    def diapositiva(titulo):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        tb = s.shapes.add_textbox(PCm(1), PCm(0.5), PCm(31.8), PCm(1.6)).text_frame
        tb.text = titulo
        tb.paragraphs[0].runs[0].font.size, tb.paragraphs[0].runs[0].font.bold = PPt(24), True
        pie = s.shapes.add_textbox(PCm(1), PCm(18), PCm(31.8), PCm(0.8)).text_frame
        pie.text = AVISO
        pie.paragraphs[0].runs[0].font.size = PPt(9)
        return s

    def texto(s, t, top, tam=15, alto=2.5):
        tf = s.shapes.add_textbox(PCm(1), PCm(top), PCm(31.8), PCm(alto)).text_frame
        tf.word_wrap = True
        tf.text = t
        for p in tf.paragraphs:
            for r in p.runs:
                r.font.size = PPt(tam)

    def tabla_ppt(s, filas, top, anchos, tam=11, alto=0.9):
        g = s.shapes.add_table(len(filas), len(filas[0]), PCm(1), PCm(top), PCm(sum(anchos)), PCm(alto * len(filas))).table
        for j, a in enumerate(anchos):
            g.columns[j].width = PCm(a)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                celda = g.cell(i, j)
                celda.text = str(v)
                for p in celda.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size, r.font.bold = PPt(tam), i == 0

    s = diapositiva("Diagnóstico del camino vecinal Namora – Matara")
    texto(s, "Taller de diagnóstico con autoridades y usuarios, Namora, 8 de octubre de 2026.", 3, 18)

    s = diapositiva("1. Estado actual de la vía (visita de campo, setiembre de 2026)")
    texto(s, f"Estado actual: {ESTADO_ACTUAL}.", 2.4, 15, 2)
    tabla_ppt(s, [["Característica medida en campo", "Situación actual"],
                  ["Ancho de calzada promedio", f"{CALZADA_SIN_PPT} m (promedio de 29 secciones medidas con wincha)"],
                  ["Superficie de rodadura", "Afirmado, 10 a 15 cm, con baches"], ["Carriles", "1 (con plazoletas improvisadas)"],
                  ["Velocidad de operación", "20 km/h"]], 5, [12, 19.8], 13, 1.1)

    s = diapositiva("2. Problema central, causas y efectos")
    tabla_ppt(s, [["Causa directa", "Causa indirecta", "¿Se presenta?"],
                  ["Deficiente infraestructura vial", "Inadecuadas condiciones del pavimento", "Sí"],
                  ["Deficiente infraestructura vial", "Inadecuadas condiciones del puente", "No (no hay puentes)"],
                  ["Deficiente infraestructura vial", "Inadecuadas obras de arte y drenaje", "Sí"],
                  ["Deficiente infraestructura vial", "Limitadas actividades de conservación vial", "Sí"],
                  ["Deficiente seguridad vial", "Inadecuada geometría vial", "Sí (radios de 12 m y pendientes de 14 %)"],
                  ["Deficiente seguridad vial", "Inadecuada señalización", "Sí (no existe)"]], 2.4, [9, 13, 9.8], 12, 0.95)
    tabla_ppt(s, [["Efecto directo", "Efecto indirecto", "¿Se presenta?"],
                  ["Dificultad en la articulación de mercados", "Bajos ingresos y pérdidas económicas de la población", "Sí"],
                  ["Dificultad en la articulación de mercados", "Deficiente acceso de servicios básicos", "Sí"],
                  ["Limitada circulación vehicular", "Aumento de los costos asociados al transporte", "Sí"],
                  ["Limitada circulación vehicular", "Incremento de los tiempos de viaje", "Sí"],
                  ["Limitada circulación vehicular", "Incremento de los accidentes de tránsito", "No (sin registros)"]], 10, [9, 13, 9.8], 12, 0.95)

    s = diapositiva("3. Matriz de involucrados")
    tabla_ppt(s, [["Involucrado", "Ámbito", "Entidad a la que pertenece", "Posición", "Intereses", "Contribución"]] + [list(i) for i in INVOLUCRADOS],
              2.4, [6, 2.2, 5, 2.8, 7.8, 8], 10, 1.6)

    s = diapositiva("4. Gestión del riesgo")
    texto(s, "¿El área del proyecto ha sido afectada por algún desastre? SÍ: en marzo de 2023 un huaico en la quebrada del km 9+100 "
             "cortó el camino durante 11 días; cada temporada de lluvias se producen derrumbes menores entre el km 6+200 y el 6+450. "
             "El cuadro de peligros del taller está en la foto 06.", 2.4, 15, 3.5)
    prs.save(SALIDA / "05_Diagnostico_e_Involucrados.pptx")


# ================================================================== 06 foto del cuadro de peligros (JPG)

def doc06():
    filas = [["Peligro", "Ocurrencia", "Nivel", "Probabilidad", "Medida de reducción del riesgo (cambio climático)"]]
    for p, (_f, o, n, pr, m) in PELIGROS.items():
        filas.append([p, o, n or "—", pr or "—", m or "—"])
    im = imagen_tabla(filas, [190, 100, 80, 110, 620], "Cuadro 18.3 Peligros en el área del camino vecinal Namora – Matara (taller del 08/10/2026)",
                      notas=["Los demás peligros de la lista del formato no se evaluaron en el taller."])
    im = im.rotate(-1.2, expand=True, fillcolor=(205, 200, 190)).filter(ImageFilter.GaussianBlur(0.8))
    fondo = Image.new("RGB", (im.width + 140, im.height + 180), (188, 180, 166))
    fondo.paste(im, (70, 90))
    fondo.save(SALIDA / "06_Foto_cuadro_peligros.jpg", quality=74)


# ================================================================== 07 acuerdo de concejo y actas (PDF escaneado)

def pagina_escaneada(lineas):
    W, H = 1240, 1754
    im = Image.new("RGB", (W, H), (250, 248, 242))
    d = ImageDraw.Draw(im)
    f, fb = fuente(22), fuente(24, True)
    y = 80
    for linea in lineas:
        d.text((80, y), linea, fill=(20, 20, 20), font=fb if linea.isupper() else f)
        y += 37
    d.text((80, H - 60), AVISO, fill=(200, 30, 30), font=fuente(17))
    return im.rotate(-0.9, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))


def doc07():
    (d1, e1, c1), (d2, e2, c2) = COMPROMISOS
    p1 = ["MUNICIPALIDAD PROVINCIAL DE CAJAMARCA", ACUERDO.upper(), "Cajamarca, 20 de noviembre de 2026", "",
          "El Concejo Provincial, en sesión ordinaria del 19 de noviembre de 2026, por mayoría, ACORDÓ:", "",
          "Artículo 1.- Priorizar el proyecto de mejoramiento del camino vecinal CA-1158,",
          "tramo Namora – Matara, en la programación multianual de inversiones 2027-2029.", "",
          "Artículo 2.- Financiar la inversión con la fuente RECURSOS DETERMINADOS",
          "(canon y sobrecanon minero, y FONCOMUN), en los años fiscales 2027 y 2028.", "",
          "Artículo 3.- Ejecutar la obra por administración indirecta (por contrata).", "",
          "Regístrese, comuníquese y cúmplase.", "", "(firma y sello) Alcalde provincial de Cajamarca"]
    p2 = [d1.upper(), "Cajamarca, 24 de noviembre de 2026", "",
          "Los que suscriben DEJAN CONSTANCIA de que:", "",
          f"1. La operación y el mantenimiento del camino estarán a cargo del {OPERADOR},",
          "   organismo de la Municipalidad Provincial de Cajamarca, y no de la Unidad Ejecutora",
          "   de Inversiones (Gerencia de Desarrollo Territorial e Infraestructura).", "",
          f"2. Compromiso: {c1[0].lower() + c1[1:]}.", "",
          "3. El IVP programará S/ 77 800 anuales para el mantenimiento rutinario y", "   S/ 546 700 cada tres años para el periódico.", "",
          d2.upper(), f"Suscrito el 25 de noviembre de 2026 con las {e2.lower()}.", "",
          f"Compromiso de las municipalidades distritales: {c2[0].lower() + c2[1:]}.", "",
          "(firmas y sellos) Gerente del IVP Cajamarca – Alcaldes de Namora y Matara"]
    c = canvas.Canvas(str(SALIDA / "07_Acuerdo_Concejo_y_Actas_OyM_ESCANEADO.pdf"), pagesize=A4)
    for lineas in (p1, p2):
        c.drawImage(ImageReader(pagina_escaneada(lineas)), 0, 0, width=A4[0], height=A4[1])
        c.showPage()
    c.save()


# ================================================================== 08 fe de erratas (TXT)

def doc08():
    (SALIDA / "08_Correo_fe_de_erratas.txt").write_text(f"""De: {UF_RESPONSABLE} <preinversion@municajamarca.example>
Para: Equipo formulador
Fecha: 28 de noviembre de 2026
Asunto: FE DE ERRATAS - estudio de tráfico (02) y costos de mantenimiento (04)

{AVISO}

Estimados:

Al revisar los anexos se encontraron dos errores de digitación. Valen las correcciones siguientes:

1. Estudio de tráfico (archivo 02), hoja «Resumen diario», fila Camión 2E, columna Jueves.
   DICE:       {CONTEO_JUEVES_C2E_DICE} vehículos
   DEBE DECIR: {CONTEO['Camión 2E'][3]} vehículos
   (se invirtieron las cifras; el IMD de {IMD_TOTAL} veh/día del resumen ejecutivo ya usa el dato correcto)

2. Planteamiento técnico (archivo 04), sección 5, mantenimiento rutinario con proyecto de la ALTERNATIVA 1.
   DICE:       S/ {miles(MANT_RUTINARIO_ALT1_DICE)} por km
   DEBE DECIR: S/ {miles(MANT[1]['rutinario'])} por km
   (los demás costos de mantenimiento y los de la alternativa 2 no cambian)

Los demás datos de los documentos se mantienen.

Saludos,
{UF_RESPONSABLE}
Responsable de la Unidad Formuladora - {ENTIDAD}
""", encoding="utf-8")


# ================================================================== LEEME

def leeme():
    c1, c2 = ALT[1], ALT[2]
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: Camino vecinal Namora – Matara (Municipalidad Provincial de Cajamarca). Mejoramiento a nivel de solución básica
      de {LONGITUD} km en la sierra, un solo tramo, dos alternativas, IMDA con proyecto al año 0 de {IMDA_CP0} veh/día
      (costo-eficiencia).
Plantilla: FTE Carreteras Interurbanas (fte-mtc-carreteras). Sube los 8 archivos de esta carpeta (no este LEEME ni
           esperado.json) a una ficha nueva de ese formato.

Archivos:
  01 PDF con texto   Resumen ejecutivo: datos generales, institucionalidad, ubicación, vía, población, problema,
                     indicadores, alternativas, demanda, costos, evaluación social, modalidad y resultado.
  02 XLSX            Estudio de tráfico: estación, FCE, vía alterna, tráfico generado y conteo de 7 días por tipo.
  03 PDF con texto   Oficio de la Municipalidad Distrital de Namora: área de influencia y población.
  04 DOCX            Características sin y con proyecto (hoja B), análisis técnico, normas, presupuesto de las dos
                     alternativas, mantenimiento por km, cronogramas, documentos a gestionar e impactos ambientales.
  05 PPTX            Diagnóstico: estado de la vía, causas y efectos marcados, involucrados y desastres.
  06 JPG             Foto del cuadro de peligros (el dato SOLO está en la imagen).
  07 PDF ESCANEADO   Acuerdo de concejo (fuente de financiamiento, modalidad) y actas de O&M (operador, compromisos).
  08 TXT             Fe de erratas: conteo del jueves de camiones 2E (02) y mantenimiento rutinario de la alt. 1 (04).

Conflictos puestos a propósito (deben salir como conflicto, con las dos opciones):
  1. Población beneficiaria directa (6): {miles(POB_RESUMEN)} en el resumen 01 (INEI) vs {miles(POB_OFICIO)} en el oficio 03 (padrón).
  2. Ancho de calzada sin proyecto (hoja B, C27): {CALZADA_SIN_PPT} m en la presentación 05 (medido) vs {CALZADA_SIN_DOC} m en el documento 04.

Fe de erratas (vale la corrección, no es conflicto):
  - Conteo del jueves, Camión 2E (A2.Demanda F26): {CONTEO['Camión 2E'][3]} (el Excel 02 dice {CONTEO_JUEVES_C2E_DICE}).
  - Mantenimiento rutinario con proyecto de la alternativa 1 (C. Costos D69): S/ {miles(MANT[1]['rutinario'])} por km (el 04 dice {miles(MANT_RUTINARIO_ALT1_DICE)}).

Dato que no está en los documentos (la celda debe quedar vacía):
  - Responsable de la Unidad Ejecutora de Inversiones (H60).

Trampas:
  - Precio unitario DIRECTO por km de la plataforma (alt. 1: {miles(METAS[1][6])}; alt. 2: {miles(METAS[1][7])}), no el costo de la fila ni
    el costo con indirectos. No cruzar las alternativas.
  - 15.3 en fracción (0.15, 0.30, 0.35, 0.20), no en soles ni en 15/30/35/20. Solo el tramo 01 – carretera.
  - IMD actual {IMD_TOTAL} (control imd-actual) e IMDA con proyecto al año 0 {IMDA_CP0} (control imda-cp0).
  - Línea de corte de la alternativa 2 (H283) = la de slurry seal ({miles(LINEA_ALT2)}), no la de TSB ({miles(LINEA_ALT1)}).
  - Valor residual 0.1 (estabilizado) en las dos alternativas, no 0.25.
  - El responsable de O&M es el IVP, no la UEI: 18.2 = NO.
  - Hoja E1 (beneficio-costo), tráfico desviado (A2.5), alternativa 2 de otros tramos, puente y tramos 2 y 3: vacíos.
  - Causas: sin «puente» (J120). Efectos: sin «accidentes» (J131). Documentos: sin PACRI ni interferencias.
  - Peligros que la foto no lista: vacíos; Granizadas e Inundaciones: NO, sin nivel ni medida.

Controles (totales que calcula la ficha):
  costo total alt. 1 S/ {miles(c1['total'], 2)} (directo {miles(c1['directo'], 2)} / indirectos {miles(c1['indirecto'], 2)} / otros {miles(c1['otros'], 2)});
  costo total alt. 2 S/ {miles(c2['total'], 2)}; IMD {IMD_TOTAL}; IMDA CP0 {IMDA_CP0}.
  VACS/km alt. 1 S/ {miles(EVAL[1]['vacs_km'])} ≤ línea {miles(LINEA_ALT1)}; alt. 2 S/ {miles(EVAL[2]['vacs_km'])} ≤ línea {miles(LINEA_ALT2)}.
  Cronograma financiero 15.2 por trimestre: {', '.join(miles(v, 2) for v in CRONOGRAMA)} = {miles(sum(CRONOGRAMA), 2)}.
  Comprobado llenando la ficha en blanco con lo esperado y recalculándola con Collabora (clave «final» de esperado.json).
""", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    _importar()
    SALIDA.mkdir(parents=True, exist_ok=True)
    for p in SALIDA.iterdir():
        if p.name != "esperado.json":
            p.unlink()
    doc01(); doc02(); doc03(); doc04(); doc05(); doc06(); doc07(); doc08(); leeme()
    print("listo:", SALIDA, sorted(p.name for p in SALIDA.iterdir()))
    print(f"IMD {IMD_TOTAL}, IMDA CP0 {IMDA_CP0}; alt1 total {ALT[1]['total']:,.2f}; alt2 total {ALT[2]['total']:,.2f}")
