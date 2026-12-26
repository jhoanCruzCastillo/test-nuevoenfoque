"""Caso 1: camal municipal de Ayaviri, Melgar (Puno). Costo – beneficio con tarifa vigente, trimestres, dos alternativas, un conflicto. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Camal municipal de Ayaviri (sierra)"
UF = ("Gobierno Local", "Municipalidad Provincial de Melgar", "Unidad Formuladora de la Subgerencia de Estudios y Proyectos", "Ing. Yesenia Turpo Calsina")
FUNCION = ("10 Agropecuaria", "024 Pecuario", "0048 Protección sanitaria animal", "Agricultura y Riego", "Camales municipales")
LUGAR = "distrito de Ayaviri"
NOMBRE = ("Mejoramiento", "del servicio de faenado de animales de abasto en el camal municipal de Ayaviri", "de la localidad de Ayaviri, distrito de Ayaviri, provincia de Melgar, departamento de Puno")
SERVICIO = "Servicio de faenado de animales de abasto en condiciones sanitarias"
INDICADORES = [("Porcentaje de camales municipales que operan sin autorización sanitaria", "Porcentaje", "Departamento de Puno", 2024, 92.3)]
CONTRIBUCION = (14600, "cabezas faenadas al año")
_D = ("Puno", "Melgar")
ESTUDIO = [(*_D, "Ayaviri", "Ayaviri"), (*_D, "Umachiri", "Umachiri"), (*_D, "Santa Rosa", "Santa Rosa"), (*_D, "Cupi", "Cupi")]
INFLUENCIA = ESTUDIO[:3]
CROQUIS = ("cuadro azul, el camal municipal; línea roja, la carretera Juliaca – Cusco; puntos verdes, las ferias ganaderas", "Elaboración propia sobre carta nacional 30-v del IGN")
SUELO = [("Urbano industrial", "1.2 ha", "Lote municipal destinado a camal, con relleno compactado", "Plan de desarrollo urbano 2021-2031"), ("Pastos naturales", "38 ha", "Terrenos de pastoreo que rodean el camal por el norte", "Zonificación ecológica y económica de Puno")]
CLIMA = ("3 907 m s. n. m.", "-6 a 17 °C", "49 %", "680 mm al año")
ACCESO = "Se llega al camal por la carretera asfaltada Juliaca – Cusco (PE-3S) hasta el kilómetro 1 262 y luego por 400 m de vía afirmada; desde la plaza de armas son 6 minutos en vehículo. La economía gira en torno a la ganadería de vacunos y ovinos, los quesos y la feria de los domingos."
SERVICIOS_Z = [("Agua potable", "Red pública de EMSAPA Melgar, 11 horas al día"), ("Alcantarillado", "Colector a 120 m del lote; las aguas del camal hoy van a una acequia"), ("Energía eléctrica", "Red trifásica de Electro Puno en el frente del lote"), ("Residuos sólidos", "Recojo municipal dos veces por semana")]
RECURSOS = [("Agregados", "Cantera Pirhuani, a 9 km, con arena y hormigón"), ("Mano de obra", "Albañiles y ayudantes de Ayaviri y Umachiri, a S/ 75 por jornal"), ("Cemento y acero", "Distribuidores de Juliaca, a 97 km")]
PELIGROS = {"Helada": ("Sí", "Heladas de -12 °C entre junio y agosto, todos los años, en toda la zona", "Sí", "SENAMHI prevé noches más frías en años secos"), "Lluvias intensas": ("Sí", "Precipitaciones de 42 mm en un día en febrero de 2023, que anegaron el patio", "Sí", "Aumento de 8 % de la intensidad al 2050"),
            "Sismos": ("Sí", "Sismos de intensidad IV en 2016, sin daños en el camal", "No", ""), "Inundaciones": ("No", "", "No", "")}
UP, UP_CODIGO = "Camal municipal de Ayaviri", "CAM-2108-01"
UBICACION = [(*_D, "Ayaviri", "Ayaviri", "-14.8712, -70.5931")]
PROCESOS = [("Recepción y reposo de animales", "Ingreso, pesaje, inspección ante mortem y descanso de 12 horas", "Un solo corral de tierra, sin techo ni bebederos"), ("Faenado", "Aturdimiento, sangrado, desollado, eviscerado e inspección post mortem", "Se faena en el piso, sin separar la zona sucia de la limpia"),
            ("Oreo y despacho", "Oreo de carcasas, sellado sanitario y entrega", "Las carcasas se entregan calientes, sin cadena de frío")]
ACTIVOS = [(0, 0, "Corral de reposo", "D.S. 015-2012-AG, artículo 23", False, "Piso de tierra con charcos y cerco de adobe caído", "Construir corrales techados con piso de concreto"),
           (1, 0, "Sala de matanza", "D.S. 015-2012-AG, artículo 26", False, "Paredes de adobe sin enchape, con filtraciones", "Demoler y construir una sala nueva por zonas"), (1, 0, "Desagüe de la sala", "Norma OS.090", False, "Canaleta abierta que descarga a la acequia", "Instalar red y planta de tratamiento"),
           (1, 1, "Tecle manual", "NTP 350.003", False, "Cadena oxidada, soporta 300 kg", "Reemplazar por un riel aéreo"), (1, 1, "Mesa de vísceras", "Norma sanitaria de SENASA", True, "Acero inoxidable en buen estado, comprada en 2022", "Ninguna, se reutiliza"),
           (2, 2, "Furgón de reparto de carne", "D.S. 034-2008-AG", True, "Furgón isotérmico de 2021 operativo", "Mantenimiento periódico")]
PLAN_OPERATIVO = "Resolución de Alcaldía 044-2026-MPM/A, del 28 de enero de 2026"
MANTENIDO = [("Tecle manual", 2, "agosto de 2025", "Cambio de cadena y gancho", 1850, "No", "Sí, un operario", "Repuestos solo en Arequipa", "Administración del camal"), ("Mesa de vísceras", 0, "diciembre de 2025", "Limpieza y desinfección", 320, "Sí", "Sí", "Ninguna restricción identificada", "Administración del camal"),
             ("Furgón de reparto de carne", 1, "octubre de 2025", "Cambio de aceite, filtros y frenos", 2480, "Sí", "No, se terceriza", "Taller autorizado en Juliaca", "Unidad de Maestranza")]
HISTORICA_ANIO = 2021
HISTORICA = [("Faenado de vacunos", "Cabeza", [4120, 4310, 4485, 4602, 4731]), ("Faenado de ovinos", "Cabeza", [7050, 7180, 7322, 7510, 7644])]
EXPOSICION = {"Helada": 1, "Lluvias intensas": 2, "Sismos": 0}
VULNERABILIDAD = [2, 3, 1, 1, 2, 2]
MAPA = ("rojo, zona de anegamiento; amarillo, zona de heladas", "Plan de prevención y reducción de riesgos de Melgar 2023")
EXPUESTOS = [("Sala de matanza", "-14.8713, -70.5930"), ("Corral de reposo", "-14.8711, -70.5934")]
AFECTADA = (31480, "consumidores y ganaderos de los distritos de Ayaviri, Umachiri y Santa Rosa", "Personas", "INEI, censo de 2017 proyectado a 2026")
CARACTERISTICAS = {0: ("Población de 0 a 14 años", 8216, "INEI, censo de 2017 proyectado"), 1: ("Población de 15 a 19 años", 2990, "INEI, censo de 2017 proyectado"), 2: ("Población de 20 a 59 años", 15872, "INEI, censo de 2017 proyectado"), 3: ("Población de 60 años a más", 4402, "INEI, censo de 2017 proyectado"),
                   4: ("Hombres", 15394, "INEI, censo de 2017 proyectado"), 5: ("Mujeres", 16086, "INEI, censo de 2017 proyectado"), 9: ("Número de hogares", 9540, "INEI, censo de 2017 proyectado"), 11: ("Población con acceso a saneamiento (%)", 64.8, "ENAPRES 2024"), 14: ("Población económicamente activa (%)", 52.6, "ENAHO 2024")}
AGENTES = [("Consumidores y ganaderos", "Beneficiario", "Carne contaminada y pérdida de peso de los animales", "Comprar y vender carne con sello sanitario", "Pago de la tasa de faenado"), ("Municipalidad Provincial de Melgar", "Cooperante", "Observaciones de SENASA al camal", "Obtener la autorización sanitaria", "Terreno, operación y mantenimiento"),
           ("SENASA Puno", "Cooperante", "Matanza informal en domicilios", "Reducir la hidatidosis y la fasciola", "Inspección veterinaria diaria"), ("Matarifes informales", "Oponente", "Perderían su actividad en patios de casas", "Seguir trabajando sin control", "Ninguna; se les ofrecerá empleo en la planta"),
           ("Vecinos del barrio Pueblo Libre", "Perjudicado", "Malos olores y aguas con sangre en la acequia", "Que se traten las aguas residuales", "Vigilancia ciudadana")]
PROBLEMA = ("La población de Ayaviri accede a carne faenada en inadecuadas condiciones sanitarias.", "Porcentaje de carcasas decomisadas", "Carcasas con decomiso total o parcial entre las carcasas inspeccionadas", "Porcentaje", 11.4)
CAUSAS = [("Inadecuada infraestructura para el faenado", "El acta 118-2025 de SENASA registra 21 incumplimientos de infraestructura.", ["Ambientes sin separación entre zona sucia y limpia", "Corrales insuficientes y sin techo", "Ausencia de tratamiento de aguas residuales"]),
          ("Limitado equipamiento para el faenado y el oreo", "El 100 % del faenado se hace en el piso con un tecle de 300 kg.", ["Inexistencia de riel aéreo y ganchos", "Falta de equipos de frío"]),
          ("Escasos conocimientos en buenas prácticas de faenado", "Ninguno de los nueve matarifes tiene certificado vigente.", ["Personal sin capacitación", "Ausencia de manuales de operación"])]
EFECTOS = [("Mayor incidencia de enfermedades transmitidas por la carne", "El hospital de Ayaviri atendió 74 casos de hidatidosis en 2025.", [("Incremento del gasto familiar en salud", "Cada tratamiento cuesta S/ 1 350 a la familia"), ("Mayor ausentismo laboral", "Se pierden 18 días de trabajo por caso atendido")]),
           ("Pérdidas económicas de los ganaderos", "Se decomisan 11 de cada 100 carcasas, según el registro del camal.", [("Menores ingresos de los productores", "La merma equivale a S/ 96 por cabeza de vacuno")])]
OBJETIVO = "La población de Ayaviri accede a carne faenada en adecuadas condiciones sanitarias."
MEDIOS = [("Adecuada infraestructura para el faenado", ["Construcción de la sala de faenamiento", "Construcción de corrales techados", "Construcción de la planta de tratamiento de aguas residuales"]), ("Suficiente equipamiento para el faenado y el oreo", ["Adquisición de riel aéreo", "Adquisición de equipos de frío"]),
          ("Suficientes conocimientos en buenas prácticas de faenado", ["Capacitación en buenas prácticas de faenado", "Elaboración del manual de operación"])]
FINES = [("Menor incidencia de enfermedades transmitidas por la carne", ["Disminución del gasto familiar en salud", "Menor ausentismo laboral"]), ("Reducción de las pérdidas de los ganaderos", ["Mayores ingresos de los productores"])]
ALTERNATIVAS = [("Construcción de una planta de faenado de categoría 2 con estructura metálica y panel termoaislante, riel aéreo, cámara frigorífica y programa de capacitación.", ["Sala con estructura metálica y panel termoaislante"], ["Adquisición de riel aéreo", "Adquisición de equipos de frío"], ["Capacitación en buenas prácticas de faenado", "Elaboración del manual de operación"]),
                ("Construcción de una planta de faenado de categoría 2 de concreto armado y albañilería enchapada, con el mismo equipamiento y capacitación.", ["Sala de concreto armado y albañilería enchapada"], ["Adquisición de riel aéreo", "Adquisición de equipos de frío"], ["Capacitación en buenas prácticas de faenado", "Elaboración del manual de operación"])]
HORIZONTE = [(18, 20, 10, 10, 10), (21, 30, 10, 10, 10)]
CARACTERIZACION = "Es el servicio municipal de matanza de vacunos y ovinos con inspección veterinaria antes y después del faenado, oreo de carcasas en frío y entrega con sello sanitario. Se mide en cabezas faenadas al año."
POBLACION = [[31480, 31795, 32113, 32434, 32758, 33086, 33417, 33751, 34089, 34430], [31480, 31795, 32113, 32434, 32758, 33086, 33417, 33751, 34089, 34430], [28332, 28616, 28902, 29191, 29482, 29777, 30075, 30376, 30680, 30987], [24082, 24324, 24567, 24812, 25060, 25310, 25564, 25820, 26078, 26339], None]
VARIABLES = [("Faenado de vacunos", .012, "0.21 cabezas por habitante al año"), ("Faenado de ovinos", .015, "0.33 cabezas por habitante al año")]
DEMANDA = [("Faenado de vacunos", "Matanza, inspección y oreo de vacunos", "Cabeza", [5057, 5118, 5179, 5241, 5304, 5368, 5432, 5498, 5564, 5631]), ("Faenado de ovinos", "Matanza, inspección y oreo de ovinos", "Cabeza", [7947, 8066, 8187, 8310, 8435, 8561, 8690, 8820, 8952, 9087])]
OPTIMIZADA = [("Faenado de vacunos", "Cabeza", [("Sala de matanza", 4800, ["Ordenar el turno de madrugada"], 5000), ("Tecle manual", 4300, ["Cambio de cadena", "Segundo operario por turno"], 4700)]), ("Faenado de ovinos", "Cabeza", [("Corral de reposo", 7700, ["Dividir el corral por especie"], 7900)])]
OFERTA = [(a, b, u, [0] * 10) for a, b, u, _ in DEMANDA]
SUPUESTOS = ("La demanda resulta de multiplicar la población demandante efectiva por el consumo per cápita de carne y dividirlo entre el peso de la carcasa: 148 kg por vacuno y 13 kg por ovino. Fuente: encuesta a 96 hogares, abril de 2026, y MIDAGRI.",
             "La oferta sin proyecto en condiciones sanitarias es cero, porque SENASA no autoriza el faenado en el piso aunque se optimice la operación. Fuente: acta 118-2025 de SENASA.")
OFERTA_TAMBIEN = [{"~": "SENASA no autoriza el faenado en el piso"}]
TAMANIO = ("El tamaño lo define la demanda del año 10: 14 718 cabezas al año, equivalentes a 50 al día en 295 días de operación. Se comparó una planta de categoría 2 con una de categoría 3 y se eligió la primera porque atiende la demanda sin capacidad ociosa.", [("Planta de categoría 2", "Cabezas al día", 60, "Cubre la demanda del año 10 con 17 % de holgura"), ("Planta de categoría 3", "Cabezas al día", 120, "Duplica la demanda y deja equipos ociosos")])
LOCALIZACION = ("Se eligió el terreno del camal actual porque está saneado, a 400 m de la carretera y a favor del viento respecto de la ciudad; el lote de Pueblo Libre está a 80 m de viviendas y la norma pide 1 000 m.", [("Terreno del camal actual", "-14.8712, -70.5931", "Propiedad municipal inscrita y servicios al frente"), ("Lote de Pueblo Libre", "-14.8790, -70.5868", "Está a 80 m de viviendas")])
TECNOLOGIA = [("Recepción y reposo de animales", 0, "Corrales techados", [("Cobertura metálica y piso de concreto estriado", [0, 6], "El piso estriado evita caídas y se lava a presión")]),
              ("Faenado", 0, "Sala de faenamiento", [("Estructura metálica con panel termoaislante", [0, 6], "Se monta en cuatro meses y abriga contra las heladas"), ("Concreto armado con enchape", [6], "Más lento de construir y más frío")]),
              ("Faenado", 1, "Riel aéreo", [("Riel birriel galvanizado con winche eléctrico", [0, 1, 5], "Evita el contacto con el piso y tiene repuestos en el país")]),
              ("Oreo y despacho", 1, "Cámara frigorífica", [("Compresor semihermético con refrigerante R-290", [1, 4, 5], "Refrigerante natural de bajo impacto y consumo menor")]),
              ("Oreo y despacho", 2, "Capacidades del personal", [("Curso presencial con práctica en planta", [3], "Los matarifes aprenden en su propio puesto")])]
REDUCCION = "Se elevará el nivel del piso 60 cm sobre la rasante y se construirá una canaleta perimétrica para evitar el anegamiento; la cobertura tendrá aislante térmico de 100 mm contra heladas y la estructura cumplirá la norma E.030."
TECNICAS = [[("Planta de categoría 2, 60 cabezas al día", "Terreno del camal actual", "Estructura metálica con panel termoaislante", "Técnicamente factible", "Planta de 620 m2 con zonas sucia, intermedia y limpia", "Plano de arquitectura A-01 y estudio de suelos")], [("Planta de categoría 2, 60 cabezas al día", "Terreno del camal actual", "Concreto armado con enchape", "Técnicamente factible con mayor plazo", "Planta de 640 m2 en dos bloques", "Plano de arquitectura A-02")]]
COMPONENTES = [("Infraestructura para el faenado", [
    ("Construcción de la sala de faenamiento", "Sala de faenamiento", "Infraestructura", "Ambiente", 1, "m2", 620, 2480), ("Construcción de corrales techados", "Corrales de reposo", "Infraestructura", "Corral", 6, "m2", 480, 365),
    ("Construcción del ambiente de cámara frigorífica", "Cámara frigorífica", "Infraestructura", "Ambiente", 1, "m2", 140, 1950), ("Construcción del cerco perimétrico", "Cerco perimétrico", "Infraestructura", "Cerco", 1, "m", 320, 298), ("Construcción de la planta de tratamiento de aguas residuales", "Planta de tratamiento", "Infraestructura", "Sistema", 1, None, None, 612000)]),
    ("Equipamiento para el faenado y el oreo", [("Adquisición de riel aéreo", "Riel aéreo", "Equipamiento", "Sistema", 1, None, None, 486500), ("Adquisición de equipos de frío", "Equipos de frío", "Equipamiento", "Equipo", 2, None, None, 148900), ("Adquisición de digestor de decomisos", "Digestor", "Equipamiento", "Equipo", 1, None, None, 96400), ("Adquisición de grupo electrógeno", "Grupo electrógeno", "Equipamiento", "Equipo", 1, None, None, 84300)]),
    ("Capacidades para el faenado", [("Capacitación en buenas prácticas de faenado", "Capacidades", "Intangible", "Curso", 4, None, None, 9800), ("Elaboración del manual de operación", "Instrumentos de gestión", "Intangible", "Documento", 1, None, None, 18500)])]
MEDIDAS = [("Instalación de pararrayos", "Pararrayos", "Equipamiento", "Equipo", 1, None, None, 14800), ("Instalación de biofiltros para olores", "Biofiltros", "Equipamiento", "Equipo", 2, None, None, 21600)]
SIN_UNITARIO = ()
OTROS = [168000, 214000, 226000, 52000, 0]
REINVERSION = [("Ganchos y carros del riel", "Juego", 1, {5: 38600}), ("Compresor de la cámara", "Equipo", 2, {8: 71200})]
OPERA = (1, 2029)
OYM = ([64800, 8200, 5600, None, 4650], [148200, 26400, 31800, 9600, 42300])
CRONOGRAMA, ORDEN = ("Trimestres", 6, (4, 2027)), None
_z = lambda *q: [dict(q).get(i, 0) for i in range(1, 7)]  # noqa: E731
PESOS = {"Construcción de la sala de faenamiento": _z((3, 40), (4, 45), (5, 15)), "Construcción de corrales techados": _z((3, 1), (4, 1)), "Construcción del ambiente de cámara frigorífica": _z((4, 50), (5, 50)), "Construcción del cerco perimétrico": _z((3, 1)),
         "Construcción de la planta de tratamiento de aguas residuales": _z((4, 60), (5, 40)), "Adquisición de riel aéreo": _z((5, 1)), "Adquisición de equipos de frío": _z((5, 1)), "Adquisición de digestor de decomisos": _z((5, 1)), "Adquisición de grupo electrógeno": _z((5, 1)),
         "Capacitación en buenas prácticas de faenado": _z((5, 50), (6, 50)), "Elaboración del manual de operación": _z((5, 1)), "Instalación de pararrayos": _z((4, 1)), "Instalación de biofiltros para olores": _z((5, 1)),
         "Gestión del proyecto": _z(*((i, 1) for i in range(1, 7))), "Expediente técnico": _z((1, 40), (2, 60)), "Supervisión": _z((3, 1), (4, 1), (5, 1)), "Liquidación": _z((6, 1))}
CONCURRENTE, APORTE = 0, None
BENEFICIOS = [("Salud pública", "Directo", "Ahorro en tratamientos de hidatidosis y fasciola", "Casos evitados por el costo de cada tratamiento", "Hospital de Ayaviri, 2025"), ("Producción ganadera", "Directo", "Carcasas que ya no se decomisan", "Cabezas por porcentaje de decomiso evitado por precio de la carcasa", "Registro del camal 2021-2025"),
              ("Ambiente", "Externalidad positiva", "Acequia sin descargas de sangre ni vísceras", "Costo evitado de limpieza de la acequia", "Subgerencia de Medio Ambiente")]
MONTOS = [[812000, 824000, 836000, 849000, 861000, 874000, 887000, 901000, 914000, 928000], None, 36000, None]
COMPOSICION = [[42, 18, 10, 9, 17, 4], [22, 68, 6, 4, 0, 0], [30, 0, 70, 0, 0, 0], [35, 45, 8, 6, 6, 0]]
COMPOSICION_OM = [[40, 35, 25], [70, 30, 0, 0, 0, 0], [80, 0, 10, 0, 0, 10], [100, 0, 0, 0, 0, 0], [45, 25, 10, 12, 8, 0]]
FACTORES = [.915, .79, .60, .42, .735]
ALT_COSTO, ALT_BENEFICIO, EXT_NEG, CAPACIDAD, BENEFICIARIOS = (1, 1.14), (1, 1), 0, 0, 0
SENSIBILIDAD = "Las variables que más afectan la rentabilidad son el costo de la estructura metálica, atado al precio internacional del acero, y el número de cabezas que ingresan al camal. Se probó una variación de ±75 % porque la matanza informal puede absorber parte de la demanda. El proyecto deja de ser rentable si los beneficiarios bajan 50 %."
TARIFA = ("vigente", [("Faenado de vacunos", 32), ("Faenado de ovinos", 6.5)], [213480, 216205, 218944, 221727, 224556, 227423, 230309, 233266, 236236, 239258], "Con las tasas vigentes del TUPA los ingresos cubren entre 71 % y 80 % del costo de operación y mantenimiento; la diferencia la asume la municipalidad con recursos directamente recaudados de la feria ganadera.")
PRIVADA = None
SOSTIENE = [("Subgerencia de Desarrollo Económico, con un médico veterinario y seis operarios de planta", "ROF municipal, artículo 92"), ("La municipalidad cubrirá cada año la diferencia con los ingresos de la feria", "Acuerdo de Concejo 031-2026"),
            ("Convenio con SENASA para la inspección veterinaria diaria", "Convenio 012-2026-SENASA"), ("El administrador del camal tiene ocho años en el cargo y maneja un registro de matanza", "Informe 077-2026-SGDE")]
RIESGOS = [("Operacional", "Corte prolongado de energía eléctrica en la cámara", "Media", "Moderado", "Grupo electrógeno con arranque automático"), ("Mercado", "Persistencia de la matanza informal en domicilios", "Alta", "Mayor", "Fiscalización conjunta con SENASA y la policía"),
           ("Ambiental", "Sobrecarga de la planta de tratamiento en días de feria", "Baja", "Mayor", "Tanque de homogeneización de 40 m3")]
DURACION = (1, 6)
_GI, _LOG = "Gerencia de Infraestructura", "Subgerencia de Logística"
PLAN = {"ET": ([(F(2027, 4, 1), F(2027, 4, 6), _LOG), (F(2027, 4, 13), F(2027, 4, 13), _LOG), (F(2027, 4, 21), F(2027, 4, 21), "Comité de selección"), (F(2027, 4, 30), F(2027, 4, 30), _GI)], (F(2027, 5, 3), F(2027, 9, 24), "Consultor contratado")),
        "SUP": (None, (F(2027, 10, 1), F(2028, 6, 30), "Supervisor externo")), "EJE": ([(F(2027, 9, 6), F(2027, 9, 10), _LOG), (F(2027, 9, 15), F(2027, 9, 15), _LOG), (F(2027, 9, 22), F(2027, 9, 22), "Comité de selección"), (F(2027, 9, 30), F(2027, 9, 30), _GI)], None),
        "ACC": [("Corrales, cerco y sala de faenamiento", F(2027, 10, 1), F(2028, 5, 15), "Contratista de la obra"), ("Planta de tratamiento de aguas residuales", F(2028, 1, 10), F(2028, 5, 31), "Contratista de la obra"), ("Equipamiento de la planta", F(2028, 4, 17), F(2028, 6, 23), _LOG), ("Capacitación y manual de operación", F(2028, 6, 1), F(2028, 8, 11), "Subgerencia de Desarrollo Económico")],
        "CIERRE": [(F(2028, 7, 3), F(2028, 7, 21), "Comité de recepción"), (F(2028, 7, 24), F(2028, 9, 15), "Subgerencia de Liquidaciones"), (F(2028, 9, 18), F(2028, 9, 29), "Gerencia Municipal")]}
MODALIDAD, FUENTES = 1, [1, 4]
OPERADOR = "la Subgerencia de Desarrollo Económico de la Municipalidad Provincial de Melgar"
CONDICIONES = ({0: "Inscrito en la partida registral 11047725", 1: "Factibilidad 033-2026 de EMSAPA y Electro Puno", 3: "En trámite la licencia de edificación"}, {3: "Autorización sanitaria de SENASA, se gestiona al terminar la obra"})
IMPACTOS = [[("Polvo y ruido por la demolición", "Riego dos veces al día y horario diurno", 9400), ("Escombros de adobe y concreto", "Traslado al botadero autorizado de Tinajani", 22300)], [("Aguas con sangre y grasa", "Tratamiento con trampa de grasa y reactor biológico", 18600), ("Malos olores", "Biofiltros y retiro diario de vísceras", None)]]
MARCO = [("fin", "Menor incidencia de enfermedades transmitidas por la carne", "Casos de hidatidosis bajan de 74 a 30 al 2034", "Registro HIS del hospital de Ayaviri", "La población prefiere carne con sello sanitario"), ("propósito", "Acceso a carne faenada en condiciones sanitarias", "Decomiso baja de 11.4 % a 4 % al tercer año", "Registro de inspección de SENASA", "SENASA mantiene la inspección diaria"),
         ("componente", "Infraestructura para el faenado", "Planta de 620 m2 construida y recibida", "Acta de recepción de obra", "El contratista cumple el plazo"), ("componente", "Equipamiento para el faenado y el oreo", "Un riel aéreo y dos equipos de frío operativos", "Actas de conformidad de bienes", "Los proveedores entregan a tiempo"), ("componente", "Capacidades para el faenado", "Nueve matarifes certificados", "Certificados emitidos por SENASA", "Los matarifes asisten a los cursos"),
         ("acción", "Construcción de la sala de faenamiento", "S/ 1 537 600 ejecutados en tres trimestres", "Valorizaciones de obra", "No hay lluvias extraordinarias"), ("acción", "Adquisición de riel aéreo", "S/ 486 500 pagados al proveedor", "Orden de compra y comprobante", "El tipo de cambio se mantiene estable")]
CONCLUSIONES = ["El proyecto es VIABLE: contribuye al cierre de la brecha de camales sin autorización, su valor actual neto social es positivo y la municipalidad garantiza la operación.", "Se recomienda iniciar el trámite de la autorización sanitaria durante la ejecución de la obra."]
CLAVE_CONC = "valor actual neto social es positivo"
CONFLICTOS = {f"COST!G{B.FECHA_OP}": [cont("enero de 2029"), cont("noviembre de 2028")]}
CORRIGE, PROHIBIDOS = {}, {f"PROB!N{B.A501}": [92.3]}
DOCUMENTOS = [("01_Memoria_Descriptiva.docx", "Memoria descriptiva del proyecto", [s_general, s_nombre, s_brecha_ind, s_localidades, s_croquis, s_zona, s_peligros]), ("02_Diagnostico_del_Camal.pdf", "Diagnóstico de la unidad productora", [s_up, s_procesos, s_activos, s_mantenimiento, s_historica, s_exposicion]),
              ("03_Involucrados_Problema_y_Objetivos.docx", "Involucrados, problema y objetivos", [s_poblacion, s_involucrados, s_problema, s_causas, s_objetivos, s_alternativas, s_horizonte]), ("04_Oferta_y_Demanda.xlsx", "Oferta y demanda", [s_servicio, s_demanda, s_optimizada, s_oferta, s_balance]),
              ("05_Analisis_Tecnico.pdf", "Análisis técnico de las alternativas", [s_tecnico, s_tecnologia, s_riesgo_desastre, s_resumen_tecnico]), ("06_Costos_y_Cronogramas.xlsx", "Costos y cronogramas", [s_costos, s_reinversion, s_oym, s_financiero, s_fisico]),
              ("07_Evaluacion_Social.xlsx", "Evaluación social", [s_beneficios, s_precios_sociales, s_flujos, s_indicadores, s_sensibilidad]), ("08_Sostenibilidad_y_Gestion.pdf", "Sostenibilidad y gestión del proyecto", [s_concurrente, s_aporte, s_tarifas, s_sostenible, s_riesgos, s_plan, s_gestion, s_condiciones, s_ambiente]),
              ("09_Marco_Logico_y_Conclusiones.docx", "Marco lógico y conclusiones", ["Puesta en marcha: el camal inicia sus operaciones en noviembre de 2028, apenas se transfiera la obra.", s_marco, s_conclusion])]
LEEME = """Qué prueba: ficha completa con unidad productora existente, evaluación costo – beneficio con flujos y sensibilidad, tarifa vigente (11.01), acciones en trimestres.
Conflicto: inicio de operaciones (06: enero de 2029; 09: noviembre de 2028).
Sin dato: población demandante objetivo, línea de base, costos «Otros» sin proyecto, procesos de selección de la supervisión, costo de una medida ambiental."""
