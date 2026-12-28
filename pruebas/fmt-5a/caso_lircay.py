"""Colegio secundario: proyecto simple de hasta 750 UIT, sin test."""
from motor_casos import *  # noqa: F403

TITULO = "Lircay: mejoramiento y ampliación de un colegio secundario (PI de hasta 750 UIT, ficha simplificada, sin test)"
TIPO = "PI"
NOMBRE = "Mejoramiento y ampliación del servicio de educación secundaria en la I.E. Micaela Bastidas del centro poblado Ocopa, distrito de Lircay, provincia de Angaraes, departamento de Huancavelica"
COMPETENCIA = "La Municipalidad Provincial de Angaraes tiene la competencia para formular y evaluar proyectos de infraestructura educativa en su ámbito (Ley N° 27972, artículo 82), por lo que no requiere convenio."
_m = ("Gobierno Local", "Municipalidad Provincial de Angaraes")
OPMI = (*_m, "Municipalidad Provincial de Angaraes", "Oficina de Programación Multianual de Inversiones", "Econ. Nélida Taipe Huamaní")
UF = (*_m, "Municipalidad Provincial de Angaraes", "Subgerencia de Estudios y Proyectos", "Ing. Rubén Ccora Paucar")
UEI = (*_m, "Municipalidad Provincial de Angaraes", "Gerencia de Infraestructura y Desarrollo Territorial", "Ing. Sonia Quispe Lizana")
UE = ("Municipalidad Provincial de Angaraes", "300985", "Municipalidad Provincial de Angaraes – Lircay")
FUNCION = ("22 Educación", "047 Educación básica", "0105 Educación secundaria", "Educación", "Servicio de educación secundaria", "Educación secundaria")
NATURALEZA = "mejoramiento y ampliación"
AREA = [("Huancavelica", "Angaraes", "Lircay", "Ocopa", "-12.9468, -74.7391"), ("Huancavelica", "Angaraes", "Lircay", "Pampas del Carmen", "-12.9602, -74.7510")]
UPS = [("1482075", "I.E. Micaela Bastidas de Ocopa", "NO LINEAL", "Huancavelica", "Angaraes", "Lircay", "Ocopa", "-12.9471, -74.7388")]
PELIGRO = [("la I.E. Micaela Bastidas", "lluvias intensas")]
DIRECTA = [("Estudiantes de 12 a 16 años matriculados", "Alumnos", 186, 2026, "Huancavelica", "Angaraes", "Lircay", "Ocopa")]
INDIRECTA = [("Familias de los estudiantes", "Personas", 742, 2026, "Huancavelica", "Angaraes", "Lircay", "Ocopa")]
BRECHAS = [("Servicio de educación secundaria", "Porcentaje de locales educativos con el servicio de educación secundaria con capacidad instalada inadecuada", "CALIDAD", "94.61", "Locales educativos", 1)]
PLANES = [(3, "L3.2 sobre la mejora de los aprendizajes y la infraestructura educativa", "OEI.03 Mejorar los servicios educativos en la provincia", "AEI.03.02 Infraestructura educativa adecuada en beneficio de los estudiantes")]
HIPOTESIS = [("Los estudiantes de secundaria de Ocopa acceden a un servicio educativo en condiciones inadecuadas.",
              "El local tiene cuatro aulas de adobe con más de cuarenta años, sin laboratorio ni servicios higiénicos suficientes. En 2026 dos secciones comparten aula y el 21 % de los egresados de primaria se matricula en Lircay.")]
ALTERNATIVAS = ["Demoler las aulas de adobe y construir un pabellón de dos pisos de concreto armado con cinco aulas, laboratorio y servicios higiénicos, con mobiliario y equipos.",
                "Reubicar el colegio en un terreno de la comunidad y construir módulos de un piso con cinco aulas, laboratorio y servicios higiénicos."]
COSTOS = [2684500, 214300, 168900, 0, 0, 42000, 0]
OTROS = [96000, 118500, 142700, 24600]
OYM_SI = False
OYM = "La municipalidad no asumirá la operación ni el mantenimiento del local: el personal y los gastos del servicio los paga el sector Educación."
ENTIDAD = ("447", "Gobierno Regional de Huancavelica", "a través de la UGEL Angaraes")
UE_OYM = ("302", "Educación Angaraes")
RIESGOS = {1: "Las lluvias de enero a marzo pueden paralizar la obra y alargar el plazo.", 6: "Algunos padres se oponen a demoler las aulas que levantó la comunidad."}
BENEFICIOS = {0: "Las familias ahorran el pasaje y el tiempo de viaje de los estudiantes que hoy van a Lircay.", 1: "Aumenta el número de estudiantes atendidos, de 186 a 235."}
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 0, 28500, 0, [1], [4], [0]
PROHIBIDOS = {c("H320"): [118500], c("J68"): ["Gobierno Regional de Huancavelica"], c("W21"): ["X"]}  # noqa: F405
DOCUMENTOS = [("01_Informe_de_la_idea.docx", "Informe de sustento de la idea de inversión", [s_idea, s_competencia, s_organos, s_funcion, s_lugar, s_poblacion]),  # noqa: F405
              ("02_Problema_y_brecha.pdf", "Problema, alternativas y alineamiento", [s_brecha, s_problema, s_riesgos]), ("03_Costos_y_sostenibilidad.pdf", "Costos, sostenibilidad y financiamiento", [s_costos, s_sostenible, s_documento])]  # noqa: F405
LEEME = """Qué prueba: el caso más corriente. Opera otra entidad (la municipalidad no asume la operación y mantenimiento), costo de la ficha distinto del costo del expediente, dos localizaciones y una sola unidad productora.
Sin dato: código de idea, BIM, convenio, dispositivo, unidades secundarias, test (no corresponde: menos de 750 UIT)."""
