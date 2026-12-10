"""Caso de prueba FICTICIO de la FTE Salud (establecimiento de 12 horas con rol Puerta de Entrada):
"Ampliación de los servicios de salud del Centro de Salud Portada de Manchay (I-3), distrito de Pachacámac,
provincia de Lima, departamento de Lima" (DIRIS Lima Sur).

Ramas distintas de Sabogal (sierra, GORE, mejoramiento y ampliación) y de Bretaña (selva, gobierno local,
recuperación): Lima y Callao / urbana, AMPLIACIÓN, sector SALUD (MINSA, DIRIS Lima Sur, PRONIS), TERRENO NUEVO
donado por la municipalidad (Acuerdo de Concejo + resolución de TRANSFERENCIA), zonificación por cambiar
(SE PREVÉ PROPUESTA DE ZONIFICACIÓN URBANA), RIS SIMULADA, 4 vinculados (no 5), cronograma en TRIMESTRES,
crédito externo (RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO), sin plan de contingencia en la alternativa 1.

Los códigos RENIPRESS y UBIGEO son reales (hojas ES y UBIGEO de la ficha) para que las fórmulas completen nombre,
categoría y ubicación; todo lo demás (población, atenciones, costos, personas, documentos) es inventado.

Documentos (formatos distintos a propósito):
  01 PDF  Resumen ejecutivo (A, B, C, D, E1.1.1, E1.1.2, E1.2, E1.3, E2.1 resumido, E2.4.2 riesgos, E3, F)
  02 XLSX Población asignada por edades (G1.2, G1.3) y producción HIS 2021-2025 por establecimiento y UPSS
          (E1.1.3.2, G3)
  03 PDF  Oficio de la DIRIS: RIS, zona y sector, tasa de la DIRIS, referencias, causas, morbilidad (G1.1, G2.x)
          - la CARTERA DE SERVICIOS (G2.3) solo está como IMAGEN
  04 DOCX Planteamiento técnico: terreno, plazos (E2.1), metas, costos, cronograma, O&M, impactos, modalidad,
          alternativa 2 - el CRONOGRAMA FINANCIERO por trimestre solo está como IMAGEN pegada
  05 PPTX Diagnóstico: NTS (E1.1.3.3), oferta (E1.1.3.4), ambientes actuales (H1), grado de seguridad (H2), PMF
          con proyecto (E2.4.1 / Sección I) y accesibilidad
  06 JPG  Foto de celular del cuadro impreso de peligros del terreno nuevo (J6: solo aquí)
  07 PDF  TOTALMENTE ESCANEADO: Acuerdo de Concejo, resolución de transferencia, certificado registral (área,
          perímetro, linderos, zonificación) y Acta de compromiso de O&M
  08 TXT  Correo con la FE DE ERRATAS de las remuneraciones de O&M del 04
Conflictos, fe de erratas y trampas: ver LEEME.txt.

Uso:  python pruebas/fte-salud/generar_caso_manchay.py  ->  pruebas/fte-salud/caso-manchay/
"""
import io
from pathlib import Path

import openpyxl
from docx import Document
from docx.shared import Cm as DCm
from docx.shared import Pt
from openpyxl.styles import Font
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Cm as PCm
from pptx.util import Pt as PPt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).resolve().parent / "caso-manchay"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE SALUD (no es un documento oficial)"
DEJAVU = "/usr/share/fonts/truetype/dejavu/"

# ------------------------------------------------------------------ establecimiento y área (códigos reales)
ES = {"renipress": "00006092", "nombre": "Centro de Salud Portada de Manchay", "corto": "C.S. Portada de Manchay",
      "cat": "I-3", "ubigeo": "150123", "distrito": "Pachacámac", "localidad": "Portada de Manchay",
      "lat": -12.088974, "lon": -76.8818267}
ZONA = {"renipress": "00006079", "nombre": "Centro Materno Infantil Lurín", "corto": "CMI Lurín", "cat": "I-4",
        "ubigeo": "150119"}
HOSP_2 = {"renipress": "00005987", "nombre": "Hospital María Auxiliadora", "cat": "III-1"}  # 2º destino / área sanitaria
HOSP_3 = {"renipress": "00023159", "nombre": "Hospital de Emergencias Villa El Salvador", "cat": "II-2"}
LABORATORIO = {"renipress": "00028262", "nombre": "Laboratorio de Referencia de Salud Pública (Barranco)", "tiempo": 90}
CSMC = {"renipress": "00025771", "nombre": "CSMC La Medalla Milagrosa", "tiempo": 15}
VINCULADOS = [  # (renipress, nombre, categoría, localidad, lat, lon)
    ("00006102", "P.S. Huertos de Manchay", "I-2", "Huertos de Manchay", -12.1167928, -76.8701936),
    ("00006103", "P.S. Parques de Manchay", "I-2", "Parques de Manchay", -12.0849835, -76.8770521),
    ("00006091", "P.S. Manchay Alto", "I-2", "Manchay Alto", -12.1590087, -76.8540268),
    ("00006098", "P.S. Tambo Inga", "I-2", "Tambo Inga", -12.14736265, -76.84104748),
]
PROYECTO = ("AMPLIACIÓN DE LOS SERVICIOS DE SALUD DEL CENTRO DE SALUD PORTADA DE MANCHAY - I-3 DEL DISTRITO DE "
            "PACHACÁMAC - PROVINCIA DE LIMA - DEPARTAMENTO DE LIMA")
RIS = {"nombre": "RIS Manchay", "situacion": "Simulada", "documento": "Informe Técnico N° 041-2026-DIRIS-LS/DMGS",
       "sector": "Sector Sanitario Manchay"}
ANIOS = [2021, 2022, 2023, 2024, 2025]

# Responsables (Sección D; nombres inventados)
OPMI = ("Ministerio de Salud", "Oficina de Programación Multianual de Inversiones del MINSA", "Econ. Carmen Rosa Villanueva Ibárcena")
UF = ("Ministerio de Salud", "Unidad Formuladora de la DIRIS Lima Sur", "Ing. Raúl Alberto Mendívil Quispe")
UEI = ("Ministerio de Salud", "Programa Nacional de Inversiones en Salud – PRONIS", "Arq. Fernando José Salinas Arbulú")
FORMULADOR = "Econ. Diana Patricia Loayza Ccori"
DIRECTORA_DIRIS = "M.C. Gloria Inés Ventura Palomino"

# ------------------------------------------------------------------ población (G1.2 / G1.3)
EDADES = [str(e) for e in range(20)] + ["20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
                                       "60-64", "65-69", "70-74", "75-79", "80 y +"]


def piramide(total):
    """Reparte una población en edades simples 0-19 y quinquenios 20-80+ (población urbana joven)."""
    pesos = [1.72 - e * 0.012 for e in range(20)] + [9.1, 9.4, 8.7, 7.9, 7.0, 6.0, 5.0, 4.0, 3.1, 2.3, 1.6, 1.0, 0.8]
    s = sum(pesos)
    vals = [round(total * p / s) for p in pesos]
    vals[0] += total - sum(vals)
    return vals


POB_ES = 18640  # población asignada al C.S. Portada de Manchay (2026)
POB_VINC = [9870, 7415, 6280, 4935]
POBLACIONES = {ES["renipress"]: piramide(POB_ES), **{v[0]: piramide(p) for v, p in zip(VINCULADOS, POB_VINC)}}
POB_TOTAL = POB_ES + sum(POB_VINC)  # 47 140
ESPECIALES = {  # del ES: edades especiales, nacimientos, población femenina, gestantes (columnas AP-AY de G1.2)
    "28 días": 27, "0-5 meses": 161, "6-11 meses": 165, "Nacimientos": 331, "Población femenina": 9498,
    "Fem. 10-14": 748, "Fem. 15-19": 712, "Fem. 20-49": 4965, "Gestantes esperadas": 397}
TASA_INEI = 0.0231   # CONFLICTO 1: resumen (01), tasa intercensal INEI del distrito
TASA_DIRIS = 0.0187  # CONFLICTO 1: oficio (03), tasa de la población asignada de la DIRIS

# ------------------------------------------------------------------ producción HIS (E1.1.3.2 / G3)
PRODUCCION_ES = {  # UPSS del ES: (unidad, [2021..2025])  -> E1.1.3.2 (3 filas del formato)
    "Consulta externa": ("Atenciones", [38412, 41905, 44630, 46218, 48977]),
    "Urgencias y emergencias": ("Atenciones", [6105, 6588, 7012, 7430, 7864]),
    "Patología clínica (laboratorio)": ("Exámenes", [21340, 23115, 24870, 26402, 27958]),
}
PRODUCCION_VINC = {  # consulta externa de cada vinculado (NO va en E1.1.3.2: no es la UP)
    "00006102": [12840, 13312, 13905, 14270, 14688], "00006103": [9516, 9870, 10244, 10611, 10957],
    "00006091": [8122, 8435, 8790, 9102, 9367], "00006098": [6215, 6490, 6733, 6981, 7204]}
MEDICOS = {  # atenciones médicas del ES (G3.1)
    "MEDICINA GENERAL": [17820, 18954, 19870, 20415, 21302],
    "MEDICINA FAMILIAR": [2410, 2655, 2890, 3012, 3145]}

