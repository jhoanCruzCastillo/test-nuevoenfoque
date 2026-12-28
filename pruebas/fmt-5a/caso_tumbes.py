"""Red de establecimientos de salud: PRED con endeudamiento externo y BIM."""
from motor_casos import *  # noqa: F403

TITULO = "Tumbes: red de establecimientos de salud (PRED, endeudamiento externo, BIM, varias unidades ejecutoras, perfil)"
TIPO = "PRED"
NOMBRE = "Mejoramiento y ampliación de los servicios de salud básicos en la red de establecimientos de Zarumilla, provincia de Zarumilla, departamento de Tumbes"
BIM = [0, 1]
COMPETENCIA = "El Ministerio de Salud tiene la competencia para formular y evaluar inversiones en establecimientos de salud en el ámbito nacional."
_s = ("Gobierno Nacional", "Salud", "Ministerio de Salud")
OPMI = (*_s, "Oficina de Programación Multianual de Inversiones del Sector Salud", "Econ. Gladys Ormeño Farfán")
UF = (*_s, "Programa Nacional de Inversiones en Salud – Unidad Formuladora", "Ing. Raúl Infante Peralta")
UEI = (*_s, "Programa Nacional de Inversiones en Salud – Unidad de Obras", "Ing. Marisol Dioses Cruz")
UEI2 = [("Gobierno Regional", "Gobierno Regional de Tumbes", "Gobierno Regional de Tumbes", "Gerencia Regional de Infraestructura", "Ing. Édgar Noblecilla Preciado")]
UE = ("Ministerio de Salud", "1685", "Programa Nacional de Inversiones en Salud")
UE2 = [("Gobierno Regional de Tumbes", "0935", "Región Tumbes – Sede Central")]
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud", "Servicio de atención de salud básicos", "Establecimientos de salud del primer nivel de atención")
FUNCION2 = [("20 Salud", "044 Salud individual", "0097 Atención médica especializada", "Salud", "Atención de servicios de salud hospitalarios", "Establecimientos de salud de segundo nivel")]
NATURALEZA = "mejoramiento y ampliación"
_z = lambda cp, dist, coord: ("Tumbes", "Zarumilla", dist, cp, coord)  # noqa: E731
AREA = [_z("Zarumilla", "Zarumilla", "-3.5031, -80.2733"), _z("Aguas Verdes", "Aguas Verdes", "-3.4815, -80.2459"), _z("Papayal", "Papayal", "-3.5719, -80.2342"), _z("Matapalo", "Matapalo", "-3.6840, -80.2003")]
UPS = [(None, "Gobernanza de la red de salud de Zarumilla", "NO LINEAL", *_z("Zarumilla", "Zarumilla", "-3.5031, -80.2733")), ("00001902", "Centro de Salud Zarumilla", "NO LINEAL", *_z("Zarumilla", "Zarumilla", "-3.5040, -80.2741")),
       ("00001905", "Centro de Salud Aguas Verdes", "NO LINEAL", *_z("Aguas Verdes", "Aguas Verdes", "-3.4822, -80.2466")), ("00001908", "Puesto de Salud Papayal", "NO LINEAL", *_z("Papayal", "Papayal", "-3.5725, -80.2350")),
       ("00001911", "Puesto de Salud Matapalo", "NO LINEAL", *_z("Matapalo", "Matapalo", "-3.6846, -80.2010"))]
DIRECTA = [("Población asignada a la red", "Personas", 24318, 2026, *_z("Zarumilla", "Zarumilla", "")[:4]), ("Población asignada a la red", "Personas", 27905, 2026, *_z("Aguas Verdes", "Aguas Verdes", "")[:4]),
           ("Población asignada a la red", "Personas", 5820, 2026, *_z("Papayal", "Papayal", "")[:4]), ("Población asignada a la red", "Personas", 2694, 2026, *_z("Matapalo", "Matapalo", "")[:4])]
