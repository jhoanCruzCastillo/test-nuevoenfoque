"""Genera la plantilla FTE Salud (establecimientos de 12 horas con rol puerta de entrada, MINSA) a partir
de su ficha en blanco (base.xlsm) y del instructivo.

Salida (en esta carpeta):
  campos.json     campos de la hoja principal "FTE Sección B-F" (secciones B, C, D, E y F)
  secciones.json  numerales de la hoja principal (B, C1, C2, D1… E2.4.4.2… F3) con sus filas
  anexos.json     las demás hojas visibles como bloques: A, ALT2, G, H, I, J
  instructivo/    texto del instructivo por numeral (y por hoja anexa: G, H, I, J)

Qué es un campo: celda desbloqueada sin fórmula (el instructivo: "solo podrá ingresar información en las
celdas gris claro y blancas con borde"; las amarillas son listas), enmarcada, agrupada por celda
combinada o por tramo de celdas contiguas sin borde entre ellas. Las celdas desbloqueadas que solo
tienen un rótulo (sin lista) no son campos.

Uso:  python conocimiento/plantillas/fte-salud/generar.py   (requiere openpyxl)
"""
import json
import re
import sys
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries

SALIDA = Path(__file__).resolve().parent
BASE = SALIDA.parent.parent
XLSM = SALIDA / 'base.xlsm'
INSTRUCTIVO = BASE / 'texto/2_INSTRUCTIVO_FTE_ES_Puerta_de_Entrada.txt'
PRINCIPAL = 'FTE Sección B-F'

# Hojas anexas: código de bloque, título y cómo reconocer sus subsecciones.
ANEXAS = [
    {'hoja': 'Sección A', 'codigo': 'A', 'titulo': 'Sección A: Análisis previo de la intervención',
     'patron': r'^(A\d(?:\.\d)?)\)?\.?\s'},
    {'hoja': 'Alt 2', 'codigo': 'ALT2',
     'titulo': 'Alternativa 2 de solución (localización, tecnología, impacto ambiental, riesgos, metas y costos de la alternativa 2)',
     'patron': r'^(?:([b-d])\.\s|(E\d(?:\.\d+)+)\.?\s)', 'prefijo': 'Alt2 '},
    {'hoja': 'Sección G', 'codigo': 'G', 'titulo': 'Sección G: Análisis de la red de servicios de salud (RIS), población y producción',
     'patron': r'^(G\d(?:\.\d+)*)\.?\s'},
    {'hoja': 'Sección H', 'codigo': 'H', 'titulo': 'Sección H: Evaluación de la infraestructura de la UP (ambientes y grado de seguridad)',
     'patron': None,
     'manual': [(4, 'H1', 'Ambientes existentes: cantidad, capacidad actual (m2) y funcional con'),
                (54, 'H2', 'Grado de seguridad de la infraestructura por UPSS (puntaje por variable: Bajo 0, Medio 0.5, Alto 1)')]},
    {'hoja': 'Sección I', 'codigo': 'I', 'titulo': 'Sección I: Programa Médico Funcional (PMF)',
     'patron': None, 'manual': [(3, 'I1', 'Programa Médico Funcional: datos del ES y ambientes por cartera de servicios')]},
    {'hoja': 'Sección J', 'codigo': 'J', 'titulo': 'Sección J: Terreno de la alternativa seleccionada',
     'patron': r'^(J\d)\s'},
]

# Rótulos de la hoja principal que abren un numeral: "Seccion B.", "C1 …", "E1.3. 2.", "F.2. …".
PATRON_PRINCIPAL = [
    (r'^Secci[oó]n\s+([B-F])\b', lambda m: m.group(1)),
    (r'^([C-F])\.?\s?(\d(?:\s?\.\s?\d+)*)\.?\s+(?=[A-ZÁÉÍÓÚÑ¿])', lambda m: m.group(1) + re.sub(r'\s', '', m.group(2))),
]


def es_formula(v):
    return isinstance(v, str) and v.startswith('=')


def texto(v):
    return re.sub(r'\s+', ' ', str(v).replace('\xa0', ' ')).strip() if v is not None else ''


def es_fecha(fmt):
    f = re.sub(r'"[^"]*"|\[[^\]]*\]', '', fmt or '').lower()
    return bool(re.search(r'd', f) and re.search(r'y', f) and re.search(r'm', f))


