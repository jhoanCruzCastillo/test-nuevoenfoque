"""Canal de riego dañado por la crecida del río: tres localizaciones y un cuadro escaneado."""
from motor_casos import *  # noqa: F403
from motor_casos import Activo as A, B, cont, fil, z

TITULO = "Camaná: infraestructura de riego dañada por la crecida del río"
NOMBRE = "Rehabilitación de bocatoma, canal principal y compuertas; reposición de compuertas metálicas e izaje; en el sistema de riego Camaná margen derecha, distritos de Nicolás de Piérola, Samuel Pastor y Quilca, provincia de Camaná, departamento de Arequipa"
CODIGO = 2754019
DECRETO = ("341-2026-PCM", "356-2026-PCM", "en 19 distritos de Arequipa por impacto de daños a consecuencia de crecida de ríos")
FUNCION = ("10 Agropecuaria", "025 Riego", "0050 Infraestructura de riego", "Desarrollo Agrario y Riego")
OPMI = ("Gobierno Nacional", "Ministerio de Desarrollo Agrario y Riego", "Oficina de Programación Multianual de Inversiones", "Econ. Ítalo Barreda Zúñiga")
UF = ("Gobierno Nacional", "Programa Subsectorial de Irrigaciones", "Unidad Formuladora de Riego Costa", "Ing. Elsa Neyra Chirinos")
UEI = ("Gobierno Nacional", "Programa Subsectorial de Irrigaciones", "Unidad Gerencial de Infraestructura de Riego", "Ing. Gonzalo Manrique Ascuña")
UEP = "006 Programa Subsectorial de Irrigaciones"
UP = "Sistema de riego Camaná margen derecha"
UBICACION = [("Arequipa", "Camaná", "Nicolás de Piérola", "San Gregorio", "746 330 E, 8 169 880 N, zona 18S"), ("Arequipa", "Camaná", "Samuel Pastor", "La Pampa", "742 915 E, 8 164 270 N, zona 18S"), ("Arequipa", "Camaná", "Quilca", "Pampa Grande", "738 480 E, 8 159 605 N, zona 18S")]
MANTIENE = ("la Junta de Usuarios del Sector Hidráulico Menor Camaná", ", con la tarifa de agua que recauda")
SITUACION = [("Situación antes y después de la crecida", "La bocatoma derivaba 9,5 m3/s a un canal principal revestido de 17,2 kilómetros, que regaba 3 140 hectáreas de arroz y ajo de 1 480 usuarios. La crecida del 3 de diciembre de 2026, de 1 120 m3/s, erosionó el barraje fijo y su poza de disipación, socavó 1 340 metros de canal y se llevó cuatro compuertas. Desde entonces el canal recibe 2 m3/s por un corte provisional hecho con maquinaria y se perdió el almácigo de 600 hectáreas. El río sigue cargado y puede haber nuevas crecidas hasta marzo.")]
SOLUCION = "Se reconstruye el barraje fijo en concreto ciclópeo revestido con piedra labrada, con una poza de disipación más larga y enrocado de protección aguas abajo. El canal se rehace en la misma sección trapezoidal, con concreto de 210 kg/cm2, juntas de poliuretano y defensa de enrocado en los tramos junto al río. Las compuertas son de acero, con izaje manual y motorizado."
ACTIVOS = [A(0, "Rehabilitación", "Bocatoma y barraje fijo", "Infraestructura", "Unidad", 1, 1870000, z(3, 7)), A(0, "Rehabilitación", "Canal principal", "Infraestructura", "m", 1340, 1742000, z(3, 8)), A(1, "Adquisición", "Compuertas metálicas", "Equipamiento", "Unidad", 4, 126400, z(7)),
           A(1, "Adquisición", "Mecanismo de izaje motorizado", "Equipamiento", "Juego", 2, 58200, z(7))]
APARTE, APARTE_PESOS = (94600, 162300, 27500), (z(1, 2), z(3, 8), z(9))
INICIO, PLAZO, MODALIDAD = (1, 2027), 9, 1
CONFLICTOS = {f"H{B.D2 + 1}": [1340, 1430]}
DOCUMENTOS = [("01_Ficha_General.docx", "Ficha general", [s_nombre, s_emergencia, s_funcion, s_organos, s_up, s_mantiene]), ("02_Sustento_Tecnico_scan.pdf", "Sustento técnico", [s_situacion, s_solucion]), ("03_Costos_y_Cronogramas.xlsx", "Costos y cronogramas", [s_costos, s_cronograma, s_metas]),  # noqa: F405
              ("04_Verificacion_de_Campo.docx", "Verificación de campo", [s_modalidad, ("Longitudes verificadas", ["Activo", "Unidad", "Cantidad por rehabilitar"], [["Canal principal", "m", 1430]])])]  # noqa: F405
LEEME = """Qué prueba: tres localizaciones, el sustento en un escaneado, un conflicto (metros de canal), OPMI de una entidad y UF de otra, operación a cargo de una junta de usuarios.
Sin dato: código de la unidad productora, control concurrente, registro fuera de plazo."""
