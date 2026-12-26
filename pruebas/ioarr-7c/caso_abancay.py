"""Hospital: una sola optimización con cuatro activos de más de 75 UIT."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, z

TITULO = "Abancay: optimización del servicio de emergencia de un hospital"
NOMBRE = "Remodelación de sala de observación y de triaje; adquisición de ecógrafos, monitores y ambulancia; en el Hospital Santa Teresa, distrito y provincia de Abancay, departamento de Apurímac"
FUNCION = ("20 Salud", "044 Salud individual", "0097 Atención médica especializada", "Salud", "Establecimientos de salud del segundo nivel de atención")
SERVICIO = "Atención de servicios de salud hospitalarios"
CALIDAD = [("Porcentaje de hospitales con capacidad instalada inadecuada", "Hospitales", 1)]
COBERTURA = [("Porcentaje de hospitales por implementar", "Hospitales", 0.2)]
ESPACIO = "Departamental: Apurímac"
OPMI = ("Gobierno Regional", "Gobierno Regional de Apurímac", "Oficina Regional de Programación Multianual de Inversiones", "Econ. Ruth Ccorahua Tello")
UF = ("Gobierno Regional", "Gobierno Regional de Apurímac", "Unidad Formuladora de la Dirección Regional de Salud", "Arq. Iván Sotomayor Peña")
UEI = ("Gobierno Regional", "Gobierno Regional de Apurímac", "Gerencia Regional de Infraestructura", "Ing. Delia Huamanñahui Rojas")
UEP = "442 Gobierno Regional de Apurímac – Sede Central"
UP, UP_CODIGO = "Hospital Santa Teresa de Abancay", ("Código único del establecimiento (RENIPRESS)", "00002498")
UBICACION = [("Apurímac", "Abancay", "Abancay", "Abancay", "728 640 E, 8 492 115 N, zona 18S")]
ACTIVOS = [A(0, "Remodelación", "Sala de observación de emergencia", "Infraestructura", "m2", 318, 1335600, F(2027, 6, 1), F(2027, 11, 30), z(4, 9), 28600),
           A(0, "Remodelación", "Área de triaje", "Infraestructura", "m2", 142, 568000, F(2027, 6, 1), F(2027, 9, 30), z(4, 7), 11200),
           A(0, "Adquisición", "Ecógrafos y monitores multiparámetro", "Equipo", "Unidad", 14, 1246000, F(2027, 10, 1), F(2027, 11, 30), z(8, 9), 62300),
           A(0, "Adquisición", "Ambulancia tipo II", "Vehículo", "Vehículo", 1, 486500, F(2027, 11, 2), F(2027, 11, 30), z(9), 19400)]
APARTE, APARTE_PESOS = ((118400, 145600, 36400), None), (z(1, 3), z(4, 9), z(10))
INICIO, PLAZO, OPERA, ANIOS = (3, 2027), 10, (1, 2028), 10
SITUACION = [("Optimización de la sala de observación y del triaje", "sala de observación", None, "la solicitud de independización presentada a la SUNARP con el título 2026-01874412", "HRA-EMG-0113")]
MANTIENE = ("Hospital Santa Teresa de Abancay (unidad ejecutora 401)", None)
OPTIMIZACION = dict(oferta="El servicio de emergencia se diseñó para 42 000 atenciones al año y hoy brinda 33 500, porque 6 de sus 18 camas de observación están en un pasillo y el triaje comparte ambiente con la caja.",
                    restricciones="El flujo de camillas se cruza con el del público, el ecógrafo más cercano está a 90 metros y las tomas de oxígeno solo alcanzan para 12 camas. La norma técnica de emergencia exige ambientes separados. El hospital está en zona de peligro sísmico medio.",
                    problema="Demora en la atención de los pacientes graves, causada por la mala distribución de los ambientes y la falta de equipos junto a la observación; como efecto, 1 de cada 9 pacientes es referido a Cusco.", objetivos=[2, 3, 4],
                    intervencion="Se redistribuyen los ambientes de observación y triaje dentro del mismo pabellón, se amplía la red de oxígeno a 18 camas y se colocan ecógrafos y monitores en cada sala. No se construye área nueva ni cambia la categoría del hospital.", capacidad=("Atenciones por año", 42000, 33500, 48300))
GESTION = ((1, [0, 4]), None)
CONFLICTOS = {f"I{B.F1 + 1}": [568000, 556800]}  # noqa: F405
PROHIBIDOS = {f"H{fil(156)}": [33500, 42000], f"H{fil(152)}": [33500]}  # noqa: F405
DOCUMENTOS = [("01_Resumen_Ejecutivo.pdf", "Resumen ejecutivo", [s_nombre, s_brecha, s_up]), ("02_Institucionalidad.docx", "Datos institucionales y legales", [s_organos, s_situacion, s_mantiene, s_gestion]),  # noqa: F405
              ("03_Diagnostico_y_Propuesta.docx", "Diagnóstico y propuesta de optimización", [s_optimizacion]), ("04_Metas_y_Costos.xlsx", "Metas y costos", [s_costos, s_mantenimiento]),  # noqa: F405
              ("05_Programacion.xlsx", "Programación", [s_cronograma, s_metas]), ("06_Cotizacion.png", "Resumen de cotizaciones", ["Costo de inversión actualizado a noviembre de 2026.", "Remodelación del área de triaje, 142 m2: S/ 556 800, incluidos los impuestos."])]  # noqa: F405
LEEME = """Qué prueba: optimización con incremento de capacidad de 15 %, brecha de calidad y de cobertura, sin inscripción registral, un activo que en el nombre va junto con otro, un conflicto de costo con una foto, mantenimiento por diez años.
Sin dato: código único, decreto supremo, control concurrente; todo el registro simplificado."""
