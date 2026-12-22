"""Comprueba SIN IA el caso «Carretera departamental Cacatachi – Rumisapa – Lamas» (caso-lamas/).

  1. Ids: cada id de celdas, conflictos, vacias y prohibidos de esperado.json es un campo de la plantilla (campos.json y
     anexos.json), cada control existe en plantilla.json y los valores respetan las listas de opciones de su celda.
  2. Documentos: abre los 8 archivos (el escaneado y la foto no tienen texto: se revisan a ojo) y busca en su texto
     cada número de «celdas» y los datos clave; comprueba que los totales del presupuesto cuadran.
  3. Fórmulas (--recalcular): llena una copia de base.xlsx con lo esperado, la recalcula con LibreOffice/Collabora en
     modo consola (no toca el servicio) y compara las celdas de «final» y los controles. Imprime el VAN, el B/C y la TIR
     para copiarlos en EVAL de generar_caso_lamas.py.

Uso:  python pruebas/fte-mtc-carreteras/verificar_caso_lamas.py [--recalcular] [--soffice /ruta/soffice]
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
PLANTILLA = RAIZ / "conocimiento" / "plantillas" / "fte-mtc-carreteras"
CASO = AQUI / "caso-lamas"
sys.path.insert(0, str(AQUI))
import generar_caso_lamas as g  # noqa: E402

esperado = json.loads((CASO / "esperado.json").read_text(encoding="utf-8"))
HOJA = {k: v for k, v in esperado["hojas"].items()}
fallos = []


def falla(m):
    fallos.append(m)
    print("  FALLA:", m)


def norm(s):
    import unicodedata
    s = unicodedata.normalize("NFD", str(s))
    return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip().lower()


def opciones(v):
    return v if isinstance(v, list) else [v]


# ------------------------------------------------------------------ 1. ids y listas
def revisar_ids():
    campos = {c["id"]: c for c in json.loads((PLANTILLA / "campos.json").read_text(encoding="utf-8"))}
    for h in json.loads((PLANTILLA / "anexos.json").read_text(encoding="utf-8"))["hojas"]:
        campos.update({c["id"]: c for c in h["campos"]})
    controles = {c["id"] for c in json.loads((PLANTILLA / "plantilla.json").read_text(encoding="utf-8"))["llenado"]["controles"]}
    n = 0
    for clave in ("celdas", "conflictos", "prohibidos"):
        for cid in esperado[clave]:
            n += 1
            if cid not in campos:
                falla(f"{clave}: {cid} no es un campo de la plantilla")
    for cid in esperado["vacias"]:
        n += 1
        if cid not in campos:
            falla(f"vacias: {cid} no es un campo de la plantilla")
    for cid in esperado["controles"]:
        if cid not in controles:
            falla(f"controles: {cid} no existe en plantilla.json")
    repetidos = (set(esperado["celdas"]) & set(esperado["vacias"])) | (set(esperado["celdas"]) & set(esperado["conflictos"]))
    if repetidos:
        falla(f"ids en dos listas: {sorted(repetidos)}")
    # listas de opciones: algún valor exacto de la celda debe estar en la lista
    m = 0
    for clave in ("celdas", "conflictos"):
        for cid, v in esperado[clave].items():
            val = (campos.get(cid) or {}).get("validacion") or {}
            if val.get("tipo") != "lista":
                continue
            m += 1
            lista = {norm(x) for x in val["valores"]}
            exactos = [x for x in opciones(v) if not isinstance(x, dict)]
            malos = [x for x in exactos if norm(x) not in lista and norm(str(x).rstrip("0").rstrip(".")) not in lista]
            if not exactos or (clave == "conflictos" and malos) or (clave == "celdas" and len(malos) == len(exactos)):
                falla(f"{cid}: {v!r} no está en la lista {val['valores']}")
    print(f"1. ids: {n} ids revisados contra {len(campos)} campos; {m} celdas con lista de opciones; {len(esperado['controles'])} controles")


# ------------------------------------------------------------------ 2. documentos
def texto_pdf(ruta):
    """Texto y número de páginas de un PDF, con pdftotext (poppler)."""
    if not shutil.which("pdftotext"):
        raise ImportError("pdftotext (poppler-utils)")
    txt = subprocess.run(["pdftotext", "-layout", str(ruta), "-"], check=True, capture_output=True).stdout.decode("utf-8")
    return txt, txt.count("\f")


def texto_documentos():
    import openpyxl
    from docx import Document
    from pptx import Presentation
    t = {}
    d = Document(CASO / "01_Informe_de_Formulacion_Carretera_Cacatachi_Lamas.docx")
    t["01"] = "\n".join([p.text for p in d.paragraphs] + [c.text for tb in d.tables for r in tb.rows for c in r.cells])
    with open(CASO / "02_Conteo_vehicular_7_dias_Estacion_E1.csv", encoding="utf-8-sig") as f:
        t["02"] = "\n".join(" | ".join(r) for r in csv.reader(f))
    wb = openpyxl.load_workbook(CASO / "03_Presupuesto_por_tramos_y_mantenimiento.xlsx")
    t["03"] = "\n".join(" | ".join(str(v) for v in r if v is not None) for ws in wb for r in ws.iter_rows(values_only=True))
    t["04"] = texto_pdf(CASO / "04_Estudio_de_Trafico_y_Diseno_Vial.pdf")[0]
    prs = Presentation(CASO / "05_Taller_Involucrados_Riesgos_Ambiente.pptx")
    partes = []
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame:
                partes.append(sh.text_frame.text)
            if sh.has_table:
                partes += [c.text for r in sh.table.rows for c in r.cells]
    t["05"] = "\n".join(partes)
    t["08"] = (CASO / "08_Fe_de_erratas.txt").read_text(encoding="utf-8")
    t["07"], paginas = texto_pdf(CASO / "07_Resolucion_y_Carta_de_Compromiso_ESCANEADO.pdf")
    return t, paginas


def formas(v):
    """Formas en que un número aparece escrito en los documentos."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return [str(v)]
    out = {str(v), g.miles(v), g.miles(v, 2), f"{v:.2f}", f"{v:.4f}", f"{v:,.2f}".replace(",", " ").replace(".00", "")}
    if isinstance(v, float) and v == int(v):
        out |= {str(int(v)), g.miles(int(v))}
    if 0 < v <= 1:
        out |= {f"{round(v * 100)} %", f"{v:.0%}".replace("%", " %")}
    return sorted(out)


