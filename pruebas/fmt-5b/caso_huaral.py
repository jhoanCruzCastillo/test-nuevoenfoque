"""En prosa: costos por establecimiento y por tipo, fechas y cantidades que no van."""
from motor_casos import *  # noqa: F403

TITULO = "Huaral: centros de salud contados de corrido (prosa, costos por establecimiento y por tipo, datos que despistan)"
NOMBRE = "Inversiones de optimización y ampliación marginal de la edificación en los centros de salud de la provincia de Huaral, departamento de Lima"
UPS = "Centros de salud"
LUGARES = [("Lima", "Huaral", "Chancay"), ("Lima", "Huaral", "Aucallama")]
IOARR = [(OPT, 913700), (AME, 426300)]
FUNCION = ("20 Salud", "044 Salud individual", "0096 Atención médica básica", "Salud")
BRECHAS = [("Servicio de atención de salud básicos", "Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada", "Establecimiento de salud", "Departamento de Lima", 2025, 93.7, 3)]
_e = ("Gobierno Regional de Lima", "Gobierno Regional de Lima")
UF = (*_e, "Oficina de Proyectos de Inversión en Salud", "Mg. Fiorella Changa Ríos")
UEI = (*_e, "Gerencia Regional de Infraestructura", "Ing. Abelardo Navarro Pichilingue")
UE = (*_e, "Dirección de Red de Salud Huaral")
EJECUTA, FUENTE = [0], [0]
PROHIBIDOS = {f"J{B.BLOQUE[0] + 4}": [2027, 2026], f"H{B.BLOQUE[0] + 6}": [93.7, 48], f"E{B.TIP[0]}": [1340000, 512400], B.SI_CREDITO: ["X"], f"E{B.MOD[1]}": ["X"], B.UPS: ["Centro de Salud Chancay"]}


def memo(k, D, E):
    espera(k, E, s_idea, s_funcion, s_brecha)
    D.h("Antecedentes")
    D.p("En marzo de 2026 el Gobierno Regional de Lima revisó tres centros de salud de la provincia de Huaral: Chancay y Peralvillo, en el distrito de Chancay, y Aucallama, en el distrito de Aucallama. Los tres están en funcionamiento. Entre todos tienen 48 consultorios y ambientes, y varios se usan solo medio día porque la distribución no ayuda.")
    D.h("Qué se propone")
    D.p("Se propone registrar una idea agregada con el nombre «" + NOMBRE + "», para programarla en el PMI 2027-2029. No aumenta la capacidad de los establecimientos: se redistribuyen ambientes, se compran equipos menores para usarlos mejor y se levantan los cercos que faltan.")
    D.h("Por qué")
    D.p("En el departamento de Lima, el 93.7 % de los establecimientos de salud del primer nivel de atención tiene una capacidad instalada inadecuada; es el valor de 2025 del indicador «Porcentaje de establecimientos de salud del primer nivel de atención con capacidad instalada inadecuada». La unidad de medida es el establecimiento de salud, y estas inversiones sacan de esa situación a 3. Corresponde al servicio de atención de salud básicos.")
    D.p("Según el clasificador: función 20 Salud, división funcional 044 Salud individual, grupo funcional 0096 Atención médica básica. El Sector responsable es Salud.")


def presupuesto(k, D, E):
    espera(k, E, s_organos)
    e_costos(k, E)
    e_dinero(k, E)
    D.h("Estimado")
    D.p("Por establecimiento: Chancay, S/ 512 400; Peralvillo, S/ 438 100; Aucallama, S/ 389 500. En conjunto son S/ 1 340 000.")
    D.p("Visto por tipo de inversión, la optimización de los tres centros cuesta S/ 913 700. Los cercos perimétricos, que son ampliación marginal de la edificación u obra civil, cuestan S/ 426 300.")
    D.h("Quién lo hace")
    D.p("La idea la registra la Oficina de Proyectos de Inversión en Salud del Gobierno Regional de Lima, que es la Unidad Formuladora y está a cargo de la Mg. Fiorella Changa Ríos; la misma oficina registrará luego cada IOARR. La ejecución será por administración directa y la llevará la Gerencia Regional de Infraestructura del mismo gobierno regional, como Unidad Ejecutora de Inversiones; responde el Ing. Abelardo Navarro Pichilingue. No se contratará a una empresa.")
    D.p("El presupuesto sale de la unidad ejecutora presupuestal Dirección de Red de Salud Huaral, también del Gobierno Regional de Lima, con recursos ordinarios. No habrá endeudamiento ni transferencias a otras entidades.")


DOCUMENTOS = [("01_Memo_centros_de_salud.docx", "Memo sobre los centros de salud de Huaral", [memo]), ("02_Estimado_y_encargados.pdf", "Estimado y encargados", [presupuesto])]
LEEME = """Qué prueba: todo en prosa. Trampas: costos por establecimiento junto a los costos por tipo, tres establecimientos en dos distritos, el año del PMI y el de la visita, consultorios que no son la contribución, «no se contratará» y «no habrá endeudamiento»."""
