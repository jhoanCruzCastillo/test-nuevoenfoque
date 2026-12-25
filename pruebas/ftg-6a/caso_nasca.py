"""Caso 1: complejo deportivo en Vista Alegre, Nasca (costa, Ica). Costo – eficiencia, diez meses, dos alternativas, fe de erratas y un escaneo. Datos ficticios."""
from motor_casos import *  # noqa: F403

TITULO = "Complejo deportivo Las Dunas – Vista Alegre, Nasca (costa)"
UF = ("Gobierno Local", "Municipalidad Distrital de Vista Alegre", "Subgerencia de Estudios y Proyectos", "Ing. Marleni Quispe Uchuya")
FUNCION = ("21 Cultura y Deporte", "046 Deportes", "0102 Infraestructura deportiva y recreativa", "Educación", "Práctica deportiva y/o recreativa")
LUGAR = "distrito de Vista Alegre"
NOMBRE = ("Mejoramiento y ampliación", "del servicio de práctica deportiva y recreativa en el complejo deportivo Las Dunas", "del centro poblado Las Dunas, distrito de Vista Alegre, provincia de Nasca, departamento de Ica")
SERVICIO = "Servicio de práctica deportiva y/o recreativa"
INDICADORES = [("Porcentaje de personas que no participan de los servicios deportivos recreativos respecto a la población total", "Porcentaje", "Distrito de Vista Alegre", 2025, 81.6),
               ("Porcentaje de instalaciones deportivas y/o recreativas en condiciones inadecuadas", "Porcentaje", "Provincia de Nasca", 2025, 74.25)]
CONTRIBUCION = (1840, "usuarios por año")
_D = ("Ica", "Nasca", "Vista Alegre")
ESTUDIO = [(*_D, "Las Dunas"), (*_D, "Nueva Unión"), (*_D, "Nueva Villa"), ("Ica", "Nasca", "Nasca", "Cajuca")]
INFLUENCIA = ESTUDIO[:3]
CROQUIS = ("en rojo, el complejo deportivo; en celeste, las manzanas de los beneficiarios; en negro, la Panamericana Sur", "Plano catastral de la Municipalidad Distrital de Vista Alegre, 2025")
UP, UP_CODIGO = "Complejo deportivo Las Dunas", None
UBICACION = [(*_D, "Las Dunas", "-14.8412, -74.9517")]
DIAGNOSTICO = ["El complejo ocupa un terreno municipal de 3 650 m2, inscrito en la partida 11048827 de la Zona Registral XI. Tiene una losa de concreto de 1998 con el 60 % de los paños fisurados, sin tribunas ni iluminación.",
               "Los servicios higiénicos están clausurados desde 2021. Hay dos arcos oxidados y ningún tablero de básquet. No tiene personal: un vecino abre la puerta. La oferta optimizada es de 960 usuarios por año, porque solo se usa de día.",
               "El peligro principal es el sismo; los vientos con arena (paracas) dañan los cercos cada agosto."]
CLAVE_DIAG = "partida 11048827"
PROBLEMA = ("Población de Las Dunas accede a inadecuados servicios de práctica deportiva y recreativa.", INDICADORES[0][0], "Personas de 5 a 64 años que no hacen deporte en instalaciones públicas, entre el total de personas de ese grupo", "Porcentaje", 81.6)
CAUSAS = [("Inadecuada infraestructura para la práctica deportiva", "Losa fisurada en 60 % de su área y servicios higiénicos clausurados (inspección del 12 de marzo de 2026).", ["Deterioro de la losa por falta de juntas y mantenimiento", "Ausencia de graderías, sombra e iluminación"]),
          ("Insuficiente equipamiento deportivo", "Solo quedan dos arcos oxidados; el inventario municipal de 2025 no registra otros bienes.", ["Falta de reposición de implementos deportivos"]),
          ("Limitada gestión del servicio deportivo", "No hay programación de actividades ni responsable designado, según el Informe 044-2026-GDS.", ["Desconocimiento de la gestión de instalaciones deportivas", "Escasa organización de los usuarios"])]
EFECTOS = [("Reducida práctica de actividad física de la población", "El 72 % de los encuestados no hace deporte ni una vez por semana (encuesta de febrero de 2026, 180 hogares).", ["Aumento del sobrepeso infantil", "Uso inadecuado del tiempo libre"]),
           ("Práctica del deporte en la vía pública", "El puesto de salud atendió 14 accidentes de menores que jugaban en la calle durante 2025.", ["Mayor riesgo de accidentes de tránsito"])]
