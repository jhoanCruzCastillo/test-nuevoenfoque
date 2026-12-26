"""Agua potable rural: ampliación marginal del servicio, operada por una JASS y registrada después del plazo de la emergencia."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, fil, z

TITULO = "Ilave: ampliación marginal del servicio de agua potable, registrada dentro de los 30 días posteriores"
NOMBRE = "Construcción de reservorio apoyado e instalación de línea de conducción; ampliación marginal del servicio de agua potable del sistema Chijichaya, distrito de Ilave, provincia de El Collao, departamento de Puno"
CODIGO = 2736655
DECRETO = ("281-2026-PCM", None, "la provincia de El Collao por las graves circunstancias que afectan la vida de la población a consecuencia de la contaminación de sus fuentes de agua")
FUERA_DE_PLAZO = "El plazo de la declaratoria venció el 28 de noviembre de 2026. La inversión no se registró antes porque los resultados del laboratorio que confirman la contaminación con arsénico llegaron el 2 de diciembre y sin ellos no se podía definir la nueva fuente. El registro se hace dentro de los treinta días calendario posteriores."
FUNCION = ("18 Saneamiento", "040 Saneamiento", "0089 Saneamiento rural", "Vivienda, Construcción y Saneamiento", "Servicio de agua potable rural", "Sistema de saneamiento rural")
OPMI = ("Gobierno Local", "Municipalidad Provincial de El Collao", "Oficina de Programación Multianual de Inversiones", "Econ. Yaneth Ccallo Chura")
UF = ("Gobierno Local", "Municipalidad Provincial de El Collao", "Unidad Formuladora", "Ing. Edgar Maquera Lupaca")
UEI = ("Gobierno Local", "Municipalidad Provincial de El Collao", "Gerencia de Infraestructura", "Ing. Ruth Choquecota Arocutipa")
UP, UP_CODIGO = "Sistema de agua potable Chijichaya", ("Código del sistema en DATASS", "2105010046")
UBICACION = [("Puno", "El Collao", "Ilave", "Chijichaya", "431 806 E, 8 218 374 N, zona 19S"), ("Puno", "El Collao", "Ilave", "Rosacani", "433 120 E, 8 216 905 N, zona 19S")]
ACTIVOS = [A(1, "Construcción", "Reservorio apoyado de 40 m3", "Infraestructura", "Unidad", 1, 486300, F(2027, 4, 1), F(2027, 7, 30), z(3, 6), None),
           A(1, "Instalación", "Línea de conducción de 2 pulgadas", "Infraestructura", "m", 3850, 577500, F(2027, 4, 15), F(2027, 8, 31), z(3, 7), None)]
APARTE, APARTE_PESOS = ((42600, 51300, 16700), None), (z(1, 2), z(3, 7), z(8))
INICIO, PLAZO = (2, 2027), 8
MANTIENE = (None, "Junta Administradora de Servicios de Saneamiento de Chijichaya", "Junta Administradora de Servicios de Saneamiento de Chijichaya")
AMS = dict(sustento="El sistema Chijichaya funciona todo el año y entrega agua clorada 16 horas al día. La emergencia dejó sin fuente segura a 46 familias de Rosacani, que hoy se abastecen con cisternas: conectarlas requiere un reservorio más y una línea nueva desde el manantial Totorani.",
           conexiones=(262, 46, "72 litros por habitante al día"), capacidad=("Litros por segundo", None, 1.8, 2.1))
GESTION = ((0, [4]), None)
DOCUMENTOS = [("01_Informe_de_la_UF.docx", "Informe de la Unidad Formuladora", [s_nombre, s_emergencia, s_funcion, s_organos, s_up]), ("02_Memoria_del_Sistema.pdf", "Memoria del sistema de agua", [s_servicio, s_mantiene]),  # noqa: F405
              ("03_Costos_scan.pdf", "Costos de inversión", [s_costos]), ("04_Cronogramas.docx", "Cronogramas y financiamiento", [s_cronograma, s_metas, s_gestion])]  # noqa: F405
LEEME = """Qué prueba: sustento del registro posterior al plazo, ampliación marginal del servicio con conexiones, dos localizaciones, una JASS que opera y paga (no hay unidad ejecutora), capacidades con decimales, costos escaneados.
Sin dato: unidad ejecutora presupuestal, capacidad de diseño, control concurrente, registro simplificado, los datos de población de educación y salud."""
