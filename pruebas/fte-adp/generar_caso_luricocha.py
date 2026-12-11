"""Genera los documentos del caso de prueba «Palto – Luricocha» para la FTE de Apoyo al Desarrollo Productivo
Agropecuario (plantilla fte-adp, formato MIDAGRI RM 0155-2021).

Caso: gobierno local (Municipalidad Distrital de Luricocha, Huanta, Ayacucho), naturaleza MEJORAMIENTO, una sola
cadena productiva (palto), 240 productores en 5 centros poblados, dos alternativas. Todos los datos salen de las
constantes de este módulo (fuente única de verdad); esperado_caso_luricocha.py las importa para armar esperado.json.

Documentos (8, formatos mezclados, repartidos como en un expediente real):
  01 PDF con texto   resumen ejecutivo: datos generales, localización, problema, objetivos, alternativas, horizonte,
                     resumen de costos, evaluación social y marco lógico.
  02 XLSX            padrón por centro poblado, registro del Anexo 01, valor neto de la producción (sin y con
                     proyecto) y composición del costo a precios sociales.
  03 PDF con texto   oficio de la Agencia Agraria Huanta: suelos, clima, accesibilidad, servicios, recursos y vías.
  04 DOCX            planteamiento técnico, metas, costos de las dos alternativas, cronograma financiero, plan de
                     implementación, O&M y Anexo 02. El cronograma de metas físicas va SOLO como imagen.
  05 PPTX            diagnóstico de la unidad productora, involucrados, oferta optimizada y riesgos.
  06 JPG             foto del cuadro de peligros del área de estudio (solo está en la imagen).
  07 PDF escaneado   acuerdo de concejo (fuente de financiamiento) y acta de compromiso de O&M (sin capa de texto).
  08 TXT             fe de erratas (temperatura del oficio 03 y personal de O&M del documento 04).

Uso:  python pruebas/fte-adp/generar_caso_luricocha.py        -> pruebas/fte-adp/caso-luricocha/
Si faltan librerías (reportlab, python-docx, python-pptx, openpyxl, Pillow) se pueden instalar en una carpeta
aparte con «pip install --target <carpeta>» y pasarla con la variable de entorno LIBS_CASO. Las fuentes de las
imágenes se buscan por nombre en el sistema; FUENTES_CASO puede apuntar a una carpeta con DejaVuSans*.ttf.
"""
import io
import os
import sys
from pathlib import Path

if os.environ.get("LIBS_CASO"):
    sys.path.insert(0, os.environ["LIBS_CASO"])

SALIDA = Path(__file__).resolve().parent / "caso-luricocha"
AVISO = "CASO DE PRUEBA - DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE ADP (no es un documento oficial)"

# ================================================================== DATOS DEL CASO (fuente única de verdad)
UIT = 5500  # 2026
TOPE_UIT = 675  # tope de la FTE: S/ 3 712 500
TSD = 0.08

# ------------------------------------------------------------------ 1. datos generales
NIVEL = "GOBIERNO LOCAL"
ENTIDAD = "Municipalidad Distrital de Luricocha"
UF = "Subgerencia de Estudios y Proyectos"
UF_RESPONSABLE = "Ing. Rosa Elvira Quispe Huamán"
TIPOLOGIA = "APOYO AL DESARROLLO PRODUCTIVO AGROPECUARIO"
CADENA = "Palto"
TIPO_PROYECTO = "AGRICOLA"
DEPARTAMENTO, PROVINCIA, DISTRITO = "Ayacucho", "Huanta", "Luricocha"
# (centro poblado tal como está en la lista del formato, nombre con tildes para los textos, productores, hectáreas)
LOCALIDADES = [("Luricocha", "Luricocha", 62, 37.2), ("Huayllay", "Huayllay", 54, 32.4),
               ("Azangaro", "Azángaro", 48, 28.8), ("Intay", "Intay", 40, 24.0),
               ("San Pedro De Pampay", "San Pedro de Pampay", 36, 21.6)]
PRODUCTORES = sum(l[2] for l in LOCALIDADES)  # 240
HECTAREAS = round(sum(l[3] for l in LOCALIDADES), 1)  # 144.0
PROYECTO = ("MEJORAMIENTO DEL SERVICIO DE APOYO AL DESARROLLO PRODUCTIVO AGROPECUARIO DE LA GERENCIA DE DESARROLLO "
            "ECONÓMICO DE LA MUNICIPALIDAD DISTRITAL DE LURICOCHA, DE LA CADENA PRODUCTIVA DE PALTO, EN LAS LOCALIDADES "
            "DE LURICOCHA, HUAYLLAY, AZÁNGARO, INTAY Y SAN PEDRO DE PAMPAY, DISTRITO DE LURICOCHA, PROVINCIA DE "
            "HUANTA, DEPARTAMENTO DE AYACUCHO")
OFERTA_ACTUAL = 60  # productores asistidos por año (05)
OFERTA_OPTIMIZADA = 72
BRECHA_CONTRIBUCION = PRODUCTORES - OFERTA_OPTIMIZADA  # 168: lo incremental, NO los 240 atendidos
ACCION_OPTIMIZACION = "Reprogramar las visitas del técnico por sectores, en grupos, usando las 2 motocicletas operativas"

# ------------------------------------------------------------------ 2. área de estudio (oficio 03)
FUENTE_CROQUIS = "Google Earth 2026 e IGN, carta nacional 26-ñ"
SUELOS = [("Suelos franco arenosos", 864000, "Terrazas medias de Luricocha y Huayllay; buen drenaje, aptos para palto",
           "ZEE Ayacucho 2012 y calicatas de la Agencia Agraria"),
          ("Suelos franco arcillosos", 576000, "Laderas de Azángaro, Intay y Pampay; retienen humedad, drenaje moderado",
           "ZEE Ayacucho 2012 y calicatas de la Agencia Agraria")]
ALTITUD_OFICIO, ALTITUD_RESUMEN = 2580, 2640  # CONFLICTO 1: oficio 03 (SENAMHI) vs resumen 01 (GPS del formulador)
TEMPERATURA_DICE, TEMPERATURA = 27.5, 17.5  # FE DE ERRATAS (08) sobre el oficio 03
HUMEDAD, PRECIPITACION = 62, 580
FUENTE_CLIMA = "SENAMHI - Estación Huanta"
ACCESIBILIDAD = ("Desde Huamanga se llega a Huanta por la carretera nacional PE-3S (48 km asfaltados, 1 hora) y de Huanta a "
                 "Luricocha por la vía departamental AY-101 (7 km asfaltados, 15 minutos). Los anexos se conectan por "
                 "caminos vecinales afirmados de 3 a 9 km. La economía es agrícola: palto, tuna, lúcuma y maíz; la palta "
                 "se vende los domingos en la feria de Huanta y a acopiadores de Lima.")
SERVICIOS = [("Agua potable", "El 82 % de las viviendas tiene conexión a red pública administrada por la JASS; servicio de 8 horas al día"),
             ("Energía eléctrica", "Cobertura del 91 % de viviendas con red monofásica de Electrocentro; trifásica solo en la capital"),
             ("Telefonía e internet", "Señal móvil 4G en Luricocha y Huayllay; en Intay y Pampay solo llamadas, sin internet fijo")]
RECURSOS = [("Agua para riego", "Canal Luricocha - Huayllay con 180 l/s en estiaje y 12 reservorios comunales"),
            ("Mano de obra local", "Jornaleros disponibles todo el año; jornal de S/ 50 con almuerzo")]
VIAS = [("Vía departamental AY-101 Huanta - Luricocha", "7 km asfaltados en buen estado, transitable todo el año"),
        ("Caminos vecinales a los anexos", "24 km afirmados; en lluvias el tramo a Intay se interrumpe por horas")]
FUENTE_POTENCIALIDAD = "Geoservidor MINAM - ZEE Ayacucho"
# Cuadro de peligros (SOLO en la foto 06): peligro, antecedentes, características, frecuencia, intensidad
PELIGROS = [["Peligro", "Antecedentes", "Características", "Frecuencia", "Intensidad"],
            ["Lluvias intensas", "SI", "Diciembre a marzo; dañan floración y caminos", "Medio", "Medio"],
            ["Helada", "SI", "Junio y julio en partes altas, sobre 2 800 msnm", "Bajo", "Medio"],
            ["Sequías", "SI", "Déficit hídrico en 2016 y 2022, caída de frutos", "Medio", "Alto"],
            ["Sismos", "SI", "Zona sísmica 3, sin daños registrados", "Bajo", "Bajo"],
            ["Movimientos en masa", "SI", "Huaico en la quebrada Huayllay en 2017", "Bajo", "Medio"],
            ["Inundaciones", "NO", "-", "-", "-"]]

# ------------------------------------------------------------------ 3. unidad productora (pptx 05)
UP_TIPO = "Gerencia de Desarrollo Economico"  # literal de la lista del formato
UP_NOMBRE = "MUNICIPALIDAD DISTRITAL DE LURICOCHA"
UP_SEDE = "Gerencia de Desarrollo Económico de la Municipalidad Distrital de Luricocha"
UP_LAT, UP_LON = "12°54'02\" S", "74°16'18\" O"
PROCESOS = {"Capacitación": "Solo 2 charlas al año, sin escuelas de campo ni material didáctico; llegan a 45 de los 240 productores",
            "Asistencia Técnica": "Un técnico agropecuario visita cada parcela una vez por trimestre; cobertura de 60 productores (25 %)",
            "Gestión del Conocimiento": "No hay padrón actualizado ni registro de rendimientos; no se sistematizan las experiencias"}
# proceso, factor, activo (literales de la lista), cumple estándares, estado, acción correctiva
ACTIVOS_UP = [("Asistencia Técnica", "Equipo", "Equipo de asistencia técnica", "NO",
               "2 GPS y 1 laptop con más de 8 años de uso, inoperativos; sin medidor de pH ni tijeras de poda",
               "Reposición del equipo de asistencia técnica"),
              ("Asistencia Técnica", "Equipo", "Módulos demostrativos", "NO",
               "No existe ningún módulo demostrativo de palto en el distrito",
               "Instalar un módulo por centro poblado"),
              ("Asistencia Técnica", "Intangible", "Capacidad humana", "NO",
               "Un solo técnico agropecuario, sin especialización en palto, para 240 productores",
               "Contratar extensionistas y capacitar al personal de la gerencia"),
              ("Asistencia Técnica", "Vehículo", "Motos", "SI",
               "2 motocicletas del año 2023, operativas",
               "Mantenimiento preventivo")]
# mantenimiento de activos esenciales: activo, fecha del último mantenimiento, acciones, costo, hay fondos, hay materiales
MANTENIMIENTO_UP = [("Equipo de asistencia técnica", "15/03/2022", "Cambio de batería de los GPS", 350, "NO", "NO"),
                    ("Motos", "20/08/2026", "Cambio de aceite y afinamiento", 480, "SI", "SI")]
ASISTIDOS_GDE = [40, 45, 52, 55, 60]  # 2021..2025 según la gerencia (05)
ASISTIDOS_2025_OFICIO = 64  # CONFLICTO 3: el oficio 03 dice 64 para 2025

