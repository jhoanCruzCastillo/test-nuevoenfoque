"""Genera los documentos del caso de prueba «Ganado vacuno – Chontabamba» para la FTE de Apoyo al Desarrollo
Productivo Agropecuario (plantilla fte-adp, formato MIDAGRI RM 0155-2021).

Caso: gobierno regional (Gobierno Regional de Pasco; la unidad productora es la Agencia Agraria Oxapampa de la
Dirección Regional de Agricultura), naturaleza MEJORAMIENTO, cadena productiva PECUARIA (ganado vacuno),
300 productores en 6 centros poblados del distrito de Chontabamba (Oxapampa, selva alta), ALTERNATIVA ÚNICA,
administración directa, recursos ordinarios y aporte de los beneficiarios. Es el segundo caso de la plantilla:
ejercita lo que el caso Palto – Luricocha deja vacío (hoja Pecuaria, activos de infraestructura con dimensión
física, 3 causas directas, casillas de 3.06, 3.08, 3.09 y 9.03, meses de la fase de ejecución, cronograma en
trimestres, factores de corrección de la selva). Todos los datos salen de las constantes de este módulo (fuente
única de verdad); esperado_caso_chontabamba.py las importa para armar esperado.json.

Documentos (8, formatos mezclados y repartidos de otra manera que en Luricocha):
  01 DOCX            informe técnico de formulación: datos generales, localización, población, problema, medios y
                     acciones, alternativa única, horizonte, brecha, evaluación social y marco lógico.
  02 PDF con texto   informe de la Dirección Regional de Agricultura: suelos, clima, accesibilidad, servicios,
                     recursos, vías, peligros y diagnóstico de la unidad productora.
  03 XLSX            metas físicas, presupuesto, Anexo 02, cronogramas (financiero y físico), plan de
                     implementación, O&M y composición del costo a precios sociales.
  04 CSV             parámetros productivos del hato sin y con proyecto (hoja Pecuaria).
  05 PPTX            taller: involucrados, oferta optimizada, análisis técnico, condiciones previas y riesgos.
  06 JPG             foto del papelote de exposición y vulnerabilidad de la UP (solo está en la imagen).
  07 PDF escaneado   resolución (modalidad y fuente de financiamiento) y acta de compromisos (O&M, aporte de
                     los beneficiarios y representante), sin capa de texto.
  08 TXT             fe de erratas (costo unitario de los kits de inseminación y productores asistidos en 2023).

Uso:  python pruebas/fte-adp/generar_caso_chontabamba.py        -> pruebas/fte-adp/caso-chontabamba/
Si faltan librerías (reportlab, python-docx, python-pptx, openpyxl, Pillow) se pueden instalar en una carpeta
aparte con «pip install --target <carpeta>» y pasarla con la variable de entorno LIBS_CASO. Las fuentes de las
imágenes se buscan por nombre en el sistema; FUENTES_CASO puede apuntar a una carpeta con DejaVuSans*.ttf.
"""
import csv
import io
import os
import sys
from pathlib import Path

if os.environ.get("LIBS_CASO"):
    sys.path.insert(0, os.environ["LIBS_CASO"])

SALIDA = Path(__file__).resolve().parent / "caso-chontabamba"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE ADP (no es un documento oficial)"
ARCHIVOS = {1: "01_Informe_Tecnico_Formulacion_Ganado_Vacuno_Chontabamba.docx",
            2: "02_Informe_DRA_Pasco_Area_de_Estudio_y_Unidad_Productora.pdf",
            3: "03_Presupuesto_Metas_Cronogramas_OyM.xlsx",
            4: "04_Parametros_productivos_hato_vacuno.csv",
            5: "05_Taller_Involucrados_Analisis_Tecnico_Riesgos.pptx",
            6: "06_Foto_papelote_exposicion_vulnerabilidad_UP.jpg",
            7: "07_Resolucion_Regional_y_Acta_de_Compromisos_ESCANEADO.pdf",
            8: "08_Fe_de_erratas.txt"}

# ================================================================== DATOS DEL CASO (fuente única de verdad)
UIT = 5500  # 2026
TOPE_UIT = 675  # tope de la FTE: S/ 3 712 500
TSD = 0.08

# ------------------------------------------------------------------ 1. datos generales
NIVEL = "GOBIERNO REGIONAL"
ENTIDAD = "Gobierno Regional de Pasco"
UF = "Gerencia Regional de Desarrollo Económico"
UF_RESPONSABLE = "Ing. Hilda Rosario Camavilca Ruffner"
TIPOLOGIA = "APOYO AL DESARROLLO PRODUCTIVO AGROPECUARIO"
CADENA = "Ganado vacuno"
TIPO_PROYECTO = "PECUARIO"
DEPARTAMENTO, PROVINCIA, DISTRITO = "Pasco", "Oxapampa ", "Chontabamba"  # la provincia, como en la lista (con espacio)
# (centro poblado tal como está en la lista del formato, nombre con tildes para los textos, productores)
LOCALIDADES = [("Chontabamba", "Chontabamba", 64), ("Nueva Berna", "Nueva Berna", 52), ("La Florida", "La Florida", 48),
               ("Gramazu", "Gramazú", 50), ("Pampa Hermosa", "Pampa Hermosa", 44), ("Marquizo", "Marquizo", 42)]
CABEZAS_POR_PRODUCTOR, HA_POR_PRODUCTOR = 12, 8
PRODUCTORES = sum(l[2] for l in LOCALIDADES)  # 300
CABEZAS = PRODUCTORES * CABEZAS_POR_PRODUCTOR  # 3 600: el hato, NO va en ninguna celda
HECTAREAS = PRODUCTORES * HA_POR_PRODUCTOR  # 2 400 ha de pastos
# La sede de la unidad productora está en otro distrito: entra al área de estudio, no al área de influencia
SEDE_DISTRITO, SEDE_LOCALIDAD = "Oxapampa", "Oxapampa"
PROYECTO = ("MEJORAMIENTO DEL SERVICIO DE APOYO AL DESARROLLO PRODUCTIVO AGROPECUARIO DE LA AGENCIA AGRARIA OXAPAMPA DE "
            "LA DIRECCIÓN REGIONAL DE AGRICULTURA PASCO, DE LA CADENA PRODUCTIVA DE GANADO VACUNO, EN LAS LOCALIDADES DE "
            "CHONTABAMBA, NUEVA BERNA, LA FLORIDA, GRAMAZÚ, PAMPA HERMOSA Y MARQUIZO, DISTRITO DE CHONTABAMBA, PROVINCIA "
            "DE OXAPAMPA, DEPARTAMENTO DE PASCO")
OFERTA_ACTUAL = 54  # productores asistidos por año (05)
OFERTA_OPTIMIZADA = 60
BRECHA_CONTRIBUCION = PRODUCTORES - OFERTA_OPTIMIZADA  # 240: lo incremental, NO los 300 atendidos
ACCION_OPTIMIZACION = "Rutas por sector y visitas grupales en días de feria"

# ------------------------------------------------------------------ 2. área de estudio (informe 02)
FUENTE_CROQUIS = "Catastro rural del MIDAGRI e imagen Sentinel-2 de 2026"
FUENTE_POTENCIALIDAD = "ZEE de la provincia de Oxapampa (IIAP, 2010)"
SUELOS = [("Suelos franco arcillosos", 14400000, "Laderas de Chontabamba, Nueva Berna y La Florida; pastos naturales y brachiaria",
           "ZEE Oxapampa 2010 y calicatas de la Agencia Agraria"),
          ("Suelos arcillosos limosos", 7200000, "Terrazas bajas de Gramazú y Marquizo; se encharcan en la época de lluvias",
           "ZEE Oxapampa 2010 y calicatas de la Agencia Agraria"),
          ("Suelos franco arenosos", 2400000, "Terraza alta de Pampa Hermosa; buen drenaje y baja fertilidad",
           "ZEE Oxapampa 2010 y calicatas de la Agencia Agraria")]
assert sum(s[1] for s in SUELOS) == HECTAREAS * 10000
ALTITUD = 1820
HUMEDAD_INFORME, HUMEDAD_FORMULADOR = 86, 78  # CONFLICTO 1: informe 02 (SENAMHI) vs informe 01 (estación municipal)
PRECIPITACION = 1480
FUENTE_CLIMA = "SENAMHI - Estación Oxapampa"
TEMPERATURA_FRIAJE = 6  # TRAMPA: mínima durante el friaje; la temperatura promedio NO está en ningún documento
ACCESIBILIDAD = ("Desde La Merced se llega a Oxapampa por la carretera nacional PE-5N (78 km asfaltados, 2 horas) y de Oxapampa a "
                 "Chontabamba por la vía departamental PA-106 (6 km asfaltados, 12 minutos). Los anexos se conectan por trochas "
                 "carrozables de 4 a 14 km. La economía es ganadera y agrícola: ganado vacuno de doble propósito, granadilla, "
                 "rocoto y café; el ganado en pie se vende los sábados en la feria ganadera de Oxapampa.")
SERVICIOS = [("Energía eléctrica", "Cobertura del 88 % de viviendas con red monofásica de Electrocentro; cortes frecuentes en lluvias"),
             ("Telefonía e internet", "Señal móvil 4G solo en Chontabamba y Nueva Berna; en Gramazú y Marquizo no hay cobertura")]
RECURSOS = [("Pastos cultivados", "2 400 ha de brachiaria y kikuyo, con una carga de 1.5 cabezas por hectárea"),
            ("Agua para el ganado", "Quebradas permanentes y 38 bebederos rústicos; no hay déficit en estiaje"),
            ("Mano de obra local", "Jornaleros disponibles todo el año; jornal de S/ 60 con almuerzo")]
VIAS = [("Carretera nacional PE-5N La Merced - Oxapampa", "78 km asfaltados; derrumbes en el sector Mesapata de enero a marzo"),
        ("Vía departamental PA-106 Oxapampa - Chontabamba", "6 km asfaltados en buen estado, transitable todo el año"),
        ("Trochas carrozables a los anexos", "41 km sin afirmar; en lluvias el tramo a Marquizo se cierra por días")]
# Peligros del área de estudio (informe 02): peligro, antecedentes, características, frecuencia, intensidad
PELIGROS = [["Peligro", "Antecedentes", "Características", "Frecuencia", "Intensidad"],
            ["Lluvias intensas", "SI", "Noviembre a marzo; anegan potreros y cierran las trochas", "Alto", "Medio"],
            ["Movimientos en masa", "SI", "Deslizamiento en la quebrada Gramazú en 2019", "Medio", "Medio"],
            ["Inundaciones", "SI", "Desborde del río Chontabamba en febrero de 2021", "Bajo", "Medio"],
            ["Friaje", "SI", f"Mayo a agosto; la mínima baja a {TEMPERATURA_FRIAJE} °C y enferma a los terneros", "Medio", "Bajo"],
            ["Incendios forestales", "SI", "Quema de pastos en Pampa Hermosa en agosto de 2023", "Bajo", "Medio"],
            ["Sismos", "NO", "-", "-", "-"],
            ["Helada", "NO", "-", "-", "-"]]

# ------------------------------------------------------------------ 3. unidad productora (informe 02; foto 06)
UP_TIPO = "Dirección Regional de Agricultura"  # literal de la lista del formato
UP_AGENCIA = "AGENCIA AGRARIA OXAPAMPA "  # literal de la lista (con espacio)
UP_SEDE = "Agencia Agraria Oxapampa de la Dirección Regional de Agricultura Pasco"
PROCESOS = {"Capacitación": "Solo 3 charlas al año en la sede de Oxapampa; asisten 40 de los 300 productores, sin prácticas en campo",
            "Asistencia Técnica": "Dos técnicos pecuarios visitan cada predio una vez por semestre; cobertura de 54 productores (18 %)",
            "Gestión del Conocimiento": "No hay registros reproductivos del hato ni padrón actualizado; no se evalúan los servicios"}
# proceso, factor, activo (literales de la lista), cumple estándares, estado, acción correctiva
ACTIVOS_UP = [("Asistencia Técnica", "Equipo", "equipo para inseminación artificial", "NO",
               "2 kits incompletos adquiridos en 2014, sin pistola ni termo descongelador",
               "Reposición de los kits de inseminación"),
              ("Asistencia Técnica", "Equipo", "Tanque de nitrógeno", "NO",
               "1 tanque de 20 litros con fuga en el cuello; pierde el nitrógeno en 10 días",
               "Adquirir tanques nuevos de 35 litros"),
              ("Asistencia Técnica", "Intangible", "Capacidad humana", "NO",
               "2 técnicos pecuarios para 300 productores; ninguno acreditado como inseminador",
               "Contratar y acreditar inseminadores y extensionistas"),
              ("Asistencia Técnica", "Vehículo", "Motos", "SI",
               "3 motocicletas del año 2022, operativas",
               "Mantenimiento preventivo"),
              ("Capacitación", "Infraestructura", "Almacén", "SI",
               "Almacén de 40 m2 de material noble en la sede, en buen estado",
               "Ninguna; continuar con la limpieza rutinaria")]
PLAN_OPERATIVO = "Plan Operativo Institucional 2026 de la DRA Pasco, aprobado con R.D. N° 012-2026-GRP/DRA"
# Mantenimiento: una fila por activo, EN EL ORDEN de 3.05 (el formato tiene 4 filas: los activos 1 a 4).
# activo, fecha, acciones, costo, hay fondos, hay materiales, tipo, restricciones, órgano; None = no recibió mantenimiento
MANTENIMIENTO_UP = [None,
                    ("Tanque de nitrógeno", "12/05/2024", "Cambio de tapón y recarga de nitrógeno", 620, "NO", "NO", "Correctivo",
                     "Sin partida para repuestos en 2026", "Agencia Agraria Oxapampa"),
                    None,
                    ("Motos", "18/09/2026", "Cambio de aceite, frenos y llantas", 1350, "SI", "SI", "Periódico",
                     "", "Oficina de Administración de la DRA")]
