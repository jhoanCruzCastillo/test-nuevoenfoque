"""Genera los datos de la plantilla "fte-ebr" (Ficha Técnica Estándar EBR del MINEDU).

Uso (desde la raíz del proyecto):
    python -I conocimiento/plantillas/fte-ebr/generar.py

Lee el formato y el instructivo de la biblioteca compartida (conocimiento/fuentes y conocimiento/texto)
y escribe en esta misma carpeta:
  instructivo/<id>.md   texto literal de cada numeral del instructivo
  secciones.json        numerales de la ficha: título, filas que ocupan en la hoja FICHA
  campos.json           cada campo a llenar: celda(s), etiqueta, sección, valores permitidos
"""
import json
import re
import sys
import warnings
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter, range_boundaries

warnings.filterwarnings('ignore')

SALIDA = Path(__file__).resolve().parent  # carpeta de esta plantilla
BASE = SALIDA.parent.parent  # conocimiento/ (biblioteca compartida)
XLSX = BASE / 'fuentes/minedu/1_FORMATO_FTE_EBR_MINEDU_2.xlsx'
INSTRUCTIVO = BASE / 'texto/2_INSTRUCTIVO_FTE_EBR_MINEDU_1.txt'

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


def es_fecha(fmt):
    """¿El formato de número es de fecha? (mm-dd-yy, dd/mm/yyyy…; no los de moneda o porcentaje)."""
    f = re.sub(r'"[^"]*"|\[[^\]]*\]', '', fmt or '').lower()
    return bool(re.search(r'd', f) and re.search(r'y', f) and re.search(r'm', f))


# Última columna con campos en la hoja FICHA. Solo el 15.2 llega hasta S (fechas de ejecución física).
ULTIMA_COL = 19
ULTIMA_COL_GENERAL = 17
# Encabezados de las columnas de fechas del 15.2 (la fila de encabezado queda lejos de las últimas filas).
CRONOGRAMA_15_2 = {
    16: 'Expediente técnico · Fecha inicio',
    17: 'Expediente técnico · Fecha término',
    18: 'Ejecución física · Fecha inicio',
    19: 'Ejecución física · Fecha término',
}


