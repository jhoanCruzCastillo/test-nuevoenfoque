"""Motor de los casos de prueba de la FTE de Saneamiento Rural (MVCS; plantilla conocimiento/plantillas/fte-saneamiento-rural).

Cada caso es un módulo con datos ficticios (caso_*.py). De esos mismos datos salen los documentos que se suben a la
herramienta y lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs): cada sección
escribe su parte en el documento y anota las celdas a las que corresponde. Nada sale de lo que propuso la IA.

Uso:  python pruebas/fte-saneamiento-rural/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import csv
import datetime
import json
import os
import re
import site
import sys
import textwrap
from pathlib import Path

sys.path.append(site.getusersitepackages())
import openpyxl  # noqa: E402
from docx import Document  # noqa: E402
from docx.shared import Cm, Pt  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.util import Cm as PCm, Pt as PPt  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import A4, landscape  # noqa: E402
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle  # noqa: E402

AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FTE DE SANEAMIENTO RURAL (no es un documento oficial)"
F = datetime.date
AGUA, UBS, ALC, PTAR = "SISTEMA DE ABASTECIMIENTO DE AGUA POTABLE", "SISTEMA DE SANEAMIENTO BÁSICO", "SISTEMA DE ALCANTARILLADO SANITARIO", "SISTEMA DE TRATAMIENTO DE AGUAS RESIDUALES"
CLAVES = ("agua", "ubs", "alc", "ptar")
SISTEMA = dict(zip(CLAVES, (AGUA, UBS, ALC, PTAR)))
NOMBRE = {"agua": "Sistema de agua potable", "ubs": "Saneamiento básico (UBS)", "alc": "Alcantarillado sanitario", "ptar": "Tratamiento de aguas residuales", "int": "Intangibles (componente social)"}
HOJAS = {"(principal)": "Aspectos Generales", "AREA": "Área de Estudio e Influencia", "UPAP": "UP Agua Potable - UBS", "UPAS": "UP Alcantarillado", "PELI": "Exposición de UP a Peligros",
         "GEST": "Diagnóstico Gestión Operativa", "POBL": "Diagnóstico de Población", "DEMA": "Estimación de Demanda", "OFER": "Estimación de Oferta-Brecha", "ALTE": "Alternativa Técnica",
         "INVE": "Costos de Inversión", "OYM": "Costos de O&M", "FLUJ": "Flujo de Costos a PM", "BENE": "Beneficios Sociales", "PSOC": "Costos a Precios Sociales", "EVAL": "Evaluación Social",
         "SOST": "Sostenibilidad", "MML": "Matriz ML"}


# ================================================================== lo esperado
class Esperado:
    def __init__(self):
        self.celdas, self.vacias, self.prohibidos, self.conflictos, self.final, self.controles = {}, [], {}, {}, {}, {}

    def pon(self, hoja, datos):
        for c, v in datos.items():
            if v is None or v == "":
                continue
            cid = f"{hoja}!{c}" if hoja else c
            assert cid not in self.celdas, cid
            self.celdas[cid] = v.strftime("%d/%m/%Y") if isinstance(v, F) else v

    def fila(self, hoja, f, cols, valores):
        cols = cols.split()
        assert len(cols) == len(valores), (hoja, f, len(cols), len(valores))
        self.pon(hoja, {f"{c}{f}": v for c, v in zip(cols, valores)})

    def vacio(self, hoja, cols, filas):
        self.vacias += [f"{hoja}!{c}{f}" if hoja else f"{c}{f}" for f in filas for c in cols.split()]

    def tabla(self, hoja, f0, fmax, cols, filas):
        """Filas seguidas desde f0; las dos siguientes a la última (si el cuadro las tiene) deben quedar vacías."""
        assert len(filas) <= fmax - f0 + 1, (hoja, f0, len(filas))
        for k, v in enumerate(filas):
            self.fila(hoja, f0 + k, cols, v)
        n = f0 + len(filas)
        self.vacio(hoja, cols, range(n, min(n + 2, fmax + 1)))

    def salida(self, caso):
        vac = [v for v in dict.fromkeys(self.vacias) if v not in self.celdas and v not in self.conflictos]
        for c in self.conflictos:
            self.celdas.pop(c, None)
        for k, v in self.prohibidos.items():
            assert self.celdas.get(k) not in v, ("prohibido igual a lo esperado", k)
        return {"plantilla": "fte-saneamiento-rural", "caso": caso.TITULO, "celdas": self.celdas, "conflictos": self.conflictos, "vacias": vac,
                "prohibidos": self.prohibidos, "controles": self.controles, "final": self.final, "hojas": HOJAS}


cont = lambda t: {"~": t}  # noqa: E731
inicio = lambda t, n=3: cont(" ".join(str(t).split()[:n]).rstrip(",;:.")) if t else None  # noqa: E731  (texto libre: cómo empieza)
pct = lambda v: f"{v * 100:.2f}".rstrip("0").rstrip(".") + " %"  # noqa: E731
r2 = lambda x: round(x + 1e-9, 2)  # noqa: E731
TEMP = lambda t: [t, t.replace(" a ", "-"), t.replace(" a ", " - "), cont(t)]  # noqa: E731


def num(v):
    if v is None or v == "":
        return ""
    if isinstance(v, F):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, (int, float)):
        return f"{v:,.0f}".replace(",", " ") if float(v).is_integer() else (f"{v:,.2f}" if abs(v) >= 10 else f"{v:.4f}".rstrip("0")).replace(",", " ")
    return str(v)


# ================================================================== documentos: h (título), p (párrafo), t (cuadro)
def _fuente(tam, negrita=False):
    for n in (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if negrita else ["arial.ttf", "DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default(size=tam)


estilos = getSampleStyleSheet()
for _ruta in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
    if os.path.exists(_ruta):
        pdfmetrics.registerFont(TTFont("Cuerpo", _ruta))
        pdfmetrics.registerFont(TTFont("Cuerpo-B", _ruta.replace("arial.ttf", "arialbd.ttf").replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf")))
        for _s in estilos.byName.values():
            _s.fontName = "Cuerpo-B" if "Heading" in _s.name or _s.name == "Title" else "Cuerpo"
        break


class Bloques:
    """Junta los bloques y los escribe al final; el formato sale de la extensión (pdf horizontal si hay cuadros anchos)."""

    def __init__(self, nombre, titulo, escaneado=False):
        self.nombre, self.titulo, self.escaneado, self.b = nombre, titulo, escaneado, []

    def h(self, t):
        self.b.append(("h", t))

    def p(self, t):
        self.b.append(("p", t))

    def t(self, titulo, cab, filas):
        assert all(len(f) == len(cab) for f in filas), (titulo, len(cab), [len(f) for f in filas])
        self.b.append(("t", titulo, cab, filas))

    def guarda(self, carpeta):
        ruta = carpeta / self.nombre
        ext = "scan" if self.escaneado else ruta.suffix[1:]
        getattr(self, {"jpg": "img", "png": "img"}.get(ext, ext))(ruta)

    def pdf(self, ruta):
        ancho = max([len(b[2]) for b in self.b if b[0] == "t"] or [0]) > 9
        util = (26.4 if ancho else 17.8) * cm
        el = [Paragraph(self.titulo, estilos["Title"])]
        for b in self.b:
            if b[0] != "t":
                el.append(Paragraph(b[1].replace("&", "&amp;"), estilos["Heading2" if b[0] == "h" else "BodyText"]))
                continue
            _, titulo, cab, filas = b
            tam = 6 if len(cab) > 12 else 7 if len(cab) > 8 else 8
            celda = ParagraphStyle("c", parent=estilos["BodyText"], fontSize=tam, leading=tam + 1.6)
            datos = [[Paragraph(num(v).replace("&", "&amp;"), celda) for v in f] for f in [cab, *filas]]
            peso = [min(30, max(5, *(max(map(len, num(f[j]).split() or [""])) * 1.15 for f in [cab, *filas]), sum(len(num(f[j])) for f in filas) / max(1, len(filas)) * 0.55)) for j in range(len(cab))]
            tab = Table(datos, colWidths=[util * p / sum(peso) for p in peso], repeatRows=1)
            tab.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe8f1")),
                                     ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
            el += [Paragraph(titulo, estilos["Heading4"])] * bool(titulo) + [tab]

        def pie(c, d):
            c.setFont(estilos["BodyText"].fontName, 7)
            c.setFillColor(colors.red)
            c.drawString(1.5 * cm, 1 * cm, AVISO)
            c.setFillColor(colors.black)
            c.drawRightString((28 if ancho else 19.5) * cm, 1 * cm, f"Página {d.page}")
        SimpleDocTemplate(str(ruta), pagesize=landscape(A4) if ancho else A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.5 * cm, bottomMargin=1.6 * cm).build(el, onFirstPage=pie, onLaterPages=pie)

    def docx(self, ruta):
        d = Document()
        s = d.sections[0]
        if max([len(b[2]) for b in self.b if b[0] == "t"] or [0]) > 9:
            s.page_width, s.page_height = s.page_height, s.page_width
        s.left_margin = s.right_margin = Cm(1.6)
        d.styles["Normal"].font.size = Pt(9.5)
        d.add_heading(self.titulo, 0)
        d.add_paragraph(AVISO).runs[0].font.size = Pt(7)
        for b in self.b:
            if b[0] == "h":
                d.add_heading(b[1], 1)
            elif b[0] == "p":
                d.add_paragraph(b[1])
            else:
                if b[1]:
                    d.add_paragraph(b[1]).runs[0].bold = True
                t = d.add_table(rows=len(b[3]) + 1, cols=len(b[2]))
                t.style = "Table Grid"
                for i, f in enumerate([b[2], *b[3]]):
                    for c, v in zip(t.rows[i].cells, f):
                        r = c.paragraphs[0].add_run(num(v))
                        r.font.size, r.bold = Pt(7.5), i == 0
                d.add_paragraph()
        d.save(ruta)

    def xlsx(self, ruta):
        wb = openpyxl.Workbook()
        wb.remove(wb.active)
        ws = None
        for b in self.b:
            if b[0] == "h":
                ws = wb.create_sheet(re.sub(r"[\\/*?:\[\]]", "", b[1])[:31])
                ws["A1"], ws["A2"] = f"{self.titulo} – {b[1]}", AVISO
                ws["A1"].font, ws["A2"].font = Font(bold=True, size=12), Font(color="C00000", size=8)
                f = 4
            elif b[0] == "p":
                ws.cell(f, 1, b[1])
                f += 2
            else:
                if b[1]:
                    ws.cell(f, 1, b[1]).font = Font(bold=True)
                    f += 1
                for i, fila in enumerate([b[2], *b[3]]):
                    for j, v in enumerate(fila, 1):
                        c = ws.cell(f, j, v if v != "" else None)
                        c.alignment = Alignment(wrap_text=True, vertical="top")
                        if isinstance(v, F):
                            c.number_format = "DD/MM/YYYY"
                        if i == 0:
                            c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="DFE8F1")
                        a = ws.column_dimensions[openpyxl.utils.get_column_letter(j)]
                        a.width = max(a.width if a.width != 13 else 11, min(46, len(num(v)) * 0.9 if i else 11))
                    f += 1
                f += 1
        wb.save(ruta)

    def pptx(self, ruta):
        prs = Presentation()
        prs.slide_width, prs.slide_height = PCm(33.8), PCm(19)

        def texto(s, t, top, tam, alto=1.4, negrita=False):
            tf = s.shapes.add_textbox(PCm(1), PCm(top), PCm(31.8), PCm(alto)).text_frame
            tf.word_wrap = True
            r = tf.paragraphs[0].add_run()
            r.text, r.font.size, r.font.bold = t, PPt(tam), negrita
        s, top = None, 0
        for b in self.b:
            if b[0] == "h":
                s, top = prs.slides.add_slide(prs.slide_layouts[6]), 2.2
                texto(s, b[1], 0.5, 24, negrita=True)
                texto(s, AVISO, 18, 8, 0.8)
            elif b[0] == "p":
                texto(s, b[1], top, 13)
                top += 0.8 + 0.6 * (len(b[1]) // 120)
            else:
                g = s.shapes.add_table(len(b[3]) + 1, len(b[2]), PCm(1), PCm(top), PCm(31.8), PCm(0.8 * (len(b[3]) + 1))).table
                for i, f in enumerate([b[2], *b[3]]):
                    for j, v in enumerate(f):
                        g.cell(i, j).text = num(v)
                        for q in g.cell(i, j).text_frame.paragraphs:
                            q.font.size, q.font.bold = PPt(10), i == 0
                top += 0.9 * (len(b[3]) + 1) + 0.6
        prs.save(ruta)

    def img(self, ruta):
        e, y, partes = 2, 0, []
        f, fb = _fuente(12 * e), _fuente(12 * e, True)
        med = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for b in self.b:
            if b[0] == "t":
                filas = [[num(v) for v in x] for x in [b[2], *b[3]]]
                anchos = [max(med.textlength(x[j], font=fb) for x in filas) + 16 * e for j in range(len(b[2]))]
                partes.append((b[1], filas, anchos))
            else:
                partes.append((b[1], [], []))
        W = int(max([sum(a) for _, _, a in partes] + [900 * e]) + 24 * e)
        alto = 25 * e
        im = Image.new("RGB", (W, int(alto * (3 + sum(len(x[1]) + 1.4 for x in partes)))), (252, 251, 247))
        d = ImageDraw.Draw(im)
        d.text((12 * e, 8 * e), self.titulo, fill="black", font=_fuente(14 * e, True))
        y = 34 * e
        for titulo, filas, anchos in partes:
            if titulo:
                d.text((12 * e, y), titulo, fill="black", font=fb if filas else f)
                y += alto
            for i, x in enumerate(filas):
                cx = 12 * e
                for a, v in zip(anchos, x):
                    d.rectangle([cx, y, cx + a, y + alto], outline=(90, 90, 90), width=e, fill=(223, 232, 241) if i == 0 else None)
                    d.text((cx + 7 * e, y + 5 * e), v, fill="black", font=fb if i == 0 else f)
                    cx += a
                y += alto
            y += 8 * e
        d.text((12 * e, y), AVISO, fill=(200, 30, 30), font=_fuente(9 * e))
        im = im.rotate(0.5, expand=True, fillcolor=(120, 112, 100)).filter(ImageFilter.GaussianBlur(0.5))
        im.save(ruta, **({"quality": 88} if ruta.suffix == ".jpg" else {}))

    def scan(self, ruta):
        lineas = [self.titulo.upper(), ""]
        for b in self.b:
            if b[0] == "t":
                lineas += [b[1]] + ["   ·  " + "; ".join(f"{c}: {num(v)}" for c, v in zip(b[2], x) if v != "") for x in b[3]] + [""]
            else:
                lineas += [b[1].upper() if b[0] == "h" else b[1], ""]
        lineas = [x for l in lineas for x in (textwrap.wrap(l, 92) or [""])]
        im = Image.new("RGB", (1240, 1754), (250, 248, 242))
        d = ImageDraw.Draw(im)
        for i, l in enumerate(lineas):
            d.text((80, 80 + 37 * i), l, fill=(20, 20, 20), font=_fuente(24, True) if l.isupper() else _fuente(22))
        assert 80 + 37 * len(lineas) < 1680, "no cabe en una página"
        d.text((80, 1694), AVISO, fill=(200, 30, 30), font=_fuente(17))
        im.rotate(-0.9, expand=False, fillcolor=(235, 232, 225)).filter(ImageFilter.GaussianBlur(0.7)).save(ruta, "PDF", resolution=150.0)

    def csv(self, ruta):
        with open(ruta, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerows([[self.titulo], [AVISO]])
            for b in self.b:
                w.writerows([[], [b[1]]] + ([[num(v) for v in x] for x in [b[2], *b[3]]] if b[0] == "t" else []))

    def txt(self, ruta):
        ruta.write_text("\n\n".join([self.titulo.upper(), AVISO] + [b[1] for b in self.b]) + "\n", encoding="utf-8")


# ================================================================== secciones: (caso, documento, esperado)
def sistemas(c):
    return [s for s in CLAVES if s in c.SISTEMAS]


def s_general(c, D, E):
    D.h("Aspectos generales")
    D.p(f"Nombre del proyecto: {c.PROYECTO}.")
    niv = c.NIVEL.capitalize()
    D.t("Institucionalidad", ["Órgano", "Nivel de gobierno", "Entidad", "Unidad orgánica", "Responsable"], [
        ["Unidad Formuladora (UF)", niv, c.ENTIDAD, c.UF, c.UF_RESP], ["Persona que formula la ficha", niv, c.ENTIDAD, c.UF, c.FORMULADOR],
        ["Unidad Ejecutora de Inversiones (UEI)", niv, c.ENTIDAD, c.UEI, c.UEI_RESP or "Por designar"]])
    D.t("Objeto de la intervención", ["Naturaleza de la intervención", "Servicio", "Sistema"],
        [[c.SISTEMAS[s].capitalize(), "Servicio de agua potable" if s == "agua" else "Servicio de saneamiento", SISTEMA[s].capitalize()] for s in sistemas(c)])
    D.t("Localización", ["N°", "Departamento", "Provincia", "Distrito", "Centro poblado", "Ubigeo del centro poblado (INEI)"], [[k + 1, *c.LUGAR, x[0], x[1]] for k, x in enumerate(c.CCPP)])
    D.p(f"El área de estudio y el área de influencia están en la zona geográfica {c.ZONA.lower()}.")
    corto = c.ENTIDAD.split(" de ")[-1]
    E.pon("", {"I9": c.NIVEL, "I10": cont(corto), "I11": inicio(c.UF, 4), "I12": cont(" ".join(c.UF_RESP.split()[1:])), "I13": cont(" ".join(c.FORMULADOR.split()[1:])),
               "I16": c.NIVEL, "I17": cont(corto), "I18": inicio(c.UEI, 4), "C28": inicio(c.PROYECTO, 8), "D39": c.LUGAR[0], "G39": c.LUGAR[1], "K39": c.LUGAR[2]})
    if c.UEI_RESP:
        E.pon("", {"I19": cont(" ".join(c.UEI_RESP.split()[1:]))})
    else:
        E.vacias.append("I19")
        E.prohibidos["I19"] = [cont(c.UF_RESP.split()[-1]), cont(c.FORMULADOR.split()[-1])]
    E.tabla("", 32, 35, "C I N", [(c.SISTEMAS[s], "SERVICIO DE AGUA POTABLE" if s == "agua" else "SERVICIO DE SANEAMIENTO", SISTEMA[s]) for s in sistemas(c)])
    E.tabla("", 39, 42, "N R", [(cont(n), u) for n, u in c.CCPP])
    E.vacias.append("C45")
    E.pon("AREA", {"AF12": c.ZONA, "AF20": c.ZONA})
    E.vacias.append("AREA!C26")


def s_fisico(c, D, E):
    D.h("Características físicas y fuentes de agua")
    D.t("Características físicas por centro poblado", ["Centro poblado", "Tipo de suelo", "Altitud (m s. n. m.)", "Temperatura (°C)", "Precipitación anual (mm)", "Humedad (%)", "Fuente de información"],
        [[n, *f, c.FUENTE_FISICO] for (n, _), f in zip(c.CCPP, c.FISICO)])
    dice = getattr(c, "QMIN_DICE", {})
    D.t("Análisis de las fuentes de agua", ["Fuente de agua", "Fecha de aforo", "Caudal aforado (l/s)", "Caudal mínimo estimado (l/s)", "Cota (m s. n. m.)", "Este (WGS84)", "Norte (WGS84)", "Uso actual",
                                            "¿Libre disponibilidad?", "Documento", "Calidad del agua"], [[*f[:3], dice.get(k, f[3]), *f[4:]] for k, f in enumerate(c.FUENTES)])
    D.p(f"Conclusión del análisis de calidad: {c.TRATAMIENTO[1]}")
    E.tabla("AREA", 32, 35, "N Q U W Z AD", [(inicio(s, 2), a, TEMP(t), p, h, inicio(c.FUENTE_FISICO, 1)) for s, a, t, p, h in c.FISICO])
    E.tabla("AREA", 40, 47, "C I K L M O Q T W X AB", [(cont(f[0]), *f[1:9], cont(f[9]) if f[9] else None, inicio(f[10], 2)) for f in c.FUENTES])
    for k, v in dice.items():
        E.prohibidos[f"AREA!L{40 + k}"] = [v]
    E.pon("AREA", {"O50": c.TRATAMIENTO[0]})


def s_peligros(c, D, E):
    D.h("Peligros y exposición")
    D.t("Peligros en el área de estudio y grado de exposición de las unidades productoras", ["Peligro", "¿Antecedentes?", "Frecuencia", "Intensidad", "Grado de peligro", "¿Cambios futuros?",
                                                                                         "Características de los cambios", "Exposición de la UP", "Sistema expuesto"], [list(p) for p in c.PELIGROS])
    E.tabla("AREA", 56, 61, "C G H L O S T", [(*p[:6], inicio(p[6])) for p in c.PELIGROS])
    for k, p in enumerate(c.PELIGROS):
        m = {"Bajo": "G", "Medio": "I", "Alto": "K"}[p[7]]
        E.pon("PELI", {f"{m}{10 + k}": "X", f"M{10 + k}": p[8]})
        E.vacio("PELI", " ".join(x for x in "GIK" if x != m), [10 + k])


def s_unidades(c, D, E):
    D.h("Unidades productoras")
    D.t("Unidades productoras existentes (coordenadas UTM WGS84)", ["N°", "Servicio", "Sistema", "Este", "Norte", "Centro poblado que atiende", "¿En Área Natural Protegida?", "¿Restos arqueológicos?", "¿Zona inundable?"],
        [[k + 1, "Servicio de agua potable" if u[0] == "agua" else "Servicio de saneamiento", SISTEMA[u[0]].capitalize(), *u[1:]] for k, u in enumerate(c.UPS)])
    E.tabla("UPAP", 11, 26, "E L T U W AA AE AH", [("SERVICIO DE AGUA POTABLE" if u[0] == "agua" else "SERVICIO DE SANEAMIENTO", SISTEMA[u[0]], u[1], u[2], inicio(u[3], 2), *u[4:]) for u in c.UPS])
    E.vacio("UPAP", "Q", range(11, 13))
    if getattr(c, "UP_AGUA", None):
        D.t("Fuentes de la unidad productora de agua potable", ["N.° de fuentes", "Tipo de fuente", "Nombre de las fuentes", "Tipo de sistema"], [c.UP_AGUA])
        E.fila("UPAP", 33, "L N Q AA", (c.UP_AGUA[0], c.UP_AGUA[1], inicio(c.UP_AGUA[2], 2), c.UP_AGUA[3]))
        E.vacio("UPAP", "L N Q AA", [34])
        D.t("Activos del sistema de agua potable", ["Activo", "Unidad física", "Cantidad", "Dimensión: unidad", "Dimensión: cantidad", "Antigüedad (años)", "Estado", "¿Operativo?", "Lugar", "¿Documento del terreno?",
                                                    "Este", "Norte", "Descripción del estado actual"], [list(a) for a in c.ACT_AGUA])
        E.tabla("UPAP", 44, 52, "C H I K L M N O Q T V X Z", [(*a[:8], inicio(a[8], 2), *a[9:12], inicio(a[12])) for a in c.ACT_AGUA])
        E.vacio("UPAP", "C H I K L M N O Z", [67, 68])


def s_basico(c, D, E):
    if not getattr(c, "SB", None):
        E.vacio("UPAP", "C J M N P", [160, 161])
        E.vacio("UPAP", "C K M O Q S X", [168, 173])
        return
    D.h("Letrinas y UBS existentes")
    D.t("Características del suelo donde están", ["Centro poblado", "¿Nivel freático?", "¿Zona inundable?", "Tasa de percolación (min/cm)", "Características del suelo"], [[*s[:3], s[3] or "sin ensayo", s[4]] for s, _ in c.SB])
    D.t("Situación actual", ["Centro poblado", "Tipo", "Cantidad", "Material", "Antigüedad (años)", "Estado", "Operativas", "Diagnóstico"], [[s[0], *x] for s, xs in c.SB for x in xs])
    E.tabla("UPAP", 160, 163, "C J M N P", [(inicio(s[0], 2), s[1], s[2], s[3], inicio(s[4], 2)) for s, _ in c.SB])
    for k, (s, xs) in enumerate(c.SB):
        if not s[3]:
            E.vacias.append(f"UPAP!N{160 + k}")
        E.tabla("UPAP", 168 + 5 * k, 171 + 5 * k, "C K M O Q S X", [(*x[:6], inicio(x[6])) for x in xs])
    for k in range(len(c.SB), 4):
        E.vacio("UPAP", "C K M O Q S X", [168 + 5 * k])


ACT_CAB = ["Activo", "Unidad física", "Cantidad", "Dimensión: unidad", "Dimensión: cantidad", "Antigüedad (años)", "¿Operativo?", "Estado", "¿Documento del terreno?", "Este", "Norte", "Descripción del estado actual"]


def s_alcantarillado(c, D, E):
    if getattr(c, "UP_ALC", None):
        D.h("Alcantarillado y tratamiento existentes")
        cab = ["Capacidad de diseño (l/s)", "{}", "Tipo de suelo", "¿Nivel freático?", "¿Falla geológica?", "Antigüedad (años)", "¿Operativo?", "Estado", "Este", "Norte", "Descripción"]
        D.t("Sistema de alcantarillado", ["Unidad productora", "Centro poblado", *[x.format("Volumen de producción (l/s)") for x in cab]], [list(c.UP_ALC)])
        E.fila("UPAS", 11, "C E F G H I J K L M N O P", (cont("lcantarillado"), inicio(c.UP_ALC[1], 2), *c.UP_ALC[2:12], inicio(c.UP_ALC[12])))
        E.vacio("UPAS", "C F G", [12])
        D.t("Activos del alcantarillado", ACT_CAB, [list(a) for a in c.ACT_ALC])
        E.tabla("UPAS", 20, 29, "C F G H I J K L M N O P", [(*a[:11], inicio(a[11])) for a in c.ACT_ALC])
        E.vacio("UPAS", "C F G H I", [31])
    else:
        E.vacio("UPAS", "C E F G", [11])
        E.vacio("UPAS", "C F G", [20])
    if getattr(c, "UP_PTAR", None):
        D.t("Tratamiento de aguas residuales existente", ["Tipo de tratamiento", "Opción tecnológica", "Centro poblado", *[x.format("Volumen tratado (l/s)") for x in cab]], [list(c.UP_PTAR)])
        E.fila("UPAS", 47, "C D E F G H I J K L M N O P", (*c.UP_PTAR[:2], inicio(c.UP_PTAR[2], 2), *c.UP_PTAR[3:13], inicio(c.UP_PTAR[13])))
        E.vacio("UPAS", "C D F", [48])
        D.t("Cuerpo receptor", ["Nombre", "Centro poblado", "Agua residual vertida (l/s)", "Agua residual tratada (l/s)", "¿Cumple los LMP?", "¿Cumple los ECA?", "Este", "Norte", "Descripción"], [list(c.RECEPTOR)])
        E.fila("UPAS", 55, "C E F G H I J K L", (inicio(c.RECEPTOR[0], 2), inicio(c.RECEPTOR[1], 2), *c.RECEPTOR[2:8], inicio(c.RECEPTOR[8])))
        D.t("Activos del tratamiento", ACT_CAB, [list(a) for a in c.ACT_PTAR])
        E.tabla("UPAS", 64, 70, "C F G H I J K L M N O P", [(*a[:11], inicio(a[11])) for a in c.ACT_PTAR])
    else:
        E.vacio("UPAS", "C D E F G", [47])
        E.vacio("UPAS", "C F G", [55, 64])


def s_vulnerabilidad(c, D, E):
    D.h("Vulnerabilidad de las unidades productoras")
    D.t("Grado de vulnerabilidad", ["Unidad productora", "Fragilidad: tipo de construcción", "Fragilidad: normas de construcción", "Resiliencia: respuesta de los operadores", "Resiliencia: organización ante contingencias",
                                    "Resiliencia: capacidad financiera", "Resiliencia: recursos para la respuesta"], [[SISTEMA[u[0]].capitalize(), *v] for u, v in zip(c.UPS, c.VULNERABILIDAD)])
    E.tabla("PELI", 23, 38, "I K M O Q S", c.VULNERABILIDAD)


def s_gestion(c, D, E):
    if not getattr(c, "GESTION", None):
        E.vacio("GEST", "C E F H I J", [12, 17])
        E.vacio("GEST", "C E G", [44])
        return
    D.h("Gestión de los servicios")
    D.t("Gestión actual por centro poblado", ["Centro poblado", "Sistema", "Operador", "¿Plan operativo?", "¿Personal, materiales y equipos?", "Cobertura", "Costo de O&M (S/ por mes)", "Cuota familiar (S/ por mes)", "¿Subsidio?",
                                              "Conexiones domésticas", "Comerciales", "Estatales", "Sociales", "Restricciones"],
        [[c.CCPP[k][0], SISTEMA[g[0]].capitalize(), *g[1:4], pct(g[4]), *g[5:]] for k, gs in enumerate(c.GESTION) for g in gs])
    for k, gs in enumerate(c.GESTION):
        E.tabla("GEST", 12 + 5 * k, 15 + 5 * k, "C E F G H I J K L M N O Q", [(SISTEMA[g[0]], *g[1:12], inicio(g[12])) for g in gs])
    for k in range(len(c.GESTION), 4):
        E.vacio("GEST", "C E F H I J", [12 + 5 * k])
    D.t("Continuidad y cloro residual", ["Centro poblado", "Personas con agua las 24 horas y los 7 días", "Viviendas con cloro residual ≥ 0.5 mg/l"], [[n, *x] for (n, _), x in zip(c.CCPP, c.CALIDAD)])
    for col, x in zip("EFGH", c.CALIDAD):
        E.pon("GEST", {f"{col}35": x[0], f"{col}36": x[1]})
    D.t("Mantenimiento que se realiza", ["Sistema", "Componente", "Activo", "Preventivo", "Correctivo", "Frecuencia", "Último mantenimiento", "Acciones realizadas"], [[NOMBRE[s], *m] for s in CLAVES for m in c.MANTENIMIENTO.get(s, [])])
    for s, f0, f1, cols in (("agua", 44, 63, "C E G H I J K"), ("ubs", 90, 94, "C G H I J K"), ("alc", 118, 127, "C G H I J K"), ("ptar", 144, 150, "C G H I J K")):
        ms = c.MANTENIMIENTO.get(s, [])
        E.tabla("GEST", f0, f1, cols, [(*(m[:2] if s == "agua" else m[1:2]), inicio(m[2]), inicio(m[3]), m[4], m[5], inicio(m[6])) for m in ms])
    E.vacio("GEST", "C E G H", [65])


def s_poblacion(c, D, E):
    D.h("Población")
    pob, viv = [x[0] for x in c.POB], [x[1] for x in c.POB]
    dens = r2(sum(pob) / sum(viv))
    cob = lambda a: pct(round(sum(x[0] for x in a) / sum(pob), 4))  # noqa: E731
    ing = r2(sum(x[2] for x in c.POB) / len(c.POB))
    vals = [sum(pob), sum(viv), dens, cob(c.ACCESO_AGUA), cob(c.ACCESO_SAN), ing, c.IE_N, c.OTRAS_N, pct(c.TASA)]
    rot = ["Población actual (habitantes)", "N.° total de viviendas", "Densidad poblacional (hab/vivienda)", "Cobertura de agua potable", "Cobertura de saneamiento", "Ingreso promedio mensual por vivienda (S/)",
           "N.° de instituciones educativas (locales)", "N.° de otras instituciones estatales o sociales (locales)", "Tasa de crecimiento poblacional anual"]
    D.t(f"Datos generales, año base {c.ANIO_BASE}", ["Dato", "Valor", "Fuente"], [[a, b, f] for a, b, f in zip(rot, vals, c.FUENTES_DATO)])
    E.pon("POBL", {"N11": c.ANIO_BASE, "L20": c.IE_N, "L21": c.OTRAS_N, "L22": c.TASA, **{f"N{14 + k}": inicio(f, 2) for k, f in enumerate(c.FUENTES_DATO)}})
    D.t("Información por centro poblado", ["Centro poblado", "Población (personas)", "Viviendas", "Ingreso promedio mensual familiar (S/)", "Fuente"], [[n, *x] for (n, _), x in zip(c.CCPP, c.POB)])
    E.tabla("POBL", 27, 30, "H J L N", [tuple(x) for x in c.POB])
    D.t("Acceso a los servicios", ["Centro poblado", "Agua potable: población con acceso", "Agua potable: viviendas con conexión", "Saneamiento: población con acceso", "Saneamiento: viviendas con acceso"],
        [[n, *a, *s] for (n, _), a, s in zip(c.CCPP, c.ACCESO_AGUA, c.ACCESO_SAN)])
    for k, (a, s) in enumerate(zip(c.ACCESO_AGUA, c.ACCESO_SAN)):
        E.fila("POBL", 51 + k, "L R", a)
        E.fila("POBL", 61 + k, "L R", s)
    E.vacio("POBL", "L R", [51 + len(c.POB), 61 + len(c.POB)])
    if any(c.ACARREO):
        D.t("Acarreo de agua de las familias sin conexión (encuesta de campo)", ["Quién acarrea", "Tiempo por viaje (min)", "Viajes por día", "Baldes por viaje", "Capacidad del balde (litros)"],
            [[q, *(a or ("no acarrea", "", "", ""))] for q, a in zip(["Madre", "Padre", "Hijos mayores", "Hijos menores"], c.ACARREO)])
    for k, a in enumerate(c.ACARREO):
        if a:
            E.fila("POBL", 38 + k, "F H J L", a)
    E.final.update({"POBL!L14": sum(pob), "POBL!L15": sum(viv)})
    E.controles["poblacion"] = sum(pob)


def s_involucrados(c, D, E):
    D.h("Involucrados")
    D.t("Matriz de involucrados", ["Involucrado", "Posición", "Interés", "Estrategia", "Compromiso"], [list(x) for x in c.INVOLUCRADOS])
    E.tabla("POBL", 71, 77, "C G J N R", [(inicio(x[0]), {"Cooperante": ["Coperante", "Cooperante"]}.get(x[1], x[1]), *map(inicio, x[2:])) for x in c.INVOLUCRADOS])


INFRA = {"agua": "Infraestructura del Sistema de Abastecimiento", "ubs": "Infraestructura del Sistema de Saneamiento", "alc": "Infraestructura del Sistema de Alcantarillado", "ptar": "Infraestructura del Sistema de Tratamiento"}
COL_ARBOL = {"agua": "F", "ubs": "J", "alc": "N", "ptar": "R", "gestion": "V"}


def s_arbol(c, D, E):
    D.h("Árbol de problemas")
    D.p(f"Problema central: {c.PROBLEMA}.")
    nom = lambda s: NOMBRE.get(s, "Gestión de los servicios")  # noqa: E731
    D.t("Causas", ["Ámbito", "Causa directa", "Causas indirectas"], [[nom(s), a, "; ".join(xs)] for s, (a, xs) in c.CAUSAS.items()])
    D.p(f"Efecto directo: {c.EFECTO}.")
    D.h("Árbol de objetivos")
    D.p(f"Objetivo central: {c.OBJETIVO}.")
    D.t("Medios", ["Ámbito", "Medio de primer nivel", "Medios fundamentales"], [[nom(s), a, "; ".join(xs)] for s, (a, xs) in c.MEDIOS.items()])
    D.p(f"Fin específico: {c.FIN}.")
    E.pon("POBL", {"F82": inicio(c.PROBLEMA, 5), "F95": inicio(c.EFECTO), "F101": inicio(c.OBJETIVO, 5), "F113": inicio(c.FIN)})
    for s, col in COL_ARBOL.items():
        if s != "gestion":  # encabezado de la columna, de lista de una sola opción
            (E.pon("POBL", {f"{col}85": inicio(INFRA[s], 5)}) if s in c.CAUSAS else E.vacias.append(f"POBL!{col}85"))
        for arbol, f1, f2 in ((c.CAUSAS, 87, 90), (c.MEDIOS, 105, 108)):
            if s in arbol:
                E.pon("POBL", {f"{col}{f1}": inicio(arbol[s][0]), **{f"{col}{f2 + i}": inicio(x) for i, x in enumerate(arbol[s][1])}})
                E.vacio("POBL", col, range(f2 + len(arbol[s][1]), f2 + 4))
            else:
                E.vacio("POBL", col, [f1, f2])


def s_alternativas(c, D, E):
    D.h("Alternativas de solución")
    cab = ["Servicio", "Unidad productora", "Descripción de la alternativa"]
    for n, alt in enumerate(c.ALTERNATIVAS, 1):
        D.t(f"Alternativa {n}" + (" (elegida)" if n == 1 and len(c.ALTERNATIVAS) > 1 else ""), cab, [list(x) for x in alt])
        for k, x in enumerate(alt):
            E.fila("POBL", 115 + 3 * n + k, "D J P", (inicio(x[0]), inicio(x[1]), inicio(x[2], 4)))
        E.vacio("POBL", "D J P", range(115 + 3 * n + len(alt), 118 + 3 * n))
    if len(c.ALTERNATIVAS) == 1:
        E.vacio("POBL", "D J P", [121, 122])
        E.vacio("EVAL", "J", [76, 78, 80, 84])
    E.vacio("EVAL", "L", [76, 78, 80, 82, 84])
    D.p(f"Análisis de alternativas: {c.ANALISIS_ALT}")
    E.pon("POBL", {"C128": "*"})


def s_brecha(c, D, E):
    b = c.BRECHA
    D.h("Contribución al cierre de brechas")
    filas = [("agua", "Población rural sin acceso al servicio de agua potable mediante red pública o pileta pública", "Personas", 139),
             ("san", "Población rural sin acceso al servicio de alcantarillado u otras formas de disposición sanitaria de excretas", "Personas", 140),
             ("cloro", "Viviendas rurales con servicio de agua con cloro residual menor al límite permisible (0.5 mg/l)", "Viviendas", 144),
             ("horas", "Población rural que no tiene continuidad del servicio de agua potable", "Personas", 146)]
    D.t("", ["Indicador de brecha", "Unidad", "Contribución del proyecto"], [[t, u, b[k]] for k, t, u, _ in filas if k in b])
    for k, _, _, f in filas:
        E.pon("POBL", {f"S{f}": b.get(k)})
        if k not in b:
            E.vacias.append(f"POBL!S{f}")


DEM = [(25, "Cobertura de agua potable", 1), (26, "Cobertura de disposición sanitaria de excretas (UBS)", 1), (27, "Cobertura de alcantarillado sanitario", 1), (28, "Dotación domiciliaria (l/hab/día)", 0),
       (29, "Consumo de una institución educativa (l/día)", 0), (30, "Regulación para el volumen de almacenamiento", 1), (31, "Coeficiente de demanda máxima diaria, K1", 0), (32, "Coeficiente de demanda máxima horaria, K2", 0),
       (33, "Pérdidas de agua", 1), (34, "Horas de servicio al día", 0), (35, "Horas de bombeo al día", 0), (36, "Horas de reserva", 0), (37, "Factor de contribución al alcantarillado", 1)]


def s_demanda(c, D, E):
    D.h("Horizonte y demanda")
    D.p(f"Fase de ejecución: {c.MESES[0] + c.MESES[1]} meses ({c.MESES[0]} de expediente técnico y {c.MESES[1]} de obra). Fase de funcionamiento: 20 años.")
    E.pon("DEMA", {"F8": sum(c.MESES)})
    E.prohibidos["DEMA!F8"] = [c.MESES[1], round(sum(c.MESES) / 12, 2)]
    dice = getattr(c, "DEMANDA_DICE", {})
    v = lambda x, p: "—" if x is None else pct(x) if p else x  # noqa: E731
    D.t("Parámetros de la demanda", ["Parámetro", "Sin proyecto", "Con proyecto"], [[t, v(c.DEMANDA[f][0], p), v(dice.get(f, c.DEMANDA[f][1]), p)] for f, t, p in DEM if f in c.DEMANDA])
    for f, _, _ in DEM:
        s, x = c.DEMANDA.get(f, (None, None))
        for col, y in (("H", s), ("J", x)):
            if f == 25 and col == "H" or f == 29 and col == "J":
                continue
            E.pon("DEMA", {f"{col}{f}": y})
            if y is None and f not in (26, 27, 35, 36):
                E.vacias.append(f"DEMA!{col}{f}")
    for f, x in dice.items():
        E.prohibidos[f"DEMA!J{f}"] = [x]
    D.t("Consumo de las instituciones educativas", ["Institución educativa", "N.° de instituciones", "Alumnos", "Consumo (l por alumno por día)"], [list(x) for x in c.IE])
    E.tabla("DEMA", 15, 17, "N P Q R", [(inicio(x[0], 2), *x[1:]) for x in c.IE])
    for f0, clave, txt in ((74, "ubs", "UBS para otras conexiones (escuela, posta y local comunal)"), (103, "alc", "Conexiones de alcantarillado para otras conexiones (instituciones)")):
        o = getattr(c, "OTRAS", {}).get(clave)
        if o:
            D.p(f"{txt}: {o[0]} en el año base y {o[1]} en cada año, del año 0 al año 20.")
            E.pon("DEMA", {f"I{f0}": o[0], **{f"I{f0 + k}": o[1] for k in range(1, 22)}})
        else:
            E.vacio("DEMA", "I", [f0, f0 + 5])


OFE = ["Fuente (l/s)", "Captación (l/s)", "Línea de impulsión (l/s)", "Planta de tratamiento de agua (l/s)", "Línea de conducción (l/s)", "Volumen de almacenamiento (m3)", "Línea de aducción (l/s)", "Red de distribución (l/s)",
       "Conexiones domiciliarias de agua"]


def s_oferta(c, D, E):
    if not getattr(c, "OFERTA", None):
        return
    D.h("Oferta")
    rot = {**{11 + k: x for k, x in enumerate(OFE)}, 25: "UBS totales", 26: "Conexiones domiciliarias de alcantarillado", 27: "Volumen de tratamiento de aguas residuales (m3/día)"}
    D.t("Capacidad actual y oferta optimizada (sin inversión)", ["Componente", "Capacidad actual", "Oferta optimizada"], [[rot[f], *x] for f, x in c.OFERTA.items()])
    for f, x in c.OFERTA.items():
        E.fila("OFER", f, "H J", x)


def s_tecnica(c, D, E):
    D.h("Análisis técnico y metas físicas")
    for k, s in enumerate(CLAVES):
        if s not in c.TECNICA:
            E.vacio("ALTE", "G", range(10 + 3 * k, 13 + 3 * k))
            E.vacias.append(f"ALTE!N{10 + 3 * k}")
            continue
        loc, tam, tec, plan = c.TECNICA[s]
        D.t(NOMBRE[s], ["Factor", "Sustento"], [["Localización", loc], ["Tamaño", tam], ["Tecnología", tec], ["Planteamiento técnico", plan]])
        E.pon("ALTE", {f"G{10 + 3 * k}": inicio(loc), f"G{11 + 3 * k}": inicio(tam), f"G{12 + 3 * k}": inicio(tec), f"N{10 + 3 * k}": inicio(plan)})
    if "agua" in c.OBRAS:
        D.p(f"Tipo de sistema de agua potable: {c.TIPO_AGUA.lower()}.")
        E.pon("ALTE", {"C29": c.TIPO_AGUA})
    cab = ["Naturaleza", "Activo", "Factor productivo", "Unidad física", "Cantidad", "Dimensión: unidad", "Dimensión: cantidad", "Tecnología y características", "Documento de disponibilidad"]
    lim = {"agua": [(30, 49)], "ubs": [(83, 87), (89, 93), (95, 99), (101, 105)], "alc": [(111, 120)], "ptar": [(137, 143)]}
    COLS = "C E G I J K L M O"
    for s in CLAVES:
        obras = c.METAS.get(s)
        if not obras:
            E.vacio("ALTE", COLS, [lim[s][0][0]])
            continue
        grupos = obras if s == "ubs" else [obras]
        for k, (g, (a, b)) in enumerate(zip(grupos, lim[s])):
            if g:
                D.t(f"Metas físicas: {NOMBRE[s]}" + (f", {c.CCPP[k][0]}" if s == "ubs" else ""), cab, [list(x) for x in g])
            E.tabla("ALTE", a, b, COLS, [(*x[:7], inicio(x[7], 2), inicio(x[8], 3)) for x in g])
        for a, _ in lim[s][len(grupos):]:
            E.vacio("ALTE", COLS, [a])
    E.vacio("ALTE", "C E G I J K L", [51, 71, 122, 145])
    ints = c.OBRAS["int"][:2]
    D.t("Metas del componente social", ["Naturaleza", "Plan", "Factor productivo", "Unidad", "Cantidad"], [["Implementación", x[1], "Intangible", x[2], x[3]] for x in ints])
    for k, x in enumerate(ints):
        E.fila("ALTE", 155 + k, "C E G J", ("Implementación", x[1], "Intangible", x[3]))


INV = {"agua": (11, 12, 29, 93, 110, 156), "ubs": (30, 31, 41, 111, 121, 175), "alc": (42, 43, 53, 122, 132, 187), "ptar": (54, 55, 60, 133, 138, 199)}
IND = [(69, 144, 212, "Elaboración del expediente técnico"), (70, 145, 213, "Supervisión del expediente técnico"), (72, 147, 215, "Supervisión de la obra"), (73, 148, 216, "Supervisión del componente social"),
       (74, 149, 217, "Gestión del proyecto"), (75, 150, 218, "Liquidación")]


def costo(c, s):
    directo = sum(x[3] * x[4] for x in c.OBRAS[s]) + (c.MITIGA[s] + c.FLETE[s] if s != "int" else 0)
    return r2(directo * (1 + c.GG + c.UTI) * (1 + c.IGV))


def s_presupuesto(c, D, E):
    D.h("Presupuesto de inversión")
    ext = f"Gastos generales: {pct(c.GG)} del costo de inversión. " + (f"Utilidad: {pct(c.UTI)}. IGV: {pct(c.IGV)}." if c.UTI else c.SIN_IGV)
    D.p(ext + " Los costos unitarios son directos.")
    E.pon("INVE", {"O9": c.GG, **({"P9": c.UTI, "R9": c.IGV} if c.UTI else {})})
    if not c.UTI:
        E.prohibidos.update({"INVE!P9": [0.05, 0.07, 0.08, 0.1], "INVE!R9": [0.18]})
    total = 0
    for s in (*CLAVES, "int"):
        if s not in c.OBRAS:
            t, a, *_ = INV[s]
            E.vacio("INVE", "D F H I J", [a])
            E.vacio("INVE", "L M", [t])
            continue
        D.t(NOMBRE[s], ["Naturaleza", "Activo", "Unidad", "Metrado", "Costo unitario (S/)", "Parcial (S/)"], [[*x[:5], r2(x[3] * x[4])] for x in c.OBRAS[s]])
        total += costo(c, s)
        fs = [(x[0], x[1], [x[2], cont(x[2])], x[3], x[4]) for x in c.OBRAS[s]]
        if s == "int":
            E.tabla("INVE", 62, 65, "D F H I J", fs)
            D.p(f"Costo total de intangibles con gastos generales{', utilidad e IGV' if c.UTI else ''}: S/ {num(costo(c, s))}.")
        else:
            t, a, b, *_ = INV[s]
            D.p(f"Mitigación de impacto ambiental: S/ {num(c.MITIGA[s])}. Flete: S/ {num(c.FLETE[s])}. Costo total del sistema con gastos generales{', utilidad e IGV' if c.UTI else ''}: S/ {num(costo(c, s))}.")
            E.tabla("INVE", a, b, "D F H I J", fs)
            E.pon("INVE", {f"L{t}": c.MITIGA[s], f"M{t}": c.FLETE[s]})
            E.final[f"INVE!S{t}"] = costo(c, s)
            E.controles[{"agua": "inversion-agua", "ubs": "inversion-ubs", "alc": "inversion-alcantarillado", "ptar": "inversion-ptar"}[s]] = costo(c, s)
    D.t("Estudio definitivo, supervisión, gestión y liquidación (montos con impuestos)", ["Concepto", "Unidad", "Cantidad", "Costo (S/)"], [[IND[k][3], *x[:3]] for k, x in c.INDIRECTOS.items()])
    for k, (f, *_r) in enumerate(IND):
        x = c.INDIRECTOS.get(k)
        if x:
            E.fila("INVE", f, "H I J", ([x[0], cont(x[0])], *x[1:3]))
            total += x[1] * x[2]
        else:
            E.vacio("INVE", "H I J", [f])
    if c.CONTROL:
        D.p(f"Costo de control concurrente: S/ {num(c.CONTROL)}.")
        E.pon("INVE", {"S78": c.CONTROL})
        total += c.CONTROL
    else:
        E.vacias.append("INVE!S78")
    D.p(f"COSTO TOTAL DE INVERSIÓN DEL PROYECTO: S/ {num(r2(total))}.")
    E.final["INVE!S79"] = E.controles["inversion-total"] = r2(total)


def s_cronograma(c, D, E):
    D.h("Cronograma de ejecución")
    n = c.PERIODOS
    unid = {"Mensual": "Mes", "Bimestral": "Bimestre", "Trimestral": "Trimestre"}[c.PERIODICIDAD]
    D.p(f"Periodicidad: {c.PERIODICIDAD.lower()}. La programación física está en cantidades del metrado de cada activo.")
    E.pon("INVE", {"K91": c.PERIODICIDAD})
    per = [f"{unid} {k}" for k in range(1, n + 1)]
    PER = "KLMNOPQR"
    fechas = []
    for s in (*CLAVES, "int"):
        if s not in c.OBRAS:
            continue
        ini, fin = c.FECHAS[s]
        D.t(f"Programación física: {NOMBRE[s]}", ["Activo", "Unidad", "Metrado", *per], [[x[1], x[2], x[3], *(x[5].get(k, "") for k in range(1, n + 1))] for x in c.OBRAS[s]])
        fechas.append([NOMBRE[s], ini, fin])
        a = 139 if s == "int" else INV[s][3]
        for k, x in enumerate(c.OBRAS[s]):
            assert abs(sum(x[5].values()) - x[3]) < 1e-6, (s, x[1], sum(x[5].values()), x[3])
            E.pon("INVE", {f"{PER[p - 1]}{a + k}": q for p, q in x[5].items()})
            if s == "int":
                E.pon("INVE", {f"I{a + k}": ini, f"J{a + k}": fin, f"I{206 + k}": ini, f"J{206 + k}": fin})
        E.vacio("INVE", " ".join(PER), [a + len(c.OBRAS[s])] if len(c.OBRAS[s]) < (4 if s == "int" else 6 if s == "ptar" else 11) else [])
        if s != "int":
            E.pon("INVE", {f"I{a}": ini, f"J{a}": fin, f"I{INV[s][5]}": ini, f"J{INV[s][5]}": fin})
    for k, x in c.INDIRECTOS.items():
        fechas.append([IND[k][3], x[3], x[4]])
        E.pon("INVE", {f"I{IND[k][1]}": x[3], f"J{IND[k][1]}": x[4], f"I{IND[k][2]}": x[3], f"J{IND[k][2]}": x[4], **{f"{PER[p - 1]}{IND[k][1]}": q for p, q in x[5].items()}})
    D.t("Programación de los costos indirectos (fracción del servicio)", ["Concepto", *per], [[IND[k][3], *(x[5].get(p, "") for p in range(1, n + 1))] for k, x in c.INDIRECTOS.items()])
    D.t("Fechas de inicio y término (ejecución física y financiera)", ["Rubro", "Inicio", "Término"], fechas)


RUB = ["Mano de obra calificada", "Mano de obra semicalificada", "Mano de obra no calificada", "Herramientas", "Materiales", "Insumos", "Energía eléctrica"]
TRAMOS = {"admin": (13, "G", "Agua potable: administración y operación"), "rut": (23, "G", "Agua potable: mantenimiento rutinario"), "per": (30, "G", "Agua potable: mantenimiento periódico"),
          "ubs_rut": (100, "H", "Mantenimiento rutinario de UNA unidad básica de saneamiento"), "ubs_per": (107, "H", "Mantenimiento periódico de UNA unidad básica de saneamiento"),
          "san_op": (123, "H", "Alcantarillado y tratamiento: operación"), "san_rut": (131, "H", "Alcantarillado y tratamiento: mantenimiento rutinario"), "san_per": (138, "H", "Alcantarillado y tratamiento: mantenimiento periódico")}
SOC = {"admin": (76, "Agua potable: administración y operación"), "rut": (85, "Agua potable: mantenimiento rutinario"), "per": (92, "Agua potable: mantenimiento periódico"), "ubs_rut": (163, "Rutinario de UNA UBS"),
       "ubs_per": (170, "Periódico de UNA UBS"), "san_op": (185, "Alcantarillado y tratamiento: operación"), "san_rut": (193, "Alcantarillado y tratamiento: mantenimiento rutinario"),
       "san_per": (200, "Alcantarillado y tratamiento: mantenimiento periódico")}


def monto(x):
    return x[0] * x[1] * x[2] if x else 0


def s_oym(c, D, E):
    D.h("Operación y mantenimiento")
    D.p("Cada rubro: cantidad, costo unitario (S/) y número de veces al año.")
    for t, (f0, cu, nom) in TRAMOS.items():
        if t not in c.OYM:
            E.vacio("OYM", f"F {cu} I L M N", [f0, f0 + 1])
            continue
        r = c.OYM[t]
        D.t(nom, ["Rubro", "Unidad", "Con proyecto: cantidad", "Con proyecto: costo unitario", "Con proyecto: veces al año", "Sin proyecto: cantidad", "Sin proyecto: costo unitario", "Sin proyecto: veces al año"],
            [[RUB[k], u, *(a or ("", "", "")), *(b or ("", "", ""))] for k, (u, a, b) in r.items()])
        for k in range(7 if t == "admin" else 6):
            u, a, b = r.get(k, (None, None, None))
            E.pon("OYM", {f"E{f0 + k}": u and [u, inicio(u, 1)]})
            for cols, x in ((f"F {cu} I", a), ("L M N", b)):
                if x:
                    E.fila("OYM", f0 + k, cols, x)
                else:
                    E.vacio("OYM", cols, [f0 + k])
    if "admin" in c.OYM:
        D.p(f"Desinfección: se requieren {c.CLORO[0]} kg de hipoclorito de calcio por m3 de agua; precio del hipoclorito: S/ {num(c.CLORO[1])} por kg.")
        E.pon("OYM", {"F42": c.CLORO[0], "F43": c.CLORO[1]})
        for k, cel, idc in ((1, "J37", "oym-agua"), (2, "O37", "oym-agua-sin")):
            v = sum(monto(x[k]) for t in ("admin", "rut", "per") for x in c.OYM.get(t, {}).values())
            D.p(f"Costo fijo anual de operación y mantenimiento del agua potable {'con' if k == 1 else 'sin'} proyecto: S/ {num(v)}.")
            E.final[f"OYM!{cel}"] = v
            if v:
                E.controles[idc] = v
    if getattr(c, "N_UBS", None):
        D.p(f"Cantidad de UBS por mantener: {c.N_UBS[1]} con proyecto; sin proyecto, {c.N_UBS[0] or 'ninguna recibe mantenimiento'}.")
        E.pon("OYM", {"J114": c.N_UBS[1], "O114": c.N_UBS[0] or None})
    if "san_op" in c.OYM:
        for k, cel, idc in ((1, "J144", "oym-saneamiento"), (2, "O144", "oym-saneamiento-sin")):
            v = sum(monto(x[k]) for t in ("san_op", "san_rut", "san_per") for x in c.OYM[t].values())
            D.p(f"Costo anual de operación y mantenimiento de alcantarillado y tratamiento {'con' if k == 1 else 'sin'} proyecto: S/ {num(v)}.")
            E.final[f"OYM!{cel}"] = v
            if v:
                E.controles[idc] = v


def s_social(c, D, E):
    D.h("Evaluación social")
    RS = ["Bienes transables", "Bienes no transables", "Mano de obra calificada", "Mano de obra semicalificada", "Mano de obra no calificada", "Combustible"]
    D.t("Parámetros (Anexo N.° 11 de la Directiva General)", ["Parámetro", "Valor"], [["Valor social del tiempo, propósito laboral, ámbito rural (S/ por hora)", 4.56], ["Factor de propósito no laboral, adultos", 0.3],
                                                                                    ["Factor de propósito no laboral, menores", 0.15], ["Tasa social de descuento", "8 %"], *[[f"Factor de corrección: {a.lower()}", b] for a, b in zip(RS, c.FC)],
                                                                                    ["Factor de corrección del estudio definitivo, supervisión, gestión y liquidación", c.FC[2]], ["Factor de corrección del precio del hipoclorito", 0.847]])
    if any(c.ACARREO):
        D.p("Acarrear agua es un propósito no laboral: el valor social del tiempo es S/ 1.368 por hora para la madre, el padre y los hijos mayores, y S/ 0.684 por hora para los hijos menores.")
    E.pon("BENE", {"O24": 4.56, "O25": 0.3, "O26": 0.15})
    for k, a in enumerate(c.ACARREO):
        if a:
            E.pon("BENE", {f"H{33 + k}": 0.684 if k == 3 else 1.368})
    E.vacio("BENE", "K", [44, 50])
    sis = [s for s in (*CLAVES, "int") if s in c.OBRAS]
    des = {}
    for s in sis:
        t = costo(c, s)
        v = [r2(t * p) for p in c.REPARTO[s]]
        k = max(range(6), key=lambda i: v[i])
        v[k] = r2(v[k] + t - sum(v))
        des[s] = v
    D.t("Inversión a precios de mercado por rubro (S/, con impuestos)", ["Rubro", *[NOMBRE[s] for s in sis]], [[r, *(des[s][k] or "" for s in sis)] for k, r in enumerate(RS)] + [["Total", *(r2(sum(des[s])) for s in sis)]])
    for s, f in zip((*CLAVES, "int"), (12, 20, 28, 36, 44)):
        if s in sis:
            for k in range(6):
                if des[s][k]:
                    E.fila("PSOC", f + k, "G J", (des[s][k], c.FC[k]))
        else:
            E.vacio("PSOC", "G", [f, f + 1])
    E.pon("PSOC", {f"J{f}": c.FC[2] for f in range(52, 56)})
    filas = []
    for t, (f0, nom) in SOC.items():
        if t not in c.OYM:
            E.vacio("PSOC", "E M", [f0 + 1])
            continue
        for lado, k, cm, cf in (("con proyecto", 1, "E", "G"), ("sin proyecto", 2, "M", "N")):
            r = c.OYM[t]
            nt = r2(sum(monto(r[i][k]) for i in (3, 4, 5) if i in r))
            en = r2(monto(r[6][k])) if 6 in r else 0
            hay = nt or en or any(monto(x[k]) for x in r.values())
            if hay:
                filas.append([f"{nom}, {lado}", nt or "", en or ""])
            E.pon("PSOC", {f"{cm}{f0 + 1}": nt or None, f"{cm}{f0 + 5}": en or None})
            E.pon("PSOC", {f"{cf}{f0 + 1}": c.FC[1], **{f"{cf}{f0 + i}": c.FC[i] for i in ((2, 3, 4, 5) if en else (2, 3, 4))}})
    D.t("Operación y mantenimiento anual a precios de mercado: bienes no transables (herramientas, materiales e insumos) y combustible (energía), en S/", ["Tramo", "Bienes no transables", "Combustible y energía"], filas)
    D.p("No hay bienes transables en la operación y el mantenimiento. Los factores de corrección son los mismos con y sin proyecto.")
    if "agua" in c.OBRAS:
        E.pon("PSOC", {"H105": 0.847})
        E.pon("EVAL", {"Q13": 0.08, "K92": c.TIPO_FUENTE})
        D.p(f"Costo per cápita del agua potable: el proyecto usa {c.TIPO_FUENTE.lower().replace('subterranea', 'subterránea')}.")
    if len(c.OBRAS) > 2:
        E.pon("EVAL", {"K46": 0.08})
    if "ubs" in c.OBRAS:
        E.pon("EVAL", {"K93": c.TEC_UBS})
        D.p(f"Costo per cápita del saneamiento básico: tecnología de las UBS, {c.TEC_UBS.lower().replace('/', ' ')}.")
    else:
        E.vacias.append("EVAL!K93")


def s_indicadores(c, D, E):
    D.h("Indicadores de rentabilidad social")
    a1 = getattr(c, "RESULTADOS", {})
    ks = [("inversion", "Monto de inversión a precio de mercado (S/)"), ("social", "Monto de inversión a precio social (S/)"), ("van", "VAN social del agua potable (S/)"), ("tir", "TIR social del agua potable"),
          ("ice", "Índice costo efectividad del saneamiento (S/ por habitante)")]
    v = lambda d, k: "" if d.get(k) is None else pct(d[k]) if k == "tir" else d[k]  # noqa: E731
    alts = [a1] + ([c.ALT2] if len(c.ALTERNATIVAS) > 1 else [])
    D.t("", ["Indicador", *[f"Alternativa {i + 1}" for i in range(len(alts))]], [[t, *(v(a, k) for a in alts)] for k, t in ks if any(a.get(k) is not None for a in alts)])
    if len(alts) > 1:
        E.pon("EVAL", {f"J{f}": c.ALT2.get(k) for (k, _), f in zip(ks, (76, 78, 80, 82, 84))})
        for (k, _), f in zip(ks, (76, 78, 80, 82, 84)):
            if a1.get(k) not in (None, c.ALT2.get(k)):
                E.prohibidos[f"EVAL!J{f}"] = [a1[k]]
    for k, cel in (("van", "R36"), ("ice", "L70"), ("tir", "R37")):
        if a1.get(k) is not None:
            E.final[f"EVAL!{cel}"] = a1[k]
            if k != "tir":
                E.controles[k] = a1[k]


def s_sostenibilidad(c, D, E):
    D.h("Sostenibilidad y riesgos")
    D.p(f"Factor de incumplimiento en el pago de la cuota familiar: {pct(c.MOROSIDAD)}. Usuarios exonerados del pago: {c.EXONERADOS}.")
    E.pon("SOST", {"F11": c.MOROSIDAD, "F12": c.EXONERADOS})
    if c.SUBSIDIO:
        D.p(f"La cuota supera la capacidad de pago: {c.SUBSIDIO[0]} asume el subsidio, según {c.SUBSIDIO[1]}.")
        E.pon("SOST", {"G39": inicio(c.SUBSIDIO[0], 2), "J39": inicio(c.SUBSIDIO[1], 3)})
    else:
        E.vacias += ["SOST!G39", "SOST!J39"]
    D.t("Gestión de riesgos", ["Tipo de riesgo", "Descripción", "Probabilidad", "Impacto", "Medidas de mitigación"], [list(x) for x in c.RIESGOS])
    E.tabla("SOST", 61, 64, "C F I K M", [(inicio(x[0], 1), inicio(x[1]), x[2], x[3], inicio(x[4])) for x in c.RIESGOS])
    D.t("Impactos ambientales durante la ejecución", ["Impacto"], [[x] for x in c.AMB_EJEC[0]])
    D.p(f"Medidas de mitigación durante la ejecución: {c.AMB_EJEC[1]}.")
    for k, x in enumerate(c.AMB_EJEC[0]):
        E.pon("SOST", {f"E{69 + k}": inicio(x)})
    E.pon("SOST", {"I69": inicio(c.AMB_EJEC[1])})
    D.t("Impactos ambientales durante el funcionamiento", ["Impacto", "Medida de mitigación", "Costo (S/)"], [list(x) for x in c.AMB_FUNC])
    E.tabla("SOST", 73, 75, "E I N", [(inicio(x[0]), inicio(x[1]), x[2]) for x in c.AMB_FUNC])


MODAL = ["Administración directa", "Administración indirecta por contrata", "Asociación público privada", "Administración indirecta por núcleo ejecutor", "Obras por impuestos"]


def s_acta(c, D, E):
    for t in c.ACTA:
        D.p(t)
    E.pon("SOST", {f"H{51 + c.MODALIDAD}": "X", f"O{51 + c.FINANCIA}": "X", "C45": inicio(c.OPERADOR, 4)})
    E.vacio("SOST", "H", [51 + k for k in range(5) if k != c.MODALIDAD])
    E.vacio("SOST", "O", [51 + k for k in range(5) if k != c.FINANCIA])


def s_marco(c, D, E):
    D.h("Marco lógico y conclusiones")
    nom = {9: "Fin", 10: "Propósito", 11: "Componente: agua potable", 12: "Componente: saneamiento básico", 13: "Componente: alcantarillado", 14: "Componente: tratamiento", 15: "Componente: gestión"}
    D.t("Indicadores", ["Nivel", "Indicador"], [[nom[f], t] for f, t in c.INDICADORES.items()])
    D.t("Acciones", ["Acción", "Indicador (meta y costo)"], [list(x) for x in c.ACCIONES])
    D.p(f"Conclusión y recomendación: {c.CONCLUSION}")
    for f in range(9, 16):
        E.pon("MML", {f"J{f}": inicio(c.INDICADORES.get(f), 4)})
        if f not in c.INDICADORES:
            E.vacias.append(f"MML!J{f}")
    E.tabla("MML", 16, 31, "D J", [(inicio(a, 4), inicio(b, 3)) for a, b in c.ACCIONES])
    E.pon("MML", {"C35": "*"})


# ================================================================== armar un caso
def armar(c, carpeta):
    E = Esperado()
    carpeta.mkdir(exist_ok=True)
    for v in carpeta.iterdir():
        if v.name[:2].isdigit():
            v.unlink()
    for nombre, titulo, secciones in c.DOCUMENTOS:
        D = Bloques(nombre, titulo, "scan" in nombre.lower())
        for s in secciones:
            s(c, D, E) if callable(s) else D.p(s)
        D.guarda(carpeta)
    for cid, dichos in c.CONFLICTOS.items():
        E.conflictos[cid] = dichos
    for cid, malos in getattr(c, "PROHIBIDOS", {}).items():
        E.prohibidos[cid] = malos
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(c), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {c.TITULO}\nPlantilla: fte-saneamiento-rural. Lo genera generar_casos.py con los datos de {Path(c.__file__).name}.\n\n{c.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-saneamiento-rural/{carpeta.name}\n", encoding="utf-8")
    return E
