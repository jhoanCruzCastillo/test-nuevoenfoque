"""Caso 2: mercado de abastos en Santa Ana, La Convención (Cusco). Costo – beneficio, bimestres, tres alternativas, aporte de los beneficiarios, un conflicto. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Mercado de abastos San Isidro – Quillabamba (sierra y ceja de selva)"
UF = ("Gobierno Local", "Municipalidad Provincial de La Convención", "Unidad Formuladora de la Gerencia de Desarrollo Económico", "Econ. Wilfredo Ccori Huallpa")
FUNCION = ("08 Comercio", "021 Comercio", "0043 Promoción del comercio interno", "Producción", "Mercado de abastos")
LUGAR = "distrito de Santa Ana"
OFERTA_TAMBIEN = [{"~": "ningún puesto cumple"}]  # la misma razón, con el orden de la frase cambiado
NOMBRE = ("Mejoramiento", "del servicio de accesibilidad a la adquisición de productos de primera necesidad en el mercado de abastos San Isidro", "de la ciudad de Quillabamba, distrito de Santa Ana, provincia de La Convención, departamento de Cusco")
SERVICIO = "Servicio de accesibilidad a la adquisición de productos de primera necesidad"
INDICADORES = [("Porcentaje de mercados de abastos que operan en condiciones inadecuadas", "Porcentaje", "Provincia de La Convención", 2024, 88.9)]
CONTRIBUCION = (96, "puestos de venta")
_D = ("Cusco", "La Convención")
ESTUDIO = [(*_D, "Santa Ana", "Quillabamba"), (*_D, "Santa Ana", "Pavayoc"), (*_D, "Maranura", "Maranura"), (*_D, "Echarati", "Echarati"), (*_D, "Huayopata", "Huyro")]
INFLUENCIA = ESTUDIO
CROQUIS = ("rombo verde, el mercado San Isidro; círculos azules, los barrios que compran en él", "Elaboración propia sobre imagen satelital de 2025")
UP, UP_CODIGO = "Mercado de abastos San Isidro", "MA-0809-017"
UBICACION = [(*_D, "Santa Ana", "Quillabamba", "-12.8661, -72.6934")]
DIAGNOSTICO = ["El mercado funciona desde 1984 en un terreno municipal de 2 180 m2. Atiende con 96 puestos de madera y calamina, 31 de ellos en los pasillos de evacuación. El 45 % de la cobertura gotea y las instalaciones eléctricas no tienen tableros con diferencial.",
               "No hay cámara de frío: los comerciantes de carnes pierden el 9 % del producto. La junta de comerciantes limpia dos veces por semana. El mercado está expuesto a lluvias intensas de diciembre a marzo."]
CLAVE_DIAG = "96 puestos de madera"
PROBLEMA = ("Comerciantes y consumidores de Quillabamba acceden a un inadecuado servicio de comercialización de productos de primera necesidad.", "Porcentaje de puestos en condiciones inadecuadas", "Puestos que no cumplen la norma sanitaria entre el total de puestos", "Porcentaje", 100)
CAUSAS = [("Inadecuadas condiciones físicas para la comercialización", "Los 96 puestos son de madera y 31 invaden pasillos, según el acta de fiscalización 212-2025.", ["Puestos deteriorados y sin zonificación por giros", "Cobertura e instalaciones eléctricas en mal estado"]),
          ("Deficiente conservación de los productos perecibles", "Se pierde el 9 % de las carnes por falta de frío (encuesta a 22 comerciantes, enero de 2026).", ["Inexistencia de cámara de frío", "Falta de balanzas y equipos de limpieza"]),
          ("Débil gestión del mercado", "El mercado no tiene reglamento interno ni registro de ingresos.", ["Limitadas capacidades de los conductores de puestos en manipulación de alimentos", "Ausencia de instrumentos de gestión"])]
EFECTOS = [("Pérdidas económicas de los comerciantes", "Cada puesto de carnes pierde S/ 210 al mes por descomposición.", ["Disminución de los ingresos familiares"]), ("Riesgo para la salud de los consumidores", "El centro de salud reportó 63 casos de enfermedades transmitidas por alimentos en 2025.", ["Mayor gasto de las familias en salud", "Preferencia por la compra ambulatoria"])]
OBJETIVO = "Comerciantes y consumidores de Quillabamba acceden a un adecuado servicio de comercialización de productos de primera necesidad."
MEDIOS = [("Adecuadas condiciones físicas para la comercialización", ["Construcción del módulo de puestos", "Construcción de la cobertura metálica", "Instalación de redes eléctricas y sanitarias"]), ("Eficiente conservación de los productos perecibles", ["Adquisición de cámara de frío", "Adquisición de balanzas y equipos de limpieza"]),
          ("Fortalecida gestión del mercado", ["Capacitación en manipulación de alimentos", "Elaboración del reglamento interno"])]
FINES = [("Mayores ingresos de los comerciantes", ["Aumento de los ingresos familiares"]), ("Menor riesgo para la salud de los consumidores", ["Menor gasto de las familias en salud"])]
ALTERNATIVAS = ["Construcción de un módulo de un piso con estructura metálica y tabiquería de bloques, cámara de frío de 18 m3 y programa de capacitación.", "Construcción de un módulo de dos pisos de concreto armado, con la misma cámara de frío y capacitación.",
                "Reubicación del mercado en el terreno municipal de Pavayoc, con módulos prefabricados."]
HORIZONTE, HORIZONTE_EN_MESES = [(15, 10), (18, 10), (15, 10)], True
CARACTERIZACION = "Es el servicio que presta la municipalidad al brindar puestos ordenados por giros, con agua, desagüe, electricidad y frío, para que los comerciantes vendan alimentos de primera necesidad en condiciones sanitarias. Se mide en puestos de venta."
DEMANDA = [("Venta de alimentos frescos", "Carnes, frutas y verduras", "Puestos", [64, 64, 65, 65, 66, 66, 67, 67, 68, 68]), ("Venta de abarrotes", "Abarrotes y productos envasados", "Puestos", [22, 22, 22, 23, 23, 23, 23, 24, 24, 24]), ("Venta de comidas", "Jugos y comidas preparadas", "Puestos", [10, 10, 10, 10, 11, 11, 11, 11, 11, 12])]
OFERTA = [(a, b, u, [0] * 10) for a, b, u, _ in DEMANDA]
SUPUESTOS = ("El número de puestos demandados crece con la población urbana, 0.7 % al año. Se consideran 74 hogares por puesto, ratio del censo nacional de mercados. Fuentes: INEI y padrón de comerciantes 2026.",
             "La oferta optimizada es cero, porque ningún puesto cumple la norma sanitaria y no se puede lograr con mejoras de gestión. Fuente: acta de fiscalización 212-2025.")
TECNICO = ("Se requieren 96 puestos: 64 de alimentos frescos, 22 de abarrotes y 10 de comidas, más la cámara de frío, el patio de descarga y los servicios higiénicos. El periodo óptimo de diseño es de diez años.",
           "Se eligió el terreno actual porque es municipal, está a dos cuadras del terminal terrestre y ya concentra a los compradores; el de Pavayoc queda a 4 km y tiene pendiente de 22 %.",
           "La estructura metálica con bloques de concreto permite construir por sectores sin cerrar el mercado y resiste mejor la humedad que la madera. El frío usa refrigerante R-290, de bajo impacto. Cumple la norma A.070 y la NTS 164.")
COMPONENTES = [("Infraestructura para la comercialización", [
    ("Construcción del módulo de puestos", "Puestos de venta", "Infraestructura", "Puesto", 96, "m2", 864, 1385.5), ("Construcción de la cobertura metálica", "Cobertura", "Infraestructura", "Cobertura", 1, "m2", 1420, 268),
    ("Construcción de servicios higiénicos", "Servicios higiénicos", "Infraestructura", "Batería", 2, "m2", 54, 2310), ("Instalación de redes eléctricas", "Redes eléctricas", "Infraestructura", "Sistema", 1, None, None, 128400), ("Instalación de redes sanitarias", "Redes sanitarias", "Infraestructura", "Sistema", 1, None, None, 96750)]),
    ("Equipamiento para la conservación", [("Adquisición de cámara de frío", "Cámara de frío", "Equipamiento", "Equipo", 1, None, None, 87600), ("Adquisición de balanzas electrónicas", "Balanzas", "Equipamiento", "Equipo", 96, None, None, 385), ("Adquisición de equipos de limpieza", "Equipos de limpieza", "Equipamiento", "Equipo", 4, None, None, 5240)]),
    ("Gestión del mercado", [("Capacitación en manipulación de alimentos", "Capacidades", "Intangible", "Curso", 6, None, None, 4850), ("Elaboración del reglamento interno", "Instrumentos de gestión", "Intangible", "Documento", 1, None, None, 9500)])]
MEDIDAS = [("Construcción de canaletas de drenaje pluvial", "Drenaje", "Infraestructura", "Canaleta", 4, "m", 212, 148), ("Instalación de trampas de grasa", "Redes sanitarias", "Infraestructura", "Trampa", 3, None, None, 3900)]
SIN_UNITARIO = ()
OTROS = [64800, 92500, 118600, 31200, 0]
REINVERSION = [("Reposición de equipos", [("Balanzas", "Equipamiento", {6: 36960}), ("Equipos de limpieza", "Equipamiento", {5: 20960, 9: 20960})]), ("Reposición de la cámara de frío", [("Compresor", "Equipamiento", {7: 24500})])]
OPERA = (9, 2028)
OYM = ([31200] * 10, [6800] * 10, [98400, 98400, 100900, 100900, 103400, 103400, 106000, 106000, 108700, 108700], [27300, 27300, 27300, 34800, 27300, 27300, 34800, 27300, 27300, 34800])
CRONOGRAMA, ORDEN = ("Bimestres", 8, (5, 2027)), [5, 6, 7, 0, 1, 2, 3, 4, 10, 11, 8, 9]
_z = lambda *q: [dict(q).get(i, 0) for i in range(1, 9)]  # noqa: E731
PESOS = {"Construcción del módulo de puestos": _z((3, 20), (4, 35), (5, 30), (6, 15)), "Construcción de la cobertura metálica": _z((4, 40), (5, 60)), "Construcción de servicios higiénicos": _z((5, 50), (6, 50)), "Instalación de redes eléctricas": _z((5, 1), (6, 1)),
         "Instalación de redes sanitarias": _z((3, 30), (4, 70)), "Adquisición de cámara de frío": _z((7, 1)), "Adquisición de balanzas electrónicas": _z((7, 1)), "Adquisición de equipos de limpieza": _z((7, 1)), "Capacitación en manipulación de alimentos": _z((6, 50), (7, 50)),
         "Elaboración del reglamento interno": _z((6, 1)), "Construcción de canaletas de drenaje pluvial": _z((3, 1)), "Instalación de trampas de grasa": _z((4, 1)),
         "Gestión del proyecto": _z(*((i, 1) for i in range(1, 9))), "Expediente técnico": _z((1, 45), (2, 55)), "Supervisión": _z(*((i, 1) for i in range(3, 8))), "Liquidación": _z((8, 1))}
APORTE, APORTE_EN = 86400, "efectivo, a razón de S/ 900 por puesto"
MODALIDAD, FUENTES = 0, [1, 4]
REQUISITOS = "Se cuenta con el título de propiedad inscrito en la partida 02013364, la factibilidad de servicios de EMAQ y el certificado de compatibilidad de uso para comercio zonal. Queda pendiente la certificación ambiental (declaración jurada), que se obtendrá con el expediente técnico."
ALT_COSTO, BENEFICIO, CAPACIDAD, BENEFICIARIOS = (1, 1.31, 1.17), 594000, 0, 0
SOSTIENE = [("Subgerencia de Comercialización, con un administrador de mercado a tiempo completo", "ROF municipal, artículo 87"), ("Los ingresos por alquiler de puestos (S/ 5.50 diarios) cubren el 100 % del costo", "Estudio de tarifas de marzo de 2026"),
            ("Contrato de concesión de puestos y convenio de aporte con la junta de comerciantes", "Convenio 004-2026-MPLC"), ("El administrador tendrá apoyo de la junta para la limpieza diaria", "Reglamento interno propuesto")]
RIESGOS = [("Mercado", "Apertura de un supermercado cerca del terminal", "Media", "Mayor", "Diferenciar la oferta con productos frescos locales"), ("Operacional", "Falla de la cámara de frío", "Baja", "Moderado", "Contrato de mantenimiento preventivo semestral"),
           ("Contexto de cambio climático", "Lluvias más intensas que las de diseño", "Media", "Moderado", "Canaletas sobredimensionadas y limpieza antes de diciembre"), ("Legal", "Reclamos por la reasignación de puestos", "Media", "Bajo", "Sorteo público con notario"), ("Financiero", "Morosidad en el alquiler de puestos", "Alta", "Bajo", "Cobro diario con recibo electrónico")]
DURACION = (1, 4)
_GI, _LOG = "Gerencia de Infraestructura Pública", "Unidad de Abastecimiento"
PLAN = {"ET": ([(F(2027, 5, 3), F(2027, 5, 7), _LOG), (F(2027, 5, 12), F(2027, 5, 12), _LOG), (F(2027, 5, 19), F(2027, 5, 19), "Comité de selección"), (F(2027, 5, 28), F(2027, 5, 28), _GI)], (F(2027, 6, 1), F(2027, 8, 27), "Consultor externo contratado")),
        "SUP": (None, (F(2027, 9, 1), F(2028, 6, 30), "Oficina de Supervisión y Liquidación")), "EJE": (None, None),
        "ACC": [("Drenaje, módulo de puestos y cobertura", F(2027, 9, 1), F(2028, 4, 28), _GI), ("Redes eléctricas y sanitarias", F(2027, 10, 4), F(2028, 4, 28), _GI), ("Equipamiento del mercado", F(2028, 5, 2), F(2028, 6, 30), _LOG), ("Capacitación y reglamento interno", F(2028, 3, 1), F(2028, 6, 16), "Gerencia de Desarrollo Económico")],
        "CIERRE": [(F(2028, 7, 3), F(2028, 7, 14), "Comité de recepción"), (F(2028, 7, 17), F(2028, 8, 18), "Oficina de Supervisión y Liquidación"), (F(2028, 8, 21), F(2028, 8, 31), "Gerencia Municipal")]}
IMPACTOS = [[("Polvo y ruido", "Mallas de protección y horario diurno", 6200), ("Residuos de demolición", "Eliminación en botadero municipal autorizado", 14800)], [("Residuos orgánicos", "Compostera y recojo diario", 7200), ("Aguas con grasa", "Limpieza mensual de las trampas de grasa", 2400)]]
CONCLUSIONES = ["El proyecto es VIABLE: la alternativa 1 tiene el mayor valor actual neto social y no obliga a cerrar el mercado.", "Se recomienda asegurar el depósito del aporte de los comerciantes antes de la convocatoria."]
CLAVE_CONC = "mayor valor actual neto social"
CONFLICTOS = {f"COST!F{B.INI_E}": [cont("mayo de 2027"), cont("julio de 2027")]}
CORRIGE, PROHIBIDOS = {}, {}
DOCUMENTOS = [("01_Perfil_Parte_I.docx", "Perfil del proyecto, parte I", [s_general, s_nombre, s_brecha_ind, s_localidades, s_croquis, s_up, s_diagnostico]), ("02_Perfil_Parte_II.docx", "Perfil del proyecto, parte II", [s_problema, s_causas, s_objetivos, s_alternativas, s_horizonte]),
              ("03_Estudio_de_Mercado.pdf", "Estudio de mercado", [s_servicio, s_demanda, s_oferta, s_balance, s_tecnico]), ("04_Costos_y_Cronogramas.xlsx", "Costos y cronogramas", [s_costos, s_reinversion, s_oym, s_financiero, s_fisico]),
              ("05_Evaluacion_Social.pdf", "Evaluación social", [s_social, s_aporte, s_sostenible, s_riesgos]), ("06_Plan_de_Implementacion.xlsx", "Plan de implementación", [s_plan]), ("07_Gestion_y_Ambiente.pdf", "Gestión e impacto ambiental", [s_gestion, s_ambiente]),
              ("08_Conclusiones.docx", "Conclusiones", ["Programación: la ejecución se inicia en julio de 2027, después del feriado largo.", s_conclusion])]
LEEME = """Qué prueba: tres alternativas con el horizonte en meses, metodología costo – beneficio (VAN, TIR y VAE), tres servicios con oferta cero, aporte de los beneficiarios, cronograma por bimestres con las acciones en otro orden que el presupuesto, dos fuentes de financiamiento.
Conflicto: inicio de la ejecución (04: mayo de 2027; 08: julio de 2027).
Sin dato: línea de base, costo anual equivalente y costos unitarios sociales, procesos de selección de la supervisión y de la ejecución."""