# ------------------------------------------------------------------ 4. involucrados
POB_AFECTADA_RESUMEN, POB_AFECTADA_OFICIO = 960, 1008  # CONFLICTO 2: resumen 01 (INEI) vs oficio 03 (padrón agrario)
POB_DISTRITO = 5172
INVOLUCRADOS = [("Asociación de Productores ", "Beneficiario", "Bajos rendimientos y venta individual a acopiadores",
                 "Recibir asistencia técnica y vender en conjunto", "Parcelas para los módulos y mano de obra no calificada"),
                ("Municipalidad Distrital", "Cooperante", "Su servicio de asistencia técnica solo llega a 60 productores",
                 "Mejorar el servicio y la economía local", "Financia la inversión y asume la operación y el mantenimiento"),
                ("Agencia Agraria", "Cooperante", "Escasa articulación con el gobierno local",
                 "Ampliar la cobertura de asistencia técnica", "Información agraria y apoyo en las capacitaciones"),
                ("Instituto Nacional de Innovación Agraria - INIA", "Cooperante", "Baja adopción de la tecnología validada",
                 "Transferir tecnología de palto", "Plantones certificados y especialistas para las pasantías")]

# ------------------------------------------------------------------ 5. problema, objetivos y alternativas (literales de las listas)
CAUSAS = [("Limitado uso de tecnologías para la producción ",
           "Rendimiento de 8,000 kg/ha frente a 12,000 kg/ha del promedio regional tecnificado; el 85 % riega por "
           "gravedad y no fertiliza según análisis de suelo (encuesta a 240 productores, 2026).",
           ["Tecnologia inadecuada e inaccesible en cultivos", "Productores con limitadas capacidades para la produccion "]),
          ("Deficiente tratamiento de la post producción ",
           "El 20 % de la cosecha se descarta o se queda para autoconsumo por daños en la cosecha y falta de selección "
           "y calibrado; ningún productor aplica buenas prácticas agrícolas.",
           ["Limitada implementación de BPA y/o certificaciones ",
            "Potenciamiento inadecuado de la infraestructura y equipamiento "]),
          ("Inadecuado nivel de organización de productores ",
           "Solo 58 de los 240 productores (24 %) pertenecen a la asociación APPALUR, que no está inscrita como "
           "cooperativa ni vende en conjunto.",
           ["Productores con inadecuada organización y formalizados",
            "Productores limitados con conocimiento y capacidades en gestión empresarial"]),
          ("Deficiente cobertura de servicios para el acceso al mercado",
           "El 90 % vende en chacra a acopiadores, sin información de precios ni contratos: S/ 3.00 por kg en chacra "
           "frente a S/ 4.20 en el mercado mayorista.",
           ["Limitado Conocimiento y Acceso a servicios de información de mercados ",
            "Colectivismo inadecuado en la producción y comercialización"])]
EFECTO_DIRECTO = ("Baja productividad del cultivo ", "Rendimiento de 8,000 kg/ha, 33 % menor que el promedio regional tecnificado.")
EFECTOS_INDIRECTOS = [("Migración de los productores  del campo a la ciudad",
                       "El 18 % de los jóvenes del distrito migró a Huanta y Lima entre 2017 y 2025 (INEI)."),
                      ("Ausencia de los productores para tecnificar la producción",
                       "Las parcelas quedan a cargo de adultos mayores que no invierten en tecnificación.")]
MEDIOS = ["Tecnología adecuada y accesibilidad ", "Productores con capacidades para la produccion ",
          "Implementación de BPA y/o Certificaciones ", "Potenciamiento de la Infraestructura y Equipamiento ",
          "Productores organizados y formalizados", "Productores con conocimiento y capacidades en gestión empresarial",
          "Conocimiento y Acceso a servicios de información de mercados ", "Colectivismo en la producción y comercialización"]
# fila del formato, nº de medio, naturaleza (literal), activo (literal), redacción en los documentos
ACCIONES_MEDIOS = [(54, 1, "Adquisicion", "Modulos demostrativos", "Adquisición de módulos demostrativos"),
                   (55, 1, "implementacion", "Paquetes tecnológicos", "Implementación de paquetes tecnológicos"),
                   (57, 2, "implementación", "Capacidades organizacionales ", "Implementación de capacidades organizacionales"),
                   (60, 3, "implementación", "Buenas practicas agrícolas", "Implementación de buenas prácticas agrícolas"),
                   (62, 4, "Adquisicion", "Equipos y Herramientas", "Adquisición de equipos y herramientas"),
                   (64, 5, "implementación", "Capacidades para la organización y formalización de productores.  ",
                    "Implementación de capacidades para la organización y formalización de productores"),
                   (65, 5, "implementación", "Capacidades humanas ", "Implementación de capacidades humanas"),
                   (67, 6, "implementación", "Capacidades en manejo de costos.", "Implementación de capacidades en manejo de costos"),
                   (72, 7, "implementación", "pasantías ", "Implementación de pasantías"),
                   (73, 7, "implementación", "Encuentros comerciales y ruedas de negocios",
                    "Implementación de encuentros comerciales y ruedas de negocios")]
ALT1_NOMBRE = "Alternativa 1: módulos demostrativos con riego por goteo y escuelas de campo (ECA)"
ALT2_NOMBRE = "Alternativa 2: módulos con riego por microaspersión y asistencia técnica individual"
# acciones de las alternativas (lista de 23 del formato); las dos alternativas llevan las mismas acciones y
# se diferencian en la tecnología (8.03 y 8.05) y en los costos
ACC_EXCLUYENTES = ["Adquisición de Modulos demostrativos", "Implementación  de paquetes tecnológicos"]
ACC_INDEPENDIENTES = ["Implementación de pasantías ", "Implementación de encuentros comerciales y ruedas de negocios"]
ACC_COMPLEMENTARIAS = ["Implementación de Capacidades humanas", "Implementación de Capacidades organizacionales ",
                       "Implementación de capacidades para la organización y formalización de productores.  ",
                       "Adquisición de Equipos y Herramientas", "Implementación de buenas practicas agrícolas",
                       "Implementación de capacidades en manejo de costos."]

# ------------------------------------------------------------------ 6. horizonte
ANIOS_EJECUCION, ANIOS_FUNCIONAMIENTO = 2, 10

# ------------------------------------------------------------------ 7. brecha (docx 04)
SERVICIO_DEFINICION = ("El servicio de apoyo al desarrollo productivo agropecuario comprende la asistencia técnica en parcela, "
                       "la capacitación en escuelas de campo y la gestión del conocimiento para los productores de palto del "
                       "distrito de Luricocha, a cargo de la Gerencia de Desarrollo Económico.")
DEMANDA_SUPUESTOS = ("Población demandante: 240 productores de palto empadronados en 2026 en 5 centros poblados; se mantiene "
                     "constante en el horizonte porque no hay nuevas áreas con riego. Fuente: padrón municipal de productores.")
OFERTA_SUPUESTOS = ("La oferta optimizada asume un técnico a tiempo completo, 220 días útiles al año y 4 visitas anuales por "
                    "productor. Fuente: registro de visitas de la Gerencia de Desarrollo Económico, 2021 a 2025.")

# ------------------------------------------------------------------ 8. análisis técnico (docx 04)
TAMANO = ("El tamaño lo condiciona la brecha: 240 productores de palto con 144 ha en 5 centros poblados. Se prevé un "
          "módulo demostrativo de 0.5 ha por centro poblado (todos superan los 30 productores), 40 escuelas de campo "
          "en grupos de 25 a 30 productores y asistencia técnica durante 18 meses.")
LOCALIZACION = ("Los módulos se instalan en parcelas cedidas en uso por la asociación en Luricocha, Huayllay, Azángaro, Intay "
                "y San Pedro de Pampay, con agua de riego y acceso por camino vecinal; la sede del servicio es la Gerencia "
                "de Desarrollo Económico, en la capital del distrito.")
# proceso, factor, activo, tipo de tecnología, factores condicionantes (lista del formato), sustento
TECNOLOGIAS = [("Asistencia Técnica", "Equipo", "Módulos demostrativos", "Riego tecnificado por goteo con fertirriego",
                ["Condiciones climáticas y físicas", "Disponibilidad de recursos", "Especificaciones técnicas"],
                "Ahorra 40 % de agua frente al riego por gravedad; se adapta a pendientes de 8 a 15 %"),
               ("Asistencia Técnica", "Equipo", "Módulos demostrativos", "Riego por microaspersión",
                ["Condiciones climáticas y físicas", "Disponibilidad de recursos", "Especificaciones técnicas"],
                "Consume más agua y energía; requiere una presión de 2 bar en la parcela"),
               ("Asistencia Técnica", "Intangible", "Capacidad humana", "Escuelas de campo (ECA) con visitas en parcela",
                ["Entrenamiento que brindará el proveedor", "Disponibilidad de recursos"],
                "Metodología del MIDAGRI: 30 % de teoría y 70 % de práctica, en grupos de 25 a 30")]
MEDIDAS_RIESGO = ("Los módulos se ubican fuera de las quebradas y de la faja marginal; cada módulo lleva un reservorio de "
                  "geomembrana de 60 m3 para afrontar las sequías y las capacitaciones se programan fuera de los meses "
                  "de lluvias intensas (enero a marzo).")
# 8.05: tamaño, localización, tecnología, resultado, resumen, documentos
RESUMEN_ALT1 = ("240 productores (144 ha) en 5 centros poblados; 5 módulos de 0.5 ha con riego por goteo, 40 escuelas de "
                "campo y asistencia técnica durante 18 meses",
                "Módulos en parcelas cedidas en Luricocha, Huayllay, Azángaro, Intay y San Pedro de Pampay",
                "Riego tecnificado por goteo con fertirriego",
                "Menor costo por productor (S/ 8,250) y mayor VAN social: alternativa seleccionada",
                "Módulos con goteo y fertirriego, escuelas de campo grupales, pasantías y ruedas de negocios",
                "Informe técnico N° 014-2026-GDE y padrón de productores")
RESUMEN_ALT2 = ("240 productores (144 ha) en 5 centros poblados; 5 módulos de 0.5 ha con microaspersión y asistencia "
                "técnica individual durante 18 meses",
                "Las mismas parcelas cedidas en los 5 centros poblados",
                "Riego por microaspersión",
                "Costo por productor de S/ 9,075 (1.65 UIT) y menor VAN social: no seleccionada",
                "Módulos con microaspersión y asistencia técnica individual, más cara por productor",
                "Informe técnico N° 014-2026-GDE y padrón de productores")
# Metas físicas (las mismas en las dos alternativas) y costos unitarios directos: naturaleza, activo (literal de la
# lista de 8.06), unidad, cantidad, costo unitario de la alternativa 1, costo unitario de la alternativa 2.
TANGIBLES = [("Adquisicion", "Módulos demostrativos", "Nro de equipos", 5, 97200, 115200),
             # («Equipo de asistencia técnica» está dos veces en la lista del formato y la fórmula toma la primera,
             #  que lo trata como infraestructura: pide metros y no multiplica por la cantidad. No se usa.)
             ("Adquisicion", "Equipo de capacitación", "Nro de equipos", 6, 18000, 18000),
             ("Adquisicion", "Kit de análisis de suelo portátil", "Nro de equipos", 5, 7200, 7200),
             ("Adquisicion", "Equipos para fumigación", "Nro de equipos", 30, 1200, 1200)]
INTANGIBLES = [("Implementación", "Capacidad humana", "Nro de capacitaciones", 40, 24750, 27000),
               ("Implementación", "Capacidad organizacional", "Nro de capacitaciones", 10, 18000, 18000),
               ("Implementación", "Capacidad de articulación", "Nro de capacitaciones", 6, 24000, 27000)]
DETALLE_ACCION = {"Módulos demostrativos": "parcela de 0.5 ha con riego, reservorio de 60 m3, plantones injertados Hass y caseta",
                  "Equipo de capacitación": "laptop, proyector, GPS, medidor de pH y conductividad, tijeras y serruchos de poda",
                  "Kit de análisis de suelo portátil": "uno por centro poblado",
                  "Equipos para fumigación": "mochilas pulverizadoras a motor, 6 por centro poblado",
                  "Capacidad humana": "escuelas de campo con asistencia técnica en parcela (cada una atiende a un grupo durante 18 meses)",
                  "Capacidad organizacional": "talleres de organización, formalización y manejo de costos",
                  "Capacidad de articulación": "2 pasantías, 2 ruedas de negocios y 2 encuentros comerciales"}
