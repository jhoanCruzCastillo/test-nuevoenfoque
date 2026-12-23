"""Caso «Paccha»: los CUATRO sistemas en un centro poblado y un anexo de la sierra (Vinchos, Huamanga, Ayacucho): ampliación
y mejoramiento del agua potable, UBS con arrastre hidráulico para lo disperso, alcantarillado y PTAR. Obra por contrata,
con utilidad e IGV, dos alternativas y servicios existentes administrados por una JASS. Departamento, provincia y distrito
son reales; los centros poblados, cifras, nombres, ubigeos y resoluciones son ficticios."""
import datetime

from motor_casos import *  # noqa: F401,F403

F = datetime.date
TITULO = "Agua potable, UBS con arrastre, alcantarillado y PTAR en Paccha Alta y Ccollpa (sierra, contrata)"
SISTEMAS = {"agua": "AMPLIACIÓN Y MEJORAMIENTO", "ubs": "CREACIÓN", "alc": "AMPLIACIÓN Y MEJORAMIENTO", "ptar": "MEJORAMIENTO"}
PROYECTO = ("AMPLIACIÓN Y MEJORAMIENTO DE LOS SERVICIOS DE AGUA POTABLE Y ALCANTARILLADO Y MEJORAMIENTO DEL TRATAMIENTO DE AGUAS RESIDUALES EN EL CENTRO POBLADO PACCHA ALTA Y CREACIÓN DE UBS EN EL ANEXO CCOLLPA, "
            "DISTRITO DE VINCHOS, PROVINCIA DE HUAMANGA, DEPARTAMENTO DE AYACUCHO")
NIVEL, ENTIDAD = "GOBIERNO LOCAL", "Municipalidad Distrital de Vinchos"
UF, UF_RESP, FORMULADOR = "Unidad Formuladora de la Subgerencia de Estudios", "Ing. Delia Quispe Huarancca", "Econ. Rómulo Yaranga Ccente"
UEI, UEI_RESP = "Subgerencia de Infraestructura y Obras Públicas", "Ing. Percy Bautista Arango"
LUGAR = ("AYACUCHO", "HUAMANGA", "VINCHOS")
CCPP = [("Paccha Alta", "0501130028"), ("Ccollpa", "0501130031")]

ZONA = "SIERRA"
FISICO = [("Limo arcilloso con bolonería", 3285, "4 a 18", 720, 58), ("Grava limosa", 3340, "3 a 17", 735, 57)]
FUENTE_FISICO = "SENAMHI, estación Cuchoquesera"
FUENTES = [("Manantial Puquio Alto", F(2026, 8, 12), 1.9, 1.5, 3462, 571240, 8536870, "Consumo humano", "SI", "Resolución Administrativa N° 0187-2019-ANA-ALA.AYACUCHO", "Cumple los LMP; coliformes totales leves"),
           ("Manantial Yanaccaca", F(2026, 8, 12), 2.6, 2.1, 3495, 571905, 8537420, "Sin uso", "SI", "Resolución Administrativa N° 0265-2026-ANA-ALA.AYACUCHO", "Cumple todos los LMP")]
TRATAMIENTO = ("NO", "los manantiales NO necesitan planta de tratamiento; basta la desinfección con cloro en el reservorio.")
PELIGROS = [("Helada", "SI", "Alto", "Medio", "Alto", "Si", "Heladas más intensas entre junio y agosto", "Medio", AGUA), ("Deslizamientos", "SI", "Medio", "Alto", "Alto", "Si", "Lluvias concentradas que saturan la ladera", "Alto", AGUA),
            ("Inundaciones", "NO", "Bajo", "Medio", "Medio", "No", "", "Bajo", PTAR), ("Sismos", "SI", "Medio", "Medio", "Medio", "No", "", "Bajo", "TODOS LOS SISTEMAS")]