# ------------------------------------------------------------------ diagnóstico (05): NTS, oferta, H1, H2
NTS = [  # UPSS, factor, N°, B, R, M, estado situacional, texto que debe contener la propuesta
    ("UPSS Consulta Externa", "Infraestructura", 14, 2, 5, 7,
     "Módulos prefabricados (2009) y bloque de albañilería (1998); consultorios de 9 a 12 m2", "prefabricados"),
    ("UPSS Consulta Externa", "Equipamiento", 58, 15, 21, 22,
     "Equipos con más de 8 años; faltan 2 unidades dentales operativas", "unidades dentales"),
    ("UPSS Consulta Externa", "Recursos humanos", 31, 31, 0, 0,
     "6 médicos, 4 obstetras, 7 enfermeras, 2 odontólogos, 2 psicólogos y 10 técnicos", "6 médicos"),
    ("Atención de Urgencia y Emergencia", "Infraestructura", 3, 0, 1, 2,
     "Tópico de 14 m2 sin sala de observación", "sin sala de observaci"),
    ("Atención de Urgencia y Emergencia", "Equipamiento", 12, 3, 4, 5,
     "Monitor y desfibrilador con fallas frecuentes", "desfibrilador"),
    ("Actividad de pruebas rápidas y toma de muestras", "Infraestructura", 2, 0, 1, 1,
     "Toma de muestras en un ambiente compartido de 8 m2", "ambiente compartido"),
    ("Actividad de atención con medicamentos", "Infraestructura", 2, 1, 1, 0,
     "Farmacia de 12 m2 sin almacén especializado", "sin almac"),
]
FACTOR_OPTIMIZADO = "infraestructura"
OFERTA = [  # servicio, oferta sin PI, H1, H2, H3, H4, H5, I1, I2, I3, I4, E1, E2, E3, E4
    ("Medicina General", 29952, 6, 1560, 0.8, 1248, 4, 3, 12, 3744, 4, 3, 12, 3744, 4),
    ("Medicina Familiar", 3744, 1, 1560, 0.8, 1248, 3, 1, 12, 3744, 3, 1, 12, 3744, 3),
    ("Control Pre Natal", 11232, 4, 1560, 0.8, 1248, 3, 1, 12, 3744, 3, 1, 12, 3744, 3),
    ("Odontología General", 4992, 2, 1560, 0.8, 1248, 2, 1, 12, 3744, 2, 1, 12, 3744, 2),
    ("Tópico de Urgencias y Emergencias", 7488, 3, 1560, 0.8, 1248, 2, 1, 12, 3744, 2, 1, 12, 3744, 2),
]
AMB_ACTUALES = [  # UPSS, ambiente, tipo según la NTS (rótulo fijo del formato), funcional con, cantidad, área total m2
    ("Consulta Externa", "Medicina general", "Funcional", "", 2, 23.0),
    ("Consulta Externa", "Salud mental", "Funcional", "Medicina general", 1, 11.5),
    ("Consulta Externa", "Consultorio CRED", "Funcional", "", 1, 12.0),
    ("Consulta Externa", "Sala de inmunizaciones", "Funcional", "CRED", 1, 10.5),
    ("Consulta Externa", "Control prenatal", "Funcional", "", 1, 14.0),
    ("Consulta Externa", "Planificación familiar", "Funcional", "Control prenatal", 1, 14.0),
    ("Consulta Externa", "Odontología general", "Exclusivo", "", 1, 13.5),
    ("Urgencia y Emergencia", "Tópico de urgencias y emergencias", "Funcional", "", 1, 14.0),
    ("Urgencia y Emergencia", "Sala de procedimientos de enfermería", "Funcional", "Tópico de urgencias", 1, 14.0),
    ("Atención con Medicamentos", "Atención con medicamentos (farmacia)", "Exclusivo", "", 1, 12.0),
    ("Desinfección y Esterilización", "Zona roja", "Funcional", "", 1, 5.5),
]
CRITERIOS = ["Materiales constructivos", "Zonificación sísmica", "Antigüedad", "Tipo de cimentación", "Bioseguridad",
             "Pertinencia / ubicación", "Zonificación", "Estado de conservación", "Confort",
             "Espacios para personas con discapacidad", "Servicios generales"]  # orden de las filas del formato
SEGURIDAD = {  # bloque evaluado -> grado de cada criterio (en el orden de CRITERIOS)
    "Consulta Externa": ["Bajo", "Bajo", "Medio", "Bajo", "Bajo", "Medio", "Bajo", "Bajo", "Medio", "Bajo", "Medio"],
    "Urgencias y Emergencias": ["Alto", "Medio", "Alto", "Medio", "Medio", "Medio", "Medio", "Alto", "Medio", "Bajo", "Medio"],
}
PMF = [  # UPSS, ambiente, cantidad con proyecto (programa médico funcional / E2.4.1 / Sección I)
    ("Consulta Externa", "Consultorio de Medicina General", 4),
    ("Consulta Externa", "Consultorio de Medicina General capacitado en Salud Mental", 1),
    ("Consulta Externa", "Teleconsultorio", 1),
    ("Consulta Externa", "Consultorio CRED", 2),
    ("Consulta Externa", "Sala de Inmunizaciones", 1),
    ("Consulta Externa", "Sala de Estimulación Temprana", 1),
    ("Consulta Externa", "Prevención y Control de Tuberculosis", 1),
    ("Consulta Externa", "Atención Integral del Adulto Mayor", 1),
    ("Consulta Externa", "Atención Integral y Consejería del Adolescente", 1),
    ("Consulta Externa", "Consejería y Prevención de Enfermedades No Transmisibles", 2),
    ("Consulta Externa", "Consejería y Prevención del Cáncer", 1),
    ("Consulta Externa", "Consejería y Prevención de ITS, VIH y SIDA", 1),
    ("Consulta Externa", "Control Prenatal", 2),
    ("Consulta Externa", "Planificación Familiar", 1),
    ("Consulta Externa", "Psicoprofilaxis", 1),
    ("Consulta Externa", "Consultorio de Psicología", 2),
    ("Consulta Externa", "Consultorio de Nutrición", 1),
    ("Consulta Externa", "Consultorio de Odontología General", 2),
    ("Consulta Externa", "Odontología General con soporte de Rx dental", 1),
    ("Consulta Externa", "Tópico de Procedimientos de Consulta Externa", 1),
    ("Urgencia y Emergencia", "Tópico de Urgencias y Emergencias", 1),
    ("Urgencia y Emergencia", "Sala de Procedimientos de Enfermería", 1),
    ("Urgencia y Emergencia", "Sala de Observación", 1),
    ("Patología Clínica", "Toma de Muestras", 2),
    ("Patología Clínica", "Laboratorio de Hematología", 1),
    ("Patología Clínica", "Laboratorio de Bioquímica", 1),
    ("Patología Clínica", "Laboratorio de Microbiología", 1),
    ("Ecografía", "Sala de Ecografía General", 1),
    ("Atención con Medicamentos", "Dispensación y Expendio", 1),
    ("Salud Familiar y Comunitaria", "Sala de Salud Familiar y Comunitaria", 1),
    ("Desinfección y Esterilización", "Zona Roja", 1),
]

# ------------------------------------------------------------------ referencias (03, 05)
# G2.1 actuales: (origen renipress, destino, tiempo min, distancia km, UPSS que refiere)
T_ES_ZONA_OFICIO, D_ES_ZONA_OFICIO = 50, 22  # CONFLICTO 2: oficio (03)
T_ES_ZONA_PPT, D_ES_ZONA_PPT = 65, 26        # CONFLICTO 2: diapositiva de accesibilidad (05)
REF_ES = [  # el ES del proyecto hacia sus 3 destinos (orden de J42, S42, AB42)
    (ZONA, T_ES_ZONA_OFICIO, D_ES_ZONA_OFICIO, ["Partos", "Ecografía", "Rayos X"], "Pista", "Celular del ES", "Ambulancia ES"),
    (HOSP_2, 80, 31, ["Consulta de especialidades médicas", "Internamiento"], "Pista", "Telefono fijo del ES", "Ambulancia ES"),
    (HOSP_3, 70, 28, ["Emergencia", "Centro quirúrgico"], "Pista", "Celular del ES", "Ambulancia Samu"),
]
REF_VINC_ACTUAL = {"00006102": (45, 19), "00006103": (55, 24), "00006091": (40, 15), "00006098": (35, 14)}  # al CMI Lurín
UPSS_VINC_ACTUAL = ["Partos", "Ecografía"]
REF_VINC_PROY = {"00006102": (15, 4.2), "00006103": (10, 2.1), "00006091": (25, 9.6), "00006098": (22, 8.4)}  # al ES
UPSS_VINC_PROY = ["Consulta de medicina general", "Emergencia", "Ecografía"]
CAUSAS_REF = [("Parto institucional", 412), ("Dolor abdominal agudo", 141), ("Traumatismos y fracturas", 118),
              ("Emergencia obstétrica", 96), ("Neumonía en menores de 5 años", 64), ("Crisis hipertensiva", 52)]
MORBILIDAD = [("Infecciones agudas de las vías respiratorias superiores", 6842), ("Caries dental", 4315),
              ("Enfermedades infecciosas intestinales", 2270), ("Obesidad y otros de hiperalimentación", 1984),
              ("Anemia por deficiencia de hierro", 1762), ("Infección de vías urinarias", 1455), ("Dorsopatías", 1318),
              ("Trastornos de ansiedad", 1106), ("Hipertensión esencial", 948), ("Diabetes mellitus tipo 2", 812)]
OTRAS_CAUSAS = 9640
CARTERA_COLS = ["CMI Lurín", "PS Huertos", "PS Parques", "PS Manchay Alto", "PS Tambo Inga", "CS Portada"]  # E, F, G, H, I y K de G2.3 (no hay 5º vinculado)
CARTERA = [  # servicio, marcas en el orden de CARTERA_COLS
    ("Medicina general", "XXXXXX"), ("Medicina familiar", "X....X"), ("Pediatría", "X....."),
    ("Gineco-obstetricia", "X....."), ("Teleconsultorio", "X....X"), ("Tópico de procedimientos de consulta externa", "XXXXXX"),
    ("CRED", "XXXXXX"), ("Inmunizaciones", "XXXXXX"), ("Estimulación temprana", "X....."), ("Control prenatal", "XXXXXX"),
    ("Planificación familiar", "XXXXXX"), ("Psicoprofilaxis", "X....X"), ("Atención integral del adolescente", "XX...X"),
    ("Atención integral del adulto mayor", "X....X"), ("Enfermedades no transmisibles", "X....X"),
    ("Prevención del cáncer", "X....X"), ("ITS, VIH y SIDA", "X.X..X"), ("Prevención y control de TBC", "XXXX.X"),
    ("Consejería de salud mental", "X....X"), ("Nutrición", "X....X"), ("Psicología", "X....X"),
    ("Odontología con soporte de Rx dental", "X....."), ("Tópico de emergencia", "X....X"), ("Sala de observación", "X....."),
    ("Atención de partos", "X....."), ("Internamiento", "X....."), ("Ecografía", "X....."), ("Radiografía", "X....."),
    ("Laboratorio I-3", ".....X"), ("Laboratorio I-4", "X....."), ("Botiquín", ".XXXX."), ("Dispensación de medicamentos", "X....X"),
]

# ------------------------------------------------------------------ indicador, plazos, metas
INDICADOR = ("Pacientes atendidos", 21460, 31870)
MESES = {"Contratación del expediente técnico": 3, "Elaboración del expediente técnico": 5,
         "Revisión y aprobación del expediente técnico": 1, "Contratación de la ejecución": 3,
         "Ejecución del proyecto (obra)": 15, "Recepción y liquidación": 3}