DETALLE_ALT2 = {**DETALLE_ACCION, "Módulos demostrativos": "parcela de 0.5 ha con riego por microaspersión, reservorio de 60 m3, plantones injertados Hass y caseta",
                "Capacidad humana": "asistencia técnica individual en parcela (cada grupo durante 18 meses)"}
# Costos indirectos por bloque (gastos generales, utilidad, IGV) y otros costos: alt 1, alt 2
INDIRECTOS = {"tangibles": {1: (14000, 8000, 15000), 2: (16000, 9000, 17000)},
              "intangibles": {1: (30000, 16000, 27000), 2: (32000, 18000, 29000)}}
OTROS = {1: {"Gestión del proyecto": 33000, "Expediente técnico": 38500, "Supervisión": 27500, "Liquidación": 11000},
         2: {"Gestión del proyecto": 36300, "Expediente técnico": 42350, "Supervisión": 30250, "Liquidación": 12100}}
COMPONENTES = [("Componente 1: tecnología adecuada y accesible (módulos y equipos)", 666000),
               ("Componente 2: productores con capacidades (capacidad humana)", 990000),
               ("Componente 3: organización y articulación comercial", 324000)]


def costos(alt):
    """Costos de una alternativa con las fórmulas del formato: directo, indirecto por bloque, otros y total; y el
    costo de cada acción con su parte de los indirectos (lo que va en el cronograma y en los costos sociales)."""
    i = 4 if alt == 1 else 5  # columna del costo unitario de la alternativa
    r = {"acciones": [], "alt": alt}
    for bloque, filas in (("tangibles", TANGIBLES), ("intangibles", INTANGIBLES)):
        directo = sum(f[3] * f[i] for f in filas)
        ind = sum(INDIRECTOS[bloque][alt])
        r[bloque] = {"directo": directo, "indirecto": ind, "total": directo + ind}
        for f in filas:
            d = f[3] * f[i]
            con = d + d * ind / directo
            assert abs(con - round(con)) < 1e-6, (f[1], con)
            r["acciones"].append({"naturaleza": f[0], "activo": f[1], "unidad": f[2], "cantidad": f[3], "unitario": f[i],
                                  "directo": d, "con_indirectos": round(con), "bloque": bloque, "comp": f[1]})
    r["directo"] = r["tangibles"]["directo"] + r["intangibles"]["directo"]
    r["indirecto"] = r["tangibles"]["indirecto"] + r["intangibles"]["indirecto"]
    r["otros"] = sum(OTROS[alt].values())
    r["total"] = r["directo"] + r["indirecto"] + r["otros"]
    return r


ALT = {1: costos(1), 2: costos(2)}
ALT2_TABLAS = {b: [a for a in ALT[2]["acciones"] if a["bloque"] == b] for b in ("tangibles", "intangibles")}
assert ALT[2]["total"] == 2420000
TOTAL, ALT2_TOTAL = ALT[1]["total"], ALT[2]["total"]  # 2 200 000 y 2 420 000
assert [c for _, c in COMPONENTES] == [ALT[1]["tangibles"]["directo"], ALT[1]["acciones"][4]["directo"],
                                        ALT[1]["acciones"][5]["directo"] + ALT[1]["acciones"][6]["directo"]]

# ------------------------------------------------------------------ 9. gestión
ANIOS_PLAN = 2
LOG, GDE, SEP = "Subgerencia de Logística", "Gerencia de Desarrollo Económico", "Subgerencia de Estudios y Proyectos"
# fila del formato (alt 1), bloque, actividad, inicio, fin, órgano responsable
PLAN = [(21, "Expediente técnico", "Proceso de selección", "04/01/2027", "29/01/2027", LOG),
        (22, "Expediente técnico", "Convocatoria", "01/02/2027", "12/02/2027", LOG),
        (23, "Expediente técnico", "Integración de bases", "15/02/2027", "19/02/2027", LOG),
        (24, "Expediente técnico", "Buena pro", "22/02/2027", "26/02/2027", LOG),
        (25, "Expediente técnico", "Suscripción del contrato", "01/03/2027", "05/03/2027", LOG),
        (26, "Expediente técnico", "Elaboración del expediente técnico", "08/03/2027", "07/05/2027", SEP),
        (28, "Supervisión", "Proceso de selección", "10/05/2027", "21/05/2027", LOG),
        (29, "Supervisión", "Convocatoria", "24/05/2027", "04/06/2027", LOG),
        (30, "Supervisión", "Integración de bases", "07/06/2027", "11/06/2027", LOG),
        (31, "Supervisión", "Buena pro", "14/06/2027", "18/06/2027", LOG),
        (32, "Supervisión", "Suscripción del contrato", "21/06/2027", "25/06/2027", LOG),
        (33, "Supervisión", "Supervisión del proyecto", "01/07/2027", "30/11/2028", GDE),
        (35, "Ejecución", "Proceso de selección", "10/05/2027", "28/05/2027", LOG),
        (36, "Ejecución", "Convocatoria", "31/05/2027", "11/06/2027", LOG),
        (37, "Ejecución", "Integración de bases", "14/06/2027", "18/06/2027", LOG),
        (38, "Ejecución", "Buena pro", "21/06/2027", "25/06/2027", LOG),
        (39, "Ejecución", "Suscripción del contrato", "28/06/2027", "30/06/2027", LOG),
        (40, "Ejecución", "Ejecución contractual de módulos y equipos (infraestructura)", "01/07/2027", "30/06/2028", GDE),
        (41, "Ejecución", "Intangibles (capacitación y asistencia técnica)", "01/07/2027", "15/11/2028", GDE),
        (42, "Ejecución", "Informe de desempeño", "16/11/2028", "30/11/2028", GDE),
        (43, "Ejecución", "Recepción", "01/12/2028", "08/12/2028", GDE),
        (44, "Ejecución", "Liquidación física y financiera", "11/12/2028", "22/12/2028", SEP),
        (45, "Ejecución", "Transferencia", "26/12/2028", "29/12/2028", GDE)]
MODALIDAD = "Administración indirecta – por contrata"
# Solo en el escaneado 07
FUENTE_FINANCIAMIENTO = "Recursos determinados"
OPERADOR = "Gerencia de Desarrollo Económico de la Municipalidad Distrital de Luricocha"
ACUERDO = "Acuerdo de Concejo N° 041-2026-MDL/CM"
ACTA = "Acta de Compromiso de Operación y Mantenimiento N° 003-2026-MDL"

# ------------------------------------------------------------------ 10. sostenibilidad
SOSTENIBILIDAD = [("Órgano técnico responsable de la operación y mantenimiento",
                   "Subgerencia de Desarrollo Agropecuario de la Gerencia de Desarrollo Económico", "ROF de la municipalidad, 2023"),
                  ("Disponibilidad oportuna de recursos",
                   "S/ 98,000 anuales comprometidos desde 2029 en el rubro 07 FONCOMUN", ACTA),
                  ("Arreglos institucionales",
                   "Acta de compromiso de O&M y convenio de cesión en uso de parcelas con la asociación APPALUR", ACTA),
                  ("Capacidad de gestión del operador",
                   "La gerencia ejecutó 3 proyectos productivos entre 2021 y 2025 y cuenta con un técnico nombrado",
                   "Memoria anual 2025 de la municipalidad")]
# tipo (lista del formato), descripción, probabilidad, impacto, mitigación
RIESGOS = [("Mercado", "Caída del precio de la palta en chacra", "Media", "Medio", "Ventas conjuntas y contratos con compradores formales"),
           ("Ambiental", "Sequía prolongada que reduce el rendimiento", "Media", "Alto", "Riego tecnificado y reservorios en los módulos"),
           ("Social", "Baja participación de los productores en las escuelas de campo", "Baja", "Medio",
            "Compromisos firmados y horarios concertados con cada grupo")]

# ------------------------------------------------------------------ 11. cronogramas y O&M
INICIO_CRONOGRAMA = "01/01/2027"  # enero de 2027: el semestre 1 paga el expediente técnico
TIPO_PERIODO, N_PERIODOS = "Semestre", 4
# % de avance por semestre de cada acción (metas físicas, SOLO en la imagen del docx 04); el cronograma financiero
# reparte con esos mismos porcentajes el costo de la acción con sus indirectos
AVANCE = {"Módulos demostrativos": (0, 0.70, 0.30, 0), "Equipo de capacitación": (0, 1.0, 0, 0),
          "Kit de análisis de suelo portátil": (0, 1.0, 0, 0), "Equipos para fumigación": (0, 0.50, 0.50, 0),
          "Capacidad humana": (0, 0.25, 0.40, 0.35), "Capacidad organizacional": (0, 0.30, 0.40, 0.30),
          "Capacidad de articulación": (0, 0, 0.40, 0.60)}
CRONOGRAMA = {a["activo"]: tuple(round(a["con_indirectos"] * p) for p in AVANCE[a["activo"]]) for a in ALT[1]["acciones"]}
CRONOGRAMA_OTROS = {"Gestión del proyecto": (6600, 8800, 8800, 8800), "Expediente técnico": (38500, 0, 0, 0),
                    "Supervisión": (0, 9900, 9900, 7700), "Liquidación": (0, 0, 0, 11000)}
for _a in ALT[1]["acciones"]:
    assert sum(CRONOGRAMA[_a["activo"]]) == _a["con_indirectos"]
for _k, _v in CRONOGRAMA_OTROS.items():
    assert sum(_v) == OTROS[1][_k]
PERIODOS = [sum(v[i] for v in CRONOGRAMA.values()) + sum(v[i] for v in CRONOGRAMA_OTROS.values()) for i in range(4)]
assert sum(PERIODOS) == TOTAL

INICIO_OPERACION = "01/01/2029"
# O&M anual constante en los 10 años: personal, bienes, servicios, otros (mantenimiento) y actividades (operación)
OM_SIN = {"Personal": 30000, "Bienes": 4000, "Servicios": 3000, "Otros": 1000, "Actividades": 12000}
OM_PERSONAL_DICE = 42000  # FE DE ERRATAS (08) sobre el docx 04: el personal con proyecto es 48 000
OM_CON = {1: {"Personal": 48000, "Bienes": 9000, "Servicios": 8000, "Otros": 3000, "Actividades": 30000},
          2: {"Personal": 48000, "Bienes": 12000, "Servicios": 10000, "Otros": 3000, "Actividades": 33000}}

# ------------------------------------------------------------------ 12. evaluación social
# Valor neto de la producción (hoja Agricola): sin y con proyecto. Por PRODUCTOR y año, no por hectárea.
HA_POR_PRODUCTOR = 0.6
VNP = {"sin": {"productores": PRODUCTORES, "kg_ha": 8000, "kg_productor": 4800, "venta": 0.80, "costo": 1.20, "precio": 3.00},
       "con": {"productores": PRODUCTORES, "kg_ha": 9200, "kg_productor": 5520, "venta": 0.86, "costo": 1.18, "precio": 3.00}}
for _v in VNP.values():
    assert abs(_v["kg_ha"] * HA_POR_PRODUCTOR - _v["kg_productor"]) < 1e-6


def vnp(s):
    v = VNP[s]
    vbp = v["productores"] * v["kg_productor"] * v["venta"] * v["precio"]  # =C7*C19*C31*C55
    ct = v["productores"] * v["kg_productor"] * v["costo"]  # =C7*C19*C43
    return round(vbp, 2), round(ct, 2), round(vbp - ct, 2)


