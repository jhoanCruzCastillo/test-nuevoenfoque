"""Llena la ficha en blanco de un CSMC con datos, la calcula en Collabora y devuelve los valores de las celdas.

Se usa para comprobar las fórmulas corregidas contra el ejemplo oficial (probar_formulas.py) y para saber qué deben dar las
celdas calculadas de cada caso de prueba (verificar_casos.py).
"""
import importlib.util
import io
import re
import time
import urllib.request
import uuid
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PLANTILLA = RAIZ / "conocimiento" / "plantillas" / "fte-salud-mental"
_sp = importlib.util.spec_from_file_location("preparar_csmc", PLANTILLA / "preparar_base.py")
pb = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(pb)
H = pb.H  # lectura y escritura de las hojas (las de cuidado diurno)


def llenar(datos, base=PLANTILLA / "base.xlsx", estricto=True, antes=None):
    """datos: {hoja: {celda: valor}}. Devuelve los bytes del libro lleno."""
    with zipfile.ZipFile(base) as z:
        files = {n: z.read(n) for n in z.namelist()}
    hojas = H.hojas_del_libro(files)
    if antes:
        antes(files, hojas)
    estilos = H.Estilos(files["xl/styles.xml"].decode("utf-8"))
    for hoja, celdas in datos.items():
        h = H.Hoja(files[hojas[hoja]].decode("utf-8"))
        for ref, v in celdas.items():
            c = h.celda(ref, crear=not estricto)
            assert c is not None and (not estricto or (not estilos.bloqueado(H.estilo_de(c[0])) and "<f" not in (c[1] or ""))), ("no es de ingreso", hoja, ref)
            a = H.sin_tipo(c[0])
            v = True if v == "VERDADERO" else v  # casilla marcada
            if isinstance(v, bool):
                c[0], c[1] = a + ' t="b"', f"<v>{int(v)}</v>"
            elif isinstance(v, (int, float)):
                c[0], c[1] = a, f"<v>{v!r}</v>"
            elif v is None or v == "":
                c[0], c[1] = a, None
            else:
                c[0], c[1] = a + ' t="inlineStr"', f'<is><t xml:space="preserve">{H.escapar(str(v))}</t></is>'
        files[hojas[hoja]] = h.xml().encode("utf-8")
    for ruta in hojas.values():  # sin valores en caché: Collabora solo calcula las fórmulas que no lo traen
        files[ruta] = re.sub(r"(</f>|<f\b[^>]*/>)<v>[^<]*</v>", r"\1", files[ruta].decode("utf-8")).encode("utf-8")
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for n, d in files.items():
            z.writestr(n, d)
    return out.getvalue()


def convertir(libro, formato="xlsx", url="http://localhost:9980"):
    b = uuid.uuid4().hex
    cuerpo = (f'--{b}\r\nContent-Disposition: form-data; name="data"; filename="f.xlsx"\r\n'
              "Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n").encode() + libro + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(f"{url}/cool/convert-to/{formato}", data=cuerpo, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    for intento in (1, 2):  # Collabora corta una conversión si la máquina está muy ocupada
        try:
            with urllib.request.urlopen(req, timeout=110) as r:
                return r.read()
        except OSError:
            if intento == 2:
                raise
            time.sleep(3)


def leer(libro):
    """{hoja: {celda: valor}} con números como float y errores como texto «#…»."""
    with zipfile.ZipFile(io.BytesIO(libro)) as z:
        files = {n: z.read(n) for n in z.namelist() if n.startswith("xl/")}
    textos = [H.desescapar("".join(re.findall(r"<t\b[^>]*>(.*?)</t>", si or "", re.S)))
              for si in re.findall(r"<si>(.*?)</si>|<si/>", files.get("xl/sharedStrings.xml", b"").decode("utf-8"), re.S)]
    out = {}
    for hoja, ruta in H.hojas_del_libro(files).items():
        d = out[hoja] = {}
        for m in H.CELDA.finditer(files[ruta].decode("utf-8")):
            v = re.search(r"<v\b[^>]*>(.*?)</v>", m.group(3) or "", re.S)
            if not v:
                if "<is>" in (m.group(3) or ""):  # texto escrito dentro de la celda
                    d[re.search(r'\br="([A-Z]+\d+)"', m.group(1)).group(1)] = H.desescapar("".join(re.findall(r"<t\b[^>]*>(.*?)</t>", m.group(3), re.S)))
                continue
            t = (re.search(r'\bt="([^"]*)"', m.group(1)) or [0, "n"])[1]
            ref = re.search(r'\br="([A-Z]+\d+)"', m.group(1)).group(1)
            d[ref] = textos[int(v.group(1))] if t == "s" else float(v.group(1)) if t == "n" else H.desescapar(v.group(1))
    return out


def calcular(datos, **k):
    return leer(convertir(llenar(datos, **k)))
