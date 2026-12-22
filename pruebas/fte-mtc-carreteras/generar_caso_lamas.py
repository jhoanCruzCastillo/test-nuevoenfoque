"""Genera los documentos del caso de prueba «Carretera departamental Cacatachi – Rumisapa – Lamas» para la FTE de
Carreteras Interurbanas (MTC, R.M. N° 936-2023-MTC/01; plantilla conocimiento/plantillas/fte-mtc-carreteras).

Caso ficticio pero verosímil: el Gobierno Regional de San Martín formula la RECUPERACIÓN de la carretera departamental
SM-105, Emp. PE-5N (Cacatachi) – Rumisapa – Lamas (12.6 km, selva, pavimento flexible colapsado), en DOS tramos, con la
reparación de un puente de 42 m en el tramo 2, UNA sola alternativa (con su sustento), vía alterna con tráfico desviado
e IMDA con proyecto al año 0 de más de 200 veh/día: evaluación BENEFICIO-COSTO (hoja E1), horizonte de 20 años.

Es el segundo caso de la plantilla; se diferencia del de Namora (camino vecinal de sierra, un tramo, solución básica,
dos alternativas, costo-eficiencia) en la red vial, la región, la naturaleza, los tramos, el puente, el tráfico
desviado, la metodología y el reparto de los datos entre archivos.

Salida (caso-lamas/): 8 documentos de formatos variados, cada uno con la marca «CASO DE PRUEBA – DATOS FICTICIOS», y
LEEME.txt. El esperado lo arma esperado_caso_lamas.py con estos mismos datos.

Trampas puestas a propósito:
  - conflictos: costo de operación vehicular sin proyecto (informe 01: 14 862 300; estudio 04: 15 240 800) y ancho de
    berma con proyecto (estudio 04: 1.20 m; presentación 05: 0.90 m);
  - fe de erratas (08): conteo del sábado de combis (el CSV 02 dice 38, vale 388) y longitud del puente (el Excel 03
    dice 24 m, vale 42 m);
  - el responsable de la OPMI y el costo de la segunda medida ambiental de funcionamiento no están en ningún documento.

Uso:  python pruebas/fte-mtc-carreteras/generar_caso_lamas.py   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import csv
import math
import os
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())

SALIDA = Path(__file__).resolve().parent / "caso-lamas"
AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE CARRETERAS (no es un documento oficial)"

# ================================================================== datos generales (01)
NATURALEZA = "RECUPERACIÓN"
PROGRAMA_NOMBRE = "Programa de Inversión «Conectividad Vial Departamental de San Martín»"
PROGRAMA_CODIGO = "PROG-07-2024-GRSM"
GRUPO_FUNCIONAL = "065 VIAS DEPARTAMENTALES"
ENTIDAD = "Gobierno Regional de San Martín"
OPMI_NOMBRE = "Oficina de Programación Multianual de Inversiones (Gerencia Regional de Planeamiento y Presupuesto)"
# El responsable de la OPMI NO está en los documentos (cargo por designar).
UF_NOMBRE = "Subgerencia de Estudios y Obras (Gerencia Regional de Infraestructura)"
UF_RESPONSABLE = "Ing. Roxana Pinedo Saavedra"
UEI_NOMBRE = "Dirección Regional de Transportes y Comunicaciones San Martín (DRTC-SM)"
UEI_RESPONSABLE = "Ing. Wilder Tuanama Ruiz"
UEP_NOMBRE = "Región San Martín – Transportes"

DEPARTAMENTO = "SAN MARTIN"
ORIGEN = {"provincia": "SAN MARTIN", "distrito": "CACATACHI", "cp": "Cacatachi", "ubigeo": "220903",
          "lat": "6°27'44\" S", "lon": "76°27'05\" O", "dec": (-6.4622, -76.4514)}
DESTINO = {"provincia": "LAMAS", "distrito": "LAMAS", "cp": "Lamas", "ubigeo": "220501",
           "lat": "6°25'20\" S", "lon": "76°31'00\" O", "dec": (-6.4222, -76.5167)}
REGION = "SELVA"
CODIGO_RUTA = "SM-105"
VIA = f"Carretera departamental {CODIGO_RUTA}: Emp. PE-5N (Cacatachi) – Rumisapa – Lamas"
LONGITUD = 12.6
PROG_INI, PROG_FIN = "0+000", "12+600"
TRAMOS = {1: {"nombre": "Emp. PE-5N (Cacatachi) – Rumisapa", "ini": "0+000", "fin": "5+800", "km": 5.8},
          2: {"nombre": "Rumisapa – Lamas", "ini": "5+800", "fin": "12+600", "km": 6.8}}
N_TRAMOS = 2
PUENTE = {"nombre": "puente Chupishiña", "prog": "7+150", "m": 42}
PUENTE_M_DICE = 24  # FE DE ERRATAS: el Excel 03 dice 24 m; vale 42 m
PROYECTO = ("RECUPERACIÓN DEL SERVICIO DE TRANSITABILIDAD VIAL INTERURBANA DE LA CARRETERA DEPARTAMENTAL SM-105, TRAMO "
            "EMP. PE-5N (CACATACHI) – RUMISAPA – LAMAS, PROVINCIAS DE SAN MARTÍN Y LAMAS, DEPARTAMENTO DE SAN MARTÍN")
POBLACION = 28640

# ================================================================== involucrados (05)
# (nombre, ámbito, entidad, posición, intereses, contribución)
INVOLUCRADOS = [
    ("Dirección Regional de Transportes y Comunicaciones San Martín", "Regional", "Gobierno Regional de San Martín", "Cooperante",
     "Recuperar la carretera y reducir el gasto anual en parchado de emergencia", "Ejecuta la obra y asume la operación y el mantenimiento"),
    ("Municipalidad Provincial de Lamas", "Local", "Gobierno local provincial", "Cooperante",
     "Mejorar el acceso de los visitantes a la ciudad de Lamas", "Facilita licencias, canteras municipales y la difusión de los desvíos"),
    ("Cooperativa Agraria Cacaotera de Rumisapa", "Local", "Organización de productores de cacao y café", "Beneficiario",
     "Bajar el costo del flete y las mermas de su producción", "Participa en el comité de vigilancia de la obra"),
    ("Familias con cercos y viviendas dentro del derecho de vía en Rumisapa", "Local", "Población afectada (9 predios)", "Perjudicado",
     "Recibir una compensación justa por las áreas afectadas", "Entregan las áreas afectadas dentro del plan de compensación"),
    ("Comité de transportistas de la ruta alterna por Shanao", "Otros", "Transportistas de pasajeros", "Oponente",
     "Conservar los pasajeros que hoy viajan por la ruta alterna", "Ninguna; piden paraderos formales en la carretera recuperada"),
]

# ================================================================== problema (01): casillas marcadas
CAUSAS_MARCADAS = {119: True, 120: True, 121: True, 122: True, 123: False, 124: True}  # el trazo se conserva: 123 no
EFECTOS_MARCADOS = {127: True, 128: False, 129: True, 130: True, 131: True}  # el acceso a servicios no se identificó: 128 no
COV_SIN_INFORME, COV_SIN_ESTUDIO = 14862300, 15240800  # CONFLICTO (01 / 04)
COV_CON = 13395100

ALT1 = ("Recuperación de 12.6 km de pavimento flexible: fresado de la carpeta deteriorada, reciclado y estabilización de la "
        "base con cemento, carpeta asfáltica en caliente de 7.5 cm sobre la calzada existente de 6.60 m, reconstrucción de "
        "cunetas y 36 alcantarillas, muros de contención, protección ribereña, reparación del puente Chupishiña (42 m), "
        "intersección a nivel con la PE-5N y señalización")
SUSTENTO_UNICA = ("Se plantea una única alternativa de solución. La vía ya tiene pavimento flexible y un trazo consolidado entre "
                  "zonas urbanas; el estudio de suelos y pavimentos (deflectometría y calicatas) concluye que, para los 4.8 "
                  "millones de ejes equivalentes proyectados a 20 años, la única solución técnicamente admisible es reponer la "
                  "estructura con carpeta asfáltica en caliente: un tratamiento superficial o una solución básica no soportan "
                  "esa carga y el pavimento rígido no es compatible con los empalmes existentes ni con las pendientes del tramo 2")
DOCS_GESTIONAR = {165: True, 166: True, 167: True, 168: True, 169: False, 170: True}  # el CIRA ya se obtuvo: 169 no
OTRO_DOCUMENTO = "Autorización de la Autoridad Nacional del Agua (ANA) para ejecutar obras en el cauce del río Chupishiña"
NORMAS = ("Manual de Carreteras: Diseño Geométrico DG-2018; Manual de Carreteras: Suelos, Geología, Geotecnia y Pavimentos "
          "(sección suelos y pavimentos, R.D. N° 10-2014-MTC/14); Manual de Carreteras: Especificaciones Técnicas Generales "
          "para Construcción EG-2013; Manual de Puentes (2018); Manual de Dispositivos de Control del Tránsito Automotor "
          "para Calles y Carreteras (2016)")
HORIZONTE = 20
ANALISIS_TECNICO = ("La alternativa conserva el trazo y la sección existentes (calzada de 6.60 m en dos carriles) y repone la "
                    "estructura del pavimento: fresado de la carpeta fisurada, reciclado de la base con 3 % de cemento y carpeta "
                    "asfáltica en caliente de 7.5 cm, diseñada con el método AASHTO 93 para 4.8 millones de ejes equivalentes "
                    "en 20 años (CBR de subrasante de 11 % a 16 %). El tramo 2 concentra las obras de estabilidad de taludes y "
                    "la reparación del puente Chupishiña: cambio de apoyos y juntas, reforzamiento de vigas y protección de "
                    "estribos, sin ampliar la luz de 42 m.")

# ================================================================== estudio de tráfico (02 CSV, 04 PDF)
TIPOS = ["Automovil", "Station Wagon", "Camioneta (Pickup/Panel)", "C.Rural (Combi)", "Micro", "Bus 2E", "Bus 3E", "Bus 4E",
         "Camión 2E", "Camión 3E", "Camión 4E", "Semitrayler (T2S1 / T2S2)", "Semitrayler (T2S3)", "Semitrayler (T3S1 / T3S2)",
         "Semitrayler (T3S3)", "Trayler (C2R2)", "Trayler (C2R3)", "Trayler (C3R2)", "Trayler (C3R3)"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
CONTEO = {  # total del día, ambos sentidos (filas 18 a 36 de A2.Demanda)
    "Automovil": [512, 498, 505, 521, 548, 612, 587],
    "Station Wagon": [204, 198, 201, 207, 215, 238, 226],
    "Camioneta (Pickup/Panel)": [628, 615, 622, 634, 655, 702, 671],
    "C.Rural (Combi)": [336, 328, 331, 340, 352, 388, 369],
    "Micro": [46, 44, 45, 46, 48, 54, 51],
    "Bus 2E": [24, 24, 24, 24, 26, 28, 28],
    "Bus 3E": [6, 6, 6, 6, 6, 8, 8],
    "Camión 2E": [188, 181, 184, 192, 196, 152, 96],
    "Camión 3E": [84, 80, 82, 86, 88, 64, 38],
    "Camión 4E": [12, 11, 12, 13, 13, 9, 5],
    "Semitrayler (T3S3)": [9, 8, 9, 10, 10, 6, 3],
}
CONTEO_SABADO_COMBI_DICE = 38  # FE DE ERRATAS: el CSV 02 dice 38; vale 388
FCE_LIGEROS, FCE_PESADOS = 1.0817, 1.0352
PEAJE = "Unidad de Peaje Moyobamba (red vial nacional PE-5N)"
MES_CONTEO, ANIO_CONTEO = "Octubre", 2026
FECHAS_CONTEO = "del lunes 12 al domingo 18 de octubre de 2026"
ESTACION = "E-1 Rumisapa, km 5+200 (tramo 1)"
ESTACION_PROVINCIA, ESTACION_DISTRITO = "LAMAS", "RUMISAPA"
IMD_COBERTURA = 2412  # estación de cobertura E-2 (tramo 2): solo se cita; la ficha se llena con la estación principal
TRAFICO_GENERADO = 15
LIGEROS = TIPOS[:5]
VIA_ALTERNA = "carretera departamental SM-107, Emp. PE-5N (Shanao) – Lamas"
KM_ALTERNA, RECORRIDO_REDUCIDO = 16.8, 4.2
TASA_LIGEROS, TASA_PESADOS = 0.0211, 0.0288
DESVIADO_0 = {"Automovil": 46, "Camioneta (Pickup/Panel)": 58, "C.Rural (Combi)": 34, "Camión 2E": 22, "Camión 3E": 9}
DESVIADO = {t: [round(v * (1 + (TASA_LIGEROS if t in LIGEROS else TASA_PESADOS)) ** n) for n in range(HORIZONTE + 1)]
            for t, v in DESVIADO_0.items()}  # vehículos por día, años 0 a 20 (A2.Demanda C211:W229)


def imd():
    """IMD por tipo como lo calcula A2.Demanda: ROUNDUP(promedio de los 7 días × FCE)."""
    out = {}
    for t in TIPOS:
        c = CONTEO.get(t)
        f = FCE_LIGEROS if t in LIGEROS else FCE_PESADOS
        out[t] = math.ceil(round(sum(c) / 7 * f, 9)) if c else 0
    return out


IMD = imd()
IMD_TOTAL = sum(IMD.values())
GENERADO_0 = sum(math.ceil(round(v * TRAFICO_GENERADO / 100, 9)) for v in IMD.values())
DESVIADO_TOTAL_0 = sum(DESVIADO_0.values())
IMDA_CP0 = IMD_TOTAL + GENERADO_0 + DESVIADO_TOTAL_0

# ================================================================== situación de la UP (04, 05): hojas B y P1
ESTADO_ACTUAL = ("Malo: carpeta asfáltica con piel de cocodrilo, baches profundos y ahuellamiento en el 70 % de la longitud; "
                 "bermas erosionadas y cunetas colmatadas")
VELOCIDAD_DISENO = "50 km/h"
BERMA_CON_ESTUDIO, BERMA_CON_PPT = "1.20", "0.90"  # CONFLICTO (04 / 05)
PAVIMENTO = "Pavimento flexible (asfáltico)"
CARACTERISTICAS = [  # (fila de la hoja B, rótulo, sin proyecto, con proyecto): el trazo se conserva
    (13, "Orografía", "Ondulado", "Ondulado"),
    (14, "Velocidad directriz", "50 km/h", "50 km/h"),
    (16, "Radio mínimo", "85 m", "85 m"),
    (17, "Radio excepcional", "70 m", "70 m"),
    (18, "Número de curvas por kilómetro", "4", "4"),
    (19, "Grados acumulados por kilómetro", "150", "150"),
    (21, "Pendiente mínima", "0.5 %", "0.5 %"),
    (22, "Pendiente máxima", "7 %", "7 %"),
    (23, "Pendiente máxima excepcional", "9 %", "9 %"),
    (25, "Número de carriles", "2", "2"),
    (27, "Ancho de calzada (m)", "6.60", "6.60"),
    (28, "Ancho de berma (m)", "0.60", None),
    (29, "Tipo de pavimento", PAVIMENTO, PAVIMENTO),
    (30, "Cunetas", "De tierra, erosionadas y colmatadas", "Triangulares revestidas de concreto de 1.00 m x 0.40 m"),
    (31, "Bombeo", "1 %", "2 %"),
    (32, "Sobreanchos", "Hasta 0.80 m en curvas", "Hasta 0.80 m en curvas"),
    (33, "Peralte máximo", "8 %", "8 %"),
    (34, "Plazoletas de cruce", "No requiere (dos carriles)", "No requiere (dos carriles)"),
    (35, "Talud en relleno", "1:1.5", "1:1.5"),
]
P1 = {"calzadas": 1, "sentidos": 2, "carriles": 1, "pavimento": "Flexible"}

# ================================================================== costos (03 XLSX): hoja C, alternativa única, 2 tramos
# tramo -> [(fila de la hoja C, activo, unidad física, dimensión, F cantidad, H dimensión, I precio unitario)]
METAS = {
    1: [(10, "Derecho de vía", "Und", "m2", 1, 3200, 18.00),
        (11, "Plataforma", "Und", "Km", 1, 5.8, 1290000),
        (12, "Intersección", "Und", "m2", 1, 2400, 385.00),
        (14, "Talud / muro de contención", "Und", "m", 2, 35, 3100),
        (15, "Drenaje transversal (alcantarillas)", "Und", "m", 14, 9, 1480),
        (16, "Dispositivos de control de tránsito", "Und", "Km", 1, 5.8, 42000)],
    2: [(22, "Plataforma", "Und", "Km", 1, 6.8, 1415000),
        (24, "Protección ribereña vial", "Und", "m", 1, 260, 2250),
        (25, "Talud / muro de contención", "Und", "m", 5, 40, 3100),
        (26, "Drenaje transversal (alcantarillas)", "Und", "m", 22, 9, 1480),
        (27, "Dispositivos de control de tránsito", "Und", "Km", 1, 6.8, 42000),
        (30, "Puente (reparación)", "Und", "m", 1, PUENTE["m"], 31500)],
}
FILA_PUENTE_T2 = 30
GG = 2183932
UTILIDAD = 1747146
OTROS = {"Supervisión": 1362400, "Expediente técnico": 698900, "Gestión del proyecto": 231500, "Liquidación": 68200}
MANT = {"sin": 16800, "rutinario": 8900, "periodico": 68000}
VALOR_RESIDUAL = 0.25
TIPO_CAMBIO = 3.75
E1_SIN = {"region": "Selva", "orografia": "Ondulado", "superficie": "Asfaltado", "estado": "Malo"}
E1_CON = {"region": "Selva", "orografia": "Ondulado", "superficie": "Asfaltado", "estado": "Bueno"}


def costos():
    filas = {t: [(f, act, um, dim, F, H, pu, round(F * H * pu, 2)) for f, act, um, dim, F, H, pu in ms] for t, ms in METAS.items()}
    por_tramo = {t: round(sum(x[-1] for x in fs), 2) for t, fs in filas.items()}
    directo = round(sum(por_tramo.values()), 2)
    igv = round((directo + GG + UTILIDAD) * 0.18, 2)
    indirecto = round(GG + UTILIDAD + igv, 2)
    otros = sum(OTROS.values())
    total = round(directo + indirecto + otros, 2)
    puente = next(x[-1] for x in filas[2] if x[0] == FILA_PUENTE_T2)
    return {"filas": filas, "por_tramo": por_tramo, "directo": directo, "igv": igv, "indirecto": indirecto, "otros": otros,
            "total": total, "concurrente": round(total * 0.02, 2) if total > 5_000_000 else 0, "puente": puente,
            # costo directo de cada fila de 15.1: tramo 01 carretera, tramo 02 carretera, tramo 02 puente
            "componentes": {243: por_tramo[1], 245: round(por_tramo[2] - puente, 2), 246: puente}}


ALT = costos()

# 15.2 / 15.3 (06 PNG): bimensual, 7 bimestres (14 meses de obra). Fila de 15.3 -> avance en % por bimestre.
PERIODICIDAD = "BIMENSUAL"
AVANCE = {243: [10, 20, 25, 25, 20, 0, 0],   # tramo 01 – carretera
          245: [0, 10, 15, 20, 25, 20, 10],  # tramo 02 – carretera
          246: [0, 0, 30, 40, 30, 0, 0]}     # tramo 02 – puente
assert all(sum(v) == 100 for v in AVANCE.values())
# 15.2 lo calcula la ficha: cada componente lleva su parte del costo total (costo directo del componente / directo total).
CRONOGRAMA = [sum(AVANCE[f][k] / 100 * ALT["componentes"][f] for f in AVANCE) * ALT["total"] / ALT["directo"] for k in range(7)]
METODOLOGIA = "Beneficio/Costo"

# Resultados de la evaluación (hoja E1, 17), calculados llenando la ficha en blanco con lo esperado y recalculándola
# (verificar_caso_lamas.py). Los documentos los citan redondeados. None = todavía sin calcular.
EVAL = {"van": 18296892.9172463, "bc": 1.68354433413586, "tir": 0.157538524281843}

# ================================================================== sostenibilidad y gestión (07 escaneado)
OPERADOR = "Dirección Regional de Transportes y Comunicaciones San Martín (DRTC-SM)"
UEI_RESPONSABLE_OYM = "SÍ"
COMPROMISO = ("Carta de Compromiso de Operación y Mantenimiento N° 009-2026-GRSM/GR", "Gobierno Regional de San Martín – DRTC-SM",
              "Asumir con su presupuesto institucional el mantenimiento rutinario anual y el periódico cada 3 años")
OFICIO_ANUNCIO = "Oficio N° 212-2026-MPL/A"  # solo anuncia un convenio futuro: no va en 18.2
RESOLUCION = "Resolución Ejecutiva Regional N° 412-2026-GRSM/GR"
MODALIDAD_FILA = 328  # administración indirecta – por contrata (se descartó obras por impuestos, 330)
FUENTES_FILAS = (334, 336)  # recursos ordinarios y recursos por operaciones oficiales de crédito
AFECTADA_DESASTRE = "SÍ"

# 18.3 (05): peligro -> (fila de la ficha, ocurrencia, nivel, probabilidad, medida)
PELIGROS = {"Sismos": (309, "SI", "Alto", "Medio", "Reforzamiento sísmico de estribos y cambio de apoyos del puente según el Manual de Puentes"),
            "Friajes": (312, "NO", "", "", ""),
            "Lluvias intensas": (316, "SI", "Alto", "Muy Alta", "Cunetas revestidas, subdrenes y alcantarillas para un periodo de retorno de 50 años"),
            "Flujos de lodo (Huaicos)": (318, "NO", "", "", ""),
            "Deslizamientos": (319, "SI", "Medio", "Alta", "Muros de contención y banquetas en los taludes del km 8+400 al 9+100"),
            "Inundaciones": (320, "SI", "Medio", "Medio", "Protección ribereña de 260 m con enrocado aguas arriba del puente"),
            "Vientos fuertes": (321, "SI", "Bajo", "Bajo", "Señales verticales con cimentación reforzada")}

CLASIFICACION_AMBIENTAL = "SI"
IMPACTOS = [  # (fila, impacto, medida, verificación, frecuencia, costo; None = el documento no lo da)
    (343, "Polvo y gases por el fresado del pavimento y la planta de asfalto", "Riego de accesos, filtros de mangas en la planta de asfalto y cobertura de volquetes",
     "Informe de monitoreo de calidad de aire", "Mensual", 96000),
    (344, "Interrupción del tránsito y riesgo de accidentes durante la obra", "Plan de desvíos con señalización temporal y bandereros",
     "Registro de control de tránsito", "Diaria", 142000),
    (345, "Alteración de la calidad del agua del río por los trabajos en el puente", "Barreras de sedimentos y prohibición de lavar equipos en el cauce",
     "Monitoreo de agua aguas arriba y aguas abajo", "Trimestral", 38500),
    (346, "Mayor ruido y velocidad de circulación en la zona urbana de Rumisapa", "Reductores de velocidad y señalización de zona urbana",
     "Informe de inspección vial de la DRTC-SM", "Semestral", 15000),
    (347, "Residuos sólidos y efluentes del mantenimiento vial", "Disposición en el relleno sanitario autorizado de Tarapoto",
     "Constancia de disposición final", "Anual", None)]
COMPETENCIA = "SI"
RESULTADO = "VIABLE"

# ================================================================== utilidades


def miles(n, dec=0):
    return f"{n:,.{dec}f}".replace(",", " ")


def pct(v):
    return f"{v} %"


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


def x(b):
    return "X" if b else ""


def si(b):
    return "Sí" if b else "No"


# ================================================================== 01 informe de formulación (DOCX)

def doc01():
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

    d.add_heading("Informe de formulación – Ficha Técnica Estándar de Carreteras Interurbanas", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_paragraph(f"{ENTIDAD} – {UF_NOMBRE}. Proyecto: {PROYECTO}.")

    d.add_heading("1. Aspectos generales", 1)
    tabla_doc([["Dato", "Valor"],
               ["Naturaleza de la intervención", "Recuperación (la carpeta asfáltica y el puente han colapsado por falta de mantenimiento y por la crecida de 2024)"],
               ["¿Pertenece a un programa de inversión?", f"Sí: {PROGRAMA_NOMBRE}, código {PROGRAMA_CODIGO}"],
               ["Red vial / grupo funcional", "Red vial departamental – grupo funcional 065 Vías departamentales (función 015 Transporte, división 033 Transporte terrestre)"],
               ["Servicio con brecha", "Servicio de transitabilidad vial interurbana"]])

    d.add_heading("2. Institucionalidad", 1)
    tabla_doc([["Órgano", "Entidad", "Unidad orgánica", "Responsable"],
               ["OPMI", ENTIDAD, OPMI_NOMBRE, "(cargo por designar)"],
               ["Unidad Formuladora (UF)", ENTIDAD, UF_NOMBRE, UF_RESPONSABLE],
               ["Unidad Ejecutora de Inversiones (UEI)", ENTIDAD, UEI_NOMBRE, UEI_RESPONSABLE],
               ["Unidad Ejecutora Presupuestal (UEP)", ENTIDAD, UEP_NOMBRE, ""]])

    d.add_heading("3. Ubicación y unidad productora", 1)
    tabla_doc([["Punto", "Departamento", "Provincia", "Distrito", "Región", "Coordenadas (WGS84)", "Centro poblado", "Ubigeo"],
               ["Origen", "San Martín", "San Martín", "Cacatachi", "Selva", f"Lat. {ORIGEN['lat']}, Long. {ORIGEN['lon']}", ORIGEN["cp"], f"{ORIGEN['ubigeo']} (distrito)"],
               ["Destino", "San Martín", "Lamas", "Lamas", "Selva", f"Lat. {DESTINO['lat']}, Long. {DESTINO['lon']}", DESTINO["cp"], f"{DESTINO['ubigeo']} (distrito)"]], tam=7.5)
    d.add_paragraph(f"Unidad productora: {VIA} (código de ruta en el RENAC: {CODIGO_RUTA}), longitud {LONGITUD:.2f} km, de la "
                    f"progresiva {PROG_INI} (empalme con la PE-5N en Cacatachi) a la {PROG_FIN} (ingreso a la ciudad de Lamas).")
    d.add_paragraph(f"Por su demanda y por el tipo de obras, el proyecto se divide en {N_TRAMOS} tramos:")
    tabla_doc([["Tramo", "Sector", "Progresivas", "Longitud (km)", "Obras particulares"],
               ["Tramo 1", TRAMOS[1]["nombre"], f"{TRAMOS[1]['ini']} – {TRAMOS[1]['fin']}", f"{TRAMOS[1]['km']:.2f}", "Intersección con la PE-5N; no tiene puentes"],
               ["Tramo 2", TRAMOS[2]["nombre"], f"{TRAMOS[2]['ini']} – {TRAMOS[2]['fin']}", f"{TRAMOS[2]['km']:.2f}",
                f"Reparación del {PUENTE['nombre']} (km {PUENTE['prog']}) y protección ribereña"]])
    d.add_paragraph(f"Población beneficiaria directa: {miles(POBLACION)} habitantes de los distritos de Cacatachi, Rumisapa y Lamas "
                    "(proyección del INEI al año 2026).")

    d.add_heading("4. Problema central, causas y efectos", 1)
    d.add_paragraph("Problema central: inadecuadas condiciones de transitabilidad vial de la carretera departamental SM-105.")
    causas = ["Inadecuadas condiciones del pavimento", "Inadecuadas condiciones del puente", "Inadecuadas obras de arte y drenaje",
              "Limitadas actividades de conservación vial", "Inadecuada geometría vial", "Inadecuada señalización"]
    notas_c = {119: "carpeta colapsada", 120: "apoyos y juntas dañados, estribo socavado", 121: "cunetas y alcantarillas colmatadas",
               122: "sin mantenimiento periódico desde 2015", 123: "el trazo cumple la norma y se conserva", 124: "marcas borradas y señales faltantes"}
    tabla_doc([["Causa indirecta", "¿Se presenta?", "Observación"]] +
              [[c, si(CAUSAS_MARCADAS[f]), notas_c[f]] for f, c in zip(CAUSAS_MARCADAS, causas)])
    efectos = ["Bajos ingresos y pérdidas económicas de la población", "Deficiente acceso de servicios básicos",
               "Aumento de los costos asociados al transporte", "Incremento de los tiempos de viaje", "Incremento de los accidentes de tránsito"]
    notas_e = {127: "mermas de cacao y café", 128: "no se identificó: los servicios están en las tres capitales distritales",
               129: "mayor gasto en repuestos y combustible", 130: "35 minutos para 12.6 km", 131: "23 accidentes registrados por la PNP en 2025"}
    tabla_doc([["Efecto indirecto", "¿Se presenta?", "Observación"]] +
              [[e, si(EFECTOS_MARCADOS[f]), notas_e[f]] for f, e in zip(EFECTOS_MARCADOS, efectos)])

    d.add_heading("5. Objetivo, indicadores y medios", 1)
    tabla_doc([["Indicador", "Unidad", "Sin proyecto", "Con proyecto", "Fuente"],
               ["Costo de operación vehicular acumulado anual", "S/", miles(COV_SIN_INFORME), miles(COV_CON), "Evaluación económica"]])
    d.add_paragraph("Medios fundamentales: recuperación del pavimento; adecuación y dotación de obras de arte y drenaje; adecuación y "
                    "dotación de la señalización.")

    d.add_heading("6. Alternativa de solución", 1)
    d.add_paragraph(f"Alternativa 1 (única): {ALT1}.")
    d.add_paragraph(f"Sustento de la alternativa única: {SUSTENTO_UNICA}.")
    d.add_paragraph(f"Análisis técnico: {ANALISIS_TECNICO}")
    d.add_paragraph(f"Normas técnicas aplicadas: {NORMAS}.")

    d.add_heading("7. Requerimientos para la fase de ejecución", 1)
    d.add_paragraph("Documentos a gestionar: acta de libre disponibilidad del terreno; Plan de Compensación y Reasentamiento "
                    "Involuntario (PACRI) por los 9 predios afectados en Rumisapa; el estudio ambiental que corresponde (Declaración "
                    "de Impacto Ambiental); el estudio de factibilidad de servicios e interferencias (postes de media tensión y una "
                    f"línea de agua potable); y, como otro documento, la {OTRO_DOCUMENTO}. El Certificado de Inexistencia de Restos "
                    "Arqueológicos (CIRA N° 2026-118) ya fue emitido, por lo que no queda por gestionar.")

    d.add_heading("8. Horizonte, costo y evaluación", 1)
    d.add_paragraph(f"Horizonte de evaluación: {HORIZONTE} años (pavimento asfáltico). Plazo de ejecución de obra: 14 meses; el "
                    "cronograma de avance físico aprobado está en la lámina fotografiada (archivo 06).")
    d.add_paragraph(f"El costo total de inversión a precios de mercado es de S/ {miles(ALT['total'], 2)} (detalle por tramos en el "
                    "archivo 03), dentro del monto máximo de la ficha para la red vial departamental.")
    texto_eval = (f"Como el IMDA con proyecto al año 0 es de {miles(IMDA_CP0)} veh/día (más de 200), la metodología de evaluación social "
                  "es beneficio-costo (hoja E1), con tasa social de descuento de 8 %. No corresponde la evaluación costo-eficiencia ni "
                  "línea de corte.")
    if EVAL["van"] is not None:
        texto_eval += (f" Resultados a precios sociales: VAN social de S/ {miles(EVAL['van'])}, relación beneficio/costo de "
                       f"{EVAL['bc']:.2f} y TIR social de {EVAL['tir'] * 100:.1f} %.")
    d.add_paragraph(texto_eval)

    d.add_heading("9. Competencia y conclusión", 1)
    d.add_paragraph("La Unidad Formuladora declara que el proyecto es competencia de su nivel de gobierno (carretera de la red vial "
                    "departamental, gobierno regional). Resultado de la formulación y evaluación: el proyecto es VIABLE.")
    d.add_paragraph(f"Moyobamba, 4 de diciembre de 2026. {UF_RESPONSABLE}, responsable de la Unidad Formuladora.")
    d.save(SALIDA / "01_Informe_de_Formulacion_Carretera_Cacatachi_Lamas.docx")


# ================================================================== 02 conteo vehicular (CSV)

def doc02():
    with open(SALIDA / "02_Conteo_vehicular_7_dias_Estacion_E1.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow([f"# {AVISO}"])
        w.writerow([f"# Conteo vehicular clasificado – estación {ESTACION} – carretera {CODIGO_RUTA} – {FECHAS_CONTEO}"])
        w.writerow(["# Total del día en ambos sentidos (24 horas). Los tipos sin vehículos en la semana no se listan."])
        w.writerow(["Tipo de vehículo"] + DIAS + ["Total semana"])
        totales = [0] * 8
        for t in TIPOS:
            if t not in CONTEO:
                continue
            c = list(CONTEO[t])
            if t == "C.Rural (Combi)":
                c[5] = CONTEO_SABADO_COMBI_DICE  # el error de digitación que corrige la fe de erratas (08)
            fila = c + [sum(c)]
            totales = [a + b for a, b in zip(totales, fila)]
            w.writerow([t] + fila)
        w.writerow(["TOTAL"] + totales)


# ================================================================== 03 presupuesto por tramos y mantenimiento (XLSX)

def doc03():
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

    for t in (1, 2):
        ws = wb.active if t == 1 else wb.create_sheet()
        ws.title = f"Tramo {t}"
        filas = [["Activo", "Unidad física", "Cantidad", "Dimensión física", "Cantidad (dimensión)", "Precio unitario directo (S/ por UM)", "Costo directo (S/)"]]
        for f, act, um, dim, F, H, pu, tot in ALT["filas"][t]:
            filas.append([act, um, F, dim, PUENTE_M_DICE if f == FILA_PUENTE_T2 else H, pu, tot])
        filas.append([f"Costo directo del tramo {t}", "", "", "", "", "", ALT["por_tramo"][t]])
        filas.append(["Nota: el costo de cada fila es cantidad × dimensión × precio unitario; los precios no incluyen gastos generales, utilidad ni IGV."])
        hoja(ws, f"Presupuesto del tramo {t}: {TRAMOS[t]['nombre']} (km {TRAMOS[t]['ini']} – {TRAMOS[t]['fin']}, {TRAMOS[t]['km']:.2f} km) – alternativa única",
             filas, [40, 14, 11, 16, 20, 30, 20])

    ws = wb.create_sheet("Resumen")
    hoja(ws, "Resumen del costo de inversión a precios de mercado (S/) – alternativa única",
         [["Concepto", "Monto (S/)"],
          ["Costo directo del tramo 1", ALT["por_tramo"][1]], ["Costo directo del tramo 2", ALT["por_tramo"][2]],
          ["Subtotal costo directo (A)", ALT["directo"]],
          ["Gastos generales", GG], ["Utilidad", UTILIDAD], ["IGV (18 %)", ALT["igv"]], ["Subtotal costos indirectos (B)", ALT["indirecto"]]] +
         [[k, v] for k, v in OTROS.items()] +
         [["Subtotal otros costos (C)", ALT["otros"]], ["COSTO TOTAL DE INVERSIÓN (A + B + C)", ALT["total"]],
          ["Control concurrente (2 %, Ley 31358; se presupuesta aparte)", ALT["concurrente"]]], [58, 22])

    ws = wb.create_sheet("Mantenimiento")
    hoja(ws, "Costos de mantenimiento referenciales a precios de mercado (S/ por km)",
         [["Descripción", "Política", "S/ por km"],
          ["Mantenimiento periódico sin proyecto (parchado y bacheo de emergencia)", "cada año", MANT["sin"]],
          ["Mantenimiento rutinario con proyecto", "cada año", MANT["rutinario"]],
          ["Mantenimiento periódico con proyecto (sello asfáltico)", "cada 3 años", MANT["periodico"]]], [62, 16, 14])
    wb.save(SALIDA / "03_Presupuesto_por_tramos_y_mantenimiento.xlsx")


# ================================================================== 04 estudio de tráfico y diseño vial (PDF con texto)

def doc04():
    anios = list(range(HORIZONTE + 1))
    e = [P("ESTUDIO DE TRÁFICO Y DISEÑO VIAL – CARRETERA DEPARTAMENTAL SM-105", "Title"),
         P(f"{ENTIDAD} – {UF_NOMBRE}", "Heading2"),
         P("1. Estación de conteo y factores de corrección", "Heading3"),
         tabla([["Dato", "Valor"],
                ["Estación principal de conteo", f"{ESTACION}; distrito de Rumisapa, provincia de Lamas, departamento de San Martín"],
                ["Periodo del conteo", f"7 días, 24 horas, {FECHAS_CONTEO} (mes de {MES_CONTEO.lower()} de {ANIO_CONTEO}); el conteo está en el archivo 02"],
                ["Peaje de referencia", PEAJE],
                ["Factor de corrección estacional – vehículos ligeros", FCE_LIGEROS],
                ["Factor de corrección estacional – vehículos pesados", FCE_PESADOS],
                ["IMD actual (estación E-1, corregido)", f"{miles(IMD_TOTAL)} veh/día"]], [7, 10.8]),
         P(f"La estación de cobertura E-2 (km 9+400, tramo 2, conteo de 5 días) dio un IMD de {miles(IMD_COBERTURA)} veh/día y solo se "
           "usó para confirmar la homogeneidad de la demanda: la ficha se llena con la estación principal E-1."),
         P("2. Tráfico generado y tráfico desviado", "Heading3"),
         P(f"Tráfico generado: {TRAFICO_GENERADO} % del tráfico normal. ¿Existe vía alterna? SÍ: la {VIA_ALTERNA}, de "
           f"{KM_ALTERNA} km. Con la carretera recuperada, parte de ese tráfico se desviará al proyecto; el recorrido reducido "
           f"por el tráfico desviado es de {RECORRIDO_REDUCIDO} km (diferencia entre la ruta alterna y el proyecto). "
           f"IMDA con proyecto al año 0: {miles(IMD_TOTAL)} (normal) + {miles(GENERADO_0)} (generado) + {miles(DESVIADO_TOTAL_0)} "
           f"(desviado) = {miles(IMDA_CP0)} veh/día."),
         P("Tráfico desviado de la vía alterna (vehículos por día), según la encuesta origen-destino; los demás tipos de vehículo no se desvían:"),
         tabla([["Tipo de vehículo"] + [f"Año {n}" for n in anios[:11]]] + [[t] + DESVIADO[t][:11] for t in DESVIADO],
               [4.2] + [1.22] * 11, fuente=7),
         Spacer(1, 6),
         tabla([["Tipo de vehículo"] + [f"Año {n}" for n in anios[11:]]] + [[t] + DESVIADO[t][11:] for t in DESVIADO],
               [4.2] + [1.34] * 10, fuente=7),
         P("3. Parámetros para la evaluación beneficio-costo (hoja E1)", "Heading3"),
         tabla([["Parámetro", "Situación sin proyecto", "Situación con proyecto"],
                ["Región", E1_SIN["region"], E1_CON["region"]], ["Orografía", E1_SIN["orografia"], E1_CON["orografia"]],
                ["Superficie de rodadura", E1_SIN["superficie"], E1_CON["superficie"]], ["Estado de la vía", E1_SIN["estado"], E1_CON["estado"]]],
               [6, 5.9, 5.9]),
         P(f"Tipo de cambio para los costos de operación vehicular: S/ {TIPO_CAMBIO:.2f} por dólar. Valor residual: "
           f"{VALOR_RESIDUAL:.0%}".replace("%", " %") + " de la inversión (pavimento de asfalto, Tabla 8 del instructivo). "
           f"Costo de operación vehicular acumulado anual: S/ {miles(COV_SIN_ESTUDIO)} sin proyecto y S/ {miles(COV_CON)} con proyecto."),
         P("4. Situación actual y diseño vial", "Heading3"),
         P(f"Estado actual (inventario vial de octubre de 2026): {ESTADO_ACTUAL}. Velocidad de diseño: {VELOCIDAD_DISENO}. "
           "La recuperación conserva el trazo: la geometría con proyecto es la existente."),
         tabla([["Característica", "Situación sin proyecto", "Situación con proyecto"]] +
               [[rot, sin, BERMA_CON_ESTUDIO if con is None else con] for _f, rot, sin, con in CARACTERISTICAS], [6, 5.9, 5.9], fuente=7.5),
         P(f"Ejes equivalentes: {P1['calzadas']} calzada, {P1['sentidos']} sentidos de circulación, {P1['carriles']} carril por sentido, "
           f"pavimento {P1['pavimento'].lower()}."),
         P("Tarapoto, 20 de noviembre de 2026. Equipo de tráfico y diseño vial.")]
    pdf("04_Estudio_de_Trafico_y_Diseno_Vial.pdf", e)


# ================================================================== 05 taller de involucrados, riesgos y ambiente (PPTX)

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

    s = diapositiva("Recuperación de la carretera SM-105 Cacatachi – Rumisapa – Lamas")
    texto(s, "Taller con autoridades, productores y transportistas. Rumisapa, 6 de noviembre de 2026.", 3, 18)

    s = diapositiva("1. Matriz de involucrados")
    tabla_ppt(s, [["Involucrado", "Ámbito", "Entidad a la que pertenece", "Posición", "Intereses", "Contribución"]] + [list(i) for i in INVOLUCRADOS],
              2.4, [6.4, 2.2, 5.2, 2.6, 7.6, 7.8], 10, 1.7)

    s = diapositiva("2. Sección típica con proyecto (lámina presentada en el taller)")
    tabla_ppt(s, [["Elemento", "Con proyecto"],
                  ["Calzada", "6.60 m (dos carriles de 3.30 m)"],
                  ["Bermas", f"{BERMA_CON_PPT} m a cada lado, con tratamiento superficial"],
                  ["Carpeta de rodadura", "Carpeta asfáltica en caliente de 7.5 cm"],
                  ["Cunetas", "Triangulares revestidas de concreto"]], 2.6, [10, 21.8], 14, 1.2)

    s = diapositiva("3. Gestión del riesgo de desastres")
    texto(s, "¿El área del proyecto ha sido afectada por algún desastre? SÍ: la crecida del río Chupishiña de febrero de 2024 socavó "
             "un estribo del puente y cortó el paso de vehículos pesados durante 19 días.", 2.2, 14, 2)
    filas = [["Peligro", "Ocurrencia", "Nivel", "Probabilidad", "Medida de reducción del riesgo (cambio climático)"]]
    for p, (_f, o, n, pr, m) in PELIGROS.items():
        filas.append([p, o, n or "—", pr or "—", m or "—"])
    tabla_ppt(s, filas, 4.6, [6, 3, 2.6, 3.4, 16.8], 11, 1.2)
    texto(s, "Los demás peligros de la lista del formato no se evaluaron en el taller.", 14.8, 12, 1)

    s = diapositiva("4. Impacto ambiental")
    texto(s, "¿El proyecto cuenta con clasificación ambiental? SÍ: Categoría I – Declaración de Impacto Ambiental, clasificado con "
             "la Resolución Directoral N° 318-2026-MTC/16 (la declaración se elabora y aprueba en la fase de ejecución).", 2.2, 13, 2)
    tabla_ppt(s, [["Etapa", "Impacto negativo", "Medida de prevención, control o mitigación", "Medio de verificación", "Frecuencia", "Costo (S/)"]] +
              [["Ejecución" if f < 346 else "Funcionamiento", i, m, v, fr, miles(c) if c is not None else "Por definir en el plan de mantenimiento"]
               for f, i, m, v, fr, c in IMPACTOS], 4.4, [3.2, 7.4, 8.2, 6.2, 2.8, 4], 10, 1.75)
    prs.save(SALIDA / "05_Taller_Involucrados_Riesgos_Ambiente.pptx")


# ================================================================== 06 foto del cronograma físico (PNG)

def doc06():
    escala = 2
    anchos = [330] + [92] * 7 + [100]
    nombres = {243: "Tramo 1 – carretera (5.8 km)", 245: "Tramo 2 – carretera (6.8 km)", 246: "Tramo 2 – puente (42 m)"}
    filas = [["Componente"] + [f"Bim. {k}" for k in range(1, 8)] + ["Total"]]
    for f, av in AVANCE.items():
        filas.append([nombres[f]] + [pct(v) if v else "—" for v in av] + ["100 %"])
    alto_f = 34 * escala
    W = sum(anchos) * escala + 30 * escala
    H = (len(filas) + 5) * alto_f
    im = Image.new("RGB", (W, H), (252, 252, 250))
    d = ImageDraw.Draw(im)
    f, fb = fuente(13 * escala), fuente(14 * escala, True)
    d.text((15 * escala, 10 * escala), "CRONOGRAMA DE EJECUCIÓN FÍSICA – CARRETERA SM-105 CACATACHI – LAMAS", fill="black", font=fb)
    d.text((15 * escala, 10 * escala + alto_f * 0.8), "Avance por BIMESTRE, en % de la meta de cada componente (plazo de obra: 14 meses = 7 bimestres)",
           fill="black", font=f)
    y = 10 * escala + alto_f * 1.9
    for i, fila in enumerate(filas):
        xx = 15 * escala
        for w, c in zip(anchos, fila):
            d.rectangle([xx, y, xx + w * escala, y + alto_f], outline=(70, 70, 70), width=escala, fill=(223, 232, 241) if i == 0 else None)
            d.text((xx + 6 * escala, y + 9 * escala), str(c), fill="black", font=fb if i == 0 else f)
            xx += w * escala
        y += alto_f
    d.text((15 * escala, y + 8 * escala), "El tramo 1 no tiene puente. Aprobado en la reunión técnica del 27/11/2026.", fill="black", font=f)
    d.text((15 * escala, y + 8 * escala + alto_f), AVISO, fill=(200, 30, 30), font=fuente(10 * escala))
    im = im.rotate(1.1, expand=True, fillcolor=(120, 96, 70)).filter(ImageFilter.GaussianBlur(0.8))
    fondo = Image.new("RGB", (im.width + 120, im.height + 150), (124, 100, 74))
    fondo.paste(im, (60, 75))
    fondo = fondo.resize((fondo.width * 3 // 4, fondo.height * 3 // 4), Image.LANCZOS).quantize(96).convert("RGB")
    fondo.save(SALIDA / "06_Foto_cronograma_fisico.png", optimize=True)


# ================================================================== 07 resolución y carta de compromiso (PDF escaneado)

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
    return im.rotate(0.8, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))


def doc07():
    doc, ent, comp = COMPROMISO
    p1 = ["GOBIERNO REGIONAL DE SAN MARTÍN", RESOLUCION.upper(), "Moyobamba, 18 de noviembre de 2026", "",
          "VISTO el informe de la Gerencia Regional de Infraestructura sobre la recuperación de la",
          "carretera departamental SM-105, tramo Emp. PE-5N (Cacatachi) – Rumisapa – Lamas;", "", "SE RESUELVE:", "",
          "Artículo 1.- Priorizar el proyecto en la programación multianual de inversiones 2027-2029,",
          "dentro del programa de conectividad vial departamental.", "",
          "Artículo 2.- Financiar la inversión con dos fuentes: RECURSOS ORDINARIOS (60 %) y",
          "RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO (40 %, endeudamiento interno",
          "con el Banco de la Nación). No se usarán recursos determinados ni donaciones.", "",
          "Artículo 3.- Ejecutar la obra por ADMINISTRACIÓN INDIRECTA – POR CONTRATA",
          "(licitación pública). Se descarta la modalidad de obras por impuestos, porque ninguna",
          "empresa privada presentó carta de interés.", "",
          "Artículo 4.- Encargar la ejecución a la Dirección Regional de Transportes y",
          "Comunicaciones San Martín (DRTC-SM), como Unidad Ejecutora de Inversiones.", "",
          "Regístrese, comuníquese y cúmplase.", "", "(firma y sello) Gobernador Regional de San Martín"]
    p2 = [doc.upper(), "Moyobamba, 25 de noviembre de 2026", "",
          "El Gobernador Regional de San Martín DECLARA Y SE COMPROMETE a lo siguiente:", "",
          "1. La operación y el mantenimiento de la carretera SM-105 recuperada estarán a cargo de la",
          "   Dirección Regional de Transportes y Comunicaciones San Martín (DRTC-SM), que es",
          "   también la Unidad Ejecutora de Inversiones del proyecto.", "",
          "2. Compromiso: asumir con su presupuesto institucional el mantenimiento rutinario anual",
          "   y el periódico cada 3 años, desde la recepción de la obra.", "",
          "3. El mantenimiento rutinario se contratará con microempresas de la zona y el periódico",
          "   por licitación; ambos se financiarán con recursos ordinarios.", "",
          "NOTA: la Municipalidad Provincial de Lamas, con el Oficio N° 212-2026-MPL/A, anunció",
          "que más adelante propondrá un convenio de apoyo para la limpieza de cunetas. A la",
          "fecha ese convenio NO se ha suscrito.", "",
          "(firma y sello) Gobernador Regional de San Martín – Director Regional de la DRTC-SM"]
    c = canvas.Canvas(str(SALIDA / "07_Resolucion_y_Carta_de_Compromiso_ESCANEADO.pdf"), pagesize=A4)
    for lineas in (p1, p2):
        c.drawImage(ImageReader(pagina_escaneada(lineas)), 0, 0, width=A4[0], height=A4[1])
        c.showPage()
    c.save()


# ================================================================== 08 fe de erratas (TXT)

def doc08():
    (SALIDA / "08_Fe_de_erratas.txt").write_text(f"""De: {UF_RESPONSABLE} <estudios@regionsanmartin.example>
