"""Canal de riego contado de corrido: los documentos no usan los cuadros ni las palabras de los otros casos y traen datos que confunden."""
from motor_casos import *  # noqa: F403

TITULO = "Cajabamba: canal de riego con documentos de otra redacción (memoria en prosa, costos en un Excel, opera una junta de usuarios)"
TIPO = "PI"
NOMBRE = "Mejoramiento del servicio de provisión de agua para riego en el canal Huayllabamba, distrito de Condebamba, provincia de Cajabamba, departamento de Cajamarca"
COMPETENCIA = "-"
OPMI = ("Gobierno Local", "Municipalidad Distrital de Condebamba", "Municipalidad Distrital de Condebamba", "Oficina de Programación Multianual de Inversiones", "Econ. Iris Murga Cotrina")
UF = (*OPMI[:3], "Unidad de Estudios y Formulación", "Ing. Elmer Paredes Yupanqui")
UEI = (*OPMI[:3], "Subgerencia de Obras y Desarrollo Agrario", "Ing. Gladys Rubio Llanos")
UE = ("Municipalidad Distrital de Condebamba", "300627", "Municipalidad Distrital de Condebamba")
FUNCION = ("10 Agropecuaria", "025 Riego", "0050 Infraestructura de riego", "Agricultura y Riego", "Provisión de agua para riego", "Infraestructura de riego")
NATURALEZA = "mejoramiento"
AREA = [("Cajamarca", "Cajabamba", "Condebamba", "Huayllabamba", "-7.5731, -78.0712")]
UPS = [("10-0342", "Canal Huayllabamba", "LINEAL", "Cajamarca", "Cajabamba", "Condebamba", "Huayllabamba", "-7.5698, -78.0751 a -7.5982, -78.0544")]
DIRECTA = [("Agricultores que riegan con el canal", "Usuarios", 412, 2025, "Cajamarca", "Cajabamba", "Condebamba", "Huayllabamba")]
BRECHAS = [("Provisión de agua para riego", "Porcentaje de sistemas de riego que operan en condiciones inadecuadas", "CALIDAD", "71.2", "Sistema de riego", 1)]
PLANES = [(4, "L4.1", "OEI.04", "AEI.04.02")]
HIPOTESIS = [("Los agricultores de Huayllabamba riegan con menos agua de la que necesitan sus cultivos.", "El canal es de tierra en casi todo su recorrido y pierde cerca de la mitad del agua que capta.")]
ALTERNATIVAS = ["Revestir con concreto los 7.4 km del canal y rehacer la bocatoma y las tomas laterales.", "Entubar los 7.4 km con tubería de polietileno y rehacer la bocatoma y las tomas laterales."]
COSTOS = [5318000, 0, 0, 0, 46500, 73200, 0]
OTROS = [128000, 231400, 266900, 41000]
OYM_SI = False
OYM = "-"
PRIVADA = "Junta de Usuarios del Sector Hidráulico Condebamba"
RIESGOS = {0: "Los usuarios de la parte baja podrían no participar en las faenas comprometidas.", 3: "En 2024 dos convocatorias de obras de riego de la zona quedaron desiertas."}
BENEFICIOS = {1: "Se podrá regar una segunda campaña de papa y arveja al año.", 4: "Se reducen las peleas entre usuarios por los turnos de agua."}
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 1, 74600, 1, [0], [4], [0]
CORRIGE = {f"B{B.DIR[0]}": cont("gricultores"), f"B{B.ALT[0] + 1}": cont("ntubar los 7.4 km")}  # noqa: F405
PROHIBIDOS = {c("J12"): ["2418830", 2418830], c("H320"): [231400], c("W21"): ["X"], c("AF21"): ["X"], c("H253"): [{"~": "Junta de Usuarios"}], c("J225"): [128000 * 2], c("H376"): [74600]}  # noqa: F405


class _Mudo:
    h = p = t = lambda self, *x: None  # noqa: E731


def _espera(k, E, *secciones):
    for s in secciones:
        s(k, _Mudo(), E)