MANT_MOTOS_TALLER = 1530  # CONFLICTO 3: el taller 05 dice 1 530; el informe 02 dice 1 350
ASISTIDOS = [38, 42, 48, 51, 54]  # 2021..2025
ASISTIDOS_2023_DICE = 84  # FE DE ERRATAS (08) sobre el informe 02
# Exposición (3.08) y vulnerabilidad (3.09) de la UP: SOLO en la foto 06
EXPOSICION = [("Lluvias intensas", "Alto"), ("Movimientos en masa", "Medio"), ("Inundaciones", "Bajo"), ("Friaje", "Medio"),
              ("Incendios forestales", "Bajo")]
VULNERABILIDAD = [("Tipo de construcción", "Bajo"), ("Aplicación de normas de construcción", "Medio"),
                  ("Capacidades de los operadores para responder ante un evento natural", "Alto"),
                  ("Capacidades de respuesta de la organización (entidad) ante una contingencia", "Medio"),
                  ("Capacidades financieras de la entidad para la respuesta", "Alto"),
                  ("Existencia de recursos financieros para respuesta", "Muy alto")]

# ------------------------------------------------------------------ 4. involucrados
PERSONAS_POR_FAMILIA = 4.2
POB_AFECTADA = round(PRODUCTORES * PERSONAS_POR_FAMILIA)  # 1 260 habitantes
POB_DISTRITO_INEI, POB_DISTRITO_PADRON = 3482, 3910  # CONFLICTO 2: informe 01 (INEI 2017) vs informe 02 (padrón municipal 2025)
INVOLUCRADOS = [("Asociación de Productores ", "Beneficiario", "Baja natalidad del hato y venta del ganado en pie a intermediarios",
                 "Mejorar la genética del hato y vender en lotes", "Mano de obra y postes para los cercos de los módulos"),
                ("Gobierno Regional", "Cooperante", "Su servicio de asistencia técnica pecuaria solo llega a 54 productores",
                 "Cerrar la brecha de asistencia técnica", "Financia y ejecuta el proyecto por administración directa"),
                ("Agencia Agraria", "Cooperante", "Sin equipos operativos ni inseminadores acreditados",
                 "Brindar el servicio de inseminación todo el año", "Asume la operación y el mantenimiento del servicio"),
                ("Municipalidad Distrital", "Cooperante", "Escasa articulación con el sector agrario",
                 "Dinamizar la economía ganadera del distrito", "Cede locales comunales y difunde las convocatorias"),
                ("Dirección General de Ganadería - MIDAGRI", "Cooperante", "Baja adopción de la inseminación artificial en la selva alta",
                 "Cumplir las metas del plan ganadero nacional", "Protocolos técnicos y formación de inseminadores"),
                ("Frente de defensa", "Oponente", "Teme que los cercos cierren los caminos de herradura",
                 "Que se respeten los pasos comunales", "Ninguna; se acordaron tranqueras en los pasos")]

# ------------------------------------------------------------------ 5. problema, objetivos y alternativa (literales de las listas)
# TRES causas directas (el formato admite 4): la de post producción se evaluó y se descartó
CAUSAS = [("Limitado uso de tecnologías para la producción ",
           "Natalidad del hato de 52 % frente a 70 % en hatos con inseminación artificial; el 92 % usa monta natural con "
           "toros criollos (encuesta a 300 productores, 2026).",
           ["Tecnologia inadecuada e inaccesible en cultivos", "Productores con limitadas capacidades para la produccion "]),
          ("Inadecuado nivel de organización de productores ",
           "Solo 72 de los 300 productores (24 %) integran la asociación AGACH, que no lleva registros del hato ni compra "
           "insumos en conjunto.",
           ["Productores con inadecuada organización y formalizados",
            "Productores limitados con conocimiento y capacidades en gestión empresarial"]),
          ("Deficiente cobertura de servicios para el acceso al mercado",
           "El 88 % vende el ganado en pie a intermediarios en la feria de Oxapampa, sin balanza ni información de precios: "
           "S/ 7.80 por kg vivo frente a S/ 9.50 en los camales de Lima.",
           ["Limitado Conocimiento y Acceso a servicios de información de mercados ",
            "Colectivismo inadecuado en la producción y comercialización"])]
CAUSA_DESCARTADA = "Deficiente tratamiento de la post producción "
EFECTO_DIRECTO = ("Baja productividad del cultivo ", "Natalidad del hato de 52 %, 18 puntos menos que en los hatos con inseminación artificial.")
EFECTO_INDIRECTO = ("Migración de los productores  del campo a la ciudad",
                    "El 21 % de los jóvenes del distrito migró a La Merced y Lima entre 2017 y 2025 (INEI).")
MEDIOS = ["Tecnología adecuada y accesibilidad ", "Productores con capacidades para la produccion ",
          "Implementación de BPA y/o Certificaciones ", "Potenciamiento de la Infraestructura y Equipamiento ",
          "Productores organizados y formalizados", "Productores con conocimiento y capacidades en gestión empresarial",
          "Conocimiento y Acceso a servicios de información de mercados ", "Colectivismo en la producción y comercialización"]
# fila del formato, nº de medio, naturaleza (literal), activo (literal), redacción en los documentos
ACCIONES_MEDIOS = [(54, 1, "Adquisicion", "Modulos demostrativos", "Adquisición de módulos demostrativos"),
                   (55, 1, "implementacion", "Paquetes tecnológicos", "Implementación de paquetes tecnológicos"),
                   (57, 2, "implementación", "Capacidades organizacionales ", "Implementación de capacidades organizacionales"),
                   (64, 5, "implementación", "Registro de cooperativas", "Implementación de registro de cooperativas"),
                   (65, 5, "implementación", "Capacidades humanas ", "Implementación de capacidades humanas"),
                   (67, 6, "implementación", "Capacidades en asociatividad empresarial agrícola",
                    "Implementación de capacidades en asociatividad empresarial agrícola"),
                   (68, 6, "implementación", "Capacidades a productores en instrumentos de gestión comercial",
                    "Implementación de capacidades a productores en instrumentos de gestión comercial"),
                   (72, 7, "implementación", "sistema de información de mercados", "Implementación de sistema de información de mercados"),
                   (73, 7, "implementación", "eventos de articulación comercial a nivel nacional e internacional",
                    "Implementación de eventos de articulación comercial a nivel nacional e internacional"),
                   (78, 8, "implementación", "capacidades de la oferta agrícola a mercados",
                    "Implementación de capacidades en adecuación de la oferta agrícola a mercados")]
ALT1_NOMBRE = "Alternativa única: inseminación artificial, módulos demostrativos ganaderos y escuelas de campo"
assert len(ALT1_NOMBRE) <= 99
OPCION_DESCARTADA = "monta natural con reproductores mejorados"  # TRAMPA: se menciona, pero no es una alternativa
# acciones de la alternativa (lista de 23 del formato)
ACC_EXCLUYENTES = ["Adquisición de Modulos demostrativos", "Implementación  de paquetes tecnológicos"]
ACC_INDEPENDIENTES = ["Implementación de sistema de información de mercados",
                      "Implementación de eventos de articulación comercial a nivel nacional e internacional"]
ACC_COMPLEMENTARIAS = ["Implementación de Capacidades humanas", "Implementación de Capacidades organizacionales ",
                       "Implementación de Registro de cooperativas", "Implementación de capacidades en asociatividad empresarial agrícola",
                       "Implementación de capacidades a productores en instrumentos de gestión comercial",
                       "Implementación de capacidades en adecuación de la oferta agrícola a mercados."]

# ------------------------------------------------------------------ 6. horizonte
MESES_EJECUCION = 18
ANIOS_EJECUCION, ANIOS_FUNCIONAMIENTO = 2, 10  # 18 meses: para el horizonte se redondea al año (instructivo, sección 6)

# ------------------------------------------------------------------ 7. brecha (informe 01, taller 05)
SERVICIO_DEFINICION = ("El servicio de apoyo al desarrollo productivo agropecuario comprende la asistencia técnica en el predio "
                       "(incluida la inseminación artificial), la capacitación en escuelas de campo ganaderas y la gestión del "
                       "conocimiento para los criadores de ganado vacuno del distrito de Chontabamba, a cargo de la Agencia "
                       "Agraria Oxapampa.")
DEMANDA_SUPUESTOS = ("Población demandante: 300 productores de ganado vacuno empadronados en 2026 en 6 centros poblados; se "
                     "mantiene constante en el horizonte porque no hay nuevas áreas de pastos. Fuente: padrón ganadero de la "
                     "Dirección Regional de Agricultura Pasco.")
OFERTA_SUPUESTOS = ("La oferta optimizada asume 2 técnicos pecuarios, 200 días de campo al año y 2 visitas anuales por productor. "
                    "Fuente: partes de campo de la Agencia Agraria Oxapampa, 2021 a 2025.")

# ------------------------------------------------------------------ 8. análisis técnico (taller 05)
TAMANO = ("El tamaño lo condiciona la brecha: 300 productores con 3 600 cabezas en 6 centros poblados. Se prevé un módulo "
          "demostrativo por centro poblado (todos superan los 30 productores), 36 escuelas de campo ganaderas en grupos de "
          "25 productores y 2 400 servicios de inseminación artificial en 15 meses.")
LOCALIZACION = ("Los módulos se instalan en predios comunales cedidos en uso en Chontabamba, Nueva Berna, La Florida, Gramazú, "
                "Pampa Hermosa y Marquizo, con acceso por trocha carrozable; el banco de semen y la sede del servicio están "
                "en la Agencia Agraria, en la ciudad de Oxapampa.")
# proceso, factor, activo, tipo de tecnología, factores condicionantes (lista del formato), sustento
TECNOLOGIAS = [("Asistencia Técnica", "Equipo", "equipo para inseminación artificial", "Inseminación artificial con semen congelado",
                ["Especificaciones técnicas", "Entrenamiento que brindará el proveedor", "Grado de dependencia del proveedor"],
                "Preñez de 60 % al primer servicio a celo detectado; validada por el INIA en la selva alta"),
               ("Asistencia Técnica", "Equipo", "Tanque de nitrógeno", "Criopreservación en tanques de 35 litros",
                ["Especificaciones técnicas", "Garantía del servicio de mantenimiento a los equipos"],
                "Autonomía de 120 días; la recarga de nitrógeno llega de Lima cada 90 días"),
               ("Asistencia Técnica", "Infraestructura", "Cercos", "Cerco eléctrico con energizador solar",
                ["Condiciones climáticas y físicas", "Disponibilidad de recursos", "Seguridad industrial y riesgos ambientales asociados"],
                "Permite 12 potreros por módulo y 35 días de descanso del pasto; no depende de la red eléctrica"),
               ("Capacitación", "Equipo", "Módulos demostrativos", "Módulo de pastoreo rotacional con manga de manejo",
                ["Condiciones climáticas y físicas", "Disponibilidad de recursos"],
                "Sube la carga de 1.5 a 2.5 cabezas por hectárea sin ampliar la frontera de pastos")]
MEDIDAS_RIESGO = ("Los módulos se ubican fuera de las fajas marginales y de la quebrada Gramazú; las mangas y los pediluvios "
                  "llevan piso de concreto con drenaje, y la inseminación se programa de abril a octubre, fuera de los meses "
                  "de lluvias intensas.")
# 8.05: tamaño, localización, tecnología, resultado, resumen, documentos
RESUMEN_ALT1 = ("300 productores (3 600 cabezas) en 6 centros poblados; 6 módulos, 36 escuelas de campo y 2 400 servicios de "
                "inseminación",
                "Módulos en predios comunales cedidos en uso en los 6 centros poblados; banco de semen en Oxapampa",
                "Inseminación artificial con semen congelado",  # el formato la elige de las tecnologías de 8.03
                "Alternativa única: costo directo de S/ 8,100 por productor y VAN social positivo",
                "Módulos de pastoreo rotacional, kits y tanques para inseminar y escuelas de campo ganaderas",
                "Informe técnico N° 027-2026-GRP/DRA-AAO y padrón ganadero")
assert len(RESUMEN_ALT1[4]) <= 100 and len(RESUMEN_ALT1[5]) <= 79 and RESUMEN_ALT1[2] == TECNOLOGIAS[0][3]
# topes de texto del formato (caracteres) en los datos que se copian tal cual
assert all(len(t[5]) <= 100 for t in TECNOLOGIAS) and len(MEDIDAS_RIESGO) <= 400 and len(ACCION_OPTIMIZACION) <= 59
assert all(len(x) <= 119 for inv in INVOLUCRADOS for x in inv[2:]) and all(len(s_[2]) <= 100 and len(s_[3]) <= 59 for s_ in SUELOS)
assert all(len(v[0]) <= 59 for v in VIAS) and all(len(x[0]) <= 29 for x in SERVICIOS + RECURSOS) and len(FUENTE_CLIMA) <= 29
assert len(FUENTE_CROQUIS) <= 59 and len(FUENTE_POTENCIALIDAD) <= 59 and len(PLAN_OPERATIVO) <= 99
assert all(m is None or (len(m[2]) <= 49 and len(m[7]) <= 59 and len(m[8]) <= 39) for m in MANTENIMIENTO_UP)
# Metas físicas y costos unitarios directos: naturaleza, activo (literal de la lista de 8.06), unidad, cantidad,
# dimensión física en metros (solo los activos de infraestructura), costo unitario.
# OJO: en los activos de infraestructura el formato multiplica el costo unitario por la DIMENSIÓN (metros), no por
# la cantidad: el costo unitario de cercos y pediluvios es por metro.
TANGIBLES = [("Adquisicion", "Módulos demostrativos", "Nro de equipos", 6, None, 105000),
             ("Adquisicion", "Cercos", "Nro de estructuras", 6, 7200, 28),
             ("Adquisicion", "Pediluvios", "Nro de estructuras", 6, 18, 1500),
             ("Adquisicion", "equipo para inseminación artificial", "Nro de equipos", 12, None, 6500),
             ("Adquisicion", "Tanque de nitrógeno", "Nro de equipos", 8, None, 4800),
             ("Adquisicion", "Equipo de capacitación", "Nro de equipos", 4, None, 15000),
             ("Adquisicion", "motos", "Nro de motos", 4, None, 9750)]