OBJETIVO = "Población de Las Dunas accede a adecuados servicios de práctica deportiva y recreativa."
MEDIOS = [("Adecuada infraestructura para la práctica deportiva", ["Construcción de una losa multiuso", "Construcción de graderías con cobertura", "Construcción de servicios higiénicos y vestuarios", "Instalación de iluminación LED"]),
          ("Suficiente equipamiento deportivo", ["Adquisición de implementos deportivos"]), ("Adecuada gestión del servicio deportivo", ["Capacitación en gestión de instalaciones deportivas"])]
FINES = [("Mayor práctica de actividad física de la población", ["Disminución del sobrepeso infantil", "Uso adecuado del tiempo libre"]), ("Práctica del deporte en espacios seguros", ["Menor riesgo de accidentes de tránsito"])]
ALTERNATIVAS = ["Demolición de la losa existente y construcción de una losa multiuso de concreto pulido, graderías con cobertura metálica, servicios higiénicos, iluminación LED, implementos y capacitación.",
                "Mismo programa, con una losa de concreto acabada en caucho sintético y cobertura de membrana tensada sobre toda el área de juego."]
HORIZONTE, HORIZONTE_EN_MESES = [(1, 10), (1, 10)], False
CARACTERIZACION = "El servicio consiste en poner a disposición de la población de 5 a 64 años un espacio seguro para la práctica libre y dirigida de fútbol de salón, básquet y vóley, de lunes a domingo, de 8:00 a 22:00 horas. Se mide en usuarios por año."
DEMANDA = [("Práctica deportiva libre", "Vecinos de 15 a 64 años", "Usuarios/año", [1980, 2012, 2044, 2077, 2110, 2144, 2178, 2213, 2248, 2284]), ("Talleres deportivos", "Niñas, niños y adolescentes", "Usuarios/año", [820, 833, 847, 860, 874, 888, 902, 916, 931, 946])]
OFERTA = [("Práctica deportiva libre", "Vecinos de 15 a 64 años", "Usuarios/año", [960] * 10), ("Talleres deportivos", "Niñas, niños y adolescentes", "Usuarios/año", [0] * 10)]
SUPUESTOS = ("La demanda crece 1.62 % al año, la tasa intercensal del distrito. Se supone que el 34 % de la población de 15 a 64 años hará deporte en el complejo, según la encuesta de febrero de 2026. Fuentes: INEI, censo 2017, y encuesta a 180 hogares.",
             "La oferta optimizada supone usar la losa solo de día, con turnos ordenados: 4 turnos por 240 días y 1 usuario por turno disponible. Fuente: inspección de campo de marzo de 2026.")
TECNICO = ("La losa multiuso de 32 por 18 metros atiende tres deportes y permite 12 turnos diarios: 2 800 usuarios por año, que cubren la demanda del primer año. No se plantea una segunda losa porque el terreno solo deja 1 200 m2 libres.",
           "Se mantiene en el terreno actual, de propiedad municipal, porque está a menos de 700 metros de todas las manzanas del área de influencia y tiene agua, desagüe y electricidad al frente.",
           "Se eligió concreto pulido de 210 kg/cm2 sobre base de afirmado compactado, por su menor mantenimiento frente al caucho, que la arena desgasta en cuatro años. La cobertura es de plancha termoacústica sobre tijerales metálicos, según la norma E.090.")
COMPONENTES = [("Adecuada infraestructura deportiva", [
    ("Demolición de la losa existente", "Losa", "Infraestructura", "Losa", 1, "m2", 640, 42.5), ("Construcción de losa multiuso", "Losa multiuso", "Infraestructura", "Losa", 1, "m2", 576, 312.4),
    ("Construcción de graderías con cobertura", "Graderías", "Infraestructura", "Tribuna", 2, "m2", 184, 1265), ("Construcción de servicios higiénicos y vestuarios", "Servicios higiénicos", "Infraestructura", "Ambiente", 4, "m2", 68.5, 2480),
    ("Instalación de iluminación LED", "Sistema de iluminación", "Infraestructura", "Poste", 6, None, None, 14850), ("Construcción de cerco perimétrico", "Cerco", "Infraestructura", "Cerco", 1, "m", 238, 690)]),
    ("Suficiente equipamiento deportivo", [("Adquisición de tableros y arcos deportivos", "Tableros y arcos", "Equipamiento", "Juego", 2, None, None, 8900), ("Adquisición de implementos para talleres", "Implementos deportivos", "Equipamiento", "Kit", 12, None, None, 1450)]),
    ("Adecuada gestión del servicio deportivo", [("Capacitación en gestión de instalaciones deportivas", "Capacidades", "Intangible", "Taller", 4, None, None, 6200)])]
