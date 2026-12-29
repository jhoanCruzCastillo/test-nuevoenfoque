"""Presentación y resolución: un departamento entero, dos servicios, dos unidades de un mismo gobierno regional y sin entidad presupuestal."""
from motor_casos import *  # noqa: F403

TITULO = "Tacna: hospitales de todo un departamento (texto corrido, dos indicadores, costos en miles, datos que faltan)"
NOMBRE = "Inversiones de optimización, reposición y liberación de interferencias en los establecimientos de salud del primer nivel de atención del departamento de Tacna"
UPS = "Establecimientos de salud del primer nivel de atención"
LUGARES = [("Tacna", None, None)]
IOARR = [(OPT, 1200000), (REP, 2350000), (AMI, 180000)]
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud")
BRECHAS = [("Servicio de atención de salud básicos", "Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada", "Establecimiento de salud", "Departamento de Tacna", 2025, 88.6, 11),
           ("Servicio de atención de salud básicos", "Porcentaje de nuevos establecimientos de salud del primer nivel de atención por implementar", "Establecimiento de salud", "Departamento de Tacna", 2025, 12.4, 2)]
_e = ("Gobierno Regional de Tacna", "Gobierno Regional de Tacna")
UF = (*_e, "Unidad Formuladora de la Dirección Regional de Salud", "Lic. Gianina Copaja Vizcarra")
UEI = (*_e, "Gerencia de Ejecución de Inversiones", "Ing. Óscar Mamani Chambilla")
UE = ("Gobierno Regional de Tacna", "Gobierno Regional de Tacna", "Dirección Regional de Salud Tacna")
EJECUTA, FUENTE = [2, 1], [4, 3]
PROHIBIDOS = {f"E{B.TIP[0]}": [1200], f"E{B.TIP[1]}": [2350], f"H{B.BLOQUE[0] + 6}": [88.6, 74], f"C{B.LUG[0]}": ["Tacna"], f"L{B.BLOQUE[0] + 4}": [70]}


def lamina(k, D, E):
    espera(k, E, s_idea, s_brecha)
    e_costos(k, E)
    D.h("¿Qué queremos hacer?")
    D.p("Poner al día los establecimientos de salud del primer nivel de atención en todo el departamento de Tacna: son 74, y en 11 hay algo que se arregla sin un proyecto.")
    D.p("Nombre de la idea: " + NOMBRE + ".")
    D.h("¿Cuánto cuesta? (en miles de soles)")
    D.p("Reordenar ambientes y equiparlos para usar mejor lo que ya existe (optimización): 1 200. Cambiar equipos biomédicos vencidos (reposición): 2 350. Retirar postes y una tubería que estorban a la futura obra de Ciudad Nueva, que ya está en el PMI (liberación de interferencias): 180. En total, 3 730 miles de soles, es decir, S/ 3 730 000.")
    D.h("¿A qué brecha ayuda?")
    D.p("Al servicio de atención de salud básicos, con dos indicadores del departamento de Tacna, ambos de 2025 y contados en establecimientos de salud:")
    D.p("- Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada: está en 88.6 % y la meta del Sector es bajarlo a 70 %. Aportamos 11.")
    D.p("- Porcentaje de nuevos establecimientos de salud del primer nivel de atención por implementar: está en 12.4 %. Aportamos 2.")


def resolucion(k, D, E):
    espera(k, E, s_funcion, s_organos)
    e_dinero(k, E)
    D.h("Considerando")
    D.p("Que, la intervención corresponde a la función 20 Salud, división funcional 044 Salud individual y grupo funcional 0096 Atención médica básica, siendo Salud el Sector responsable;")
    D.p("Que, la Lic. Gianina Copaja Vizcarra ha sido designada responsable de la Unidad Formuladora de la Dirección Regional de Salud del Gobierno Regional de Tacna, a la que se encarga el registro de la idea;")
    D.p("Que, el financiamiento se atenderá con cargo a los recursos determinados y a donaciones y transferencias del presupuesto de la unidad ejecutora Dirección Regional de Salud Tacna, del Gobierno Regional de Tacna, sin recurrir a operaciones oficiales de crédito;")
    D.h("Se resuelve")
    D.p("Artículo 1.- Encargar la ejecución a la Gerencia de Ejecución de Inversiones del Gobierno Regional de Tacna, unidad ejecutora de inversiones cuyo responsable es el Ing. Óscar Mamani Chambilla.")
    D.p("Artículo 2.- Disponer que el mantenimiento de los equipos biomédicos se contrate mediante asociación público privada y que lo demás se ejecute por contrata. Queda sin efecto la propuesta anterior de hacerlo por administración directa.")
    D.p("Artículo 3.- Precisar que la misma Unidad Formuladora registrará cada una de las IOARR, por lo que no intervienen otras entidades.")


DOCUMENTOS = [("01_Presentacion_de_la_idea.pdf", "Presentación de la idea", [lamina]), ("02_Resolucion.docx", "Resolución que encarga la idea", [resolucion])]
LEEME = """Qué prueba: un departamento completo (sin provincia ni distrito), costos en miles de soles, la meta del indicador junto a su valor, 74 establecimientos y 11 atendidos, una propuesta anterior descartada y dos indicadores del mismo servicio."""