UPS = [("agua", 571240, 8536870, "Paccha Alta", "NO", "NO", "NO"), ("ubs", 572610, 8536120, "Ccollpa", "NO", "NO", "NO"), ("alc", 571880, 8535640, "Paccha Alta", "NO", "NO", "NO"), ("ptar", 572145, 8535110, "Paccha Alta", "NO", "NO", "SI")]
UP_AGUA = (1, "Subterranea", "Manantial Puquio Alto", "Sistema de agua por gravedad")
ACT_AGUA = [("Captación subterránea", "und", 1, "m2", 9, 21, "Regular", "Si", "Puquio Alto", "Si", 571240, 8536870, "Captación de ladera con filtraciones en la cámara húmeda"),
            ("Línea de conducción", "ml", 1860, "", "", 21, "Malo", "Si", "Puquio Alto a Paccha Alta", "Si", 571402, 8536610, "Tubería expuesta en tres tramos y con uniones rotas"),
            ("Reservorio", "und", 1, "m3", 12, 21, "Malo", "Si", "Cerro Paccha", "Si", 571610, 8536190, "Muros fisurados y sin caseta de cloración"),
            ("Red de distribución", "ml", 2940, "", "", 18, "Regular", "Si", "Paccha Alta", "No", 571790, 8535880, "Diámetros menores que los requeridos y válvulas trabadas"),
            ("Conexiones domiciliarias", "und", 96, "", "", 18, "Regular", "Si", "Paccha Alta", "No", 571815, 8535820, "Piletas sin caja ni llave de corte")]
SB = [(("Ccollpa", "NO", "NO", 6.2, "Grava limosa que infiltra bien"), [("Letrina o similar", 24, "Adobe y calamina", 12, "Malo", 9, "Hoyos colmatados y casetas sin puerta"), ("UBS sin Arrastre Hidráulico", 4, "Madera", 6, "Regular", 3, "Cámaras secas usadas como depósito")])]
UP_ALC = ("Sistema de alcantarillado sanitario de Paccha Alta", "Paccha Alta", 2.4, 0.8, "Mixto", "NO", "NO", 17, "SI", "REGULAR", 571880, 8535640, "Colectores con atoros frecuentes en las cuadras bajas")
ACT_ALC = [("Conexiones domiciliarias de alcantarillado", "und", 78, "", "", 17, "SI", "REGULAR", "NO", 571860, 8535700, "Cajas de registro sin tapa"), ("Colector ", "ml", 1720, "", "", 17, "SI", "MALO", "SI", 571905, 8535590, "Tubería de concreto con pendientes invertidas y ocho buzones rotos")]
UP_PTAR = ("Tratamiento primario", "Tanque Imhoff", "Paccha Alta", 1.6, 0.3, "Mixto", "NO", "NO", 17, "NO", "MALO", 572145, 8535110, "Tanque colmatado y fuera de servicio desde 2021")
RECEPTOR = ("Riachuelo Huatatas Chico", "Paccha Alta", 0.8, 0, "NO", "NO", 572230, 8535020, "Recibe el desagüe crudo; aguas abajo riega pastos")
ACT_PTAR = [("Emisor", "ml", 260, "", "", 17, "SI", "MALO", "SI", 572060, 8535280, "Tubería rota que aflora en el camino"), ("Tratamiento de agua residual", "und", 1, "m2", 64, 17, "NO", "MALO", "SI", 572145, 8535110, "Estructura fisurada con lodos sin purgar")]
VULNERABILIDAD = [("Alto", "Medio", "Medio", "Medio", "Alto", "Alto"), ("Alto", "Alto", "Alto", "Medio", "Alto", "Alto"), ("Medio", "Medio", "Alto", "Medio", "Alto", "Alto"), ("Alto", "Alto", "Alto", "Alto", "Muy alto", "Muy alto")]
JASS, POBL_ = "Junta de Administración de Servicio de Saneamiento", "Población"
GESTION = [[("agua", JASS, "NO", "NO", 0.8, 640, 5, "NO", 92, 1, 2, 1, "La cuota no alcanza para comprar cloro ni repuestos"), ("alc", JASS, "NO", "NO", 0.65, 210, 2, "NO", 74, 1, 2, 1, "No tienen equipo para desatorar los colectores"), ("ptar", JASS, "NO", "NO", 0, 0, 0, "NO", 0, 0, 0, 0, "Tanque Imhoff abandonado por falta de presupuesto")],
           [("ubs", POBL_, "NO", "NO", 0.12, 0, 0, "NO", 0, 0, 0, 0, "Cada familia limpia su letrina sin asistencia técnica")]]
