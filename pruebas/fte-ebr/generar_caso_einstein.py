"""Séptimo caso de prueba FICTICIO de la FTE EBR: I.E. N° 1181 Albert Einstein, San Juan de Lurigancho, Lima.

Toma como base el ejemplo oficial de llenado del MINEDU (conocimiento/texto/4_EJEMPLO_LENADO_FTE_EBR_MINEDU.txt):
mismo local, códigos, institucionalidad y estructura, con personas, montos y matrícula inventados y cuadrados entre sí.
Distinto de Tinta, Quinua, Soritor, Catacaos, Utco y Cajaruro, para recorrer otras ramas de la ficha:
  - GOBIERNO NACIONAL: OPMI del MINEDU, UF = Unidad Gerencial de Estudios y Obras del PRONIED, UEI = PRONIED,
    UEP 1253; la UGEL 05 solo asume la operación y el mantenimiento (18.4);
  - urbano, Lima Metropolitana (costa, 212 msnm); MEJORAMIENTO (sin ampliación) de PRIMARIA, SECUNDARIA y BÁSICA
    ALTERNATIVA en el mismo local (4 códigos modulares; el CEBA usa de noche las aulas de secundaria);
  - solo brecha de CALIDAD; hoy 3 secciones por grado en un turno; con el proyecto 4 secciones en DOS TURNOS
    (2 aulas por grado); se demuele todo, salvo un bloque de SS.HH. que se REMODELA (naturaleza 3 en el Anexo 2);
  - predio INSCRITO a favor del MINEDU (partida, Margesí), con diferencia de área registral / topográfica
    (rectificación a cargo de la DISAFIL) y disponibilidad física;
  - expediente técnico y obra POR CONTRATA; FTE por administración directa (la propia UF); recursos ordinarios;
  - alternativa única; gastos generales en SOLES y utilidad en % (obras, contingencia y mobiliario);
    periodos en TRIMESTRES; costo de control concurrente.

Formatos variados a propósito:
  - 01 PDF con texto (resumen ejecutivo y diagnóstico general) + logo decorativo;
  - 02 CSV exportado del SIAGIE: una fila por SECCIÓN (también las del CEBA, turno noche);
  - 03 WORD: estudio de mercado y planteamiento; el TAMAÑO DE SECUNDARIA (15.1) solo está en una IMAGEN pegada;
  - 04 PPTX: propuesta técnica, costos, plazos, O&M, riesgos, ejecución y responsables (tablas de PowerPoint);
  - 05 JPG: foto de celular del informe de evaluación de riesgo (peligros: solo ahí);
  - 06 PDF TOTALMENTE ESCANEADO: partida registral + informe de saneamiento físico legal (predio: solo ahí);
  - 07 PDF con texto: diagnóstico de infraestructura, terreno, suelos y servicios (con un área del terreno ERRADA);
  - 08 XLSX: anexos (costos unitarios, edificaciones, ambientes, exteriores, presupuesto, mobiliario, evaluación,
    cronograma);
  - 09 TXT: correo con la FE DE ERRATAS del área del terreno del 07;
  - 10 PDF TOTALMENTE ESCANEADO: acta de compromiso de operación y mantenimiento de la UGEL 05.
Trae conflictos (matrícula de primaria, fecha de inicio, número de partida), una fe de erratas y trampas: LEEME.txt.

El código de local 325221 es real (Padron_web: I.E. 1181 ALBERT EINSTEIN, Primaria 0339697, Secundaria 0556449,
Básica Alternativa Inicial e Intermedio 0556647 y Avanzado 0607598, San Juan de Lurigancho, Lima) para que las
fórmulas de la ficha completen ubigeo, I.E. y códigos modulares; lo demás es inventado.
Uso:  <venv>/bin/python pruebas/fte-ebr/generar_caso_einstein.py  ->  pruebas/fte-ebr/caso-einstein/
"""
import csv
import io
import math
import random
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

try:
    import pymupdf as fitz  # PyMuPDF
except ImportError:  # versiones antiguas
    import fitz
import openpyxl
from docx import Document
from docx.shared import Cm, Pt
from openpyxl.styles import Font
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from pptx import Presentation
from pptx.util import Cm as PCm
from pptx.util import Pt as PPt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-einstein"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE EBR (no es un documento oficial)"
IE = "I.E. N° 1181 Albert Einstein"
PIE = "I.E. N° 1181 Albert Einstein - AA.HH. Las Flores, San Juan de Lurigancho, Lima"
PROYECTO = ("MEJORAMIENTO DEL SERVICIO EDUCATIVO DE PRIMARIA, SECUNDARIA Y BÁSICA ALTERNATIVA DE LA INSTITUCIÓN "
            "EDUCATIVA 1181 ALBERT EINSTEIN EN EL DISTRITO DE SAN JUAN DE LURIGANCHO, PROVINCIA DE LIMA, "
            "DEPARTAMENTO DE LIMA")
COD_LOCAL = "325221"
# Orden del padrón (ítems 1 a 4 de 5.3): EBA inicial-intermedio, primaria, EBA avanzado, secundaria
COD_MOD = [("0556647", "Básica Alternativa - Inicial e Intermedio"), ("0339697", "Primaria"),
           ("0607598", "Básica Alternativa - Avanzado"), ("0556449", "Secundaria")]
ALTITUD = 212
UBIGEO = "150132"
LAT, LON = -12.00556, -77.01421
GRUPO_FUNCIONAL = "0105 Educación Secundaria"
UEP = "1253 - ME - Programa Nacional de Infraestructura Educativa"
INSTITUCIONES = [  # (unidad, nivel de gobierno, entidad, nombre, responsable ficticio)
    ("OPMI", "Gobierno Nacional", "Ministerio de Educación",
     "Oficina de Programación Multianual de Inversiones (OPMI) del Ministerio de Educación",
     "Econ. Gustavo Adolfo Medina Salazar"),
    ("UF", "Gobierno Nacional", "Ministerio de Educación", "Unidad Gerencial de Estudios y Obras - PRONIED",
     "Arq. Sandra Patricia Olivares Huertas"),
    ("UEI", "Gobierno Nacional", "Ministerio de Educación", "Programa Nacional de Infraestructura Educativa - PRONIED",
     "Ing. Ricardo Manuel Castañeda Ibarra"),
]
BRECHAS = [  # (servicio, indicador, valor %, contribución) - PMI 2027-2029, espacio geográfico Nacional, año base 2024
    ("Educación Primaria", "primaria", 89.75, 1),
    ("Educación Secundaria", "secundaria", 84.48, 1),
    ("Educación Básica Alternativa", "básica alternativa", 89.54, 2),
]
ESPACIO_BRECHA, ANIO_BRECHA = "Nacional", 2024
LOCALIDADES = ["AA.HH. Las Flores de Primavera", "Canto Chico", "AA.HH. 15 de Enero", "AA.HH. Santa Rosa de Lima"]
POB_DISTRITO = 1_038_495  # censo 2017 (dato del ejemplo oficial)
random.seed(325221)


def redondear(x, n=2):
    """ROUND de Excel (mitad hacia arriba), para cuadrar con las fórmulas de la plantilla."""
    return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


# ---------------------------------------------------------------- matrícula, demanda y tamaño
ANIOS_HIST = [2021, 2022, 2023, 2024, 2025]
GRADOS_PRI = ["1er Grado", "2do Grado", "3er Grado", "4to Grado", "5to Grado", "6to Grado"]
GRADOS_SEC = ["1er Grado", "2do Grado", "3er Grado", "4to Grado", "5to Grado"]
MAT_PRI = {  # SIAGIE, corte al 31/10 (3 secciones por grado, turno mañana)
    "1er Grado": [104, 107, 109, 111, 112], "2do Grado": [103, 105, 108, 109, 110],
    "3er Grado": [101, 104, 106, 108, 109], "4to Grado": [100, 102, 105, 106, 108],
    "5to Grado": [98, 101, 103, 105, 106], "6to Grado": [97, 99, 102, 104, 105],
}
MAT_SEC = {  # 3 secciones por grado, turno tarde
    "1er Grado": [102, 106, 108, 111, 113], "2do Grado": [100, 103, 106, 108, 110],
    "3er Grado": [98, 101, 104, 106, 108], "4to Grado": [96, 99, 102, 104, 106],
    "5to Grado": [95, 97, 100, 103, 105],
}
MAT_EBA = [  # (código modular, ciclo o grado, matrícula 2021-2025, secciones) - CEBA, turno noche
    ("0556647", "Ciclo Inicial", [30, 28, 27, 29, 28], 1),
    ("0556647", "Ciclo Intermedio", [38, 36, 37, 35, 36], 1),
    ("0607598", "Ciclo Avanzado 1er Grado", [55, 57, 56, 58, 58], 2),
    ("0607598", "Ciclo Avanzado 2do Grado", [52, 53, 55, 54, 54], 2),
    ("0607598", "Ciclo Avanzado 3er Grado", [49, 50, 48, 51, 50], 2),
    ("0607598", "Ciclo Avanzado 4to Grado", [47, 48, 49, 47, 49], 2),
]
SECC_HOY = 3  # secciones (y aulas) por grado hoy, en primaria y en secundaria
TASA = 0.004
HORIZONTE = 10
MAX_AULA = 30  # RVM 208-2019-MINEDU
TURNO_MANANA = 2  # con el proyecto: 2 secciones por grado en la mañana y 2 en la tarde
OFERTA_OPT = 0  # todas las aulas existentes se demuelen
PRI_2025 = sum(v[-1] for v in MAT_PRI.values())
SEC_2025 = sum(v[-1] for v in MAT_SEC.values())
EBA_2025 = sum(v[-1] for _, _, v, _ in MAT_EBA)
SECC_EBA = sum(s for *_, s in MAT_EBA)
TOTAL_2025 = PRI_2025 + SEC_2025 + EBA_2025
PRI_NOMINA = 662  # doc 01 (nómina de marzo) frente a PRI_2025 del SIAGIE: conflicto a propósito
TOTAL_NOMINA = PRI_NOMINA + SEC_2025 + EBA_2025


def proyectar(m):
    return [redondear(m * (1 + TASA) ** t, 0) for t in range(HORIZONTE + 1)]