# Opciones de lista que el documento dice con otras palabras.
ALIAS = {"Beneficio/Costo": ["beneficio-costo"], "BIMENSUAL": ["bimestre"]}


def revisar_documentos():
    try:
        t, paginas = texto_documentos()
    except ImportError as e:
        print(f"2. documentos: falta {e}")
        fallos.append(str(e))
        return
    todo = norm("\n".join(v for k, v in t.items() if k != "07"))
    if norm(t["07"]).replace(" ", ""):
        falla("07: el PDF escaneado tiene texto extraíble (debe ser solo imagen)")
    # Lo que solo está en la foto (06) o en el escaneado (07) no se puede buscar en el texto: se revisa a ojo.
    solo_imagen = re.compile(r"^(G226|G238|[F-L]24[356]|G3(2[7-9]|3[0-8])|B29[037]|[BDF]297)$")
    n = sin = 0
    for clave in ("celdas", "conflictos"):
        for cid, v in esperado[clave].items():
            if solo_imagen.match(cid):
                sin += 1
                continue
            for o in (opciones(v) if clave == "conflictos" else opciones(v)[:1]):
                n += 1
                if o == "X":
                    continue
                bus = [o["~"]] if isinstance(o, dict) else formas(o) + ALIAS.get(str(o), [])
                if not any(norm(b) in todo for b in bus):
                    falla(f"{cid}: {o!r} no aparece en el texto de ningún documento")
    # los datos erróneos de la fe de erratas están en el archivo que corrigen, y el corregido en la fe de erratas
    if f"| {g.CONTEO_SABADO_COMBI_DICE} |" not in t["02"] or str(g.CONTEO["C.Rural (Combi)"][5]) not in t["08"]:
        falla("fe de erratas 1 (conteo del sábado de combis) mal puesta")
    if f"| {g.PUENTE_M_DICE} |" not in t["03"] or f"{g.PUENTE['m']} m" not in t["08"]:
        falla("fe de erratas 2 (longitud del puente) mal puesta")
    for dato, doc in ((g.miles(g.COV_SIN_INFORME), "01"), (g.miles(g.COV_SIN_ESTUDIO), "04"), (g.BERMA_CON_ESTUDIO, "04"), (g.BERMA_CON_PPT + " m", "05")):
        if norm(dato) not in norm(t[doc]):
            falla(f"conflicto: {dato} no está en el documento {doc}")
    if norm(g.miles(g.COV_SIN_ESTUDIO)) in norm(t["01"]) or norm(g.miles(g.COV_SIN_INFORME)) in norm(t["04"]):
        falla("conflicto de COV: un documento trae los dos valores")
    from docx import Document
    fila_opmi = [[c.text for c in r.cells] for tb in Document(CASO / "01_Informe_de_Formulacion_Carretera_Cacatachi_Lamas.docx").tables
                 for r in tb.rows if r.cells[0].text == "OPMI"]
    if len(fila_opmi) != 1 or fila_opmi[0][-1] != "(cargo por designar)":
        falla(f"Responsable de la OPMI: la fila del documento 01 trae {fila_opmi}")
    if "por definir" not in norm(t["05"]):
        falla("05: el costo del impacto sin dato debe decir «por definir»")
    # sumas del presupuesto y del tráfico tal como quedaron escritas en los archivos
    import openpyxl
    wb = openpyxl.load_workbook(CASO / "03_Presupuesto_por_tramos_y_mantenimiento.xlsx")
    directo = 0
    for tr in (1, 2):
        filas = [r for r in wb[f"Tramo {tr}"].iter_rows(min_row=5, values_only=True) if isinstance(r[6], (int, float))]
        suma, total = round(sum(r[6] for r in filas[:-1]), 2), filas[-1][6]
        directo += total
        if suma != total:
            falla(f"03 tramo {tr}: las filas suman {suma} y el total dice {total}")
        for r in filas[:-1]:
            producto = round(r[2] * r[4] * r[5], 2)
            if producto != r[6] and not (r[0].startswith("Puente") and r[4] == g.PUENTE_M_DICE):
                falla(f"03 tramo {tr}, {r[0]}: {r[2]} × {r[4]} × {r[5]} = {producto}, no {r[6]}")
    res = {r[0]: r[1] for r in wb["Resumen"].iter_rows(min_row=5, values_only=True)}
    a, b, c_ = res["Subtotal costo directo (A)"], res["Subtotal costos indirectos (B)"], res["Subtotal otros costos (C)"]
    if round(directo, 2) != a or round(res["Gastos generales"] + res["Utilidad"] + res["IGV (18 %)"], 2) != b \
            or round((a + res["Gastos generales"] + res["Utilidad"]) * 0.18, 2) != res["IGV (18 %)"] \
            or round(a + b + c_, 2) != res["COSTO TOTAL DE INVERSIÓN (A + B + C)"] or res["COSTO TOTAL DE INVERSIÓN (A + B + C)"] != esperado["controles"]["inversion-alt1"]:
        falla("03 resumen: los subtotales no cuadran con el total o con el control inversion-alt1")
    if norm(g.miles(g.ALT["total"], 2)) not in norm(t["01"]):
        falla("01: el costo total no coincide con el del presupuesto 03")
    for dato in (g.miles(g.IMD_TOTAL), g.miles(g.IMDA_CP0)):
        if norm(dato) not in norm(t["04"]):
            falla(f"04: no trae {dato}")
    with open(CASO / "02_Conteo_vehicular_7_dias_Estacion_E1.csv", encoding="utf-8-sig") as f:
        filas = [r for r in csv.reader(f) if not r[0].startswith("#")][1:]
    for k in range(1, 9):
        if sum(int(r[k]) for r in filas[:-1]) != int(filas[-1][k]):
            falla(f"02: la columna {k} no suma el total")
    print(f"2. documentos: {n} valores buscados en el texto de 01-05 y 08; {sin} celdas que solo están en la foto 06 o en el "
          f"escaneado 07 ({paginas} páginas sin texto) no se buscan; sumas de 02 y 03 revisadas")


