"""Hospitales: compra masiva de equipos en emergencia, que se registra como optimización."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, cont, z

TITULO = "San Martín: adquisición masiva de equipos de oxígeno y ventilación en establecimientos de salud"
NOMBRE = "Adquisición masiva de concentradores de oxígeno, ventiladores de transporte y monitores en establecimientos de salud del departamento de San Martín"
CODIGO = 2744310
DECRETO = ("326-2026-PCM", "351-2026-PCM", "los departamentos de San Martín, Ucayali y Loreto por las graves circunstancias que afectan la vida de la población a consecuencia del brote respiratorio")
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud", "Servicio de atención de salud básicos", "Establecimientos de salud")
OPMI = ("Gobierno Regional", "Gobierno Regional de San Martín", "Oficina de Programación Multianual de Inversiones", "Econ. Deysi Saavedra Tuesta")
UF = ("Gobierno Regional", "Gobierno Regional de San Martín", "Unidad Formuladora de la Dirección Regional de Salud", "Ing. Wilder Pinchi Shupingahua")
UEI = ("Gobierno Regional", "Gobierno Regional de San Martín", "Oficina de Gestión de Inversiones en Salud", "Ing. Milagros Rengifo Isuiza")
UE = "400 Salud San Martín"
_L = [("Juanjuí", "Mariscal Cáceres"), ("Saposoa", "Huallaga"), ("Bellavista", "Bellavista"), ("Picota", "Picota"), ("Tocache", "Tocache"), ("Uchiza", "Tocache"), ("Lamas", "Lamas"), ("San José de Sisa", "El Dorado"), ("Soritor", "Moyobamba"), ("Nueva Cajamarca", "Rioja"),
      ("Campanilla", "Mariscal Cáceres"), ("Pajarillo", "Mariscal Cáceres"), ("Papaplaya", "San Martín"), ("Chazuta", "San Martín")]
_UPS = [(f"{6331 + 41 * k:08d}", f"{'Hospital' if k < 5 else 'Centro de Salud'} {d}", f"{304150 + 2875 * k} E, {9208420 - 3160 * k} N", f"{d}, {p}, San Martín") for k, (d, p) in enumerate(_L)]
ACTIVOS = [A(0, "Adquisición", "Concentradores de oxígeno de 10 litros", "Equipo", "Unidad", 84, 378000, F(2027, 3, 1), F(2027, 4, 30), z(2, 3), None),
           A(0, "Adquisición", "Ventiladores de transporte", "Equipo", "Unidad", 28, 1512000, F(2027, 3, 15), F(2027, 5, 31), z(2, 4), None),
           A(0, "Adquisición", "Monitores de cinco parámetros", "Equipo", "Unidad", 42, 588000, F(2027, 4, 1), F(2027, 5, 31), z(3, 4), None)]
APARTE, APARTE_PESOS = ((21500, 34800, 9200), None), (z(1), z(2, 4), z(5))
INICIO, PLAZO = (2, 2027), 5
MANTIENE = ("400 Salud San Martín", None, None)
MASIVA = dict(sustento="El brote respiratorio llevó la demanda de oxígeno a 2,6 veces la oferta de los establecimientos de la región y 61 pacientes fueron trasladados sin ventilación asistida. Se eligieron los establecimientos con internamiento, energía estable y ambiente de vigilancia. El informe del área técnica es el N° 088-2026-DIRESA/DESP, firmado por la médica Rosa Vela Paredes y el ingeniero Hugo Tapullima Sangama.",
              activos=[("Concentradores de oxígeno de 10 litros", "Concentrador estacionario de flujo doble, pureza de 93 %, con humidificador y alarma de baja concentración"), ("Ventiladores de transporte", "Ventilador portátil de turbina para adulto y pediátrico, batería de ocho horas y circuito reutilizable"),
                       ("Monitores de cinco parámetros", "Monitor de 12 pulgadas con ECG, saturación, presión no invasiva, temperatura y respiración")], ups=_UPS)
GESTION = ((0, [0, 3]), None)
PROHIBIDOS = {f"F{B.UPN}": [cont("Juanjuí"), cont("Hospital"), cont("establecimientos")]}
DOCUMENTOS = [("01_Informe_Tecnico.docx", "Informe técnico", [s_nombre, s_emergencia, s_funcion, s_organos, s_mantiene]), ("02_Sustento_Masivo.pdf", "Sustento de la adquisición masiva", [s_masiva]),  # noqa: F405
              ("03_Establecimientos_scan.pdf", "Establecimientos de salud priorizados", [s_lista_up]), ("04_Presupuesto_y_Cronograma.xlsx", "Presupuesto y cronograma", [s_costos, s_cronograma, s_metas, s_gestion])]  # noqa: F405
LEEME = """Qué prueba: adquisición masiva registrada como optimización (nota 2 de E.5), con un activo de menos de 75 UIT que igual va en el registro completo, lista escaneada de 14 establecimientos, C.1 vacío porque las unidades productoras van en E.5.
Sin dato: E.1 (el sustento es el de la inversión masiva), registro fuera de plazo, control concurrente, registro simplificado."""
