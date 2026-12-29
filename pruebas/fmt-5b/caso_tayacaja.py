"""Riego con endeudamiento, dos servicios y una fe de erratas."""
from motor_casos import *  # noqa: F403

TITULO = "Tayacaja: sistemas de riego menor con endeudamiento (10.1 SÍ, fe de erratas en el costo y en el indicador)"
NOMBRE = "Inversiones de ampliación marginal del servicio y rehabilitación en los sistemas de riego menor en la provincia de Tayacaja, departamento de Huancavelica"
UPS = "Sistemas de riego menor"
LUGARES = [("Huancavelica", "Tayacaja", "Pampas"), ("Huancavelica", "Tayacaja", "Daniel Hernández"), ("Huancavelica", "Tayacaja", "Acraquia"), ("Huancavelica", "Tayacaja", "Ahuaycha")]
IOARR = [(AMS, 1875000), (REH, 3460200), (AMI, 88400)]
FUNCION = ("10 Agropecuaria", "025 Riego", "0050 Infraestructura de riego", "Agricultura y Riego")
_s = "Servicio de provisión de agua para riego"
BRECHAS = [(_s, "Porcentaje de sistemas de riego en condiciones inadecuadas", "Sistema de riego", "Provincia de Tayacaja", 2024, 81.6, 9), (_s, "Porcentaje de superficie agrícola sin riego", "Hectáreas", "Provincia de Tayacaja", 2024, 72.4, 318.5)]
UF = ("Gobierno Regional de Huancavelica", "Gobierno Regional de Huancavelica", "Oficina Regional de Preinversión", "Ing. Yesenia Cárdenas Ichpas")
UEI = ("Gobierno Regional de Huancavelica", "Gobierno Regional de Huancavelica", "Gerencia Subregional de Tayacaja", "Ing. Marcial Riveros Laura")
UE = ("Gobierno Regional de Huancavelica", "Gobierno Regional de Huancavelica", "Gerencia Subregional Tayacaja")
EJECUTA, FUENTE = [1], [2, 4]


def erratas(k, D, E):
    D.h("Fe de erratas")
    D.p("En el informe de costos se consignó por error S/ 3 460 200 para la rehabilitación: el costo referencial correcto es de S/ 3 640 200. El total corregido es de S/ 5 603 600.")
    D.p("El valor del indicador «Porcentaje de superficie agrícola sin riego» es 74.2 y no 72.4.")


CORRIGE = {f"E{B.TIP[1]}": 3640200, f"L{B.BLOQUE[1] + 4}": 74.2}
DOCUMENTOS = [("01_Idea_agregada.docx", "Idea agregada de IOARR en riego menor", [s_idea, s_funcion, s_organos]), ("02_Costos.xlsx", "Costos referenciales", [s_costos]),
              ("03_Brecha_y_financiamiento.pdf", "Brecha y financiamiento", [s_brecha, s_dinero]), ("04_Fe_de_erratas.pdf", "Fe de erratas", [erratas])]
LEEME = "Qué prueba: endeudamiento (10.1 SÍ), dos indicadores con unidad de medida distinta, cuatro distritos y una fe de erratas que corrige un costo y un indicador."