FUNCIONAMIENTO = 120
FASE_EJECUCION = sum(MESES.values())  # 30 (trampa: no es la "ejecución del proyecto")
EJEC_FISICA = sum(list(MESES.values())[3:])  # 21 (contratación + obra + liquidación, trampa)
MESES_ALT2 = {"Contratación del expediente técnico": 3, "Elaboración del expediente técnico": 5,
              "Revisión y aprobación del expediente técnico": 1, "Contratación de la ejecución": 3,
              "Ejecución del proyecto (obra)": 18, "Recepción y liquidación": 3}
FASE_EJECUCION_ALT2 = sum(MESES_ALT2.values())  # 33
METAS = [  # acción, unidad (rótulo de la fila), cantidad, dimensión m2 (None si no aplica)
    ("Construcción Consulta Externa", "Consultorio", 28, 1420),
    ("Construcción Atención de Urgencias y Emergencias", "Ambiente", 3, 168),
    ("Construcción Patología Clínica", "Ambiente", 5, 118),
    ("Construcción Ecografía", "Ambiente", 1, 24),
    ("Construcción Atención con Medicamentos", "Ambiente", 1, 38),
    ("Construcción Salud Familiar y Comunitaria", "Ambiente", 1, 22),
    ("Construcción Desinfección y Esterilización", "Ambiente", 1, 32),
    ("Construcción ambientes administrativos", "Ambiente", 6, 140),
    ("Construcción servicios generales", "Ambiente", 9, 260),
    ("Obras complementarias (cerco perimétrico, veredas, estacionamiento)", "m2", None, 1850),
    ("Adquisición de equipos biomédicos", "Equipo", 214, None),
    ("Adquisición de equipos complementarios", "Equipo", 96, None),
    ("Adquisición de equipos electromecánicos", "Equipo", 18, None),
    ("Adquisición de instrumental", "Kit", 46, None),
    ("Adquisición de mobiliario clínico", "Mobiliario", 168, None),
    ("Adquisición de mobiliario administrativo", "Mobiliario", 132, None),
    ("Adquisición de equipos informáticos", "Equipo", 58, None),
    ("Elaboración del plan de mantenimiento de infraestructura y equipamiento", "Documento", 1, None),
    ("Campañas de difusión de la cartera de servicios", "Informe", 6, None),
]

# ------------------------------------------------------------------ costos (E2.4.4.2), alternativa 1
COSTOS = [  # componente, precio de mercado (S/)
    ("Construcción Consulta Externa", 4_186_520),
    ("Construcción Atención de Urgencias y Emergencias", 1_352_840),
    ("Construcción Patología Clínica", 768_310),
    ("Construcción Ecografía", 214_660),
    ("Construcción Atención con Medicamentos", 402_180),
    ("Construcción Salud Familiar y Comunitaria", 276_940),
    ("Construcción Desinfección y Esterilización", 238_470),
    ("Construcción ambientes administrativos", 612_350),
    ("Construcción servicios generales", 845_760),
    ("Obras complementarias (cerco perimétrico, veredas, estacionamiento, muro de contención)", 728_400),
]
EQUIPOS = [("Equipos biomédicos", 1_624_800), ("Equipos complementarios", 238_150), ("Equipos electromecánicos", 312_600),
           ("Instrumental", 104_370), ("Mobiliario clínico", 198_420), ("Mobiliario administrativo", 126_900),
           ("Equipos informáticos", 214_300)]
INTANGIBLES = [("Plan de mantenimiento de infraestructura y equipamiento", 46_000),
               ("Campañas de difusión de la cartera de servicios", 28_500)]
EXPEDIENTE, SUPERVISION, LIQUIDACION = 412_600, 548_300, 64_800
FACTOR_SOCIAL = 0.8312
INFRA = sum(c for _, c in COSTOS)
EQUIP = sum(c for n, c in EQUIPOS if not n.startswith("Mobiliario"))
MOBIL = sum(c for n, c in EQUIPOS if n.startswith("Mobiliario"))
TOTAL = INFRA + EQUIP + MOBIL + sum(c for _, c in INTANGIBLES) + EXPEDIENTE + SUPERVISION + LIQUIDACION


def social(c):
    """Precio social de una fila, redondeado al sol (como lo escribe el documento 04)."""
    return int(f"{c * FACTOR_SOCIAL:.0f}")


TOTAL_SOCIAL = sum(social(c) for _, c in COSTOS + EQUIPOS + INTANGIBLES) + \
    social(EXPEDIENTE) + social(SUPERVISION) + social(LIQUIDACION)
FECHAS = {  # (inicio, término)
    "Expediente técnico": ("01/07/2027", "31/12/2027"), "Obra": ("01/04/2028", "30/06/2029"),
    "Equipamiento y mobiliario": ("01/01/2029", "30/06/2029"), "Plan de mantenimiento": ("01/04/2029", "30/06/2029"),
    "Campañas de difusión": ("01/07/2029", "30/09/2029"), "Supervisión": ("01/04/2028", "30/06/2029"),
    "Liquidación": ("01/07/2029", "30/09/2029")}
INICIO_CRONOGRAMA = "01/04/2027"  # mes 1 del cronograma (contratación del ET): NO es el inicio de la obra
PERIODOS = 10  # trimestres (30 meses)


def repartir(total, pcts):
    """Reparte un monto en partes enteras (la última se queda con el resto)."""
    partes = [round(total * p) for p in pcts[:-1]]
    return partes + [total - sum(partes)]


CRONOGRAMA = {  # rubro de la ficha -> {trimestre: monto}
    "A. Infraestructura": dict(zip([5, 6, 7, 8, 9], repartir(INFRA, [0.12, 0.22, 0.26, 0.24, 0.16]))),
    "B.1 Equipamiento": dict(zip([8, 9], repartir(EQUIP, [0.4, 0.6]))),
    "B.2 Mobiliario": {9: MOBIL},
    "C. Plan de mantenimiento": {9: INTANGIBLES[0][1]},
    "D. Campañas de difusión": {10: INTANGIBLES[1][1]},
    "Expediente técnico": dict(zip([2, 3], repartir(EXPEDIENTE, [0.6, 0.4]))),
    "Supervisión": dict(zip([5, 6, 7, 8, 9], repartir(SUPERVISION, [0.2] * 5))),
    "Liquidación": {10: LIQUIDACION},
}
assert sum(sum(v.values()) for v in CRONOGRAMA.values()) == TOTAL

# ------------------------------------------------------------------ O&M (E2.4.4.5) y fe de erratas
REMUN_DICE = 612_840  # lo que dice el cuadro del 04 (error)
REMUN_DEBE = 648_240  # FE DE ERRATAS (correo 08): lo que vale
OM = {"Remuneraciones": REMUN_DEBE, "Servicios (luz, agua, internet)": 84_600, "Insumos": 118_350, "Otros": 21_900}
MANT = {"Infraestructura": 96_300, "Equipamiento": 112_800}
OM_TOTAL = sum(OM.values()) + sum(MANT.values())  # 1 082 190 (el acta del 07 ya trae el monto corregido)
INDICE_COBERTURA = 1.06
UE_OYM = "Unidad Ejecutora 1702 – Dirección de Redes Integradas de Salud Lima Sur"
ACTA_OYM = "Acta de Compromiso N° 027-2026-DIRIS-LS/DG"

# ------------------------------------------------------------------ impactos y riesgos
IMPACTOS = [  # impacto, fase, tipo, ¿medidas?
    ("Deterioro del suelo", "Ejecución", "Negativo", "Sí"),
    ("Contaminación del aire por polvo y gases de combustión", "Ejecución", "Negativo", "Sí"),
    ("Molestias por ruido de la obra", "Ejecución", "Negativo", "Sí"),
    ("Generación de nuevos puestos de trabajo", "Ejecución", "Positivo", "No"),
    ("Pérdida de calidad del agua por las obras civiles", "Ejecución", "Negativo", "Sí"),
    ("Generación de residuos sólidos (comunes y biocontaminados)", "Operación y mantenimiento", "Negativo", "Sí"),
    ("Generación de residuos líquidos", "Operación y mantenimiento", "Negativo", "Sí"),
]
RIESGOS = [  # tipo, descripción, posibilidad, impacto, medida, costo (S/)
    ("Desastre", "Deslizamiento de material suelto de la ladera colindante (lindero este)", "Media", "Alto",
     "Muro de contención", 186_400),
    ("Cambio Climático", "Incremento de temperaturas y efecto de isla de calor", "Alta", "Medio", "Siembra de árboles", 24_800),
    ("Legal", "Demora en la inscripción de la transferencia del terreno a favor del MINSA", "Media", "Medio", "Convenio", 12_000),
    ("Social", "Oposición de comerciantes informales del entorno del terreno nuevo", "Baja", "Bajo", "Sensibilización", 9_500),
    ("Uso del ES", "Ocupación de las áreas libres del terreno por terceros", "Baja", "Bajo",
     "Cerco perimétrico y vigilancia permanente", 38_600),
]

# ------------------------------------------------------------------ alternativa 2 (terreno actual, verticalización)
ALT2_COSTOS = [  # rubro, precio de mercado (solo por rubro, sin precio social)
    ("Obra (demolición y construcción de 3 niveles)", 9_846_300),
    ("Plan de contingencia (alquiler y adecuación de un local temporal)", 412_800),
    ("Equipamiento y mobiliario", 2_968_400),
    ("Plan de mantenimiento de infraestructura y equipamiento", 46_000),
    ("Campañas de difusión de la cartera de servicios", 28_500),
    ("Expediente técnico", 486_200),
    ("Supervisión", 618_900),
    ("Liquidación", 72_400),
]
ALT2_TOTAL = sum(c for _, c in ALT2_COSTOS)
ALT2_OM_TOTAL = 1_096_400
ALT2_PERIODOS = 11
ALT2_METAS = {"Consulta Externa": (28, 1520), "Urgencias y Emergencias": (3, 176), "Patología Clínica": (5, 122),
              "Obras complementarias": (None, 640), "Plan de contingencia": (None, 420)}
TERRENO_ACTUAL = "Jr. Los Cedros s/n, Portada de Manchay, 1 480 m2"

# ------------------------------------------------------------------ terreno nuevo (07, 04, 06)
AREA_PARTIDA = 3250.00   # CONFLICTO 3: certificado registral y resolución (07)
AREA_TOPOGRAFIA = 3214.60  # CONFLICTO 3: levantamiento topográfico (04)
PERIMETRO = 231.40
LINDEROS = [("Norte", "Av. Víctor Malásquez", 58.20), ("Sur", "Calle 12", 57.60),
            ("Este", "Lote 2 de la Mz. K (ladera)", 57.90), ("Oeste", "Pasaje Los Laureles", 57.70)]