MEDIDAS = [("Instalación de barreras cortaviento", "Cerco", "Infraestructura", "Barrera", 2, "m", 64, 385), ("Riego y control de polvo en obra", "Obra", "Infraestructura", "Mes", 6, None, None, 1500)]
SIN_UNITARIO = ()
OTROS = [28500, 46800, 58200, 14500, 9000]
REINVERSION = [("Reposición de equipamiento deportivo", [("Tableros y arcos", "Equipamiento", {6: 17800}), ("Implementos deportivos", "Equipamiento", {4: 17400, 7: 17400})])]
OPERA, OYM = (4, 2028), (0, 3200, 46800, 18400)
CRONOGRAMA, ORDEN = ("Meses", 10, (5, 2027)), None
_z = lambda *q: [dict(q).get(i, 0) for i in range(1, 11)]  # noqa: E731
PESOS = {"Demolición de la losa existente": _z((3, 1)), "Construcción de losa multiuso": _z((4, 30), (5, 50), (6, 20)), "Construcción de graderías con cobertura": _z((5, 25), (6, 40), (7, 35)),
         "Construcción de servicios higiénicos y vestuarios": _z((4, 20), (5, 30), (6, 30), (7, 20)), "Instalación de iluminación LED": _z((7, 50), (8, 50)), "Construcción de cerco perimétrico": _z((3, 40), (4, 60)),
         "Adquisición de tableros y arcos deportivos": _z((8, 1)), "Adquisición de implementos para talleres": _z((8, 1)), "Capacitación en gestión de instalaciones deportivas": _z((8, 50), (9, 50)),
         "Instalación de barreras cortaviento": _z((7, 1)), "Riego y control de polvo en obra": _z(*((i, 1) for i in range(3, 9))),
         "Gestión del proyecto": _z(*((i, 1) for i in range(1, 11))), "Expediente técnico": _z((1, 60), (2, 40)), "Supervisión": _z(*((i, 1) for i in range(3, 9))), "Liquidación": _z((9, 50), (10, 50)), "Estudio de línea de base": _z((2, 1))}
APORTE = APORTE_EN = None
MODALIDAD, FUENTES = 1, [4]
REQUISITOS = "El terreno está inscrito a nombre de la municipalidad (partida 11048827). Se cuenta con el certificado de parámetros urbanísticos 021-2026 y con la factibilidad de agua y desagüe de EMAPAVIGS. Falta la opinión de Defensa Civil sobre el aforo, que se tramitará con el expediente técnico."
ALT_COSTO, BENEFICIO, CAPACIDAD, BENEFICIARIOS = (1, 1.38), 0, 2800, 3120
SOSTIENE = [("Subgerencia de Educación, Cultura y Deporte de la municipalidad, con un administrador y un guardián", "ROF aprobado por Ordenanza 009-2023-MDVA"), ("La municipalidad asignará S/ 65 200 al año de sus recursos propios", "Informe 118-2026-GPP"),
            ("Convenio con el comité de deporte de Las Dunas para el pago de una tarifa nocturna", "Acta de asamblea del 3 de abril de 2026"), ("La subgerencia administra otros dos complejos deportivos desde 2019", "Memoria anual 2025")]
RIESGOS = [("Operacional", "Vandalismo en los tableros y luminarias", "Media", "Moderado", "Guardianía nocturna y cámaras del serenazgo"), ("Contexto de cambio climático", "Vientos con arena más intensos en agosto", "Alta", "Moderado", "Barreras cortaviento y limpieza semanal"),
           ("Financiero", "Recorte de los recursos municipales", "Baja", "Mayor", "Tarifa por uso nocturno administrada por el comité")]
