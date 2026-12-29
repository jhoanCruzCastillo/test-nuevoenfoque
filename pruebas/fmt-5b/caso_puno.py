"""Un gobierno regional que transfiere a municipalidades, con tres tipos y dos indicadores."""
from motor_casos import *  # noqa: F403

TITULO = "Puno: escuelas primarias con transferencias a municipalidades (gobierno regional, tres tipos de IOARR, dos indicadores)"
NOMBRE = "Inversiones de rehabilitación, reposición y optimización para las instituciones educativas de nivel primaria en los distritos de Acora, Juli e Ilave, departamento de Puno"
UPS = "Instituciones educativas de nivel primaria"
LUGARES = [("Puno", "Puno", "Acora"), ("Puno", "Chucuito", "Juli"), ("Puno", "El Collao", "Ilave")]
IOARR = [(REH, 2140800), (REP, 318650), (OPT, 742000)]
FUNCION = ("22 Educación", "047 Educación básica", "0104 Educación primaria", "Educación")
_s = "Servicio de educación primaria"
BRECHAS = [(_s, "Porcentaje de locales educativos con el servicio de educación primaria con capacidad instalada inadecuada", "Local educativo", "Departamental", 2026, 97.18, 14),
           (_s, "Porcentaje de personas no matriculadas en el nivel de educación primaria respecto a la demanda potencial", "Personas", "Departamental", 2025, 2.35, 120)]
_e = ("Gobierno Regional de Puno", "Gobierno Regional de Puno")
UF = (*_e, "Subgerencia de Formulación de Inversiones", "Econ. Nélida Quispe Apaza")
UEI = (*_e, "Gerencia Regional de Infraestructura", "Ing. Efraín Ccama Flores")
UE = (*_e, "Sede Central")
EJECUTA, FUENTE = [0, 4], [3, 4]
TRANSFIERE = "El Gobierno Regional de Puno transferirá los recursos a las municipalidades de cada ámbito."
UFS = [("Municipalidad Distrital de Acora", "Unidad Formuladora de la Gerencia de Desarrollo Urbano"), ("Municipalidad Provincial de Chucuito", "Oficina de Estudios y Proyectos"), ("Municipalidad Provincial de El Collao", "Unidad de Formulación de Inversiones")]
DOCUMENTOS = [("01_Informe_tecnico.docx", "Informe técnico de la idea agregada", [s_idea, s_funcion, s_organos]), ("02_Brechas.xlsx", "Indicadores de brecha", [s_brecha]), ("03_Costos_y_transferencias.pdf", "Costos y transferencias", [s_costos, s_dinero])]
LEEME = "Qué prueba: transferencias a municipalidades (10.2 con tres Unidades Formuladoras), dos indicadores del mismo servicio, tres tipos de IOARR y tres provincias."