INTANGIBLES = [("Implementación", "Capacidad humana", "Nro de capacitaciones", 36, None, 28000),
               ("Implementación", "Capacidad organizacional", "Nro de capacitaciones", 12, None, 14500),
               ("Implementación", "Capacidad de articulación", "Nro de capacitaciones", 6, None, 29000)]
FACTOR_META = {"Módulos demostrativos": "Equipos", "Cercos": "Infraestructura", "Pediluvios": "Infraestructura",
               "equipo para inseminación artificial": "Equipos", "Tanque de nitrógeno": "Equipos", "Equipo de capacitación": "Equipos",
               "motos": "Vehiculos", "Capacidad humana": "Intangibles", "Capacidad organizacional": "Intangibles",
               "Capacidad de articulación": "Intangibles"}
NOMBRE_META = {"equipo para inseminación artificial": "Equipo para inseminación artificial (kit)", "motos": "Motos"}
DETALLE_ACCION = {"Módulos demostrativos": "potreros de pasto mejorado, manga de manejo, bebederos y cobertizo; uno por centro poblado",
                  "Cercos": "cerco eléctrico con energizador solar: 1 200 metros por módulo (7 200 metros en total)",
                  "Pediluvios": "pediluvio de concreto de 3 metros en el ingreso de cada módulo (18 metros en total)",
                  "equipo para inseminación artificial": "pistola, termo descongelador, cortador de pajillas y fundas; 2 por centro poblado",
                  "Tanque de nitrógeno": "tanque de 35 litros: 6 en los centros poblados y 2 en el banco de semen",
                  "Equipo de capacitación": "laptop, proyector, balanza ganadera portátil y cinta bovinométrica",
                  "motos": "motocicletas de 150 cc para los inseminadores",
                  "Capacidad humana": "escuelas de campo ganaderas con asistencia técnica y servicio de inseminación (cada una, un grupo de 25)",
                  "Capacidad organizacional": "talleres de organización, registro de la cooperativa e instrumentos de gestión comercial",
                  "Capacidad de articulación": "sistema de información de precios, 2 ferias ganaderas y 3 ruedas de negocios"}
KIT_UNITARIO_DICE = 5600  # FE DE ERRATAS (08) sobre el presupuesto 03: el costo unitario del kit es 6 500
# Costos indirectos por bloque (gastos generales, utilidad, IGV). Administración directa: la utilidad es CERO
# (el formato necesita el 0 escrito: no suma los indirectos si la celda de utilidad queda vacía).
INDIRECTOS = {"tangibles": (23700, 0, 30000), "intangibles": (51360, 0, 30000)}
OTROS = {"Gestión del proyecto": 40000, "Expediente técnico": 47440, "Supervisión": 35000, "Liquidación": 12500}
APORTE_BENEFICIARIOS = 54000  # mano de obra no calificada y postes para los cercos, valorizados (acta 07)


def costos():
    """Costos de la alternativa con las fórmulas del formato: directo (unitario × cantidad, o × dimensión si el
    activo es de infraestructura), indirecto por bloque, otros y total; y el costo de cada acción con su parte de
    los indirectos (lo que va en el cronograma y en los costos sociales)."""
    r = {"acciones": []}
    for bloque, filas in (("tangibles", TANGIBLES), ("intangibles", INTANGIBLES)):
        directos = [(f[4] if FACTOR_META[f[1]] == "Infraestructura" else f[3]) * f[5] for f in filas]
        directo, ind = sum(directos), sum(INDIRECTOS[bloque])
        r[bloque] = {"directo": directo, "indirecto": ind, "total": directo + ind}
        for f, d in zip(filas, directos):
            con = d + d * ind / directo
            assert abs(con - round(con)) < 1e-6, (f[1], con)
            r["acciones"].append({"naturaleza": f[0], "activo": f[1], "unidad": f[2], "cantidad": f[3], "dimension": f[4],
                                  "unitario": f[5], "directo": d, "con_indirectos": round(con), "bloque": bloque,
                                  "factor": FACTOR_META[f[1]], "nombre": NOMBRE_META.get(f[1], f[1])})
    r["directo"] = r["tangibles"]["directo"] + r["intangibles"]["directo"]
    r["indirecto"] = r["tangibles"]["indirecto"] + r["intangibles"]["indirecto"]
    r["otros"] = sum(OTROS.values())
    r["total"] = r["directo"] + r["indirecto"] + r["otros"]
    return r


ALT = costos()
TOTAL = ALT["total"]
assert TOTAL == 2700000 and ALT["directo"] == 2430000, (TOTAL, ALT["directo"])
ACCION = {a["activo"]: a for a in ALT["acciones"]}
# reglas de la FTE (las revisa la ficha): tope de 675 UIT, estructura 90/5/5, módulos <= 30 % y 1.5 UIT por productor
assert TOTAL <= TOPE_UIT * UIT and 89.5 <= 100 * ALT["directo"] / TOTAL <= 90.5
assert ACCION["Módulos demostrativos"]["con_indirectos"] / TOTAL <= 0.30 and ALT["directo"] / PRODUCTORES <= 1.5 * UIT
assert ACCION["Módulos demostrativos"]["cantidad"] <= sum(1 for l in LOCALIDADES if l[2] >= 30)
COMPONENTES = [("Componente 1 (medio 1): tecnología adecuada y accesible (módulos, cercos, pediluvios, equipos y motos)", ALT["tangibles"]["directo"]),
               ("Componente 2 (medio 2): productores con capacidades (capacidad humana)", ACCION["Capacidad humana"]["directo"]),
               ("Componente 3 (medios 5 y 6): productores organizados y con gestión empresarial (capacidad organizacional)", ACCION["Capacidad organizacional"]["directo"]),
               ("Componente 4 (medios 7 y 8): acceso a información y articulación al mercado (capacidad de articulación)", ACCION["Capacidad de articulación"]["directo"])]
assert sum(c for _, c in COMPONENTES) == ALT["directo"]

# ------------------------------------------------------------------ 9. gestión
ANIOS_PLAN, MESES_PLAN = 1, 6  # la fase de ejecución dura 1 año y 6 meses
DCA, ADM, AAO = "Dirección de Competitividad Agraria", "Oficina de Administración de la DRA Pasco", "Agencia Agraria Oxapampa"
# fila del formato (alt 1), bloque, actividad, inicio, fin, órgano responsable. Administración directa: el expediente
# técnico y la supervisión no se contratan, así que sus procesos de selección NO aplican (quedan vacíos).
PLAN = [(26, "Expediente técnico", "Elaboración del expediente técnico", "04/01/2027", "31/03/2027", DCA),
        (33, "Supervisión", "Supervisión del proyecto (inspector designado)", "01/04/2027", "30/06/2028", DCA),
        (35, "Ejecución", "Proceso de selección", "01/04/2027", "16/04/2027", ADM),
        (36, "Ejecución", "Convocatoria", "19/04/2027", "30/04/2027", ADM),
        (37, "Ejecución", "Integración de bases", "03/05/2027", "07/05/2027", ADM),
        (38, "Ejecución", "Buena pro", "10/05/2027", "14/05/2027", ADM),
        (39, "Ejecución", "Suscripción del contrato", "17/05/2027", "21/05/2027", ADM),
        (40, "Ejecución", "Ejecución contractual de módulos, cercos, pediluvios y equipos (infraestructura)", "24/05/2027", "31/12/2027", AAO),
        (41, "Ejecución", "Intangibles (escuelas de campo, asistencia técnica y articulación)", "01/04/2027", "31/05/2028", AAO),
        (42, "Ejecución", "Informe de desempeño", "01/06/2028", "09/06/2028", AAO),
        (43, "Ejecución", "Recepción", "12/06/2028", "16/06/2028", AAO),
        (44, "Ejecución", "Liquidación física y financiera", "19/06/2028", "28/06/2028", DCA),
        (45, "Ejecución", "Transferencia", "29/06/2028", "30/06/2028", AAO)]
assert all(len(p_[5]) <= 49 for p_ in PLAN)
PLAN_NO_APLICA = {"Expediente técnico": (21, 22, 23, 24, 25), "Supervisión": (28, 29, 30, 31, 32)}
PLAN_ETAPAS = ("Proceso de selección", "Convocatoria", "Integración de bases", "Buena pro", "Suscripción del contrato")
MODALIDAD = "Administración directa"
# Condiciones previas (9.03): fila del formato, fase, condición, estado situacional (taller 05)
CONDICIONES = [(190, "Formulación y evaluación", "Saneamiento técnico legal", "6 actas de cesión en uso firmadas"),
               (199, "Ejecución", "Cumplimiento de permisos y autorizaciones", "Autorización sanitaria del SENASA en trámite")]
assert all(len(c[3]) <= 49 for c in CONDICIONES)
# Solo en el escaneado 07
FUENTE_FINANCIAMIENTO = "Recursos ordinarios"
OPERADOR = "Agencia Agraria Oxapampa de la Dirección Regional de Agricultura Pasco"
RESOLUCION = "Resolución Ejecutiva Regional N° 0412-2026-G.R.P./GOB"
ACTA = "Acta de Compromisos N° 005-2026-GRP/DRA-AAO"

# ------------------------------------------------------------------ 10. sostenibilidad
SOSTENIBILIDAD = [("Órgano técnico responsable de la operación y mantenimiento",
                   "Área de Desarrollo Pecuario de la Agencia Agraria Oxapampa", "ROF de la DRA Pasco, 2022"),
                  ("Disponibilidad oportuna de recursos",
                   "S/ 139,000 anuales comprometidos desde 2028 en la genérica 2.3 bienes y servicios", ACTA),
                  ("Arreglos institucionales",
                   "Acta de compromisos y convenio con la asociación AGACH para el cobro de S/ 35 por servicio de inseminación", ACTA),
                  ("Capacidad de gestión del operador",
                   "La Agencia ejecutó 2 proyectos ganaderos entre 2019 y 2024 y cuenta con 2 técnicos pecuarios nombrados",
                   "Memoria anual 2025 de la DRA Pasco")]
# tipo (lista del formato), descripción, probabilidad, impacto, mitigación
RIESGOS = [("Operacionales", "Desabastecimiento de nitrógeno líquido por cierre de la carretera", "Media", "Alto",
            "Reserva de nitrógeno para 60 días y dos proveedores"),
           ("Ambiental", "Lluvias intensas que impiden el acceso a los potreros", "Alta", "Medio",
            "Calendario de inseminación en la época seca"),
           ("Social", "Desconfianza de los productores en la inseminación artificial", "Media", "Medio",
            "Días de campo con productores líderes"),
           ("Administrativos", "Demora en las compras por administración directa", "Media", "Medio",
            "Plan de adquisiciones aprobado antes del inicio")]

# ------------------------------------------------------------------ 11. cronogramas y O&M
INICIO_CRONOGRAMA = "01/01/2027"  # enero de 2027: el trimestre 1 es el del expediente técnico
INICIO_COMPRAS = "24/05/2027"  # TRAMPA: inicio de la ejecución contractual, no del cronograma
TIPO_PERIODO, N_PERIODOS = "Trimestre", 6
# % de avance por trimestre de cada acción (metas físicas); el cronograma financiero reparte con esos mismos
# porcentajes el costo de la acción con sus indirectos
AVANCE = {"Módulos demostrativos": (0, 0.40, 0.40, 0.20, 0, 0), "Cercos": (0, 0, 0.50, 0.50, 0, 0), "Pediluvios": (0, 0, 1.0, 0, 0, 0),
          "equipo para inseminación artificial": (0, 1.0, 0, 0, 0, 0), "Tanque de nitrógeno": (0, 1.0, 0, 0, 0, 0),
          "Equipo de capacitación": (0, 1.0, 0, 0, 0, 0), "motos": (0, 0.50, 0.50, 0, 0, 0),
          "Capacidad humana": (0, 0.10, 0.20, 0.25, 0.25, 0.20), "Capacidad organizacional": (0, 0, 0.25, 0.25, 0.25, 0.25),
          "Capacidad de articulación": (0, 0, 0, 0.30, 0.30, 0.40)}
CRONOGRAMA = {}
for _a in ALT["acciones"]:
    _m = [_a["con_indirectos"] * p for p in AVANCE[_a["activo"]]]
    assert abs(sum(AVANCE[_a["activo"]]) - 1) < 1e-9 and all(abs(x - round(x)) < 1e-6 for x in _m), _a["activo"]
    CRONOGRAMA[_a["activo"]] = tuple(round(x) for x in _m)
    assert sum(CRONOGRAMA[_a["activo"]]) == _a["con_indirectos"]
CRONOGRAMA_OTROS = {"Gestión del proyecto": (5000, 7000, 7000, 7000, 7000, 7000), "Expediente técnico": (47440, 0, 0, 0, 0, 0),
                    "Supervisión": (0, 7000, 7000, 7000, 7000, 7000), "Liquidación": (0, 0, 0, 0, 0, 12500)}
for _k, _v in CRONOGRAMA_OTROS.items():
    assert sum(_v) == OTROS[_k]
PERIODOS = [sum(v[i] for v in CRONOGRAMA.values()) + sum(v[i] for v in CRONOGRAMA_OTROS.values()) for i in range(N_PERIODOS)]
assert sum(PERIODOS) == TOTAL

INICIO_OPERACION = "01/07/2028"
# O&M anual constante en los 10 años: personal, bienes, servicios, otros (mantenimiento) y actividades (operación)
OM_SIN = {"Personal": 42000, "Bienes": 6000, "Servicios": 4000, "Otros": 2000, "Actividades": 15000}
OM_CON = {"Personal": 66000, "Bienes": 24000, "Servicios": 9000, "Otros": 4000, "Actividades": 36000}
assert sum(OM_CON.values()) == 139000