assert abs(sum(m for *_, m in LINDEROS) - PERIMETRO) < 1e-6
PARTIDA = "P03216574"
ACUERDO = "Acuerdo de Concejo N° 048-2026-MDP"
RESOLUCION = "Resolución de Gerencia Municipal N° 112-2026-GM/MDP"
PELIGROS = [["Peligro", "¿Existe?", "Nivel", "¿Antecedentes?", "¿Se puede mitigar?", "Medida de mitigación"],
            ["Sismos", "Sí", "Alto", "Sí", "Sí", "Diseño sismorresistente según la norma E.030"],
            ["Huaicos", "Sí", "Medio", "Sí", "Sí", "Muro de contención y canal de derivación"],
            ["Deslizamientos", "Sí", "Medio", "No", "Sí", "Estabilización del talud del lindero este"],
            ["Lluvias intensas", "Sí", "Bajo", "Sí", "Sí", "Drenaje pluvial con canaletas"],
            ["Inundaciones", "No", "Bajo", "No", "-", "-"],
            ["Heladas", "No", "Bajo", "No", "-", "-"]]
FECHA_FORMULACION = "28 de agosto de 2026"  # así la escribe el 01 (en palabras)
FECHA_FORMULACION_DMA = "28/08/2026"  # O747

# ------------------------------------------------------------------ utilidades

estilos = getSampleStyleSheet()
P = lambda t, s="BodyText": Paragraph(t.replace("&", "&amp;"), estilos[s])  # noqa: E731  (O&M)


def tabla(filas, anchos=None, encabezado=True, fuente=8):
    """Tabla del PDF; los textos largos van en párrafos para que se partan en líneas dentro de su celda."""
    celda = ParagraphStyle("celda", parent=estilos["BodyText"], fontSize=fuente, leading=fuente + 1.6)

    def envolver(v, i):
        if not isinstance(v, str) or len(v) <= 14:
            return v
        v = v.replace("&", "&amp;")
        return Paragraph(f"<b>{v}</b>" if encabezado and i == 0 else v, celda)
    filas = [[envolver(v, i) for v in f] for i, f in enumerate(filas)]
    t = Table(filas, colWidths=anchos, repeatRows=1 if encabezado else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), fuente),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
    if encabezado:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe8f1")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(st))
    return t


def pdf(nombre, elementos):
    def pie(c, d):
        c.saveState()
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.red)
        c.drawString(1.5 * cm, 1 * cm, AVISO)
        c.setFillColor(colors.black)
        c.drawRightString(19.5 * cm, 1 * cm, f"Página {d.page}")
        c.restoreState()
    SimpleDocTemplate(str(SALIDA / nombre), pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                      topMargin=1.5 * cm, bottomMargin=1.6 * cm).build(elementos, onFirstPage=pie, onLaterPages=pie)


def fuente(tam, negrita=False):
    try:
        return ImageFont.truetype(DEJAVU + ("DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf"), tam)
    except OSError:
        return ImageFont.load_default()


def imagen_tabla(filas, anchos, titulo, escala=2, pie=AVISO):
    """Dibuja una tabla como imagen (simula una captura o un cuadro pegado)."""
    alto_f = 26 * escala
    W = sum(anchos) * escala + 20 * escala
    H = (len(filas) + 3) * alto_f + 20 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(12 * escala), fuente(14 * escala, True)
    d.text((10 * escala, 6 * escala), titulo, fill="black", font=fb)
    y = 10 * escala + alto_f
    for i, fila in enumerate(filas):
        x = 10 * escala
        for w, celda in zip(anchos, fila):
            d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala,
                        fill=(225, 232, 241) if i == 0 else None)
            d.text((x + 4 * escala, y + 6 * escala), str(celda), fill="black", font=fb if i == 0 else f)
            x += w * escala
        y += alto_f
    if pie:
        d.text((10 * escala, y + 8 * escala), pie, fill=(200, 30, 30), font=fuente(10 * escala))
    return im


def png(im, desenfoque=0.0):
    if desenfoque:
        im = im.filter(ImageFilter.GaussianBlur(desenfoque))
    b = io.BytesIO()
    im.save(b, "PNG")
    b.seek(0)
    return b


def miles(n):
    return f"{n:,.0f}".replace(",", " ")


def soles(n):
    return f"S/ {n:,.2f}"


def m2(n):
    return f"{n:,.2f}".replace(",", " ") + " m2"


def pct(t):
    return f"{t * 100:.2f} %"


# ------------------------------------------------------------------ 01 resumen ejecutivo (PDF con texto)

def doc01():
    acc1 = ["Construcción de infraestructura en terreno nuevo", "Construcción de cerco perimétrico"]
    equip = ["Adquisición de equipos biomédicos", "Adquisición de equipos complementarios",
             "Adquisición de equipos electromecánicos", "Adquisición de instrumental", "Adquisición de mobiliario clínico",
             "Adquisición de mobiliario administrativo", "Adquisición de equipos informáticos"]
    e = [P("MINISTERIO DE SALUD – DIRECCIÓN DE REDES INTEGRADAS DE SALUD LIMA SUR", "Title"),
         P("RESUMEN EJECUTIVO DE LA FICHA TÉCNICA ESTÁNDAR – ESTABLECIMIENTO DE SALUD DE 12 HORAS", "Heading2"),
         P(f"<b>Nombre del proyecto:</b> {PROYECTO}"),
         P("<b>Naturaleza de la intervención:</b> AMPLIACIÓN."),
         P(f"<b>Unidad productora:</b> {ES['nombre']} (categoría {ES['cat']}), código único RENIPRESS N° {ES['renipress']}, "
           f"establecimiento de 12 horas con rol de Puerta de Entrada, ubicado en la localidad de {ES['localidad']}, "
           f"distrito de {ES['distrito']}, provincia y departamento de Lima, zona urbana (periurbana) de Lima Metropolitana."),
         P("<b>Espacio geográfico de la unidad productora:</b> LOCAL (atiende a la población de Manchay, no a todo el distrito)."),
         Spacer(1, 6),
         P("1. Análisis previo de la intervención (Sección A)", "Heading3"),
         P("Alcance de la idea de intervención: SE INCREMENTARA LA CAPACIDAD DE ATENCIÓN EN MÁS DEL 20% (el nuevo local "
           "amplía la consulta externa y suma ecografía y laboratorio). Consulta del Banco de Inversiones del 04/05/2026: LA "
           "INVERSIÓN NO SE DUPLICA CON OTRO PI O IOARR. El C.S. Portada de Manchay SÍ es un establecimiento de 12 horas "
           "con rol de Puerta de Entrada (documento de simulación de la RIS, ver oficio de la DIRIS)."),
         P(f"Tenencia del terreno nuevo: ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE TRANSFERENCIA "
           f"({ACUERDO} y {RESOLUCION}, que transfieren en donación el predio de la Municipalidad Distrital de "
           f"Pachacámac al MINSA; la partida {PARTIDA} aún figura a nombre de la municipalidad). El terreno CUMPLE CON "
           f"CRITERIOS DE LOCALIZACIÓN DE TERRENO NUEVO. Compatibilidad de uso: SE PREVÉ PROPUESTA DE ZONIFICACIÓN URBANA "
           f"(hoy tiene zonificación residencial RDM y la municipalidad tramita su cambio a H2 – Centro de Salud)."),
         P("2. Responsables (Sección D)", "Heading3"),
         tabla([["Órgano", "Sector", "Pliego", "Nombre", "Responsable"],
                ["OPMI", "SALUD", OPMI[0], OPMI[1], OPMI[2]],
                ["UF", "SALUD", UF[0], UF[1], UF[2]],
                ["UEI", "SALUD", UEI[0], UEI[1], UEI[2]]],
               [1.2 * cm, 1.6 * cm, 3 * cm, 6.6 * cm, 5.4 * cm], fuente=7),
         P(f"Responsable de la formulación de la FTE: {FORMULADOR} (CEL 11982)."),
         P("3. Área de estudio y área de influencia (E1.1.1)", "Heading3"),
         P(f"Área de estudio: zona sanitaria del {ZONA['nombre']} (DIRIS Lima Sur). Área de influencia: {RIS['sector']}, "
           f"localidades de {ES['localidad']} (coordenadas {ES['lat']}, {ES['lon']}), " +
           ", ".join(f"{v[3]} ({v[4]}, {v[5]})" for v in VINCULADOS[:-1]) +
           f" y {VINCULADOS[-1][3]} ({VINCULADOS[-1][4]}, {VINCULADOS[-1][5]}). Región (dominio geográfico de la ficha): "
           f"LIMA y CALLAO. Zona: URBANA."),
         P(f"Tasa de crecimiento poblacional del distrito de Pachacámac: {pct(TASA_INEI)} anual (INEI, censos 2007-2017)."),
         P(f"Población total del área de influencia 2026: {miles(POB_TOTAL)} habitantes (detalle por edades en el documento 02)."),
         P("4. Problema, objetivo e indicador (E1.2, E1.3)", "Heading3"),
         P("<b>Problema central:</b> Limitada capacidad resolutiva de los servicios de salud del primer nivel de atención "
           "del C.S. Portada de Manchay para la población del sector sanitario Manchay."),
         P("<b>Objetivo central:</b> Adecuada capacidad resolutiva de los servicios de salud del primer nivel de atención "
           "del C.S. Portada de Manchay para la población de su área de influencia."),
         tabla([["Indicador del objetivo", "Línea base (2025)", "Valor al final del PI", "Fuente de verificación"],
                [INDICADOR[0], miles(INDICADOR[1]), miles(INDICADOR[2]), "Reportes HIS-MINSA del establecimiento"]],
               [4.6 * cm, 3.2 * cm, 3.4 * cm, 6.6 * cm]),
         P("<b>Alternativa 1 (seleccionada):</b> ampliación en terreno nuevo. Acciones sobre la infraestructura: " +
           "; ".join(acc1) + ". Acciones de equipamiento: " + "; ".join(equip) + ". No requiere plan de contingencia: "
           "el establecimiento actual sigue atendiendo hasta el traslado."),
         P("<b>Alternativa 2:</b> ampliación en el terreno actual mediante demolición y verticalización a 3 niveles. "
           "Acciones: Construcción de infraestructura en terreno actual; Habilitación o adecuación temporal (contingencia) "
           "de un local alquilado mientras dura la obra; y las mismas siete acciones de equipamiento de la alternativa 1."),
         P("5. Horizonte y costos", "Heading3"),
         P(f"Horizonte: fase de ejecución de {FASE_EJECUCION} meses (expediente técnico {FASE_EJECUCION - EJEC_FISICA} meses y "
           f"ejecución física {EJEC_FISICA} meses) y fase de funcionamiento de {FUNCIONAMIENTO // 12} años "
           f"({FUNCIONAMIENTO} meses). El detalle de plazos por etapa está en el documento 04."),
         P(f"Costo de inversión de la alternativa 1 a precios de mercado: {soles(TOTAL)}; alternativa 2: {soles(ALT2_TOTAL)}. "
           f"Inicio previsto de la obra: abril de 2028."),
         P("6. Riesgos de la alternativa seleccionada (E2.4.2 y E3.2)", "Heading3"),
         tabla([["Tipo", "Descripción", "Posibilidad", "Impacto", "Medida", "Costo (S/)"]] +
               [[t, d, p, i, m, miles(c)] for t, d, p, i, m, c in RIESGOS],
               [2.2 * cm, 6.4 * cm, 1.8 * cm, 1.5 * cm, 3.6 * cm, 1.9 * cm], fuente=7),
         P("7. Sostenibilidad, ejecución y financiamiento (E3)", "Heading3"),
         P(f"La operación y mantenimiento estará a cargo de la {UE_OYM} (acta de compromiso de O&M en el documento 07). Modalidad de ejecución: "
           "Administración Indirecta – por contrata para la infraestructura; Administración Directa para el equipamiento "
           "(adquisición por PRONIS). Fuente de financiamiento: RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO (préstamo de "
           "un organismo multilateral, endeudamiento externo)."),
         P("8. Conclusión (F)", "Heading3"),
         P(f"El proyecto es VIABLE. Se selecciona la alternativa 1 por tener el menor costo de inversión y no requerir plan "
           f"de contingencia. Fecha de culminación de la formulación: {FECHA_FORMULACION}."),
         ]
    pdf("01_Resumen_Ejecutivo_FTE_CS_Portada_de_Manchay.pdf", e)


