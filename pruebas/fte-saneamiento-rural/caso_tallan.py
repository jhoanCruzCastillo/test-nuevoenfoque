"""Caso «Nuevo Tallán»: agua potable por BOMBEO desde pozo y UBS con arrastre hidráulico en la costa (La Arena, Piura), por
núcleo ejecutor (sin utilidad ni IGV) y con recursos ordinarios de un programa nacional. Dos alternativas. La cuota supera
la capacidad de pago: hay subsidio. Departamento, provincia y distrito son reales; los caseríos, cifras, nombres, ubigeos y
resoluciones son ficticios."""
import datetime

from motor_casos import *  # noqa: F401,F403

F = datetime.date
TITULO = "Agua por bombeo y UBS con arrastre hidráulico en Nuevo Tallán (costa, núcleo ejecutor)"
SISTEMAS = {"agua": "MEJORAMIENTO", "ubs": "CREACIÓN"}
PROYECTO = ("MEJORAMIENTO DEL SERVICIO DE AGUA POTABLE Y CREACIÓN DEL SERVICIO DE SANEAMIENTO RURAL MEDIANTE UBS EN EL CASERÍO NUEVO TALLÁN, "
            "DISTRITO DE LA ARENA, PROVINCIA DE PIURA, DEPARTAMENTO DE PIURA")
NIVEL, ENTIDAD = "GOBIERNO NACIONAL", "Programa Nacional de Saneamiento Rural"
UF, UF_RESP, FORMULADOR = "Unidad de Estudios y Proyectos", "Ing. Gladys Sernaqué Vílchez", "Ing. Martín Chunga Yamunaqué"
UEI, UEI_RESP = "Unidad de Gestión de Inversiones", "Ing. Julio Ipanaqué Silva"
LUGAR = ("PIURA", "PIURA", "LA ARENA")
CCPP = [("Nuevo Tallán", "2001090063")]

ZONA = "COSTA"
FISICO = [("Arena limosa", 28, "19 a 34", 65, 71)]
FUENTE_FISICO = "SENAMHI, estación Miraflores"
FUENTES = [("Pozo tubular Nuevo Tallán", F(2026, 9, 3), 3.8, 3.2, 31, 534210, 9408650, "Consumo humano", "SI", "Resolución Directoral N° 0533-2024-ANA-AAA.JZ", "Cumple los LMP; cloruros cerca del límite")]
TRATAMIENTO = ("NO", "el agua del pozo NO necesita planta de tratamiento; solo cloración.")
PELIGROS = [("Inundaciones", "SI", "Alto", "Alto", "Muy alto", "Si", "Lluvias extremas por el fenómeno El Niño", "Alto", UBS), ("Lluvias intensas", "SI", "Medio", "Alto", "Alto", "Si", "Mayor intensidad en años con El Niño", "Medio", AGUA), ("Sismos", "SI", "Medio", "Alto", "Alto", "No", "", "Medio", "TODOS LOS SISTEMAS")]

UPS = [("agua", 534210, 9408650, "Nuevo Tallán", "NO", "NO", "SI")]
UP_AGUA = (1, "Subterranea", "Pozo tubular Nuevo Tallán", "Sistema de agua por bombeo")
ACT_AGUA = [("Captación subterránea", "und", 1, "ml", 48, 15, "Regular", "Si", "Sector La Bocana", "Si", 534210, 9408650, "Pozo entubado con filtros incrustados"), ("Estación de bombeo  ", "und", 1, "m2", 10, 15, "Malo", "Si", "Sector La Bocana", "Si", 534214, 9408655, "Bomba con repuestos descontinuados y tablero quemado"),
            ("Línea de impulsión", "ml", 640, "", "", 15, "Malo", "Si", "La Bocana a tanque", "No", 534480, 9408910, "Tubería con seis reparaciones provisionales"), ("Reservorio", "und", 1, "m3", 10, 15, "Malo", "Si", "Centro del caserío", "Si", 534690, 9409105, "Tanque elevado con acero expuesto"),
            ("Conexiones domiciliarias", "und", 88, "", "", 15, "Malo", "Si", "Nuevo Tallán", "No", 534720, 9409140, "Conexiones clandestinas y sin caja")]