# ------------------------------------------------------------------ 3. fórmulas
SOFFICE = ["soffice", "libreoffice", str(RAIZ.parent / "collabora-rise/root/opt/collaboraoffice/program/soffice")]


def recalcular(soffice):
    import openpyxl
    tmp = Path(tempfile.mkdtemp(prefix="caso-lamas-"))
    try:
        wb = openpyxl.load_workbook(PLANTILLA / "base.xlsx")
        elegidos = dict(esperado["celdas"])
        elegidos.update({k: v[0] for k, v in esperado["conflictos"].items()})  # la primera opción de cada conflicto
        escritas = 0
        for cid, v in elegidos.items():
            cod, celda = cid.split("!") if "!" in cid else ("(principal)", cid)
            exactos = [x for x in opciones(v) if not isinstance(x, dict)]
            if not exactos:
                continue  # textos libres: no mueven ninguna fórmula
            valor = exactos[0]
            if isinstance(valor, str) and re.fullmatch(r"-?\d+(\.\d+)?", valor) and cod in ("B", "D1", "E1"):
                valor = float(valor)
            wb[HOJA[cod]][celda] = valor
            escritas += 1
        wb.save(tmp / "ficha.xlsx")
        subprocess.run([soffice, f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--norestore", "--convert-to",
                        "xlsx:Calc MS Excel 2007 XML", "--outdir", str(tmp / "rc"), str(tmp / "ficha.xlsx")],
                       check=True, capture_output=True, timeout=300)
        rc = openpyxl.load_workbook(tmp / "rc" / "ficha.xlsx", data_only=True)

        def lee(cid):
            cod, celda = cid.split("!") if "!" in cid else ("(principal)", cid)
            return rc[HOJA[cod]][celda].value

        mal = 0
        for cid, v in esperado["final"].items():
            real = lee(cid)
            ok = any(isinstance(real, (int, float)) and isinstance(o, (int, float)) and abs(real - o) <= max(0.01, abs(o) * 1e-9) or str(real).strip() == str(o)
                     for o in opciones(v))
            if not ok:
                mal += 1
                falla(f"final {cid}: esperado {v!r}, la ficha recalculada da {real!r}")
        plantilla = json.loads((PLANTILLA / "plantilla.json").read_text(encoding="utf-8"))
        for k in plantilla["llenado"]["controles"]:
            if k["id"] in esperado["controles"]:
                real = rc[k["hoja"]][k["celda"]].value
                if not isinstance(real, (int, float)) or abs(real - esperado["controles"][k["id"]]) > 0.01:
                    mal += 1
                    falla(f"control {k['id']}: esperado {esperado['controles'][k['id']]}, la ficha da {real!r}")
        f = rc["Ficha Estandar"]
        print(f"3. fórmulas: {escritas} celdas escritas en la ficha en blanco; {len(esperado['final'])} finales y "
              f"{len(esperado['controles'])} controles comparados, {mal} distintos")
        print(f"   VAN {f['F277'].value!r}  B/C {f['F278'].value!r}  TIR {f['F279'].value!r}")
        print(f"   EVAL = {{\"van\": {f['F277'].value!r}, \"bc\": {f['F278'].value!r}, \"tir\": {f['F279'].value!r}}}")
        print(f"   15.1 J215 {f['J215'].value!r}; 15.2 total por periodo {[round(f[c + '236'].value or 0, 2) for c in 'FGHIJKLM']}; "
              f"E230:E235 {[round(f['E' + str(r)].value or 0, 2) for r in range(230, 236)]}")
        print(f"   revisión: XFD243 {f['XFD243'].value!r} XFD244 {f['XFD244'].value!r} XFD245 {f['XFD245'].value!r} XFD246 {f['XFD246'].value!r} "
              f"XFD236 {f['XFD236'].value!r} XFD272 {f['XFD272'].value!r} XFD283 {f['XFD283'].value!r} F283 {f['F283'].value!r} F284 {f['F284'].value!r}")
        print(f"   A2: tasas {rc['A2.Demanda']['E131'].value!r} {rc['A2.Demanda']['E132'].value!r}; IMD {rc['A2.Demanda']['C119'].value!r}; "
              f"IMDA CP0 {rc['A2.Demanda']['C230'].value!r}; año 20 {rc['A2.Demanda']['W230'].value!r}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    revisar_ids()
    revisar_documentos()
    if "--recalcular" in sys.argv:
        dado = sys.argv[sys.argv.index("--soffice") + 1] if "--soffice" in sys.argv else None
        soffice = next((s for s in ([dado] if dado else SOFFICE) if shutil.which(s) or os.path.exists(s)), None)
        if soffice:
            recalcular(soffice)
        else:
            print("3. fórmulas: no hay soffice (LibreOffice/Collabora); pasa --soffice /ruta/soffice")
            fallos.append("sin soffice")
    print("RESULTADO:", "todo bien" if not fallos else f"{len(fallos)} fallas")
    sys.exit(1 if fallos else 0)