# Numerales uno al lado del otro en las mismas filas: numeral de la izquierda → (primera columna del de la
# derecha, numeral de la derecha, ¿las filas son las mismas?). En 4.2 | 4.3 cada fila es el mismo indicador en
# los dos (el rótulo de la izquierda vale para ambos); en 5.1 | 5.2 no («Distrito» es del 5.1, no de la
# institución que el 5.2 tiene en esa fila). Un mismo numeral puede tener su propio cuadro al lado: en 8.3 las
# «Zona(s) afectada(s)» y «¿El local fue afectado por el Fenómeno del Niño?» (columnas N a Q) no son de la fila
# del peligro que tienen a la izquierda (Q349 no es de «Deslizamientos»).
LADO_A_LADO = {'4.2': (14, '4.3', True), '5.1': (7, '5.2', False), '8.3': (14, '8.3', False)}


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
                # Celdas con formato de fecha: Excel valida "entero ≥ 0" porque una fecha es un número
                # de serie, pero lo que va es una fecha calendario (dd/mm/aaaa).
                if regla.get('tipo') == 'numero' and es_fecha(ws[coord].number_format):
                    return {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}
                return regla
        # Sin validación pero con formato de fecha (ej. H822, fecha prevista de inicio): también es fecha.
        if es_fecha(ws[coord].number_format):
            return {'tipo': 'fecha', 'detalle': 'Fecha dd/mm/aaaa'}
        return None

    def oculta(c):
        return bool(ws.column_dimensions[get_column_letter(c)].hidden)

    def borde_entre(r, c):
        """¿Hay un borde vertical entre la columna c y la c + 1 en la fila r?"""
        der = ws.cell(r, c).border.right
        izq = ws.cell(r, c + 1).border.left
        return bool((der and der.style) or (izq and izq.style))

    def enmarcado(r1, c1, r2, c2, celdas):
        """Cada lado del campo tiene borde o da a otro campo (`celdas`: casillas contiguas de una tabla
        que no dibujan la línea entre ellas)."""
        def b(cel, lado):
            s = getattr(cel.border, lado)
            return bool(s and s.style)
        def vecino(r, c):
            return (r, c) in celdas
        for cc in range(c1, c2 + 1):
            if oculta(cc):
                continue
            if not (b(ws.cell(r1, cc), 'top') or b(ws.cell(r1 - 1, cc), 'bottom') or vecino(r1 - 1, cc)):
                return False
            if not (b(ws.cell(r2, cc), 'bottom') or b(ws.cell(r2 + 1, cc), 'top') or vecino(r2 + 1, cc)):
                return False
        izq = c1 - 1
        while izq > 1 and oculta(izq):
            izq -= 1
        der = c2 + 1
        while oculta(der):
            der += 1
        for rr in range(r1, r2 + 1):
            if not (b(ws.cell(rr, c1), 'left') or b(ws.cell(rr, c1 - 1), 'right') or vecino(rr, izq)):
                return False
            if not (b(ws.cell(rr, c2), 'right') or b(ws.cell(rr, c2 + 1), 'left') or vecino(rr, der)):
                return False
        return True

    def etiqueta_izquierda(r, c, desde=2):
        for cc in range(c - 1, desde - 1, -1):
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
        numerada = ''  # "(1)", "(2)"…: el encabezado de verdad (grado, edad, año) está una fila más arriba
        for rr in range(r - 1, max(r - 8, 1), -1):
            for cc in range(c1, c2 + 1):
                v = ws.cell(rr, cc).value
                if (rr, cc) in combinada:
                    a, b, _, _ = combinada[(rr, cc)]
                    v = ws.cell(a, b).value
                t = texto(v) if isinstance(v, str) and not es_formula(v) else ''
                # El título del numeral cierra la búsqueda: lo que está más arriba es de otro numeral
                # (ej. el cuadro de texto del 23.2 no se llama "NO VIABLE", que es del 23.1).
                if re.match(r'^\d+(\.\d+)*\.?\s+\S', t):
                    return numerada
                if 1 < len(t) <= 60 and not t.lower().startswith('nota'):
                    if re.fullmatch(r'\(\d+\)', t) and not numerada:
                        numerada = t
                        break
                    if not numerada:
                        return t
                    # El título de esa fila de encabezado dice de qué es la tabla ("NIVEL PRIMARIA (Grados*)").
                    titulo = ''
                    for tc in range(2, c1):
                        tv = ws.cell(rr, tc).value
                        if isinstance(tv, str) and not es_formula(tv) and texto(tv):
                            titulo = re.sub(r'\s*\(.*?\)\s*$', '', texto(tv))
                            break
                    return f'{titulo} · {t} {numerada}' if titulo else f'{t} {numerada}'
        return numerada

    def encabezado_completo(r, c1, c2):
        """Todos los niveles del encabezado de la columna, de arriba a abajo (ej. "¿Cuál es nivel de
        peligro? · (Bajo, Medio, Alto, Muy Alto)", "Periodos (Años) · 3"). Sube por las filas de
        encabezado (celdas bloqueadas sin fórmula), salta las filas de datos de la misma tabla y para en
        el título del numeral o tras dos filas vacías."""
        niveles, vacias, ultimo = [], 0, None
        for rr in range(r - 1, max(r - 40, 1), -1):
            v, libre = None, False
            for cc in range(c1, c2 + 1):
                a, b = combinada.get((rr, cc), (rr, cc, rr, cc))[:2]
                celda = ws.cell(a, b)
                if not celda.protection.locked or es_formula(celda.value):
                    libre = True
                    break
                if celda.value not in (None, ''):
                    v = celda.value
                    break
            if libre:
                if niveles:
                    break  # fila de datos de otra tabla más arriba
                vacias = 0  # fila de datos de esta misma tabla (separa subgrupos: no cuenta como vacía)
                continue
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                t = str(int(v)) if float(v).is_integer() else str(v)
            elif isinstance(v, str):
                t = texto(v)
            else:
                t = ''
            # Encabezado numérico (1, 2, 3… o un año): columnas de periodos del horizonte o del cronograma.
            if re.fullmatch(r'\d{1,3}', t):
                t = f'Periodo {t}'
            elif re.fullmatch(r'(19|20)\d{2}', t):
                t = f'Año {t}'
            # Notas y notas al pie ("Nota: …", "(*) El nivel de …") no son encabezados.
            if not t or t.lower().startswith('nota') or re.match(r'^\(\*+\)\s*\w', t):
                vacias += 1
                # Ya con encabezado: dos filas vacías cierran la tabla. Sin nada aún: un campo suelto
                # (etiqueta a la izquierda) no tiene encabezado arriba; no buscar en otras tablas.
                if vacias >= (2 if niveles else 3):
                    break
                continue
            if re.match(r'^\d+(\.\d+)*\.?\s+\S', t):
                break  # título del numeral
            vacias = 0
            if t != ultimo:
                niveles.append(t[:90])
                ultimo = t
            fila_titulo = rr
            if len(niveles) >= 3:
                break
        out = ' · '.join(reversed(niveles))
        # Tablas gemelas (15.1: inicial, primaria y secundaria tienen los mismos encabezados "1° Grado"…): el
        # título del nivel está a la izquierda de la fila de encabezado ("NIVEL PRIMARIA (Grados*)").
        if niveles:
            for tc in range(2, c1):
                a, b = combinada.get((fila_titulo, tc), (fila_titulo, tc, fila_titulo, tc))[:2]
                tv = ws.cell(a, b).value
                if isinstance(tv, str) and not es_formula(tv) and re.match(r'(?i)^nivel\s', texto(tv)):
                    out = f"{re.sub(r'\s*\(.*?\)\s*$', '', texto(tv))} · {out}"
                    break
        return out[:200]

    def texto_fila(r, c1, c2, desde=2, hasta=17):
        """Textos fijos de la fila (fuera del campo): dan contexto a etiquetas cortas como "Sí" o "1"."""
        vistos, out = set(), []
        for cc in range(desde, hasta + 1):
            if c1 <= cc <= c2:
                continue
            a, b = combinada.get((r, cc), (r, cc, r, cc))[:2]
            if (a, b) in vistos:
                continue
            vistos.add((a, b))
            v = ws.cell(a, b).value
            t = texto(v) if isinstance(v, str) and not es_formula(v) else ''
            if t and t not in ('X', '-'):
                out.append(t)
        return ' · '.join(out)[:220]

    # Campos = celdas desbloqueadas sin fórmula, agrupadas por celda combinada y por tramos
    # contiguos de la misma fila (ej. un texto largo que ocupa G31:O31).
    usadas, campos = set(), []
    for row in ws.iter_rows(min_row=1, max_row=1082, min_col=2, max_col=ULTIMA_COL):
        for c in row:
            if (c.row, c.column) in usadas or c.protection.locked or es_formula(c.value):
                continue
            r1, c1, r2, c2 = combinada.get((c.row, c.column), (c.row, c.column, c.row, c.column))
            if (r1, c1) != (c.row, c.column):
                continue
            # Extender a la derecha mientras sigan celdas libres sueltas (no combinadas, sin fórmula).
            if c1 > ULTIMA_COL_GENERAL and seccion_de(r1) != '15.2':
                continue
            while (r1 == r2 and (r1, c2 + 1) not in combinada and c2 + 1 <= ULTIMA_COL_GENERAL):
                n = ws.cell(r1, c2 + 1)
                if n.protection.locked or es_formula(n.value) or n.value is not None or validacion_de(n.coordinate) not in (None, validacion_de(c.coordinate)):
                    # (una celda sin validación pegada sin borde es la misma casilla: al MINEDU a veces
                    # le faltó copiar la lista, como en I948)
                    break
                # Un borde vertical entre las dos celdas = son columnas distintas de una tabla (ej. "Nivel de
                # peligro" y "Nivel de vulnerabilidad" en el 18.2): cada una es su propio campo. Sin borde,
                # es un mismo espacio de texto que ocupa varias celdas (comentarios, especificaciones).
                if borde_entre(r1, c2):
                    break
                # 15.2: cada columna de fechas (expediente / ejecución física, inicio / término) es un
                # campo aparte, aunque sean celdas libres contiguas.
                if seccion_de(r1) == '15.2':
                    break
                c2 += 1
            # Sin terminar en una columna oculta (J): el campo acaba en la última que se ve.
            while c2 > c1 and oculta(c2) and (r1, c2) not in combinada:
                c2 -= 1
            for r in range(r1, r2 + 1):
                for cc in range(c1, c2 + 1):
                    usadas.add((r, cc))
            # Columnas ocultas del formato (B, J): no se ven ni se llenan.
            if all(oculta(cc) for cc in range(c1, c2 + 1)):
                continue
            sec = seccion_de(r1)
            columna = encabezado_completo(r1, c1, c2) or encabezado_arriba(r1, c1, c2)
            if sec == '15.2' and 16 <= c1 <= 19:
                columna = CRONOGRAMA_15_2[c1]
            # Numerales lado a lado en las mismas filas (4.2 | 4.3, 5.1 | 5.2): cada uno es dueño de sus columnas
            # y el rótulo de un campo no se busca en el bloque del otro (L107 no es «Distrito», que es del 5.1).
            desde, hasta = 2, 17
            if sec in LADO_A_LADO:
                corte, derecha, mismas_filas = LADO_A_LADO[sec]
                if c1 >= corte:
                    sec = derecha
                    if not mismas_filas:
                        desde = corte
                        # «(Sí/No)» solo dice cómo se responde: la pregunta es el encabezado de la columna de
                        # rótulos del cuadro lateral (8.3: «Zona(s) afectada(s) en el local educativo»). Sin ella
                        # la IA respondía si la zona existe («cerco perimétrico (existe, se reemplaza)»).
                        if c1 > corte and re.fullmatch(r'\(.*\)', (columna or '').strip()):
                            for rr in range(r1 - 1, max(r1 - 40, 1), -1):
                                a, b = combinada.get((rr, c1), (rr, c1, 0, 0))[:2]
                                v = ws.cell(a, b).value
                                if not (isinstance(v, str) and texto(v) == columna.strip()):
                                    continue
                                a, b = combinada.get((rr, corte), (rr, corte, 0, 0))[:2]
                                v = ws.cell(a, b).value
                                if isinstance(v, str) and not es_formula(v) and texto(v):
                                    columna = f'{texto(v)} · {columna}'
                                break
                elif not mismas_filas:
                    hasta = corte - 1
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
                'etiqueta': etiqueta_izquierda(r1, c1, desde),
                'columna': columna,
                'fila_texto': texto_fila(r1, c1, c2, desde, hasta),
                'ejemplo': texto(c.value) if c.value is not None else '',
                'validacion': validacion_de(celda),
            })

    # Una casilla de verdad está enmarcada. Las celdas libres sin recuadro son relleno del formato
    # (filas en blanco entre tablas, junto a "Notas:", a la derecha de un cuadro). Se repite hasta que
    # no cambie: un relleno no sostiene a otro.
    while True:
        celdas = {(r, cc) for x in campos for r in range(x['fila'], x['filaFin'] + 1)
                  for cc in range(x['col'], x['colFin'] + 1)}
        quedan = [x for x in campos if enmarcado(x['fila'], x['col'], x['filaFin'], x['colFin'], celdas)]
        if len(quedan) == len(campos):
            break
        campos = quedan

    # Cuadro de texto que especifica la opción de la fila de arriba (14.1: F520 debajo de «Otros supuestos
    # asumidos (Especificar)»): sin rótulo propio, la IA lo llenaba con cualquier frase del numeral.
    for x in campos:
        if x['validacion'] or x['etiqueta'] != x['fila_texto'] and x['fila_texto']:
            continue
        for cc in range(max(x['col'] - 1, 2), x['colFin'] + 2):
            a, b = combinada.get((x['fila'] - 1, cc), (x['fila'] - 1, cc, 0, 0))[:2]
            v = ws.cell(a, b).value
            t = texto(v) if isinstance(v, str) and not es_formula(v) else ''
            # La fila de arriba no puede ser la de encabezados de la tabla (varios textos en la fila): el
            # «(Especificar)» de 8.3 encabeza la columna «año de ocurrencia» de H339 a H357.
            textos_arriba = sum(1 for k in range(2, 18) if isinstance(ws.cell(x['fila'] - 1, k).value, str)
                                and texto(ws.cell(x['fila'] - 1, k).value))
            if t and re.search(r'especifi', t, re.I) and textos_arriba < 3:
                x['fila_texto'] = f"{x['fila_texto']} · especificación de «{t}»" if x['fila_texto'] else f'especificación de «{t}»'
                x['etiqueta'] = t
                break

    # Celdas de ajuste fuera de las columnas de la ficha: libres, vacías y leídas por una fórmula de la hoja
    # (16.1: «Corrección por redondeo» en U765, U775 y U788, que K765 = ROUND(I765*K764,2)+U765 suma al IGV
    # y que el control vecino pide con «Ingresar diferencia»). Son campos de ajuste: no se le piden a la IA
    # (ningún documento los trae), pero la revisión y el ajuste asistido los usan para cuadrar un control.
    leidas = set()
    for fila_ws in ws.iter_rows(min_row=1, max_row=1082):
        for c in fila_ws:
            if es_formula(c.value):
                # Solo referencias a esta hoja: lo que va después de «!» es de otra.
                for m in re.finditer(r"(?<![A-Za-z!'$])\$?([A-Z]{1,2})\$?(\d+)(?![\d(])", str(c.value)):
                    leidas.add(f'{m.group(1)}{m.group(2)}')
    ocupadas = {(r, cc) for x in campos for r in range(x['fila'], x['filaFin'] + 1) for cc in range(x['col'], x['colFin'] + 1)}
    for fila_ws in ws.iter_rows(min_row=1, max_row=1082, min_col=ULTIMA_COL + 1, max_col=min(ws.max_column, 40)):
        for c in fila_ws:
            if c.protection.locked or c.value is not None or (c.row, c.column) in ocupadas or (c.row, c.column) in combinada:
                continue
            if c.coordinate not in leidas or oculta(c.column):
                continue
            sec = seccion_de(c.row)
            et = etiqueta_izquierda(c.row, c.column)
            if not sec or not et:
                continue
            campos.append({
                'id': c.coordinate, 'celda': c.coordinate, 'rango': c.coordinate,
                'fila': c.row, 'col': c.column, 'filaFin': c.row, 'colFin': c.column,
                'seccion': sec, 'etiqueta': et, 'columna': '', 'fila_texto': texto_fila(c.row, c.column, c.column),
                'ejemplo': '',
                'validacion': {'tipo': 'numero', 'detalle': 'Número (puede ser negativo): la diferencia que pide el control'},
                'ajuste': True,
            })

    # Filas de grupo dentro de una tabla (8.2.4: "AMBIENTES BÁSICOS DEL NIVEL INICIAL", "… PRIMARIA"…): las
    # filas que siguen se repiten en cada grupo (Sala de Usos Múltiples) y la IA no distinguía la de un nivel
    # de la de otro. En los numerales con campos así, la fila de cada campo lleva delante el título de su grupo
    # ("grupo" y "grupoCelda": el motor no deja que una misma línea del documento llene dos grupos).
    con_campo = {x['fila'] for x in campos}

    def grupo_de(x):
        base = seccion_de(x['fila'])
        for rr in range(x['fila'] - 1, max(x['fila'] - 40, 0), -1):
            if seccion_de(rr) != base:
                return None
            if rr in con_campo:
                continue
            for cc in range(2, x['col']):
                a, b = combinada.get((rr, cc), (rr, cc, rr, cc))[:2]
                v = ws.cell(a, b).value
                if isinstance(v, str) and not es_formula(v) and texto(v):
                    return texto(v)[:90], f'{get_column_letter(b)}{a}'
        return None

    parecidos = {}
    for x in campos:
        parecidos.setdefault((x['seccion'], x['etiqueta'], x['columna'], x['fila_texto']), []).append(x)
    con_grupos = {k[0] for k, g in parecidos.items()
                  if len(g) > 1 and len({t[0] for t in (grupo_de(x) for x in g) if t}) > 1}
    for x in campos:
        if x['seccion'] in con_grupos:
            t = grupo_de(x)
            if t:
                x['fila_texto'] = f"{t[0]} · {x['fila_texto']}"[:220] if x['fila_texto'] else t[0]
                x['grupo'], x['grupoCelda'] = t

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
