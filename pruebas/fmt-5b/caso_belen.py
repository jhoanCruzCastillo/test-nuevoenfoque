"""Lo más corriente: una municipalidad, un tipo de IOARR y un distrito."""
from motor_casos import *  # noqa: F403

TITULO = "Belén: reposición de equipos en puestos de salud (una municipalidad, un tipo de IOARR, un distrito)"
NOMBRE = "Inversiones de reposición de equipo en los puestos de salud en el distrito de Belén, provincia de Maynas, departamento de Loreto"
UPS = "Puestos de salud"
LUGARES = [("Loreto", "Maynas", "Belén")]
IOARR = [(REP, 684300)]
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud")
BRECHAS = [("Servicio de atención de salud básicos", "Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada", "Establecimientos de salud", "Distrital", 2026, 96.4, 5)]
_e = ("Municipalidad Distrital de Belén", "Municipalidad Distrital de Belén")
UF = (*_e, "Oficina de Formulación de Inversiones", "Econ. Dayana Pinedo Saboya")
UEI = (*_e, "Gerencia de Infraestructura", "Ing. Rolando Isuiza Tello")
UE = (*_e, "Municipalidad Distrital de Belén")
EJECUTA, FUENTE = [1], [4]
PROHIBIDOS = {f"D{B.CADENA[3]}": ["Municipalidad Distrital de Belén"], f"E{B.FTE[3]}": ["X"]}
DOCUMENTOS = [("01_Informe_de_la_idea.docx", "Informe de la idea agregada de IOARR", [s_idea, s_funcion, s_brecha]), ("02_Costos_y_responsables.pdf", "Costos, responsables y financiamiento", [s_costos, s_organos, s_dinero])]
LEEME = "Qué prueba: el caso más corriente. El Sector del clasificador (Salud) no es el de la municipalidad. Sin transferencias: 10.2 vacío."