CALIDAD = [(0, 30), (0, 0)]
MANTENIMIENTO = {"agua": [("Producción", "Captación subterránea", "Limpieza de la cámara húmeda", "Resane de filtraciones", "Semestral", F(2026, 5, 18), "Se limpió y se retiraron raíces"), ("Producción", "Reservorio", "Lavado y desinfección", "Ninguno", "Trimestral", F(2026, 9, 7), "Se lavó con lejía y se purgó"),
                          ("Distribución", "Red de distribución", "Purga de extremos", "Cambio de tubería rota", "Semestral", F(2026, 6, 22), "Se repararon cuatro fugas en la calle principal")],
                 "alc": [("", "Colector ", "Limpieza de buzones", "Desatoro con varillas", "Anual", F(2026, 3, 9), "Se desatoraron dos cuadras de la parte baja")]}

ANIO_BASE, TASA = 2026, 0.0085
POB = [(462, 120, 890, "Padrón de Usuarios"), (126, 33, 760, "Padrón de Usuarios")]
IE_N, OTRAS_N = 2, 2
FUENTES_DATO = ["Padrón de usuarios", "Padrón de usuarios", "Cálculo propio", "Informe de la JASS", "Informe de la JASS", "Encuesta de campo", "ESCALE - MINEDU", "Municipalidad distrital", "INEI - Censo 2017"]
ACCESO_AGUA, ACCESO_SAN = [(370, 96), (0, 0)], [(300, 78), (0, 0)]
ACARREO = [(26, 4, 2, 20), (28, 1, 2, 20), (24, 2, 2, 18), None]
INVOLUCRADOS = [("Población de Paccha Alta y Ccollpa", "Cooperante", "Tener agua continua y dejar de usar letrinas", "Asambleas y visitas casa por casa", "Asistir a las capacitaciones y pagar la cuota"),
                ("Junta Administradora de Paccha", "Cooperante", "Contar con sistemas que pueda operar", "Capacitarla durante la obra", "Operar y mantener los sistemas"),
                ("Dueños de terrenos de la línea nueva", "Oponente", "Evitar daños en sus chacras", "Suscribir actas de paso y pagar los cultivos", "Permitir el tendido de la tubería"),
                ("Municipalidad Distrital de Vinchos", "Cooperante", "Cerrar la brecha de saneamiento", "Gestionar el financiamiento con el ministerio", "Supervisar la obra y asistir a la JASS")]
PROBLEMA = "Inadecuados servicios de agua potable y saneamiento en la población de Paccha Alta y el anexo Ccollpa"
CAUSAS = {"agua": ("Deterioro e insuficiencia de la infraestructura de agua", ["Captación y conducción con más de veinte años de uso", "Reservorio fisurado de baja capacidad", "Viviendas de Ccollpa sin conexión"]),
          "ubs": ("Letrinas en mal estado en el anexo", ["Hoyos colmatados sin arrastre hidráulico"]), "alc": ("Colectores insuficientes y deteriorados", ["Tuberías de concreto con pendientes invertidas", "Viviendas nuevas sin conexión al desagüe"]),
          "ptar": ("Vertimiento de aguas residuales sin tratar", ["Tanque Imhoff colmatado y fuera de servicio"]), "gestion": ("Deficiente gestión de la JASS", ["Cuota familiar insuficiente", "Limitados hábitos de higiene"])}
EFECTO = "Mayor incidencia de enfermedades gastrointestinales y dérmicas"
OBJETIVO = "Adecuados servicios de agua potable y saneamiento en la población de Paccha Alta y el anexo Ccollpa"
MEDIOS = {"agua": ("Suficiente y renovada infraestructura de agua", ["Nueva captación y conducción renovada", "Reservorio nuevo de mayor capacidad", "Viviendas de Ccollpa con conexión"]),
          "ubs": ("Unidades básicas de saneamiento en el anexo", ["UBS con arrastre hidráulico y biodigestor"]), "alc": ("Colectores suficientes y renovados", ["Tuberías de PVC con pendientes adecuadas", "Viviendas nuevas conectadas al desagüe"]),
          "ptar": ("Vertimiento de aguas residuales tratadas", ["Planta de tratamiento nueva y operativa"]), "gestion": ("Eficiente gestión de la JASS", ["Cuota familiar que cubre los costos", "Adecuados hábitos de higiene"])}
