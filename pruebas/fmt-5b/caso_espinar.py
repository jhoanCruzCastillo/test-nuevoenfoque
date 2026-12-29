"""Un ministerio que hace todo, dos tipos de ampliación marginal y dos provincias completas."""
from motor_casos import *  # noqa: F403

TITULO = "Espinar y Canas: cercos y terrenos de comisarías (ministerio, provincias completas, obras por impuestos)"
NOMBRE = "Inversiones de ampliación marginal mediante cercos perimétricos y adquisición de terrenos para las comisarías de las provincias de Espinar y Canas, departamento de Cusco"
UPS = "Comisarías"
LUGARES = [("Cusco", "Espinar", None), ("Cusco", "Canas", None)]
IOARR = [(AME, 1258400.5), (AMT, 390000)]
FUNCION = ("05 Orden público y seguridad", "014 Orden interno", "0028 Operaciones policiales", "Interior")
BRECHAS = [("Servicio policial operativo básico", "Porcentaje de comisarías básicas que operan en condiciones inadecuadas", "Comisaría", "Nacional", 2025, 87.3, 7)]
_e = ("Interior", "Ministerio del Interior")
UF = (*_e, "Oficina General de Infraestructura", "Arq. Silvana Mamani Turpo")
UEI = (*_e, "Dirección de Ejecución de Obras", "Ing. Percy Huallpa Condori")
UE = (*_e, "Oficina General de Infraestructura")
EJECUTA, FUENTE = [1, 3], [0, 4]
DOCUMENTOS = [("01_Ficha_de_la_idea.pdf", "Idea agregada de IOARR en comisarías", [s_idea, s_costos]), ("02_Brecha_y_clasificacion.docx", "Brecha y clasificación funcional", [s_funcion, s_brecha]),
              ("03_Responsables_scan.pdf", "Responsables y financiamiento", [s_organos, s_dinero])]
LEEME = "Qué prueba: provincias completas (sin distrito), dos tipos de ampliación marginal distintos, dos modalidades, dos fuentes, un costo con céntimos y un documento escaneado."
