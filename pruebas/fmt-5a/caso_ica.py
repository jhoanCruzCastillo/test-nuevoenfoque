"""Programa de inversión: agua potable rural en varios distritos."""
from motor_casos import *  # noqa: F403

TITULO = "Ica: programa de agua y saneamiento rural (programa de inversión, costos 8.2)"
TIPO = "PROGRAMA"
NOMBRE = "Programa de inversión para el mejoramiento y ampliación del servicio de agua potable rural en los distritos de Santiago, Ocucaje y Yauca del Rosario, provincia y departamento de Ica"
_g = ("Gobierno Regional", "Gobierno Regional de Ica", "Gobierno Regional de Ica")
OPMI = (*_g, "Subgerencia de Programación Multianual de Inversiones", "Econ. Lourdes Hernández Uchuya")
UF = (*_g, "Subgerencia de Estudios y Proyectos", "Ing. Alfredo Mendoza Cabrera")
UEI = (*_g, "Gerencia Regional de Infraestructura", "Ing. Rosa Elena Tipismana Soto")
UE = ("Gobierno Regional de Ica", "0913", "Región Ica – Sede Central")
FUNCION = ("18 Saneamiento", "040 Saneamiento", "0089 Saneamiento rural", "Vivienda, Construcción y Saneamiento", "Servicio de agua potable rural", "Sistema de saneamiento rural")
SERVICIOS2 = [("0089 Saneamiento rural", "Servicio de saneamiento – alcantarillado u otras formas de disposición sanitaria de excretas rural")]
BRECHAS = [("Servicio de agua potable rural", "Porcentaje de población rural que no tiene acceso al servicio de agua potable mediante red pública o pileta pública", "COBERTURA", "22.9", "Personas", 7430)]
PLANES = [(3, "L3.7 sobre el acceso al agua segura y al saneamiento", "OEI.06 Ampliar los servicios de agua y saneamiento en el departamento", "AEI.06.01 Sistemas de agua potable sostenibles en el ámbito rural")]
HIPOTESIS = [("La población rural de tres distritos de Ica consume agua que no es segura.", "En 41 caseríos el agua se compra a camiones cisterna o se toma de pozos sin cloración. El 27 % de los niños menores de tres años tuvo diarrea en el último año.")]
ALTERNATIVAS = ["Ejecutar por etapas seis proyectos de agua potable por bombeo solar con conexiones domiciliarias y asistencia técnica a las organizaciones comunales."]
COSTOS = [46800000, 3950000, 2140000, 860000]
OYM_SI = False
OYM = "La unidad ejecutora no financiará la operación ni el mantenimiento: se cubren con la cuota familiar."
PRIVADA = "Juntas Administradoras de Servicios de Saneamiento (JASS) de los caseríos atendidos"
RIESGOS = {4: "Si la cuota familiar no se paga, los sistemas dejarán de clorar el agua.", 6: "Hay disputas entre caseríos por el uso de los pozos."}
BENEFICIOS = {0: "Las familias dejan de comprar agua a los camiones cisterna y de acarrearla.", 1: "Aumenta el consumo de agua segura por persona."}
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 3, 690000, 1, [1, 3], [0, 4], [0]
ACTUALIZADO = (742500, F(2027, 3, 15), F(2027, 11, 30))  # noqa: F405
PROHIBIDOS = {c("H320"): [742500], c("J225"): [2140000], c("R118"): ["X"]}  # noqa: F405
DOCUMENTOS = [("01_Nota_del_programa.docx", "Nota de concepto del programa", [s_idea, s_organos, s_funcion, s_problema, s_brecha]), ("02_Costos_y_gestion.pdf", "Costos, sostenibilidad y riesgos", [s_costos, s_sostenible, s_riesgos, s_documento]),  # noqa: F405
              ("03_Oficio_UF_scan.pdf", "Oficio de la Unidad Formuladora", [s_posterior])]  # noqa: F405
LEEME = """Qué prueba: programa de inversión (sin enfoque, sin sección 4 y con los costos en 8.2), un servicio adicional de saneamiento, operación a cargo de las JASS, dos fuentes y dos modalidades, y la sección B con un costo distinto del inicial.
Sin dato: las cuatro preguntas de 1.a, código de idea."""