FIN = "Menor incidencia de enfermedades gastrointestinales y dérmicas"
_AG = ("Servicio de agua potable", "Sistema de agua potable de Paccha Alta", "Captación del manantial Yanaccaca, renovación de 4 120 m de conducción, reservorio de 25 m3, 5 260 m de redes y 157 conexiones")
_UB = ("Servicio de saneamiento", "Sistema de saneamiento básico de Ccollpa", "Construcción de 34 UBS con arrastre hidráulico, biodigestor y pozo de percolación")
ALTERNATIVAS = [[_AG, _UB, ("Servicio de saneamiento", "Alcantarillado y PTAR de Paccha Alta", "Renovación de 1 720 m y ampliación de 890 m de colectores, 123 conexiones y PTAR con tanque Imhoff nuevo y filtro percolador")],
                [_AG, _UB, ("Servicio de saneamiento", "Alcantarillado y PTAR de Paccha Alta", "Los mismos colectores y conexiones, con PTAR de reactor anaerobio de flujo ascendente y humedal")]]
ANALISIS_ALT = ("las dos alternativas usan las mismas obras de agua, UBS y colectores y difieren solo en la planta de tratamiento. Se eligió la alternativa 1 por su menor costo de inversión y de operación; "
                "las lagunas de estabilización se descartaron por falta de terreno.")
BRECHA = {"agua": 218, "san": 288, "cloro": 66, "horas": 370}

MESES = (3, 9)
DEMANDA = {25: (0.6293, 1), 26: (0, 0.2143), 27: (0.5102, 0.7857), 28: (65, 80), 29: (0, None), 30: (0.15, 0.25), 31: (1.3, 1.3), 32: (2, 2), 33: (0.35, 0.2), 34: (9, 24), 37: (0.8, 0.8)}
IE = [("Institución educativa inicial N° 432", 1, 24, 20), ("Institución educativa primaria N° 38115", 1, 71, 20)]
OTRAS = {"ubs": (1, 1), "alc": (3, 3)}
OFERTA = {11: (1.5, 1.5), 12: (1.2, 1.2), 15: (1.1, 1.2), 16: (12, 12), 17: (1.6, 1.6), 18: (1.6, 1.8), 19: (96, 96), 25: (0, 0), 26: (78, 78), 27: (0, 0)}
TECNICA = {"agua": ("Captación nueva en Yanaccaca, 1.9 km arriba de la actual y con cota suficiente", "Demanda máxima diaria de 1.05 l/s al año 20 y reservorio de 25 m3", "Sistema por gravedad con cloración por goteo; no requiere planta porque el agua cumple los LMP", "Dos captaciones de ladera, conducción renovada de PVC de 2 pulgadas, reservorio de 25 m3 y redes nuevas hasta Ccollpa"),
           "ubs": ("En el lote de cada familia de Ccollpa, donde la vivienda es dispersa", "Una UBS por vivienda y una para el local comunal, 34 en total", "Arrastre hidráulico con biodigestor, porque el suelo infiltra a 6.2 min/cm", "Se construirán 34 UBS de albañilería con inodoro, ducha, lavadero, biodigestor de 600 litros y pozo de percolación"),
           "alc": ("Sigue las calles de Paccha Alta con pendiente natural hacia el riachuelo", "Caudal máximo horario de 1.70 l/s al año 20", "Tubería de PVC de 6 y 8 pulgadas con buzones de concreto", "Se renovarán 1 720 m de colectores, se ampliarán 890 m y se instalarán 123 conexiones"),
           "ptar": ("En el terreno comunal de la planta actual, a 480 m de la última vivienda", "Caudal promedio de tratamiento de 0.85 l/s", "Tanque Imhoff seguido de filtro percolador, con lecho de secado de lodos", "Planta nueva con rejas, desarenador, tanque Imhoff, filtro percolador, desinfección y cerco perimétrico")}