BENEFICIO_ANUAL = round(vnp("con")[2] - vnp("sin")[2], 2)  # 472 320 cada año, del 1 al 10
# Factores de corrección (Anexo 11 de la Directiva, sierra) y composición del costo de cada acción
FC = {"nt": 1 / 1.18, "t": 1.08, "cal": 0.79, "semi": 0.60, "nocal": 0.42, "comb": 0.735}
FC_ROTULO = {"nt": "Insumo no transable", "t": "Insumo transable", "cal": "Mano de obra calificada",
             "semi": "Mano de obra semicalificada", "nocal": "Mano de obra no calificada", "comb": "Combustibles"}
COMPOSICION = {"Módulos demostrativos": {"nt": 0.55, "t": 0.15, "cal": 0.10, "nocal": 0.20},
               "Equipo de capacitación": {"nt": 0.30, "t": 0.70},
               "Kit de análisis de suelo portátil": {"t": 1.0},
               "Equipos para fumigación": {"nt": 0.40, "t": 0.60},
               "Capacidad humana": {"nt": 0.20, "cal": 0.75, "comb": 0.05},
               "Capacidad organizacional": {"nt": 0.20, "cal": 0.80},
               "Capacidad de articulación": {"nt": 0.50, "cal": 0.50}}
# O&M incremental: el personal es mano de obra calificada; bienes, servicios y otros, insumo no transable;
# la operación, 60 % insumo no transable y 40 % mano de obra calificada
COMPOSICION_OM = {"Personal": {"cal": 1.0}, "Bienes": {"nt": 1.0}, "Servicios": {"nt": 1.0}, "Otros": {"nt": 1.0},
                  "Actividades": {"nt": 0.60, "cal": 0.40}}


def van(tasa, flujo):
    return sum(f / (1 + tasa) ** t for t, f in enumerate(flujo))


def tir(flujo):
    a, b = -0.9, 10.0
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if van(m, flujo) > 0 else (a, m)
    return (a + b) / 2


def evaluacion(alt):
    """Flujo a precios sociales como lo arma el formato: =VNA(8%; años 1 a 10) + año 0 y =TIR(años 0 a 10)."""
    inversion = sum(a["con_indirectos"] * sum(p * FC[k] for k, p in COMPOSICION[a["comp"]].items()) for a in ALT[alt]["acciones"])
    inversion += ALT[alt]["otros"] / 1.18
    incremental = {k: OM_CON[alt][k] - OM_SIN[k] for k in OM_SIN}
    om = sum(incremental[k] * sum(p * FC[c] for c, p in COMPOSICION_OM[k].items()) for k in OM_SIN)
    flujo = [-inversion] + [BENEFICIO_ANUAL - om] * ANIOS_FUNCIONAMIENTO
    return {"inversion_social": round(inversion, 2), "om_social": round(om, 2), "om_mercado": sum(incremental.values()),
            "flujo": flujo, "van": round(van(TSD, flujo), 2), "tir": round(tir(flujo), 4),
            # sin redondear: las celdas con fórmula de la ficha se comparan con 1e-6 de tolerancia
            "van_x": van(TSD, flujo), "tir_x": tir(flujo), "inversion_social_x": inversion}


EVAL = {1: evaluacion(1), 2: evaluacion(2)}

# ------------------------------------------------------------------ 13. marco lógico y anexos
MARCO = {"fin_medio": "Encuesta de ingresos a los productores de palto, línea de base y evaluación ex post",
         "fin_supuesto": "El precio de la palta en chacra se mantiene sobre S/ 2.50 por kg",
         "proposito_indicador": "240 productores de palto acceden al servicio de asistencia técnica y capacitación al segundo año de ejecución",
         "proposito_medio": "Padrón de productores asistidos y registros de visitas de la Gerencia de Desarrollo Económico",
         "proposito_supuesto": "Los productores participan en las escuelas de campo y aplican lo aprendido en sus parcelas",
         "componentes": ["5 módulos demostrativos instalados y en operación al mes 12",
                         "40 escuelas de campo concluidas con 240 productores capacitados al mes 23",
                         "1 cooperativa inscrita y 2 ruedas de negocios realizadas al mes 23"]}
BENEFICIARIO = {"nombre": "Teodosio", "apellido": "Huamán Ccorahua", "dni": "28451973",
                "correo": "appalur.luricocha@correo.example", "celular": "966 555 014",
                "organizacion": "Asociación de Productores de Palto del Valle de Luricocha (APPALUR)"}
PADRON_MUESTRA = [("Teodosio", "Huamán Ccorahua", "28451973", "Luricocha", 0.8), ("Marcelina", "Quispe Ñaupa", "28460215", "Luricocha", 0.5),
                  ("Félix", "Ccente Pariona", "28477390", "Huayllay", 0.6), ("Justina", "Aguilar Curo", "28481126", "Huayllay", 0.7),
                  ("Alejandro", "Yaranga Lapa", "28493874", "Azángaro", 0.5), ("Paulina", "Taipe Huicho", "28502291", "Intay", 0.6),
                  ("Mauro", "Figueroa Ñahui", "28515508", "San Pedro de Pampay", 0.5)]

# ================================================================== utilidades


def miles(n):
    return f"{n:,.0f}".replace(",", " ")


def soles(n):
    return f"S/ {n:,.2f}"


def pct(p, dec=0):
    return f"{p * 100:.{dec}f} %"


def tabla_verificacion():
    """Cuadre del caso con las reglas de la FTE y las fórmulas del formato."""
    lineas = []
    for alt in (1, 2):
        c, e = ALT[alt], EVAL[alt]
        modulos = c["acciones"][0]["directo"]
        lineas += [f"Alternativa {alt}",
                   f"  costo directo {miles(c['directo'])} + indirectos {miles(c['indirecto'])} + otros {miles(c['otros'])} "
                   f"= total {miles(c['total'])} ({c['total'] / UIT:.0f} UIT; tope {TOPE_UIT} UIT = {miles(TOPE_UIT * UIT)})",
                   f"  estructura {pct(c['directo'] / c['total'], 1)} / {pct(c['indirecto'] / c['total'], 1)} / {pct(c['otros'] / c['total'], 1)} (regla 90/5/5)",
                   f"  módulos demostrativos {miles(modulos)} = {pct(modulos / c['total'], 1)} del costo total (máximo 30 %); "
                   f"{c['acciones'][0]['cantidad']} módulos en {len(LOCALIDADES)} centros poblados (mínimo por CP: {min(l[2] for l in LOCALIDADES)} productores)",
                   f"  costo directo por productor {miles(c['directo'] / PRODUCTORES)} = {c['directo'] / PRODUCTORES / UIT:.2f} UIT (referencia 1.5 UIT)",
                   f"  inversión a precios sociales {miles(e['inversion_social'])}; O&M incremental social {miles(e['om_social'])} por año; "
                   f"VAN (8 %) {miles(e['van'])}; TIR {pct(e['tir'], 2)}"]
    lineas += [f"Cronograma financiero alt. 1 por semestre: {', '.join(miles(p) for p in PERIODOS)} = {miles(sum(PERIODOS))}",
               f"VNP sin proyecto {miles(vnp('sin')[2])}; con proyecto {miles(vnp('con')[2])}; beneficio incremental anual {miles(BENEFICIO_ANUAL)}",
               f"Horizonte: {ANIOS_EJECUCION} años de ejecución + {ANIOS_FUNCIONAMIENTO} de funcionamiento = {ANIOS_EJECUCION + ANIOS_FUNCIONAMIENTO}"]
    return lineas


def _importar():
    """Las librerías de documentos solo hacen falta para generar; el esperado importa los datos sin ellas."""
    global openpyxl, Font, PatternFill, Alignment, Document, Cm, Pt, Image, ImageDraw, ImageFilter, ImageFont, Presentation
    global PCm, PPt, colors, A4, ParagraphStyle, getSampleStyleSheet, cm, ImageReader, canvas, Paragraph, SimpleDocTemplate
    global Spacer, Table, TableStyle, PageBreak, estilos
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
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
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
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e3ecd9")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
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
    carpeta = os.environ.get("FUENTES_CASO")
    for n in ([str(Path(carpeta) / nombres[0])] if carpeta else []) + nombres:
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default(size=tam)


def imagen_tabla(filas, anchos, titulo, escala=2, pie=AVISO, notas=()):
    """Dibuja una tabla como imagen (simula una captura o un cuadro pegado)."""
    alto_f = 26 * escala
    W = sum(anchos) * escala + 20 * escala
    H = (len(filas) + 3 + len(notas)) * alto_f + 20 * escala
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f, fb = fuente(12 * escala), fuente(14 * escala, True)
    d.text((10 * escala, 6 * escala), titulo, fill="black", font=fb)
    y = 10 * escala + alto_f
    for i, fila in enumerate(filas):
        x = 10 * escala
        for w, celda in zip(anchos, fila):
            d.rectangle([x, y, x + w * escala, y + alto_f], outline=(90, 90, 90), width=escala, fill=(227, 236, 217) if i == 0 else None)
            d.text((x + 4 * escala, y + 6 * escala), str(celda), fill="black", font=fb if i == 0 else f)
            x += w * escala
        y += alto_f
    for n in notas:
        d.text((10 * escala, y + 6 * escala), n, fill="black", font=f)
        y += alto_f
    if pie:
        d.text((10 * escala, y + 8 * escala), pie, fill=(200, 30, 30), font=fuente(10 * escala))
    return im


def png(im, desenfoque=0.0):
    if desenfoque:
        im = im.filter(ImageFilter.GaussianBlur(desenfoque))
    b = io.BytesIO()
    im.save(b, "PNG")
    b.seek(0)
    return b


def filas_costos(alt):
    c = ALT[alt]
    filas = [["Naturaleza", "Activo", "Unidad de medida", "Cantidad", "Costo unitario (S/)", "Costo directo (S/)"]]
    for a in c["acciones"]:
        filas.append([a["naturaleza"].replace("Adquisicion", "Adquisición"), a["activo"], a["unidad"], a["cantidad"], miles(a["unitario"]), miles(a["directo"])])
    return filas


# ================================================================== 01 resumen ejecutivo (PDF con texto)

