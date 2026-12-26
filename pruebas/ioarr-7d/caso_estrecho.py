"""Sistema eléctrico aislado: rehabilitación de equipo mayor y obra complementaria."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, fil, z

TITULO = "El Estrecho: rehabilitación de un grupo generador y muro de protección de la central térmica"
NOMBRE = "Reparación mayor de grupo generador diésel; construcción de muro perimétrico de seguridad; en la Central Térmica San Antonio del Estrecho, distrito de Putumayo, provincia de Putumayo, departamento de Loreto"
CODIGO = 2739772
DECRETO = ("312-2026-PCM", "340-2026-PCM", "la provincia de Putumayo por la perturbación del orden interno en la zona de frontera")
FUNCION = ("12 Energía", "028 Energía eléctrica", "0055 Generación de energía eléctrica", "Energía y Minas", "Servicio de suministro eléctrico en sistemas aislados", "Generación eléctrica")
OPMI = ("Gobierno Regional", "Gobierno Regional de Loreto", "Oficina de Programación Multianual de Inversiones", "Econ. Richard Panduro Macedo")
UF = ("Gobierno Regional", "Gobierno Regional de Loreto", "Unidad Formuladora de la Gerencia Regional de Desarrollo Económico", "Ing. Tania Shuña Arirama")
UEI = ("Gobierno Regional", "Gobierno Regional de Loreto", "Gerencia Regional de Infraestructura", "Ing. César Noriega Upiachihua")
UE = "001 Sede Central Loreto"
UP = "Central Térmica San Antonio del Estrecho"
UBICACION = [("Loreto", "Putumayo", "Putumayo", "San Antonio del Estrecho", "758 420 E, 9 727 185 N, zona 18S")]
ACTIVOS = [A(4, "Reparación", "Grupo generador diésel de 2,5 MW", "Equipo", "Unidad", 1, 2347800, F(2027, 4, 1), F(2027, 9, 30), z(3, 8), None),
           A(2, "Construcción", "Muro perimétrico de seguridad", "Infraestructura", "m", 410, 984000, F(2027, 5, 3), F(2027, 8, 31), z(4, 7), None)]
APARTE, APARTE_PESOS = ((74500, 118300, 26900), None), (z(1, 2), z(3, 8), z(9))
INICIO, PLAZO = (2, 2027), 9
MANTIENE = ("001 Sede Central Loreto", None, None)
REHAB_EQUIPO = dict(valor=6850000, sustento="El reporte N° 017-2026-GRL/DREM del área de mantenimiento, firmado por el ingeniero Luis Tamani Yaicate, señala que el grupo llegó a las 32 000 horas en que el manual ordena la reparación mayor; que repararlo cuesta la tercera parte de uno nuevo y evita ocho meses de espera; y que el equipo está operativo, al 60 % de su potencia.",
                    intervencion="Cambio de camisas, pistones, bielas y cojinetes; reconstrucción de culatas; rebobinado del alternador; reemplazo del gobernador electrónico y pruebas de carga durante 72 horas.")
REHAB_DATOS = (17, "Regular", 386000, 12, 241000)
AME = ("La central está rodeada por una cerca de madera y malla rota. En setiembre y octubre de 2026 hubo tres robos de combustible y un atentado contra el tanque diario; un ataque al patio de tanques dejaría sin luz a 7 400 habitantes y al hospital. Falta un cierre que resista el ingreso de vehículos.",
       "Muro de concreto armado de 3 metros de alto y 20 centímetros de espesor sobre zapata corrida, con concertina, dos portones metálicos y una garita de control de 6 m2. No cambia la capacidad de generación.")
GESTION = ((1, [4]), None)
CONFLICTOS = {f"H{fil(259)}": [17, 19]}
DOCUMENTOS = [("01_Ficha_de_la_Inversion.pdf", "Ficha de la inversión", [s_nombre, s_emergencia, s_organos, s_up, s_funcion]), ("02_Reporte_del_Grupo_Generador.docx", "Reporte del grupo generador", [s_rehabilita_equipo, s_rehabilita_datos]),  # noqa: F405
              ("03_Muro_de_Seguridad.pdf", "Muro perimétrico", [s_edificacion, s_mantiene, "La placa del grupo generador que se va a reparar indica una antigüedad de 19 años."]), ("04_Costos_y_Cronogramas.xlsx", "Costos y cronogramas", [s_costos, s_cronograma, s_metas]),  # noqa: F405
              ("05_Gestion.txt", "Gestión", [s_gestion])]  # noqa: F405
LEEME = """Qué prueba: rehabilitación de equipo mayor (E.4.2) y obra complementaria (E.2.2) en un mismo registro completo, un conflicto (antigüedad), decreto con prórroga.
Sin dato: código de la unidad productora, rehabilitación de infraestructura, registro fuera de plazo, control concurrente, registro simplificado."""