TIPO_AGUA, TIPO_FUENTE, TEC_UBS = "Sistema por gravedad sin tratamiento", "FUENTE SUBTERRANEA", "ARRASTRE HIDRÁULICO"
TER, PASO, PADR = "Acta de donación de terreno N° 007-2026", "Actas de autorización de paso", "Padrón de beneficiarios firmado"
METAS = {"agua": [("Construcción", "Captación subterránea", "Infraestructura", "und", 1, "m2", 12, "Captación de ladera tipo C-1 de concreto armado", TER), ("Reparación", "Captación subterránea", "Infraestructura", "und", 1, "m2", 9, "Resane e impermeabilización de cámara húmeda", TER), ("Construcción", "Línea de conducción", "Infraestructura", "ml", 4120, "", "", "Tubería PVC C-10 de 2 pulgadas", PASO),
                  ("Construcción", "Reservorio", "Infraestructura", "und", 1, "m3", 25, "Apoyado circular con caseta de cloración", TER), ("Construcción", "Línea de aducción", "Infraestructura", "ml", 310, "", "", "Tubería PVC C-10 de 2 1/2 pulgadas", PASO), ("Construcción", "Red de distribución", "Infraestructura", "ml", 5260, "", "", "Tubería PVC C-10 de 3/4 a 2 pulgadas", PASO), ("Construcción", "Conexiones domiciliarias", "Infraestructura", "und", 157, "", "", "Caja, llave de paso y micromedidor", PADR)],
         "ubs": [[], [("Construcción", "Unidad Básica de Saneamiento (UBS)", "Infraestructura", "und", 34, "m2", 5.2, "Arrastre hidráulico con biodigestor", PADR)]],
         "alc": [("Construcción", "Conexiones domiciliarias de alcantarillado", "Infraestructura", "und", 123, "", "", "Tubería PVC de 6 pulgadas y caja de registro", PADR), ("Construcción", "Colector ", "Infraestructura", "ml", 2610, "", "", "Tubería PVC de 8 pulgadas con 46 buzones", "Resolución de uso de vía N° 021-2026")],
         "ptar": [("Construcción", "Emisor", "Infraestructura", "ml", 320, "", "", "Tubería PVC de 8 pulgadas", PASO), ("Construcción", "Tratamiento de agua residual", "Infraestructura", "und", 1, "m2", 410, "Tanque Imhoff y filtro percolador", TER)]}
OBRAS = {"agua": [("Construcción", "Captación subterránea", "und", 1, 19850, {2: 1}), ("Reparación", "Captación subterránea", "und", 1, 6400, {2: 1}), ("Construcción", "Línea de conducción", "ml", 4120, 34.6, {2: 2620, 3: 1500}), ("Construcción", "Reservorio", "und", 1, 88600, {2: 0.4, 3: 0.6}),
                  ("Construcción", "Línea de aducción", "ml", 310, 63.8, {3: 310}), ("Construcción", "Red de distribución", "ml", 5260, 31.9, {3: 5260}), ("Construcción", "Conexiones domiciliarias", "und", 157, 985, {3: 60, 4: 97})],
         "ubs": [("Construcción", "Unidad Básica de Saneamiento (UBS)", "und", 34, 13250, {3: 20, 4: 14})],
         "alc": [("Construcción", "Conexiones domiciliarias de alcantarillado", "und", 123, 720, {3: 63, 4: 60}), ("Construcción", "Colector ", "ml", 2610, 148.5, {2: 1310, 3: 1300})],
         "ptar": [("Construcción", "Emisor", "ml", 320, 132, {3: 320}), ("Construcción", "Tratamiento de agua residual", "und", 1, 318400, {2: 0.3, 3: 0.4, 4: 0.3})],
         "int": [("Implementación", "Plan de comunicación y educación sanitaria", "Plan", 1, 42600, {2: 0.3, 3: 0.4, 4: 0.3}), ("Implementación", "Plan de capacitación para la gestión del servicio", "Plan", 1, 27900, {3: 0.5, 4: 0.5}), ("Implementación", "Plan de Monitoreo Arqueológico", "Plan", 1, 16500, {2: 0.6, 3: 0.4})]}
MITIGA, FLETE = {"agua": 12600, "ubs": 6300, "alc": 8900, "ptar": 11400}, {"agua": 38700, "ubs": 21500, "alc": 24300, "ptar": 17800}
GG, UTI, IGV = 0.10, 0.07, 0.18
INDIRECTOS = {0: ("Estudio", 1, 118500, F(2027, 1, 11), F(2027, 3, 31), {1: 1}), 1: ("Servicio", 1, 18900, F(2027, 1, 18), F(2027, 3, 31), {1: 1}), 2: ("Servicio", 1, 162000, F(2027, 4, 5), F(2027, 12, 30), {2: 0.33, 3: 0.33, 4: 0.34}), 3: ("Servicio", 1, 24500, F(2027, 4, 5), F(2027, 12, 30), {2: 0.33, 3: 0.33, 4: 0.34}),
              4: ("Global", 1, 58000, F(2027, 1, 11), F(2027, 12, 30), {1: 0.25, 2: 0.25, 3: 0.25, 4: 0.25}), 5: ("Servicio", 1, 21000, F(2027, 12, 1), F(2027, 12, 30), {4: 1})}