def doc01():
    c1, c2, e1, e2 = ALT[1], ALT[2], EVAL[1], EVAL[2]
    e = [P("MUNICIPALIDAD DISTRITAL DE LURICOCHA – " + UF.upper(), "Title"),
         P("RESUMEN EJECUTIVO DE LA FICHA TÉCNICA ESTÁNDAR DE APOYO AL DESARROLLO PRODUCTIVO AGROPECUARIO", "Heading2"),
         P(f"<b>Nombre del proyecto:</b> {PROYECTO}."),
         P("1. Datos generales", "Heading3"),
         tabla([["Dato", "Valor"],
                ["Nivel de gobierno de la Unidad Formuladora", "Gobierno local"],
                ["Entidad", ENTIDAD],
                ["Unidad orgánica a la que pertenece la UF", UF],
                ["Responsable de la Unidad Formuladora", UF_RESPONSABLE],
                ["Tipología del proyecto", "Apoyo al desarrollo productivo agropecuario"],
                ["Naturaleza de intervención", "Mejoramiento"],
                ["Cadena productiva (una sola)", f"{CADENA} (variedades Hass y Fuerte)"],
                ["Tipo de proyecto", "Agrícola"],
                ["Indicador de brecha", "Porcentaje de productores agropecuarios sin servicio de asistencia técnica (unidad: productores asistidos)"],
                ["Contribución al cierre de brecha", f"{BRECHA_CONTRIBUCION} productores asistidos: los {PRODUCTORES} que atenderá el proyecto menos los "
                 f"{OFERTA_OPTIMIZADA} que ya cubre la oferta optimizada"]], [6.5, 11.3], fuente=8),
         P("2. Localización", "Heading3"),
         P(f"El área de estudio y el área de influencia coinciden: son los cinco centros poblados del distrito de {DISTRITO}, "
           f"provincia de {PROVINCIA}, departamento de {DEPARTAMENTO}, donde viven los productores de palto. La altitud promedio "
           f"de las parcelas, medida con GPS por el equipo formulador, es de {miles(ALTITUD_RESUMEN)} msnm."),
         tabla([["N°", "Departamento", "Provincia", "Distrito", "Centro poblado", "Productores de palto", "Hectáreas de palto"]] +
               [[i + 1, DEPARTAMENTO, PROVINCIA, DISTRITO, l[1], l[2], f"{l[3]:.1f}"] for i, l in enumerate(LOCALIDADES)] +
               [["", "", "", "", "Total", PRODUCTORES, f"{HECTAREAS:.1f}"]], [1, 2.6, 2.4, 2.4, 3.8, 2.8, 2.8]),
         P("3. Unidad productora", "Heading3"),
         P(f"La unidad productora del servicio es la {UP_SEDE} (tipo de unidad productora: Gerencia de Desarrollo Económico de un "
           f"gobierno local; departamento de {DEPARTAMENTO}). Su diagnóstico está en la presentación 05."),
         P("4. Población afectada", "Heading3"),
         P(f"La población afectada son las {PRODUCTORES} familias productoras de palto, que suman {POB_AFECTADA_RESUMEN} habitantes "
           f"(4 personas por familia, proyección del INEI), todos de ámbito rural. El distrito de {DISTRITO} tiene {miles(POB_DISTRITO)} "
           "habitantes entre la capital (urbana) y sus anexos rurales, según el Censo de Población y Vivienda 2017 del INEI."),
         P("5. Problema, causas y efectos", "Heading3"),
         P(f"Problema central: los productores tienen limitado acceso a los servicios de apoyo para el fortalecimiento de la cadena "
           f"productiva de {CADENA.lower()}. Se analizan cuatro causas directas, cada una con dos causas indirectas."),
         tabla([["Causa directa", "Sustento (evidencias)", "Causas indirectas"]] +
               [[cd.strip(), sus, "; ".join(x.strip() for x in ci)] for cd, sus, ci in CAUSAS], [4.2, 8.2, 5.4], fuente=7.5),
         P(f"Efecto directo: {EFECTO_DIRECTO[0].strip().lower()}. Sustento: {EFECTO_DIRECTO[1]} Efectos indirectos: (1) "
           f"{EFECTOS_INDIRECTOS[0][0].replace('  ', ' ').lower()}: {EFECTOS_INDIRECTOS[0][1]} (2) "
           f"{EFECTOS_INDIRECTOS[1][0].lower()}: {EFECTOS_INDIRECTOS[1][1]}"),
         P("6. Objetivo, medios fundamentales y acciones", "Heading3"),
         P(f"Objetivo central: los productores tienen acceso a los servicios de apoyo para el fortalecimiento de la cadena productiva de "
           f"{CADENA.lower()}. El medio fundamental 8 (colectivismo en la producción y comercialización) no tiene acciones en este proyecto."),
         tabla([["Medio fundamental", "Naturaleza", "Activo sobre el que se actúa"]] +
               [[f"{n}. {MEDIOS[n - 1].strip()}", nat.replace("Adquisicion", "Adquisición").replace("implementacion", "Implementación").replace("implementación", "Implementación"),
                 act.strip().rstrip(".")] for _f, n, nat, act, _t in ACCIONES_MEDIOS], [7.6, 2.6, 7.6], fuente=7.5),
         P("7. Alternativas de solución (dos)", "Heading3"),
         P(f"<b>{ALT1_NOMBRE}</b> y <b>{ALT2_NOMBRE}</b>. Las dos alternativas comprenden las mismas acciones y se diferencian en la "
           "tecnología de riego de los módulos y en la forma de la asistencia técnica (ver el documento 04)."),
         tabla([["Tipo de acción", "Acciones (en este orden, iguales en las dos alternativas)"],
                ["Excluyentes", "; ".join(f"({i + 1}) {a.strip()}" for i, a in enumerate(ACC_EXCLUYENTES))],
                ["Independientes", "; ".join(f"({i + 1}) {a.strip()}" for i, a in enumerate(ACC_INDEPENDIENTES))],
                ["Complementarias", "; ".join(f"({i + 1}) {a.strip()}" for i, a in enumerate(ACC_COMPLEMENTARIAS))]], [3.2, 14.6], fuente=7.5),
         P("8. Horizonte de evaluación", "Heading3"),
         P(f"Periodo de ejecución del proyecto: {ANIOS_EJECUCION} años (2027 y 2028). Periodo de funcionamiento: {ANIOS_FUNCIONAMIENTO} "
           f"años (2029 a 2038). Horizonte de evaluación: {ANIOS_EJECUCION + ANIOS_FUNCIONAMIENTO} años."),
         P("9. Resumen de costos de inversión a precios de mercado", "Heading3"),
         tabla([["Concepto", "Alternativa 1 (S/)", "Alternativa 2 (S/)"],
                ["Costo directo (módulos, equipos e intangibles)", miles(c1["directo"]), miles(c2["directo"])],
                ["Costos indirectos (gastos generales, utilidad e IGV)", miles(c1["indirecto"]), miles(c2["indirecto"])],
                ["Otros costos (gestión, expediente técnico, supervisión y liquidación)", miles(c1["otros"]), miles(c2["otros"])],
                ["Costo total de inversión", miles(c1["total"]), miles(c2["total"])],
                ["Costo directo por productor", miles(c1["directo"] / PRODUCTORES), miles(c2["directo"] / PRODUCTORES)]], [9.8, 4, 4]),
         P(f"La alternativa 1 cuesta {c1['total'] / UIT:.0f} UIT (UIT 2026 = S/ {miles(UIT)}), por debajo del tope de {TOPE_UIT} UIT "
           f"(S/ {miles(TOPE_UIT * UIT)}) de la ficha técnica estándar; su estructura es 90 % de costo directo, 5 % de indirectos y 5 % de "
           f"otros costos; el costo directo por productor equivale a 1.5 UIT y los módulos demostrativos representan el "
           f"{pct(c1['acciones'][0]['directo'] / c1['total'], 1)} del costo total (máximo 30 %). El detalle está en el documento 04."),
         P("10. Evaluación social", "Heading3"),
         P(f"Beneficio: incremento del valor neto de la producción de palta de los {PRODUCTORES} productores, S/ {miles(BENEFICIO_ANUAL)} "
           f"por año desde el primer año de funcionamiento (igual en las dos alternativas; cálculo en el archivo 02). Tasa social de "
           f"descuento: 8 %. Factores de corrección de la sierra según el Anexo 11."),
         tabla([["Indicador (a precios sociales)", "Alternativa 1", "Alternativa 2"],
                ["Costo de inversión a precios sociales (S/)", miles(e1["inversion_social"]), miles(e2["inversion_social"])],
                ["Valor actual neto, VAN (S/)", miles(e1["van"]), miles(e2["van"])],
                ["Tasa interna de retorno, TIR", pct(e1["tir"], 2), pct(e2["tir"], 2)]], [9.8, 4, 4]),
         P("Se selecciona la alternativa 1 por su mayor VAN social y su menor costo por productor."),
         P("11. Gestión", "Heading3"),
         P(f"Modalidad de ejecución de las dos alternativas: {MODALIDAD.lower()}. El plan de implementación de la alternativa 1 dura "
           f"{ANIOS_PLAN} años (de enero de 2027 a diciembre de 2028); el de la alternativa 2 tendría la misma duración, sin fechas definidas."),
         P("12. Marco lógico", "Heading3"),
         tabla([["Nivel", "Indicador", "Medio de verificación", "Supuesto"],
                ["Fin", "Incremento del ingreso de las familias productoras de palto", MARCO["fin_medio"], MARCO["fin_supuesto"]],
                ["Propósito", MARCO["proposito_indicador"], MARCO["proposito_medio"], MARCO["proposito_supuesto"]]] +
               [[f"Componente {i + 1}", ind, "Informes mensuales del supervisor y actas de entrega", "Los proveedores cumplen los plazos contratados"]
                for i, ind in enumerate(MARCO["componentes"])], [2.4, 5.6, 5.2, 4.6], fuente=7.5),
         P(f"Luricocha, 20 de noviembre de 2026. {UF_RESPONSABLE}, responsable de la Unidad Formuladora.")]
    pdf("01_Resumen_Ejecutivo_FTE_ADP_Palto_Luricocha.pdf", e)


# ================================================================== 02 padrón y valor neto de la producción (XLSX)