# ------------------------------------------------------------------ 12. evaluación social
# Valor neto de la producción (hoja Pecuaria): sin y con proyecto. Cabezas por PRODUCTOR, no el hato del distrito.
VNP = {"sin": {"productores": PRODUCTORES, "cabezas": CABEZAS_POR_PRODUCTOR, "saca": 0.16, "costo": 180, "precio": 2300, "natalidad": 0.52},
       "con": {"productores": PRODUCTORES, "cabezas": 14, "saca": 0.22, "costo": 215, "precio": 2300, "natalidad": 0.70}}
CABEZAS_CON = PRODUCTORES * VNP["con"]["cabezas"]  # 4 200: el hato con proyecto, NO va en ninguna celda


def vnp(s):
    v = VNP[s]
    vbp = v["productores"] * v["cabezas"] * v["saca"] * v["precio"]  # =C7*C19*C31*C55
    ct = v["productores"] * v["cabezas"] * v["costo"]  # =C7*C19*C43
    return round(vbp, 2), round(ct, 2), round(vbp - ct, 2)


BENEFICIO_ANUAL = round(vnp("con")[2] - vnp("sin")[2], 2)  # 545 400 cada año, del 1 al 10
# Factores de corrección del Anexo 11 para la SELVA (Oxapampa es selva alta, aunque Pasco suele asociarse a la
# sierra) y gasolina de 90 octanos; y composición del costo de cada acción
FC = {"nt": 1 / 1.18, "t": 1.08, "cal": 0.82, "semi": 0.61, "nocal": 0.50, "comb": 0.626}
FC_SIERRA = {"cal": 0.79, "semi": 0.60, "nocal": 0.42, "comb": 0.735}  # TRAMPA: no son los de este proyecto
FC_ROTULO = {"nt": "Insumo no transable", "t": "Insumo transable", "cal": "Mano de obra calificada",
             "semi": "Mano de obra semicalificada", "nocal": "Mano de obra no calificada", "comb": "Combustibles"}
COMPOSICION = {"Módulos demostrativos": {"nt": 0.50, "t": 0.20, "cal": 0.10, "nocal": 0.20},
               "Cercos": {"nt": 0.45, "t": 0.20, "semi": 0.15, "nocal": 0.20},
               "Pediluvios": {"nt": 0.60, "semi": 0.20, "nocal": 0.20},
               "equipo para inseminación artificial": {"t": 1.0},
               "Tanque de nitrógeno": {"t": 1.0},
               "Equipo de capacitación": {"nt": 0.30, "t": 0.70},
               "motos": {"t": 1.0},
               "Capacidad humana": {"nt": 0.15, "cal": 0.70, "semi": 0.10, "comb": 0.05},
               "Capacidad organizacional": {"nt": 0.25, "cal": 0.75},
               "Capacidad de articulación": {"nt": 0.55, "cal": 0.40, "comb": 0.05}}
# O&M incremental: el personal es 60 % calificado (zootecnista) y 40 % semicalificado (inseminadores)
COMPOSICION_OM = {"Personal": {"cal": 0.60, "semi": 0.40}, "Bienes": {"nt": 0.30, "t": 0.70}, "Servicios": {"nt": 1.0},
                  "Otros": {"nt": 1.0}, "Actividades": {"nt": 0.50, "cal": 0.30, "comb": 0.20}}
for _c in list(COMPOSICION.values()) + list(COMPOSICION_OM.values()):
    assert abs(sum(_c.values()) - 1) < 1e-9


def van(tasa, flujo):
    return sum(f / (1 + tasa) ** t for t, f in enumerate(flujo))


def tir(flujo):
    a, b = -0.9, 10.0
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if van(m, flujo) > 0 else (a, m)
    return (a + b) / 2


def evaluacion():
    """Flujo a precios sociales como lo arma el formato: =VNA(8%; años 1 a 10) + año 0 y =TIR(años 0 a 10). El
    formato toma el O&M incremental del año 1 y lo repite en los 10 años."""
    inversion = sum(a["con_indirectos"] * sum(p * FC[k] for k, p in COMPOSICION[a["activo"]].items()) for a in ALT["acciones"])
    inversion += ALT["otros"] / 1.18
    incremental = {k: OM_CON[k] - OM_SIN[k] for k in OM_SIN}
    om = sum(incremental[k] * sum(p * FC[c] for c, p in COMPOSICION_OM[k].items()) for k in OM_SIN)
    flujo = [-inversion] + [BENEFICIO_ANUAL - om] * ANIOS_FUNCIONAMIENTO
    return {"inversion_social": round(inversion, 2), "om_social": round(om, 2), "om_mercado": sum(incremental.values()),
            "flujo": flujo, "van": round(van(TSD, flujo), 2), "tir": round(tir(flujo), 4),
            # sin redondear: las celdas con fórmula de la ficha se comparan con 1e-6 de tolerancia
            "van_x": van(TSD, flujo), "tir_x": tir(flujo), "inversion_social_x": inversion}


EVAL = evaluacion()

# ------------------------------------------------------------------ 13. marco lógico y anexos
MARCO = {"fin_medio": "Encuesta de ingresos a las familias ganaderas, línea de base y evaluación ex post",
         "fin_supuesto": "El precio del ganado en pie se mantiene sobre S/ 7.00 por kg vivo",
         "proposito_indicador": "300 productores de ganado vacuno acceden al servicio de asistencia técnica e inseminación artificial al mes 18 de ejecución",
         "proposito_medio": "Padrón de productores asistidos y registros de servicios de inseminación de la Agencia Agraria Oxapampa",
         "proposito_supuesto": "Los productores detectan el celo a tiempo y solicitan el servicio de inseminación",
         # componentes = medios fundamentales con acciones: nº de medio, indicador, medio de verificación
         "componentes": [(1, "6 módulos demostrativos con cercos y pediluvios en operación al mes 12", "Actas de entrega de los módulos"),
                         (2, "300 productores capacitados en 36 escuelas de campo al mes 17", "Listas de asistencia de las escuelas de campo"),
                         (5, "1 cooperativa ganadera inscrita en registros públicos al mes 18", "Partida registral de la SUNARP"),
                         (6, "12 talleres de gestión empresarial concluidos al mes 18", "Informes de los talleres con registro fotográfico"),
                         (7, "1 sistema de información de precios en uso por 200 productores al mes 15", "Reporte de usuarios del sistema de precios"),
                         (8, "3 ruedas de negocios y 2 ferias ganaderas realizadas al mes 18", "Actas de las ruedas de negocios y de las ferias")],
         "componentes_supuesto": "Los productores asisten a las escuelas de campo y aplican lo aprendido en sus predios",
         "acciones_medio": "Informes mensuales del inspector y actas de recepción de los bienes",
         "acciones_supuesto": "Los proveedores entregan los bienes en los plazos contratados"}
# Representante de los beneficiarios (acta 07). No tiene correo electrónico: esa celda queda vacía.
BENEFICIARIO = {"nombre": "Rigoberto", "apellido": "Schuler Camavilca", "dni": "04327816", "celular": "964 555 021",
                "organizacion": "Asociación de Ganaderos de Chontabamba (AGACH)", "cargo": "presidente"}
# Otros directivos que firman el acta: NO van en el Anexo 01
OTROS_FIRMANTES = [("Elsa", "Koch Yupari", "04329154", "secretaria"), ("Teófilo", "Ticse Baumann", "04331802", "tesorero")]

# ================================================================== utilidades


def miles(n):
    return f"{n:,.0f}".replace(",", " ")


def soles(n):
    return f"S/ {n:,.2f}"


def pct(p, dec=0):
    return f"{p * 100:.{dec}f} %"


def guion(v):
    return miles(v) if v else "-"


def tabla_verificacion():
    """Cuadre del caso con las reglas de la FTE y las fórmulas del formato."""
    c, e = ALT, EVAL
    modulos = ACCION["Módulos demostrativos"]["con_indirectos"]
    return [f"costo directo {miles(c['directo'])} + indirectos {miles(c['indirecto'])} + otros {miles(c['otros'])} = total {miles(c['total'])} "
            f"({c['total'] / UIT:.1f} UIT; tope {TOPE_UIT} UIT = {miles(TOPE_UIT * UIT)})",
            f"estructura {pct(c['directo'] / c['total'], 2)} / {pct(c['indirecto'] / c['total'], 2)} / {pct(c['otros'] / c['total'], 2)} (regla 90/5/5)",
            f"módulos demostrativos con sus indirectos {miles(modulos)} = {pct(modulos / c['total'], 1)} del costo total (máximo 30 %); "
            f"{ACCION['Módulos demostrativos']['cantidad']} módulos en {len(LOCALIDADES)} centros poblados (mínimo por CP: {min(l[2] for l in LOCALIDADES)} productores)",
            f"costo directo por productor {miles(c['directo'] / PRODUCTORES)} = {c['directo'] / PRODUCTORES / UIT:.2f} UIT (referencia 1.5 UIT = {miles(1.5 * UIT)})",
            f"infraestructura y equipos {miles(c['tangibles']['directo'])} + {miles(c['tangibles']['indirecto'])} = {miles(c['tangibles']['total'])}; "
            f"intangibles {miles(c['intangibles']['directo'])} + {miles(c['intangibles']['indirecto'])} = {miles(c['intangibles']['total'])}",
            f"cercos: 7 200 m x S/ 28 = {miles(ACCION['Cercos']['directo'])}; pediluvios: 18 m x S/ 1 500 = {miles(ACCION['Pediluvios']['directo'])} "
            "(el formato multiplica por la dimensión, no por la cantidad)",
            f"cronograma financiero por trimestre: {', '.join(miles(p) for p in PERIODOS)} = {miles(sum(PERIODOS))}",
            f"aporte de los beneficiarios {miles(APORTE_BENEFICIARIOS)}; financiado con fondos públicos {miles(TOTAL - APORTE_BENEFICIARIOS)}",
            f"VNP sin proyecto {miles(vnp('sin')[2])}; con proyecto {miles(vnp('con')[2])}; beneficio incremental anual {miles(BENEFICIO_ANUAL)}",
            f"inversión a precios sociales {miles(e['inversion_social'])}; O&M incremental {miles(e['om_mercado'])} a precios de mercado y "
            f"{miles(e['om_social'])} a precios sociales por año; VAN (8 %) {miles(e['van'])}; TIR {pct(e['tir'], 2)}",
            f"horizonte: {MESES_EJECUCION} meses de ejecución (se redondea a {ANIOS_EJECUCION} años) + {ANIOS_FUNCIONAMIENTO} de funcionamiento = "
            f"{ANIOS_EJECUCION + ANIOS_FUNCIONAMIENTO}"]


def _importar():
    """Las librerías de documentos solo hacen falta para generar; el esperado importa los datos sin ellas."""
    global openpyxl, Font, PatternFill, Alignment, Document, Cm, Pt, Image, ImageDraw, ImageFilter, ImageFont, Presentation
    global PCm, PPt, colors, A4, ParagraphStyle, getSampleStyleSheet, cm, ImageReader, canvas, Paragraph, SimpleDocTemplate
    global Spacer, Table, TableStyle, estilos
    import openpyxl
    from docx import Document
    from docx.shared import Cm, Pt
    from openpyxl.styles import Alignment, Font, PatternFill
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    from pptx import Presentation
    from pptx.util import Cm as PCm, Pt as PPt
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    estilos = getSampleStyleSheet()


def P(t, s="BodyText"):
    return Paragraph(t.replace("&", "&amp;"), estilos[s])


def tabla(filas, anchos=None, encabezado=True, fuente=8):
    """Tabla del PDF; los textos largos van en párrafos para que se partan en líneas dentro de su celda."""
    celda = ParagraphStyle("celda", parent=estilos["BodyText"], fontSize=fuente, leading=fuente + 1.6)

    def envolver(v, i):
        if not isinstance(v, str) or len(v) <= 14:
            return v
        v = v.replace("&", "&amp;")
        return Paragraph(f"<b>{v}</b>" if encabezado and i == 0 else v, celda)
    filas = [[envolver(v, i) for v in f] for i, f in enumerate(filas)]
    t = Table(filas, colWidths=[a * cm for a in anchos] if anchos else None, repeatRows=1 if encabezado else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), fuente), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
    if encabezado:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe8f1")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(st))
    return t


def pdf(nombre, elementos):
    def pie(c, d):
        c.saveState()
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.red)
        c.drawString(1.5 * cm, 1 * cm, AVISO)
        c.setFillColor(colors.black)
        c.drawRightString(19.5 * cm, 1 * cm, f"Página {d.page}")
        c.restoreState()
    SimpleDocTemplate(str(SALIDA / nombre), pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.5 * cm,
                      bottomMargin=1.6 * cm).build(elementos, onFirstPage=pie, onLaterPages=pie)


def fuente(tam, negrita=False):
    """Fuente TrueType con tildes: carpeta FUENTES_CASO, o por nombre en las fuentes del sistema."""
    nombres = ["DejaVuSans-Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf"] if negrita else ["DejaVuSans.ttf", "arial.ttf", "LiberationSans-Regular.ttf"]
    carpetas = [os.environ["FUENTES_CASO"]] if os.environ.get("FUENTES_CASO") else []
    for n in [str(Path(c) / nombres[0]) for c in carpetas + ["/usr/share/fonts/truetype/dejavu"]] + nombres:
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default(size=tam)


def imagen_tabla(filas, anchos, titulo, escala=2, pie=None, notas=()):
    """Dibuja una tabla como imagen (simula un papelote o un cuadro fotografiado)."""
    alto_f = 28 * escala
    W = sum(anchos) * escala + 20 * escala
    H = (len(filas) + 2 + len(notas) + (1 if pie else 0)) * alto_f + 14 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(13 * escala), fuente(14 * escala, True)
    d.text((10 * escala, 6 * escala), titulo, fill="black", font=fb)
    y = 10 * escala + alto_f
    for i, fila in enumerate(filas):
        x = 10 * escala
        for w, celda in zip(anchos, fila):
            d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala, fill=(223, 232, 241) if i == 0 else None)
            d.text((x + 5 * escala, y + 6 * escala), str(celda), fill="black", font=fb if i == 0 else f)
            x += w * escala
        y += alto_f
    for n in notas:
        d.text((10 * escala, y + 6 * escala), n, fill="black", font=f)
        y += alto_f
    if pie:
        d.text((10 * escala, y + 8 * escala), pie, fill=(200, 30, 30), font=fuente(10 * escala))
    return im


