"""Caso 4 (control): biblioteca pública en Moquegua. Gobierno nacional, 5 cuatrimestres, dos alternativas, casi todo en un solo Word. Datos ficticios.

No se usó para afinar las indicaciones de la ficha: mide si lo afinado con los otros tres sirve para otro proyecto."""
from motor_casos import *  # noqa: F403

TITULO = "Biblioteca pública de Samegua (costa sur)"
UF = ("Gobierno Nacional", "Ministerio de Cultura", "Unidad Formuladora de la Oficina General de Administración", "Arq. Leandra Vizcarra Ochoa")
FUNCION = ("21 Cultura y Deporte", "045 Cultura", "0100 Promoción y desarrollo cultural", "Cultura", "Bibliotecas públicas")
LUGAR = "distrito de Samegua"
NOMBRE = ("Mejoramiento y ampliación", "del servicio de lectura e información en la biblioteca pública José Carlos Mariátegui", "distrito de Samegua, provincia de Mariscal Nieto, departamento de Moquegua")
SERVICIO = "Servicio bibliotecario público"
INDICADORES = [("Porcentaje de bibliotecas públicas en condiciones inadecuadas", "Porcentaje", "Departamento de Moquegua", 2025, 71.4),
               ("Porcentaje de distritos sin servicio bibliotecario", "Porcentaje", "Provincia de Mariscal Nieto", 2025, 50)]
CONTRIBUCION = (18200, "atenciones por año")
ESTUDIO = [("Moquegua", "Mariscal Nieto", "Samegua", "Samegua"), ("Moquegua", "Mariscal Nieto", "Moquegua", "San Francisco")]
INFLUENCIA = [("Moquegua", "Mariscal Nieto", "Samegua", "Samegua")]
CROQUIS = ("el recuadro azul es la biblioteca; las líneas grises, las vías", "Plano catastral de Samegua, 2024")
UP, UP_CODIGO = "Biblioteca pública José Carlos Mariátegui", "BP-18-0107"
UBICACION = [("Moquegua", "Mariscal Nieto", "Samegua", "Samegua", "-17.1817, -70.9003")]
DIAGNOSTICO = ["La biblioteca funciona desde 1987 en un ambiente de 96 m2 cedido por la parroquia, con techo de calamina y sin servicios higiénicos para el público.", "Tiene 24 asientos, 3 100 libros sin catalogar y una sola trabajadora. Atiende 5 200 lectores por año en un turno de seis horas."]
CLAVE_DIAG = "cedido por la parroquia"
PROBLEMA = ("Población de Samegua con inadecuado acceso al servicio de lectura e información.", "Porcentaje de lectores no atendidos", "Personas que acuden a la biblioteca y no encuentran asiento o material", "Porcentaje", 62.8)
CAUSAS = [("Ambientes insuficientes e inseguros", "El local tiene 96 m2 frente a los 420 m2 que pide la norma, según el informe técnico 044-2026.", ["Local sin salas diferenciadas por edad", "Ausencia de accesibilidad para personas con discapacidad"]),
          ("Escaso material bibliográfico y tecnológico", "Hay 0.4 libros por habitante y ninguna computadora para el público.", ["Colección sin renovar desde 2009"]),
          ("Débil gestión del servicio bibliotecario", "No hay reglamento ni registro de usuarios.", ["Personal sin formación en bibliotecología", "Escasa promoción de la lectura"])]
EFECTOS = [("Bajo nivel de comprensión lectora", "Solo el 31 % de los escolares alcanza el nivel satisfactorio.", ["Menores oportunidades de estudio superior"]),
           ("Pérdida del hábito de lectura", "Los préstamos cayeron de 2 900 a 1 150 en cinco años.", ["Uso inadecuado del tiempo libre"])]
OBJETIVO = "Población de Samegua con adecuado acceso al servicio de lectura e información."
MEDIOS = [("Ambientes suficientes y seguros", ["Construcción del local de la biblioteca", "Habilitación de accesos"]), ("Suficiente material bibliográfico y tecnológico", ["Adquisición de libros y computadoras"]), ("Eficiente gestión del servicio bibliotecario", ["Capacitación del personal", "Plan de promoción de la lectura"])]
FINES = [("Mejor nivel de comprensión lectora", ["Mayores oportunidades de estudio superior"]), ("Recuperación del hábito de lectura", ["Uso adecuado del tiempo libre"])]
ALTERNATIVAS = ["Construcción de un local de dos pisos de concreto armado, con tres salas de lectura, 6 500 libros, 20 computadoras y capacitación del personal.",
                "Construcción de un local de un piso con estructura metálica en un terreno mayor, con las mismas salas, libros, computadoras y capacitación."]