SB = [(("Nuevo Tallán", "SI", "SI", 3.1, "Arena limosa muy permeable"), [("Letrina o similar", 96, "Quincha y calamina", 11, "Malo", 40, "Hoyos inundados en la última temporada de lluvias")])]
VULNERABILIDAD = [("Muy alto", "Alto", "Alto", "Alto", "Muy alto", "Muy alto")]
GESTION = [[("agua", "Junta de Administración de Servicio de Saneamiento", "NO", "NO", 0.71, 1150, 8, "NO", 88, 0, 2, 1, "El recibo de luz de la bomba consume casi toda la recaudación")]]
CALIDAD = [(0, 0)]
MANTENIMIENTO = {"agua": [("Producción", "Estación de bombeo  ", "Revisión del tablero", "Rebobinado del motor", "Semestral", F(2026, 4, 14), "Se rebobinó el motor de la bomba"), ("Producción", "Reservorio", "Lavado con cloro", "Ninguno", "Semestral", F(2026, 7, 20), "Se lavó el tanque elevado")]}

ANIO_BASE, TASA = 2026, 0.0118
POB = [(521, 124, 680, "Encuesta de Campo")]
IE_N, OTRAS_N = 2, 1
FUENTES_DATO = ["Encuesta de campo", "Encuesta de campo", "Encuesta de campo", "Informe de la JASS", "Encuesta de campo", "Encuesta de campo", "ESCALE - MINEDU", "Municipalidad distrital", "INEI - Censo 2017"]
ACCESO_AGUA, ACCESO_SAN = [(370, 88)], [(0, 0)]
ACARREO = [(30, 4, 2, 20), (26, 2, 2, 20), (28, 2, 2, 18), None]
INVOLUCRADOS = [("Familias de Nuevo Tallán", "Cooperante", "Recibir agua todos los días y contar con baño", "Reuniones quincenales con el núcleo ejecutor", "Participar en el núcleo ejecutor y en la obra"),
                ("JASS Nuevo Tallán", "Cooperante", "Bajar el costo de la energía", "Capacitarla en operación de bombas", "Llevar el control de la cuota y del cloro"),
                ("Programa Nacional de Saneamiento Rural", "Cooperante", "Cumplir la meta de cierre de brechas", "Firmar el convenio de cooperación", "Financiar la obra y supervisar al núcleo ejecutor")]
PROBLEMA = "Deficiente prestación de los servicios de agua potable y saneamiento en el caserío Nuevo Tallán"
CAUSAS = {"agua": ("Equipos e infraestructura de agua en mal estado", ["Bomba y tablero eléctrico obsoletos", "Tanque elevado con riesgo de colapso"]), "ubs": ("Letrinas que se inundan y contaminan el suelo", ["Hoyos secos en suelo con napa alta"]),
          "gestion": ("Débil capacidad de la JASS y de las familias", ["Desconocimiento de la operación de bombas"])}
EFECTO = "Elevados casos de enfermedades diarreicas y dengue"
OBJETIVO = "Eficiente prestación de los servicios de agua potable y saneamiento en el caserío Nuevo Tallán"
MEDIOS = {"agua": ("Equipos e infraestructura de agua en buen estado", ["Bomba sumergible con tablero nuevo", "Tanque elevado seguro y de mayor volumen"]), "ubs": ("UBS elevadas que no contaminan el suelo", ["Baños con arrastre hidráulico y biodigestor sellado"]),
          "gestion": ("Fortalecida capacidad de la JASS y de las familias", ["Conocimiento de la operación de bombas"])}
FIN = "Menores casos de enfermedades diarreicas y dengue"
_UB = ("Servicio de saneamiento", "Sistema de saneamiento básico Nuevo Tallán", "Construcción de 127 UBS elevadas con arrastre hidráulico, biodigestor y zanja de infiltración")
ALTERNATIVAS = [[("Servicio de agua potable", "Sistema de agua potable Nuevo Tallán", "Bomba sumergible con energía de la red, impulsión de 710 m, tanque elevado de 20 m3 y 127 conexiones"), _UB],
                [("Servicio de agua potable", "Sistema de agua potable Nuevo Tallán", "Bomba con paneles solares de 6 kW, impulsión de 710 m, tanque elevado de 30 m3 y 127 conexiones"), _UB]]