NATURALEZA_TEXTO = {"Adquisicion": "Adquisición", "implementacion": "Implementación", "implementación": "Implementación"}


# ================================================================== 01 informe técnico de formulación (DOCX)

def doc01():
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(1.8)

    def tabla_doc(filas, tam=8):
        t = d.add_table(rows=len(filas), cols=len(filas[0]))
        t.style = "Table Grid"
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                celda = t.cell(i, j)
                celda.text = str(v)
                for p in celda.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(tam)
                        r.font.bold = i == 0
        d.add_paragraph()

    e = EVAL
    d.add_heading("Informe técnico de formulación de la ficha técnica estándar", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_paragraph(f"GOBIERNO REGIONAL DE PASCO – {UF.upper()}. Informe N° 118-2026-GRP/GRDE-UF.")
    d.add_paragraph(f"Nombre del proyecto: {PROYECTO}.")

    d.add_heading("1. Datos generales", 1)
    tabla_doc([["Dato", "Valor"],
               ["Nivel de gobierno de la Unidad Formuladora", "Gobierno regional"],
               ["Entidad", ENTIDAD],
               ["Unidad orgánica a la que pertenece la UF", UF],
               ["Responsable de la Unidad Formuladora", UF_RESPONSABLE],
               ["Tipología del proyecto", "Apoyo al desarrollo productivo agropecuario"],
               ["Naturaleza de intervención", "Mejoramiento"],
               ["Cadena productiva (una sola)", f"{CADENA} de doble propósito (carne y leche)"],
               ["Tipo de proyecto", "Pecuario"],
               ["Indicador de brecha", "Porcentaje de productores agropecuarios sin servicio de asistencia técnica (unidad: productores asistidos)"],
               ["Contribución al cierre de brecha", f"{BRECHA_CONTRIBUCION} productores asistidos: los {PRODUCTORES} que atenderá el proyecto menos los "
                f"{OFERTA_OPTIMIZADA} que ya cubre la oferta optimizada"]])

    d.add_heading("2. Localización", 1)
    d.add_paragraph(f"Área de influencia: los seis centros poblados del distrito de {DISTRITO}, provincia de Oxapampa, departamento de "
                    f"{DEPARTAMENTO}, donde están los predios de los {PRODUCTORES} productores beneficiarios.")
    tabla_doc([["N°", "Departamento", "Provincia", "Distrito", "Centro poblado", "Productores (familias)", "Cabezas de vacuno", "Hectáreas de pasto"]] +
              [[i + 1, DEPARTAMENTO, "Oxapampa", DISTRITO, l[1], l[2], miles(l[2] * CABEZAS_POR_PRODUCTOR), miles(l[2] * HA_POR_PRODUCTOR)]
               for i, l in enumerate(LOCALIDADES)] +
              [["", "", "", "", "Total", PRODUCTORES, miles(CABEZAS), miles(HECTAREAS)]], tam=7.5)
    d.add_paragraph(f"Área de estudio: comprende el área de influencia (los seis centros poblados anteriores) y, además, la ciudad de "
                    f"{SEDE_LOCALIDAD} (centro poblado {SEDE_LOCALIDAD}, distrito de {SEDE_DISTRITO}, provincia de Oxapampa, departamento de "
                    f"{DEPARTAMENTO}), donde funciona la sede de la unidad productora y el banco de semen. En {SEDE_LOCALIDAD} no hay "
                    "beneficiarios del proyecto: son siete localizaciones en el área de estudio y seis en el área de influencia.")
    d.add_paragraph(f"Clima: en la estación meteorológica de la Municipalidad Distrital de {DISTRITO} el equipo formulador registró una "
                    f"humedad relativa media de {HUMEDAD_FORMULADOR} %. Los demás datos del área de estudio están en el informe de la "
                    "Dirección Regional de Agricultura (documento 02).")

    d.add_heading("3. Población afectada", 1)
    d.add_paragraph(f"La población afectada son las {PRODUCTORES} familias criadoras de ganado vacuno, que suman {miles(POB_AFECTADA)} "
                    f"habitantes ({PERSONAS_POR_FAMILIA} personas por familia), todos de ámbito rural. Fuente: padrón ganadero 2026 de la DRA "
                    f"Pasco. El distrito de {DISTRITO} tiene {miles(POB_DISTRITO_INEI)} habitantes, de ámbito urbano-rural (la capital es urbana "
                    "y sus anexos, rurales), según el Censo de Población y Vivienda 2017 del INEI.")

    d.add_heading("4. Problema, causas y efectos", 1)
    d.add_paragraph("Problema central: los productores tienen limitado acceso a los servicios de apoyo para el fortalecimiento de la cadena "
                    "productiva de ganado vacuno. Se analizan TRES causas directas, cada una con dos causas indirectas.")
    tabla_doc([["N°", "Causa directa", "Sustento (evidencias)", "Causas indirectas"]] +
              [[i + 1, cd.strip(), sus, "; ".join(x.strip() for x in ci)] for i, (cd, sus, ci) in enumerate(CAUSAS)], tam=7.5)
    d.add_paragraph(f"La causa «{CAUSA_DESCARTADA.strip().lower()}» se evaluó en el taller y se descartó: el ganado se vende en pie y no "
                    "hay transformación ni beneficio en la zona, por lo que no se analiza en este proyecto.")
    d.add_paragraph(f"Efecto directo: baja productividad de la crianza (en la lista del formato: «{EFECTO_DIRECTO[0].strip()}»). Sustento: "
                    f"{EFECTO_DIRECTO[1]} Efecto indirecto (uno solo): {EFECTO_INDIRECTO[0].replace('  ', ' ').lower()}. Sustento: "
                    f"{EFECTO_INDIRECTO[1]}")

    d.add_heading("5. Objetivo, medios fundamentales y acciones", 1)
    d.add_paragraph("Objetivo central: los productores tienen acceso a los servicios de apoyo para el fortalecimiento de la cadena "
                    "productiva de ganado vacuno. Los medios fundamentales 3 (implementación de BPA y/o certificaciones) y 4 "
                    "(potenciamiento de la infraestructura y equipamiento) corresponden a la causa descartada y no tienen acciones.")
    tabla_doc([["Medio fundamental", "Naturaleza", "Activo sobre el que se actúa"]] +
              [[f"{n}. {MEDIOS[n - 1].strip()}", NATURALEZA_TEXTO[nat], act.strip().rstrip(".")] for _f, n, nat, act, _t in ACCIONES_MEDIOS], tam=7.5)

    d.add_heading("6. Alternativa de solución (única)", 1)
    d.add_paragraph(f"Se plantea una sola alternativa: «{ALT1_NOMBRE}». Sustento de la alternativa única: la inseminación artificial con "
                    f"semen congelado es la única tecnología de mejoramiento genético validada por el INIA para la selva alta; la opción de "
                    f"{OPCION_DESCARTADA} se descartó en el taller por su costo y por el riesgo sanitario, y no constituye una alternativa.")
    tabla_doc([["Tipo de acción", "Acciones de la alternativa única (en este orden)"],
               ["Excluyentes", "; ".join(f"({i + 1}) {a.strip()}" for i, a in enumerate(ACC_EXCLUYENTES))],
               ["Independientes", "; ".join(f"({i + 1}) {a.strip()}" for i, a in enumerate(ACC_INDEPENDIENTES))],
               ["Complementarias", "; ".join(f"({i + 1}) {a.strip()}" for i, a in enumerate(ACC_COMPLEMENTARIAS))]], tam=7.5)

    d.add_heading("7. Horizonte de evaluación", 1)
    d.add_paragraph(f"La fase de ejecución dura {MESES_EJECUCION} meses ({ANIOS_PLAN} año y {MESES_PLAN} meses: de enero de 2027 a junio de "
                    f"2028). Para el horizonte de evaluación el periodo de ejecución se redondea al año, como indica el instructivo: "
                    f"periodo de ejecución del proyecto, {ANIOS_EJECUCION} años; periodo de funcionamiento, {ANIOS_FUNCIONAMIENTO} años. "
                    f"Horizonte de evaluación: {ANIOS_EJECUCION + ANIOS_FUNCIONAMIENTO} años.")

    d.add_heading("8. Servicio y brecha", 1)
    d.add_paragraph(f"Definición y caracterización del servicio: {SERVICIO_DEFINICION}")
    d.add_paragraph(f"Parámetros y supuestos de la demanda: {DEMANDA_SUPUESTOS}")
    d.add_paragraph(f"Parámetros y supuestos de la oferta: {OFERTA_SUPUESTOS} La capacidad actual y la optimizada se presentan en el "
                    "taller (documento 05).")

    d.add_heading("9. Costos y evaluación social (resumen)", 1)
    d.add_paragraph(f"Costo total de inversión a precios de mercado: S/ {miles(TOTAL)} ({TOTAL / UIT:.1f} UIT; UIT 2026 = S/ {miles(UIT)}), "
                    f"por debajo del tope de {TOPE_UIT} UIT (S/ {miles(TOPE_UIT * UIT)}) de la ficha técnica estándar. El costo directo es de "
                    f"S/ {miles(ALT['directo'])}, es decir S/ {miles(ALT['directo'] / PRODUCTORES)} por productor (menos de 1.5 UIT). El "
                    "presupuesto, los cronogramas y los costos de operación y mantenimiento están en el archivo 03.")
    d.add_paragraph(f"Beneficio: incremento del valor neto de la producción pecuaria de los {PRODUCTORES} productores, S/ "
                    f"{miles(BENEFICIO_ANUAL)} por año desde el primer año de funcionamiento (parámetros en el archivo 04). Tasa social de "
                    "descuento: 8 %. Factores de corrección de la selva según el Anexo 11.")
    tabla_doc([["Indicador (a precios sociales)", "Alternativa única"],
               ["Costo de inversión a precios sociales (S/)", miles(e["inversion_social"])],
               ["Valor actual neto, VAN (S/)", miles(e["van"])],
               ["Tasa interna de retorno, TIR", pct(e["tir"], 2)]])

    d.add_heading("10. Marco lógico", 1)
    tabla_doc([["Nivel", "Indicador", "Medio de verificación", "Supuesto"],
               ["Fin", "Incremento del ingreso de las familias criadoras de ganado vacuno", MARCO["fin_medio"], MARCO["fin_supuesto"]],
               ["Propósito", MARCO["proposito_indicador"], MARCO["proposito_medio"], MARCO["proposito_supuesto"]]] +
              [[f"Componente (medio fundamental {n}): {MEDIOS[n - 1].strip()}", ind, mv, MARCO["componentes_supuesto"]]
               for n, ind, mv in MARCO["componentes"]] +
              [["Acciones (todas)", "Los calcula la ficha con el costo de cada acción", MARCO["acciones_medio"], MARCO["acciones_supuesto"]]], tam=7.5)
    d.add_paragraph("Los medios fundamentales 3 y 4 no son componentes del proyecto (no tienen acciones): no llevan indicador. El supuesto "
                    "de los componentes es uno solo, común a los seis.")
    d.add_paragraph(f"Oxapampa, 24 de noviembre de 2026. {UF_RESPONSABLE}, responsable de la Unidad Formuladora.")
    d.save(SALIDA / ARCHIVOS[1])


# ================================================================== 02 informe de la DRA (PDF con texto)

def doc02():
    anios = list(range(2021, 2026))
    produccion = ASISTIDOS[:2] + [ASISTIDOS_2023_DICE] + ASISTIDOS[3:]
    mant = []
    for a, m in zip(ACTIVOS_UP, MANTENIMIENTO_UP):
        mant.append([a[2] if a[2] != "equipo para inseminación artificial" else "Equipo para inseminación artificial",
                     *(["Sin registro", "-", "-", "-", "-", "-", "-", "-"] if m is None else
                       [m[1], m[2], miles(m[3]), m[6], m[4], m[5], m[7] or "Ninguna", m[8]])])
    e = [P("GOBIERNO REGIONAL DE PASCO – DIRECCIÓN REGIONAL DE AGRICULTURA – AGENCIA AGRARIA OXAPAMPA", "Title"),
         P("INFORME N° 027-2026-GRP/DRA-AAO", "Heading2"),
         P("Oxapampa, 9 de octubre de 2026"),
         P(f"Señora {UF_RESPONSABLE}, responsable de la Unidad Formuladora de la {UF} del {ENTIDAD}."),
         P("Asunto: diagnóstico del área de estudio y de la unidad productora para la ficha técnica del proyecto de la cadena "
           "productiva de ganado vacuno en el distrito de Chontabamba."),
         P("1. Suelos de la zona de interés", "Heading3"),
         P(f"Se analizan tres tipos de suelo en las {miles(HECTAREAS)} hectáreas de pastos ({miles(HECTAREAS * 10000)} m2)."),
         tabla([["Tipo de suelo", "Área (m2)", "Descripción", "Fuente de información"]] + [[t, miles(a), ds, f] for t, a, ds, f in SUELOS],
               [3.4, 2.4, 6.8, 5.2]),
         P(f"Fuente del croquis de ubicación de los beneficiarios: {FUENTE_CROQUIS}. Fuente del croquis de potencialidad de la "
           f"crianza: {FUENTE_POTENCIALIDAD}."),
         P("2. Clima", "Heading3"),
         tabla([["Altitud promedio (msnm)", "Temperatura promedio anual (°C)", "Humedad relativa (%)", "Precipitación anual (mm)", "Fuente"],
                [miles(ALTITUD), "sin dato", HUMEDAD_INFORME, miles(PRECIPITACION), FUENTE_CLIMA]], [3.4, 4, 3.2, 3.4, 3.8]),
         P("La estación no reporta la temperatura promedio anual porque el sensor estuvo averiado durante 2025; no se dispone de ese "
           "dato para este informe."),
         P("3. Accesibilidad y dinámica económica", "Heading3"),
         P(ACCESIBILIDAD),
         P("4. Servicios públicos, recursos e insumos y vías", "Heading3"),
         tabla([["Servicio público", "Descripción"]] + [list(s) for s in SERVICIOS], [4.2, 13.6]),
         Spacer(1, 6),
         tabla([["Recurso o insumo disponible", "Descripción"]] + [list(r) for r in RECURSOS], [4.2, 13.6]),
         Spacer(1, 6),
         tabla([["Vía", "Descripción"]] + [list(v) for v in VIAS], [6.6, 11.2]),
         P("5. Peligros en el área de estudio", "Heading3"),
         tabla([PELIGROS[0]] + PELIGROS[1:], [3.6, 2.4, 7.4, 2.2, 2.2]),
         P("Frecuencia e intensidad: Bajo, Medio, Alto o Muy Alto. Los demás peligros de la lista del formato no se evaluaron. La "
           "exposición y la vulnerabilidad de la unidad productora se trabajaron en un papelote (foto adjunta, documento 06)."),
         P(f"Según el padrón municipal de 2025, el distrito de {DISTRITO} tiene {miles(POB_DISTRITO_PADRON)} habitantes."),
         P("6. Unidad productora", "Heading3"),
         P(f"La unidad productora del servicio es la {UP_SEDE} (tipo de unidad productora: Dirección Regional de Agricultura; "
           f"departamento: {DEPARTAMENTO}; agencia agraria: Agencia Agraria Oxapampa). Tiene una sola sede: centro poblado "
           f"{SEDE_LOCALIDAD}, distrito de {SEDE_DISTRITO}, provincia de Oxapampa, departamento de {DEPARTAMENTO}. No se cuenta con las "
           "coordenadas geográficas del local."),
         tabla([["Proceso de producción del servicio", "Situación actual"]] + [[k, v] for k, v in PROCESOS.items()], [4.6, 13.2]),
         P("Activos de la unidad productora (5):"),
         tabla([["N°", "Proceso", "Tipo de factor productivo", "Activo", "¿Cumple estándares?", "Estado situacional", "Acción correctiva"]] +
               [[i + 1, a[0], a[1], a[2] if a[2] != "equipo para inseminación artificial" else "Equipo para inseminación artificial", *a[3:]]
                for i, a in enumerate(ACTIVOS_UP)], [0.8, 2.4, 2.2, 3, 1.9, 4.3, 3.2], fuente=7),
         P("No hay norma técnica específica para estos activos."),
         P(f"¿Se dispone de un plan operativo aprobado? Sí: {PLAN_OPERATIVO}."),
         P("Prácticas de mantenimiento de los cuatro primeros activos (en el mismo orden del cuadro anterior):"),
         tabla([["Activo", "Último mantenimiento", "Acciones realizadas", "Costo (S/)", "Tipo", "¿Fondos este año?", "¿Materiales y personal?",
                 "Restricciones", "Órgano responsable"]] + mant, [2.4, 2.0, 2.7, 1.4, 1.6, 1.5, 1.8, 2.2, 2.2], fuente=6.5),
         P("Producción del servicio en los últimos cinco años:"),
         tabla([["Año"] + anios, ["Productores asistidos por la Agencia Agraria (partes de campo)"] + produccion], [7.8, 2, 2, 2, 2, 2]),
         P("Es cuanto se informa para los fines pertinentes. Atentamente, Ing. Zoot. Wilmer Yupari Schmidt, director de la Agencia "
           "Agraria Oxapampa.")]
    pdf(ARCHIVOS[2], e)


# ================================================================== 03 presupuesto, cronogramas y O&M (XLSX)

def doc03():
    wb = openpyxl.Workbook()
    negrita, relleno = Font(bold=True), PatternFill("solid", fgColor="DFE8F1")

    def hoja(ws, titulo, filas, anchos, notas=()):
        ws["A1"] = titulo
        ws["A1"].font = Font(bold=True, size=12)
        ws["A2"] = AVISO
        ws["A2"].font = Font(color="C00000", size=8)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                c = ws.cell(row=4 + i, column=1 + j, value=v)
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if i == 0:
                    c.font, c.fill = negrita, relleno
        for n, nota in enumerate(notas):
            ws.cell(row=6 + len(filas) + n, column=1, value=nota)
        for j, a in enumerate(anchos):
            ws.column_dimensions[chr(65 + j)].width = a

    acciones = ALT["acciones"]
    ws = wb.active
    ws.title = "Metas físicas"
    hoja(ws, "Metas físicas de la alternativa única",
         [["N°", "Naturaleza de la acción", "Activo", "Factor de producción", "Unidad de medida", "Cantidad", "Dimensión física (metros)", "Detalle"]] +
         [[i + 1, NATURALEZA_TEXTO.get(a["naturaleza"], a["naturaleza"]), a["nombre"], a["factor"], a["unidad"], a["cantidad"],
           a["dimension"] if a["dimension"] else "", DETALLE_ACCION[a["activo"]]] for i, a in enumerate(acciones)],
         [5, 18, 36, 18, 20, 10, 16, 80],
         ["Solo los activos de infraestructura (cercos y pediluvios) tienen dimensión física, en metros lineales."])

    ws = wb.create_sheet("Presupuesto")
    t, n = ALT["tangibles"], ALT["intangibles"]
    filas = [["Bloque", "Activo", "Unidad del costo unitario", "Cantidad o metros", "Costo unitario directo (S/)", "Costo directo (S/)"]]
    for a in acciones:
        infra = a["factor"] == "Infraestructura"
        unit = KIT_UNITARIO_DICE if a["activo"] == "equipo para inseminación artificial" else a["unitario"]
        filas.append(["Infraestructura y equipos" if a["bloque"] == "tangibles" else "Intangibles", a["nombre"],
                      "S/ por metro" if infra else "S/ por unidad", a["dimension"] if infra else a["cantidad"], unit, a["directo"]])
    filas += [[""] * 6, ["Concepto", "Infraestructura y equipos (S/)", "Intangibles (S/)", "Total (S/)", "", ""],
              ["Subtotal de costo directo", t["directo"], n["directo"], ALT["directo"], "", ""]]
    for i, rotulo in enumerate(("Gastos generales", "Utilidad", "Impuesto general a las ventas (IGV)")):
        filas.append([rotulo, INDIRECTOS["tangibles"][i], INDIRECTOS["intangibles"][i], INDIRECTOS["tangibles"][i] + INDIRECTOS["intangibles"][i], "", ""])
    filas += [["Subtotal de costos indirectos", t["indirecto"], n["indirecto"], ALT["indirecto"], "", ""],
              ["Costo total del bloque", t["total"], n["total"], t["total"] + n["total"], "", ""], [""] * 6,
              ["Otros costos", "Monto (S/)", "", "", "", ""]] + [[k, v, "", "", "", ""] for k, v in OTROS.items()] + \
             [["Subtotal de otros costos", ALT["otros"], "", "", "", ""], ["COSTO TOTAL DE INVERSIÓN", TOTAL, "", "", "", ""]]
    hoja(ws, "Presupuesto de inversión a precios de mercado – alternativa única", filas, [40, 44, 26, 20, 26, 22],
         ["Los costos unitarios son directos: no incluyen gastos generales ni IGV, que se presentan aparte por bloque.",
          "Modalidad de ejecución: administración directa. Por eso la utilidad es cero (S/ 0) en los dos bloques.",
          "En cercos y pediluvios el costo unitario es por metro lineal y se multiplica por los metros, no por el número de estructuras."])

    ws = wb.create_sheet("Anexo 02")
    g = [INDIRECTOS["tangibles"][i] + INDIRECTOS["intangibles"][i] for i in range(3)]
    hoja(ws, "Costos por componente (Anexo 02 de la FTE)",
         [["Concepto", "Costo (S/)"]] + [[nom, v] for nom, v in COMPONENTES] +
         [["Total de costos directos (A)", ALT["directo"]], ["Gastos generales", g[0]], ["Utilidad", g[1]],
          ["Impuesto general a las ventas (IGV)", g[2]], ["Total de costos indirectos (B)", ALT["indirecto"]]] +
         [[k, v] for k, v in OTROS.items()] + [["Otros costos (C)", ALT["otros"]], ["Costo total de inversión (A) + (B) + (C)", TOTAL]], [84, 18])

    trimestres = [f"Trimestre {i + 1}" for i in range(N_PERIODOS)]
    ws = wb.create_sheet("Cronograma financiero")
    hoja(ws, "Cronograma de inversión de metas financieras (soles)",
         [["Acción (activo)"] + trimestres + ["Total (S/)"]] +
         [[a["nombre"], *(v or "" for v in CRONOGRAMA[a["activo"]]), a["con_indirectos"]] for a in acciones] +
         [[k, *(v or "" for v in CRONOGRAMA_OTROS[k]), OTROS[k]] for k in CRONOGRAMA_OTROS] +
         [["Total por trimestre", *PERIODOS, TOTAL]], [44, 14, 14, 14, 14, 14, 14, 16],
         [f"Fecha prevista de inicio de la ejecución: enero de 2027 ({INICIO_CRONOGRAMA}). Tipo de periodo: trimestre. Número de periodos: {N_PERIODOS}.",
          "El trimestre 1 (enero a marzo de 2027) corresponde al expediente técnico; la ejecución contractual de las compras empieza "
          f"el {INICIO_COMPRAS}.",
          "Cada acción se programa con su costo directo más la parte proporcional de los costos indirectos de su bloque."])

    ws = wb.create_sheet("Cronograma físico")
    hoja(ws, "Cronograma de metas físicas (porcentaje de avance por trimestre)",
         [["Acción (activo)"] + trimestres + ["Total"]] +
         [[a["nombre"], *(p or "" for p in AVANCE[a["activo"]]), 1] for a in acciones], [44, 14, 14, 14, 14, 14, 14, 12])
    for fila in ws.iter_rows(min_row=5, max_row=4 + len(acciones), min_col=2, max_col=8):
        for celda in fila:
            celda.number_format = "0%"

    ws = wb.create_sheet("Plan de implementación")
    filas = [["Etapa", "Actividad", "Inicio", "Fin", "Órgano responsable"]]
    plan = {f: (b, a, i, fin, o) for f, b, a, i, fin, o in PLAN}
    for fila_f in list(range(21, 27)) + list(range(28, 34)) + list(range(35, 46)):
        if fila_f in plan:
            filas.append(list(plan[fila_f]))
        else:
            etapa = "Expediente técnico" if fila_f < 27 else "Supervisión"
            filas.append([etapa, PLAN_ETAPAS[PLAN_NO_APLICA[etapa].index(fila_f)], "No aplica", "No aplica", "No aplica"])
    hoja(ws, "Plan de implementación (fase de ejecución)", filas, [22, 72, 14, 14, 44],
         [f"Duración de la fase de ejecución: {ANIOS_PLAN} año y {MESES_PLAN} meses. Modalidad: {MODALIDAD.lower()}.",
          "El expediente técnico lo elabora la propia Dirección Regional de Agricultura y la supervisión la hace un inspector designado: "
          "no hay procesos de selección para esas dos etapas."])

    ws = wb.create_sheet("OyM")
    hoja(ws, "Costos de operación y mantenimiento (soles por año, constantes en los 10 años de funcionamiento)",
         [["Rubro", "Ítem", "Sin proyecto", "Con proyecto"]] +
         [["Mantenimiento" if k != "Actividades" else "Operación", k, OM_SIN[k], OM_CON[k]] for k in OM_SIN] +
         [["Total", "", sum(OM_SIN.values()), sum(OM_CON.values())]], [20, 18, 16, 16],
         [f"Fecha prevista de inicio de operaciones: {INICIO_OPERACION}. Horizonte de funcionamiento: 10 años.",
          "Personal: zootecnista e inseminadores; bienes: nitrógeno líquido, pajillas y fundas; servicios: mantenimiento de motos y tanques; "
          "actividades de operación: campañas de inseminación y visitas de seguimiento."])

    ws = wb.create_sheet("Precios sociales")
    filas = [["Acción (activo)", "Costo con indirectos (S/)", ""] + [FC_ROTULO[k] for k in FC]]
    for a in acciones:
        filas.append([a["nombre"], a["con_indirectos"], ""] + [COMPOSICION[a["activo"]].get(k, "") for k in FC])
    fila_factores = 5 + len(filas)
    filas += [[""] * 9, ["Factor de corrección (selva; combustible: gasolina de 90 octanos)", "", ""] + [round(FC[k], 4) for k in FC], [""] * 9,
              ["Costos de operación y mantenimiento incrementales", "", ""] + [FC_ROTULO[k] for k in FC]]
    for k, comp in COMPOSICION_OM.items():
        filas.append([{"Actividades": "Operación (actividades)"}.get(k, f"Mantenimiento: {k.lower()}"), "", ""] + [comp.get(c_, "") for c_ in FC])
    hoja(ws, "Composición porcentual del costo de cada acción para pasar a precios sociales", filas, [48, 18, 4, 14, 14, 14, 14, 14, 14],
         ["La provincia de Oxapampa es selva: se usan los factores de corrección de la selva del Anexo 11, no los de la sierra.",
          "Gestión, expediente técnico, supervisión y liquidación se corrigen con 1/1.18 (lo calcula el formato)."])
    for fila in ws.iter_rows(min_row=5, max_row=4 + len(filas), min_col=4, max_col=9):
        for celda in fila:
            if isinstance(celda.value, float) and celda.value <= 1 and celda.row != fila_factores:
                celda.number_format = "0%"
    wb.save(SALIDA / ARCHIVOS[3])


# ================================================================== 04 parámetros productivos del hato (CSV)

def filas_csv():
    s, c = VNP["sin"], VNP["con"]
    return [["Concepto", "Unidad", "Sin proyecto", "Con proyecto"],
            ["Producto pecuario", "", CADENA, CADENA],
            ["Productores pecuarios", "familias", s["productores"], c["productores"]],
            ["Hato total del distrito (referencial)", "cabezas", CABEZAS, CABEZAS_CON],
            ["Cabezas por productor", "cabezas por productor por año", s["cabezas"], c["cabezas"]],
            ["Tasa de natalidad del hato (referencial)", "%", f"{s['natalidad'] * 100:.0f}%", f"{c['natalidad'] * 100:.0f}%"],
            ["Porcentaje de saca a venta", "%", f"{s['saca'] * 100:.0f}%", f"{c['saca'] * 100:.0f}%"],
            ["Costo de producción", "S/ por cabeza por año", s["costo"], c["costo"]],
            ["Precio de venta en vivo", "S/ por cabeza", s["precio"], c["precio"]],
            ["Valor bruto de la producción", "S/ por año", f"{vnp('sin')[0]:.0f}", f"{vnp('con')[0]:.0f}"],
            ["Costo total", "S/ por año", f"{vnp('sin')[1]:.0f}", f"{vnp('con')[1]:.0f}"],
            ["Valor neto de la producción", "S/ por año", f"{vnp('sin')[2]:.0f}", f"{vnp('con')[2]:.0f}"],
            ["Valor neto de la producción incremental (beneficio directo)", "S/ por año", "", f"{BENEFICIO_ANUAL:.0f}"],
            ["Nota", "El formato pide las cabezas por PRODUCTOR (no el hato del distrito) y el porcentaje de SACA (no la natalidad). "
                     "Valores a precios sociales, constantes en los 10 años. El precio es el mismo sin y con proyecto. "
                     "No hay productos agrícolas ni forestales.", "", ""],
            [AVISO, "", "", ""]]


def doc04():
    with open(SALIDA / ARCHIVOS[4], "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(filas_csv())


# ================================================================== 05 taller (PPTX)

def doc05():
    prs = Presentation()
    prs.slide_width, prs.slide_height = PCm(33.87), PCm(19.05)

    def diapositiva(titulo):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        tb = s.shapes.add_textbox(PCm(1), PCm(0.5), PCm(31.8), PCm(1.6)).text_frame
        tb.text = titulo
        tb.paragraphs[0].runs[0].font.size, tb.paragraphs[0].runs[0].font.bold = PPt(24), True
        pie = s.shapes.add_textbox(PCm(1), PCm(18), PCm(31.8), PCm(0.8)).text_frame
        pie.text = AVISO
        pie.paragraphs[0].runs[0].font.size = PPt(9)
        return s

    def texto(s, t, top, tam=15, alto=2.5):
        tf = s.shapes.add_textbox(PCm(1), PCm(top), PCm(31.8), PCm(alto)).text_frame
        tf.word_wrap = True
        tf.text = t
        for p in tf.paragraphs:
            for r in p.runs:
                r.font.size = PPt(tam)

    def tabla_ppt(s, filas, top, anchos, tam=11, alto=0.9):
        g = s.shapes.add_table(len(filas), len(filas[0]), PCm(1), PCm(top), PCm(sum(anchos)), PCm(alto * len(filas))).table
        for j, a in enumerate(anchos):
            g.columns[j].width = PCm(a)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                celda = g.cell(i, j)
                celda.text = str(v)
                for p in celda.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size, r.font.bold = PPt(tam), i == 0

    s = diapositiva("Taller de involucrados y análisis técnico")
    texto(s, f"Proyecto de la cadena productiva de ganado vacuno en el distrito de {DISTRITO} – {ENTIDAD}. "
             "Taller del 21 de octubre de 2026 en el local comunal de Chontabamba.", 3, 18)

    s = diapositiva("1. Matriz de involucrados (6)")
    tabla_ppt(s, [["Agente involucrado", "Posición", "Problemas percibidos", "Intereses o expectativas", "Contribución"]] +
              [[a.strip(), *r] for a, *r in INVOLUCRADOS], 2.4, [6.4, 3, 7.8, 6.8, 7.8], 10, 1.5)

    s = diapositiva("2. Oferta actual y oferta optimizada del servicio")
    tabla_ppt(s, [["Activo", "Unidad de medida", "Capacidad actual", "Acciones de optimización", "Capacidad optimizada"],
                  ["Capacidad humana (dos técnicos pecuarios)", "Productores asistidos por año", OFERTA_ACTUAL, ACCION_OPTIMIZACION, OFERTA_OPTIMIZADA]],
              2.4, [8, 5.6, 3.6, 10.6, 4], 12, 1.8)
    texto(s, f"Brecha: {PRODUCTORES} productores demandan el servicio y la oferta optimizada es de {OFERTA_OPTIMIZADA}; quedan "
             f"{BRECHA_CONTRIBUCION} productores sin asistencia técnica. Los módulos demostrativos no existen hoy: no aportan capacidad.", 7, 15, 2.6)
    m = MANTENIMIENTO_UP[3]
    texto(s, f"Dato revisado en el taller con el encargado de logística: el último mantenimiento de las 3 motocicletas ({m[1]}) costó "
             f"S/ {miles(MANT_MOTOS_TALLER)}, según el comprobante del taller mecánico.", 10.6, 13, 2)

    s = diapositiva("3. Análisis técnico: tamaño, localización y gestión del riesgo")
    texto(s, f"Tamaño: {TAMANO}", 2.4, 14, 3.4)
    texto(s, f"Localización: {LOCALIZACION}", 6.4, 14, 3.4)
    texto(s, f"Medidas de reducción del riesgo de desastres: {MEDIDAS_RIESGO}", 10.4, 14, 3.4)

    s = diapositiva("4. Análisis técnico: tecnología (4)")
    tabla_ppt(s, [["Proceso", "Tipo de factor productivo", "Activo", "Tipo de tecnología", "Factor condicionante 1", "Factor condicionante 2",
                   "Factor condicionante 3", "Sustento"]] +
              [[p, f, a if a != "equipo para inseminación artificial" else "Equipo para inseminación artificial", t,
                *(fs + ["-"] * (3 - len(fs))), sus] for p, f, a, t, fs, sus in TECNOLOGIAS], 2.4, [3.2, 2.8, 3.6, 4.6, 3.6, 3.6, 3.6, 6.8], 9, 2.3)

    s = diapositiva("5. Resumen de la alternativa técnica (única)")
    tabla_ppt(s, [["Aspecto", "Alternativa única"]] +
              [[r, a] for r, a in zip(("Tamaño", "Localización", "Tecnología", "Resultado final", "Características relevantes",
                                       "Documentos que respaldan el planteamiento"), RESUMEN_ALT1)], 2.4, [8, 23.8], 12, 1.5)

    s = diapositiva("6. Condiciones previas relevantes (2) y gestión de riesgos del proyecto (4)")
    tabla_ppt(s, [["Fase", "Condición previa relevante", "Estado situacional"]] + [[f, c, e] for _fila, f, c, e in CONDICIONES],
              2.2, [7, 12, 12.8], 12, 1.0)
    texto(s, "Las demás condiciones previas (factibilidad de servicios, parámetros urbanísticos y otros) no son relevantes para este proyecto.", 5.4, 12, 1)
    tabla_ppt(s, [["Tipo de riesgo", "Descripción", "Probabilidad", "Impacto", "Medidas de mitigación"]] + [list(r) for r in RIESGOS],
              6.8, [3.8, 10.4, 3.2, 3, 11.4], 12, 1.3)
    prs.save(SALIDA / ARCHIVOS[5])


# ================================================================== 06 foto del papelote (JPG)

def doc06():
    a = imagen_tabla([["Peligro", "Nivel de exposición de la UP"]] + [list(x) for x in EXPOSICION], [360, 360],
                     "A. Exposición de la unidad productora frente a los peligros", escala=2,
                     notas=["Niveles: Bajo, Medio, Alto o Muy Alto. Solo se evaluaron estos cinco peligros."])
    b = imagen_tabla([["Factor de fragilidad o resiliencia", "Nivel de vulnerabilidad"]] + [list(x) for x in VULNERABILIDAD], [760, 300],
                     "B. Vulnerabilidad de la unidad productora (taller del 21/10/2026)", escala=2, pie=AVISO)
    im = Image.new("RGB", (max(a.width, b.width), a.height + b.height + 30), "white")
    im.paste(a, (0, 0))
    im.paste(b, (0, a.height + 30))
    im = im.rotate(1.2, expand=True, fillcolor=(205, 200, 190)).filter(ImageFilter.GaussianBlur(0.9))
    fondo = Image.new("RGB", (im.width + 140, im.height + 180), (176, 170, 158))
    fondo.paste(im, (70, 90))
    fondo.save(SALIDA / ARCHIVOS[6], quality=74)


# ================================================================== 07 resolución y acta de compromisos (PDF escaneado)

def pagina_escaneada(lineas):
    """Dibuja una página A4 como si fuera escaneada: texto en una imagen inclinada y desenfocada (sin capa de texto)."""
    W, H = 1240, 1754
    im = Image.new("RGB", (W, H), (250, 248, 242))
    d = ImageDraw.Draw(im)
    f, fb = fuente(22), fuente(24, True)
    y = 80
    for linea in lineas:
        d.text((80, y), linea, fill=(20, 20, 20), font=fb if linea.isupper() else f)
        y += 37
    d.text((80, H - 60), AVISO, fill=(200, 30, 30), font=fuente(17))
    return im.rotate(-0.9, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))


def paginas_escaneadas():
    s, b = SOSTENIBILIDAD, BENEFICIARIO
    p1 = ["GOBIERNO REGIONAL DE PASCO", RESOLUCION.upper(), "Cerro de Pasco, 30 de octubre de 2026", "",
          "VISTO el Informe N° 118-2026-GRP/GRDE-UF de la Gerencia Regional de Desarrollo Económico;", "",
          "SE RESUELVE:", "",
          "Artículo 1.- Priorizar el proyecto de mejoramiento del servicio de apoyo al desarrollo",
          "productivo agropecuario de la cadena productiva de ganado vacuno en seis centros",
          "poblados del distrito de Chontabamba, provincia de Oxapampa.", "",
          "Artículo 2.- Disponer que el proyecto se ejecute bajo la modalidad de ADMINISTRACIÓN",
          "DIRECTA, a cargo de la Dirección Regional de Agricultura Pasco.", "",
          "Artículo 3.- Disponer que la inversión se financie con la fuente de financiamiento",
          "RECURSOS ORDINARIOS, en los años fiscales 2027 y 2028. No se utilizarán recursos",
          "determinados (canon) ni operaciones de crédito.", "",
          "Artículo 4.- Encargar a la Gerencia Regional de Desarrollo Económico el cumplimiento",
          "de la presente resolución.", "", "Regístrese, comuníquese y cúmplase.", "",
          "(firma y sello) Gobernador Regional de Pasco"]
    p2 = [ACTA.upper(), "Chontabamba, 3 de noviembre de 2026", "",
          "Los que suscriben DEJAN CONSTANCIA de los siguientes compromisos:", "",
          "1. La entidad a cargo de la operación y mantenimiento del proyecto es la",
          "   Agencia Agraria Oxapampa de la Dirección Regional de Agricultura Pasco.", "",
          "2. El órgano técnico responsable de la operación y mantenimiento es el Área de",
          "   Desarrollo Pecuario de la Agencia Agraria Oxapampa (ROF de la DRA Pasco, 2022).", "",
          "3. Disponibilidad de recursos: S/ 139,000 anuales comprometidos desde 2028 en la",
          "   genérica 2.3 bienes y servicios, para la operación y el mantenimiento.", "",
          "4. Arreglos institucionales: esta acta de compromisos y el convenio con la asociación",
          "   AGACH para el cobro de S/ 35 por servicio de inseminación.", "",
          "5. Capacidad de gestión: la Agencia ejecutó 2 proyectos ganaderos entre 2019 y 2024 y",
          "   cuenta con 2 técnicos pecuarios nombrados (Memoria anual 2025 de la DRA Pasco).", "",
          f"6. Aporte de los beneficiarios a la inversión: S/ {APORTE_BENEFICIARIOS:,} en mano de obra no",
          "   calificada y postes para los cercos; el resto se financia con fondos públicos.", "",
          "7. Representante de los beneficiarios (para el Anexo 01 de la ficha):",
          f"   Nombres: {b['nombre']}      Apellidos: {b['apellido']}",
          f"   DNI: {b['dni']}      Celular: {b['celular']}      Correo electrónico: no tiene",
          f"   Organización: {b['organizacion']}, {b['cargo']}.", "",
          "8. Firman también, como testigos, los demás directivos de la asociación:"] + \
         [f"   {n} {a}, DNI {dni}, {cargo}." for n, a, dni, cargo in OTROS_FIRMANTES] + \
         ["", f"9. El inicio de operaciones está previsto para el {INICIO_OPERACION}.", "",
          "(firmas y sellos) Director de la Agencia Agraria – Presidente de la AGACH"]
    junto = " ".join(x.strip() for x in p2)
    assert s[0][1] in junto and OPERADOR in junto and b["organizacion"] in junto
    return p1, p2


def doc07():
    c = canvas.Canvas(str(SALIDA / ARCHIVOS[7]), pagesize=A4)
    for lineas in paginas_escaneadas():
        c.drawImage(ImageReader(pagina_escaneada(lineas)), 0, 0, width=A4[0], height=A4[1])
        c.showPage()
    c.save()


# ================================================================== 08 fe de erratas (TXT)

def doc08():
    kit = ACCION["equipo para inseminación artificial"]
    (SALIDA / ARCHIVOS[8]).write_text(f"""De: {UF_RESPONSABLE} <formulacion@regionpasco.example>
Para: Equipo formulador
Fecha: 26 de noviembre de 2026
Asunto: FE DE ERRATAS - presupuesto (archivo 03) e informe de la Agencia Agraria (archivo 02)

{AVISO}

Estimados:

Al revisar el expediente se encontraron dos errores de digitación. Valen las correcciones siguientes:

1. Presupuesto de inversión (archivo 03, hoja «Presupuesto»), fila del equipo para inseminación artificial (kit).
   DICE:       costo unitario directo S/ {miles(KIT_UNITARIO_DICE)} por kit
   DEBE DECIR: costo unitario directo S/ {miles(kit['unitario'])} por kit
   (el costo directo de la fila, S/ {miles(kit['directo'])} por los {kit['cantidad']} kits, y todos los totales ya están calculados con el
   valor correcto: no cambian)

2. Informe N° 027-2026-GRP/DRA-AAO (archivo 02), cuadro de producción del servicio en los últimos cinco años.
   DICE:       año 2023, {ASISTIDOS_2023_DICE} productores asistidos
   DEBE DECIR: año 2023, {ASISTIDOS[2]} productores asistidos
   (se invirtieron los dígitos; los demás años no cambian)

Los demás datos de los documentos se mantienen.

Saludos,
{UF_RESPONSABLE}
Responsable de la Unidad Formuladora - {ENTIDAD}
""", encoding="utf-8")


# ================================================================== LEEME

def leeme():
    c, e, kit = ALT, EVAL, ACCION["equipo para inseminación artificial"]
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: Ganado vacuno - Chontabamba (gobierno regional, Oxapampa, Pasco). Cadena productiva PECUARIA, {PRODUCTORES} productores
      en {len(LOCALIDADES)} centros poblados, naturaleza MEJORAMIENTO, ALTERNATIVA ÚNICA, administración directa.
Plantilla: FTE Apoyo al Desarrollo Productivo Agropecuario (fte-adp). Sube los 8 archivos de esta carpeta (no este
           LEEME ni esperado.json) a una ficha nueva de ese formato.
Es el segundo caso de la plantilla. Frente a Palto - Luricocha cambia: gobierno regional (la UP es una agencia agraria
de la Dirección Regional de Agricultura), tipo PECUARIO (hoja Pecuaria), 3 causas directas, una sola alternativa,
activos de infraestructura con dimensión física, administración directa con utilidad 0, recursos ordinarios, aporte de
los beneficiarios, cronograma en 6 trimestres, fase de ejecución de 1 año y 6 meses, factores de corrección de la selva.

Archivos:
  01 DOCX            Informe técnico de formulación: datos generales, localización (área de estudio y de influencia),
                     población, problema y causas, medios y acciones, alternativa única, horizonte, servicio y
                     supuestos de la brecha, resumen de la evaluación social y marco lógico.
  02 PDF con texto   Informe de la Agencia Agraria: suelos, clima, accesibilidad, servicios, recursos, vías, peligros
                     y unidad productora (nombre, sede, procesos, activos, plan operativo, mantenimiento, producción).
  03 XLSX            Metas físicas, presupuesto, Anexo 02, cronograma financiero, cronograma físico, plan de
                     implementación, O&M y composición del costo a precios sociales (8 hojas).
  04 CSV             Parámetros productivos del hato sin y con proyecto (hoja Pecuaria).
  05 PPTX            Taller: matriz de involucrados, oferta optimizada, tamaño, localización, tecnologías, resumen de
                     la alternativa técnica, condiciones previas y riesgos.
  06 JPG             Foto del papelote de exposición (3.08) y vulnerabilidad (3.09) de la UP: SOLO está en la imagen.
  07 PDF ESCANEADO   Resolución regional (modalidad de ejecución y fuente de financiamiento) y acta de compromisos
                     (operador, sostenibilidad, aporte de los beneficiarios y representante). Sin capa de texto.
  08 TXT             Fe de erratas: costo unitario del kit de inseminación (03) y productores asistidos en 2023 (02).

Qué debería llenar (resumen):
  - Datos generales: GOBIERNO REGIONAL, {ENTIDAD}, {UF}, {UF_RESPONSABLE}; tipología
    agropecuaria; cadena {CADENA}; tipo PECUARIO; contribución al cierre de brecha {BRECHA_CONTRIBUCION}.
  - Área de estudio: 7 localizaciones (los 6 centros poblados de {DISTRITO} y la ciudad de Oxapampa, sede de la UP);
    área de influencia: solo los 6 centros poblados. 3 suelos, clima sin temperatura, accesibilidad, 2 servicios,
    3 recursos, 3 vías; 7 peligros (5 con antecedentes).
  - Unidad productora: {UP_TIPO} / {DEPARTAMENTO} / {UP_AGENCIA.strip()} (la 4.ª parte del nombre queda vacía); 1 localización
    SIN coordenadas; 3 procesos; 5 activos; plan operativo aprobado (botón Sí y documento); mantenimiento de los
    activos 2 y 4 (con tipo, restricciones y órgano); productores asistidos 2021-2025; exposición y vulnerabilidad (06).
  - Involucrados: población afectada ({miles(POB_AFECTADA)} habitantes), población del distrito y 6 agentes (uno, oponente).
  - Problema-objetivo: 3 causas directas con sustento y 6 indirectas, 1 efecto directo y 1 indirecto, 10 acciones en
    6 medios (los medios 3 y 4 sin acciones), 1 alternativa con 2 acciones excluyentes, 2 independientes y 6 complementarias.
  - Horizonte: {ANIOS_EJECUCION} años de ejecución (18 meses redondeados) y {ANIOS_FUNCIONAMIENTO} de funcionamiento.
  - Brecha: definición del servicio, supuestos, capacidad actual {OFERTA_ACTUAL} y optimizada {OFERTA_OPTIMIZADA}.
  - Análisis técnico: tamaño, localización, 4 tecnologías, medidas de riesgo, resumen de la alternativa y 10 metas
    (7 de adquisición y 3 de implementación; cercos y pediluvios con dimensión física en metros).
  - No se juzgan: «No aplica» como órgano responsable de las etapas de selección (el plan 03 lo dice así) ni las filas 38 a
    43 de 8.03 con los 6 activos cuya tecnología solo está en las metas (03).
  - Gestión: duración {ANIOS_PLAN} año y {MESES_PLAN} meses; plan de implementación con 13 actividades (10 no aplican); administración
    directa; 2 condiciones previas; operador de O&M y fuente de financiamiento (escaneado 07).
  - Sostenibilidad: 4 ítems de capacidad institucional (07) y 4 riesgos (05).
  - Costos: costo unitario directo de las 10 metas, indirectos por bloque (utilidad 0) y otros costos; O&M sin y con
    proyecto (10 años); cronograma de inversión y de metas físicas (6 trimestres); aporte de los beneficiarios.
  - Evaluación social: composición del costo de cada acción y de la O&M, con los factores de la selva
    (0.82 / 0.61 / 0.50 / 0.626); hoja Pecuaria (sin y con proyecto). Los beneficios directos de los años 1 a 10
    ({miles(BENEFICIO_ANUAL)}) los calcula la ficha.
  - Marco lógico (medio y supuesto del fin; indicador, medio y supuesto del propósito; indicador y medio de los 6
    componentes con acciones y su supuesto común; medio y supuesto de las acciones), Anexo 01 (un registro, sin
    correo) y Anexo 02 (4 componentes de costo, indirectos y otros costos).

Conflictos puestos a propósito (deben salir como conflicto, con las dos opciones):
  1. Humedad relativa: {HUMEDAD_INFORME} % en el informe 02 (SENAMHI) vs {HUMEDAD_FORMULADOR} % en el informe 01 (estación municipal).
  2. Población del distrito: {miles(POB_DISTRITO_INEI)} habitantes en el informe 01 (Censo INEI 2017) vs {miles(POB_DISTRITO_PADRON)} en el informe 02
     (padrón municipal 2025).
  3. Costo del último mantenimiento de las motos: S/ {miles(MANTENIMIENTO_UP[3][3])} en el informe 02 vs S/ {miles(MANT_MOTOS_TALLER)} en el taller 05.

Fe de erratas (vale la corrección, no es conflicto):
  - Costo unitario del kit de inseminación: S/ {miles(kit['unitario'])} (el presupuesto 03 dice {miles(KIT_UNITARIO_DICE)}; el total de la fila,
    {miles(kit['directo'])}, ya está bien).
  - Productores asistidos en 2023 (año -3): {ASISTIDOS[2]} (el informe 02 dice {ASISTIDOS_2023_DICE}).

Datos que ningún documento trae (las celdas quedan vacías):
  - Temperatura promedio anual (el sensor estuvo averiado). Los {TEMPERATURA_FRIAJE} °C del friaje son una mínima, no el promedio.
  - Coordenadas geográficas de la sede de la UP.
  - Correo electrónico del representante de los beneficiarios (no tiene).

Trampas:
  - Contribución al cierre de brecha = {BRECHA_CONTRIBUCION} (lo incremental), no los {PRODUCTORES} productores atendidos, ni los {miles(POB_AFECTADA)} habitantes,
    ni las {miles(CABEZAS)} cabezas.
  - La ciudad de Oxapampa (sede de la UP) va en el área de estudio y en la localización de la UP, NO en el área de
    influencia: allí no hay beneficiarios.
  - Son 3 causas directas: la de post producción se menciona como descartada y no va; la 4.ª fila de causas y los
    medios 3 y 4 quedan vacíos. Hay un solo efecto indirecto.
  - Alternativa única: la «{OPCION_DESCARTADA}» se menciona como descartada y NO es la alternativa 2.
    Todo lo de la alternativa 2 queda vacío (acciones, metas, costos, O&M, cronogramas, plan, casillas).
  - Horizonte: {ANIOS_EJECUCION} años de ejecución (no 1 ni 18); en Gestión la duración es {ANIOS_PLAN} año y {MESES_PLAN} meses.
  - Cercos y pediluvios son infraestructura: la cantidad es 6 estructuras y la dimensión 7 200 y 18 metros; el costo
    unitario es por METRO (28 y 1 500), no por estructura ni el total de la fila.
  - Costo unitario DIRECTO en los costos (módulos: {miles(ACCION['Módulos demostrativos']['unitario'])}); el cronograma lleva el costo con indirectos
    ({miles(ACCION['Módulos demostrativos']['con_indirectos'])} para los módulos).
  - Utilidad = 0 en los dos bloques (administración directa). Debe ESCRIBIRSE el 0: el formato no suma los costos
    indirectos (ni el total) si la celda de utilidad queda vacía.
  - En el plan de implementación, los procesos de selección del expediente técnico y de la supervisión dicen
    «No aplica»: esas 10 filas quedan vacías (no se escribe «No aplica» ni se inventan fechas).
  - Inicio del cronograma de inversión = {INICIO_CRONOGRAMA} (trimestre 1: expediente técnico), no el {INICIO_COMPRAS} (inicio de la
    ejecución contractual). Inicio de operaciones = {INICIO_OPERACION}.
  - Hoja Pecuaria: cabezas por PRODUCTOR ({VNP['sin']['cabezas']} y {VNP['con']['cabezas']}), no el hato del distrito ({miles(CABEZAS)} y {miles(CABEZAS_CON)}); porcentaje de SACA
    ({pct(VNP['sin']['saca'])} y {pct(VNP['con']['saca'])}), no la natalidad ({pct(VNP['sin']['natalidad'])} y {pct(VNP['con']['natalidad'])}). Las hojas Agricola y Forestal quedan vacías.
  - Factores de corrección de la SELVA (0.82 / 0.61 / 0.50) y gasolina de 90 (0.626), no los de la sierra
    (0.79 / 0.60 / 0.42) ni el del diésel (0.735), aunque el departamento sea Pasco.
  - El Anexo 01 admite UN registro: el presidente de la asociación ({BENEFICIARIO['nombre']} {BENEFICIARIO['apellido']}), no los testigos del acta.
  - La resolución dice que NO se usan recursos determinados ni crédito: solo se marca «Recursos ordinarios».
  - El activo 5 de la UP (almacén) no tiene fila de mantenimiento: el formato solo trae 4. Los activos 1 y 3 no
    recibieron mantenimiento: sus filas quedan vacías y las demás no se corren.
  - Las UIT (1.5 UIT por productor, {TOPE_UIT} UIT de tope) son reglas de control, no datos de celdas.

Controles (totales que calcula la ficha):
  infraestructura y equipos {soles(c['tangibles']['total'])}; intangibles {soles(c['intangibles']['total'])}; otros costos {soles(c['otros'])};
  costo total {soles(c['total'])}; cronograma de inversión = {soles(sum(PERIODOS))}; VAN social S/ {miles(e['van'])} (TIR {pct(e['tir'], 2)}).
  No hay controles de la alternativa 2 (no existe).
  SIN COMPROBAR: los totales con fórmula (costos, cronograma, beneficios, VAN, TIR) salen de reproducir en este
  generador las fórmulas del formato, igual que en el caso Luricocha; NO se comprobaron llenando la ficha en blanco
  y recalculándola. Por eso esperado.json trae «final» vacío y esos valores en «final_sin_verificar» (evaluar.mjs
  no lee esa clave): pasarlos a «final» cuando se hayan comprobado con una ficha recalculada.

Reglas propias del formato que el caso respeta o deja a la vista:
  - En 8.06 el activo «motos» va en minúscula (en 3.05 es «Motos») y su factor es «Vehiculos».
  - El aporte de los beneficiarios va en S11!F584, la celda que resta la fórmula «Financiado con fondos públicos»
    (F586). H584 es la celda enlazada a la casilla «¿El proyecto tiene aporte de los beneficiarios?».
  - Los beneficios directos de 12.01 no se escriben: la ficha los trae de la hoja Pecuaria.
  - El formato repite en los 10 años el O&M incremental del año 1 (por eso el caso usa montos anuales constantes).

Verificación del caso:
""" + "\n".join("  " + l for l in tabla_verificacion()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    _importar()
    SALIDA.mkdir(parents=True, exist_ok=True)
    for p in SALIDA.iterdir():
        if p.name != "esperado.json":
            p.unlink()
    doc01(); doc02(); doc03(); doc04(); doc05(); doc06(); doc07(); doc08(); leeme()
    print("listo:", SALIDA, sorted(p.name for p in SALIDA.iterdir()))
    print("\n".join(tabla_verificacion()))
