"""Colegios (caso de control): rehabilitación masiva de infraestructura en varias instituciones educativas."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, F, cont, z

TITULO = "Pataz: rehabilitación masiva de aulas y cercos de instituciones educativas"
NOMBRE = "Reparación de aulas y de cercos perimétricos en nueve instituciones educativas de nivel primaria de la provincia de Pataz, departamento de La Libertad"
CODIGO = 2745127
DECRETO = ("297-2026-PCM", "348-2026-PCM", "la provincia de Pataz por el incremento de la violencia vinculada a la minería ilegal")
FUNCION = ("22 Educación", "047 Educación básica", "0104 Educación primaria", "Educación", "Servicio de educación primaria", "Educación primaria")
OPMI = ("Gobierno Local", "Municipalidad Provincial de Pataz", "Oficina de Programación Multianual de Inversiones", "Econ. Elio Vidal Ponce")
UF = ("Gobierno Local", "Municipalidad Provincial de Pataz", "Unidad Formuladora", "Ing. Marisol Tirado Roldán")
UEI = ("Gobierno Local", "Municipalidad Provincial de Pataz", "Gerencia de Infraestructura y Obras", "Ing. Percy Lecca Barreto")
_L = [("La Soledad", "Parcoy"), ("Retamas", "Parcoy"), ("Llacuabamba", "Parcoy"), ("Vijus", "Pataz"), ("Chagual", "Pataz"), ("Pueblo Nuevo", "Pataz"), ("Buldibuyo", "Buldibuyo"), ("Chilia", "Chilia"), ("Nimpana", "Tayabamba")]
_UPS = [(f"{421830 + 57 * k:07d}", f"I.E. N° 80{412 + 9 * k} {n}", f"{218400 + 1760 * k} E, {9114300 - 2480 * k} N", f"{n}, {d}, Pataz, La Libertad") for k, (n, d) in enumerate(_L)]
ACTIVOS = [A(4, "Reparación", "Aulas de educación primaria", "Infraestructura", "m2", 1840, 1656000, F(2027, 3, 1), F(2027, 6, 30), z(2, 5), None),
           A(4, "Reparación", "Cercos perimétricos", "Infraestructura", "m", 760, 319200, F(2027, 4, 1), F(2027, 6, 30), z(3, 5), None)]
APARTE, APARTE_PESOS = ((64300, 82500, 18900), None), (z(1), z(2, 5), z(6))
INICIO, PLAZO = (2, 2027), 6
MANTIENE = ("Unidad de Gestión Educativa Local Pataz", None, None)
MASIVA = dict(sustento="Las nueve escuelas tienen los techos y muros dañados por las detonaciones de las bocaminas vecinas, y los cercos caídos permitieron el ingreso de personas armadas en tres de ellas. Se eligieron las que tienen más de 60 alumnos, saneamiento físico legal y estructura que admite reparación. El informe técnico N° 112-2026-MPP/GIO lo firman los ingenieros Percy Lecca Barreto y Zoila Araujo Mendo.",
              activos=[("Aulas de educación primaria", "Resane de grietas, cambio de cobertura por plancha termoacústica, puertas de seguridad y pintura"), ("Cercos perimétricos", "Reposición de paños de albañilería confinada de 2,60 metros con columnas de concreto y portón metálico")], ups=_UPS)
GESTION = ((2, [4]), None)
PROHIBIDOS = {f"F{B.UPN}": [cont("I.E."), cont("instituciones")]}
DOCUMENTOS = [("01_Resumen.pdf", "Resumen de la inversión", [s_nombre, s_funcion, s_organos, s_emergencia, s_gestion]), ("02_Sustento.docx", "Sustento", [s_masiva, s_mantiene, s_lista_up]),  # noqa: F405
              ("03_Costos.pdf", "Costos", [s_costos]), ("04_Cronogramas_scan.pdf", "Cronogramas", [s_cronograma, s_metas])]  # noqa: F405
LEEME = """Qué prueba: CASO DE CONTROL. Rehabilitación masiva (E.4 queda vacío porque el sustento va en E.5), un activo de menos de 75 UIT que igual va en el registro completo, obras por impuestos, cronogramas escaneados.
Sin dato: unidad ejecutora presupuestal, registro fuera de plazo, control concurrente, registro simplificado, C.1."""