ANALISIS_ALT = "las dos alternativas difieren en la fuente de energía de la bomba. La solar evita el recibo de luz, pero exige un tanque mayor y reponer baterías e inversores cada ocho años, por lo que su costo social es más alto."
BRECHA = {"agua": 151, "san": 521, "cloro": 88, "horas": 370}

MESES = (2, 5)
DEMANDA = {25: (0.7102, 1), 26: (0, 1), 28: (45, 90), 29: (0, None), 30: (0.25, 0.3), 31: (1.3, 1.3), 32: (2, 2), 33: (0.4, 0.2), 34: (3, 24), 35: (6, 8), 36: (0, 2)}
DEMANDA_DICE = {28: 60}  # FE DE ERRATAS: 60 (sin arrastre) -> 90
IE = [("Institución educativa inicial N° 1507", 1, 31, 20), ("Institución educativa primaria N° 14102", 1, 88, 20)]
OTRAS = {"ubs": (3, 3)}
OFERTA = {11: (3.2, 3.2), 12: (2, 2), 13: (1.4, 1.4), 16: (10, 10), 17: (1.8, 1.8), 18: (1.5, 1.7), 19: (88, 88), 25: (0, 0)}
TECNICA = {"agua": ("El pozo actual está a 700 m del caserío, fuera de la zona de anegamiento", "Caudal de bombeo de 2.6 l/s durante 8 horas y tanque de 20 m3", "Bombeo eléctrico con variador de velocidad y dosificador de cloro", "Rehabilitar el pozo, cambiar la bomba y el tablero, tender 710 m de impulsión y construir un tanque elevado de 20 m3"),
           "ubs": ("En cada lote, sobre una plataforma de 0.60 m por la inundación", "127 unidades: 124 viviendas y tres instituciones", "Arrastre hidráulico con biodigestor sellado y zanja de infiltración superficial", "Se construirán 127 UBS elevadas de albañilería con inodoro, ducha y lavadero")}
TIPO_AGUA, TIPO_FUENTE, TEC_UBS = "Sistema por bombeo sin tratamiento", "FUENTE SUBTERRANEA", "ARRASTRE HIDRÁULICO"
TER, PADR = "Escritura de donación N° 214-2025", "Padrón de familias beneficiarias"
METAS = {"agua": [("Reparación", "Captación subterránea", "Infraestructura", "und", 1, "ml", 48, "Limpieza y desarrollo del pozo tubular", TER), ("Adquisición", "Estación de bombeo  ", "Equipos", "und", 1, "", "", "Bomba sumergible de 5.5 HP con variador", TER), ("Construcción", "Línea de impulsión", "Infraestructura", "ml", 710, "", "", "Tubería PVC C-10 de 3 pulgadas", "Autorización de uso de vía"),
                  ("Construcción", "Reservorio", "Infraestructura", "und", 1, "m3", 20, "Tanque elevado de concreto armado", TER), ("Construcción", "Red de distribución", "Infraestructura", "ml", 2870, "", "", "Tubería PVC C-10 de 1 a 2 pulgadas", "Autorización de uso de vía"), ("Construcción", "Conexiones domiciliarias", "Infraestructura", "und", 127, "", "", "Caja, llave y micromedidor", PADR)],
         "ubs": [[("Construcción", "Unidad Básica de Saneamiento (UBS)", "Infraestructura", "und", 127, "m2", 5, "Arrastre hidráulico elevada con biodigestor", PADR)]]}
OBRAS = {"agua": [("Reparación", "Captación subterránea", "und", 1, 28400, {3: 1}), ("Adquisición", "Estación de bombeo  ", "und", 1, 39700, {4: 1}), ("Construcción", "Línea de impulsión", "ml", 710, 58.2, {3: 710}), ("Construcción", "Reservorio", "und", 1, 146500, {3: 0.2, 4: 0.5, 5: 0.3}),
                  ("Construcción", "Red de distribución", "ml", 2870, 37.4, {4: 1435, 5: 1435}), ("Construcción", "Conexiones domiciliarias", "und", 127, 890, {5: 64, 6: 63})],
         "ubs": [("Construcción", "Unidad Básica de Saneamiento (UBS)", "und", 127, 12340, {3: 25, 4: 40, 5: 40, 6: 22})],
         "int": [("Implementación", "Plan de comunicación y educación sanitaria", "Plan", 1, 33700, {3: 0.2, 4: 0.2, 5: 0.2, 6: 0.2, 7: 0.2}), ("Implementación", "Plan de capacitación para la gestión del servicio", "Plan", 1, 21900, {5: 0.4, 6: 0.3, 7: 0.3})]}
