"""Establecimiento penitenciario (caso de control): se llenó cuando la ficha ya estaba afinada con los otros seis."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, cont, fil, z

TITULO = "Tambopata: ampliación marginal, optimización y equipos de un establecimiento penitenciario"
NOMBRE = "Ampliación marginal del servicio de albergue penitenciario; adquisición de bloqueadores de señal, arcos detectores y generador; en el Establecimiento Penitenciario Puerto Maldonado, distrito y provincia de Tambopata, departamento de Madre de Dios"
CODIGO = 2743518
DECRETO = ("309-2026-PCM", "336-2026-PCM", "los establecimientos penitenciarios de la región Madre de Dios por la perturbación del orden interno")
FUERA_DE_PLAZO = "La prórroga terminó el 9 de diciembre de 2026 y el registro se hace el 21 de diciembre. La demora se debe a que la Unidad Formuladora recibió el informe de aforo del penal el 11 de diciembre, después de la requisa general; sin ese informe no se conocía el número de internos por reubicar."
FUNCION = ("06 Justicia", "017 Readaptación social", "0038 Centros de reclusión", "Justicia y Derechos Humanos", "Servicio de reinserción social intramuros", "Establecimientos penitenciarios")
OPMI = ("Gobierno Nacional", "Ministerio de Justicia y Derechos Humanos", "Oficina de Programación Multianual de Inversiones", "Econ. Nelly Cáceda Prado")
UF = ("Gobierno Nacional", "Instituto Nacional Penitenciario", "Unidad de Estudios y Proyectos", "Ing. Iván Mercado Tito")
UEI = ("Gobierno Nacional", "Instituto Nacional Penitenciario", "Oficina de Infraestructura Penitenciaria", "Arq. Lourdes Zea Barriga")
UE = "002 Oficina de Infraestructura Penitenciaria"
UP, UP_CODIGO = "Establecimiento Penitenciario Puerto Maldonado", ("Código del establecimiento", "EP-1704")
UBICACION = [("Madre de Dios", "Tambopata", "Tambopata", "Puerto Maldonado", "479 655 E, 8 606 320 N, zona 19S")]
ACTIVOS = [A(1, "Construcción", "Módulo de alojamiento prefabricado", "Infraestructura", "m2", 624, 2184000, F(2027, 5, 3), F(2027, 11, 30), z(4, 10), None),
           A(0, "Adquisición", "Arcos detectores de metales", "Equipo", "Unidad", 6, 163800, F(2027, 6, 1), F(2027, 6, 30), z(5), None),
           A(0, "Adquisición", "Bloqueadores de señal celular", "Equipo", "Unidad", 14, 1750000, F(2027, 6, 1), F(2027, 8, 31), z(5, 7), None),
           A(0, "Adquisición", "Generador eléctrico de respaldo", "Equipo", "Unidad", 1, 238600, F(2027, 7, 1), F(2027, 7, 30), z(6), None)]
APARTE, APARTE_PESOS = ((97200, 139500, 31400), (9400, 0, 4100)), (z(1, 3), z(4, 10), z(11))
INICIO, PLAZO = (2, 2027), 11
MANTIENE = ("INPE - Oficina Regional Altiplano Puno", None, None)
AMS = dict(sustento="El penal opera todo el año con los servicios de salud, alimentación y visita. Tiene 86 internos más que en diciembre de 2025 por los traslados que dispuso la emergencia, y duermen en los pasillos del pabellón 2. Un módulo prefabricado en el patio norte da lugar a todos ellos.",
           poblacion=(590, 1004), capacidad=("Internos albergados", 590, 640, 726))
OPTIMIZACION = dict(oferta="El control de ingreso se hace con dos paletas manuales y no hay control de señal en los pabellones. Entre enero y noviembre de 2026 se hallaron 312 celulares; desde ellos se coordinaron 27 extorsiones denunciadas en Puerto Maldonado.",
                    restricciones="La red eléctrica cae tres veces por semana y no hay respaldo; no existen equipos de bloqueo; el personal de seguridad alcanza para los puestos de control que ya hay.",
                    problema="Solo se revisa a cuatro de cada diez visitantes, y los penales de la emergencia deben controlar a todos.",
                    objetivos=(0, 2), intervencion="Se instalan 14 bloqueadores en los tres pabellones, seis arcos en los ingresos y un generador que mantiene ambos sistemas cuando se corta la luz.", capacidad=("Visitantes controlados por día", None, 260, 310))
GESTION = ((1, [0, 2]), (1, [0]))
CONFLICTOS = {f"H{fil(157)}": [640, 655]}
CORRIGE = {f"I{B.G2 + 1}": 246100, f"{B.MESG[5]}{B.G2 + 1}": 246100}
SUBE = {f"I{B.TOTALG}": 7500}
PROHIBIDOS = {f"F{fil(56)}": [CODIGO], f"D{fil(87)}": [cont("Patronato")]}
DOCUMENTOS = [("01_Informe_de_la_IOARR.docx", "Informe de la IOARR", [s_nombre, s_emergencia, s_organos, s_up, s_funcion]),  # noqa: F405
              ("02_Albergue.pdf", "Sustento del albergue", [s_servicio, s_mantiene, "El Patronato de Internos dona ropa de cama, pero no participa en la operación."]), ("03_Control_y_Seguridad.docx", "Control y seguridad", [s_optimizacion]),  # noqa: F405
              ("04_Costos_y_Cronogramas.xlsx", "Costos y cronogramas", [s_costos, s_cronograma, s_metas]), ("05_Financiamiento_scan.pdf", "Financiamiento", [s_gestion, "Según el parte diario del penal, la capacidad actual es de 655 internos albergados."]),  # noqa: F405
              ("06_Fe_de_Erratas.txt", "Fe de erratas", ["El costo de inversión del generador eléctrico de respaldo no es S/ 238 600 sino S/ 246 100, y ese es también su monto en el mes 6 del cronograma de inversión. Lo demás no cambia."])]
LEEME = """Qué prueba: CASO DE CONTROL. Ampliación marginal del servicio y optimización en la misma ficha (dos capacidades distintas), los dos registros, sustento del registro fuera de plazo con prórroga, un conflicto (capacidad actual), fe de erratas de un activo del registro simplificado.
Sin dato: control concurrente, entidad privada, supervisión del registro simplificado, capacidad de diseño de la optimización."""
