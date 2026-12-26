"""Sistema de agua rural destruido por un deslizamiento: registro después de vencida la emergencia, lo opera una JASS."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Acobamba: sistema de agua rural dañado por un deslizamiento, por núcleo ejecutor"
NOMBRE = "Reparación de captación, línea de conducción y reservorio; adquisición de equipo de cloración; en el sistema de agua potable de la comunidad de Choclococha, distrito de Paucará, provincia de Acobamba, departamento de Huancavelica"
DECRETO = ("296-2026-PCM", None, "en el distrito de Paucará por impacto de daños a consecuencia de deslizamiento")
SINPAD = 236052
FUERA_DE_PLAZO = "El estado de emergencia venció el 28 de noviembre de 2026 y la inversión se registra el 15 de diciembre, dentro de los 30 días siguientes. El acceso a la captación estuvo cortado hasta el 24 de noviembre, por lo que la Unidad Formuladora recién pudo medir el daño de la línea de conducción y costear su reparación en los primeros días de diciembre."
FUNCION = ("18 Saneamiento", "040 Saneamiento", "0089 Saneamiento rural", "Vivienda, Construcción y Saneamiento")
OPMI = ("Gobierno Local", "Municipalidad Provincial de Acobamba", "Oficina de Programación Multianual de Inversiones", "CPC Rufina Taipe Ccanto")
UF = ("Gobierno Local", "Municipalidad Distrital de Paucará", "Unidad Formuladora de la Subgerencia de Desarrollo Territorial", "Ing. Moisés Escobar Huamaní")
UEI = ("Gobierno Local", "Municipalidad Distrital de Paucará", "Subgerencia de Infraestructura", "Ing. Nilda Poma Crispín")
UP = "Sistema de agua potable de la comunidad de Choclococha"
UBICACION = [("Huancavelica", "Acobamba", "Paucará", "Choclococha", "532 870 E, 8 594 410 N, zona 18S")]
MANTIENE = ("la Junta Administradora de Servicios de Saneamiento Choclococha", ", que cobra una cuota familiar de S/ 5 por mes")
SITUACION = [("Antes de la emergencia", "El sistema por gravedad abastecía a 96 familias con una captación de ladera de 1,1 litros por segundo, 1 850 metros de tubería de 2 pulgadas y un reservorio apoyado de 15 m3, todo construido en 2013 y en buen funcionamiento."),
             ("Después de la emergencia", "El deslizamiento del 21 de setiembre de 2026 sepultó la captación, arrastró 620 metros de tubería y rajó dos muros del reservorio. El hipoclorador quedó inservible. Las familias acarrean agua sin tratar de un manantial a 40 minutos. La ladera sigue húmeda y con grietas en la corona del deslizamiento.")]
SOLUCION = "La captación se rehace 60 metros más arriba, fuera de la masa deslizada, con cámara húmeda de concreto armado y zanja de coronación. Se tienden 620 metros de tubería HDPE de 63 milímetros por un trazo nuevo y se repara el reservorio con sellador elastomérico y malla. El sistema de cloración nuevo es por goteo, con tanque de 250 litros."
ACTIVOS = [A(0, "Reparación", "Captación de ladera", "Infraestructura", "Unidad", 1, 46300, z(2)), A(0, "Reparación", "Línea de conducción", "Infraestructura", "m", 620, 57660, z(2, 3)), A(0, "Reparación", "Reservorio apoyado de 15 m3", "Infraestructura", "Unidad", 1, 21900, z(3)),
           A(1, "Adquisición", "Equipo de cloración por goteo", "Equipamiento", "Unidad", 1, 4850, z(4))]
APARTE, APARTE_PESOS = (7200, 9600, None), (z(1), z(2, 4), z(4))
INICIO, PLAZO, MODALIDAD = (1, 2027), 4, 2
DOCUMENTOS = [("01_Expediente_de_Registro.docx", "Expediente de registro", [s_nombre, s_emergencia, s_organos, s_funcion, s_up, s_situacion, s_solucion, s_mantiene, s_costos, s_cronograma, s_metas, s_modalidad])]  # noqa: F405
LEEME = """Qué prueba: todo en un solo documento, registro dentro de los 30 días posteriores con su sustento, OPMI y UF de entidades distintas, operación a cargo de una JASS, núcleo ejecutor.
Sin dato: código único, UEP, código de la unidad productora, liquidación, control concurrente."""