def memoria(k, D, E):
    _espera(k, E, s_idea, s_competencia, s_organos, s_funcion, s_lugar, s_poblacion, s_problema, s_riesgos)  # noqa: F405
    D.h("Por qué se propone")
    D.p("Huayllabamba es un centro poblado del distrito de Condebamba (Cajabamba, Cajamarca). Los agricultores de Huayllabamba riegan con menos agua de la que necesitan sus cultivos. El canal es de tierra en casi todo su recorrido y pierde cerca de la mitad del agua que capta. "
        "Para atenderlo, la municipalidad plantea el proyecto de inversión «" + NOMBRE + "».")
    D.p("El padrón de 2025 registra 412 usuarios, todos de Huayllabamba, que son los agricultores que riegan con el canal. No se ha estimado la población beneficiada de manera indirecta. En 2019 hubo un proyecto en el mismo valle, con código único 2418830, que ya está cerrado.")
    D.p("Se trata de mejorar un canal que ya existe; no se amplía el área bajo riego. Es una inversión de un solo servicio y sobre una sola unidad productora: no es una red ni un proyecto multipropósito.")
    D.h("El canal")
    D.p("En el inventario figura como Canal Huayllabamba, código 10-0342. Es una infraestructura lineal que empieza en la bocatoma (-7.5698, -78.0751) y termina en la toma 38 (-7.5982, -78.0544). El centro del área que riega está en -7.5731, -78.0712. "
        "Revisado el GeoInvierte, no cruza áreas naturales protegidas, ecosistemas frágiles ni zonas de peligro.")
    D.p("En el clasificador funcional corresponde a 10 Agropecuaria, división 025 Riego, grupo 0050 Infraestructura de riego, a cargo del Sector Agricultura y Riego; servicio de provisión de agua para riego, tipología infraestructura de riego.")
    D.h("Caminos posibles")
    D.p("Uno es " + ALTERNATIVAS[0][0].lower() + ALTERNATIVAS[0][1:] + " El otro es " + ALTERNATIVAS[1][0].lower() + ALTERNATIVAS[1][1:])
    D.h("Qué puede salir mal y qué se gana")
    D.p("En el desarrollo del proyecto, los usuarios de la parte baja podrían no participar en las faenas comprometidas. Sobre la licitación: en 2024 dos convocatorias de obras de riego de la zona quedaron desiertas.")
    D.p("Entre los beneficios directos está el mayor consumo de agua: se podrá regar una segunda campaña de papa y arveja al año. Hay además un beneficio intangible: se reducen las peleas entre usuarios por los turnos de agua.")
    D.h("Quiénes intervienen")
    D.p("La Municipalidad Distrital de Condebamba (gobierno local) tiene la competencia para formular y evaluar proyectos de riego menor en su distrito. La idea la formula su Unidad de Estudios y Formulación, a cargo del Ing. Elmer Paredes Yupanqui. "
        "La obra la llevará la Subgerencia de Obras y Desarrollo Agrario, como unidad ejecutora de inversiones; responde la Ing. Gladys Rubio Llanos. La programación multianual corresponde a la Oficina de Programación Multianual de Inversiones, que dirige la Econ. Iris Murga Cotrina.")


def alineamiento(k, D, E):
    _espera(k, E, s_brecha, s_sostenible, s_documento)  # noqa: F405
    D.h("A qué contribuye")
    D.p("La inversión ayuda a cerrar una brecha del programa multianual. El indicador es el porcentaje de sistemas de riego que operan en condiciones inadecuadas, un indicador de calidad del servicio de provisión de agua para riego. El Sector publicó para el distrito un valor de 71.2 % y el proyecto deja 1 sistema de riego en condiciones adecuadas (la unidad de medida es sistema de riego).")
    D.p("También responde a la Política General de Gobierno: " + B.EJES[3] + " Dentro de ese eje, el lineamiento L4.1, de apoyo a la producción agraria familiar. En el PEI de la municipalidad corresponde al objetivo estratégico OEI.04 Mejorar las condiciones para la producción agropecuaria del distrito y a la acción AEI.04.02 Infraestructura de riego mejorada para los agricultores.")
    D.h("Cuando el canal esté terminado")
    D.p("La municipalidad no pagará la operación ni el mantenimiento. Lo hará la Junta de Usuarios del Sector Hidráulico Condebamba con la tarifa de agua, según el acta del 14 de agosto de 2026. La junta no es una unidad ejecutora.")
    D.h("Cómo se hará")
    D.p("El Sector tiene una ficha técnica estándar para riego y con ella se pedirá la viabilidad; la preparará un consultor contratado, por administración indirecta, a un costo de S/ 74 600. La obra se hará por administración directa, con el canon minero que recibe la municipalidad (recursos determinados). "
        "No hay aportes de otra entidad: todo sale de los recursos propios de la entidad, de su unidad ejecutora 300627 – Municipalidad Distrital de Condebamba.")
    D.p("El convenio que la municipalidad firmó en 2025 con el Programa Subsectorial de Irrigaciones es para capacitar regantes y no tiene que ver con esta formulación.")


def montos(k, D, E):
    _espera(k, E, s_costos)  # noqa: F405
    D.h("Presupuesto")
    D.t("Presupuesto preliminar (S/)", ["Concepto", "Detalle", "Monto"],
        [["Obra", "Infraestructura: revestimiento, bocatoma y tomas (directo más indirecto)", num(COSTOS[0])], ["Terreno", "Franja para la caseta de control", num(COSTOS[4])], ["Intangible", "Capacitación en operación y reparto de agua", num(COSTOS[5])],  # noqa: F405
         ["Gestión", "Gestión del proyecto", num(OTROS[0])], ["Estudio definitivo", "Expediente técnico", num(OTROS[1])], ["Supervisión", "Supervisión de la obra", num(OTROS[2])], ["Cierre", "Liquidación", num(OTROS[3])], ["Total", "Costo total de inversión", num(sum(COSTOS) + sum(OTROS))]])  # noqa: F405


DOCUMENTOS = [("01_Memoria.docx", "Memoria de la propuesta del canal Huayllabamba", [memoria]), ("02_Alineamiento_y_gestion.pdf", "Alineamiento, gestión y financiamiento", [alineamiento]), ("03_Presupuesto.xlsx", "Presupuesto preliminar", [montos])]
LEEME = """Qué prueba: otra manera de contar la misma idea, sin los cuadros de los otros casos. Trampas: un código único de otro proyecto, un convenio que no es para formular, la junta de usuarios que opera (no es la entidad principal), el costo de la ficha y el del expediente, y un presupuesto con dos rótulos por fila."""