MITIGA, FLETE = {"agua": 9300, "ubs": 12500}, {"agua": 22600, "ubs": 47400}
GG, UTI, IGV = 0.085, 0, 0
SIN_IGV = "Al ejecutarse por núcleo ejecutor no se consideran utilidad ni impuesto general a las ventas."
INDIRECTOS = {0: ("Estudio", 1, 71300, F(2027, 3, 1), F(2027, 4, 23), {1: 0.5, 2: 0.5}), 1: ("Servicio", 1, 12400, F(2027, 3, 8), F(2027, 4, 30), {1: 0.5, 2: 0.5}), 2: ("Servicio", 1, 104000, F(2027, 5, 3), F(2027, 9, 30), {3: 0.2, 4: 0.2, 5: 0.2, 6: 0.2, 7: 0.2}),
              4: ("Global", 1, 35200, F(2027, 3, 1), F(2027, 9, 30), {1: 0.1, 2: 0.1, 3: 0.2, 4: 0.2, 5: 0.2, 6: 0.1, 7: 0.1}), 5: ("Servicio", 1, 16800, F(2027, 9, 6), F(2027, 9, 30), {7: 1})}
CONTROL = 0
PERIODICIDAD, PERIODOS = "Mensual", 7
FECHAS = {"agua": (F(2027, 5, 3), F(2027, 8, 27)), "ubs": (F(2027, 5, 10), F(2027, 8, 20)), "int": (F(2027, 5, 3), F(2027, 9, 28))}

OYM = {"admin": {1: ("personal", (1, 1450, 12), (1, 500, 12)), 3: ("global", (1, 240, 1), (1, 100, 1)), 4: ("global", (1, 60, 12), (1, 25, 12)), 6: ("kWh", (1250, 0.78, 12), (780, 0.78, 12))},
       "rut": {2: ("personal", (3, 65, 12), (1, 65, 6)), 4: ("global", (1, 450, 2), (1, 300, 1))}, "per": {0: ("personal", (1, 1800, 1), None), 1: ("personal", (2, 120, 2), (2, 120, 1)), 4: ("global", (1, 2600, 1), (1, 900, 1))},
       "ubs_rut": {4: ("global", (1, 7.5, 12), None)}, "ubs_per": {2: ("personal", (1, 65, 1), None), 4: ("global", (1, 30, 1), None)}}
CLORO = (0.0023, 16.4)
N_UBS = (0, 127)
FC = (0.943, 0.847, 0.80, 0.65, 0.62, 0.735)
REPARTO = {"agua": (.12, .54, .10, .08, .13, .03), "ubs": (0, .62, .11, .10, .17, 0), "int": (0, .35, .65, 0, 0, 0)}
MOROSIDAD, EXONERADOS, SUBSIDIO = 0.15, 4, ("Municipalidad Distrital de La Arena", "Ordenanza Municipal N° 011-2026-MDLA")
RIESGOS = [("Operacional", "Corte de energía o quemado de la bomba", "media", "mayor", "Bomba de reserva y contrato de mantenimiento"), ("Contexto de cambio climático", "Inundación de las UBS por El Niño", "alta", "mayor", "Plataformas de 0.60 m y biodigestores anclados"), ("Mercado", "Alza de la tarifa eléctrica", "media", "moderado", "Revisión anual de la cuota familiar")]
AMB_EJEC = (["Polvo por movimiento de arena", "Acumulación de residuos de obra en las calles"], "Riego de los frentes y recojo semanal de residuos")
AMB_FUNC = [("Lodos de los biodigestores", "Extracción cada 18 meses y secado en lecho", 2300)]
ACTA = ["Convenio de cooperación N° 076-2026/PNSR", "El Programa Nacional de Saneamiento Rural y los representantes del caserío Nuevo Tallán convienen:", "Primera: la obra se ejecuta mediante ADMINISTRACIÓN INDIRECTA - NÚCLEO EJECUTOR, elegido en asamblea del 27 de septiembre de 2026.",
        "Segunda: el financiamiento es con cargo a RECURSOS ORDINARIOS del Programa.", "Tercera: la Junta Administradora de Servicios de Saneamiento (JASS) Nuevo Tallán recibirá las obras y será responsable de su operación y mantenimiento.", "Cuarta: el plazo de obra es de cinco meses contados desde la entrega del terreno."]
