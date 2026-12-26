"""Puesto de salud: solo registro simplificado."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, cont, fil, z

TITULO = "Kimbiri: reposición de equipos de un puesto de salud del VRAEM (solo registro simplificado)"
NOMBRE = "Adquisición de grupo electrógeno, refrigeradora de vacunas, radio de comunicación y motocicleta en el Puesto de Salud Lobo Tahuantinsuyo, distrito de Kimbiri, provincia de La Convención, departamento de Cusco"
CODIGO = None
DECRETO = ("305-2026-PCM", "337-2026-PCM", "los distritos del Valle de los Ríos Apurímac, Ene y Mantaro por la perturbación del orden interno")
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud", "Servicio de atención de salud básicos", "Establecimientos de salud del primer nivel")
OPMI = ("Gobierno Local", "Municipalidad Distrital de Kimbiri", "Oficina de Programación Multianual de Inversiones", "Econ. Nilo Quispe Huamán")
UF = ("Gobierno Local", "Municipalidad Distrital de Kimbiri", "Unidad Formuladora", "Ing. Gloria Curo Pariona")
UEI = ("Gobierno Local", "Municipalidad Distrital de Kimbiri", "Subgerencia de Desarrollo Social", "Lic. Efraín Ayala Rimachi")
UE = "301742 Municipalidad Distrital de Kimbiri"
UP, UP_CODIGO = "Puesto de Salud Lobo Tahuantinsuyo", ("Código RENIPRESS", "00006917")
UBICACION = [("Cusco", "La Convención", "Kimbiri", "Lobo Tahuantinsuyo", "628 311 E, 8 607 942 N, zona 18S")]
ACTIVOS = [A(3, "Adquisición", "Grupo electrógeno de 15 kW", "Equipo", "Unidad", 1, 48600, F(2027, 3, 1), F(2027, 3, 31), z(2), None),
           A(3, "Adquisición", "Refrigeradora de vacunas", "Equipo", "Unidad", 2, 37800, F(2027, 3, 1), F(2027, 4, 30), z(2, 3), None),
           A(3, "Adquisición", "Radio de comunicación VHF", "Equipo", "Unidad", 1, 9450, F(2027, 4, 1), F(2027, 4, 30), z(3), None),
           A(3, "Adquisición", "Motocicleta todo terreno", "Vehículo", "Unidad", 2, 31200, F(2027, 4, 1), F(2027, 4, 30), z(3), None)]
APARTE = (None, (3200, 0, 1800))
INICIO, PLAZO = (2, 2027), 3
MANTIENE = ("404 Salud La Convención", None, None)
GESTION = (None, (0, [0, 4]))
PROHIBIDOS = {f"D{fil(87)}": [cont("Comité")], f"H{fil(90)}": [cont("Comité")], "E9": [cont("6917")]}
DOCUMENTOS = [("01_Informe_IOARR.docx", "Informe de la IOARR de emergencia", [s_nombre, s_emergencia, s_funcion, s_organos, s_up, s_mantiene]),  # noqa: F405
              ("02_Costos_y_Plazos.pdf", "Costos y plazos", [s_costos, s_cronograma, s_gestion]), ("03_Oficio_scan.pdf", "Oficio", ["El Comité Local de Administración de Salud saluda la iniciativa y pide que los equipos lleguen antes de la temporada de lluvias. No asume gastos de mantenimiento."])]  # noqa: F405
LEEME = """Qué prueba: solo registro simplificado (cuatro activos de menos de 75 UIT): E y F quedan vacíos. Un oficio con un comité que no paga ni opera.
Sin dato: código único, fechas y metas del registro completo, control concurrente, supervisión."""
