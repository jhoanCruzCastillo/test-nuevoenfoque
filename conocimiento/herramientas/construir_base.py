"""Construye la base de conocimiento de la Ficha Técnica Estándar EBR (MINEDU).

Uso (desde la raíz del proyecto):
    python -I conocimiento/herramientas/construir_base.py

Genera, a partir de las fuentes en conocimiento/:
  ficha-ebr/instructivo/<id>.md   texto literal de cada numeral del instructivo
  ficha-ebr/secciones.json        numerales de la ficha: título, filas que ocupan en la hoja FICHA
  ficha-ebr/campos.json           cada campo a llenar: celda(s), etiqueta, sección, valores permitidos
"""
import json
import re
import sys
import warnings
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries

warnings.filterwarnings('ignore')

BASE = Path(__file__).resolve().parent.parent
XLSX = BASE / 'fuentes/minedu/1_FORMATO_FTE_EBR_MINEDU_2.xlsx'
INSTRUCTIVO = BASE / 'texto/2_INSTRUCTIVO_FTE_EBR_MINEDU_1.txt'
SALIDA = BASE / 'ficha-ebr'

ID_RE = re.compile(r'^\s{0,16}(\d{1,2}(?:\.\d{1,2}){0,2})\.?\s+(\S.*?)\s*$')


# ------------------------------------------------------------------ instructivo

def leer_indice(lineas):
    """Numerales del índice (páginas 2-6): '1.1. Enunciado ... ____ 7'."""
    ids = []
    for ln in lineas[:260]:
        if '___' not in ln and not re.search(r'\s\d{1,2}\s*$', ln):
            continue
        m = re.match(r'^\s{0,16}(\d{1,2}(?:\.\d{1,2}){0,2})\.?\s+(.+?)\s*_{2,}', ln)
        if m and m.group(1) not in [i for i, _ in ids]:
            ids.append((m.group(1), m.group(2).strip()))
    return ids


def limpiar(bloque):
    """Texto de pdftotext -layout a Markdown legible: une líneas de un mismo párrafo,
    conserva viñetas y quita pies de página ('Página 12 de 50', números sueltos)."""
    out, parrafo = [], []

    def cerrar():
        if parrafo:
            out.append(' '.join(parrafo))
            parrafo.clear()

    for ln in bloque:
        t = re.sub(r'\s{2,}', '  ', ln.strip())
        if not t:
            cerrar()
            continue
        if re.fullmatch(r'(P[áa]gina\s*)?\d{1,3}(\s*(de|\|)\s*\d{1,3})?', t, re.I):
            continue
        # Encabezado repetido en cada página del instructivo.
        if t.startswith('INSTRUCTIVO DE LA FICHA TÉCNICA ESTÁNDAR') or t.startswith('SERVICIOS DE EDUCACIÓN INICIAL, PRIMARIA, SECUNDARIA DEL SECTOR'):
            continue
        if re.match(r'^([•▪●■◦\-–]|[a-z]\)|\d{1,2}\))\s', t):
            cerrar()
            t = re.sub(r'^[•▪●■◦–]\s*', '- ', t)
            parrafo.append(t)
            continue
        if '  ' in t:  # fila de tabla o texto en columnas: se deja en su propia línea
            cerrar()
            out.append(t.replace('  ', ' · '))
            continue
        parrafo.append(t)
    cerrar()
    return '\n\n'.join(out).strip()


def partir_instructivo():
    lineas = INSTRUCTIVO.read_text(encoding='utf-8').splitlines()
    indice = leer_indice(lineas)
    inicio = next(i for i, ln in enumerate(lineas) if i > 300 and re.match(r'^\s*1\.\s+NOMBRE DEL PROYECTO', ln))
    # Ubicar cada numeral en el cuerpo, en orden, después del anterior.
    pos, desde = [], inicio
    for nid, titulo in indice:
        pref = re.compile(r'^\s{0,16}' + re.escape(nid) + r'\.?\s+' + re.escape(titulo.split()[0][:6]), re.I)
        for i in range(desde, len(lineas)):
            if pref.match(lineas[i]):
                pos.append((nid, titulo, i))
                desde = i + 1
                break
    # El cuerpo termina donde empiezan los anexos.
    fin = next((i for i in range(desde, len(lineas)) if re.match(r'^\s*ANEXO\s*(N[°º]\s*)?0?1\b', lineas[i], re.I)), len(lineas))
    secciones = {}
    for k, (nid, titulo, i) in enumerate(pos):
        j = pos[k + 1][2] if k + 1 < len(pos) else fin
        desde_linea = i + 1
        # Título largo partido en dos líneas: la segunda es corta y empieza en minúscula.
        sig = lineas[desde_linea].strip() if desde_linea < j else ''
        if sig and len(sig) < 60 and sig[0].islower():
            desde_linea += 1
        secciones[nid] = {'titulo': titulo, 'texto': limpiar(lineas[desde_linea:j])}
    anexos = limpiar(lineas[fin:])
    return indice, secciones, anexos