MODALIDAD, FINANCIA, OPERADOR = 3, 0, "Junta Administradora de Servicios de Saneamiento (JASS) Nuevo Tallán"
INDICADORES = {9: "Reducción de 46 a 22 casos anuales de diarrea en menores de once años", 10: "124 familias con agua 24 horas y baño propio desde el primer año", 11: "Un sistema de bombeo de 2.6 l/s con 127 conexiones medidas", 12: "Existen 127 UBS elevadas funcionando y con mantenimiento", 15: "Cinco directivos de la JASS certificados en operación de bombas"}
ACCIONES = [("Rehabilitación del pozo y equipamiento", "1 pozo, 1 bomba y 1 tablero"), ("Construcción de la impulsión y el tanque elevado", "710 m de tubería y 1 tanque de 20 m3"), ("Renovación de redes y conexiones", "2 870 m y 127 conexiones"), ("Construcción de UBS elevadas", "127 baños con biodigestor"), ("Capacitación y educación sanitaria", "2 planes en 5 meses")]
CONCLUSION = "Se recomienda ejecutar la alternativa 1, que resuelve el problema con el menor costo social, y formalizar el subsidio municipal antes de iniciar la obra."
RESULTADOS = {"inversion": 2616793.95, "social": 2068231.03, "van": 1737202.6, "tir": 0.4252, "ice": 2945.22}  # calculados con la propia ficha
ALT2 = {"inversion": 2748310.6, "social": 2172906.44, "van": 1691402.37, "tir": 0.3987, "ice": 2945.22}
CONFLICTOS = {"POBL!J27": [124, 131]}
DOCUMENTOS = [("01_Ficha_Resumen_Nuevo_Tallan.pdf", "Ficha resumen – Nuevo Tallán", [s_general, s_alternativas, s_brecha, s_indicadores, "El padrón electoral registra 131 viviendas en el caserío Nuevo Tallán."]),
              ("02_Encuesta_de_Campo.xlsx", "Encuesta de campo", [s_poblacion, s_gestion, s_involucrados]), ("03_Informe_Tecnico_Situacional.docx", "Informe técnico situacional", [s_fisico, s_unidades, s_basico]),
              ("04_Foto_Matriz_de_Peligros.png", "Matriz de peligros", [s_peligros]), ("05_Vulnerabilidad_y_Arbol.pptx", "Vulnerabilidad y árbol de problemas", [s_vulnerabilidad, s_arbol]),
              ("06_Planteamiento_Tecnico.docx", "Planteamiento técnico", [s_demanda, s_oferta, s_tecnica]), ("07_Presupuesto_Nucleo_Ejecutor.pdf", "Presupuesto", [s_presupuesto]), ("08_Cronograma_Mensual.xlsx", "Cronograma", [s_cronograma]),
              ("09_OyM_Evaluacion_Sostenibilidad.xlsx", "Operación, evaluación y sostenibilidad", [s_oym, s_social, s_sostenibilidad]), ("10_Marco_Logico.docx", "Marco lógico y conclusiones", [s_marco]),
              ("11_Convenio_Escaneado.pdf", "Convenio de cooperación", [s_acta]), ("12_Fe_de_Erratas.txt", "Fe de erratas", ["En el planteamiento técnico (documento 06), la dotación domiciliaria con proyecto dice 60 l/hab/día, que corresponde a UBS sin arrastre; debe decir 90 l/hab/día, por ser UBS con arrastre hidráulico en la costa."])]
LEEME = """Qué prueba: bombeo (impulsión, energía, horas de bombeo), núcleo ejecutor sin utilidad ni IGV, una sola unidad productora y un
solo centro poblado, entidad nacional, subsidio de la cuota y dos alternativas.
Conflictos: viviendas (02: 124; 01: 131).
Fe de erratas: dotación con proyecto (60 -> 90 l/hab/día)."""
