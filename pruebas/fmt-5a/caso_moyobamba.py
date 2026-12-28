"""Camino vecinal: unidad productora lineal, convenio, área natural protegida y test de riesgo."""
from motor_casos import *  # noqa: F403

TITULO = "Moyobamba: camino vecinal formulado por convenio (UP lineal, zona de amortiguamiento, test de riesgo, ficha de baja y mediana complejidad)"
TIPO = "PI"
NOMBRE = "Mejoramiento del servicio de transitabilidad vial interurbana en el camino vecinal Jepelacio – Shucshuyacu – Nuevo San Miguel, distrito de Jepelacio, provincia de Moyobamba, departamento de San Martín"
CODIGO = 214873
COMPETENCIA = "El camino es de competencia de la Municipalidad Distrital de Jepelacio. El Gobierno Regional de San Martín no tiene esa competencia y formula la idea por encargo."
CONVENIO = (1, "018-2026-GRSM/GR", F(2028, 6, 30))  # noqa: F405
_g = ("Gobierno Regional", "Gobierno Regional de San Martín", "Gobierno Regional de San Martín")
OPMI = (*_g, "Oficina Regional de Programación Multianual de Inversiones", "Econ. Hernán Tuesta Pinedo")
UF = (*_g, "Sub Gerencia de Formulación de Inversiones", "Ing. Karina Lozano Ríos")
UEI = (*_g, "Gerencia Regional de Infraestructura", "Ing. Percy Del Águila Vela")
UE = ("Gobierno Regional de San Martín", "0921", "Región San Martín – Sede Central")
FUNCION = ("15 Transporte", "033 Transporte terrestre", "0066 Vías vecinales", "Transportes y Comunicaciones", "Servicio de transitabilidad vial interurbana", "Carreteras vecinales")
NATURALEZA = "mejoramiento"
AREA = [("San Martín", "Moyobamba", "Jepelacio", "Jepelacio", "-6.1079, -76.9145"), ("San Martín", "Moyobamba", "Jepelacio", "Shucshuyacu", "-6.0421, -76.8522"), ("San Martín", "Moyobamba", "Jepelacio", "Nuevo San Miguel", "-6.0117, -76.8204")]
UPS = [("SM-618", "Camino vecinal Jepelacio – Shucshuyacu – Nuevo San Miguel", "LINEAL", "San Martín", "Moyobamba", "Jepelacio", "Jepelacio", "-6.1079, -76.9145 a -6.0117, -76.8204")]
ANP = [("el camino vecinal Jepelacio", "Bosque de Protección Alto Mayo, zona de amortiguamiento")]
ECOSISTEMA = [("el camino vecinal Jepelacio", "bosque de colina baja")]
PELIGRO = [("el camino vecinal Jepelacio", "deslizamientos"), ("el puente de Shucshuyacu", "inundación fluvial")]
DIRECTA = [("Pobladores del ámbito del camino", "Personas", 4380, 2025, "San Martín", "Moyobamba", "Jepelacio", "Jepelacio"), ("Pobladores del ámbito del camino", "Personas", 1265, 2025, "San Martín", "Moyobamba", "Jepelacio", "Shucshuyacu"),
           ("Pobladores del ámbito del camino", "Personas", 890, 2025, "San Martín", "Moyobamba", "Jepelacio", "Nuevo San Miguel")]
BRECHAS = [("Servicio de transitabilidad vial interurbana", "Porcentaje de la red vial vecinal en condiciones inadecuadas", "CALIDAD", "79.4", "Kilómetros", 18.6)]
PLANES = [(4, "L4.3 sobre la infraestructura de transporte que integra el territorio", "OEI.05 Mejorar la conectividad vial del departamento", "AEI.05.01 Red vial departamental y vecinal con mantenimiento oportuno")]
HIPOTESIS = [("Los productores y pobladores de Jepelacio circulan por un camino vecinal en condiciones inadecuadas.",
              "Los 18.6 km están a nivel de trocha afirmada, con 4 m de ancho y sin cunetas. De diciembre a abril el paso se cierra en promedio 31 días y el flete del café sube de S/ 12 a S/ 20 por quintal.")]
ALTERNATIVAS = ["Mejorar los 18.6 km a nivel de pavimento económico con tratamiento superficial bicapa, 5.5 m de calzada, obras de drenaje y un puente de 25 m.",
                "Mejorar los 18.6 km a nivel de pavimento económico con mortero asfáltico, 5.5 m de calzada, obras de drenaje y un puente de 25 m."]
COSTOS = [32450000, 0, 0, 0, 380000, 145000, 0]
OTROS = [420000, 785000, 1460000, 95000]
OYM_SI = False
OYM = "El Gobierno Regional no pagará la operación ni el mantenimiento: el camino es de la red vecinal."
ENTIDAD = ("301540", "Municipalidad Distrital de Jepelacio", "")
ENTIDAD2 = [("300951", "Instituto Vial Provincial de Moyobamba", "Mantenimiento periódico por convenio")]
UE_OYM = ("301540", "Municipalidad Distrital de Jepelacio")
RIESGOS = {1: "Los deslizamientos del kilómetro 9 al 11 pueden generar mayores metrados y sobreplazo.", 2: "Un tramo de 3.2 km está en la zona de amortiguamiento de un bosque de protección y puede demorar la certificación ambiental.",
           3: "La lejanía de la zona puede dejar desierta la primera convocatoria.", 5: "La municipalidad no tiene equipo mecánico propio para el mantenimiento rutinario."}
BENEFICIOS = {0: "Bajan el costo de operación de los vehículos y el tiempo de viaje, de 95 a 45 minutos.", 2: "Suben los ingresos de los acopiadores y transportistas de café de Moyobamba.", 4: "Mejora la integración de las comunidades del valle."}
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 2, 186000, 2, [1], [0], [0, 3]
TEST = [1, 1, 3, 0, 1, 1, 0, 0, 2, 1, 1, 0, 0]  # 1 + 0 + 0 + 1 + 0 + 0.5 + 1 + 1 + 0 + 0 + 0 + 1 + 1 = 6.5: riesgo medio; 6 497 UIT: monto bajo; complejidad mediana
FINAL = {c("F304"): "Riesgo medio", c("L304"): "Mediana Complejidad"}  # noqa: F405
PROHIBIDOS = {c("J12"): ["SM-618", "0921"], c("M21"): ["X"], c("H320"): [785000]}  # noqa: F405
DOCUMENTOS = [("01_Informe_tecnico.pdf", "Informe técnico de la idea", [s_idea, s_competencia, s_organos, s_funcion]), ("02_Ambito_y_poblacion.docx", "Ámbito, población y problema", [s_lugar, s_poblacion, s_problema, s_brecha]),  # noqa: F405
              ("03_Costos.xlsx", "Costo referencial", [s_costos]), ("04_Riesgos_y_test.pdf", "Riesgos, beneficios y test", [s_test, s_riesgos]), ("05_Gestion_scan.pdf", "Operación, ejecución y financiamiento", [s_sostenible, s_documento])]  # noqa: F405
LEEME = """Qué prueba: unidad productora lineal con coordenada, convenio de modelo 1, código de idea junto a otros códigos, GeoInvierte (ANP, ecosistema y dos peligros), test de trece preguntas (6.5 puntos), dos modalidades de financiamiento.
Sin dato: dispositivo legal, BIM, unidades secundarias, sección B."""