# ------------------------------------------------------------------ 02 excel de población y producción

def doc02():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Población asignada 2026"
    ws.append([AVISO])
    ws.append(["Población asignada por establecimiento y edad – 2026 (DIRIS Lima Sur, Oficina de Estadística e Informática)"])
    ws.append([])
    ws.append(["RENIPRESS", "Establecimiento", "Rol"] + EDADES + ["TOTAL"])
    for c in ws[4]:
        c.font = Font(bold=True)
    filas = [(ES["renipress"], ES["corto"], "Puerta de Entrada (12 h)")] + [(v[0], v[1], "Vinculado") for v in VINCULADOS]
    for ren, nom, rol in filas:
        ws.append([ren, nom, rol] + POBLACIONES[ren] + [sum(POBLACIONES[ren])])
    ws.append([])
    ws.append([f"Edades especiales y grupos del {ES['corto']} ({ES['renipress']}) – solo del establecimiento puerta de entrada"])
    for k, v in ESPECIALES.items():
        ws.append([k, v])
    for row in ws.iter_rows(min_row=5, max_row=9, max_col=1):
        for c in row:
            c.number_format = "@"

    ws2 = wb.create_sheet("Producción HIS 2021-2025")
    ws2.append([AVISO])
    ws2.append(["Producción por establecimiento y UPSS (fuente: HIS-MINSA, DIRIS Lima Sur). Una fila por establecimiento y servicio."])
    ws2.append(["RENIPRESS", "Establecimiento", "UPSS / servicio", "Unidad de medida"] + ANIOS)
    for c in ws2[3]:
        c.font = Font(bold=True)
    for s, (u, v) in PRODUCCION_ES.items():
        ws2.append([ES["renipress"], ES["corto"], s, u] + v)
    for ren, nom, *_ in VINCULADOS:
        ws2.append([ren, nom, "Consulta externa", "Atenciones"] + PRODUCCION_VINC[ren])
    ws2.append([])
    ws2.append([f"Atenciones de los servicios médicos del {ES['corto']} (para el cálculo de la demanda, G3)"])
    ws2.append(["Servicio médico", "Unidad de medida"] + ANIOS)
    for s, v in MEDICOS.items():
        ws2.append([s, "Atenciones"] + v)
    for row in ws2.iter_rows(min_row=4, max_row=11, max_col=1):
        for c in row:
            c.number_format = "@"
    wb.save(SALIDA / "02_Poblacion_y_Produccion_HIS_Manchay.xlsx")


# ------------------------------------------------------------------ 03 oficio de la DIRIS (cartera solo en imagen)

def doc03():
    ref = [["Origen", "RENIPRESS", "Destino de la referencia", "Tiempo", "Distancia", "UPSS que refiere"]]
    for dest, t, dist, upss, *_ in REF_ES:
        ref.append([ES["corto"], ES["renipress"], f"{dest['nombre']} ({dest['renipress']})", f"{t} min", f"{dist} km", ", ".join(upss)])
    for ren, nom, *_ in VINCULADOS:
        t, dist = REF_VINC_ACTUAL[ren]
        ref.append([nom, ren, f"{ZONA['nombre']} ({ZONA['renipress']})", f"{t} min", f"{dist} km", ", ".join(UPSS_VINC_ACTUAL)])
    proy = [["Origen", "RENIPRESS", "Tiempo al C.S. Portada de Manchay", "Distancia", "UPSS que referirá al C.S."]]
    for ren, nom, *_ in VINCULADOS:
        t, dist = REF_VINC_PROY[ren]
        proy.append([nom, ren, f"{t} min", f"{dist} km", ", ".join(UPSS_VINC_PROY)])
    total_morb = sum(n for _, n in MORBILIDAD) + OTRAS_CAUSAS
    morb = [["N°", "Causa de morbilidad (consulta externa)", "Casos", "%"]] + \
        [[i + 1, c, miles(n), f"{n / total_morb * 100:.1f}"] for i, (c, n) in enumerate(MORBILIDAD)] + \
        [["", "Otras causas", miles(OTRAS_CAUSAS), f"{OTRAS_CAUSAS / total_morb * 100:.1f}"]]
    e = [P("DIRECCIÓN DE REDES INTEGRADAS DE SALUD LIMA SUR", "Title"),
         P("OFICIO N° 0587-2026-DIRIS-LS/DG", "Heading2"),
         P("Barranco, 10 de junio de 2026"),
         P(f"Señor: {UF[2]} – Responsable de la Unidad Formuladora de la DIRIS Lima Sur"),
         P("Asunto: Información de la RIS y de la red de referencias para la FTE del C.S. Portada de Manchay"),
         P(f"Me dirijo a usted para comunicarle que la {RIS['nombre']} se encuentra en situación <b>SIMULADA</b> "
           f"({RIS['documento']}, simulación de la RIS para fines de planeamiento). Su zona sanitaria es la del "
           f"{ZONA['nombre']} (establecimiento de 24 horas), RENIPRESS {ZONA['renipress']}, UBIGEO {ZONA['ubigeo']} (distrito "
           f"de Lurín). El {ES['corto']} (RENIPRESS {ES['renipress']}) es el establecimiento de 12 horas con rol de Puerta "
           f"de Entrada del {RIS['sector']}, UBIGEO {ES['ubigeo']} (distrito de Pachacámac). No hay otros sectores "
           "sanitarios en el área de influencia."),
         P(f"Según el padrón de población asignada de esta Dirección (2021-2025), la tasa de crecimiento poblacional del "
           f"área de influencia es de {pct(TASA_DIRIS)} anual."),
         P("Establecimientos vinculados que refieren al C.S. Portada de Manchay:", "Heading3"),
         tabla([["N°", "RENIPRESS", "Establecimiento", "Categoría"]] +
               [[i + 1, v[0], v[1], v[2]] for i, v in enumerate(VINCULADOS)], [1 * cm, 2.6 * cm, 6 * cm, 2.4 * cm]),
         P("Referencias actuales (G2.1)", "Heading3"),
         tabla(ref, [3.4 * cm, 1.8 * cm, 4.6 * cm, 1.4 * cm, 1.5 * cm, 5 * cm], fuente=6.5),
         P("Vías, comunicación y traslado hacia cada destino: al CMI Lurín por pista asfaltada, comunicación por celular del "
           "ES y traslado en la ambulancia del ES; al Hospital María Auxiliadora por pista, comunicación por teléfono fijo "
           "del ES y traslado en la ambulancia del ES; al Hospital de Emergencias Villa El Salvador por pista, comunicación "
           "por celular del ES y traslado en ambulancia del SAMU."),
         P("Principales causas de referencia del C.S. Portada de Manchay en 2025 (G2.1.2): " +
           "; ".join(f"({i + 1}) {c} – {n}" for i, (c, n) in enumerate(CAUSAS_REF)) + "."),
         P("Referencias proyectadas con el proyecto (G2.2)", "Heading3"),
         P(f"Con el proyecto, los cuatro puestos vinculados referirán al {ES['corto']} (destino 1: ES de 12 horas con rol de "
           f"Puerta de Entrada, RENIPRESS {ES['renipress']}); el C.S. referirá a su vez a la zona sanitaria, {ZONA['nombre']} "
           f"(destino 2, RENIPRESS {ZONA['renipress']}), y al área sanitaria, {HOSP_2['nombre']} (destino 3, RENIPRESS "
           f"{HOSP_2['renipress']}). La referencia de los puestos al C.S. será por pista, con comunicación por celular del "
           "ES y traslado en la ambulancia del C.S.:"),
         tabla(proy, [4 * cm, 2 * cm, 4 * cm, 2 * cm, 5.4 * cm], fuente=7),
         P("Otros servicios cercanos (G2.4)", "Heading3"),
         P(f"Laboratorio referencial: {LABORATORIO['nombre']}, RENIPRESS {LABORATORIO['renipress']}, a {LABORATORIO['tiempo']} min. "
           f"Centro de salud mental comunitario: {CSMC['nombre']}, RENIPRESS {CSMC['renipress']}, a {CSMC['tiempo']} min."),
         P("Perfil epidemiológico 2025 del C.S. Portada de Manchay (G2.5)", "Heading3"),
         tabla(morb, [1 * cm, 9.5 * cm, 2 * cm, 1.6 * cm], fuente=7),
         PageBreak(),
         P("Cartera de servicios actual del área de influencia (G2.3) – captura del aplicativo de la DIRIS", "Heading3")]
    im = imagen_tabla([["Servicio"] + CARTERA_COLS] + [[s] + ["X" if m == "X" else "" for m in marcas] for s, marcas in CARTERA],
                      [340, 110, 150, 150, 150, 130, 160], "Cartera de servicios por establecimiento (X = brinda el servicio)")
    e += [RLImage(png(im, 0.5), width=17.5 * cm, height=17.5 * cm * im.height / im.width),
          Spacer(1, 10), P("Atentamente,"), P(f"{DIRECTORA_DIRIS} – Directora General de la DIRIS Lima Sur")]
    pdf("03_Oficio_DIRIS_Lima_Sur_RIS_Referencias.pdf", e)