HORIZONTE, HORIZONTE_EN_MESES = [(20, 10), (20, 10)], True
CARACTERIZACION = "El servicio bibliotecario ofrece lectura en sala, préstamo a domicilio y acceso a internet a toda la población, sin cobro. Se mide en atenciones por año."
DEMANDA = [("Lectura en sala", "Escolares y público general", "Atenciones/año", [14800, 15000, 15200, 15400, 15600, 15800, 16000, 16200, 16400, 16600]),
           ("Préstamo a domicilio", "Usuarios con carné", "Atenciones/año", [4600, 4680, 4760, 4840, 4920, 5000, 5080, 5160, 5240, 5320])]
OFERTA = [("Lectura en sala", "Escolares y público general", "Atenciones/año", [4050] * 10), ("Préstamo a domicilio", "Usuarios con carné", "Atenciones/año", [1150] * 10)]
SUPUESTOS = ("Cada escolar acude cuatro veces al año y cada adulto, una; la población crece 1.3 % anual. Fuente: encuesta a 210 hogares, marzo de 2026.", "Con mejoras de gestión no se puede atender más, porque el local ya está lleno en el turno de la tarde. Fuente: cuaderno de visitas 2025.")
TECNICO = ("El local tendrá 436 m2 techados y 88 asientos, según la norma de bibliotecas públicas: 1 asiento por cada 100 habitantes.", "Se ubica en la calle Lima, junto a la plaza, en un lote municipal de 380 m2 con agua, desagüe y luz.", "Pórticos de concreto armado con muros de ladrillo, piso de porcelanato, luz natural por teatinas y red de datos por cable.")
COMPONENTES = [("Local de la biblioteca", [("Construcción del local de lectura", "Edificio", "Infraestructura", "Local", 1, "m2", 436, 2480), ("Habilitación de rampas y ascensor", "Accesos", "Infraestructura", "Conjunto", 1, None, None, 118400)]),
               ("Material bibliográfico y tecnológico", [("Adquisición de libros", "Colección bibliográfica", "Equipamiento", "Ejemplar", 6500, None, None, 38), ("Adquisición de computadoras", "Computadoras", "Equipamiento", "Equipo", 20, None, None, 3450), ("Adquisición de estantería y mesas", "Mobiliario", "Mobiliario", "Unidad", 142, None, None, 520)]),
               ("Gestión del servicio", [("Capacitación en bibliotecología", "Capacidades", "Intangible", "Curso", 5, None, None, 6200), ("Elaboración del plan de lectura", "Instrumentos de gestión", "Intangible", "Documento", 1, None, None, 18500)])]
MEDIDAS = [("Instalación de sistema contra incendios", "Sistema de seguridad", "Infraestructura", "Sistema", 1, None, None, 42700)]
SIN_UNITARIO = ()
OTROS = [58000, 64900, 72300, 19800, 14500]
REINVERSION = []
OPERA, OYM = (1, 2029), (46800, 3200, 158400, 24600)
CRONOGRAMA, ORDEN = ("Cuatrimestres", 5, (5, 2027)), None
_z = lambda a, b=None: [1 if a <= i <= (b or a) else 0 for i in range(1, 6)]  # noqa: E731
PESOS = {"Construcción del local de lectura": [0, 1, 2, 1, 0], "Habilitación de rampas y ascensor": _z(4), "Adquisición de libros": _z(4, 5), "Adquisición de computadoras": _z(5), "Adquisición de estantería y mesas": _z(4),
         "Capacitación en bibliotecología": _z(5), "Elaboración del plan de lectura": _z(3), "Instalación de sistema contra incendios": _z(4),
         "Gestión del proyecto": _z(1, 5), "Expediente técnico": _z(1), "Supervisión": _z(2, 5), "Liquidación": _z(5), "Estudio de línea de base": _z(1)}