# ------------------------------------------------------------------ validaciones (incluye x14)

def validaciones_x14(ruta):
    """Listas x14 (Excel 2010+) por hoja: openpyxl no las lee. {hoja: [(sqref, 'BD!$B$4:$B$15')]}"""
    z = zipfile.ZipFile(ruta)
    wb = z.read('xl/workbook.xml').decode('utf-8')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')
    destino = {}
    for rel in re.findall(r'<Relationship [^>]*/>', rels):
        i = re.search(r'Id="([^"]+)"', rel).group(1)
        destino[i] = re.search(r'Target="([^"]+)"', rel).group(1).lstrip('/').replace('xl/', '')
    out = {}
    for nombre, rid in re.findall(r'<sheet name="([^"]+)"[^>]*r:id="([^"]+)"', wb):
        nombre = nombre.replace('&amp;', '&')
        s = z.read('xl/' + destino[rid]).decode('utf-8', 'ignore')
        for v in re.findall(r'<x14:dataValidation\b.*?</x14:dataValidation>', s, re.S):
            f = re.search(r'<xm:f>(.*?)</xm:f>', v, re.S)
            sq = re.search(r'<xm:sqref>(.*?)</xm:sqref>', v, re.S)
            if f and sq:
                out.setdefault(nombre, []).append((sq.group(1), f.group(1)))
    return out