# ------------------------------------------------------------------ 04 planteamiento técnico (Word; cronograma en imagen)

def doc04():
    d = Document()
    d.styles["Normal"].font.size = Pt(9.5)
    d.add_paragraph(AVISO)
    d.add_heading("PLANTEAMIENTO TÉCNICO, COSTOS, CRONOGRAMA Y O&M – FTE C.S. PORTADA DE MANCHAY", 1)

    def t(filas):
        tb = d.add_table(rows=0, cols=len(filas[0]))
        tb.style = "Table Grid"
        for f in filas:
            cs = tb.add_row().cells
            for c, v in zip(cs, f):
                c.text = str(v)
        return tb

    d.add_heading("1. Terreno y sistema constructivo (alternativa 1)", 2)
    d.add_paragraph(f"Terreno nuevo donado por la Municipalidad Distrital de Pachacámac: Mz. K, Lote 1, Av. Víctor Malásquez "
                    f"km 4.5, sector Portada II, Manchay. Forma casi cuadrada y pendiente suave (3 %). Según el levantamiento "
                    f"topográfico de mayo de 2026, el área del terreno es de {m2(AREA_TOPOGRAFIA)} (el área inscrita está en el "
                    f"certificado registral).")
    d.add_paragraph("Servicios básicos: agua potable y alcantarillado con factibilidad de SEDAPAL, energía eléctrica de Luz del "
                    "Sur (suministro trifásico 380/220 V), telefonía e internet por fibra óptica. Se propone cisterna de 40 m3 "
                    "y tanque elevado.")
    d.add_paragraph("Zonificación compatible para salud: NO (zonificación vigente RDM; la municipalidad tramita el cambio a H2). "
                    "Terreno accesible: SÍ (frente a la Av. Víctor Malásquez, vía asfaltada con transporte público). Áreas de "
                    "amortiguamiento: SÍ (retiros de 5 m en todo el perímetro).")
    d.add_paragraph("Otras variables del terreno: no se evidencian restos arqueológicos (CIRA no requerido), no es zona de "
                    "relleno, no hay fallas geológicas y no está cerca de ríos ni del litoral.")
    d.add_paragraph("Sistema constructivo: CONVENCIONAL – sistema dual de concreto armado y albañilería confinada de 2 niveles, "
                    "con losas aligeradas y cobertura de losa con impermeabilizante.")

    d.add_heading("2. Plazos por etapa (E2.1)", 2)
    t([["Etapa", "Alternativa 1 (meses)", "Alternativa 2 (meses)"]] +
      [[k, MESES[k], MESES_ALT2[k]] for k in MESES] + [["Fase de funcionamiento", FUNCIONAMIENTO, FUNCIONAMIENTO]])

    d.add_heading("3. Metas físicas (alternativa 1)", 2)
    t([["Acción", "Unidad", "Cantidad", "Dimensión (m2)"]] +
      [[a, u, "" if q is None else q, "" if s is None else miles(s)] for a, u, q, s in METAS])

    d.add_heading("4. Costos de inversión (alternativa 1)", 2)
    filas = [["Componente / acción", "Precio de mercado (S/)", "Precio social (S/)"]]
    filas += [[n, miles(c), miles(social(c))] for n, c in COSTOS + EQUIPOS + INTANGIBLES]
    filas += [["Expediente técnico", miles(EXPEDIENTE), miles(social(EXPEDIENTE))],
              ["Supervisión", miles(SUPERVISION), miles(social(SUPERVISION))],
              ["Liquidación", miles(LIQUIDACION), miles(social(LIQUIDACION))],
              ["TOTAL", miles(TOTAL), miles(TOTAL_SOCIAL)]]
    t(filas)
    d.add_paragraph(f"Factor de corrección a precios sociales: {FACTOR_SOCIAL}. No hay plan de contingencia en la alternativa 1.")
    d.add_paragraph("Fechas: " + "; ".join(f"{k}: {a} a {b}" for k, (a, b) in FECHAS.items()) +
                    " (el expediente técnico incluye su revisión y aprobación).")

    d.add_heading("5. Cronograma de inversión (E2.4.4.3)", 2)
    d.add_paragraph(f"Fecha prevista de inicio de ejecución (mes 1 del cronograma, contratación del expediente técnico): "
                    f"{INICIO_CRONOGRAMA}. Tipo de periodo: trimestres. Número de periodos: {PERIODOS}. El cronograma de "
                    "ejecución financiera por trimestre es el del cuadro siguiente (captura de la hoja de cálculo de costos):")
    cab = ["Rubro"] + [f"T{k}" for k in range(1, PERIODOS + 1)] + ["Total"]
    filas = [cab]
    for rubro, montos in CRONOGRAMA.items():
        filas.append([rubro] + [miles(montos[k]) if k in montos else "-" for k in range(1, PERIODOS + 1)] + [miles(sum(montos.values()))])
    tot = [sum(m.get(k, 0) for m in CRONOGRAMA.values()) for k in range(1, PERIODOS + 1)]
    filas.append(["TOTAL"] + [miles(x) if x else "-" for x in tot] + [miles(TOTAL)])
    im = imagen_tabla(filas, [190] + [84] * PERIODOS + [96], "Cronograma de ejecución financiera – alternativa 1 (S/, por trimestre)")
    d.add_picture(png(im), width=DCm(17))

    d.add_heading("6. Costos de operación y mantenimiento incrementales (S/ por año)", 2)
    om_doc = dict(OM, Remuneraciones=REMUN_DICE)  # el cuadro sale con el error que corrige el correo 08
    t([["Rubro", "Año 1", "Años 2 a 10"]] + [[k, miles(v), miles(v)] for k, v in om_doc.items()] +
      [["Mantenimiento de infraestructura", miles(MANT["Infraestructura"]), miles(MANT["Infraestructura"])],
       ["Mantenimiento de equipamiento", miles(MANT["Equipamiento"]), miles(MANT["Equipamiento"])]])
    d.add_paragraph("Los montos son incrementales (con proyecto menos sin proyecto) y se mantienen durante los 10 años de "
                    "la fase de funcionamiento.")

    d.add_heading("7. Impactos ambientales (iguales para las dos alternativas)", 2)
    t([["Impacto", "Fase", "Tipo", "Medidas de mitigación"]] + [list(x) for x in IMPACTOS])

    d.add_heading("8. Alternativa 2", 2)
    d.add_paragraph(f"Ampliación en el terreno actual ({TERRENO_ACTUAL}): demolición de los módulos existentes y "
                    "construcción de un edificio de 3 niveles. Sistema constructivo CONVENCIONAL: sistema aporticado de "
                    "concreto armado de 3 niveles con tabiquería de albañilería. Requiere plan de contingencia (local "
                    "alquilado y adecuado durante la obra).")
    d.add_paragraph("Metas de infraestructura de la alternativa 2 (el resto de metas es igual a la alternativa 1): " +
                    "; ".join(f"{k}: " + (f"{q} ambientes, " if q else "") + f"{miles(s)} m2" for k, (q, s) in ALT2_METAS.items()) + ".")
    d.add_paragraph("Costos de inversión de la alternativa 2 (solo por rubro, a precios de mercado):")
    t([["Rubro", "Precio de mercado (S/)"]] + [[n, miles(c)] for n, c in ALT2_COSTOS] + [["TOTAL", miles(ALT2_TOTAL)]])
    d.add_paragraph(f"Cronograma de la alternativa 2: inicio {INICIO_CRONOGRAMA}, {ALT2_PERIODOS} periodos trimestrales. "
                    f"Plazo total de la fase de ejecución: {FASE_EJECUCION_ALT2} meses. Costo anual de operación y "
                    f"mantenimiento incremental de la alternativa 2: S/ {miles(ALT2_OM_TOTAL)} (no se desagregó por rubro).")
    d.save(SALIDA / "04_Planteamiento_Tecnico_Costos_Cronograma_OyM.docx")


# ------------------------------------------------------------------ 05 diagnóstico (PowerPoint)

