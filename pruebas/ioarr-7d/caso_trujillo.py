"""Central de videovigilancia: optimización de más de 10 millones, con control concurrente."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, fil, z

TITULO = "Trujillo: optimización de la central de videovigilancia y emergencias"
NOMBRE = "Adquisición de cámaras de videovigilancia y sistema de análisis de video; remodelación de la sala de monitoreo; instalación de fibra óptica; en la Central Regional de Videovigilancia y Emergencias, distrito de Trujillo, provincia de Trujillo, departamento de La Libertad"
CODIGO = 2738427
DECRETO = ("297-2026-PCM", None, "las provincias de Trujillo, Virú y Pataz del departamento de La Libertad por el incremento de homicidios y extorsiones")
FUNCION = ("05 Orden público y seguridad", "014 Orden interno", "0031 Seguridad vecinal y comunal", "Interior", "Servicio de seguridad ciudadana regional", "Seguridad ciudadana")
OPMI = ("Gobierno Regional", "Gobierno Regional de La Libertad", "Subgerencia de Programación Multianual de Inversiones", "Econ. Aldo Rebaza Cruzado")
UF = ("Gobierno Regional", "Gobierno Regional de La Libertad", "Unidad Formuladora de la Gerencia Regional de Infraestructura", "Ing. Karina Vereau Lozada")
UEI = ("Gobierno Regional", "Gobierno Regional de La Libertad", "Subgerencia de Obras y Supervisión", "Ing. Joel Azabache Neciosup")
UE = "001 Sede Central La Libertad"
UP = "Central Regional de Videovigilancia y Emergencias"
UBICACION = [("La Libertad", "Trujillo", "Trujillo", "Trujillo", "717 482 E, 9 102 660 N, zona 17S")]
ACTIVOS = [A(0, "Adquisición", "Cámaras de videovigilancia tipo domo", "Equipo", "Unidad", 240, 5520000, F(2027, 5, 3), F(2027, 10, 29), z(4, 9), None),
           A(0, "Adquisición", "Sistema de análisis de video", "Intangible", "Licencia", 1, 2860000, F(2027, 6, 1), F(2027, 8, 31), z(5, 7), None),
           A(0, "Remodelación", "Sala de monitoreo", "Infraestructura", "m2", 340, 1190000, F(2027, 4, 1), F(2027, 7, 30), z(3, 6), None),
           A(0, "Instalación", "Red troncal de fibra óptica", "Infraestructura", "km", 46.5, 1674000, F(2027, 4, 5), F(2027, 9, 30), z(3, 8), None)]
APARTE, APARTE_PESOS = ((186000, 402500, 58400), None), (z(1, 2), z(3, 9), z(10, 11))
CONTROL = 178500
INICIO, PLAZO = (2, 2027), 11
MANTIENE = ("001 Sede Central La Libertad", None, None)
OPTIMIZACION = dict(oferta="La central recibe 410 cámaras, de las que 156 están apagadas por falta de repuestos, y atiende con 18 operadores por turno. En los tres distritos con más homicidios solo hay una cámara por cada 9 000 habitantes: sin la intervención, la policía seguirá llegando después de los hechos.",
                    restricciones="El equipo de video tiene once años y no reconoce placas ni rostros; el enlace de radio se satura en las noches; la sala no tiene energía de respaldo ni espacio para más puestos. La capacidad de gestión es suficiente: la central tiene protocolos y personal capacitado.",
                    problema="La central solo analiza en línea la mitad de las alertas que recibe, por lo que el tiempo de respuesta promedio es de 19 minutos. Ante la emergencia se requiere analizar todas las alertas de los distritos críticos.",
                    objetivos=(1, 2), intervencion="Se reemplazan y amplían las cámaras, se instala un sistema que detecta placas, armas y aglomeraciones, se remodela la sala con doce puestos nuevos y energía de respaldo, y se tiende una red troncal de fibra. La central podrá analizar 1 380 alertas por día.", capacidad=("Alertas analizadas por día", 1300, 1160, 1380))
GESTION = ((1, [2, 4]), None)
PROHIBIDOS = {f"I{B.ET + 1}": [178500], f"F{fil(56)}": [CODIGO]}
DOCUMENTOS = [("01_Resumen_Ejecutivo.pdf", "Resumen ejecutivo", [s_nombre, s_organos, s_funcion, s_up, s_emergencia]), ("02_Analisis_de_la_Oferta.docx", "Análisis de la oferta", [s_optimizacion, s_mantiene]),  # noqa: F405
              ("03_Presupuesto.xlsx", "Presupuesto y cronogramas", [s_costos, s_cronograma, s_metas]), ("04_Financiamiento.pptx", "Financiamiento", [s_gestion])]  # noqa: F405
LEEME = """Qué prueba: optimización con cuatro activos, todos de más de 75 UIT, capacidad de diseño que el formato no pide (no debe ir como actual), control concurrente porque el costo pasa de 10 millones, metas con decimales, dos fuentes.
Sin dato: código de la unidad productora, prórroga del decreto, registro fuera de plazo, registro simplificado, entidad privada."""