def doc02():
    wb = openpyxl.Workbook()
    negrita, relleno = Font(bold=True), PatternFill("solid", fgColor="E3ECD9")

    def hoja(ws, titulo, filas, anchos):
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
        for j, a in enumerate(anchos):
            ws.column_dimensions[chr(65 + j)].width = a

    ws = wb.active
    ws.title = "Padrón por centro poblado"
    hoja(ws, f"Padrón de productores de palto del distrito de {DISTRITO}, 2026 (resumen por centro poblado)",
         [["Centro poblado", "Productores (familias)", "Hectáreas de palto", "Hectáreas por productor", "Socios de APPALUR"]] +
         [[l[1], l[2], l[3], HA_POR_PRODUCTOR, s] for l, s in zip(LOCALIDADES, (22, 14, 10, 7, 5))] +
         [["Total", PRODUCTORES, HECTAREAS, HA_POR_PRODUCTOR, 58]], [26, 22, 20, 24, 20])

    ws = wb.create_sheet("Registro Anexo 01")
    b = BENEFICIARIO
    hoja(ws, "Registro de beneficiarios de asistencia técnica (Anexo 01 de la FTE)",
         [["Campo", "Dato"], ["Nombre del beneficiario", b["nombre"]], ["Apellido del beneficiario", b["apellido"]],
          ["N° de documento de identidad", b["dni"]], ["Correo electrónico", b["correo"]], ["Celular / teléfono", b["celular"]],
          ["Organización de productores a la que pertenece", b["organizacion"]], ["", ""],
          ["Nota", "El Anexo 01 del formato admite un solo registro: se consigna al presidente de la asociación, que suscribe el "
                   "registro en representación de los 240 beneficiarios. La muestra de abajo es solo referencial."], ["", ""],
          ["Muestra del padrón (no va en el Anexo 01)", ""], ["Nombres y apellidos", "DNI / centro poblado / hectáreas"]] +
         [[f"{n} {a}", f"{d} / {cp} / {ha}"] for n, a, d, cp, ha in PADRON_MUESTRA[1:]], [48, 70])

    ws = wb.create_sheet("VNP palto")
    s, c = VNP["sin"], VNP["con"]
    hoja(ws, "Valor neto de la producción de palta, a precios sociales (constante en los 10 años de funcionamiento)",
         [["Concepto", "Unidad", "Sin proyecto", "Con proyecto"],
          ["Producto", "", CADENA, CADENA],
          ["N° de productores agrícolas", "familias", s["productores"], c["productores"]],
          ["Superficie de palto", "hectáreas", HECTAREAS, HECTAREAS],
          ["Rendimiento por hectárea (referencial)", "kg por ha por año", s["kg_ha"], c["kg_ha"]],
          ["Producción por productor (0.6 ha por productor)", "kg por productor por año", s["kg_productor"], c["kg_productor"]],
          ["Porcentaje de la producción que sale a la venta", "%", s["venta"], c["venta"]],
          ["Costo de producción", "S/ por kg", s["costo"], c["costo"]],
          ["Precio de venta en chacra", "S/ por kg", s["precio"], c["precio"]],
          ["Valor bruto de la producción", "S/ por año", vnp("sin")[0], vnp("con")[0]],
          ["Costo total", "S/ por año", vnp("sin")[1], vnp("con")[1]],
          ["Valor neto de la producción", "S/ por año", vnp("sin")[2], vnp("con")[2]],
          ["Valor neto de la producción incremental (beneficio directo)", "S/ por año", "", BENEFICIO_ANUAL],
          ["", "", "", ""],
          ["Nota", "El formato pide la producción por PRODUCTOR y año (no por hectárea) y el número de productores (no de hectáreas). "
                   "El precio es el mismo sin y con proyecto. El proyecto no tiene productos pecuarios ni forestales.", "", ""]],
         [52, 26, 16, 16])
    for fila in ws.iter_rows(min_row=10, max_row=10, min_col=3, max_col=4):
        for celda in fila:
            celda.number_format = "0%"

    ws = wb.create_sheet("Beneficios por año")
    hoja(ws, "Beneficios sociales directos del proyecto (iguales en las dos alternativas)",
         [["Año", "Beneficio directo (S/)", "Observación"], [0, 0, "Años de ejecución 2027-2028: sin beneficios"]] +
         [[a, BENEFICIO_ANUAL, f"Año {a} de funcionamiento ({2028 + a})"] for a in range(1, 11)], [10, 24, 46])

    ws = wb.create_sheet("Precios sociales")
    filas = [["Alternativa 1: acción (activo)", "Costo con indirectos (S/)", ""] + [FC_ROTULO[k] for k in FC]]
    for a1 in ALT[1]["acciones"]:
        filas.append([a1["activo"], a1["con_indirectos"], ""] + [COMPOSICION[a1["comp"]].get(k, "") for k in FC])
    filas += [[""] * 9, ["Alternativa 2: acción", "Costo con indirectos (S/)", ""] + [FC_ROTULO[k] for k in FC]]
    for a2 in ALT2_TABLAS["tangibles"] + ALT2_TABLAS["intangibles"]:
        filas.append([a2["activo"], a2["con_indirectos"], ""] + [COMPOSICION[a2["comp"]].get(k, "") for k in FC])
    fila_factores = 5 + len(filas)
    filas += [[""] * 9, ["Factor de corrección (sierra)", "", ""] + [round(FC[k], 4) for k in FC], [""] * 9,
              ["Costos de operación y mantenimiento incrementales", "", ""] + [FC_ROTULO[k] for k in FC]]
    for k, comp in COMPOSICION_OM.items():
        filas.append([{"Actividades": "Operación (actividades)"}.get(k, f"Mantenimiento: {k.lower()}"), "", ""] + [comp.get(c_, "") for c_ in FC])
    filas += [[""] * 9, ["Nota", "Gestión, expediente técnico, "
                                  "supervisión y liquidación se corrigen con 1/1.18 (lo calcula el formato).", ""] + [""] * 6]
    hoja(ws, "Composición porcentual del costo de cada acción para pasar a precios sociales", filas, [44, 18, 18, 14, 14, 14, 14, 14, 14])
    for fila in ws.iter_rows(min_row=5, max_row=4 + len(filas), min_col=4, max_col=9):
        for celda in fila:
            if isinstance(celda.value, float) and celda.value <= 1 and celda.row != fila_factores:
                celda.number_format = "0%"
    wb.save(SALIDA / "02_Padron_Productores_y_VNP_Palto.xlsx")


# ================================================================== 03 oficio de la Agencia Agraria (PDF con texto)

def doc03():
    anios = list(range(2021, 2026))
    e = [P("GOBIERNO REGIONAL DE AYACUCHO – DIRECCIÓN REGIONAL AGRARIA – AGENCIA AGRARIA HUANTA", "Title"),
         P("OFICIO N° 0312-2026-GRA/DRAA-AAH", "Heading2"),
         P("Huanta, 6 de octubre de 2026"),
         P(f"Señora {UF_RESPONSABLE}, responsable de la Unidad Formuladora de la {ENTIDAD}."),
         P("Asunto: remite información del área de estudio para la ficha técnica del proyecto de la cadena productiva de palto."),
         P("En atención a su solicitud, se alcanza el diagnóstico físico y de servicios del ámbito de los cinco centros poblados."),
         P("1. Suelos de la zona de interés", "Heading3"),
         P("Se analizan dos tipos de suelo en las 144 hectáreas de palto (1 440 000 m2)."),
         tabla([["Tipo de suelo", "Área (m2)", "Descripción", "Fuente de información"]] + [[t, miles(a), d, f] for t, a, d, f in SUELOS], [3.4, 2.4, 6.8, 5.2]),
         P(f"Fuente del croquis de ubicación de los beneficiarios: {FUENTE_CROQUIS}. Fuente del croquis de potencialidad del cultivo: {FUENTE_POTENCIALIDAD}."),
         P("2. Clima", "Heading3"),
         tabla([["Altitud promedio (msnm)", "Temperatura promedio anual (°C)", "Humedad relativa (%)", "Precipitación anual (mm)", "Fuente"],
                [miles(ALTITUD_OFICIO), f"{TEMPERATURA_DICE:.1f}", HUMEDAD, PRECIPITACION, FUENTE_CLIMA]], [3.4, 4, 3.2, 3.4, 3.8]),
         P("3. Accesibilidad y dinámica económica", "Heading3"),
         P(ACCESIBILIDAD),
         P("4. Servicios públicos, recursos e insumos y vías", "Heading3"),
         tabla([["Servicio público", "Descripción"]] + [list(s) for s in SERVICIOS], [4.2, 13.6]),
         Spacer(1, 6),
         tabla([["Recurso o insumo disponible", "Descripción"]] + [list(r) for r in RECURSOS], [4.2, 13.6]),
         Spacer(1, 6),
         tabla([["Vía", "Descripción"]] + [list(v) for v in VIAS], [6.2, 11.6]),
         P("5. Población y servicio de asistencia técnica", "Heading3"),
         P(f"Según el padrón agrario de esta Agencia, las familias productoras de palto de los cinco centros poblados suman "
           f"{miles(POB_AFECTADA_OFICIO)} habitantes (4.2 personas por familia). De acuerdo con nuestro registro, la municipalidad asistió "
           f"técnicamente a {ASISTIDOS_2025_OFICIO} productores de palto en el año 2025."),
         tabla([["Año"] + anios, ["Productores asistidos por la municipalidad (registro de la Agencia Agraria)"] + ASISTIDOS_GDE[:4] + [ASISTIDOS_2025_OFICIO]],
               [7.8, 2, 2, 2, 2, 2]),
         P("Es cuanto se informa para los fines pertinentes. Atentamente, Ing. Wilfredo Ccoyllo Ruiz, director de la Agencia Agraria Huanta.")]
    pdf("03_Oficio_Agencia_Agraria_Huanta_Area_de_Estudio.pdf", e)


# ================================================================== 04 planteamiento técnico y costos (DOCX)

def doc04():
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(1.8)

    def tabla_doc(filas, tam=8, anchos=None):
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
                if anchos:
                    celda.width = Cm(anchos[j])
        d.add_paragraph()

    d.add_heading("Planteamiento técnico, costos, cronograma y operación y mantenimiento", 0)
    d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
    d.add_paragraph(f"Proyecto: {PROYECTO}.")

    d.add_heading("1. Servicio y brecha", 1)
    d.add_paragraph(f"Definición y caracterización del servicio: {SERVICIO_DEFINICION}")
    d.add_paragraph(f"Parámetros y supuestos de la demanda: {DEMANDA_SUPUESTOS}")
    d.add_paragraph(f"Parámetros y supuestos de la oferta: {OFERTA_SUPUESTOS}")

    d.add_heading("2. Análisis técnico", 1)
    d.add_paragraph(f"Tamaño: {TAMANO}")
    d.add_paragraph(f"Localización: {LOCALIZACION}")
    d.add_paragraph("Tecnología: se comparan dos tecnologías de riego para los módulos demostrativos y se define la metodología de capacitación.")
    tabla_doc([["Proceso", "Tipo de factor productivo", "Activo", "Tipo de tecnología", "Factor condicionante 1", "Factor condicionante 2",
                "Factor condicionante 3", "Sustento"]] +
              [[p, f, a, t, *(fs + ["-"] * (3 - len(fs))), s] for p, f, a, t, fs, s in TECNOLOGIAS], tam=7)
    d.add_paragraph(f"Medidas de reducción del riesgo de desastres: {MEDIDAS_RIESGO}")
    d.add_heading("Resumen de las alternativas técnicas", 2)
    tabla_doc([["Aspecto", "Alternativa 1", "Alternativa 2"]] +
              [[r, a, b] for r, a, b in zip(("Tamaño", "Localización", "Tecnología", "Resultado final", "Características relevantes",
                                             "Documentos que respaldan el planteamiento"), RESUMEN_ALT1, RESUMEN_ALT2)], tam=7.5)

    d.add_heading("3. Metas físicas de la alternativa 1", 1)
    tabla_doc([["N°", "Naturaleza de la acción", "Activo", "Unidad de medida", "Cantidad", "Detalle"]] +
              [[i + 1, a["naturaleza"].replace("Adquisicion", "Adquisición"), a["activo"], a["unidad"], a["cantidad"], DETALLE_ACCION[a["activo"]]]
               for i, a in enumerate(ALT[1]["acciones"])], tam=7.5)
    d.add_heading("Metas físicas de la alternativa 2", 2)
    d.add_paragraph("La alternativa 2 tiene las mismas metas físicas; cambia la tecnología de riego de los módulos y la asistencia técnica es individual.")
    tabla_doc([["N°", "Naturaleza de la acción", "Activo", "Unidad de medida", "Cantidad", "Detalle"]] +
              [[i + 1, a["naturaleza"].replace("Adquisicion", "Adquisición"), a["activo"], a["unidad"], a["cantidad"], DETALLE_ALT2[a["activo"]]]
               for i, a in enumerate(ALT[2]["acciones"])], tam=7.5)

    for alt, nombre in ((1, ALT1_NOMBRE), (2, ALT2_NOMBRE)):
        c = ALT[alt]
        d.add_heading(f"{3 + alt}. Costos de inversión a precios de mercado – {nombre}", 1)
        d.add_paragraph("Los costos unitarios son directos: no incluyen gastos generales, utilidad ni IGV, que se presentan aparte por bloque.")
        tabla_doc(filas_costos(alt), tam=7.5)
        gt, ut, it = INDIRECTOS["tangibles"][alt]
        gi, ui, ii = INDIRECTOS["intangibles"][alt]
        tabla_doc([["Concepto", "Módulos y equipos (S/)", "Intangibles (S/)"],
                   ["Subtotal de costo directo", miles(c["tangibles"]["directo"]), miles(c["intangibles"]["directo"])],
                   ["Gastos generales", miles(gt), miles(gi)], ["Utilidad", miles(ut), miles(ui)],
                   ["Impuesto general a las ventas (IGV)", miles(it), miles(ii)],
                   ["Subtotal de costos indirectos", miles(c["tangibles"]["indirecto"]), miles(c["intangibles"]["indirecto"])],
                   ["Costo total del bloque", miles(c["tangibles"]["total"]), miles(c["intangibles"]["total"])]], tam=7.5)
        tabla_doc([["Otros costos", "Monto (S/)"]] + [[k, miles(v)] for k, v in OTROS[alt].items()] +
                  [["Subtotal de otros costos", miles(c["otros"])], [f"COSTO TOTAL DE INVERSIÓN DE LA ALTERNATIVA {alt}", miles(c["total"])]], tam=7.5)

    d.add_heading("6. Costos por componente de la alternativa 1 (Anexo 02 de la FTE)", 1)
    g = [sum(INDIRECTOS[b][1][i] for b in INDIRECTOS) for i in range(3)]
    tabla_doc([["Concepto", "Costo (S/)"]] + [[n, miles(v)] for n, v in COMPONENTES] +
              [["Total de costos directos (A)", miles(ALT[1]["directo"])], ["Gastos generales", miles(g[0])], ["Utilidad", miles(g[1])],
               ["Impuesto general a las ventas (IGV)", miles(g[2])], ["Total de costos indirectos (B)", miles(ALT[1]["indirecto"])]] +
              [[k, miles(v)] for k, v in OTROS[1].items()] +
              [["Otros costos (C)", miles(ALT[1]["otros"])], ["Costo total de inversión (A) + (B) + (C)", miles(TOTAL)]], tam=7.5)

    d.add_heading("7. Cronograma de inversión de la alternativa 1", 1)
    d.add_paragraph(f"Fecha prevista de inicio de la ejecución: enero de 2027 ({INICIO_CRONOGRAMA}). Tipo de periodo: semestre. Número de "
                    f"periodos: {N_PERIODOS}. El semestre 1 (enero a junio de 2027) corresponde al expediente técnico y a los procesos de "
                    "selección; la ejecución contractual empieza el 01/07/2027. Cada acción se programa con su costo directo más la parte "
                    "proporcional de los costos indirectos de su bloque. La alternativa 2 no tiene cronograma de inversión ni de metas.")
    guion = lambda v: miles(v) if v else "-"  # noqa: E731
    tabla_doc([["Acción (activo)", "Semestre 1", "Semestre 2", "Semestre 3", "Semestre 4", "Total (S/)"]] +
              [[a["activo"], *(guion(v) for v in CRONOGRAMA[a["activo"]]), miles(a["con_indirectos"])] for a in ALT[1]["acciones"]] +
              [[k, *(guion(v) for v in CRONOGRAMA_OTROS[k]), miles(OTROS[1][k])] for k in CRONOGRAMA_OTROS] +
              [["Total por semestre", *(miles(p) for p in PERIODOS), miles(TOTAL)]], tam=7.5)
    d.add_paragraph("Cronograma de metas físicas de la alternativa 1 (porcentaje de avance por semestre):")
    filas = [["Acción (activo)", "Semestre 1", "Semestre 2", "Semestre 3", "Semestre 4", "Total"]] + \
            [[a["activo"], *(pct(p) if p else "-" for p in AVANCE[a["activo"]]), "100 %"] for a in ALT[1]["acciones"]]
    d.add_picture(png(imagen_tabla(filas, [290, 110, 110, 110, 110, 80], "Cuadro 7.2 Cronograma de metas físicas - Alternativa 1 (% de avance)"), 0.6), width=Cm(16.5))

    d.add_heading("8. Plan de implementación de la alternativa 1", 1)
    d.add_paragraph(f"Duración: {ANIOS_PLAN} años. Modalidad: {MODALIDAD.lower()}.")
    tabla_doc([["Etapa", "Actividad", "Inicio", "Fin", "Órgano responsable"]] + [[b, a, i, f, o] for _f, b, a, i, f, o in PLAN], tam=7)

    d.add_heading("9. Costos de operación y mantenimiento (soles por año, constantes en los 10 años)", 1)
    d.add_paragraph(f"Fecha prevista de inicio de operaciones, en las dos alternativas: {INICIO_OPERACION}. Horizonte de funcionamiento: 10 años.")
    con1 = dict(OM_CON[1], Personal=OM_PERSONAL_DICE)
    tabla_doc([["Rubro", "Ítem", "Sin proyecto", "Con proyecto, alternativa 1", "Con proyecto, alternativa 2"]] +
              [["Mantenimiento" if k != "Actividades" else "Operación", k, miles(OM_SIN[k]), miles(con1[k]), miles(OM_CON[2][k])] for k in OM_SIN], tam=7.5)
    d.add_paragraph("El personal es el extensionista de la gerencia; los bienes son insumos de los módulos; los servicios, el mantenimiento "
                    "del riego y de las motocicletas; las actividades de operación, los días de campo y las visitas de seguimiento.")
    d.save(SALIDA / "04_Planteamiento_Tecnico_Costos_Cronograma_OyM.docx")