CONTROL = 46800
PERIODICIDAD, PERIODOS = "Trimestral", 4
FECHAS = {"agua": (F(2027, 4, 5), F(2027, 11, 12)), "ubs": (F(2027, 7, 5), F(2027, 11, 26)), "alc": (F(2027, 5, 3), F(2027, 11, 5)), "ptar": (F(2027, 5, 17), F(2027, 12, 17)), "int": (F(2027, 4, 5), F(2027, 12, 17))}

OYM = {"admin": {1: ("personal", (1, 600, 12), (1, 300, 12)), 3: ("global", (1, 180, 1), (1, 90, 1)), 4: ("global", (1, 45, 12), (1, 20, 12))},
       "rut": {2: ("personal", (4, 60, 6), (2, 60, 4)), 3: ("global", (1, 210, 1), None), 4: ("global", (1, 380, 2), (1, 250, 2))}, "per": {1: ("personal", (3, 110, 2), (2, 110, 1)), 4: ("global", (1, 890, 1), (1, 400, 1))},
       "ubs_rut": {4: ("global", (1, 8, 12), None)}, "ubs_per": {2: ("personal", (1, 60, 1), None), 4: ("global", (1, 28, 1), None)},
       "san_op": {1: ("personal", (1, 450, 12), (1, 150, 12)), 3: ("global", (1, 160, 1), None), 5: ("global", (1, 95, 4), None)}, "san_rut": {2: ("personal", (3, 60, 6), (1, 60, 3)), 4: ("global", (1, 420, 2), (1, 180, 1))}, "san_per": {1: ("personal", (3, 110, 2), None), 4: ("global", (1, 1350, 1), (1, 300, 1))}}
CLORO = (0.0021, 17.2)
N_UBS = (0, 34)
FC = (0.943, 0.847, 0.79, 0.60, 0.42, 0.735)
REPARTO = {"agua": (.05, .55, .12, .09, .15, .04), "ubs": (0, .60, .12, .11, .17, 0), "alc": (.04, .52, .12, .09, .16, .07), "ptar": (.10, .52, .13, .09, .12, .04), "int": (0, .32, .68, 0, 0, 0)}
MOROSIDAD, EXONERADOS, SUBSIDIO = 0.1, 6, None
RIESGOS = [("Operacional", "Congelamiento de tuberías superficiales en heladas", "media", "moderado", "Enterrar la tubería a 0.80 m y purgar de noche"), ("Contexto de cambio climático", "Menor caudal de los manantiales en estiaje", "media", "mayor", "Zanjas de infiltración en la cabecera"),
           ("Legal", "Oposición de dueños de terrenos al paso de la línea", "baja", "moderado", "Actas de paso inscritas antes de la obra"), ("Financiero", "Demora en la transferencia de recursos", "media", "mayor", "Convenio con cronograma de desembolsos")]
AMB_EJEC = (["Alteración del suelo por la apertura de zanjas", "Ruido y polvo por la maquinaria", "Residuos de demolición de la planta antigua"], "Reponer el terreno, regar los frentes y llevar los escombros a una escombrera autorizada")
AMB_FUNC = [("Generación de lodos en el tanque Imhoff", "Secado en lecho y disposición en zanja sanitaria", 1200), ("Malos olores cerca de la planta", "Cerco vivo de quinuales y limpieza de rejas", 650)]
ACTA = ["Acta de compromiso N° 031-2026-MDV", "En Vinchos, el 19 de octubre de 2026, la entidad y la junta directiva de la JASS acuerdan:",
        "1. La obra se ejecutará por ADMINISTRACIÓN INDIRECTA - POR CONTRATA, mediante licitación pública.", "2. El financiamiento será con RECURSOS POR OPERACIONES OFICIALES DE CRÉDITO.",
        "3. La operación y el mantenimiento de todos los sistemas estarán a cargo de la Junta Administradora de Servicios de Saneamiento (JASS) de Paccha Alta, con asistencia del Área Técnica Municipal.", "Firman los presentes en señal de conformidad."]
