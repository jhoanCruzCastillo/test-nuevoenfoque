"""Agua potable: más conexiones (ampliación marginal del servicio) y un muro (edificación u obra civil)."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, z

TITULO = "Chota: ampliación marginal del servicio de agua potable y muro de contención de la planta"
NOMBRE = "Instalación de conexiones domiciliarias de agua potable y construcción de muro de contención en el sistema de agua potable de la ciudad de Chota, distrito y provincia de Chota, departamento de Cajamarca"
FUNCION = ("18 Saneamiento", "040 Saneamiento", "0088 Saneamiento urbano", "Vivienda, Construcción y Saneamiento", "Sistema de saneamiento urbano")
SERVICIO = "Servicio de agua potable mediante red pública"
CALIDAD = [("Porcentaje de sistemas de agua potable en el ámbito urbano que operan en condiciones inadecuadas", "Sistema de agua potable", 1)]
COBERTURA = [("Porcentaje de la población urbana sin acceso al servicio de agua mediante red pública", "Personas", 1960)]
ESPACIO = "Distrital: Chota"
OPMI = ("Gobierno Local", "Municipalidad Provincial de Chota", "Oficina de Programación Multianual de Inversiones", "Econ. Yovana Cieza Tarrillo")
UF = ("Gobierno Local", "Municipalidad Provincial de Chota", "Unidad Formuladora de la Gerencia de Infraestructura", "Ing. Wilder Benavides Saldaña")
UEI = ("Gobierno Local", "Municipalidad Provincial de Chota", "Subgerencia de Obras Públicas", "Ing. Karina Vásquez Llatas")
UEP = "300610 Municipalidad Provincial de Chota"
UP = "Sistema de agua potable de la ciudad de Chota"
UBICACION = [("Cajamarca", "Chota", "Chota", "Chota", "759 210 E, 9 274 380 N, zona 17S"), ("Cajamarca", "Chota", "Chota", "Cuyumalca", "757 645 E, 9 276 105 N, zona 17S")]
ACTIVOS = [A(1, "Instalación", "Conexiones domiciliarias de agua potable", "Infraestructura", "Conexión", 490, 735000, F(2027, 6, 1), F(2027, 10, 29), z(5, 9), [18200, 18600, 19000, 19400, 19800, 20200, 20600, 21000, 21400, 21800]),
           A(2, "Construcción", "Muro de contención de la planta de tratamiento", "Infraestructura", "m", 84, 546000, F(2027, 7, 1), F(2027, 11, 30), z(6, 10), [0, 0, 4200, 0, 0, 4200, 0, 0, 4200, 0])]
APARTE, APARTE_PESOS = ((57600, 64050, 19200), None), (z(2, 4), z(5, 10), z(11, 12))
INICIO, PLAZO, OPERA, ANIOS = (2, 2027), 12, (2, 2028), 10
SITUACION = [("Ampliación marginal del servicio de agua potable", "agua potable", ("02241876", "Chota"), None, "MPCH-SAP-01"), ("Muro de contención de la planta de tratamiento", "Muro", None, "el Acta de Donación N° 014-2025-MPCH, en trámite de inscripción", None)]
MANTIENE = (None, "Empresa Prestadora Marañón S.A.")
AMS = dict(sustento="El sistema opera las 24 horas desde 2016 y presta el servicio sin racionamiento. La ciudad creció hacia Cuyumalca y 490 familias se abastecen con pilones, aunque la red matriz pasa frente a sus viviendas y la planta tiene capacidad para atenderlas con un ajuste en la filtración.", conexiones=(6120, 490, "15.8 m3 por mes"), capacidad=("Litros por segundo", 62, 60.5, 68.2))
AME = ("El talud detrás de los filtros se deslizó en marzo de 2026 y quedó a tres metros de la planta. La Norma E.050 de suelos y cimentaciones, artículo 39, obliga a estabilizarlo; un nuevo deslizamiento cortaría el agua a toda la ciudad.", "Muro de concreto armado de 84 metros de largo y 4.5 metros de altura, con drenaje de grava, tubería de 6 pulgadas y barandas de seguridad. No cambia la capacidad de la planta.")
GESTION = ((3, [4]), None)
CONFLICTOS = {f"H{fil(188)}": [60.5, 58.9]}  # noqa: F405
DOCUMENTOS = [("01_Datos_Generales.pdf", "Datos generales de la inversión", [s_nombre, s_brecha, s_organos, s_up, s_situacion]), ("02_Sustento_Tecnico.docx", "Sustento técnico", [s_servicio, s_edificacion, s_mantiene]),  # noqa: F405
              ("03_Costos_y_Programacion.xlsx", "Costos y programación", [s_costos, s_cronograma, s_metas, s_mantenimiento]), ("04_Reporte_Operacional.jpg", "Reporte operacional", ["Planta de tratamiento de agua potable de Chota, octubre de 2026.", "Capacidad de producción actual: 58.9 litros por segundo."]), ("05_Financiamiento.docx", "Financiamiento", [s_gestion])]  # noqa: F405
LEEME = """Qué prueba: ampliación marginal del servicio con conexiones domiciliarias (10 % de incremento) junto con una obra civil, dos localizaciones, mantenimiento distinto por año y con años en cero, organización privada a cargo del mantenimiento, obras por impuestos, un conflicto con una foto.
Sin dato: código único, código de la unidad productora, control concurrente, población de diseño, registro simplificado."""