# ================================================================== 05 diagnóstico de la UP e involucrados (PPTX)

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

    s = diapositiva("Diagnóstico de la unidad productora y de los involucrados")
    texto(s, f"Proyecto de la cadena productiva de palto – {ENTIDAD}. Taller de diagnóstico del 14 de octubre de 2026.", 3, 18)

    s = diapositiva("1. La unidad productora")
    texto(s, f"Unidad productora: {UP_SEDE}. Es la única sede (una localización): centro poblado {LOCALIDADES[0][1]}, distrito de {DISTRITO}, "
             f"provincia de {PROVINCIA}, departamento de {DEPARTAMENTO}. Coordenadas geográficas del local: latitud {UP_LAT}, longitud {UP_LON}.", 2.4, 15, 3)
    tabla_ppt(s, [["Proceso de producción del servicio", "Situación actual"]] + [[k, v] for k, v in PROCESOS.items()], 6.2, [8, 23.8], 12, 1.3)

    s = diapositiva("2. Activos de la unidad productora (4)")
    tabla_ppt(s, [["Proceso", "Tipo de factor productivo", "Activo", "¿Cumple estándares?", "Estado situacional", "Acción correctiva"]] +
              [list(a) for a in ACTIVOS_UP], 2.4, [3.6, 3.4, 4.6, 2.8, 10.2, 7.2], 11, 1.5)
    texto(s, "No hay norma técnica específica para estos activos; la gerencia no tiene plan operativo de mantenimiento.", 11, 13, 1.5)

    s = diapositiva("3. Mantenimiento y producción del servicio")
    tabla_ppt(s, [["Activo esencial", "Fecha del último mantenimiento", "Acciones realizadas", "Costo (S/)", "¿Hay fondos este año?", "¿Hay materiales?"]] +
              [list(m) for m in MANTENIMIENTO_UP], 2.4, [7, 5.4, 8, 3, 4.4, 4], 11, 1.1)
    tabla_ppt(s, [["Servicio", "Unidad de medida", "2021", "2022", "2023", "2024", "2025"],
                  ["Apoyo al desarrollo productivo agropecuario", "Productores asistidos"] + ASISTIDOS_GDE], 7.2, [10, 6, 3, 3, 3, 3, 3], 12, 1.1)
    texto(s, "Fuente: registro de visitas de la Gerencia de Desarrollo Económico.", 9.8, 12, 1)

    s = diapositiva("4. Oferta actual y oferta optimizada del servicio")
    tabla_ppt(s, [["Activo", "Unidad de medida", "Capacidad actual", "Acciones de optimización", "Capacidad optimizada"],
                  ["Capacidad humana (un técnico agropecuario)", "Productores asistidos por año", OFERTA_ACTUAL, ACCION_OPTIMIZACION, OFERTA_OPTIMIZADA]],
              2.4, [8, 5.6, 3.6, 10.6, 4], 12, 1.8)
    texto(s, f"Brecha: {PRODUCTORES} productores demandan el servicio y la oferta optimizada es de {OFERTA_OPTIMIZADA}; quedan "
             f"{BRECHA_CONTRIBUCION} productores sin asistencia técnica. Los módulos demostrativos no existen hoy: no aportan capacidad.", 7, 15, 3)

    s = diapositiva("5. Matriz de involucrados (4)")
    tabla_ppt(s, [["Agente involucrado", "Posición", "Problemas percibidos", "Intereses o expectativas", "Contribución"]] +
              [[a.strip(), *r] for a, *r in INVOLUCRADOS], 2.4, [6.2, 3, 7.6, 7, 8], 11, 1.7)

    s = diapositiva("6. Gestión de riesgos del proyecto (3)")
    tabla_ppt(s, [["Tipo de riesgo", "Descripción", "Probabilidad", "Impacto", "Medidas de mitigación"]] + [list(r) for r in RIESGOS],
              2.4, [3.6, 10, 3.2, 3, 12], 12, 1.4)
    prs.save(SALIDA / "05_Diagnostico_UP_Involucrados_Riesgos.pptx")


# ================================================================== 06 foto del cuadro de peligros (JPG)

def doc06():
    im = imagen_tabla(PELIGROS, [200, 130, 430, 110, 110], "Cuadro 2.5 Peligros identificados en el área de estudio (taller del 14/10/2026)", escala=2,
                      notas=["Frecuencia e intensidad: Bajo, Medio, Alto o Muy Alto. Los demás peligros de la lista del formato no se evaluaron."])
    im = im.rotate(-1.4, expand=True, fillcolor=(205, 200, 190)).filter(ImageFilter.GaussianBlur(0.9))
    fondo = Image.new("RGB", (im.width + 140, im.height + 180), (188, 180, 166))
    fondo.paste(im, (70, 90))
    fondo.save(SALIDA / "06_Foto_cuadro_peligros_area_de_estudio.jpg", quality=74)


# ================================================================== 07 acuerdo de concejo y acta de O&M (PDF escaneado)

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
    return im.rotate(-1.0, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7))


def doc07():
    s = SOSTENIBILIDAD
    p1 = ["MUNICIPALIDAD DISTRITAL DE LURICOCHA", ACUERDO.upper(), "Luricocha, 28 de octubre de 2026", "",
          "El Concejo Municipal, en sesión ordinaria del 27 de octubre de 2026, por unanimidad, ACORDÓ:", "",
          "Artículo 1.- Priorizar el proyecto de mejoramiento del servicio de apoyo al desarrollo",
          "productivo agropecuario de la cadena productiva de palto en cinco centros poblados del",
          "distrito, a cargo de la Gerencia de Desarrollo Económico.", "",
          "Artículo 2.- Disponer que la inversión se financie con la fuente de financiamiento",
          "RECURSOS DETERMINADOS (rubro 07, Fondo de Compensación Municipal - FONCOMUN),",
          "en los años fiscales 2027 y 2028. No hay aporte de los beneficiarios ni de otras fuentes.", "",
          "Artículo 3.- Encargar a la Gerencia Municipal y a la Subgerencia de Estudios y Proyectos",
          "el cumplimiento del presente acuerdo.", "", "Regístrese, comuníquese y cúmplase.", "",
          "(firma y sello) Alcalde de la Municipalidad Distrital de Luricocha"]
    p2 = [ACTA.upper(), "Luricocha, 30 de octubre de 2026", "",
          "Los que suscriben, el alcalde y la gerente de Desarrollo Económico, DEJAN CONSTANCIA de que:", "",
          "1. La entidad que estará a cargo de la operación y mantenimiento del proyecto es la",
          "   Gerencia de Desarrollo Económico de la Municipalidad Distrital de Luricocha.", "",
          "2. El órgano técnico responsable de la operación y mantenimiento es la Subgerencia de",
          "   Desarrollo Agropecuario de la Gerencia de Desarrollo Económico (ROF de la municipalidad, 2023).", "",
          "3. Disponibilidad de recursos: la municipalidad compromete S/ 98,000 anuales desde 2029",
          "   en el rubro 07 FONCOMUN para la operación y el mantenimiento.", "",
          "4. Arreglos institucionales: esta acta de compromiso de O&M y el convenio de cesión en uso",
          "   de parcelas con la asociación APPALUR para los cinco módulos demostrativos.", "",
          "5. Capacidad de gestión: la gerencia ejecutó 3 proyectos productivos entre 2021 y 2025 y",
          "   cuenta con un técnico nombrado (Memoria anual 2025 de la municipalidad).", "",
          f"6. El inicio de operaciones está previsto para el {INICIO_OPERACION}.", "",
          "(firmas y sellos) Alcalde – Gerente de Desarrollo Económico"]
    assert s[0][1] in " ".join(x.strip() for x in p2) and OPERADOR in " ".join(x.strip() for x in p2)
    c = canvas.Canvas(str(SALIDA / "07_Acuerdo_Concejo_y_Acta_OyM_ESCANEADO.pdf"), pagesize=A4)
    for lineas in (p1, p2):
        c.drawImage(ImageReader(pagina_escaneada(lineas)), 0, 0, width=A4[0], height=A4[1])
        c.showPage()
    c.save()


