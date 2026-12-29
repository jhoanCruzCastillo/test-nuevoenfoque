"""En prosa, con otras palabras. De control: no se usa para afinar."""
from motor_casos import *  # noqa: F403

TITULO = "Camaná: caminos vecinales contados de corrido (prosa, ministerio que transfiere, préstamo externo). De control"
NOMBRE = "Inversiones de rehabilitación y reposición en los caminos vecinales de las provincias de Camaná y Caravelí, departamento de Arequipa"
UPS = "Caminos vecinales"
LUGARES = [("Arequipa", "Camaná", None), ("Arequipa", "Caravelí", None)]
IOARR = [(REH, 7215000), (REP, 1184900)]
FUNCION = ("15 Transporte", "033 Transporte terrestre", "0066 Vías vecinales", "Transportes y Comunicaciones")
BRECHAS = [("Servicio de transitabilidad vial interurbana", "Porcentaje de la red vial vecinal no pavimentada con inadecuados niveles de servicio", "Kilómetros", "Nacional", 2024, 68.9, 62.4)]
_e = ("Transportes y Comunicaciones", "Ministerio de Transportes y Comunicaciones")
UF = (*_e, "Provías Descentralizado", "Ing. Edson Llerena Málaga")
UEI = (*_e, "Gerencia de Obras de Provías Descentralizado", "Ing. Zoila Portugal Benavente")
UE = (*_e, "Provías Descentralizado")
EJECUTA, FUENTE = [1], [0, 2]
UFS = [("Municipalidad Provincial de Camaná", "Oficina de Formulación de Proyectos"), ("Municipalidad Provincial de Caravelí", "Unidad Formuladora")]
PROHIBIDOS = {B.NO_CREDITO: ["X"], f"H{B.BLOQUE[0] + 6}": [68.9, 118], f"E{B.FTE[3]}": ["X"], f"L{B.BLOQUE[0] + 4}": [62.4]}


def informe(k, D, E):
    espera(k, E, s_idea, s_funcion, s_brecha)
    e_costos(k, E)
    D.h("De qué se trata")
    D.p("Los huaicos de 2025 dejaron 118 kilómetros de caminos vecinales con tramos cortados en Camaná y Caravelí, dos provincias de Arequipa. Interesa recuperar los tramos dañados y cambiar la maquinaria de conservación que ya cumplió su vida útil. La idea se llamará «" + NOMBRE + "» y abarca las dos provincias completas.")
    D.h("Números")
    D.p("Recuperar la infraestructura dañada, es decir, la rehabilitación, se calcula en S/ 7 215 000. La reposición de dos motoniveladoras y un cargador costará S/ 1 184 900. Son S/ 8 399 900 en total, sin contar S/ 95 000 que ya se gastaron en la evaluación de daños.")
    D.h("Clasificación y meta")
    D.p("Es una inversión de la función 15 Transporte, división funcional 033 Transporte terrestre, grupo funcional 0066 Vías vecinales, y el Sector responsable es Transportes y Comunicaciones. El servicio con brecha es el de transitabilidad vial interurbana.")
    D.p("La medida que usa el Sector es el porcentaje de la red vial vecinal no pavimentada con inadecuados niveles de servicio: 68.9 % a nivel nacional en 2024. La brecha se cuenta en kilómetros, y con estas inversiones se atienden 62.4.")


def arreglos(k, D, E):
    espera(k, E, s_organos)
    e_dinero(k, E)
    D.h("Arreglos institucionales")
    D.p("El registro lo hace Provías Descentralizado, unidad formuladora del Ministerio de Transportes y Comunicaciones, con el Ing. Edson Llerena Málaga como responsable. El ministerio pasará el dinero a las dos municipalidades, y cada una registrará sus propias IOARR: por la Municipalidad Provincial de Camaná lo hará su Oficina de Formulación de Proyectos, y por la Municipalidad Provincial de Caravelí, su Unidad Formuladora.")
    D.p("La Gerencia de Obras de Provías Descentralizado, del mismo ministerio, será la unidad ejecutora de inversiones; la dirige la Ing. Zoila Portugal Benavente. Provías Descentralizado es además la unidad ejecutora que pone el presupuesto.")
    D.h("Plata y obra")
    D.p("Se pagará en parte con recursos ordinarios y en parte con un préstamo del Banco Mundial, que entra como recursos por operaciones oficiales de crédito. Los trabajos se encargarán a contratistas (administración indirecta, por contrata).")


DOCUMENTOS = [("01_Informe_caminos.pdf", "Informe sobre los caminos vecinales dañados", [informe]), ("02_Arreglos_institucionales.docx", "Arreglos institucionales y financiamiento", [arreglos])]
LEEME = """De control: no se usa para afinar. Todo en prosa. Trampas: kilómetros dañados y kilómetros atendidos, un gasto ya hecho, un ministerio que transfiere (y la fuente no es donaciones y transferencias), un préstamo y dos municipalidades que registran."""