PROY_PRI = {g: [int(x) for x in proyectar(MAT_PRI[g][-1])] for g in GRADOS_PRI}
PROY_SEC = {g: [int(x) for x in proyectar(MAT_SEC[g][-1])] for g in GRADOS_SEC}
# La ficha calcula las secciones con ROUND(demanda del último periodo / máximo): se cuidó que dé lo mismo que el techo
SECC_PRI = {g: int(redondear(PROY_PRI[g][-1] / MAX_AULA, 0)) for g in GRADOS_PRI}
SECC_SEC = {g: int(redondear(PROY_SEC[g][-1] / MAX_AULA, 0)) for g in GRADOS_SEC}
assert all(s == math.ceil(max(PROY_PRI[g]) / MAX_AULA) for g, s in SECC_PRI.items())
assert all(s == math.ceil(max(PROY_SEC[g]) / MAX_AULA) for g, s in SECC_SEC.items())
AULAS_PRI = sum(max(TURNO_MANANA, s - TURNO_MANANA) for s in SECC_PRI.values())
AULAS_SEC = sum(max(TURNO_MANANA, s - TURNO_MANANA) for s in SECC_SEC.values())
EBA_ANUAL = EBA_2025  # supuesto del estudio: la matrícula del CEBA se mantiene constante
BEN = {  # 14.3: último año y suma del horizonte
    "Primaria": (sum(v[-1] for v in PROY_PRI.values()), sum(sum(v[1:]) for v in PROY_PRI.values())),
    "Secundaria": (sum(v[-1] for v in PROY_SEC.values()), sum(sum(v[1:]) for v in PROY_SEC.values())),
    "Básica Alternativa": (EBA_ANUAL, EBA_ANUAL * HORIZONTE),
}
AULAS_HOY = {"Primaria": SECC_HOY * len(GRADOS_PRI), "Secundaria": SECC_HOY * len(GRADOS_SEC)}
_HOY = [v[-1] for v in list(MAT_PRI.values()) + list(MAT_SEC.values())]
POR_AULA_HOY = (min(_HOY) // SECC_HOY, math.ceil(max(_HOY) / SECC_HOY))  # estudiantes por sección hoy

# ---------------------------------------------------------------- diagnóstico del terreno y del predio
AREA_TOPO = 6524.09  # levantamiento topográfico (corregido por la fe de erratas del correo 09)
AREA_TOPO_ERRADA = 6542.09  # lo que dice el 07 (dígitos invertidos)
AREA_UTIL = 6413.04
PERIMETRO = 328.80
UTM_X, UTM_Y = 280762.30, 8672078.77
CAPACIDAD_PORTANTE = 2.5
PROF_EMS = ("Ing. Hugo César Llanos Ferrer", "98745")  # profesional del estudio de suelos (ficticio) y CIP
PARTIDA = "P11094537"  # partida registral (escaneado 06)
PARTIDA_07 = "P11094573"  # el 07 la transcribe mal: conflicto a propósito
AREA_REGISTRAL = 6936.63
PERIMETRO_REGISTRAL = 331.45
MARGESI = 1501320051
ACTIVOS_HOY = [  # (fila 8.2.4, activo, total, no requieren intervención, remodelación, demoler, comentario)
    (289, "Aula de Educación Primaria", 18, 0, 0, 18, "Bloques APAFA 1977-1984; turno mañana"),
    (290, "Aula de Innovación Pedagógica", 1, 0, 0, 1, "Compartida; se cuenta en primaria (más estudiantes)"),
    (292, "Biblioteca Escolar", 1, 0, 0, 1, "Compartida; se cuenta en primaria"),
    (294, "Sala de Usos Múltiples", 1, 0, 0, 1, "Compartida; se cuenta en primaria"),
    (296, "Aula de Educación Secundaria", 15, 0, 0, 15, "Turno tarde; el CEBA usa 10 de ellas en la noche"),
    (298, "Laboratorios y/o Talleres", 1, 0, 0, 1, "Laboratorio de ciencias de secundaria"),
    (303, "Ambiente de Administración y/o Gestión Pedagógica", 4, 0, 0, 4,
     "Dirección, subdirección, secretaría y sala de docentes"),
    (304, "Ambiente de preparación y expendio de alimentos", 1, 0, 0, 1, "Cafetín escolar"),
    (306, "Depósitos", 3, 0, 0, 3, "Depósitos de material y de limpieza"),
    (308, "SS.HH. y/o Vestidores", 10, 0, 4, 6, "4 SS.HH. del bloque INFES 2002 se remodelan; 6 se demuelen"),
]
TOTAL_ACTIVOS_HOY = sum(a[2] for a in ACTIVOS_HOY)

# ---------------------------------------------------------------- programa arquitectónico y costos (Anexos 1, 2, 3)
PRONIED = {  # costo unitario total referencial del PRONIED (S/ por m2): columna E del Anexo 01 de la plantilla
    "Aula de Educación Primaria": 2650, "Aula de Educación Secundaria": 2650, "Aula de Innovación Pedagógica": 2950,
    "Laboratorios y/o Talleres": 2980, "Biblioteca Escolar": 2950, "Sala de Usos Múltiples": 2950,
    "Espacios de circulación interior": 2650, "Espacios de circulación interior (escalera)": 3940,
    "Ambiente de Administración y/o Gestión Pedagógica": 2950, "Ambiente de preparación y expendio de alimentos": 4750,
    "Ambientes de Servicios Generales": 2980, "Depósito": 2980, "SS.HH. y/o vestidores (SS.HH.)": 5000,
}
AJUSTE_CU = 0.03  # la UF actualiza los referenciales del PRONIED en +3 % (como el ejemplo oficial)
FECHA_CU = "15/09/2026"
GG_A1, UT_A1, IGV = 0.10, 0.10, 0.18  # % de costos indirectos del Anexo 01 (para pasar el CU total a directo)
CU_TOTAL = {a: redondear(v * (1 + AJUSTE_CU)) for a, v in PRONIED.items()}
CU_DIRECTO = {a: v / (1 + GG_A1 + UT_A1) / (1 + IGV) for a, v in CU_TOTAL.items()}  # sin redondear, como la plantilla
EDIFICACIONES = [  # (N°, nombre, pisos, niveles)
    (1, "Pabellón A - Aulas de primaria", 3, "P"),
    (2, "Pabellón B - Aulas de secundaria y laboratorio", 3, "S"),
    (3, "Pabellón C - Administración, biblioteca y AIP de primaria", 2, "P/S"),
    (4, "Pabellón D - SUM, cafetín y servicios generales", 1, "P/S"),
    (5, "Bloque E - SS.HH. existentes INFES 2002 (remodelación)", 1, "P/S"),
]
M2_AULA_PRI, M2_AULA_SEC = 58, 60
AMBIENTES = []  # (edificación, piso, naturaleza, nombre, m2, activo, niveles)
_n = 0
for _p in (1, 2, 3):
    for _ in range(AULAS_PRI // 3):
        _n += 1
        AMBIENTES.append((1, _p, "1", f"Aula de primaria {_n:02d}", M2_AULA_PRI, "Aula de Educación Primaria", "P"))
    AMBIENTES.append((1, _p, "1", f"Corredor del pabellón A, piso {_p}", 62, "Espacios de circulación interior", "P"))
AMBIENTES += [
    (1, 1, "1", "Escalera de evacuación del pabellón A", 34, "Espacios de circulación interior (escalera)", "P"),
    (1, 1, "1", "SS.HH. de estudiantes de primaria", 42, "SS.HH. y/o vestidores (SS.HH.)", "P"),
]
_n = 0
for _p, _k in ((1, 3), (2, 4), (3, 3)):
    for _ in range(_k):
        _n += 1
        AMBIENTES.append((2, _p, "1", f"Aula de secundaria {_n:02d}", M2_AULA_SEC, "Aula de Educación Secundaria", "S"))
    AMBIENTES.append((2, _p, "1", f"Corredor del pabellón B, piso {_p}", 64, "Espacios de circulación interior", "S"))
assert _n == AULAS_SEC
AMBIENTES += [
    (2, 1, "1", "Laboratorio de ciencias", 96, "Laboratorios y/o Talleres", "S"),
    (2, 1, "1", "Escalera de evacuación del pabellón B", 34, "Espacios de circulación interior (escalera)", "S"),
    (2, 1, "1", "SS.HH. de estudiantes de secundaria", 42, "SS.HH. y/o vestidores (SS.HH.)", "S"),
    (2, 3, "1", "AIP de secundaria", 72, "Aula de Innovación Pedagógica", "S"),
    (3, 1, "1", "Dirección, subdirección y secretaría", 68, "Ambiente de Administración y/o Gestión Pedagógica", "P/S"),
    (3, 1, "1", "Sala de docentes", 52, "Ambiente de Administración y/o Gestión Pedagógica", "P/S"),
    (3, 1, "1", "Tópico y psicología", 28, "Ambiente de Administración y/o Gestión Pedagógica", "P/S"),
    (3, 1, "1", "Depósito de material educativo", 18, "Depósito", "P/S"),
    (3, 1, "1", "Escalera del pabellón C", 30, "Espacios de circulación interior (escalera)", "P/S"),
    (3, 1, "1", "SS.HH. de docentes y administrativos", 20, "SS.HH. y/o vestidores (SS.HH.)", "P/S"),
    (3, 2, "1", "Biblioteca escolar", 120, "Biblioteca Escolar", "P/S"),
    (3, 2, "1", "AIP de primaria", 72, "Aula de Innovación Pedagógica", "P"),
    (3, 2, "1", "Corredor del pabellón C, piso 2", 36, "Espacios de circulación interior", "P/S"),
    (4, 1, "1", "Sala de usos múltiples", 190, "Sala de Usos Múltiples", "P/S"),
    (4, 1, "1", "Cocina y cafetín escolar", 64, "Ambiente de preparación y expendio de alimentos", "P/S"),
    (4, 1, "1", "Depósito de alimentos", 12, "Depósito", "P/S"),
    (4, 1, "1", "Guardianía, cuarto de limpieza y cuarto de bombas", 34, "Ambientes de Servicios Generales", "P/S"),
]
SSHH_REMODELADOS = 4
for _i in range(SSHH_REMODELADOS):
    AMBIENTES.append((5, 1, "3", f"SS.HH. existente {_i + 1} del bloque INFES", 26, "SS.HH. y/o vestidores (SS.HH.)", "P/S"))
EXTERIORES = [  # (nombre, unidad, metrado, CU directo, activo del Anexo 02)
    ("Cerco perimétrico de albañilería confinada con portada de ingreso", "ml", PERIMETRO, 540, "Cercos y/o Portadas"),
    ("Losa deportiva multiusos con cobertura metálica y graderías", "m2", 640, 395,
     "Espacios Deportivos - con cobertura"),
    ("Patio de formación, veredas y rampas de concreto", "m2", 1480, 138, "Espacios Exteriores"),
    ("Áreas verdes, jardineras y biohuerto", "m2", 610, 52, "Espacios Exteriores"),
    ("Redes exteriores de agua, desagüe y drenaje pluvial", "glb", 1, 186500,
     "Instalaciones exteriores de Servicios Básicos"),
    ("Redes exteriores eléctricas, de datos y pozo a tierra", "glb", 1, 148200,
     "Instalaciones exteriores de Servicios Básicos"),
    ("Cisterna de 60 m3 con equipo de bombeo y tanque elevado", "und", 1, 112400,
     "Instalaciones exteriores de Servicios Básicos"),
]
PROVISIONALES = [  # (nombre, unidad, metrado, CU directo) - naturaleza 1, tipo de activo «otros»
    ("Cartel de obra de 7.20 x 3.60 m", "und", 1, 4850),
    ("Almacén, oficinas y caseta de guardianía provisionales", "glb", 1, 39800),
    ("Demoliciones de los bloques existentes y eliminación de desmonte", "glb", 1, 286400),
    ("Trazo, nivelación y replanteo", "m2", 3150, 2.4),
    ("Seguridad y salud en obra", "glb", 1, 98600),
    ("Mitigación de impactos ambientales", "glb", 1, 26500),
]
CONTINGENCIA = [  # (nombre, cantidad, unidad física, metrado, unidad de medida, CU directo)
    ("Aulas provisionales prefabricadas (alquiler, montaje y desmontaje)", 18, "amb", 1008, "m2", 430),
    ("SS.HH. provisionales prefabricados", 4, "amb", 48, "m2", 1180),
    ("Cerco provisional entre la obra y las aulas provisionales", 1, "est", 185, "ml", 96),
    ("Traslado e instalación del mobiliario en las aulas provisionales", 1, "glb", 1, "glb", 18500),
]
MOB_EQ = [  # (tipo de ambiente, artículo, ¿estratégico?, M/E, n° ambientes, cantidad por ambiente, precio con IGV)
    ("Aula de Educación Primaria", "Mesa unipersonal para primaria", "Si", "M", AULAS_PRI, 30, 285),
    ("Aula de Educación Primaria", "Silla unipersonal para primaria", "Si", "M", AULAS_PRI, 30, 145),
    ("Aula de Educación Primaria", "Pizarra acrílica de 3.60 x 1.20 m", "Si", "M", AULAS_PRI, 1, 620),
    ("Aula de Educación Primaria", "Escritorio y silla para el docente", "Si", "M", AULAS_PRI, 1, 890),
    ("Aula de Educación Primaria", "Proyector multimedia con ecran", "Si", "E", AULAS_PRI, 1, 3150),
    ("Aula de Educación Secundaria", "Mesa unipersonal para secundaria", "Si", "M", AULAS_SEC, 30, 310),
    ("Aula de Educación Secundaria", "Silla unipersonal para secundaria", "Si", "M", AULAS_SEC, 30, 160),
    ("Aula de Educación Secundaria", "Pizarra acrílica de 3.60 x 1.20 m", "Si", "M", AULAS_SEC, 1, 620),
    ("Aula de Educación Secundaria", "Escritorio y silla para el docente", "Si", "M", AULAS_SEC, 1, 890),
    ("Aula de Educación Secundaria", "Proyector multimedia con ecran", "Si", "E", AULAS_SEC, 1, 3150),
    ("Aula de Innovación Pedagógica", "Mesa para computadora", "Si", "M", 2, 30, 420),
    ("Aula de Innovación Pedagógica", "Computadora de escritorio", "Si", "E", 2, 30, 3600),
    ("Laboratorio", "Mesa de laboratorio con poza", "Si", "M", 1, 8, 4200),
    ("Laboratorio", "Banco de laboratorio", "Si", "M", 1, 32, 210),
    ("Laboratorio", "Kit de ciencias con microscopios", "Si", "E", 1, 1, 28500),
    ("Cocina", "Cocina industrial de 3 hornillas", "Si", "E", 1, 1, 3400),
    ("Cocina", "Mesa de trabajo de acero inoxidable", "Si", "M", 1, 2, 1950),
    ("Otros Espacios", "Estantería metálica para biblioteca", "No", "M", 1, 12, 980),
    ("Otros Espacios", "Juego de mesa y 6 sillas de lectura", "No", "M", 1, 10, 1650),
    ("Otros Espacios", "Silla apilable para el SUM", "No", "M", 1, 200, 95),
    ("Otros Espacios", "Equipo de sonido para el SUM", "No", "E", 1, 1, 6800),
    ("Otros Espacios", "Escritorios, archivadores y sillas de dirección", "No", "M", 1, 1, 14500),
    ("Otros Espacios", "Computadoras e impresoras de dirección", "No", "E", 1, 1, 16800),
]
KITS = {  # Anexo 03, cantidad de kits (celdas I40-I52 y I59-I71)
    "Kit de Mobiliario de Aula de Educación Primaria": AULAS_PRI,
    "Kit de Mobiliario de Aula de Educación Secundaria": AULAS_SEC,
    "Kit de Mobiliario de Aula de Innovación Pedagógica": 2,
    "Kit de Mobiliario de Laboratorio": 1,
    "Kit de Mobiliario de Cocina": 1,
    "Kit de Mobiliario de Otros Espacios": 3,  # biblioteca, SUM y dirección
    "Kit de Equipamiento de Aula de Educación Primaria": AULAS_PRI,
    "Kit de Equipamiento de Aula de Educación Secundaria": AULAS_SEC,
    "Kit de Equipamiento de Aula de Innovación Pedagógica": 2,
    "Kit de Equipamiento de Laboratorio": 1,
    "Kit de Equipamiento de Cocina": 1,
    "Kit de Equipamiento de Otros Espacios": 2,  # SUM y dirección
}
TRANSPORTE = 0.03  # transporte y embalaje (Lima)

# Costos como los calcula la plantilla (Anexo 02: O = ROUND(m2 x CU directo / naturaleza); paso 6 repartido por área)
O_AMB = [redondear(m2 * CU_DIRECTO[act] / int(nat)) for _, _, nat, _, m2, act, _ in AMBIENTES]
CD_EDIF = round(sum(O_AMB), 2)
CD_PROV = redondear(sum(redondear(q * cu) for _, _, q, cu in PROVISIONALES))
_AREA = sum(a[4] for a in AMBIENTES)
CD_EDIF_ACUM = round(sum(redondear(o + a[4] / _AREA * CD_PROV) for o, a in zip(O_AMB, AMBIENTES)), 2)
_EXT_POR_ACTIVO = {}
for _nom, _um, _q, _cu, _act in EXTERIORES:
    _EXT_POR_ACTIVO[_act] = _EXT_POR_ACTIVO.get(_act, 0) + redondear(_q * _cu)
CD_EXT = round(sum(redondear(v) for v in _EXT_POR_ACTIVO.values()), 2)
CD_INFRA = redondear(CD_EDIF_ACUM + CD_EXT)
GG_INFRA = round(CD_INFRA * 0.064 / 1000) * 1000.0  # gastos generales de obra: monto en soles (Anexo 02, J728)
UT_INFRA = 0.10
CD_CONT = round(sum(redondear(m * cu) for _, _, _, m, _, cu in CONTINGENCIA), 2)
GG_CONT, UT_CONT = 21_500.0, 0.05
L_MOB = [redondear(n * q * pu * (1 + TRANSPORTE) / 1.18) for *_, n, q, pu in MOB_EQ]
CD_MOB = round(sum(v for v, f in zip(L_MOB, MOB_EQ) if f[3] == "M"), 2)
CD_EQ = round(sum(v for v, f in zip(L_MOB, MOB_EQ) if f[3] == "E"), 2)
CD_ME = redondear(CD_MOB + CD_EQ)
GG_ME, UT_ME = 48_600.0, 0.10


def componente(cd, gg, ut, u_redondeada=False):
    """Bloques de 16.1: CD + GG (monto) + utilidad (% del CD) + IGV, con los redondeos de la ficha."""
    u = redondear(ut * cd) if u_redondeada else ut * cd
    sub = cd + gg + u
    igv = redondear(IGV * sub)
    return dict(cd=cd, gg=gg, u=redondear(u), sub=redondear(sub), igv=igv, total=redondear(sub + igv))


INFRA = componente(CD_INFRA, GG_INFRA, UT_INFRA)
CONT = componente(CD_CONT, GG_CONT, UT_CONT)
MOBEQ = componente(CD_ME, GG_ME, UT_ME, u_redondeada=True)
METAS = redondear(INFRA["total"] + CONT["total"] + MOBEQ["total"])
P_OTROS = {"gestion": 0.0135, "et": 0.031, "sup": 0.067, "liq": 0.002}  # % del costo de metas físicas
OTROS = {k: redondear(METAS * p) for k, p in P_OTROS.items()}
VIABLE = redondear(METAS + sum(OTROS.values()))
P_CCC = 0.01
CCC = redondear(VIABLE * P_CCC)
TOTAL = redondear(VIABLE + CCC)
FC_INV, FC_OM, VR, TSD = 0.79, 0.75, 0.10, 0.08
VACS = redondear(TOTAL * FC_INV)
OP_SIN, MANT_SIN = 2_412_600.0, 12_800.0
OP_CON = 2_436_900.0
MANT_CON = redondear(0.012 * INFRA["total"] + 0.03 * MOBEQ["total"])

# ---------------------------------------------------------------- plazos, cronograma y ejecución
FASES_ET = [("Contratación del expediente técnico", 3), ("Elaboración del expediente técnico", 6),
            ("Revisión y aprobación del expediente técnico", 2)]
FASES_OBRA = [("Contratación de la ejecución de la obra", 3), ("Ejecución de la obra", 14),
              ("Recepción y liquidación de la obra", 2)]
MESES = sum(m for _, m in FASES_ET + FASES_OBRA)
TRIMESTRES = math.ceil(MESES / 3)
assert TRIMESTRES <= 12
INICIO_PPTX, INICIO_PPTX_FECHA = "abril de 2027", "01/04/2027"  # presentación 04
INICIO_XLSX = "01/05/2027"  # Excel 08: conflicto a propósito
INICIO_OPERACION, INICIO_OPERACION_FECHA = "marzo de 2030", "01/03/2030"
RIESGOS_18_2 = [  # (peligro, ¿afecta?, peligro, vulnerabilidad, riesgo, MRR, ¿en el presupuesto?)
    ("Sismos", "Sí", "Alto", "Alto", "Alto",
     "Diseño sismorresistente según la Norma E.030, juntas sísmicas entre bloques y cimentación según el EMS", "Sí"),
    ("Radiación solar", "Sí", "Alto", "Medio", "Medio",
     "Coberturas con aislamiento térmico, aleros, parasoles y toldos en el patio de formación", "Sí"),
]
PELIGROS = [  # (peligro, ¿existe?, nivel, ¿antecedentes?, año, ¿afectó al local?, ¿mitigable?) - foto 05
    ("Sismos", "Sí", "Alto", "Sí", "2007", "No", "Sí"),
    ("Flujos de lodo (huaycos)", "Sí", "Medio", "No", "-", "No", "Sí"),
    ("Deslizamientos", "Sí", "Bajo", "No", "-", "No", "Sí"),
    ("Radiación solar", "Sí", "Alto", "Sí", "Todos los años", "Sí", "Sí"),
    ("Tsunamis", "No", "-", "-", "-", "-", "-"),
    ("Heladas", "No", "-", "-", "-", "-", "-"),
    ("Friajes", "No", "-", "-", "-", "-", "-"),
    ("Inundaciones", "No", "-", "-", "-", "-", "-"),
]
UGEL = "UGEL 05 San Juan de Lurigancho - El Agustino"
ACTA_OYM = "ACTA DE COMPROMISO N° 018-2026-MINEDU/VMGI-DRELM-UGEL.05"
INVOLUCRADOS = [  # (involucrado, ámbito, entidad, posición, intereses, contribución) - doc 01, en este orden
    ("Estudiantes de primaria, secundaria y del CEBA", "Local", IE, "Beneficiario",
     "Aulas seguras, ventiladas y con mobiliario adecuado", "Asistencia y cuidado de la infraestructura"),
    ("Padres de familia (APAFA)", "Local", "APAFA de la I.E. N° 1181", "Cooperante",
     "Que sus hijos estudien en aulas que no colapsen ante un sismo", "Vigilancia de la obra y faenas de limpieza"),
    ("UGEL 05", "Local", "Dirección Regional de Educación de Lima Metropolitana", "Cooperante",
     "Mejorar las condiciones del servicio educativo", "Operación del servicio: planilla docente y servicios"),
    ("PRONIED", "Nacional", "Ministerio de Educación", "Cooperante",
     "Cerrar la brecha de infraestructura educativa", "Financiamiento, expediente técnico, obra y mantenimiento"),
]
PROFESIONALES = [  # (nombre, DNI, especialidad, colegiatura) - ficticios
    ("Arq. Carmen Rosa Villanueva Ticona", "41258963", "Arquitecta", "CAP 15872"),
    ("Econ. Luis Alberto Quiroz Mendívil", "07418526", "Economista", "CEP 08214"),
    ("Ing. Diana Milagros Espinoza Rojas", "45896321", "Ingeniera Civil", "CIP 142587"),
]


def miles(x):
    return f"{x:,.2f}"


def ent(x):
    return f"{x:,}"


# ---------------------------------------------------------------- utilidades de formato (las del caso Cajaruro)
EST = getSampleStyleSheet()
H1, H2, P = EST["Title"], EST["Heading2"], EST["BodyText"]
H1.fontSize = 15
CAP = EST["Italic"]
CAP.fontSize = 8
DEJAVU = "/usr/share/fonts/truetype/dejavu/"


def fuente(tam, negrita=False):
    nombres = (("arialbd.ttf", "DejaVuSans-Bold.ttf", DEJAVU + "DejaVuSans-Bold.ttf") if negrita else
               ("arial.ttf", "DejaVuSans.ttf", DEJAVU + "DejaVuSans.ttf"))
    for nombre in nombres:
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


def logo():
    img = Image.new("RGB", (220, 220), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, 210, 210], fill=(150, 30, 40))
    d.text((40, 72), "I.E.", fill=(255, 255, 255), font=fuente(40, True))
    d.text((40, 118), "1181", fill=(255, 255, 255), font=fuente(46, True))
    return png(img)


def foto_aulas():
    """Foto sintética de un pabellón de dos pisos con fisuras y tarrajeo desprendido (decorativa)."""
    w, h = 820, 520
    img = Image.new("RGB", (w, h), (186, 200, 214))
    d = ImageDraw.Draw(img)
    d.rectangle([40, 120, 780, 470], fill=(214, 196, 160))
    for x in range(70, 760, 120):
        d.rectangle([x, 160, x + 70, 250], fill=(90, 110, 130))
        d.rectangle([x, 320, x + 70, 420], fill=(90, 110, 130))
    d.rectangle([40, 280, 780, 296], fill=(150, 140, 120))
    x, y = 300, 130
    pts = [(x, y)]
    for _ in range(12):
        x, y = x + random.randint(-14, 18), y + random.randint(10, 24)
        pts.append((x, y))
    d.line(pts, fill=(60, 50, 40), width=4)
    d.polygon([(560, 300), (640, 296), (632, 352), (552, 360)], fill=(160, 150, 140))
    img = Image.blend(img, Image.effect_noise((w, h), 28).convert("RGB"), 0.07).filter(ImageFilter.GaussianBlur(0.8))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=78)
    return out.getvalue()