# ================================================================== 08 fe de erratas (TXT)

def doc08():
    (SALIDA / "08_Correo_fe_de_erratas.txt").write_text(f"""De: {UF_RESPONSABLE} <estudios@munilurichocha.example>
Para: Equipo formulador
Fecha: 23 de noviembre de 2026
Asunto: FE DE ERRATAS - oficio de la Agencia Agraria (03) y costos de operación y mantenimiento (04)

{AVISO}

Estimados:

Al revisar el expediente se encontraron dos errores de digitación. Valen las correcciones siguientes:

1. Oficio N° 0312-2026-GRA/DRAA-AAH (archivo 03), cuadro de clima.
   DICE:       temperatura promedio anual {TEMPERATURA_DICE:.1f} °C
   DEBE DECIR: temperatura promedio anual {TEMPERATURA:.1f} °C
   (la Agencia Agraria confirmó por teléfono el dato del SENAMHI; los demás valores del cuadro no cambian)

2. Planteamiento técnico (archivo 04), sección 9, costos de operación y mantenimiento CON proyecto de la alternativa 1.
   DICE:       Personal S/ {miles(OM_PERSONAL_DICE)} por año
   DEBE DECIR: Personal S/ {miles(OM_CON[1]['Personal'])} por año
   (es el mismo monto de la alternativa 2; el costo SIN proyecto no cambia: Personal S/ {miles(OM_SIN['Personal'])} por año)

Los demás datos de los documentos se mantienen.

Saludos,
{UF_RESPONSABLE}
Responsable de la Unidad Formuladora - {ENTIDAD}
""", encoding="utf-8")


# ================================================================== LEEME

def leeme():
    c1, c2 = ALT[1], ALT[2]
    (SALIDA / "LEEME.txt").write_text(f"""{AVISO}

Caso: Palto - Luricocha (gobierno local, Huanta, Ayacucho). Cadena productiva de palto, {PRODUCTORES} productores en
      {len(LOCALIDADES)} centros poblados, naturaleza MEJORAMIENTO, dos alternativas.
Plantilla: FTE Apoyo al Desarrollo Productivo Agropecuario (fte-adp). Sube los 8 archivos de esta carpeta (no este
           LEEME ni esperado.json) a una ficha nueva de ese formato.

Archivos:
  01 PDF con texto   Resumen ejecutivo: datos generales, localización, problema y causas, medios y acciones,
                     alternativas, horizonte, resumen de costos, evaluación social, modalidad y marco lógico.
  02 XLSX            Padrón por centro poblado, registro del Anexo 01, valor neto de la producción (hoja Agricola),
                     beneficios por año y composición del costo a precios sociales.
  03 PDF con texto   Oficio de la Agencia Agraria Huanta: suelos, clima, accesibilidad, servicios, recursos, vías.
  04 DOCX            Brecha, análisis técnico, metas físicas, costos de las dos alternativas, Anexo 02, cronograma
                     de inversión, plan de implementación y O&M.
                     OJO: el cronograma de METAS FÍSICAS (% por semestre) está SOLO en una imagen.
  05 PPTX            Unidad productora (procesos, activos, mantenimiento, producción), oferta optimizada,
                     matriz de involucrados y riesgos.
  06 JPG             Foto del cuadro de peligros del área de estudio (el dato SOLO está en la imagen).
  07 PDF ESCANEADO   Acuerdo de concejo (fuente de financiamiento) y acta de compromiso de O&M (operador, órgano
                     técnico, recursos, arreglos institucionales). Sin capa de texto.
  08 TXT             Fe de erratas: temperatura del oficio 03 y personal de O&M del documento 04.

Qué debería llenar (resumen):
  - Datos generales: GOBIERNO LOCAL, {ENTIDAD}, {UF}, {UF_RESPONSABLE}; tipología agropecuaria; cadena
    {CADENA}; tipo AGRICOLA; contribución al cierre de brecha {BRECHA_CONTRIBUCION}.
  - Área de estudio y de influencia: 5 localizaciones ({DEPARTAMENTO} / {PROVINCIA} / {DISTRITO} / {", ".join(l[0] for l in LOCALIDADES)});
    2 suelos, clima, accesibilidad, 3 servicios, 2 recursos, 2 vías; peligros (foto 06).
  - Unidad productora: {UP_TIPO} / {DEPARTAMENTO} / {UP_NOMBRE}; 1 localización con coordenadas; 3 procesos; 4 activos;
    mantenimiento de 2 activos; productores asistidos 2021-2025.
  - Involucrados: población afectada, población del distrito ({miles(POB_DISTRITO)}) y 4 agentes.
  - Problema-objetivo: 4 causas directas con sustento y 8 indirectas, efectos, 10 acciones en 7 medios, 2 alternativas
    con 2 acciones excluyentes, 2 independientes y 6 complementarias.
  - Horizonte: {ANIOS_EJECUCION} años de ejecución y {ANIOS_FUNCIONAMIENTO} de funcionamiento.
  - Brecha: definición del servicio, supuestos, capacidad actual {OFERTA_ACTUAL} y optimizada {OFERTA_OPTIMIZADA}.
  - Análisis técnico: tamaño, localización, 3 tecnologías, medidas de riesgo, resumen de las 2 alternativas y metas
    (las dos alternativas: 4 de adquisición y 3 de implementación, sin dimensión física).
  - Gestión: plan de implementación de la alternativa 1 (23 actividades con fechas y órgano), {ANIOS_PLAN} años; modalidad
    por contrata; operador de O&M y fuente de financiamiento (escaneado 07).
  - Sostenibilidad: 4 ítems de capacidad institucional (07) y 3 riesgos (05).
  - Costos: costo unitario directo de las 7 metas de cada alternativa,
    indirectos por bloque y otros costos de las dos alternativas;
    O&M sin y con proyecto (10 años); cronograma de inversión y de metas físicas de la alternativa 1 (4 semestres).
  - Evaluación social: composición del costo de cada
    acción y factores de corrección de la sierra (0.79 / 0.60 / 0.42 / 0.735); hoja Agricola (sin y con proyecto).
    Los beneficios directos de los años 1 a 10 ({miles(BENEFICIO_ANUAL)}) los calcula la ficha.
  - Marco lógico (indicador, medio y supuesto del propósito; medio y supuesto del fin), Anexo 01 (un registro)
    y Anexo 02 (3 componentes, indirectos y otros costos de la alternativa 1).

Conflictos puestos a propósito (deben salir como conflicto, con las dos opciones):
  1. Altitud promedio: {miles(ALTITUD_OFICIO)} msnm en el oficio 03 (SENAMHI) vs {miles(ALTITUD_RESUMEN)} msnm en el resumen 01 (GPS).
  2. Población afectada: {POB_AFECTADA_RESUMEN} habitantes en el resumen 01 (INEI) vs {miles(POB_AFECTADA_OFICIO)} en el oficio 03 (padrón agrario).
  3. Productores asistidos en 2025 (año -1): {ASISTIDOS_GDE[-1]} en la presentación 05 (registro de la gerencia) vs
     {ASISTIDOS_2025_OFICIO} en el oficio 03 (registro de la Agencia Agraria).

Fe de erratas (vale la corrección, no es conflicto):
  - Temperatura promedio anual: {TEMPERATURA:.1f} °C (el oficio 03 dice {TEMPERATURA_DICE:.1f}).
  - Personal de O&M con proyecto, alternativa 1: S/ {miles(OM_CON[1]['Personal'])} por año, los 10 años (el documento 04 dice {miles(OM_PERSONAL_DICE)}).
    El personal SIN proyecto sigue en S/ {miles(OM_SIN['Personal'])}.

Trampas:
  - Contribución al cierre de brecha = {BRECHA_CONTRIBUCION} (lo incremental), no los {PRODUCTORES} productores atendidos ni los {POB_AFECTADA_RESUMEN} habitantes.
  - Costo unitario DIRECTO en los costos (módulos: {miles(c1['acciones'][0]['unitario'])}); el cronograma lleva el costo con indirectos
    ({miles(c1['acciones'][0]['con_indirectos'])} para los módulos). No poner el costo con indirectos ni el total como costo unitario.
  - Alternativa 1 vs alternativa 2: módulos a {miles(c1['acciones'][0]['unitario'])} vs {miles(c2['acciones'][0]['unitario'])} por módulo; capacidad
    humana a {miles(c1['acciones'][4]['unitario'])} vs {miles(c2['acciones'][4]['unitario'])}. No cruzar los bloques.
  - Hoja Agricola: producción por PRODUCTOR ({miles(VNP['sin']['kg_productor'])} y {miles(VNP['con']['kg_productor'])} kg), no por hectárea ({miles(VNP['sin']['kg_ha'])} y {miles(VNP['con']['kg_ha'])});
    nº de productores ({PRODUCTORES}), no de hectáreas ({HECTAREAS:.0f}). Las hojas Pecuaria y Forestal quedan vacías.
  - Inicio del cronograma de inversión = {INICIO_CRONOGRAMA} (semestre 1: expediente técnico), no el 01/07/2027 (inicio de la
    ejecución contractual). Inicio de operaciones = {INICIO_OPERACION}.
  - El Anexo 01 admite UN registro: el presidente de la asociación ({BENEFICIARIO['nombre']} {BENEFICIARIO['apellido']}), no la muestra del padrón.
  - La alternativa 2 no tiene fechas del plan de implementación ni cronogramas de inversión y de metas: quedan vacíos
    (no se copian los de la alternativa 1). Sí tiene costos, O&M y su composición de precios sociales.
  - El medio fundamental 8 no tiene acciones: sus filas quedan vacías. La UP tiene una sola localización.
  - Los peligros que la foto no lista no se evaluaron; los 240 productores no son la población del distrito ({miles(POB_DISTRITO)}).
  - Las UIT (1.5 UIT por productor, {TOPE_UIT} UIT de tope) son reglas de control, no datos de celdas.

Controles (totales que calcula la ficha):
  costo total alt. 1 {soles(c1['total'])} (directo {miles(c1['directo'])} / indirectos {miles(c1['indirecto'])} / otros {miles(c1['otros'])});
  costo total alt. 2 {soles(c2['total'])}; cronograma de inversión alt. 1 = {soles(sum(PERIODOS))};
  VAN social alt. 1 S/ {miles(EVAL[1]['van'])} (TIR {pct(EVAL[1]['tir'], 2)}); alt. 2 S/ {miles(EVAL[2]['van'])} (TIR {pct(EVAL[2]['tir'], 2)}).
  Comprobado llenando la ficha en blanco de la plantilla con lo esperado y recalculándola (clave «final» de
  esperado.json), para las dos alternativas.
  Reglas propias del formato que el caso respeta:
  - El activo «Equipo de asistencia técnica» está repetido en la lista de metas de 8.06 y el formato lo trata como
    infraestructura (pide metros y no multiplica por la cantidad): por eso el caso usa «Equipo de capacitación».
  - La ficha de la plataforma deja escribir las metas de la alternativa 2 (8.06) con las mismas listas que la
    alternativa 1 (el formato oficial las armaba con el texto de 5.03 y una columna vacía, y no calculaba su costo).
  - Los beneficios directos de 12.01 no se escriben: la ficha los trae de la hoja Agricola.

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
