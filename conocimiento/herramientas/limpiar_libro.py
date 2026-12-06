"""Limpia un formato oficial (.xlsx/.xlsm) para usarlo como ficha en blanco de una plantilla.

Edita el XML dentro del zip (no usa openpyxl para guardar: openpyxl pierde validaciones x14, formatos
condicionales extendidos y, en .xlsm, puede dañar las macros). Hace:

  1. Quita los vínculos a libros externos (Collabora abre un aviso modal "no se pudo cargar el archivo
     externo" que bloquea la escritura de celdas a mitad del llenado):
       - fórmulas con [n]Hoja!: si el libro tiene una hoja con ese nombre, se reapuntan a ella
         (--reapuntar); si no, la celda queda con su último valor calculado;
       - <externalReferences>, sus relaciones, Content_Types y la carpeta xl/externalLinks/.
  2. Quita los nombres definidos que apuntan a libros externos o están rotos (#REF!).
  3. Borra calcChain.xml (Excel/Collabora lo rehacen; tenía entradas de las celdas cambiadas).
  4. Vacía las celdas de ejemplo indicadas con --vaciar Hoja!A1,B2:C9 (datos de un caso que traía el
     formato, para que la ficha nueva salga en blanco).

Uso:
  python limpiar_libro.py ENTRADA SALIDA [--reapuntar] [--vaciar "Hoja!A1:B2" ...]
"""
import argparse
import re
import sys
import zipfile
from xml.sax.saxutils import escape

from openpyxl.utils import range_boundaries, get_column_letter


def leer(z):
    return {n: z.read(n) for n in z.namelist()}


def hojas_del_libro(files):
    wb = files['xl/workbook.xml'].decode('utf-8')
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    destino = dict(re.findall(r'<Relationship [^>]*Id="([^"]+)"[^>]*Target="([^"]+)"', rels))
    destino.update({i: t for t, i in re.findall(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="([^"]+)"', rels)})
    out = {}
    for nombre, rid in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb):
        t = destino[rid].lstrip('/')
        out[desescapar(nombre)] = t if t.startswith('xl/') else 'xl/' + t
    return out


def desescapar(s):
    return s.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'")


def celdas_de(rangos):
    for rg in rangos:
        c1, r1, c2, r2 = range_boundaries(rg)
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                yield f'{get_column_letter(c)}{r}'


CELDA = re.compile(r'<c r="([A-Z]+\d+)"([^>]*?)(/>|>(.*?)</c>)', re.S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entrada')
    ap.add_argument('salida')
    ap.add_argument('--reapuntar', action='store_true', help='[n]Hoja! -> Hoja! si la hoja existe en el libro')
    ap.add_argument('--vaciar', nargs='*', default=[], help='Hoja!A1:B2 (se puede repetir)')
    a = ap.parse_args()

    with zipfile.ZipFile(a.entrada) as z:
        files = leer(z)
        infos = {i.filename: i for i in z.infolist()}
    hojas = hojas_del_libro(files)
    internas = set(hojas)

    # Celdas a vaciar, por archivo de hoja.
    vaciar = {}
    for spec in a.vaciar:
        hoja, rango = spec.rsplit('!', 1)
        hoja = hoja.strip("'")
        vaciar.setdefault(hojas[hoja], set()).update(celdas_de(rango.split(',')))

    ext_re = re.compile(r"(?:'\[(\d+)\]([^']+)'|\[(\d+)\]([A-Za-z_][\w\. ]*?))!")
    fijadas = reapuntadas = vaciadas = 0
    for nombre_hoja, ruta in hojas.items():
        s = files[ruta].decode('utf-8')
        objetivo = vaciar.get(ruta, set())

        def cambiar(m):
            nonlocal fijadas, reapuntadas, vaciadas
            ref, attrs, cola, cuerpo = m.group(1), m.group(2), m.group(3), m.group(4) or ''
            if ref in objetivo:
                vaciadas += 1
                attrs = re.sub(r'\s+t="[^"]*"', '', attrs)
                return f'<c r="{ref}"{attrs}/>'
            if cola == '/>' or '<f' not in cuerpo or not ext_re.search(cuerpo):
                return m.group(0)
            fm = re.search(r'<f([^>]*)>(.*?)</f>', cuerpo, re.S)
            formula = fm.group(2) if fm else ''
            hojas_ref = {desescapar(x[1] or x[3]) for x in ext_re.findall(formula)}
            if a.reapuntar and hojas_ref <= internas:
                def interna(x):
                    h = desescapar(x.group(2) or x.group(4))
                    return (f"'{h}'" if re.search(r'[^\w]', h) else h) + '!'
                nueva = ext_re.sub(interna, desescapar(formula))
                reapuntadas += 1
                return m.group(0).replace(fm.group(0), f'<f{fm.group(1)}>{escape(nueva)}</f>')
            # Sin la hoja en el libro: queda el último valor calculado.
            fijadas += 1
            v = re.search(r'<v>(.*?)</v>', cuerpo, re.S)
            tipo = re.search(r'\st="([^"]*)"', attrs)
            attrs_sin_t = re.sub(r'\s+t="[^"]*"', '', attrs)
            if not v or v.group(1) == '':
                return f'<c r="{ref}"{attrs_sin_t}/>'
            if tipo and tipo.group(1) == 'str':
                return f'<c r="{ref}"{attrs_sin_t} t="inlineStr"><is><t>{v.group(1)}</t></is></c>'
            t = f' t="{tipo.group(1)}"' if tipo and tipo.group(1) in ('b', 'e', 'n') else ''
            return f'<c r="{ref}"{attrs_sin_t}{t}><v>{v.group(1)}</v></c>'

        nuevo = CELDA.sub(cambiar, s)
        if nuevo != s:
            files[ruta] = nuevo.encode('utf-8')

    # Libro: nombres externos o rotos y referencias externas.
    wb = files['xl/workbook.xml'].decode('utf-8')
    antes = len(re.findall(r'<definedName\b', wb))
    wb = re.sub(r'<definedName\b[^>]*>[^<]*(?:\[\d+\]|#REF!)[^<]*</definedName>', '', wb)
    wb = re.sub(r'<definedNames>\s*</definedNames>', '', wb)
    wb = re.sub(r'<externalReferences>.*?</externalReferences>', '', wb, flags=re.S)
    despues = len(re.findall(r'<definedName\b', wb))
    files['xl/workbook.xml'] = wb.encode('utf-8')

    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    rels = re.sub(r'<Relationship [^>]*(?:externalLink|calcChain)[^>]*/>', '', rels)
    files['xl/_rels/workbook.xml.rels'] = rels.encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override [^>]*(?:externalLink|calcChain)[^>]*/>', '', ct)
    files['[Content_Types].xml'] = ct.encode('utf-8')
    quitados = [n for n in files if n.startswith('xl/externalLinks/') or n == 'xl/calcChain.xml']
    for n in quitados:
        del files[n]

    with zipfile.ZipFile(a.salida, 'w', zipfile.ZIP_DEFLATED) as out:
        for n, data in files.items():
            info = infos.get(n)
            zi = zipfile.ZipInfo(n, date_time=info.date_time if info else (2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(zi, data)

    print(f'nombres {antes} -> {despues}; fórmulas externas reapuntadas {reapuntadas}, fijadas {fijadas}; '
          f'celdas vaciadas {vaciadas}; archivos quitados {len(quitados)}')


if __name__ == '__main__':
    sys.exit(main())