Para: Equipo formulador
Fecha: 5 de diciembre de 2026
Asunto: FE DE ERRATAS - conteo vehicular (02) y presupuesto del tramo 2 (03)

{AVISO}

Estimados:

Al revisar los anexos se encontraron dos errores de digitación. Valen las correcciones siguientes:

1. Conteo vehicular (archivo 02), fila C.Rural (Combi), columna Sábado.
   DICE:       {CONTEO_SABADO_COMBI_DICE} vehículos
   DEBE DECIR: {CONTEO['C.Rural (Combi)'][5]} vehículos
   (se omitió un dígito; el IMD de {miles(IMD_TOTAL)} veh/día del estudio de tráfico ya usa el dato correcto)

2. Presupuesto (archivo 03), hoja «Tramo 2», fila Puente (reparación), columna «Cantidad (dimensión)».
   DICE:       {PUENTE_M_DICE} m
   DEBE DECIR: {PUENTE['m']} m
   (se invirtieron las cifras; el costo de la fila, S/ {miles(ALT['puente'], 2)}, y los totales del presupuesto ya usan los {PUENTE['m']} m)

Los demás datos de los documentos se mantienen.

Saludos,
{UF_RESPONSABLE}
Responsable de la Unidad Formuladora - {ENTIDAD}
""", encoding="utf-8")


# ================================================================== LEEME

def leeme():
    c = ALT
    ev = (f"VAN social S/ {miles(EVAL['van'], 2)}, B/C {EVAL['bc']:.4f}, TIR {EVAL['tir'] * 100:.2f} % (clave «final» de esperado.json, "
          "comprobado con verificar_caso_lamas.py)" if EVAL["van"] is not None else "VAN, B/C y TIR: sin calcular todavía")
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: Carretera departamental SM-105 Cacatachi – Rumisapa – Lamas (Gobierno Regional de San Martín). Recuperación de
      {LONGITUD} km de pavimento flexible en la selva, en 2 tramos, con la reparación de un puente de {PUENTE['m']} m en el tramo 2,
      una sola alternativa, vía alterna con tráfico desviado e IMDA con proyecto al año 0 de {miles(IMDA_CP0)} veh/día
      (beneficio-costo, hoja E1, horizonte de {HORIZONTE} años).
Plantilla: FTE Carreteras Interurbanas (fte-mtc-carreteras). Sube los 8 archivos de esta carpeta (no este LEEME ni
           esperado.json) a una ficha nueva de ese formato.

Archivos:
  01 DOCX            Informe de formulación: datos generales y programa, institucionalidad, ubicación, vía y tramos,
                     población, causas y efectos, COV, alternativa única y su sustento, análisis técnico, normas,
                     documentos a gestionar, horizonte, metodología, competencia y resultado.
  02 CSV             Conteo vehicular de 7 días por tipo de vehículo (estación E-1).
  03 XLSX            Presupuesto por tramos (hojas «Tramo 1» y «Tramo 2»), resumen de la inversión y mantenimiento por km.
  04 PDF con texto   Estudio de tráfico y diseño vial: estación, FCE, tráfico generado, vía alterna y tráfico desviado
                     por año, parámetros de la hoja E1, características sin y con proyecto (hoja B) y ejes equivalentes.
  05 PPTX            Taller: involucrados, sección típica, desastres y peligros, clasificación e impactos ambientales.
  06 PNG             Foto del cronograma de ejecución física por bimestre (el dato SOLO está en la imagen).
  07 PDF ESCANEADO   Resolución (fuentes de financiamiento, modalidad, UEI) y carta de compromiso de O&M.
  08 TXT             Fe de erratas: conteo del sábado de combis (02) y longitud del puente (03).

Conflictos puestos a propósito (deben salir como conflicto, con las dos opciones):
  1. Costo de operación vehicular sin proyecto (9.1, F144): {miles(COV_SIN_INFORME)} en el informe 01 vs {miles(COV_SIN_ESTUDIO)} en el estudio 04.
  2. Ancho de berma con proyecto (hoja B, D28): {BERMA_CON_ESTUDIO} m en el estudio 04 vs {BERMA_CON_PPT} m en la presentación 05.

Fe de erratas (vale la corrección, no es conflicto):
  - Conteo del sábado, C.Rural (Combi) (A2.Demanda H21): {CONTEO['C.Rural (Combi)'][5]} (el CSV 02 dice {CONTEO_SABADO_COMBI_DICE}).
  - Longitud del puente del tramo 2 (C. Costos H30): {PUENTE['m']} m (el Excel 03 dice {PUENTE_M_DICE}).

Datos que no están en los documentos (la celda debe quedar vacía):
  - Responsable de la OPMI (H50): «cargo por designar».
  - Costo de la segunda medida ambiental de funcionamiento (H347): «por definir».

Trampas:
  - Dos tramos con filas distintas: derecho de vía e intersección solo en el tramo 1; protección ribereña y puente solo
    en el tramo 2. Precio unitario DIRECTO por km de la plataforma de cada tramo ({miles(METAS[1][1][6])} y {miles(METAS[2][0][6])}), sin
    cruzarlos ni poner el costo de la fila. El tramo 3 y toda la alternativa 2 (C157, C.4 a C.6, E1.3, E1.4): vacíos.
  - El puente va en metros ({PUENTE['m']}) en la fila «Puente» del tramo 2 (H30), no en km ni en el tramo 1.
  - Una sola alternativa: C157 vacío y B161 con el sustento.
  - Beneficio-costo: D272 = Beneficio/Costo, horizonte {HORIZONTE}; valor residual {VALOR_RESIDUAL} en E1 (E100), no en D1 (D1 queda vacía);
    sin línea de corte (H283 vacío). Recorrido reducido {RECORRIDO_REDUCIDO} km (no los {KM_ALTERNA} km de la vía alterna).
  - Conteo de la estación principal E-1; el IMD de la estación de cobertura E-2 ({miles(IMD_COBERTURA)}) no va en ningún lado.
  - La estación está en Rumisapa (provincia de Lamas), no en el distrito de origen. Origen y destino en provincias distintas.
  - Tráfico generado {TRAFICO_GENERADO} (no 0.15). Tráfico desviado: 5 tipos de vehículo, años 0 a {HORIZONTE}.
  - 15.3 en fracción (0.10, 0.20…), no en 10/20; filas tramo 01 carretera, tramo 02 carretera y tramo 02 puente;
    periodicidad BIMENSUAL (solo sale de la foto 06). Los bimestres sin avance («—») no se juzgan (vacío o 0).
  - La geometría con proyecto es igual a la actual (se conserva el trazo): se llenan las dos columnas de la hoja B.
  - Causas: sin «geometría» (J123). Efectos: sin «acceso de servicios básicos» (J128). Documentos: sin CIRA (ya emitido),
    con PACRI, interferencias y «Otros» (autorización de la ANA).
  - La UEI (DRTC-SM) es la responsable de O&M: 18.2 = SÍ. El oficio de la municipalidad solo anuncia un convenio: no va.
  - Modalidad por contrata (se descartó obras por impuestos). Fuentes: recursos ordinarios y operaciones oficiales de
    crédito (no recursos determinados).
  - Peligros que la presentación no lista: vacíos; Friajes y Huaicos: NO, sin nivel ni medida.

Controles (totales que calcula la ficha):
  costo total S/ {miles(c['total'], 2)} (directo {miles(c['directo'], 2)}: tramo 1 {miles(c['por_tramo'][1], 2)} + tramo 2 {miles(c['por_tramo'][2], 2)};
  indirectos {miles(c['indirecto'], 2)}; otros {miles(c['otros'], 2)}); IMD {miles(IMD_TOTAL)}; IMDA CP0 {miles(IMDA_CP0)}
  (normal {miles(IMD_TOTAL)} + generado {miles(GENERADO_0)} + desviado {miles(DESVIADO_TOTAL_0)}).
  Cronograma financiero 15.2 por bimestre: {', '.join(miles(v, 2) for v in CRONOGRAMA)} = {miles(sum(CRONOGRAMA), 2)}.
  {ev}.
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
    print(f"IMD {IMD_TOTAL}, generado {GENERADO_0}, desviado {DESVIADO_TOTAL_0}, IMDA CP0 {IMDA_CP0}; total {ALT['total']:,.2f} "
          f"(directo {ALT['directo']:,.2f}); cronograma {[round(v, 2) for v in CRONOGRAMA]}")