APORTE = APORTE_EN = None
MODALIDAD, FUENTES = 1, [0]
REQUISITOS = "El lote está inscrito a nombre de la municipalidad (partida 11023390), que lo cede en uso al Ministerio de Cultura por 30 años. Hay factibilidad de agua, desagüe y luz. Falta la licencia de edificación."
ALT_COSTO, BENEFICIO, CAPACIDAD, BENEFICIARIOS = (1, 1.21), 0, 18200, 8840
SOSTIENE = [("Dirección Desconcentrada de Cultura de Moquegua", "Resolución ministerial 188-2026-MC"), ("El ministerio programará S/ 183 000 al año en su presupuesto institucional", "Informe 077-2026-OGPP/MC"), ("Convenio con la UGEL Mariscal Nieto para las visitas escolares", "Convenio 005-2026"), ("La dirección ya administra dos salas de lectura en la región", "Memoria institucional 2025")]
RIESGOS = [("Operacional", "Robo de libros y equipos", "Media", "Moderado", "Arcos antihurto y registro de usuarios"), ("Financiero", "Demora en la asignación del presupuesto anual", "Baja", "Mayor", "Programación multianual de la operación")]
DURACION = (1, 8)
_OAB, _DDC, _OGA = "Oficina de Abastecimiento", "Dirección Desconcentrada de Cultura", "Oficina General de Administración"
PLAN = {"ET": (None, (F(2027, 5, 3), F(2027, 8, 27), "Consultor contratado")),
        "SUP": (None, (F(2027, 9, 6), F(2028, 11, 30), "Supervisor contratado")),
        "EJE": ([(F(2027, 8, 2), F(2027, 8, 6), _OAB), (F(2027, 8, 12), F(2027, 8, 13), _OAB), (F(2027, 8, 20), F(2027, 8, 20), "Comité de selección"), (F(2027, 9, 1), F(2027, 9, 1), _OGA)], None),
        "ACC": [("Obras civiles del local", F(2027, 9, 6), F(2028, 6, 30), "Empresa constructora"), ("Accesos y seguridad", F(2028, 5, 2), F(2028, 8, 25), "Empresa constructora"), ("Libros, equipos y mobiliario", F(2028, 7, 3), F(2028, 10, 31), _OAB), ("Capacitación del personal", F(2028, 10, 2), F(2028, 11, 30), _DDC)],
        "CIERRE": [(F(2028, 12, 1), F(2028, 12, 7), "Comité de recepción"), (F(2028, 12, 11), F(2028, 12, 22), _OGA), (F(2028, 12, 26), F(2028, 12, 29), _DDC)]}
IMPACTOS = [[("Ruido por demolición y excavación", "Trabajo en horario diurno y malla acústica", 3600), ("Desmonte de obra", "Traslado a un botadero autorizado", 5200)], [("Consumo de energía eléctrica", "Luminarias LED y sensores de presencia", None)]]
CONCLUSIONES = ["El proyecto es VIABLE con la alternativa 1: reduce la brecha de bibliotecas inadecuadas, cuesta menos por atención que la alternativa 2 y el ministerio asume su operación.", "Se recomienda firmar la cesión en uso del lote antes de convocar el expediente técnico."]
CLAVE_CONC = "reduce la brecha de bibliotecas inadecuadas"
CORRIGE, CONFLICTOS, PROHIBIDOS = {}, {}, {}
DOCUMENTOS = [("01_Ficha_Tecnica_Preliminar.docx", "Ficha técnica preliminar", [s_general, s_nombre, s_brecha_ind, s_localidades, s_croquis, s_up, s_diagnostico, s_problema, s_causas, s_objetivos, s_alternativas, s_horizonte, s_servicio, s_demanda, s_oferta, s_balance, s_tecnico, s_costos, s_reinversion, s_oym]),
              ("02_Cronograma_de_Inversion.pdf", "Cronograma de inversión", [s_financiero, s_fisico]),
              ("03_Evaluacion_y_Sostenibilidad.docx", "Evaluación social y sostenibilidad", [s_social, s_aporte, s_sostenible, s_riesgos, s_ambiente, s_conclusion]),
              ("04_Plan_de_Implementacion.xlsx", "Plan de implementación", [s_plan, s_gestion])]
LEEME = """Qué prueba: caso de CONTROL, no usado para afinar. Entidad del gobierno nacional, casi todo en un solo Word largo, cronograma de 5 cuatrimestres en un PDF que no nombra los componentes, dos indicadores de brecha, área de influencia menor que el área de estudio.
Sin dato: alternativa 3, reinversiones, procesos de selección del expediente y de la supervisión, costo de una medida ambiental."""