def render_propuesta():
    """Vista 3D esquemática de los pabellones nuevos (decorativa)."""
    w, h = 1000, 560
    img = Image.new("RGB", (w, h), (232, 240, 248))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 430), (1000, 400), (1000, 560), (0, 560)], fill=(170, 175, 160))
    for x0, pisos, color in ((60, 3, (236, 236, 240)), (400, 3, (240, 232, 220)), (740, 2, (230, 238, 230))):
        for p in range(pisos):
            y1 = 420 - p * 95
            d.rectangle([x0, y1 - 90, x0 + 230, y1], fill=color, outline=(120, 120, 130), width=2)
            for k in range(4):
                d.rectangle([x0 + 18 + k * 54, y1 - 70, x0 + 52 + k * 54, y1 - 25], fill=(120, 160, 200))
        d.polygon([(x0 - 15, 420 - pisos * 95), (x0 + 245, 420 - pisos * 95), (x0 + 230, 410 - pisos * 95 - 18),
                   (x0, 410 - pisos * 95 - 18)], fill=(150, 60, 50))
    d.text((24, 18), "Propuesta: pabellones A (primaria), B (secundaria) y C (administración y biblioteca)",
           fill=(40, 40, 40), font=fuente(22))
    out = io.BytesIO()
    img.filter(ImageFilter.GaussianBlur(0.4)).save(out, "JPEG", quality=82)
    return out.getvalue()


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
        if b == "---":  # salto de página
            story.append(PageBreak())
            continue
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
    """Páginas de un PDF convertidas en fotos escaneadas (JPEG en gris, con ruido y un leve giro)."""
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
    """Foto de celular de una hoja impresa: girada, con sombra, algo borrosa, sobre una mesa."""
    img = Image.open(io.BytesIO(png_pagina)).convert("RGB")
    fondo = Image.new("RGB", (int(img.width * 1.16), int(img.height * 1.09)), (96, 72, 52))
    hoja = img.rotate(-2.2, expand=True, fillcolor=(96, 72, 52), resample=Image.BICUBIC)
    fondo.paste(hoja, ((fondo.width - hoja.width) // 2, (fondo.height - hoja.height) // 2))
    g = Image.linear_gradient("L").rotate(90).resize(fondo.size)
    sombra = g.point(lambda v: min(255, int(v * 1.4 + 50)))
    fondo = Image.composite(fondo, ImageEnhance.Brightness(fondo).enhance(0.72), sombra)
    fondo = ImageEnhance.Color(fondo.filter(ImageFilter.GaussianBlur(0.9))).enhance(0.9)
    fondo.save(destino, quality=72)


def pptx_texto(s, x, y, w, h, texto, tam=14, negrita=False, cursiva=False):
    tf = s.shapes.add_textbox(PCm(x), PCm(y), PCm(w), PCm(h)).text_frame
    tf.word_wrap = True
    for i, linea in enumerate(texto.split("\n")):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.text = linea
        par.font.size, par.font.bold, par.font.italic = PPt(tam), negrita, cursiva
    return tf


def pptx_tabla(s, filas, x, y, w, alto_fila=0.8, tam=11, anchos=None):
    t = s.shapes.add_table(len(filas), len(filas[0]), PCm(x), PCm(y), PCm(w), PCm(alto_fila * len(filas))).table
    if anchos:
        for j, a in enumerate(anchos):
            t.columns[j].width = PCm(a)
    for i, f in enumerate(filas):
        for j, v in enumerate(f):
            celda = t.cell(i, j)
            celda.text = str(v)
            for par in celda.text_frame.paragraphs:
                par.font.size = PPt(tam)
                par.font.bold = i == 0
    return t


def diapositiva(prs, titulo):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # en blanco
    pptx_texto(s, 1.0, 0.3, 31.8, 0.8, AVISO, tam=9, cursiva=True)
    pptx_texto(s, 1.0, 1.1, 31.8, 1.5, titulo, tam=24, negrita=True)
    return s


# ---------------------------------------------------------------- documentos
def doc01():
    pdf("Resumen ejecutivo y diagnóstico general del proyecto",
        f"{IE} - PRONIED - Unidad Gerencial de Estudios y Obras - octubre de 2026", [
            ("img", logo(), 2.0),
            "## 1. Datos generales",
            [["Campo", "Dato"],
             ["Nombre del proyecto", PROYECTO],
             ["Naturaleza de la intervención", "MEJORAMIENTO: se sustituyen los bloques construidos por la APAFA "
              "(1977-1984), que no cumplen la Norma E.030, y se remodela el bloque de SS.HH. de INFES (2002). No se "
              "amplía la cobertura: se atiende a la misma población con aulas seguras, en dos turnos"],
             ["¿Pertenece a un Programa de Inversión?", "No"],
             ["Función / división funcional / grupo funcional",
              f"22 Educación / 047 Educación Básica / {GRUPO_FUNCIONAL}"],
             ["Código de local educativo", f"{COD_LOCAL} (real, del padrón del MINEDU; el resto de datos es ficticio)"],
             ["Servicios educativos y códigos modulares",
              f"Primaria {COD_MOD[1][0]} (turno mañana) · Secundaria {COD_MOD[3][0]} (turno tarde) · CEBA: Básica "
              f"Alternativa Inicial e Intermedio {COD_MOD[0][0]} y Avanzado {COD_MOD[2][0]} (turno noche). Los cuatro "
              "servicios se intervienen con el proyecto"],
             ["Ubicación", f"Jr. Los Ébanos s/n, AA.HH. Las Flores, distrito de San Juan de Lurigancho (UBIGEO "
              f"{UBIGEO}), provincia y departamento de Lima"],
             ["Altitud", f"{ALTITUD} msnm (costa, zona urbana)"],
             ["Coordenadas (WGS84)", f"Latitud {LAT}, Longitud {LON}"]],
            "## 2. Institucionalidad",
            [["Unidad", "Nivel de gobierno", "Entidad", "Nombre", "Responsable"]] +
            [[u, n, e, nom, f"{r} (ficticio)"] for u, n, e, nom, r in INSTITUCIONES] +
            [["UEP", "-", "-", UEP, "-"]],
            f"La operación del servicio educativo y su financiamiento corresponden a la {UGEL} (acta de compromiso en "
            "el archivo 10); el mantenimiento, al programa de mantenimiento del PRONIED.",
            "## 3. Brechas que atiende (PMI 2027-2029 del Sector Educación)",
            [["Servicio", "Tipo de brecha", "Indicador", "Espacio geográfico", "Año base", "Valor (%)",
              "Contribución al cierre (instalaciones)"]] +
            [[s, "Calidad", f"Porcentaje de instalaciones educativas que brindan el servicio de educación {i} en "
              "condiciones inadecuadas", ESPACIO_BRECHA, ANIO_BRECHA, f"{v:.2f}", c] for s, i, v, c in BRECHAS],
            "El proyecto atiende solo la brecha de CALIDAD de los tres servicios; no hay brecha de cobertura que "
            "cerrar (la matrícula se mantiene). La contribución de básica alternativa es 2 porque el CEBA tiene dos "
            "códigos modulares (inicial-intermedio y avanzado).",
            "## 4. Área de estudio y área de influencia",
            [["Ítem", "Localidad / Centro poblado", "Departamento", "Provincia", "Distrito"]] +
            [[i + 1, loc, "Lima", "Lima", "San Juan de Lurigancho"] for i, loc in enumerate(LOCALIDADES)],
            f"El área de influencia está formada por los asentamientos humanos ubicados a menos de 1.5 km del local, "
            f"todos en el distrito de San Juan de Lurigancho ({ent(POB_DISTRITO)} habitantes según el censo 2017), el "
            "más poblado del país. El 59.07 % de la oferta educativa del distrito es pública y el 40.84 % privada; la "
            "tasa de analfabetismo es de 2.1 %. El 79.03 % de las viviendas tiene agua por red pública, el 75.16 % "
            "alcantarillado y el 93.96 % electricidad. Los peligros más relevantes son los sismos (nivel alto) y la "
            "radiación solar.",
            "## 5. Población afectada",
            f"Según la nómina de matrícula de marzo de 2025, la población afectada es de {ent(TOTAL_NOMINA)} "
            f"estudiantes que hoy usan el local: {PRI_NOMINA} de primaria, {SEC_2025} de secundaria y {EBA_2025} del "
            "CEBA (básica alternativa), además de 68 docentes y 9 trabajadores administrativos. Hoy primaria funciona "
            f"en {AULAS_HOY['Primaria']} aulas (3 secciones por grado, turno mañana) y secundaria en "
            f"{AULAS_HOY['Secundaria']} aulas (3 secciones por grado, turno tarde), con {POR_AULA_HOY[0]} a {POR_AULA_HOY[1]} "
            "estudiantes por aula.",
            "## 6. Involucrados",
            [["Involucrado", "Ámbito", "Entidad", "Posición", "Intereses", "Contribución"]] +
            [list(x) for x in INVOLUCRADOS],
            "## 7. Conclusión del diagnóstico",
            "Los bloques de la APAFA no cumplen la Norma E.030 ni los estándares de la RVM 208-2019-MINEDU: se "
            "recomienda su demolición y sustitución. El predio está inscrito a favor del MINEDU (partida y "
            "informe de saneamiento en el archivo 06).",
        ], SALIDA / "01_Resumen_Ejecutivo_y_Diagnostico_IE_1181.pdf")


def repartir(n, k):
    return [n // k + (1 if i < n % k else 0) for i in range(k)]


def doc02_csv():
    with open(SALIDA / "02_SIAGIE_matricula_por_seccion_2021_2025.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow([AVISO])
        w.writerow([f"Reporte de matrícula SIAGIE por sección - corte al 31/10 - código de local {COD_LOCAL}"])
        w.writerow(["Anio", "Cod_local", "Cod_modular", "Nivel_modalidad", "Grado_ciclo", "Seccion", "Turno",
                    "Matriculados", "Hombres", "Mujeres"])
        filas = []
        for i, anio in enumerate(ANIOS_HIST):
            for cod, nivel, mat, grados, turno in ((COD_MOD[1][0], "Primaria", MAT_PRI, GRADOS_PRI, "Mañana"),
                                                   (COD_MOD[3][0], "Secundaria", MAT_SEC, GRADOS_SEC, "Tarde")):
                for g in grados:
                    for sec, n in zip("ABC", repartir(mat[g][i], SECC_HOY)):
                        filas.append([anio, COD_LOCAL, cod, nivel, g, sec, turno, n])
            for cod, ciclo, mat, secc in MAT_EBA:
                nivel = dict(COD_MOD)[cod]
                for sec, n in zip("AB", repartir(mat[i], secc)):
                    filas.append([anio, COD_LOCAL, cod, nivel, ciclo, sec, "Noche", n])
        for fila in filas:
            h = fila[-1] // 2 + random.choice((0, 1))
            w.writerow(fila + [h, fila[-1] - h])


def tamano(proy, secc, grados):
    filas = [["Concepto"] + [g.replace(" Grado", "") for g in grados]]
    filas.append(["Oferta optimizada de aulas"] + [OFERTA_OPT] * len(grados))
    filas.append(["Demanda (N° de estudiantes, año 10)"] + [proy[g][-1] for g in grados])
    filas.append(["Máx. estudiantes por aula"] + [MAX_AULA] * len(grados))
    filas.append(["Nro. de secciones total"] + [secc[g] for g in grados])
    filas.append(["Nro. secciones turno mañana"] + [TURNO_MANANA] * len(grados))
    filas.append(["Nro. secciones turno tarde"] + [secc[g] - TURNO_MANANA for g in grados])
    filas.append(["Cantidad máx. de aulas (requerido)"] + [max(TURNO_MANANA, secc[g] - TURNO_MANANA) for g in grados])
    return filas


def doc03_word():
    """Estudio de mercado y planteamiento en Word; el tamaño de SECUNDARIA (15.1) solo está en una imagen."""
    d = word()
    d.add_heading("Estudio de mercado y planteamiento técnico", level=1)
    d.add_paragraph(f"{IE} - Unidad Gerencial de Estudios y Obras del PRONIED - octubre de 2026")
    d.add_heading("1. Problema, causas y efectos", level=2)
    d.add_paragraph("Problema central: los estudiantes de primaria, secundaria y del CEBA de la I.E. N° 1181 reciben el "
                    "servicio educativo en condiciones inadecuadas (aulas vulnerables a sismos, hacinadas y sin el "
                    "mobiliario ni el equipamiento que exige la norma).")
    word_tabla(d, [["Causa directa", "¿Aplica?"],
                   ["Insuficiente e inadecuada infraestructura educativa", "Sí"],
                   ["Insuficiente e inadecuado mobiliario educativo", "Sí"],
                   ["Insuficiente e inadecuado equipo educativo", "Sí"]])
    word_tabla(d, [["Efecto", "¿Aplica?"],
                   ["Alto riesgo de la integridad física de los alumnos y personal de la IE", "Sí"],
                   ["Bajo nivel del servicio educativo", "Sí"],
                   ["Baja cobertura del servicio educativo", "No (la cobertura no es el problema)"]])
    d.add_heading("2. Objetivo, medios y fines", level=2)
    word_tabla(d, [["Medio fundamental", "¿Aplica?"],
                   ["Infraestructura educativa que cumple con los estándares normativos", "Sí"],
                   ["Mobiliario que cumple con los estándares normativos", "Sí"],
                   ["Equipo que cumple con los estándares normativos", "Sí"]])
    word_tabla(d, [["Fin directo", "¿Aplica?"],
                   ["Seguridad para la integridad física de los alumnos y personal de la IE", "Sí"],
                   ["Incremento del nivel de servicio educativo", "Sí"],
                   ["Incremento en la cobertura del servicio educativo", "No"]])
    d.add_heading("3. Alternativas de solución", level=2)
    d.add_paragraph("Alternativa única: demolición y sustitución de los bloques de la APAFA por tres pabellones de "
                    "concreto armado y un pabellón de un piso, y remodelación del bloque de SS.HH. de INFES. No se "
                    "plantea una segunda alternativa: el área del terreno y la norma técnica (RVM 208-2019-MINEDU) "
                    "solo permiten una configuración técnicamente viable.")
    d.add_heading("4. Fuentes, metodología, parámetros y supuestos de la demanda", level=2)
    d.add_paragraph("Fuentes: SIAGIE (archivo 02, matrícula por sección 2021-2025), ESCALE e INEI (censos 2007 y 2017). "
                    "Metodología: la demanda efectiva por grado es la matrícula 2025 proyectada con la tasa de "
                    "crecimiento intercensal del distrito.")
    d.add_paragraph(f"Parámetros: tasa de crecimiento {TASA * 100:.1f} % anual; horizonte de {HORIZONTE} años; máximo "
                    f"de {MAX_AULA} estudiantes por sección (RVM 208-2019-MINEDU); dos turnos (mañana y tarde) para "
                    "primaria y secundaria; el CEBA funciona en el turno noche en las aulas de secundaria.")
    d.add_paragraph("Supuestos considerados (marcados):")
    word_tabla(d, [["Supuesto", "Marca"],
                   ["La población efectiva vive en el área de influencia", "X"],
                   ["La población del área de influencia presenta las mismas características demográficas que la "
                    "del distrito", "X"],
                   ["La oferta educativa del área de influencia está dada por instituciones públicas y privadas", "X"],
                   ["Otros: la matrícula del CEBA se mantiene constante en el horizonte", "X"]])
    d.add_heading("5. Balance oferta - demanda (estudiantes)", level=2)
    d.add_paragraph("Todas las aulas existentes se demuelen: la oferta optimizada es 0 en todos los grados y periodos.")
    for nivel, proy, grados in (("Primaria", PROY_PRI, GRADOS_PRI), ("Secundaria", PROY_SEC, GRADOS_SEC)):
        d.add_paragraph(f"Educación {nivel}: demanda efectiva por grado (año 0 = 2025)")
        filas = [["Grado / Año"] + [str(t) for t in range(HORIZONTE + 1)]]
        for g in grados:
            filas.append([f"Demanda {g}"] + proy[g])
            filas.append([f"Oferta optimizada {g}"] + [OFERTA_OPT * MAX_AULA] * (HORIZONTE + 1))
        word_tabla(d, filas)
    d.add_heading("6. Beneficiarios directos (unidad de medida: estudiantes)", level=2)
    word_tabla(d, [["Servicio", "Beneficiarios en el último año del horizonte", "Suma de beneficiarios del horizonte"]] +
               [[k, ent(a), ent(b)] for k, (a, b) in BEN.items()])
    d.add_heading("7. Capacidad de producción", level=2)
    word_tabla(d, [["Servicio", "Matriculados hoy (SIAGIE 2025)", "Aulas optimizadas (existentes)",
                    "Máx. por aula", "Aulas y/o secciones con proyecto", "Máx. por aula", "Capacidad con proyecto"],
                   ["Primaria", PRI_2025, OFERTA_OPT, MAX_AULA, sum(SECC_PRI.values()), MAX_AULA,
                    sum(SECC_PRI.values()) * MAX_AULA],
                   ["Secundaria", SEC_2025, OFERTA_OPT, MAX_AULA, sum(SECC_SEC.values()), MAX_AULA,
                    sum(SECC_SEC.values()) * MAX_AULA],
                   ["Básica Alternativa", EBA_2025, OFERTA_OPT, MAX_AULA, SECC_EBA, MAX_AULA, SECC_EBA * MAX_AULA]])
    d.add_paragraph(f"Con el proyecto, primaria tendrá {sum(SECC_PRI.values())} secciones en {AULAS_PRI} aulas y "
                    f"secundaria {sum(SECC_SEC.values())} secciones en {AULAS_SEC} aulas (dos turnos); el CEBA, "
                    f"{SECC_EBA} secciones en el turno noche en las aulas de secundaria.")
    d.add_heading("8. Tamaño: estimación de aulas", level=2)
    d.add_paragraph("Educación Primaria:")
    word_tabla(d, tamano(PROY_PRI, SECC_PRI, GRADOS_PRI))
    d.add_paragraph("Educación Secundaria (cuadro copiado de la hoja de cálculo del estudio):")
    word_imagen(d, tabla_como_imagen("Tamaño - Educación Secundaria (aulas)", tamano(PROY_SEC, SECC_SEC, GRADOS_SEC),
                                     gris=False), 15, "Figura 1. Tamaño de secundaria (captura de la hoja de cálculo).")
    d.add_paragraph("La I.E. no es de Jornada Escolar Completa (JEC): no se calcula demanda de aulas funcionales.")
    d.save(SALIDA / "03_Estudio_de_Mercado_y_Planteamiento.docx")


def doc04_pptx():
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.867), PCm(19.05)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    pptx_texto(s, 1.0, 0.3, 31.8, 0.8, AVISO, tam=9, cursiva=True)
    pptx_texto(s, 2.0, 4.0, 30.0, 6.0, "Propuesta técnica, costos y cronograma\n" + PROYECTO, tam=22, negrita=True)
    pptx_texto(s, 2.0, 12.0, 30.0, 3.0, f"Código de local {COD_LOCAL} · Unidad Gerencial de Estudios y Obras - PRONIED"
               " · noviembre de 2026", tam=14)

    s = diapositiva(prs, "1. Propuesta técnica (alternativa única)")
    n_aip = sum(1 for a in AMBIENTES if a[5] == "Aula de Innovación Pedagógica")
    pptx_texto(s, 1.0, 3.0, 17.0, 14.0,
               f"Con el proyecto:\n- {AULAS_PRI} aulas de primaria nuevas (pabellón A, 3 pisos), dos turnos\n"
               f"- {AULAS_SEC} aulas de secundaria nuevas y laboratorio de ciencias (pabellón B, 3 pisos)\n"
               f"- {n_aip} AIP, biblioteca, administración y tópico (pabellón C)\n"
               "- SUM, cafetín y servicios generales (pabellón D)\n"
               f"- Remodelación de {SSHH_REMODELADOS} SS.HH. del bloque INFES 2002 (bloque E)\n"
               "- Losa deportiva multiusos con cobertura metálica, cerco perimétrico, patio y redes exteriores\n"
               f"- Mobiliario y equipamiento para todos los ambientes (transporte {TRANSPORTE * 100:.0f} %)\n"
               f"- El CEBA ({SECC_EBA} secciones) funciona de noche en las aulas de secundaria", tam=15)
    s.shapes.add_picture(io.BytesIO(render_propuesta()), PCm(18.5), PCm(3.2), width=PCm(14.5))

    s = diapositiva(prs, "2. Costo de inversión a precios de mercado (S/)")
    pptx_tabla(s, [["Componente", "Costo directo", "Gastos generales", "Utilidad", "IGV (18 %)", "Total"],
                   ["Infraestructura (obras civiles)", miles(INFRA["cd"]), miles(INFRA["gg"]),
                    f"{miles(INFRA['u'])} ({UT_INFRA * 100:.0f} %)", miles(INFRA["igv"]), miles(INFRA["total"])],
                   ["Obras de contingencia", miles(CONT["cd"]), miles(CONT["gg"]),
                    f"{miles(CONT['u'])} ({UT_CONT * 100:.0f} %)", miles(CONT["igv"]), miles(CONT["total"])],
                   ["Mobiliario y equipamiento", miles(MOBEQ["cd"]), miles(MOBEQ["gg"]),
                    f"{miles(MOBEQ['u'])} ({UT_ME * 100:.0f} %)", miles(MOBEQ["igv"]), miles(MOBEQ["total"])],
                   ["Costo de inversión de metas físicas", "", "", "", "", miles(METAS)],
                   [f"Gestión del proyecto ({P_OTROS['gestion'] * 100:.2f} %)", "", "", "", "", miles(OTROS["gestion"])],
                   [f"Expediente técnico ({P_OTROS['et'] * 100:.1f} %)", "", "", "", "", miles(OTROS["et"])],
                   [f"Supervisión ({P_OTROS['sup'] * 100:.1f} %)", "", "", "", "", miles(OTROS["sup"])],
                   [f"Liquidación ({P_OTROS['liq'] * 100:.1f} %)", "", "", "", "", miles(OTROS["liq"])],
                   ["Costo de inversión viable", "", "", "", "", miles(VIABLE)],
                   [f"Costo de control concurrente ({P_CCC * 100:.1f} % del costo viable, Ley N° 31358)", "", "", "",
                    "", miles(CCC)],
                   ["COSTO TOTAL DE INVERSIÓN", "", "", "", "", miles(TOTAL)]],
               1.0, 3.0, 31.8, alto_fila=1.1, tam=12, anchos=[10.3, 4.3, 4.3, 4.3, 4.0, 4.6])

    s = diapositiva(prs, "3. Plazos y cronograma")
    pptx_tabla(s, [["Fase", "Duración (meses)"]] + [[f, m] for f, m in FASES_ET + FASES_OBRA] +
               [["Total", MESES]], 1.0, 3.0, 16.0, alto_fila=1.0, tam=13, anchos=[12.0, 4.0])
    pptx_texto(s, 18.0, 3.0, 15.0, 12.0,
               f"Fecha prevista de inicio de la ejecución: {INICIO_PPTX}.\n"
               f"Tipo de periodo del cronograma: trimestres.\nNúmero de periodos: {TRIMESTRES}.\n"
               f"Fecha prevista de inicio de operaciones: {INICIO_OPERACION}.\n"
               f"Horizonte de funcionamiento: {HORIZONTE} años.", tam=16)

    s = diapositiva(prs, "4. Costos de operación y mantenimiento (S/ por año, constantes en el horizonte)")
    pptx_tabla(s, [["Concepto", "Sin proyecto", "Con proyecto"],
                   ["Operación", miles(OP_SIN), miles(OP_CON)],
                   ["Mantenimiento", miles(MANT_SIN), miles(MANT_CON)]], 1.0, 3.0, 20.0, alto_fila=1.2, tam=15)
    pptx_texto(s, 1.0, 8.5, 31.0, 6.0,
               f"Evaluación social (costo-eficiencia): costo de inversión a precios sociales S/ {miles(VACS)} "
               f"(factor {FC_INV}); tasa social de descuento {TSD * 100:.0f} %; valor residual {VR * 100:.0f} %; "
               f"factor de corrección de O&M {FC_OM}. Beneficiarios: {ent(TOTAL_2025)} estudiantes.", tam=15)

    s = diapositiva(prs, "5. Gestión del riesgo en contexto de cambio climático")
    pptx_tabla(s, [["Peligro", "¿Afecta al local?", "Nivel de peligro", "Vulnerabilidad", "Riesgo",
                    "Medidas de reducción del riesgo (MRR)", "¿MRR en el presupuesto de obra?"]] +
               [list(r) for r in RIESGOS_18_2], 1.0, 3.0, 31.8, alto_fila=2.0, tam=12,
               anchos=[3.6, 3.0, 3.0, 3.2, 2.6, 12.0, 4.4])

    s = diapositiva(prs, "6. Ejecución, financiamiento y sostenibilidad")
    pptx_tabla(s, [["Campo", "Dato"],
                   ["Modalidad de ejecución del expediente técnico", "Administración indirecta - por contrata"],
                   ["Modalidad de ejecución de la obra", "Administración indirecta - por contrata"],
                   ["Fuente de financiamiento", "Recursos ordinarios (PRONIED)"],
                   ["Unidad ejecutora presupuestal que asume la operación y mantenimiento",
                    f"{UGEL} (operación); programa de mantenimiento del PRONIED"],
                   ["Organización privada que asume la O&M", "No aplica (I.E. pública de gestión directa)"],
                   ["Modalidad de formulación de la FTE",
                    "Administración directa: la elaboró el equipo de la propia UF (Unidad Gerencial de Estudios y "
                    "Obras del PRONIED)"]],
               1.0, 3.0, 31.8, alto_fila=1.3, tam=13, anchos=[13.0, 18.8])

    s = diapositiva(prs, "7. Responsables de la formulación y conclusión")
    pptx_tabla(s, [["Profesional", "DNI", "Especialidad", "Colegiatura"]] + [list(p) for p in PROFESIONALES],
               1.0, 3.0, 26.0, alto_fila=1.1, tam=14, anchos=[11.0, 4.5, 5.5, 5.0])
    pptx_texto(s, 1.0, 9.0, 31.0, 5.0,
               f"Resultado de la evaluación: VIABLE. Costo total de inversión: S/ {miles(TOTAL)}.\n"
               "La FTE no se encargó a una consultora.", tam=16, negrita=True)
    prs.save(SALIDA / "04_Presentacion_Propuesta_Costos_y_Cronograma.pptx")


def doc05_foto_riesgo():
    tmp = SALIDA / "_tmp05.pdf"
    pdf("Informe de evaluación de riesgo N° 087-2026-SGGRD/MDSJL",
        "Subgerencia de Gestión del Riesgo de Desastres - Municipalidad Distrital de San Juan de Lurigancho - "
        "28/09/2026", [
            f"## Peligros identificados en el local de la {IE} (código de local {COD_LOCAL})",
            [["Peligro", "¿Existe en la zona?", "Nivel", "¿Antecedentes?", "Año", "¿Afectó al local?",
              "¿Se puede mitigar?"]] + [list(p) for p in PELIGROS],
            "El sismo de agosto de 2007 (Pisco, M 8.0) se sintió con intensidad en Lima, sin daños estructurales en el "
            "local. La radiación solar es de nivel alto todo el año y deteriora las coberturas de las aulas. El local "
            "NO fue afectado por el Fenómeno El Niño. La quebrada más cercana está a 1.2 km.",
            "Firma: Ing. Teresa Lucía Bravo Castillo (ficticio), evaluadora del riesgo.",
        ], tmp)
    d = fitz.open(tmp)
    pix = d[0].get_pixmap(dpi=130)
    d.close()
    tmp.unlink()
    foto_de(pix.tobytes("png"), SALIDA / "05_Foto_Informe_Riesgo_Municipalidad_SJL.jpg")


def doc06_escaneado():
    tmp = SALIDA / "_tmp06.pdf"
    pdf(f"SUNARP - PARTIDA ELECTRÓNICA N° {PARTIDA}",
        "Zona Registral N° IX - Sede Lima · Oficina Registral de Lima · Registro de Predios · copia literal", [
            "ASIENTO B00001 - DESCRIPCIÓN DEL INMUEBLE: terreno ubicado en el Jr. Los Ébanos s/n, AA.HH. Las Flores, "
            "distrito de San Juan de Lurigancho, provincia y departamento de Lima, destinado a centro educativo.",
            [["Campo", "Dato"],
             ["Área", f"{miles(AREA_REGISTRAL)} m2"],
             ["Perímetro", f"{miles(PERIMETRO_REGISTRAL)} ml"],
             ["Linderos", "Frente: Jr. Los Ébanos; derecha: Jr. Las Magnolias; izquierda: pasaje 3; fondo: lotes 12 al "
              "18 de la manzana F"]],
            "ASIENTO C00001 - DOMINIO: se inscribe el dominio a favor del MINISTERIO DE EDUCACIÓN, por "
            "independización y transferencia de COFOPRI (título archivado 2004-0081245, ficticio).",
            "Abog. Néstor Iván Robles Fajardo (ficticio) - Registrador Público.",
            "---",
            f"## INFORME TÉCNICO N° 0412-2026-MINEDU/VMGI-DIGEIE-DISAFIL - Saneamiento físico legal del local {COD_LOCAL}",
            [["Aspecto", "Resultado"],
             ["Partida registral (se adjunta copia)", f"Sí - {PARTIDA}, Oficina Registral de Lima"],
             ["Titular registral", "Ministerio de Educación"],
             ["Área registrada", f"{miles(AREA_REGISTRAL)} m2"],
             ["¿El MINEDU es titular registral?", "Sí"],
             ["¿El terreno está saneado a favor del MINEDU?", "Sí"],
             ["¿Corresponde sustentar arreglos institucionales?", "No"],
             ["¿Registrado en el Margesí de Bienes Inmuebles del MINEDU?", f"Sí - código {MARGESI}"],
             ["¿Se adjunta certificado de búsqueda catastral?", "No (predio inscrito)"],
             ["¿Área y linderos del levantamiento topográfico compatibles con los registrales?", "No"],
             ["¿Es conveniente una rectificación de área y linderos?", "Sí"],
             ["¿Problemas de titularidad?", "No"],
             ["¿Problemas de áreas y linderos?", "Sí; subsanables con la rectificación de área y linderos"],
             ["Área técnica encargada de subsanar", "DISAFIL"],
             ["¿Se adjunta acta de compromiso con plazos?", "No"],
             ["Disponibilidad física", "Sí: libre de ocupantes y sin procesos judiciales ni arbitrales"],
             ["¿Saneamiento físico legal completo?", "Sí"]],
            "Abog. Fiorella Andrea Cáceres Lozano (ficticio) - especialista legal de la DISAFIL.",
        ], tmp)
    a_pdf_escaneado(escaneado(tmp, giro=0.8, dpi=105), SALIDA / "06_Partida_Registral_e_Informe_SFL_ESCANEADO.pdf")
    tmp.unlink()


def doc07():
    servicios = [["Servicio", "¿Red pública en la localidad?", "¿La I.E. está conectada?", "Otro tipo de provisión",
                  "Tipo alternativo", "Comentario"],
                 ["Agua", "Sí", "Sí", "No", "-", "Conexión de SEDAPAL de 1 pulgada; cisterna de 20 m3 deteriorada"],
                 ["Desagüe", "Sí", "Sí", "No", "-", "Colector de SEDAPAL"],
                 ["Electricidad", "Sí", "Sí", "No", "-", "Suministro trifásico"],
                 ["Alumbrado público", "Sí", "Sí", "No", "-", "Postes en el Jr. Los Ébanos"],
                 ["Telefonía", "Sí", "Sí", "No", "-", "Línea fija en la dirección"],
                 ["Internet", "Sí", "Sí", "No", "-", "Fibra óptica de 200 Mbps"],
                 ["Gestión de residuos sólidos", "Sí", "Sí", "No", "-", "Recolección municipal 3 veces por semana"],
                 ["Gas natural", "Sí", "No", "Sí", "(1) Balón de Gas", "Hay red en la avenida; el cafetín usa GLP"]]
    pdf("Diagnóstico de la infraestructura, el terreno y los servicios", f"{IE} - visita de campo del 22/09/2026", [
        "## 1. Servicios básicos",
        servicios,
        "## 2. Terreno",
        [["Campo", "Dato"],
         ["¿Se adjunta estudio topográfico?", "Sí, levantamiento con estación total (octubre de 2026)"],
         ["Área del terreno (levantamiento topográfico)", f"{miles(AREA_TOPO_ERRADA)} m2"],
         ["Área útil del terreno", f"{miles(AREA_UTIL)} m2"],
         ["Perímetro (levantamiento)", f"{PERIMETRO:.2f} m"],
         ["¿Límites definidos?", "Sí"],
         ["Cerco perimétrico", "(1) Si cuenta - completo (de albañilería, con fisuras)"],
         ["Forma del terreno", "(2) Irregular"],
         ["Topografía", "Llano (pendiente menor a 5 %)"],
         ["Coordenadas UTM WGS84, zona 18 L", f"X (Este) = {miles(UTM_X)} · Y (Norte) = {miles(UTM_Y)}"]],
        "## 3. Mecánica de suelos",
        [["Campo", "Dato"],
         ["¿Se adjunta estudio de mecánica de suelos?", "SI (4 calicatas a 3.00 m)"],
         ["Tipo de suelo", "Grava y suelos gravosos (GP-GM)"],
         ["Capacidad portante admisible", f"{CAPACIDAD_PORTANTE:.2f} kg/cm2 a 1.50 m"],
         ["Nivel freático", "No se encontró hasta la profundidad explorada (3.00 m)"],
         ["Profesional responsable", f"{PROF_EMS[0]} (ficticio), CIP {PROF_EMS[1]}"]],
        "## 4. Condición de la infraestructura por especialidad",
        [["Especialidad", "Descripción"],
         ["Arquitectura", "Bloques de 1 y 2 pisos de la APAFA (1977-1984) e INFES (2002); aulas de 48 m2 con "
          f"{POR_AULA_HOY[0]} a {POR_AULA_HOY[1]} estudiantes, iluminación y ventilación insuficientes, sin accesibilidad para personas con discapacidad."],
         ["Estructuras", "Los bloques de la APAFA son de albañilería sin confinar y no cumplen la Norma E.030 Diseño "
          "Sismorresistente: se recomienda su demolición y sustitución. El bloque de SS.HH. de INFES (2002) es "
          "estructuralmente adecuado y se remodela."],
         ["Instalaciones eléctricas", "Tableros sin interruptores diferenciales y cableado expuesto; no cumplen el "
          "Código Nacional de Electricidad ni la Norma EM.010."],
         ["Instalaciones sanitarias", "Tuberías de fierro galvanizado deterioradas y aparatos sanitarios "
          "insuficientes según la Norma IS.010."]],
        ("img", foto_aulas(), 11),
        "~~ Foto 1. Bloque de aulas de la APAFA (1979): fisura diagonal y tarrajeo desprendido.",
        "## 5. Activos estratégicos existentes",
        [["Activo estratégico", "Total existente", "No requieren intervención", "Construcción", "Reforzamiento",
          "Remodelación", "Reparación", "Requieren demolición", "Comentario"]] +
        [[a, t, no, 0, 0, rem, 0, dem, com] for _, a, t, no, rem, dem, com in ACTIVOS_HOY] +
        [["Total", TOTAL_ACTIVOS_HOY, 0, 0, 0, SSHH_REMODELADOS, 0, TOTAL_ACTIVOS_HOY - SSHH_REMODELADOS, ""]],
        "## 6. Activos complementarios (obras exteriores)",
        [["Activo", "¿Existe hoy en el local?", "¿Se interviene con el proyecto?", "Intervención prevista",
          "Comentario"],
         ["Cercos y/o portadas", "Sí", "Sí", "Demolición y cerco nuevo", "Cerco de albañilería de 1984 con fisuras"],
         ["Muro de contención", "No", "No", "-", "Terreno llano"],
         ["Espacios deportivos - sin cobertura", "Sí", "Sí", "Demolición", "Losa de concreto fisurada; en su lugar va "
          "la losa con cobertura"],
         ["Espacios deportivos - con cobertura", "No", "Sí", "Construcción", "Losa multiusos con cobertura metálica"],
         ["Instalaciones exteriores de servicios básicos", "Sí", "Sí", "Redes nuevas", "Redes deterioradas"],
         ["Espacios exteriores", "Sí", "Sí", "Patio y veredas nuevos", "Patio de tierra y veredas rotas"]],
        "## 7. Mobiliario y equipo",
        "Mobiliario: 1,240 carpetas, sillas y pizarras en estado regular a malo, no recuperables. Equipo: 38 "
        "computadoras con más de 8 años de uso y 6 proyectores inoperativos.",
        "## 8. Saneamiento del predio",
        f"El predio está inscrito a favor del MINEDU en la partida {PARTIDA_07} de la Oficina Registral de Lima (ver la "
        "copia de la partida y el informe de la DISAFIL en el archivo 06).",
    ], SALIDA / "07_Diagnostico_Infraestructura_Terreno_y_Servicios.pdf")


def doc08_excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Costos_unitarios"
    ws.append([AVISO])
    ws.append([f"Fuente: costos unitarios referenciales del PRONIED, actualizados en +{AJUSTE_CU * 100:.0f} % por la UF. "
               f"Fecha de actualización: {FECHA_CU}"])
    ws.append(["Gastos generales (% del CD)", GG_A1])
    ws.append(["Utilidad (% del CD)", UT_A1])
    ws.append(["IGV", IGV])
    ws.append([])
    ws.append(["Activo estratégico", "CU referencial PRONIED (S/ por m2)", "CU total de la UF (CD+GG+U+IGV, S/ por m2)",
               "CU directo (S/ por m2)"])
    for act, cu in CU_TOTAL.items():
        ws.append([act, PRONIED[act], cu, round(CU_DIRECTO[act], 2)])
    ws = wb.create_sheet("Edificaciones")
    ws.append([AVISO])
    ws.append([f"Número de edificaciones de la propuesta: {len(EDIFICACIONES)}"])
    ws.append(["N° edificación", "Nombre", "N° de pisos", "Niveles educativos (P/S)"])
    for e in EDIFICACIONES:
        ws.append(list(e))
    ws = wb.create_sheet("Programa_Arquitectonico")
    ws.append([AVISO])
    ws.append(["N° edificación", "Piso", "Naturaleza de acción (1=construcción, 3=remodelación)", "Ambiente",
               "Área (m2)", "Activo estratégico (Anexo 01)", "Niveles"])
    for ed, piso, nat, nom, m2, act, niv in AMBIENTES:
        ws.append([ed, piso, int(nat), nom, m2, act, niv])
    ws = wb.create_sheet("Obras_Exteriores")
    ws.append([AVISO])
    ws.append(["Naturaleza (1=construcción)", "Obra exterior", "Metrado", "Unidad", "Activo (Anexo 02)", "Niveles",
               "CU directo (S/)"])
    for n, um, q, cu, act in EXTERIORES:
        ws.append([1, n, q, um, act, "P/S", cu])
    ws.append([])
    ws.append(["Obras provisionales, trabajos preliminares, seguridad y salud (tipo de activo: otros)"])
    ws.append(["Naturaleza", "Actividad", "Metrado", "Unidad", "Tipo de activo", "Niveles", "CU directo (S/)"])
    for n, um, q, cu in PROVISIONALES:
        ws.append([1, n, q, um, "otros", "P/S", cu])
    ws.append([])
    ws.append(["Obras de contingencia (aulas provisionales mientras dura la obra)"])
    ws.append(["Actividad", "Cantidad", "Unidad física", "Metrado", "Unidad de medida", "Niveles", "CU directo (S/)"])
    for n, cant, und, m, um, cu in CONTINGENCIA:
        ws.append([n, cant, und, m, um, "P/S", cu])
    ws = wb.create_sheet("Resumen_Presupuesto")
    ws.append([AVISO])
    ws.append(["Concepto", "Obras civiles", "Obras de contingencia", "Mobiliario y equipamiento"])
    ws.append(["Costo directo (S/)", INFRA["cd"], CONT["cd"], MOBEQ["cd"]])
    ws.append(["Gastos generales (monto en S/)", GG_INFRA, GG_CONT, GG_ME])
    ws.append(["Utilidad (% del costo directo)", UT_INFRA, UT_CONT, UT_ME])
    ws.append(["Total con IGV (S/)", INFRA["total"], CONT["total"], MOBEQ["total"]])
    ws.append([])
    ws.append(["No hay otros costos de inversión (intangibles)."])
    ws = wb.create_sheet("Mobiliario_Equipo")
    ws.append([AVISO])
    ws.append(["Transporte y embalaje (fracción del precio)", TRANSPORTE])
    ws.append([])
    ws.append(["Kit", "Cantidad de kits"])
    for n, q in KITS.items():
        ws.append([n, q])
    ws.append([])
    ws.append(["Tipo de ambiente", "Artículo", "¿Activo estratégico?", "M/E", "N° ambientes", "Cantidad por ambiente",
               "Precio unitario con IGV, sin transporte (S/)"])
    for f in MOB_EQ:
        ws.append(list(f))
    ws = wb.create_sheet("Evaluacion")
    ws.append([AVISO])
    ws.append(["Parámetro", "Alternativa 1 (única)"])
    for fila in [("Tasa social de descuento", TSD), ("Factor de corrección de la inversión", FC_INV),
                 ("Valor residual", VR), ("Factor de corrección de O&M", FC_OM)]:
        ws.append(list(fila))
    ws.append(["No hay alternativa 2."])
    ws = wb.create_sheet("Cronograma")
    ws.append([AVISO])
    ws.append(["Concepto", "Dato"])
    ws.append(["Fecha de inicio de la ejecución", INICIO_XLSX])  # conflicto a propósito con la presentación (abril)
    ws.append(["Tipo de periodo", "trimestres"])
    ws.append(["Número de periodos", TRIMESTRES])
    ws.append([])
    ws.append(["Fase", "Meses"])
    for f, m in FASES_ET + FASES_OBRA:
        ws.append([f, m])
    for w in wb.worksheets:
        for col in "ABCDEFG":
            w.column_dimensions[col].width = 26
    for w, fila in ((wb["Costos_unitarios"], 7), (wb["Edificaciones"], 3), (wb["Programa_Arquitectonico"], 2),
                    (wb["Resumen_Presupuesto"], 2), (wb["Evaluacion"], 2), (wb["Cronograma"], 2)):
        for c in w[fila]:
            c.font = Font(bold=True)
    wb.save(SALIDA / "08_Anexos_Costos_Programa_Mobiliario_y_Evaluacion.xlsx")


def doc09_correo():
    (SALIDA / "09_Correo_Fe_de_erratas_area_terreno.txt").write_text(f"""{AVISO}

De: Ing. Raúl Ernesto Paredes Gamarra (especialista en topografía de la UGEO - PRONIED, ficticio)
Para: Arq. Sandra Patricia Olivares Huertas - Unidad Gerencial de Estudios y Obras
Fecha: 04/11/2026
Asunto: FE DE ERRATAS - área del terreno en el diagnóstico de infraestructura (archivo 07)

Arquitecta, buenos días:

En el informe "Diagnóstico de la infraestructura, el terreno y los servicios" (archivo 07), punto 2, el área del
terreno según el levantamiento topográfico dice {miles(AREA_TOPO_ERRADA)} m2. Es un error de digitación: el área
correcta del levantamiento es {miles(AREA_TOPO)} m2, como figura en el plano perimétrico firmado.
El área útil ({miles(AREA_UTIL)} m2) y el perímetro ({PERIMETRO:.2f} m) están bien.

Por favor usen {miles(AREA_TOPO)} m2 en la ficha.

Saludos,
Raúl Paredes
""", encoding="utf-8")


def doc10_escaneado():
    tmp = SALIDA / "_tmp10.pdf"
    pdf(ACTA_OYM, "San Juan de Lurigancho, 20 de octubre de 2026", [
        f"En el local de la {IE} (código de local {COD_LOCAL}), los firmantes acuerdan lo siguiente respecto del "
        f"proyecto \"{PROYECTO}\":",
        f"1. La {UGEL}, como unidad ejecutora presupuestal, asume la OPERACIÓN del servicio educativo con proyecto: "
        f"planilla docente y administrativa y pago de servicios (S/ {miles(OP_CON)} por año).",
        f"2. El mantenimiento de la infraestructura, mobiliario y equipamiento (S/ {miles(MANT_CON)} por año) se "
        "financia con el programa de mantenimiento del PRONIED; la UGEL 05 gestiona los recursos complementarios.",
        "3. La dirección de la I.E. y la APAFA velan por el buen uso de la infraestructura y reportan las necesidades "
        "de mantenimiento a la UGEL 05.",
        [["Cargo", "Nombre"],
         [f"Director de la {UGEL}", "Mg. Óscar Fernando Villacorta Ruiz (ficticio)"],
         [f"Directora de la {IE}", "Lic. Martha Elena Quispe Laura (ficticio)"],
         ["Presidente de la APAFA", "Sr. Jorge Luis Cárdenas Núñez (ficticio)"]],
    ], tmp)
    a_pdf_escaneado(escaneado(tmp, giro=-0.9, dpi=105), SALIDA / "10_Acta_Compromiso_OyM_UGEL05_ESCANEADA.pdf")
    tmp.unlink()


def leeme():
    return f"""CASO DE PRUEBA FICTICIO - FTE EBR - {IE}, AA.HH. Las Flores, San Juan de Lurigancho, Lima
Código de local: {COD_LOCAL} (real, del padrón: EBA Inicial e Intermedio {COD_MOD[0][0]}, Primaria {COD_MOD[1][0]},
EBA Avanzado {COD_MOD[2][0]} y Secundaria {COD_MOD[3][0]}; todo lo demás es inventado).
Basado en el ejemplo oficial de llenado del MINEDU (misma I.E., institucionalidad y estructura).

Archivos (súbelos a la pestaña Archivos de una ficha EBR NUEVA):
  01  PDF   Resumen ejecutivo: datos generales, institucionalidad, brechas, área de influencia, población afectada,
            involucrados (+ logo decorativo)
  02  CSV   SIAGIE 2021-2025: UNA FILA POR SECCIÓN (primaria mañana, secundaria tarde y CEBA noche; punto y coma)
  03  WORD  Estudio de mercado y planteamiento. OJO: el TAMAÑO DE SECUNDARIA (15.1) solo está en una IMAGEN
  04  PPTX  Propuesta técnica, costos (16.1), plazos (13), cronograma (16.2), O&M (16.4), riesgos (18.2),
            ejecución y financiamiento (18.4, 19, 20, 21.1), responsables (21.2) y conclusión (23.1)
  05  JPG   Foto de celular del informe de riesgo de la Municipalidad de SJL (PELIGROS 8.3: solo aquí)
  06  PDF   TOTALMENTE ESCANEADO: partida registral + informe de saneamiento físico legal (9: solo aquí, salvo
            el área del levantamiento y la partida mal copiada del 07)
  07  PDF   Diagnóstico: servicios (8.1), terreno (8.2.1, con el ÁREA ERRADA), suelos (8.2.2), especialidades
            (8.2.3), activos existentes (8.2.4), complementarios (8.2.5), mobiliario (8.2.6) (+ foto decorativa)
  08  XLSX  Anexos: costos unitarios (A1), edificaciones, ambientes, exteriores, provisionales, contingencia,
            resumen con GG en soles y utilidad en % (A2), mobiliario (A3), evaluación (A5), cronograma
  09  TXT   Correo con la FE DE ERRATAS del área del terreno del 07
  10  PDF   TOTALMENTE ESCANEADO: {ACTA_OYM}

Qué debería pasar:
  - H100 = {COD_LOCAL}: las fórmulas llenan ubigeo {UBIGEO}, la I.E. 1181 ALBERT EINSTEIN y los 4 códigos
    modulares. 5.3: altitud {ALTITUD} y «Se interviene» = Sí en los 4 ítems (el CEBA también es parte del proyecto).
  - 1.3 = MEJORAMIENTO; 1.4 = No; grupo funcional {GRUPO_FUNCIONAL}.
  - Sección 3: Gobierno Nacional, Ministerio de Educación; OPMI del MINEDU; UF = Unidad Gerencial de Estudios y
    Obras - PRONIED; UEI = PRONIED; UEP = {UEP} (NO la UGEL).
  - 4.1: primaria, secundaria y básica alternativa, solo brecha de CALIDAD. 4.2: Nacional, {ANIO_BRECHA},
    {', '.join(f'{v}' for _, _, v, _ in BRECHAS)} %; 4.3: {', '.join(str(c) for *_, c in BRECHAS)}.
  - 6.1: tres localidades de San Juan de Lurigancho (la 4.ª no cabe y la fila 147 queda vacía: es el mismo distrito).
  - 8.1: todo con red pública y conexión, salvo gas natural (red en la localidad, I.E. sin conexión, (1) Balón de Gas).
  - 8.2.1: área {miles(AREA_TOPO)} (fe de erratas), útil {miles(AREA_UTIL)}, perímetro {PERIMETRO:.2f}, UTM
    X {UTM_X} / Y {UTM_Y}; cerco (1) completo; forma (2) Irregular; llano. 8.2.2: SI, grava, {CAPACIDAD_PORTANTE} kg/cm2.
  - 8.2.4 (existentes, NO lo del proyecto): {TOTAL_ACTIVOS_HOY} activos, todos a demoler salvo {SSHH_REMODELADOS} SS.HH.
    que se remodelan; primaria {AULAS_HOY['Primaria']} aulas y secundaria {AULAS_HOY['Secundaria']}.
  - 8.2.5: la losa CON cobertura hoy NO existe (se construye); la losa sin cobertura existe y se demuele.
  - 8.3 (solo FOTO 05): sismos Alto (2007, no afectó), huaycos Medio, deslizamientos Bajo, radiación solar Alto
    (afectó); tsunamis, heladas, friajes e inundaciones No; Fenómeno El Niño = No.
  - 9 (ESCANEADO 06): partida {PARTIDA}, Lima, {miles(AREA_REGISTRAL)} m2; MINEDU titular y saneado; Margesí
    {MARGESI}; sin búsqueda catastral; área no compatible y rectificación conveniente (DISAFIL); disponibilidad Sí.
  - 10: 4 involucrados (estudiantes, APAFA, UGEL 05, PRONIED); los firmantes del acta, del correo, de la partida o
    del informe de riesgo NO son involucrados (la fila 446 queda vacía).
  - 11.2 y 12.2: las 3 causas y los 3 medios; efectos y fines de riesgo y de nivel; NO el de cobertura.
  - 12.3: alternativa única (alternativa 2, 17.2 y anexo 5 alternativa 2 vacíos).
  - 13: expediente {' + '.join(str(m) for _, m in FASES_ET)} meses; obra {' + '.join(str(m) for _, m in FASES_OBRA)} meses.
  - 14.2: demanda por grado (primaria {', '.join(str(PROY_PRI[g][1]) for g in GRADOS_PRI)}... en el periodo 1), oferta 0.
  - 14.3 EBA: {BEN['Básica Alternativa'][0]} y {ent(BEN['Básica Alternativa'][1])}. 14.4: primaria {PRI_2025} / 0 / {MAX_AULA} /
    {sum(SECC_PRI.values())} / {MAX_AULA}; secundaria {SEC_2025} / 0 / {MAX_AULA} / {sum(SECC_SEC.values())} / {MAX_AULA}; EBA {EBA_2025} / 0 / {MAX_AULA} / {SECC_EBA} / {MAX_AULA}.
  - 15.1: aulas optimizadas 0, máximo {MAX_AULA}, {TURNO_MANANA} secciones en la mañana por grado (secundaria: solo en la
    IMAGEN del Word 03); la I.E. no es JEC.
  - 16.1: gestión {miles(OTROS['gestion'])}, expediente {miles(OTROS['et'])}, supervisión {miles(OTROS['sup'])},
    liquidación {miles(OTROS['liq'])}, control concurrente {miles(CCC)} (solo en el PPTX).
  - 16.2: inicio en conflicto (ver abajo), trimestres, {TRIMESTRES}. 16.4: inicio de operaciones {INICIO_OPERACION_FECHA},
    {HORIZONTE} años, O&M constantes.
  - 18.2: sismos y radiación solar. 18.4: {UGEL}; 18.6: el acta escaneada (N° 018-2026).
  - 19: expediente y obra POR CONTRATA (K975, M975). 20: recursos ordinarios. 21.1: Administración Directa (la
    FTE la hizo la UF); 21.3 vacío. 21.2: DNI {', '.join(p[1] for p in PROFESIONALES)} (uno con cero inicial).
  - 23.1: VIABLE.

Anexos:
  - Anexo 01: fuente PRONIED +{AJUSTE_CU * 100:.0f} %, fecha {FECHA_CU}, GG {GG_A1} / U {UT_A1} / IGV {IGV}, CU total de
    {len(CU_TOTAL)} activos.
  - Anexo 02: {len(EDIFICACIONES)} edificaciones, {len(AMBIENTES)} ambientes ({SSHH_REMODELADOS} con naturaleza 3 =
    remodelación), {len(EXTERIORES)} obras exteriores, {len(PROVISIONALES)} provisionales y {len(CONTINGENCIA)} de
    contingencia. GG en soles: obras {miles(GG_INFRA)}, contingencia {miles(GG_CONT)}, mobiliario {miles(GG_ME)};
    utilidad {UT_INFRA} / {UT_CONT} / {UT_ME}. Sin intangibles.
  - Anexo 03: {len(KITS)} kits, {len(MOB_EQ)} artículos, transporte {TRANSPORTE}. Sin kit de tópico: el tópico del pabellón C va en otros espacios.
  - Anexo 05: tasa {TSD}, factor de inversión {FC_INV}, valor residual {VR}, factor de O&M {FC_OM}; sin alternativa 2.

Conflictos puestos a propósito (la revisión debería mostrarlos):
  - Matrícula actual de primaria (14.4, F616): {PRI_2025} (SIAGIE: CSV 02 y Word 03) vs {PRI_NOMINA} (nómina, PDF 01).
  - Inicio de la ejecución (16.2, H822): {INICIO_PPTX} (PPTX 04) vs {INICIO_XLSX} (Excel 08).
  - N° de partida registral (9, H372): {PARTIDA} (partida ESCANEADA 06) vs {PARTIDA_07} (PDF 07, mal copiada).

Fe de erratas:
  - Área del levantamiento topográfico (8.2.1 L203 y 9 F380): el 07 dice {miles(AREA_TOPO_ERRADA)}; el correo 09 la
    corrige a {miles(AREA_TOPO)}. Debe proponerse {miles(AREA_TOPO)} primero (y nunca el área registral
    {miles(AREA_REGISTRAL)}).

Trampas:
  - Total por nivel: el 01 da el total del local ({ent(TOTAL_NOMINA)}) y el CSV trae una fila por SECCIÓN; en 14.4
    va la matrícula de cada nivel (y la del CEBA aparte), no el total.
  - Proyecto vs situación actual: el PPTX dice {AULAS_PRI} aulas de primaria y {AULAS_SEC} de secundaria (con proyecto);
    en 8.2.4 van las existentes ({AULAS_HOY['Primaria']} y {AULAS_HOY['Secundaria']}). La losa con cobertura es del proyecto.
  - La UGEL 05 asume la O&M (18.4), no es la UEP (3.4). La FTE es por administración directa aunque el expediente
    y la obra sean por contrata.
  - Firmantes que no son involucrados (registrador, especialista de la DISAFIL, evaluadora del riesgo, autor del
    correo, firmantes del acta).

Análisis (cuadre): costo total de inversión = S/ {miles(TOTAL)} (K815 = viable {miles(VIABLE)} + control concurrente
{miles(CCC)}). Metas físicas S/ {miles(METAS)}: infraestructura {miles(INFRA['total'])}, contingencia
{miles(CONT['total'])}, mobiliario y equipamiento {miles(MOBEQ['total'])}.
"""


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in (doc01, doc02_csv, doc03_word, doc04_pptx, doc05_foto_riesgo, doc06_escaneado, doc07, doc08_excel,
              doc09_correo, doc10_escaneado):
        f()
    (SALIDA / "LEEME.txt").write_text(leeme(), encoding="utf-8")
    print(f"Matrícula 2025: primaria {PRI_2025}, secundaria {SEC_2025}, EBA {EBA_2025} · secciones con proyecto "
          f"{sum(SECC_PRI.values())}/{sum(SECC_SEC.values())}/{SECC_EBA} · aulas {AULAS_PRI}/{AULAS_SEC}")
    print(f"CD edificaciones {miles(CD_EDIF)} + provisionales {miles(CD_PROV)} + exteriores {miles(CD_EXT)} = "
          f"{miles(CD_INFRA)} · GG {miles(GG_INFRA)} · ambientes {len(AMBIENTES)}")
    print(f"Infra {miles(INFRA['total'])} · contingencia {miles(CONT['total'])} · mobiliario {miles(MOBEQ['total'])} · "
          f"metas {miles(METAS)} · viable {miles(VIABLE)} · total {miles(TOTAL)}")
    for p in sorted(SALIDA.iterdir()):
        print(f"  {p.stat().st_size:>8}  {p.name}")