def doc05():
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.867), PCm(19.05)
    blanco = prs.slide_layouts[6]

    def diapositiva(titulo):
        s = prs.slides.add_slide(blanco)
        tf = s.shapes.add_textbox(PCm(1), PCm(0.4), PCm(31.8), PCm(1.6)).text_frame
        tf.text = titulo
        tf.paragraphs[0].runs[0].font.size = PPt(24)
        tf.paragraphs[0].runs[0].font.bold = True
        pie = s.shapes.add_textbox(PCm(1), PCm(18.1), PCm(31.8), PCm(0.8)).text_frame
        pie.text = AVISO
        pie.paragraphs[0].runs[0].font.size = PPt(9)
        pie.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xC8, 0x1E, 0x1E)
        return s

    def texto(s, t, y, alto=1.2, tam=14):
        tf = s.shapes.add_textbox(PCm(1), PCm(y), PCm(31.8), PCm(alto)).text_frame
        tf.word_wrap = True
        tf.text = t
        for p in tf.paragraphs:
            for r in p.runs:
                r.font.size = PPt(tam)

    def tabla_ppt(s, filas, y, anchos, tam=11, alto=0.62):
        gt = s.shapes.add_table(len(filas), len(filas[0]), PCm(1), PCm(y), PCm(sum(anchos)), PCm(alto * len(filas))).table
        for j, w in enumerate(anchos):
            gt.columns[j].width = PCm(w)
        for i, f in enumerate(filas):
            for j, v in enumerate(f):
                c = gt.cell(i, j)
                c.text = str(v)
                for p in c.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size = PPt(tam)

    s = diapositiva("Diagnóstico del C.S. Portada de Manchay (I-3) – taller con la UF de la DIRIS Lima Sur")
    texto(s, f"Establecimiento de 12 horas con rol de Puerta de Entrada – RENIPRESS {ES['renipress']} – {RIS['sector']}. "
             "Elaborado por el equipo formulador (Arq. Lucía Benavides Prado e Ing. Civil Óscar Huamaní Tello), junio de 2026.", 3, 2)

    s = diapositiva("1. Cumplimiento de normas técnicas (E1.1.3.3)")
    tabla_ppt(s, [["UPSS / actividad", "Factor", "Norma", "N°", "B", "R", "M", "Estado situacional"]] +
              [[u, f, "NTS 113-MINSA/DGIEM" if f != "Recursos humanos" else "R.M. N° 176-2014/MINSA", n, b, r, m, est]
               for u, f, n, b, r, m, est, _ in NTS], 2.4, [6.2, 3.2, 4.6, 1.2, 1.1, 1.1, 1.1, 13.3], tam=10)

    s = diapositiva("2. Oferta sin proyecto (E1.1.3.4)")
    texto(s, f"Factor productivo que se está optimizando: {FACTOR_OPTIMIZADO} (los consultorios existentes se usan en dos "
             "turnos de 6 horas). La oferta sin proyecto es el mínimo de la oferta de recursos humanos (OH), de "
             "infraestructura (OI) y de equipamiento (OE). H2 = horas anuales por profesional; H3 = factor de "
             "disponibilidad; H4 = H2 × H3.", 2.2, 2.4, 13)
    tabla_ppt(s, [["Servicio", "Oferta sin PI", "H1", "H2", "H3", "H4", "H5", "I1", "I2", "I3", "I4", "E1", "E2", "E3", "E4"]] +
              [[o[0]] + [miles(x) if isinstance(x, int) and x >= 1000 else x for x in o[1:]] for o in OFERTA],
              5.2, [6.4] + [1.8] + [1.85] * 13, tam=10)

    s = diapositiva("3. Sección H – Ambientes actuales del establecimiento (situación sin proyecto)")
    tabla_ppt(s, [["UPSS", "Ambiente", "Exclusivo / Funcional (NTS)", "Funcional con", "Cantidad", "Área actual total (m2)"]] +
              [[u, a, tipo, con or "-", n, f"{area:.1f}"] for u, a, tipo, con, n, area in AMB_ACTUALES],
              2.4, [5.6, 8.2, 5, 5.4, 2.6, 4.6], tam=11)

    for bloque, grados in SEGURIDAD.items():
        s = diapositiva(f"4. Grado de seguridad – bloque de {bloque} (evaluación de la UPSS {bloque})")
        texto(s, "Evaluación de campo, mayo de 2026. Solo se evaluó este bloque: las demás UPSS no fueron evaluadas.", 2.1, 1, 12)
        tabla_ppt(s, [["Criterio", "Bajo", "Medio", "Alto"]] +
                  [[c, "X" if g == "Bajo" else "", "X" if g == "Medio" else "", "X" if g == "Alto" else ""]
                   for c, g in zip(CRITERIOS, grados)], 3.3, [14, 3, 3, 3], tam=12)

    mitad = (len(PMF) + 1) // 2
    for parte, filas in enumerate((PMF[:mitad], PMF[mitad:]), start=1):
        s = diapositiva(f"5. Programa médico funcional CON PROYECTO (ambientes de la alternativa 1) – parte {parte} de 2")
        tabla_ppt(s, [["UPSS", "Ambiente", "Cantidad con proyecto"]] + [[u, a, n] for u, a, n in filas],
                  2.3, [7, 16, 5], tam=11, alto=0.58)

    s = diapositiva("6. Accesibilidad y referencia actual")
    texto(s, f"Tiempo de traslado del {ES['corto']} al {ZONA['nombre']} (zona sanitaria): {T_ES_ZONA_PPT} min en ambulancia, "
             f"{D_ES_ZONA_PPT} km por la Av. Víctor Malásquez y la Antigua Panamericana Sur (medición del equipo formulador, "
             "mayo de 2026, en hora punta).", 2.4, 3, 16)
    prs.save(SALIDA / "05_Diagnostico_ES_Ambientes_PMF.pptx")


# ------------------------------------------------------------------ 06 foto del cuadro de peligros

def doc06():
    im = imagen_tabla(PELIGROS, [150, 90, 80, 130, 175, 380], "Cuadro 6. Peligros identificados en el terreno nuevo (J6)", escala=2)
    im = im.rotate(-1.5, expand=True, fillcolor=(205, 200, 190)).filter(ImageFilter.GaussianBlur(1.0))
    fondo = Image.new("RGB", (im.width + 140, im.height + 180), (188, 180, 166))
    fondo.paste(im, (70, 90))
    fondo.convert("RGB").save(SALIDA / "06_Foto_cuadro_peligros_terreno.jpg", quality=72)


# ------------------------------------------------------------------ 07 escaneado: transferencia, registro y acta de O&M

def pagina_escaneada(lineas, tablas, archivo_png):
    """Dibuja una página A4 como si fuera escaneada: texto y tablas en una imagen inclinada y con ruido."""
    W, H = 1240, 1754
    im = Image.new("RGB", (W, H), (250, 248, 242))
    d = ImageDraw.Draw(im)
    f, fb = fuente(22), fuente(24, True)
    y = 70
    for linea in lineas:
        if linea == "<tabla>":
            filas, anchos = tablas.pop(0)
            for fila in filas:
                x = 70
                for w, celda in zip(anchos, fila):
                    d.rectangle([x, y, x + w, y + 38], outline=(60, 60, 60), width=2)
                    d.text((x + 6, y + 8), str(celda), fill=(20, 20, 20), font=f)
                    x += w
                y += 38
            y += 20
            continue
        d.text((70, y), linea, fill=(20, 20, 20), font=fb if linea.isupper() else f)
        y += 36
    d.text((70, H - 60), AVISO, fill=(200, 30, 30), font=fuente(18))
    im = im.rotate(-1.1, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))
    im.save(archivo_png)


def doc07():
    p1 = ["MUNICIPALIDAD DISTRITAL DE PACHACÁMAC", f"{ACUERDO.upper()}", "Pachacámac, 14 de abril de 2026", "",
          "El Concejo Municipal, en sesión ordinaria del 10 de abril de 2026, por UNANIMIDAD, ACORDÓ:",
          "Artículo 1.- Aprobar la TRANSFERENCIA EN DONACIÓN a favor del Ministerio de Salud del",
          "predio municipal ubicado en la Mz. K, Lote 1, Av. Víctor Malásquez km 4.5, sector Portada II,",
          f"Manchay, inscrito en la Partida Electrónica N° {PARTIDA} del Registro de Predios de Lima,",
          "para la construcción del nuevo local del C.S. Portada de Manchay.",
          "Artículo 2.- Encargar a la Gerencia Municipal la emisión de la resolución administrativa de",
          "transferencia y los actos necesarios para su inscripción registral.", "",
          "(firma y sello) Alcalde de la Municipalidad Distrital de Pachacámac", "", "",
          "RESOLUCIÓN DE GERENCIA MUNICIPAL N° 112-2026-GM/MDP",
          "Pachacámac, 22 de abril de 2026", "",
          "SE RESUELVE:",
          "Artículo 1.- TRANSFERIR en donación al Ministerio de Salud el predio descrito en el",
          f"{ACUERDO}, con un área de {m2(AREA_PARTIDA)} y un perímetro de {PERIMETRO:.2f} m.",
          "El predio tiene libre disponibilidad: está libre de ocupantes y no tiene cargas ni gravámenes.",
          "Artículo 2.- Pasos pendientes del saneamiento: la Oficina de Patrimonio de la DIRIS Lima Sur",
          "inscribirá la transferencia a favor del MINSA ante SUNARP en un plazo de 6 meses.", "",
          "(firma y sello) Gerente Municipal"]
    p2 = ["SUPERINTENDENCIA NACIONAL DE LOS REGISTROS PÚBLICOS", "CERTIFICADO REGISTRAL INMOBILIARIO (resumen)", "",
          f"Partida Electrónica: {PARTIDA}     Registro de Predios de Lima",
          "Titular registral: MUNICIPALIDAD DISTRITAL DE PACHACÁMAC",
          "Ubicación: Mz. K, Lote 1, Av. Víctor Malásquez km 4.5, sector Portada II, Manchay",
          f"Área inscrita: {m2(AREA_PARTIDA)}          Perímetro: {PERIMETRO:.2f} m", "",
          "LINDEROS Y MEDIDAS PERIMÉTRICAS", "<tabla>",
          "Cargas y gravámenes: ninguno.   Zonificación vigente: RDM (Residencial de Densidad Media).",
          "Observación: la transferencia en donación a favor del MINSA está pendiente de inscripción.", "",
          "(sello y firma del registrador)"]
    p3 = ["DIRECCIÓN DE REDES INTEGRADAS DE SALUD LIMA SUR", ACTA_OYM.upper(), "",
          "En Barranco, a los 20 días de julio de 2026, la " + UE_OYM.split(" – ")[0] + " – DIRIS Lima Sur,",
          "representada por su Directora General, se compromete a asumir la operación y el mantenimiento",
          "del PI «Ampliación de los servicios de salud del C.S. Portada de Manchay - I-3», garantizando",
          "los recursos para remuneraciones, servicios, insumos y mantenimiento durante los 10 años.", "",
          f"Costo anual de operación y mantenimiento incremental: S/ {miles(OM_TOTAL)}.",
          f"Índice de cobertura de los costos de operación y mantenimiento incrementales: {INDICE_COBERTURA:.2f}", "",
          "Firmado en señal de conformidad:", "", f"{DIRECTORA_DIRIS} – Directora General",
          f"{UF[2]} – Responsable de la UF"]
    nombres = []
    for i, (lineas, tablas) in enumerate([(p1, []), (p2, [([["Lindero", "Colindante", "Medida (m)"]] +
                                                            [[a, b, f"{c:.2f}"] for a, b, c in LINDEROS], [180, 520, 200])]),
                                          (p3, [])], start=1):
        nombre = SALIDA / f"_p{i}.png"
        pagina_escaneada(lineas, tablas, nombre)
        nombres.append(nombre)
    c = canvas.Canvas(str(SALIDA / "07_Acuerdo_Concejo_Transferencia_y_Acta_OyM_ESCANEADO.pdf"), pagesize=A4)
    for nombre in nombres:
        c.drawImage(str(nombre), 0, 0, width=A4[0], height=A4[1])
        c.showPage()
    c.save()
    for nombre in nombres:
        nombre.unlink()


# ------------------------------------------------------------------ 08 correo con la fe de erratas