DURACION = (0, 10)
_GI, _LOG, _SGE = "Gerencia de Infraestructura", "Subgerencia de Logística", "Subgerencia de Estudios y Proyectos"
PLAN = {"ET": (None, (F(2027, 5, 3), F(2027, 6, 30), _SGE)),
        "SUP": ([(F(2027, 6, 1), F(2027, 6, 7), _LOG), (F(2027, 6, 10), F(2027, 6, 11), _LOG), (F(2027, 6, 18), F(2027, 6, 18), "Comité de selección"), (F(2027, 6, 28), F(2027, 6, 28), _GI)], (F(2027, 7, 1), F(2027, 12, 31), "Supervisor externo contratado")),
        "EJE": ([(F(2027, 6, 2), F(2027, 6, 8), _LOG), (F(2027, 6, 14), F(2027, 6, 15), _LOG), (F(2027, 6, 21), F(2027, 6, 21), "Comité de selección"), (F(2027, 6, 30), F(2027, 6, 30), _GI)], None),
        "ACC": [("Demolición y movimiento de tierras", F(2027, 7, 1), F(2027, 7, 31), "Contratista de obra ganador"), ("Construcción de losa, graderías y servicios higiénicos", F(2027, 8, 2), F(2027, 11, 30), "Contratista de obra ganador"),
                ("Equipamiento y capacitación", F(2027, 12, 1), F(2028, 1, 31), _GI)],
        "CIERRE": [(F(2028, 1, 10), F(2028, 1, 21), "Comité de recepción de obra"), (F(2028, 1, 24), F(2028, 2, 25), _GI), (F(2028, 2, 28), F(2028, 2, 29), "Alcaldía y Subgerencia de Deporte")]}
IMPACTOS = [[("Generación de polvo", "Riego de la zona de trabajo dos veces al día", 9000), ("Ruido de la maquinaria", "Trabajo solo de 8:00 a 17:00 horas", None), ("Acumulación de desmonte", "Traslado a la escombrera autorizada de Nasca", 4600)],
            [("Residuos sólidos de los usuarios", "Contenedores segregados y recojo interdiario", 1800)]]
CONCLUSIONES = ["El proyecto resulta VIABLE con la alternativa 1, porque cumple los tres atributos: contribuye a cerrar la brecha de práctica deportiva, es rentable socialmente con el menor costo por beneficiario y la municipalidad financia su operación.",
                "Se recomienda convocar el expediente técnico en el primer semestre de 2027 y firmar el convenio con el comité de deporte antes de la recepción de la obra."]
CLAVE_CONC = "VIABLE con la alternativa 1"
CORRIGE = {f"COST!E{B.OTROS + 1}": 48600}
PROHIBIDOS = {f"COST!E{B.OTROS + 1}": [46800]}
SUBE = 1800  # lo que la fe de erratas suma al costo total
CONFLICTOS = {}
DOCUMENTOS = [("01_Memoria_del_Proyecto.pdf", "Memoria descriptiva del proyecto", [s_general, s_nombre, s_brecha_ind, s_localidades, s_croquis]),
              ("02_Diagnostico.docx", "Diagnóstico de la unidad productora", [s_up, s_diagnostico, s_problema, s_causas]),
              ("03_Objetivos_y_Alternativas.pdf", "Planteamiento del proyecto", [s_objetivos, s_alternativas, s_horizonte, s_servicio]),
              ("04_Demanda_y_Oferta.xlsx", "Estudio de demanda y oferta", [s_demanda, s_oferta, s_balance]), ("05_Analisis_Tecnico.docx", "Análisis técnico", [s_tecnico]),
              ("06_Costos.xlsx", "Presupuesto", [s_costos, s_reinversion]), ("07_Cronogramas.pdf", "Cronogramas", [s_financiero, s_fisico]), ("08_Operacion_y_Evaluacion.docx", "Operación, mantenimiento y evaluación social", [s_oym, s_social, s_aporte]),
              ("09_Sostenibilidad.pptx", "Sostenibilidad y riesgos", [s_sostenible, s_riesgos]), ("10_Plan_de_Implementacion.pdf", "Plan de implementación", [s_plan, s_gestion]), ("11_Impacto_Ambiental.png", "Impacto ambiental", [s_ambiente]),
              ("12_Informe_de_Viabilidad_scan.pdf", "Informe de viabilidad", [s_conclusion]),
              ("13_Fe_de_Erratas.txt", "Fe de erratas", ["Presupuesto (06_Costos.xlsx), otros costos de inversión: donde dice «Expediente técnico, S/ 46 800», debe decir «Expediente técnico, S/ 48 600»."])]
LEEME = """Qué prueba: expediente completo en 13 archivos (PDF, Word, Excel, láminas, foto y escaneo), dos indicadores de brecha, dos alternativas, metodología costo – eficiencia, costos por unidad física y por dimensión física, cronograma de 10 meses.
Fe de erratas: expediente técnico, S/ 48 600.
Sin dato: código de la unidad productora, alternativa 3, VAN y TIR, proceso de selección del expediente técnico, costo de la medida contra el ruido."""
