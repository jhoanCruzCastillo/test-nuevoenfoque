"""Acta, correo y una hoja de cálculo por colegio: los costos por tipo están al pie de la hoja y faltan varios datos."""
from motor_casos import *  # noqa: F403

TITULO = "Satipo: colegios con hoja de costos por local, acta y correo (faltan responsables y el valor del indicador)"
NOMBRE = "Inversiones de reposición, ampliación marginal y rehabilitación en las instituciones educativas de nivel secundaria de los distritos de Mazamari, Pangoa y Río Negro, provincia de Satipo, departamento de Junín"
UPS = "Instituciones educativas de nivel secundaria"
LUGARES = [("Junín", "Satipo", "Mazamari"), ("Junín", "Satipo", "Pangoa"), ("Junín", "Satipo", "Río Negro")]
IOARR = [(REP, 214600), (AME, 508900), (REH, 1322750)]
FUNCION = ("22 Educación", "047 Educación básica", "0105 Educación secundaria", "Educación")
BRECHAS = [("Servicio de educación secundaria", "Porcentaje de locales educativos con el servicio de educación secundaria con capacidad instalada inadecuada", "Local educativo", "Provincial", None, None, 4)]
_e = ("Municipalidad Provincial de Satipo", "Municipalidad Provincial de Satipo")
UF = (*_e, "Subgerencia de Estudios y Proyectos", "")
UEI = (*_e, "Subgerencia de Obras Públicas", "Ing. Kelly Shareva Quinchori")
UE = (*_e, "Municipalidad Provincial de Satipo")
EJECUTA, FUENTE = [0, 1], [1, 4]
PROHIBIDOS = {f"J{B.BLOQUE[0] + 4}": [2026, 2027], f"D{B.ORGANOS['4'][3]}": ["Víctor Camavilca Rojas", "Kelly Shareva Quinchori"], f"H{B.BLOQUE[0] + 6}": [6, 1180], f"D{B.CADENA[3]}": ["Municipalidad Provincial de Satipo"]}
LOCALES = [("I.E. Los Colonos", "Mazamari", 96400, 188200, 402300), ("I.E. San Martín de Pangoa", "Pangoa", 61700, 0, 517450), ("I.E. Ashaninka del Ene", "Pangoa", 0, 203500, 0), ("I.E. Río Negro", "Río Negro", 56500, 117200, 403000)]


def acta(k, D, E):
    espera(k, E, s_idea, s_funcion)
    D.h("Acta de reunión de trabajo del 14 de octubre de 2026")
    D.p("Asistieron el alcalde provincial, el Econ. Víctor Camavilca Rojas, jefe de presupuesto, y los directores de cuatro colegios de secundaria de Mazamari, Pangoa y Río Negro, distritos de la provincia de Satipo, en Junín.")
    D.h("Acuerdos")
    D.p("1. Juntar en una sola idea las intervenciones pequeñas de los cuatro locales, que ya funcionan, para que entren a la programación 2027-2029. La idea se denominará: " + NOMBRE + ".")
    D.p("2. Cambiar las computadoras y el mobiliario que ya cumplieron su vida útil; levantar los cercos que se cayeron o nunca se hicieron; y reparar los techos y las losas dañados por las lluvias. No se harán aulas nuevas ni se recibirán más alumnos: hoy estudian 1 180.")
    D.p("3. Los otros dos locales de la relación inicial, que sumaban seis, quedan fuera porque necesitan un proyecto.")
    D.p("El especialista recordó cómo se clasifica: función 22 Educación, división funcional 047 Educación básica, grupo funcional 0105 Educación secundaria, a cargo del Sector Educación.")


def hoja(k, D, E):
    e_costos(k, E)
    D.h("Costos por local")
    D.t("Costos por local (S/)", ["Institución educativa", "Distrito", "Reposición de equipos y mobiliario", "Cercos (ampliación marginal de la edificación u obra civil)", "Rehabilitación de techos y losas", "Total del local"],
        [[a, b, x or "", y or "", z or "", x + y + z] for a, b, x, y, z in LOCALES] + [["Total por tipo", "", 214600, 508900, 1322750, 2046250]])


def correo(k, D, E):
    espera(k, E, s_brecha, s_organos)
    e_dinero(k, E)
    D.h("Correo del 21 de octubre de 2026")
    D.p("Para: Subgerencia de Estudios y Proyectos. Asunto: lo que falta de la idea de los colegios.")
    D.p("Estimados: como la idea la registra su Subgerencia, que es la Unidad Formuladora de la Municipalidad Provincial de Satipo, les paso lo que me pidieron. Todavía no sabemos quién quedará como responsable de la UF, porque la plaza está en concurso.")
    D.p("La ejecución le toca a la Subgerencia de Obras Públicas de la misma municipalidad (nuestra UEI), con la Ing. Kelly Shareva Quinchori. La compra de equipos y los techos irán por contrata; los cercos los hará la municipalidad por administración directa.")
    D.p("Paga la municipalidad, que es su propia unidad ejecutora presupuestal, con canon (recursos determinados) y con lo que recauda directamente por el mercado (recursos directamente recaudados). No hay préstamos de por medio, así que nada va con operaciones oficiales de crédito.")
    D.p("Sobre la brecha: el servicio es el de educación secundaria y el indicador es el porcentaje de locales educativos con el servicio de educación secundaria con capacidad instalada inadecuada, a nivel provincial. Se mide en locales educativos y con esto atendemos 4. El valor vigente todavía no lo tengo; lo pediré a la UGEL.")


DOCUMENTOS = [("01_Acta_de_reunion.docx", "Acta de la reunión con los colegios", [acta]), ("02_Costos_por_local.xlsx", "Costos por local", [hoja]), ("03_Correo_pendientes.pdf", "Correo sobre los datos pendientes", [correo])]
LEEME = """Qué prueba: documentos que no son informes (acta, correo, hoja de cálculo). Trampas: costos por local con el total por tipo al pie, dos personas nombradas que no son el responsable de la UF (que falta),
el año y el valor del indicador que no están, seis locales que eran y cuatro que son, 1 180 alumnos que no son la contribución, un distrito con dos locales."""
