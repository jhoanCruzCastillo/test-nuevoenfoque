"""Rehabilitación de un equipo mayor, con control concurrente."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, F, z

TITULO = "Salaverry: rehabilitación de una draga (equipo mayor)"
NOMBRE = "Reparación de draga de succión en el Terminal Portuario de Salaverry, distrito de Salaverry, provincia de Trujillo, departamento de La Libertad"
CODIGO = 2725507
FUNCION = ("15 Transporte", "035 Transporte hidroviario", "0073 Puertos y terminales fluviales y lacustres", "Transportes y Comunicaciones", "Instalaciones portuarias")
SERVICIO = "Servicio de transporte acuático"
CALIDAD = [("Porcentaje de instalaciones portuarias de uso público que operan en condiciones inadecuadas", "Instalación portuaria", 1)]
ESPACIO = "Nacional"
OPMI = ("Gobierno Nacional", "Ministerio de Transportes y Comunicaciones", "Oficina de Programación Multianual de Inversiones", "Econ. Silvia Noriega Paz")
UF = ("Gobierno Nacional", "Empresa Nacional de Puertos S.A.", "Gerencia de Proyectos e Ingeniería", "Ing. Alberto Quiroz Luna")
UEI = ("Gobierno Nacional", "Empresa Nacional de Puertos S.A.", "Gerencia de Operaciones Marítimas", "Ing. Carla Zegarra Ponce")
UP = "Terminal Portuario de Salaverry"
UBICACION = [("La Libertad", "Trujillo", "Salaverry", "Salaverry", "722 540 E, 9 090 860 N, zona 17S")]
ACTIVOS = [A(6, "Reparación mayor", "Draga de succión en marcha Marinera", "Equipo", "Unidad", 1, 9860000, F(2027, 9, 1), F(2028, 6, 30), z(6, 15), [410000, 422000, 434600, 447600, 461000, 474800, 489000, 503700, 518800, 534400])]
APARTE, APARTE_PESOS = ((214000, 394400, 48600), None), (z(1, 5), z(6, 15), z(16))
CONTROL = 210340
INICIO, PLAZO, OPERA, ANIOS = (4, 2027), 16, (8, 2028), 10
SITUACION = [("Rehabilitación de la draga Marinera", "draga Marinera", None, None, "ENP-DRG-002")]
MANTIENE = ("Empresa Nacional de Puertos S.A. – Oficina Principal", None)
REHAB_EQUIPO = dict(valor=38400000, sustento="El reporte técnico del 12 de octubre de 2026 concluye que procede la reparación mayor: el motor principal llegó a 60 000 horas y el manual del fabricante la exige a las 58 000. Reparar cuesta la cuarta parte de una draga nueva de 47 millones y la embarcación sigue operando al 70 %. Lo firman los ingenieros navales Óscar Pinillos Ruiz y Mirtha Cabrera León.",
                    intervencion="Desmontaje y rectificación del motor principal, cambio de la bomba de dragado y del brazo de succión, renovación de 38 toneladas de planchas del casco y calibración del sistema de posicionamiento.")
REHAB_DATOS = (21, "Regular", 1180000, 12, 410000)
GESTION = ((1, [1]), None)
PROHIBIDOS = {f"H{fil(330)}": [47000000, 9860000], f"H{fil(361)}": [21]}  # noqa: F405
DOCUMENTOS = [("01_Ficha_Resumen.pdf", "Ficha resumen", [s_nombre, s_brecha, s_organos, s_up]), ("02_Reporte_Tecnico.docx", "Reporte técnico", [s_rehabilita_equipo, s_rehabilita_datos, s_situacion, s_mantiene]),  # noqa: F405
              ("03_Costos_y_Cronograma.xlsx", "Costos y cronograma", [s_costos, s_cronograma, s_metas, s_mantenimiento, s_gestion])]  # noqa: F405
LEEME = """Qué prueba: rehabilitación de equipo mayor (E.4.2 y no E.4.1), control concurrente porque la inversión pasa de 10 millones, cronograma de 16 meses, montos de millones, valor de mercado frente al precio de una draga nueva.
Sin dato: código de la unidad productora, decreto supremo, registro simplificado."""