def doc08():
    (SALIDA / "08_Correo_fe_de_erratas_OyM.txt").write_text(f"""{AVISO}

De: {FORMULADOR} <formulacion.ficticia@example.org>
Para: UF DIRIS Lima Sur <uf.ficticia@example.org>
Fecha: 02/09/2026 09:14
Asunto: FE DE ERRATAS - Planteamiento técnico (doc. 04), costos de O&M

Buenos días, Ing. Mendívil:

Al revisar el Word del planteamiento técnico (04) encontré un error en el cuadro 6 "Costos de operación y
mantenimiento incrementales":

  DICE:        Remuneraciones   S/ {miles(REMUN_DICE)} por año (años 1 a 10)
  DEBE DECIR:  Remuneraciones   S/ {miles(REMUN_DEBE)} por año (años 1 a 10)

Se había omitido un técnico de farmacia para el turno de la tarde. Los demás rubros del cuadro no cambian.
El monto anual del Acta de Compromiso de O&M y el índice de cobertura ({INDICE_COBERTURA:.2f}) ya consideran el monto
corregido. Por favor, usen el valor corregido al llenar la ficha.

Saludos,
{FORMULADOR}
Equipo formulador
""", encoding="utf-8")


# ------------------------------------------------------------------ LEEME

def leeme():
    total_morb = sum(n for _, n in MORBILIDAD) + OTRAS_CAUSAS
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: {PROYECTO}
Plantilla: FTE Salud (fte-salud). Súbelos a la pestaña Archivos de una ficha FTE Salud NUEVA (todo menos LEEME y
esperado.json). Códigos reales para las fórmulas: ES {ES['renipress']} (UBIGEO {ES['ubigeo']}); vinculados
{', '.join(v[0] for v in VINCULADOS)} (son 4: la fila del 5º queda vacía); zona sanitaria {ZONA['renipress']} (UBIGEO
{ZONA['ubigeo']}); referencias {HOSP_2['renipress']} y {HOSP_3['renipress']}; laboratorio {LABORATORIO['renipress']};
CSMC {CSMC['renipress']}. Todo lo demás es inventado.

Archivos:
  01 PDF   Resumen ejecutivo (texto)
  02 XLSX  Población por edades (una fila por establecimiento) y producción HIS (una fila por establecimiento y UPSS)
  03 PDF   Oficio de la DIRIS Lima Sur. OJO: la CARTERA DE SERVICIOS (G2.3) solo está en una IMAGEN de la pág. 3
  04 DOCX  Planteamiento técnico. OJO: el CRONOGRAMA FINANCIERO por trimestre solo está en una IMAGEN pegada
  05 PPTX  Diagnóstico: NTS, oferta, ambientes actuales (H1), grado de seguridad (H2), PMF con proyecto, accesibilidad
  06 JPG   Foto de celular del cuadro de peligros del terreno nuevo (J6: solo aquí)
  07 PDF   TOTALMENTE ESCANEADO (sin texto): Acuerdo de Concejo, resolución de transferencia, certificado registral
           (área, perímetro, linderos) y Acta de compromiso de O&M (UE, número del acta, índice de cobertura)
  08 TXT   Correo con la FE DE ERRATAS de las remuneraciones de O&M

Ramas que prueba (distintas de Sabogal y Bretaña): LIMA y CALLAO / URBANA; I5 AMPLIACIÓN; sector SALUD (pliego
Ministerio de Salud) en OPMI, UF y UEI; espacio geográfico LOCAL; Sección A: capacidad > 20 %, Acuerdo de Concejo y
resolución de TRANSFERENCIA, criterios de TERRENO NUEVO, SE PREVÉ PROPUESTA DE ZONIFICACIÓN URBANA; RIS SIMULADA;
4 vinculados; indicador "Pacientes atendidos"; cronograma en TRIMESTRES ({PERIODOS}); fuente RECURSOS POR OPERACIONES
OFICIALES DE CRÉDITO; infraestructura por contrata y equipamiento por administración directa; alternativa 1 SIN
plan de contingencia; alternativa 2 CONVENCIONAL en el terreno actual con contingencia y costos solo por rubro.

Qué debería llenar (resumen):
  A: C6 capacidad > 20 %, C10 no se duplica, K12 Si, C16 Acuerdo de Concejo + resolución de TRANSFERENCIA (no cesión
     en uso, no "partida a nombre del MINSA": la partida sigue a nombre de la municipalidad), C20 terreno nuevo,
     I20 SE PREVÉ PROPUESTA DE ZONIFICACIÓN URBANA.
  B-F: C69 {ES['renipress']}; D1-D3 SALUD / Ministerio de Salud; E1.1.1 5 localidades con coordenadas; E1.1.3.2 las 3
     UPSS del ES (no las filas de los vinculados); E1.1.3.3 y E1.1.3.4 del 05; E1.3.1 Pacientes atendidos
     {miles(INDICADOR[1])} -> {miles(INDICADOR[2])}; E2.1 meses por etapa del 04 (alt. 1 y alt. 2); E2.4.1 PMF con
     proyecto (05); impactos (04, también en Alt 2: "iguales para las dos alternativas"); E2.4.3 metas; E2.4.4.2
     costos con precio social y fechas; E2.4.4.3 inicio {INICIO_CRONOGRAMA},
     trimestres, {PERIODOS} y los montos por trimestre de la IMAGEN; E2.4.4.5 O&M 10 años; E3 UE, acta, índice
     {INDICE_COBERTURA:.2f} (escaneado 07); F viable, fecha 28/08/2026 (escrita "{FECHA_FORMULACION}").
  G: RIS Simulada; F9 {ZONA['ubigeo']}, F10 {ES['ubigeo']}; G1.2/G1.3 población por edades; G2.1 filas 44 (ES, 3
     destinos) y 45-48 (vinculados al CMI Lurín); G2.1.2 causas de referencia desde la fila 92; G2.2 vinculados al
     ES; G2.3 cartera (IMAGEN): E = CMI Lurín, F-I = vinculados, J vacía, K = el ES; G2.4; G2.5 ({miles(total_morb)}
     casos); G3 medicina general y familiar.
  H: ambientes actuales (H1, diapositiva 3 del 05) y grado de seguridad de DOS bloques: Consulta Externa (filas
     58-68) y Urgencias - Emergencias (filas 94-104), cada uno con sus propios grados. Medicina familiar (H1 fila 10)
     y toma de muestras (fila 39) no se juzgan: la oferta y el cuadro de NTS los mencionan, la diapositiva H1 no.
  I: PMF.  J: terreno nuevo (07, 04) y peligros (06).
  Alt 2: terreno actual, CONVENCIONAL, costos por rubro (sin precio social), {ALT2_PERIODOS} trimestres; metas: las
     5 que da el 04 y, como dice "el resto de metas es igual a la alternativa 1", las demás de la alternativa 1.

Conflictos puestos a propósito (deben salir como conflicto, con las dos opciones):
  1. Tasa de crecimiento (AF60): {pct(TASA_INEI)} (INEI, resumen 01) vs {pct(TASA_DIRIS)} (DIRIS, oficio 03).
  2. Tiempo y distancia del ES al CMI Lurín (G2.1, G!H44 / G!I44): {T_ES_ZONA_OFICIO} min / {D_ES_ZONA_OFICIO} km (oficio 03)
     vs {T_ES_ZONA_PPT} min / {D_ES_ZONA_PPT} km (diapositiva de accesibilidad, 05).
  3. Área del terreno (J!E23): {m2(AREA_PARTIDA)} (certificado registral y resolución, escaneado 07) vs
     {m2(AREA_TOPOGRAFIA)} (levantamiento topográfico, 04).

Fe de erratas (vale la corrección, no es conflicto): el correo 08 corrige las remuneraciones de O&M del cuadro 6 del
04: DICE S/ {miles(REMUN_DICE)}, DEBE DECIR S/ {miles(REMUN_DEBE)} (I624 ... AA624).

Trampas:
  - Parte tomada por total: el 01 dice "fase de ejecución de {FASE_EJECUCION} meses ... ejecución física {EJEC_FISICA} meses";
    la "Ejecución del proyecto" (N218) son {MESES['Ejecución del proyecto (obra)']} meses (04). Alt. 2: S218 = {MESES_ALT2['Ejecución del proyecto (obra)']}, no {FASE_EJECUCION_ALT2}.
  - Inicio del cronograma (I575) = {INICIO_CRONOGRAMA} (mes 1: contratación del ET), no el inicio de la obra (01/04/2028).
  - Actual vs con proyecto: H1 (ambientes actuales, 05) no es el PMF (con proyecto, 05): p. ej. medicina general 2
    actuales vs 4 con proyecto; CRED 1 vs 2.
  - Grado de seguridad evaluado solo para Consulta Externa y Urgencias: los otros bloques y las columnas T-V quedan
    vacíos; no copiar un bloque en otro.
  - Rótulos en celdas de cantidad: en metas, "Consultorio", "Documento", "Informe" son la unidad (rótulo de la fila),
    no la cantidad.
  - "Exclusivo / Funcional" es el rótulo fijo de la NTS: no va en "Funcional con" (H!D).
  - No transmisibles (2) y cáncer (1) están en filas en orden distinto en E2.4.1 (422/423) y en la Sección I (33/32).
  - La medida "Cerco perimétrico y vigilancia permanente" no está en la lista de X683: esa celda queda vacía.
  - Alternativa 1 sin contingencia: U551, U565, U567, X520, J700 y las filas de contingencia del cronograma, vacías
    (no "0"). Alternativa 2: sin precio social (columna W vacía), sin fechas y O&M solo total (filas 166-181 vacías).
  - Ningún documento da el cronograma de METAS FÍSICAS (filas 582-592; Alt 2 filas 124-134) ni los montos por
    periodo de la alternativa 2 (filas 139-149): quedan vacíos, no se deducen de las fechas.

Controles: costo total alt. 1 {soles(TOTAL)}; a precios sociales S/ {miles(TOTAL_SOCIAL)}; alt. 2 {soles(ALT2_TOTAL)}.
""", encoding="utf-8")


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for p in SALIDA.iterdir():
        if p.name != "esperado.json":
            p.unlink()
    doc01(); doc02(); doc03(); doc04(); doc05(); doc06(); doc07(); doc08(); leeme()
    print("listo:", SALIDA, sorted(p.name for p in SALIDA.iterdir()))
    print(f"TOTAL {TOTAL}  TOTAL_SOCIAL {TOTAL_SOCIAL}  ALT2 {ALT2_TOTAL}  OM {OM_TOTAL}")