MODALIDAD, FINANCIA, OPERADOR = 1, 2, "Junta Administradora de Servicios de Saneamiento (JASS) de Paccha Alta"
INDICADORES = {9: "Los casos de enfermedades diarreicas agudas bajan de 41 a 20 por año al quinto año", 10: "El 100 % de los habitantes accede a agua continua y saneamiento adecuado al primer año", 11: "157 conexiones de agua operando las 24 horas",
               12: "34 UBS con arrastre hidráulico en uso en Ccollpa", 13: "123 viviendas e instituciones conectadas al alcantarillado", 14: "0.85 l/s de aguas residuales tratadas que cumplen los LMP", 15: "La JASS cobra al 90 % de los usuarios y aplica su plan operativo"}
ACCIONES = [("Renovación y ampliación del sistema de agua", "2 captaciones, 4 120 m de conducción y 1 reservorio de 25 m3"), ("Construcción de UBS con arrastre hidráulico", "34 unidades en Ccollpa"), ("Renovación y ampliación de colectores", "2 610 m de tubería y 123 conexiones"), ("Construcción de la planta de tratamiento", "1 planta de 0.85 l/s y 320 m de emisor"),
            ("Educación sanitaria y capacitación de la JASS", "2 planes durante los 9 meses de obra")]
CONCLUSION = "Se recomienda la alternativa 1 por su menor costo por beneficiario; el proyecto es rentable en agua potable y costo efectivo en saneamiento, por lo que se propone declararlo viable."
RESULTADOS = {"inversion": 3370226.76, "social": 2521461.09, "van": 449864.16, "tir": 0.144, "ice": 2790.2}  # calculados con la propia ficha
ALT2 = {"inversion": 3518903.27, "social": 2633755.4, "van": 449864.16, "tir": 0.144, "ice": 2981.64}
CONFLICTOS = {"POBL!H28": [126, 141], "OFER!H16": [12, 15], "INVE!J44": [148.5, 158.4]}
PROHIBIDOS = {"INVE!K91": ["Mensual"]}
DOCUMENTOS = [("01_Resumen_Ejecutivo_Paccha.docx", "Resumen ejecutivo de la ficha técnica – Paccha Alta y Ccollpa", [s_general, s_alternativas, s_brecha, s_indicadores, "Según la proyección del INEI, la población actual de Ccollpa es de 141 habitantes."]),
              ("02_Informe_Situacional_JASS.xlsx", "Informe situacional de la JASS y diagnóstico social", [s_poblacion, s_gestion, s_unidades, s_basico, s_alcantarillado]),
              ("03_Estudio_de_Fuentes_y_Riesgos.pdf", "Estudio de fuentes de agua, características físicas y riesgos", [s_fisico, s_peligros, s_vulnerabilidad]),
              ("04_Taller_Involucrados_y_Arboles.pptx", "Taller de involucrados", [s_involucrados, s_arbol]),
              ("05_Ingenieria_Demanda_Oferta_Metas.pdf", "Ingeniería del proyecto", [s_demanda, s_oferta, s_tecnica]),
              ("06_Presupuesto_Resumen.xlsx", "Presupuesto resumen", [s_presupuesto]), ("07_Cronograma_Trimestral.csv", "Cronograma físico y financiero", [s_cronograma]),
              ("08_OyM_y_Evaluacion_Social.docx", "Operación, mantenimiento y evaluación social", [s_oym, s_social]),
              ("09_Sostenibilidad_y_Marco_Logico.pdf", "Sostenibilidad, ambiente y marco lógico", [s_sostenibilidad, s_marco, "El reservorio existente tiene un volumen de almacenamiento de 15 m3 según la placa de la obra.", "El costo unitario directo del colector de PVC de 8 pulgadas es de S/ 158.40 por metro lineal."]),
              ("10_Acta_de_Compromiso_Escaneada.pdf", "Acta de compromiso", [s_acta])]
LEEME = """Qué prueba: los cuatro sistemas a la vez, centro poblado concentrado (alcantarillado y PTAR) y anexo disperso (UBS), servicios
existentes con JASS, contrata con utilidad e IGV, control concurrente, cronograma trimestral en CSV y dos alternativas.
Conflictos: población de Ccollpa (02: 126; 01: 141), volumen del reservorio actual (05: 12 m3; 09: 15 m3) y costo unitario del
colector (06: 148.50; 09: 158.40).
No deben entrar: los indicadores de la alternativa 1 en la columna de la 2."""