def valores_de_rango(wb, ws, ref):
    ref = ref.lstrip('=').replace('$', '')
    hoja = ws
    if '!' in ref:
        h, ref = ref.rsplit('!', 1)
        h = h.strip("'")
        if h not in wb.sheetnames:
            return []
        hoja = wb[h]
    try:
        c1, r1, c2, r2 = range_boundaries(ref)
    except Exception:
        return []
    vals = [texto(hoja.cell(r, c).value) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
    return [v for v in vals if v and not v.startswith('=')]


def dentro(coord, sqref):
    col = re.match(r'[A-Z]+', coord).group(0)
    fila = int(coord[len(col):])
    from openpyxl.utils import column_index_from_string
    c = column_index_from_string(col)
    for rg in str(sqref).split():
        try:
            c1, r1, c2, r2 = range_boundaries(rg)
        except Exception:
            continue
        if c1 <= c <= c2 and r1 <= fila <= r2:
            return True
    return False


def regla_por_formato(fmt):
    """Celda sin validación: la regla sale de su formato numérico. Solo formatos inequívocos (porcentaje,
    contable o con decimales; "000000" del UBIGEO). "General", "@", "0" y "#,##0" no dicen nada: el formato
    trae columnas de texto (precisiones) con "#,##0"."""
    f = str(fmt or '')
    if '%' in f:
        return {'tipo': 'numero', 'detalle': 'Número en porcentaje (escribe el porcentaje como figura en el documento, ej. 0.85%)', 'porcentaje': True}
    if re.fullmatch(r'0{5,}', f):
        return {'tipo': 'numero', 'detalle': f'Número entero (código de {len(f)} dígitos, ej. UBIGEO)'}
    if '_ *' in f or re.search(r'0\.0+', f):
        return {'tipo': 'numero', 'detalle': 'Número'}
    return None


# ------------------------------------------------------------------ lectura de una hoja

def leer_hoja(wb, ws, x14, encabezados, wsv=None):
    """Campos de una hoja. `encabezados`: [(fila, col, id, titulo)] que abren cada sección.
    Devuelve campos con 'seccion' = id de la sección que los contiene."""
    combinada = {}
    for rg in ws.merged_cells.ranges:
        for r in range(rg.min_row, rg.max_row + 1):
            for c in range(rg.min_col, rg.max_col + 1):
                combinada[(r, c)] = (rg.min_row, rg.min_col, rg.max_row, rg.max_col)

    reglas = []
    for dv in ws.data_validations.dataValidation:
        if not dv.sqref:
            continue
        regla = None
        if dv.type == 'list' and dv.formula1:
            f = dv.formula1
            vals = [v.strip() for v in f.strip('"').split(',') if v.strip()] if f.startswith('"') else valores_de_rango(wb, ws, f)
            regla = {'tipo': 'lista', 'valores': vals} if vals else None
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
            reglas.append((str(dv.sqref), regla))
    for sq, f in x14.get(ws.title, []):
        vals = valores_de_rango(wb, ws, f)
        if vals:
            reglas.append((sq, {'tipo': 'lista', 'valores': vals}))

    def validacion_de(coord):
        for sq, regla in reglas:
            if dentro(coord, sq):
                if regla.get('tipo') == 'numero' and es_fecha(ws[coord].number_format):
                    return {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}
                return regla
        if es_fecha(ws[coord].number_format):
            return {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}
        return None

    def oculta(c):
        return bool(ws.column_dimensions[get_column_letter(c)].hidden)

    def borde(cel, lado):
        s = getattr(cel.border, lado)
        return bool(s and s.style)

    def borde_entre(r, c):
        return borde(ws.cell(r, c), 'right') or borde(ws.cell(r, c + 1), 'left')

    def enmarcado(r1, c1, r2, c2, celdas):
        def vecino(r, c):
            return (r, c) in celdas
        for cc in range(c1, c2 + 1):
            if not (borde(ws.cell(r1, cc), 'top') or (r1 > 1 and borde(ws.cell(r1 - 1, cc), 'bottom')) or vecino(r1 - 1, cc)):
                return False
            if not (borde(ws.cell(r2, cc), 'bottom') or borde(ws.cell(r2 + 1, cc), 'top') or vecino(r2 + 1, cc)):
                return False
        for rr in range(r1, r2 + 1):
            if not (borde(ws.cell(rr, c1), 'left') or (c1 > 1 and borde(ws.cell(rr, c1 - 1), 'right')) or vecino(rr, c1 - 1)):
                return False
            if not (borde(ws.cell(rr, c2), 'right') or borde(ws.cell(rr, c2 + 1), 'left') or vecino(rr, c2 + 1)):
                return False
        return True

    def valor(r, c):
        """Valor que se ve: el texto fijo o, si es fórmula, su último resultado calculado (rótulos como
        los componentes de E3.4 salen de fórmulas)."""
        a, b = combinada.get((r, c), (r, c, r, c))[:2]
        v = ws.cell(a, b).value
        if es_formula(v) and wsv is not None and not re.search(r'LOOKUP|INDEX|MATCH', v, re.I):
            cv = wsv.cell(a, b).value
            return cv if isinstance(cv, str) and len(cv) > 2 else None
        return None if es_formula(v) else v

    def rotulo(v):
        return isinstance(v, str) and not es_formula(v) and texto(v) not in ('X', '-', '') and not texto(v).startswith('#')

    def texto_fila(r, c1, c2):
        """Textos fijos de la fila a la izquierda del campo (servicio, unidad…): dan contexto."""
        vistos, out = set(), []
        for cc in range(1, c1):
            a, b = combinada.get((r, cc), (r, cc, r, cc))[:2]
            if (a, b) in vistos:
                continue
            vistos.add((a, b))
            v = valor(r, cc)
            if rotulo(v):
                out.append(texto(v))
        return ' · '.join(out)[:220]

    def etiqueta_izquierda(r, c):
        for cc in range(c - 1, 0, -1):
            v = valor(r, cc)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                continue  # números de la fila (N°, puntajes, pesos)
            if rotulo(v):
                return texto(v)[:160]
        return ''

    def encabezado(r, c1, c2):
        """Niveles del encabezado de la columna, de arriba a abajo (sube por filas bloqueadas sin fórmula)."""
        return ' · '.join(reversed(niveles_encabezado(r, c1, c2)[0]))[:200]

    def niveles_encabezado(r, c1, c2):
        """Niveles del encabezado (de abajo a arriba) y la fila del más alto."""
        niveles, vacias, ultimo, tope = [], 0, None, None
        for rr in range(r - 1, max(r - 40, 0), -1):
            v, libre = None, False
            for cc in range(c1, c2 + 1):
                a, b = combinada.get((rr, cc), (rr, cc, rr, cc))[:2]
                celda = ws.cell(a, b)
                # Libre = dato (desbloqueado sin rótulo, o fórmula). Un rótulo desbloqueado por descuido
                # del formato ("COSTO A PRECIO DE MERCADO") sigue siendo encabezado.
                if es_formula(celda.value) or (not celda.protection.locked and celda.value is None):
                    libre = True
                    break
                if celda.value not in (None, ''):
                    v = celda.value
                    break
            if libre:
                if niveles:
                    break
                vacias = 0
                continue
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                t = str(int(v)) if float(v).is_integer() else str(v)
            else:
                t = texto(v) if isinstance(v, str) else ''
            if any(rr == h[0] for h in encabezados):
                break  # título de la sección
            if not t or t.lower().startswith('nota'):
                vacias += 1
                if vacias >= (2 if niveles else 3):
                    break
                continue
            vacias = 0
            if t != ultimo:
                niveles.append(t[:90])
                ultimo = t
                tope = rr
            if len(niveles) >= 3:
                break
        return niveles, tope

    def titulo_subtabla(r, c1, c2):
        """Título de la subtabla del campo: el texto más cercano hacia la izquierda en la fila de encima de su
        encabezado (Sección H, H2: "Consulta Externa", "Urgencias - Emergencias"…, un bloque por UPSS)."""
        niveles, tope = niveles_encabezado(r, c1, c2)
        if not niveles or tope is None:
            return ''
        for rr in (tope - 1, tope - 2):
            if rr < 1:
                return ''
            # La fila donde empieza el numeral: su texto es el título del numeral ("G2.1 …"), salvo en los
            # numerales armados a mano (H2 empieza en la fila del título de su primera subtabla).
            sec = next((h for h in encabezados if h[0] == rr), None)
            for cc in range(c1, 0, -1):
                a, b = combinada.get((rr, cc), (rr, cc, rr, cc))[:2]
                v = ws.cell(a, b).value
                if rotulo(v):
                    t = texto(v)
                    return '' if sec and (t.startswith(sec[2]) or t == sec[3]) else (t[:90], f'{get_column_letter(b)}{a}')
            if sec:
                return ''
        return ''

    def seccion_de(r, c):
        mejor = None
        for h in encabezados:
            f0, ci, cf = h[0], h[4], h[5]
            if f0 <= r and ci <= c <= cf and (mejor is None or f0 > mejor[0]):
                mejor = h
        return mejor[2] if mejor else None

    usadas, campos = set(), []
    max_r, max_c = ws.max_row, min(ws.max_column, 64)
    for row in ws.iter_rows(min_row=1, max_row=max_r, min_col=1, max_col=max_c):
        for c in row:
            if (c.row, c.column) in usadas or c.protection.locked or es_formula(c.value):
                continue
            r1, c1, r2, c2 = combinada.get((c.row, c.column), (c.row, c.column, c.row, c.column))
            if (r1, c1) != (c.row, c.column):
                continue
            if all(oculta(cc) for cc in range(c1, c2 + 1)):
                continue
            regla = validacion_de(c.coordinate)
            # Rótulo desbloqueado por descuido del formato (sin lista): no es un campo.
            if isinstance(c.value, str) and not es_formula(c.value) and not (regla and regla.get('tipo') == 'lista'):
                continue
            while r1 == r2 and (r1, c2 + 1) not in combinada and c2 + 1 <= max_c:
                n = ws.cell(r1, c2 + 1)
                if n.protection.locked or es_formula(n.value) or n.value is not None \
                        or validacion_de(n.coordinate) not in (None, regla) or borde_entre(r1, c2):
                    break
                c2 += 1
            for r in range(r1, r2 + 1):
                for cc in range(c1, c2 + 1):
                    usadas.add((r, cc))
            sec = seccion_de(r1, c1)
            if not sec:
                continue
            celda = f'{get_column_letter(c1)}{r1}'
            campos.append({
                'celda': celda,
                'rango': celda if (r1, c1) == (r2, c2) else f'{celda}:{get_column_letter(c2)}{r2}',
                'fila': r1, 'col': c1, 'filaFin': r2, 'colFin': c2,
                'seccion': sec,
                'etiqueta': etiqueta_izquierda(r1, c1),
                'columna': encabezado(r1, c1, c2),
                'fila_texto': texto_fila(r1, c1, c2),
                'ejemplo': texto(c.value) if c.value is not None else '',
                'validacion': regla or regla_por_formato(c.number_format),
            })

    # Numeral con varias subtablas iguales, cada una con su título (H2: el grado de seguridad de cada UPSS):
    # sus celdas se ven idénticas (mismo rótulo y columna) y la IA no sabía de qué UPSS era cada una (copiaba
    # la evaluación de una en todas). En esos numerales, cada campo lleva arriba el título de su subtabla.
    grupos = {}
    for x in campos:
        grupos.setdefault((x['seccion'], x['etiqueta'], x['columna'], x['fila_texto']), []).append(x)
    # "grupo" = título de la subtabla y "grupoCelda" = dónde está (dos subtablas pueden llamarse igual): el motor
    # no deja que una misma línea del documento llene el mismo criterio en dos subtablas (propuesta.mjs).
    con_subtablas = set()
    for (sec, *_), g in grupos.items():
        if len(g) > 1 and len({t[0] for t in (titulo_subtabla(x['fila'], x['col'], x['colFin']) for x in g) if t}) > 1:
            con_subtablas.add(sec)
    for x in campos:
        if x['seccion'] in con_subtablas:
            t = titulo_subtabla(x['fila'], x['col'], x['colFin'])
            if t:
                x['columna'] = f"{t[0]} · {x['columna']}"[:200] if x['columna'] else t[0]
                x['grupo'], x['grupoCelda'] = t

    while True:
        celdas = {(r, cc) for x in campos for r in range(x['fila'], x['filaFin'] + 1)
                  for cc in range(x['col'], x['colFin'] + 1)}
        quedan = [x for x in campos if enmarcado(x['fila'], x['col'], x['filaFin'], x['colFin'], celdas)]
        if len(quedan) == len(campos):
            break
        campos = quedan
    campos.sort(key=lambda x: (x['fila'], x['col']))
    return campos


def buscar_encabezados(ws, patrones, max_col=40):
    """Rótulos que abren secciones: [(fila, col, id, titulo)]."""
    out = []
    for row in ws.iter_rows(min_col=1, max_col=max_col):
        for c in row:
            if not isinstance(c.value, str) or es_formula(c.value):
                continue
            t = texto(c.value)
            for patron, ident in patrones:
                m = re.match(patron, t)
                if m:
                    nid = ident(m)
                    out.append((c.row, c.column, nid, t[m.end():].strip(' .:-') or t))
                    break
    vistos, enc = set(), []
    for h in sorted(out):
        if h[2] not in vistos:
            vistos.add(h[2])
            enc.append(h)
    return enc


def con_bandas(enc, max_col):
    """Cada encabezado manda en las columnas desde la suya hasta antes del siguiente encabezado de la misma
    franja de filas (D1 y D3 están lado a lado; E1.2.1, E1.2.2 y E1.2.3 también)."""
    out = []
    for f, c, i, t in enc:
        nivel = len(re.findall(r'\d+', i))
        vecinos = [h for h in enc if abs(h[0] - f) <= 3 and h[2] != i and len(re.findall(r'\d+', h[2])) == nivel]
        der = min([h[1] for h in vecinos if h[1] > c], default=max_col + 1) - 1
        izq = 1 if not [h for h in vecinos if h[1] < c] else c
        out.append((f, c, i, t, izq, der))
    return out


# ------------------------------------------------------------------ instructivo

def partir_instructivo(ids):
    """Texto del instructivo: por numeral de la hoja principal (solo en el cuerpo, antes de los anexos) y
    por hoja anexa (G = Anexo 01, H = Anexo 02, I = Anexo 03, J = Anexo 08)."""
    lineas = [re.sub(r'\s+', ' ', l).strip() for l in INSTRUCTIVO.read_text(encoding='utf-8').split('\n')]
    lineas = [l for l in lineas if l and not l.startswith('--- página')]
    # Saltar el índice: el cuerpo empieza en la segunda aparición de "SECCIÓN A: ANÁLISIS PREVIO".
    inicio = [k for k, l in enumerate(lineas) if l.startswith('SECCIÓN A: ANÁLISIS PREVIO')]
    lineas = lineas[inicio[1] if len(inicio) > 1 else 0:]
    anexos = [('G', r'^ANEXO N°\s?01 -ENFOQUE DE LA RIS'), ('H', r'^ANEXO N° 02- SECCION H'),
              ('I', r'^ANEXO N° 03- PROGRAMA'), ('_4', r'^ANEXO N° 04- PROCESO'), ('J', r'^ANEXO N 08 -SECCION J'),
              ('_9', r'^ANEXO N 09 -ESTRUCTURA')]
    pos = []
    for cod, rx in anexos:
        k = next((k for k, l in enumerate(lineas) if re.match(rx, l)), None)
        if k is not None:
            pos.append((k, cod))
    pos.sort()
    fin_cuerpo = pos[0][0] if pos else len(lineas)
    textos = {}
    for n, (k, cod) in enumerate(pos):
        if not cod.startswith('_'):
            textos[cod] = '\n'.join(lineas[k:pos[n + 1][0] if n + 1 < len(pos) else len(lineas)])

    cuerpo = lineas[:fin_cuerpo]
    marcas = []
    for k, l in enumerate(cuerpo):
        m = re.match(r'^(SECCI[ÓO]N\s+([A-J])\b[.:]?|([A-J]\.?\d?(?:\s?\.\s?\d+)*)\)?\.?)\s', l)
        if not m:
            continue
        nid = m.group(2) or re.sub(r'\s', '', m.group(3) or '').rstrip('.')
        nid = re.sub(r'^([A-J])\.', r'\1', nid)
        nid = {'E2.3.1': 'E2.4.1'}.get(nid, nid)  # errata del instructivo ("E2.3.1 Aspectos Técnicos")
        if nid in ids and nid not in {x[1] for x in marcas}:
            marcas.append((k, nid))
    for n, (k, nid) in enumerate(marcas):
        fin = marcas[n + 1][0] if n + 1 < len(marcas) else fin_cuerpo
        textos[nid] = '\n'.join(cuerpo[k:fin])
    return textos


# ------------------------------------------------------------------ principal

def main():
    wb = openpyxl.load_workbook(XLSM, keep_vba=True)
    x14 = validaciones_x14(XLSM)

    # Hoja principal
    wbv = openpyxl.load_workbook(XLSM, data_only=True)
    ws = wb[PRINCIPAL]
    enc = con_bandas(buscar_encabezados(ws, PATRON_PRINCIPAL), ws.max_column)
    campos = leer_hoja(wb, ws, x14, enc, wbv[PRINCIPAL])
    for c in campos:
        c['id'] = c['celda']
    titulos = {i: t for _, _, i, t, _, _ in enc}
    filas = sorted((f, i) for f, _, i, _, _, _ in enc)

    # Hojas anexas
    hojas = []
    for a in ANEXAS:
        wsa = wb[a['hoja']]
        if a.get('manual'):
            e = [(f, 1, i, t) for f, i, t in a['manual']]
        else:
            pref = a.get('prefijo', '')
            def ident(m, pref=pref):
                return pref + next(g for g in m.groups() if g)
            e = buscar_encabezados(wsa, [(a['patron'], ident)])
            if not e or e[0][0] > 6:
                e = [(1, 1, a['codigo'] + '0', a['titulo'])] + e
        e = con_bandas(e, wsa.max_column)
        cs = leer_hoja(wb, wsa, x14, e, wbv[a['hoja']])
        for c in cs:
            c['id'] = f"{a['codigo']}!{c['celda']}"
            c['hoja'] = a['hoja']
        hojas.append({
            'codigo': a['codigo'], 'hoja': a['hoja'], 'titulo': a['titulo'],
            'bloques': [{'id': i, 'titulo': t[:120]} for _, _, i, t, _, _ in e],
            'campos': cs, 'tablas': [],
        })

    # Instructivo por numeral (hoja principal) y por hoja anexa.
    ids = set(titulos) | {b['id'] for h in hojas for b in h['bloques']}
    textos = partir_instructivo(ids)
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    secciones = []
    for k, (fila, nid) in enumerate(filas):
        fin = filas[k + 1][0] - 1 if k + 1 < len(filas) else ws.max_row
        t = textos.get(nid, '')
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'## {nid}. {titulos[nid]}\n\n{t}\n', encoding='utf-8')
        partes = re.match(r'^([A-F]\d?)((?:\.\d+)*)$', nid)
        padre = None
        if '.' in nid:
            padre = nid.rsplit('.', 1)[0]
        elif re.fullmatch(r'[C-F]\d', nid):
            padre = nid[0]
        secciones.append({'id': nid, 'titulo': titulos[nid], 'padre': padre if padre in titulos else None,
                          'archivo': archivo, 'caracteres': len(t), 'filaIni': fila, 'filaFin': fin})
    for nid in ('A', 'G', 'H', 'I', 'J'):
        t = textos.get(nid, '')
        if nid == 'A':
            t = '\n\n'.join(textos.get(b['id'], '') for b in hojas[0]['bloques'])
        (SALIDA / f'instructivo/{nid}.md').write_text(f'## Sección {nid}\n\n{t}\n', encoding='utf-8')

    # E1.1.3.4: los encabezados son solo códigos (H1, I4…); se agrega qué significa cada uno (Tabla N° 1 del
    # instructivo). H2-H4, I2, I3, E2, E3 y las ofertas OH/OI/OE son fijos o fórmulas.
    variables = {
        'H1': 'H1 = cantidad de personal que brinda el servicio',
        'H5': 'H5 = N° de atenciones por hora del personal',
        'I1': 'I1 = cantidad de ambientes disponibles en regular y buen estado',
        'I4': 'I4 = estándar de rendimiento del ambiente: atenciones por hora (no las horas al año I3)',
        'E1': 'E1 = cantidad de ambientes equipados de acuerdo a la NTS',
        'E4': 'E4 = estándar de rendimiento del equipo: atenciones por hora (no las horas al año E3)',
        'Oferta sin Proyecto': 'oferta sin proyecto: atenciones al año que el servicio puede producir hoy',
    }
    for c in campos:
        if c['seccion'] == 'E1.1.3.4' and c['columna'] in variables:
            c['columna'] = variables[c['columna']]

    # Celda sin encabezado de columna dentro de una tabla (filas seguidas con las mismas columnas): el de la
    # misma columna en la fila de arriba. Pasa cuando el encabezado no se alcanza subiendo (Sección H, filas de
    # Desinfección y Esterilización): sin él, la IA ponía la cantidad donde va el área.
    def heredar_columnas(lista):
        por_fila = {}
        for c in lista:
            por_fila.setdefault((c['seccion'], c['fila']), {})[c['col']] = c
        for (sec, fila), de_la_fila in sorted(por_fila.items(), key=lambda x: (x[0][0], x[0][1])):
            arriba = por_fila.get((sec, fila - 1))
            if len(de_la_fila) < 2 or not arriba or set(arriba) != set(de_la_fila):
                continue
            for col, c in de_la_fila.items():
                if not c.get('columna') and arriba[col].get('columna'):
                    c['columna'] = arriba[col]['columna']

    heredar_columnas(campos)
    for h in hojas:
        heredar_columnas(h['campos'])

    # Campo sin rótulo propio (el rótulo es el título del numeral, encima): usar ese título.
    tit = dict(titulos)
    for h in hojas:
        tit.update({b['id']: b['titulo'] for b in h['bloques']})
    for c in campos + [c for h in hojas for c in h['campos']]:
        if not c['etiqueta'] and not c['columna']:
            c['etiqueta'] = tit.get(c['seccion'], '')[:160]

    (SALIDA / 'campos.json').write_text(json.dumps(campos, ensure_ascii=False, indent=1), encoding='utf-8')
    (SALIDA / 'secciones.json').write_text(json.dumps(secciones, ensure_ascii=False, indent=1), encoding='utf-8')
    (SALIDA / 'anexos.json').write_text(json.dumps({'hojas': hojas}, ensure_ascii=False, indent=1), encoding='utf-8')

    from collections import Counter
    print(f'principal: {len(campos)} campos, {sum(1 for c in campos if c["validacion"])} con validación, '
          f'{len(secciones)} numerales')
    print('  por bloque:', dict(Counter(c['seccion'].split('.')[0] for c in campos)))
    for h in hojas:
        print(f"  {h['codigo']}: {len(h['campos'])} campos, bloques {[b['id'] for b in h['bloques']]}")
    print('numerales sin texto del instructivo:', [s['id'] for s in secciones if s['caracteres'] < 40])


if __name__ == '__main__':
    sys.exit(main())