INDIRECTA = [("Pacientes referidos al hospital", "Personas", 6100, 2026, *_z("Zarumilla", "Zarumilla", "")[:4])]
BRECHAS = [("Servicio de atención de salud básicos", "Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada", "CALIDAD", "97.05", "Establecimientos de salud", 4),
           ("Atención de servicios de salud hospitalarios", "Porcentaje de hospitales con capacidad instalada inadecuada", "CALIDAD", "95.70", "Hospitales", 1)]
PLANES = [(3, "L3.5 sobre la atención oportuna en el primer nivel de salud", "OEI.02 Garantizar el acceso a cuidados y servicios de salud", "AEI.02.04 Establecimientos de salud con capacidad resolutiva"),
          (4, "L4.6 sobre el cierre de brechas de infraestructura", "OEI.04 Fortalecer la rectoría y la gobernanza del sistema de salud", "AEI.04.03 Redes integradas de salud en funcionamiento")]
HIPOTESIS = [("La población de Zarumilla tiene un acceso limitado a servicios de salud básicos oportunos.",
              "Los cuatro establecimientos trabajan por separado, sin historia clínica compartida, y tres de ellos no tienen ambientes para atender partos. En 2025 el 38 % de las referencias al hospital fue por casos que el primer nivel puede resolver.")]
ALTERNATIVAS = ["Construir y equipar los cuatro establecimientos con el sistema constructivo convencional y una red de información común.", "Construir y equipar los cuatro establecimientos con módulos prefabricados y una red de información común."]
COSTOS = [84600000, 21350000, 3480000, 1920000, 0, 2750000, 0]
OTROS = [3100000, 2890000, 4260000, 310000]
OYM_SI = False
OYM = "El Ministerio de Salud no asumirá la operación ni el mantenimiento: los establecimientos son del gobierno regional."
ENTIDAD = ("461", "Gobierno Regional de Tumbes", "a través de la Dirección Regional de Salud")
UE_OYM = ("1042", "Salud Tumbes")
RIESGOS = {0: "Un cambio de gestión en el gobierno regional puede demorar los acuerdos de la red.", 4: "La demanda de Aguas Verdes varía con el movimiento de la frontera.", 7: "Los equipos biomédicos pueden quedar obsoletos antes de instalarse.",
           8: "El desembolso depende de la aprobación de la operación de endeudamiento y del tope presupuestal del sector."}
BENEFICIOS = {1: "Más atenciones preventivas y partos atendidos en el primer nivel.", 2: "Se reduce el gasto de las familias en tratamientos por enfermedades evitables.", 3: "Disminuye la transmisión de enfermedades en la zona de frontera."}
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 3, 1240000, 1, [1, 6], [2], [2]
PROHIBIDOS = {f"B{B.UP[0]}": ["00001902"], c("D37"): ["X"]}  # noqa: F405
DOCUMENTOS = [("01_Informe_de_la_idea.pdf", "Informe de la idea de inversión", [s_idea, s_competencia, s_organos, s_funcion]), ("02_Red_y_poblacion.docx", "La red y su población", [s_lugar, s_poblacion]),  # noqa: F405
              ("03_Sustento.pptx", "Problema, brechas y alternativas", [s_problema, s_brecha]), ("04_Costos_y_riesgos.pdf", "Costos, riesgos y beneficios", [s_costos, s_riesgos]), ("05_Financiamiento.docx", "Sostenibilidad y financiamiento", [s_sostenible, s_documento])]  # noqa: F405
LEEME = """Qué prueba: PRED con la gobernanza como primera unidad productora (sin código), responsabilidad funcional secundaria, UEI y UE secundarias, BIM en dos fases, dos alineamientos, endeudamiento externo y financiamiento del sector (riesgo financiero).
Sin dato: código de idea, convenio, dispositivo, GeoInvierte. El test no corresponde: va a perfil."""