# ------------------------------------------------------------------ hoja FICHA

def es_formula(v):
    return isinstance(v, str) and v.startswith('=')


def texto(v):
    return re.sub(r'\s+', ' ', str(v)).strip() if v is not None else ''


def leer_ficha(ids_validos):
    wb = openpyxl.load_workbook(XLSX)
    ws = wb['FICHA']

    # Encabezados numerados de la hoja -> fila donde empieza cada numeral.
    encabezados = []
    for row in ws.iter_rows(min_col=2, max_col=3):
        for c in row:
            if isinstance(c.value, float):
                c.value = str(c.value)
            if not isinstance(c.value, str) or es_formula(c.value):
                continue
            m = re.match(r'^\s*(\d{1,2}(?:\.\d{1,2}){0,2})\.?\s*(\S.*)?$', texto(c.value))
            if not m or m.group(1) not in ids_validos:
                continue
            tit = m.group(2) or texto(ws.cell(c.row, c.column + 1).value)
            if tit and tit[0].isupper():  # descarta '3 años', '1. Modalidad…' en minúscula, etc.
                encabezados.append((c.row, m.group(1), tit))
    # Bloque de la hoja que no lleva número propio.
    encabezados.append((971, '19', 'MODALIDAD DE EJECUCIÓN'))
    vistos, enc = set(), []
    for fila, nid, tit in sorted(encabezados):
        if nid not in vistos:
            vistos.add(nid)
            enc.append((fila, nid, tit))

    def seccion_de(fila):
        nid = None
        for f, i, _ in enc:
            if f <= fila:
                nid = i
            else:
                break
        return nid

    # Celdas combinadas: la celda superior izquierda representa todo el rango.
    combinada = {}
    for rg in ws.merged_cells.ranges:
        c1, r1, c2, r2 = rg.min_col, rg.min_row, rg.max_col, rg.max_row
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                combinada[(r, c)] = (r1, c1, r2, c2)

    # Validaciones de datos -> lista de valores o regla numérica.
    validaciones = []
    for dv in ws.data_validations.dataValidation:
        if not dv.sqref:
            continue
        regla = None
        if dv.type == 'list' and dv.formula1:
            f = dv.formula1
            if f.startswith('"'):
                vals = [v.strip() for v in f.strip('"').split(',') if v.strip()]
            else:
                ref = f.lstrip('=').replace('$', '')
                try:
                    c1, r1, c2, r2 = range_boundaries(ref)
                    vals = [texto(ws.cell(r, c).value) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
                    vals = [v for v in vals if v and not v.startswith('=')]
                except Exception:
                    vals = []
            regla = {'tipo': 'lista', 'valores': vals}
        elif dv.type in ('whole', 'decimal'):
            op = {'greaterThanOrEqual': '≥', 'greaterThan': '>', 'lessThanOrEqual': '≤', 'lessThan': '<',
                  'between': 'entre', 'equal': '='}.get(dv.operator or 'between', dv.operator)
            nombre = 'Número entero' if dv.type == 'whole' else 'Número'
            if dv.formula2 is None and op == 'entre':
                op = '≥'
            lim = f'{dv.formula1} y {dv.formula2}' if op == 'entre' else dv.formula1
            regla = {'tipo': 'numero', 'detalle': f'{nombre} {op} {lim}'}
        if regla:
            if dv.prompt:
                regla['ayuda'] = texto(dv.prompt)
            validaciones.append((dv.sqref, regla))

    def validacion_de(coord):
        for sq, regla in validaciones:
            if coord in sq:
                return regla
        return None

    def etiqueta_izquierda(r, c):
        for cc in range(c - 1, 1, -1):
            v = ws.cell(r, cc).value
            if v is not None and not es_formula(v) and texto(v) not in ('X', '-'):
                return texto(v)
            if es_formula(v):
                q = [x for x in re.findall(r'"([^"]{12,})"', v) if re.search(r'[a-zá-ú]{4} [a-zá-ú]', x) and '!' not in x]
                if q:
                    return texto(q[0])
            # La etiqueta puede estar en la celda superior de una combinada vertical.
            if (r, cc) in combinada:
                r1, c1, _, _ = combinada[(r, cc)]
                v = ws.cell(r1, c1).value
                if v is not None and not es_formula(v):
                    return texto(v)
        return ''

    def encabezado_arriba(r, c1, c2):
        for rr in range(r - 1, max(r - 8, 1), -1):
            for cc in range(c1, c2 + 1):
                v = ws.cell(rr, cc).value
                if (rr, cc) in combinada:
                    a, b, _, _ = combinada[(rr, cc)]
                    v = ws.cell(a, b).value
                t = texto(v) if isinstance(v, str) and not es_formula(v) else ''
                if 1 < len(t) <= 60 and not t.lower().startswith('nota') and not re.match(r'^\d+(\.\d+)*\.?\s', t):
                    return t
        return ''

    # Campos = celdas desbloqueadas sin fórmula, agrupadas por celda combinada y por tramos
    # contiguos de la misma fila (ej. un texto largo que ocupa G31:O31).
    usadas, campos = set(), []
    for row in ws.iter_rows(min_row=1, max_row=1082, min_col=2, max_col=17):
        for c in row:
            if (c.row, c.column) in usadas or c.protection.locked or es_formula(c.value):
                continue
            r1, c1, r2, c2 = combinada.get((c.row, c.column), (c.row, c.column, c.row, c.column))
            if (r1, c1) != (c.row, c.column):
                continue
            # Extender a la derecha mientras sigan celdas libres sueltas (no combinadas, sin fórmula).
            while (r1 == r2 and (r1, c2 + 1) not in combinada and c2 + 1 <= 17):
                n = ws.cell(r1, c2 + 1)
                if n.protection.locked or es_formula(n.value) or n.value is not None or validacion_de(n.coordinate) != validacion_de(c.coordinate):
                    break
                c2 += 1
            for r in range(r1, r2 + 1):
                for cc in range(c1, c2 + 1):
                    usadas.add((r, cc))
            sec = seccion_de(r1)
            if sec == '4.2' and c1 >= 14:
                sec = '4.3'
            if sec == '5.1' and c1 >= 7:
                sec = '5.2'
            if not sec:
                continue
            celda = f'{get_column_letter(c1)}{r1}'
            rango = celda if (r1, c1) == (r2, c2) else f'{celda}:{get_column_letter(c2)}{r2}'
            campos.append({
                'id': celda,
                'celda': celda,
                'rango': rango,
                'fila': r1, 'col': c1, 'filaFin': r2, 'colFin': c2,
                'seccion': sec,
                'etiqueta': etiqueta_izquierda(r1, c1),
                'columna': encabezado_arriba(r1, c1, c2),
                'ejemplo': texto(c.value) if c.value is not None else '',
                'validacion': validacion_de(celda),
            })

    # Campos predefinidos (bloqueados, con valor fijo) del numeral 2.
    for celda, fila in (('G27', 27), ('G29', 29), ('G33', 33)):
        v = ws[celda].value
        campos.append({'id': celda, 'celda': celda, 'rango': f'{celda}:O{fila}', 'fila': fila, 'col': 7,
                       'filaFin': fila, 'colFin': 15, 'seccion': '2', 'etiqueta': etiqueta_izquierda(fila, 7),
                       'columna': '', 'ejemplo': texto(v), 'validacion': None, 'predefinido': True})
    campos.sort(key=lambda x: (x['fila'], x['col']))

    filas = sorted(enc)
    secs = []
    for k, (fila, nid, tit) in enumerate(filas):
        fin = filas[k + 1][0] - 1 if k + 1 < len(filas) else 1082
        secs.append({'id': nid, 'tituloHoja': tit.strip(), 'filaIni': fila, 'filaFin': fin})
    return secs, campos


# ------------------------------------------------------------------ principal

def main():
    indice, textos, anexos = partir_instructivo()
    ids = {i for i, _ in indice}
    secs_hoja, campos = leer_ficha(ids)
    (SALIDA / 'instructivo').mkdir(parents=True, exist_ok=True)

    por_id = {s['id']: s for s in secs_hoja}
    secciones = []
    for nid, titulo in indice:
        t = textos.get(nid, {'texto': ''})['texto']
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'## {nid}. {titulo}\n\n{t}\n', encoding='utf-8')
        h = por_id.get(nid, {})
        secciones.append({
            'id': nid,
            'titulo': titulo,
            'padre': nid.rsplit('.', 1)[0] if '.' in nid else None,
            'archivo': archivo,
            'caracteres': len(t),
            'filaIni': h.get('filaIni'),
            'filaFin': h.get('filaFin'),
        })
    (SALIDA / 'instructivo/anexos.md').write_text('## Anexos del instructivo\n\n' + anexos + '\n', encoding='utf-8')

    (SALIDA / 'secciones.json').write_text(json.dumps(secciones, ensure_ascii=False, indent=1), encoding='utf-8')
    (SALIDA / 'campos.json').write_text(json.dumps(campos, ensure_ascii=False, indent=1), encoding='utf-8')
    sin_texto = [s['id'] for s in secciones if s['caracteres'] < 40]
    print(f'secciones: {len(secciones)} (sin texto: {sin_texto})')
    print(f'secciones ubicadas en la hoja: {len(secs_hoja)}')
    print(f'campos: {len(campos)}  con validación: {sum(1 for c in campos if c["validacion"])}')


if __name__ == '__main__':
    sys.exit(main())
