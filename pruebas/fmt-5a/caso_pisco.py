"""Control: multipropósito habilitado por una ley, con UF secundaria. No se usó para afinar."""
from motor_casos import *  # noqa: F403

TITULO = "Pisco (control): muelle pesquero y embarcadero turístico (PMP, dispositivo legal, UF secundaria)"
TIPO = "PMP"
PMP = B.PMP[6]  # noqa: F405
NOMBRE = "Creación de los servicios de desembarque pesquero artesanal y de embarque turístico en la caleta Lagunillas, distrito de Paracas, provincia de Pisco, departamento de Ica"
BIM = [1]
COMPETENCIA = "El desembarcadero es de competencia del sector Producción. La Municipalidad Provincial de Pisco no la tiene por su ley orgánica."
DISPOSITIVO = ("Ley N° 32915", "Ley que faculta a la Municipalidad Provincial de Pisco a formular proyectos pesqueros y turísticos en su litoral", F(2026, 4, 17), "PMP", PMP, "11 Pesca")  # noqa: F405
_m = ("Gobierno Local", "Municipalidad Provincial de Pisco", "Municipalidad Provincial de Pisco")
OPMI = (*_m, "Oficina de Programación Multianual de Inversiones", "Econ. Fiorella Magallanes Ríos")
UF = (*_m, "Unidad Formuladora de la Gerencia de Desarrollo Urbano", "Arq. Iván Espino Cavero")
UF2 = [("Gobierno Nacional", "Comercio Exterior y Turismo", "Ministerio de Comercio Exterior y Turismo", "Plan COPESCO Nacional – Unidad Formuladora", "Ing. Delia Aybar Rondón")]
UEI = (*_m, "Gerencia de Obras", "Ing. Óscar Matta Legua")
UE = ("Municipalidad Provincial de Pisco", "301267", "Municipalidad Provincial de Pisco")
FUNCION = ("11 Pesca", "026 Pesca", "0053 Infraestructura pesquera", "Producción", "Servicios intermedios de pesca", "Desembarcadero pesquero artesanal")
FUNCION2 = [("09 Turismo", "022 Turismo", "0045 Promoción del turismo", "Comercio Exterior y Turismo", "Servicios turísticos públicos en recursos turísticos", "Turismo")]
NATURALEZA = "creación"
AREA = [("Ica", "Pisco", "Paracas", "Lagunillas", "-13.9017, -76.3146"), ("Ica", "Pisco", "Paracas", "Paracas", "-13.8340, -76.2507")]
UPS = [(None, "Desembarcadero pesquero artesanal Lagunillas", "NO LINEAL", "Ica", "Pisco", "Paracas", "Lagunillas", "-13.9017, -76.3146"), (None, "Embarcadero turístico Lagunillas", "NO LINEAL", "Ica", "Pisco", "Paracas", "Lagunillas", "-13.9022, -76.3139")]
ANP = [("el Desembarcadero pesquero artesanal Lagunillas", "Reserva Nacional de Paracas"), ("el Embarcadero turístico Lagunillas", "Reserva Nacional de Paracas")]
DIRECTA = [("Pescadores artesanales", "Personas", 412, 2026, "Ica", "Pisco", "Paracas", "Lagunillas"), ("Turistas que embarcan", "Personas", 58300, 2025, "Ica", "Pisco", "Paracas", "Paracas")]
INDIRECTA = [("Trabajadores de restaurantes y transporte", "Personas", 960, 2026, "Ica", "Pisco", "Paracas", "Paracas")]
BRECHAS = [("Servicios intermedios de pesca", "Porcentaje de desembarcaderos pesqueros artesanales por implementar", "COBERTURA", "36.4", "Desembarcaderos", 1),
           ("Servicios turísticos públicos en recursos turísticos", "Porcentaje de recursos turísticos priorizados con condiciones inadecuadas", "CALIDAD", "71.2", "Recursos turísticos", 1)]
PLANES = [(4, "L4.2 sobre el impulso de la pesca y el turismo", "OEI.04 Promover la competitividad económica de la provincia", "AEI.04.05 Infraestructura productiva en beneficio de pescadores y operadores turísticos")]
HIPOTESIS = [("Los pescadores y operadores turísticos de Lagunillas trabajan sin una infraestructura segura y sanitaria.", "El desembarque se hace en la playa, sin agua limpia ni frío, y los botes de turismo comparten la misma orilla. En 2025 hubo 14 accidentes de embarque."),
             ("Los operadores compiten con la pesca por el mismo espacio de playa.", "En temporada alta 35 botes turísticos y 60 embarcaciones pesqueras usan un frente de 120 metros.")]
ALTERNATIVAS = ["Construir un muelle de pilotes de concreto con dos plataformas separadas, sala de tareas previas y boletería.", "Construir dos muelles flotantes independientes con una zona común de servicios.",
                "Construir un muelle de pilotes metálicos con recubrimiento marino y dos plataformas."]
COSTOS = [28700000, 4150000, 620000, 0, 0, 390000, 510000]
OTROS = [610000, 940000, 1380000, 88000]
OYM_SI = True
OYM = "La Municipalidad Provincial de Pisco asumirá con su presupuesto la operación y el mantenimiento de las dos instalaciones."
ENTIDAD = ("301267", "Municipalidad Provincial de Pisco", "")
UE_OYM = ("301267", "Municipalidad Provincial de Pisco")
RIESGOS = {1: "El oleaje anómalo puede paralizar el hincado de pilotes.", 2: "Las obras están dentro de una reserva nacional y necesitan la opinión previa favorable del SERNANP.", 4: "La captura baja en los años de El Niño.", 9: "Puede aparecer patrimonio arqueológico sumergido."}
BENEFICIOS = {1: "Más desembarques en condiciones sanitarias y más turistas atendidos.", 2: "Aumentan las ventas de restaurantes y transportistas.", 5: "Se ordena el uso de la playa."}
DOCUMENTO, COSTO_DOC, ELABORA, EJECUTA, FUENTE, FINANCIA = 3, 415000, 1, [3], [4], [0, 1]
PROHIBIDOS = {c("C50"): ["27972"], c("M21"): ["X"]}  # noqa: F405
DOCUMENTOS = [("01_Informe_de_la_idea.docx", "Informe de la idea multipropósito", [s_idea, s_competencia, s_organos, s_funcion, s_lugar]), ("02_Diagnostico_preliminar.pdf", "Diagnóstico preliminar", [s_poblacion, s_problema, s_brecha, s_riesgos]),  # noqa: F405
              ("03_Costos_y_financiamiento.pdf", "Costos y financiamiento", [s_costos, s_sostenible, s_documento])]  # noqa: F405
LEEME = """Caso de control. Qué prueba: PMP con su tipología, dispositivo legal que habilita la competencia, UF secundaria, dos responsabilidades funcionales, dos UP sin código (creación), ANP, dos hipótesis y tres alternativas.
Sin dato: código de idea, convenio. El test no corresponde: va a perfil."""
