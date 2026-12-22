"""Verificación SIN IA del caso Ganado vacuno – Chontabamba (no llama a la app ni a ningún proveedor).

  1. Los ids de esperado.json existen en la plantilla fte-adp (campos.json, anexos.json, plantilla.json) y los
     valores de las celdas con lista respetan sus opciones.
  2. Cada valor de «celdas» aparece en algún documento del caso, leído con las librerías (la imagen 06 y el PDF
     escaneado 07 no tienen texto: se toman las cadenas con que el generador los dibuja; hay que mirarlos a la vista).
     Los que salgan «sin respaldo literal» hay que revisarlos a mano (pdftotext parte las celdas de las tablas).
  3. Las sumas de presupuesto, Anexo 02, cronogramas, padrón y parámetros productivos cuadran entre documentos.

Uso:  python pruebas/fte-adp/verificar_caso_chontabamba.py   (necesita las librerías del generador y pdftotext)
"""
import json, sys
from pathlib import Path

print('== 1. ids y listas de esperado.json contra la plantilla')
R = str(Path(__file__).resolve().parents[2]) + '/'
T=R+'conocimiento/plantillas/fte-adp/'
e=json.load(open(R+'pruebas/fte-adp/caso-chontabamba/esperado.json'))
campos={}
cj=json.load(open(T+'campos.json'))
cl=cj if isinstance(cj,list) else cj.get('campos',cj)
for c in cl:
    campos[c.get('id') or c['celda']]=c
for h in json.load(open(T+'anexos.json'))['hojas']:
    for c in h['campos']:
        campos[c['id']]=c
print('campos de la plantilla:',len(campos))
for grupo in ('celdas','conflictos','prohibidos'):
    falt=[k for k in e[grupo] if k not in campos]
    print(grupo,len(e[grupo]),'no existen:',falt[:40], len(falt))
falt=[k for k in e['vacias'] if k not in campos]
print('vacias',len(e['vacias']),'no existen:',len(falt), falt[:80])
pl=json.load(open(T+'plantilla.json'))
ctr={c['id'] for c in pl['llenado']['controles']}
print('controles',list(e['controles']), 'no existen:',[k for k in e['controles'] if k not in ctr])
# finales: deben ser celdas del formato (no necesariamente campos)
print('finales que SI son campos (raro):',[k for k in e['final'] if k in campos][:20])
# listas
def norm(x): return ' '.join(str(x).split()).lower()
mal=[]
for k,v in e['celdas'].items():
    val=(campos[k].get('validacion') or {}) if k in campos else {}
    if val.get('tipo')=='lista' and val.get('valores'):
        ops=[norm(o) for o in val['valores']]
        prim=v[0] if isinstance(v,list) else v
        if isinstance(prim,dict): mal.append((k,'cont en lista',v)); continue
        if prim is True: prim='VERDADERO'
        if norm(prim) not in ops and str(prim) not in [str(o) for o in val['valores']]:
            mal.append((k,prim,val['valores'][:8]))
print('fuera de lista:',len(mal))
for m in mal[:40]: print('  ',m)
# longitudes maximas
for k,v in e['celdas'].items():
    val=(campos[k].get('validacion') or {}) if k in campos else {}
    if val.get('tipo') not in (None,'lista'): pass
tipos={}
for c in campos.values():
    t=(c.get('validacion') or {}).get('tipo'); tipos[t]=tipos.get(t,0)+1
print(tipos)

print('== 2. cada valor esperado está en los documentos')
import csv, json, re, subprocess, sys, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parents[2]
C = R / 'pruebas/fte-adp/caso-chontabamba'
sys.path.insert(0, str(R / 'pruebas/fte-adp'))
import generar_caso_chontabamba as g
import openpyxl
from docx import Document
from pptx import Presentation

def clave(v):
    s = unicodedata.normalize('NFD', str(v)); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return ' '.join(s.lower().split())

textos, numeros = {}, set()
A = g.ARCHIVOS
d = Document(C / A[1]); t = [p.text for p in d.paragraphs]
for tb in d.tables:
    for row in tb.rows: t += [c.text for c in row.cells]
textos[1] = '\n'.join(t)
textos[2] = subprocess.run(['pdftotext', '-layout', str(C / A[2]), '-'], capture_output=True, text=True).stdout
wb = openpyxl.load_workbook(C / A[3]); t = []
for ws in wb:
    for row in ws.iter_rows(values_only=True):
        for v in row:
            if v is None: continue
            if isinstance(v, (int, float)): numeros.add(round(float(v), 6))
            t.append(str(v))
textos[3] = '\n'.join(t)
textos[4] = (C / A[4]).read_text(encoding='utf-8-sig')
pr = Presentation(C / A[5]); t = []
for sl in pr.slides:
    for sh in sl.shapes:
        if sh.has_text_frame: t.append(sh.text_frame.text)
        if getattr(sh, 'has_table', False) and sh.has_table:
            for row in sh.table.rows: t += [c.text for c in row.cells]
textos[5] = '\n'.join(t)
# imagen y escaneado: sin capa de texto; su contenido es el que dibuja el generador (comprobado a la vista)
textos[6] = '\n'.join(f'{a} {b}' for a, b in g.EXPOSICION + g.VULNERABILIDAD)
textos[7] = '\n'.join(l for p in g.paginas_escaneadas() for l in p)
textos[8] = (C / A[8]).read_text(encoding='utf-8')
assert len(subprocess.run(['pdftotext', str(C / A[7]), '-'], capture_output=True, text=True).stdout.strip()) == 0, 'el escaneado tiene capa de texto'
for k, v in textos.items(): print(k, A[k][:40], len(v), 'caracteres')
todo = clave('\n'.join(textos.values()))
# pdftotext parte las celdas en líneas: versión sin saltos
for tx in textos.values():
    for m in re.finditer(r'(?<![\w.,])\d{1,3}(?:[ ,]\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?', tx):
        try: numeros.add(round(float(m.group().replace(' ', '').replace(',', '')), 6))
        except ValueError: pass
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s?%', tx):
        numeros.add(round(float(m.group(1)) / 100, 6))

MARCAS = {'verdadero', 'si', 'no'}
def aparece(v):
    if isinstance(v, list): return any(aparece(x) for x in v)
    if isinstance(v, dict): return clave(v['~']) in todo
    if isinstance(v, bool): return 'marca'
    if isinstance(v, (int, float)): return round(float(v), 6) in numeros
    if clave(v) in MARCAS: return clave(v) in todo or 'marca'
    if re.fullmatch(r'\d+(\.\d+)?', str(v)) and round(float(v), 6) in numeros: return True
    return clave(v) in todo

e = json.load(open(C / 'esperado.json'))
falta = [(k, v) for k, v in e['celdas'].items() if not aparece(v)]
print('celdas:', len(e['celdas']), '· sin respaldo literal en los documentos:', len(falta))
for k, v in falta: print('  ', k, json.dumps(v, ensure_ascii=False)[:150])
# conflictos: las dos opciones están, y en documentos distintos
for k, (a, b) in e['conflictos'].items():
    da = [n for n, tx in textos.items() if re.search(rf'(?<!\d){re.escape(f"{a:,}".replace(",", " "))}(?!\d)|(?<!\d){a}(?!\d)', tx)]
    db = [n for n, tx in textos.items() if re.search(rf'(?<!\d){re.escape(f"{b:,}".replace(",", " "))}(?!\d)|(?<!\d){b}(?!\d)', tx)]
    print('conflicto', k, a, 'en', da, '|', b, 'en', db)
# fe de erratas: el valor errado está en el documento original y el correcto en la fe de erratas
print('erratas: 5 600 en 03:', '5600' in textos[3], '· 6 500 en 08:', '6 500' in textos[8], '· 84 en 02:', bool(re.search(r'\b84\b', textos[2])), '· 48 en 08:', ' 48 ' in textos[8])
# datos ausentes: no aparecen
print('ausentes: correo', '@' in ''.join(textos[k] for k in (1, 2, 3, 4, 5, 7)), '· coordenadas', bool(re.search(r'\d+°\s?\d+|latitud', todo)), '· temperatura promedio con cifra', bool(re.search(r'temperatura promedio[^.\n]{0,40}\d+ ?°c', todo)))
# dato solo en la imagen: los niveles de exposición no están en los documentos con texto
solo = clave('\n'.join(textos[k] for k in (1, 2, 3, 4, 5, 8)))
print('exposición/vulnerabilidad fuera de la imagen:', [f for f, _ in g.VULNERABILIDAD if clave(f) in solo], 'nivel de exposición' in solo)
print('fuente de financiamiento fuera del escaneado:', 'recursos ordinarios' in solo, '· aporte de beneficiarios fuera del escaneado:', '54 000' in solo or '54,000' in solo or '54000' in solo)

print('== 3. sumas entre documentos')
import csv, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; C = R / 'pruebas/fte-adp/caso-chontabamba'
import openpyxl
wb = openpyxl.load_workbook(C / '03_Presupuesto_Metas_Cronogramas_OyM.xlsx')
print(wb.sheetnames)
def filas(n): return [list(r) for r in wb[n].iter_rows(min_row=4, values_only=True)]
P = filas('Presupuesto')
acc = [r for r in P[1:] if r[0] in ('Infraestructura y equipos', 'Intangibles') and isinstance(r[5], (int, float))]
d_t = sum(r[5] for r in acc if r[0].startswith('Infra')); d_i = sum(r[5] for r in acc if r[0] == 'Intangibles')
prod = [(r[1], r[3] * r[4], r[5]) for r in acc if r[3] * r[4] != r[5]]
print('acciones', len(acc), 'directo tangibles', d_t, 'intangibles', d_i, 'suma', d_t + d_i)
print('filas donde cantidad×unitario ≠ directo (solo debe ser el kit, por la errata):', prod)
r = {x[0]: x for x in P if x[0]}
sub, gg, ut, igv, ind, blo = (r[k] for k in ('Subtotal de costo directo', 'Gastos generales', 'Utilidad', 'Impuesto general a las ventas (IGV)', 'Subtotal de costos indirectos', 'Costo total del bloque'))
assert (sub[1], sub[2], sub[3]) == (d_t, d_i, d_t + d_i)
for j in (1, 2, 3):
    assert gg[j] + ut[j] + igv[j] == ind[j] and sub[j] + ind[j] == blo[j], j
otros = [r[k][1] for k in ('Gestión del proyecto', 'Expediente técnico', 'Supervisión', 'Liquidación')]
assert sum(otros) == r['Subtotal de otros costos'][1]
total = r['COSTO TOTAL DE INVERSIÓN'][1]
assert blo[3] + sum(otros) == total
print('bloques', blo[1], blo[2], 'indirectos', ind[3], 'otros', sum(otros), 'TOTAL', total, '| utilidad', ut[1:4])
print('estructura %', round(100 * sub[3] / total, 3), round(100 * ind[3] / total, 3), round(100 * sum(otros) / total, 3), '| UIT', round(total / 5500, 1), '| por productor', sub[3] / 300, '<=', 8250)
# Anexo 02
A = {x[0]: x[1] for x in filas('Anexo 02')[1:] if x[0]}
comp = [v for k, v in A.items() if k.startswith('Componente')]
assert sum(comp) == A['Total de costos directos (A)'] == sub[3]
assert A['Gastos generales'] + A['Utilidad'] + A['Impuesto general a las ventas (IGV)'] == A['Total de costos indirectos (B)'] == ind[3]
assert A['Otros costos (C)'] == sum(otros) and A['Costo total de inversión (A) + (B) + (C)'] == total
print('anexo 02 OK', comp)
# cronograma financiero
F = filas('Cronograma financiero'); cab = F[0]; cuerpo = [x for x in F[1:] if x[0] and isinstance(x[7], (int, float))]
tot = [x for x in cuerpo if x[0] == 'Total por trimestre'][0]; det = [x for x in cuerpo if x[0] != 'Total por trimestre']
for x in det: assert sum(v or 0 for v in x[1:7]) == x[7], x
for j in range(1, 8): assert sum((x[j] or 0) for x in det) == tot[j], j
assert tot[7] == total
print('cronograma financiero OK: filas', len(det), 'trimestres', tot[1:7], 'total', tot[7])
# cada acción del cronograma = directo + parte de indirectos del bloque
for a in acc:
    blq = 1 if a[0].startswith('Infra') else 2
    esperado = a[5] + a[5] * ind[blq] / sub[blq]
    fila = [x for x in det if x[0] == a[1]][0]
    assert abs(fila[7] - esperado) < 1e-6, (a[1], fila[7], esperado)
print('costo con indirectos de cada acción OK; módulos con indirectos / total %:', round(100 * [x for x in det if x[0] == 'Módulos demostrativos'][0][7] / total, 2))
# cronograma físico: cada fila suma 100 %, y financiero = % × total de la acción
Fi = filas('Cronograma físico'); 
for x in Fi[1:]:
    if not x[0] or not isinstance(x[7], (int, float)): continue
    assert abs(sum(v or 0 for v in x[1:7]) - 1) < 1e-9, x
    fin = [y for y in det if y[0] == x[0]][0]
    for j in range(1, 7): assert abs((x[j] or 0) * fin[7] - (fin[j] or 0)) < 1e-6, (x[0], j)
print('cronograma físico OK (cada acción 100 % y coherente con el financiero)')
# metas físicas vs presupuesto (cantidad o metros)
M = {x[2]: x for x in filas('Metas físicas')[1:] if x[2] and isinstance(x[5], (int, float))}
for a in acc:
    m = M[a[1]]; assert a[3] == (m[6] if m[6] not in ('', None) else m[5]), a[1]
print('metas físicas OK:', len(M), 'metas;', [(k, v[5], v[6]) for k, v in M.items() if v[6] not in ('', None)])
# O&M
O = {x[1]: x for x in filas('OyM')[1:] if x[1]}
print('O&M sin', sum(x[2] for x in O.values()), 'con', sum(x[3] for x in O.values()), [x for x in filas('OyM') if x[0] == 'Total'])
# CSV
rows = list(csv.reader(open(C / '04_Parametros_productivos_hato_vacuno.csv', encoding='utf-8-sig')))
c = {x[0]: x for x in rows}
def n(v): return float(str(v).rstrip('%')) / (100 if str(v).endswith('%') else 1)
for col in (2, 3):
    prod_, cab_, saca, costo, precio = (n(c[k][col]) for k in ('Productores pecuarios', 'Cabezas por productor', 'Porcentaje de saca a venta', 'Costo de producción', 'Precio de venta en vivo'))
    vbp, ct = prod_ * cab_ * saca * precio, prod_ * cab_ * costo
    assert abs(vbp - n(c['Valor bruto de la producción'][col])) < 1 and abs(ct - n(c['Costo total'][col])) < 1 and abs(vbp - ct - n(c['Valor neto de la producción'][col])) < 1
    assert prod_ * cab_ == n(c['Hato total del distrito (referencial)'][col])
inc = n(c['Valor neto de la producción'][3]) - n(c['Valor neto de la producción'][2])
assert inc == n(c['Valor neto de la producción incremental (beneficio directo)'][3])
print('CSV OK: VNP sin', c['Valor neto de la producción'][2], 'con', c['Valor neto de la producción'][3], 'incremental', inc)
# padrón: productores por centro poblado en el DOCX
from docx import Document
d = Document(C / '01_Informe_Tecnico_Formulacion_Ganado_Vacuno_Chontabamba.docx')
t = [tb for tb in d.tables if 'Centro poblado' in [x.text for x in tb.rows[0].cells]][0]
f = [[x.text for x in r.cells] for r in t.rows[1:]]
num = lambda s: int(s.replace(' ', ''))
assert sum(num(x[5]) for x in f[:-1]) == num(f[-1][5]) == 300 and sum(num(x[6]) for x in f[:-1]) == num(f[-1][6]) and sum(num(x[7]) for x in f[:-1]) == num(f[-1][7])
print('padrón DOCX OK:', [(x[4], x[5]) for x in f])
# prohibidos que chocan con lo esperado
e = json.load(open(C / 'esperado.json'))
def lista(v): return v if isinstance(v, list) else [v]
def ig(a, b):
    if isinstance(a, dict) or isinstance(b, dict): return False
    try: return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError): return str(a).strip().lower() == str(b).strip().lower()
ch = [(k, e['celdas'][k], v) for k, v in e['prohibidos'].items() if k in e['celdas'] and any(ig(a, b) for a in lista(v) for b in lista(e['celdas'][k]))]
print('prohibidos que chocan con lo esperado:', ch)
print('final', len(e['final']), 'final_sin_verificar', len(e['final_sin_verificar']), '| vacías ∩ celdas', len(set(e['vacias']) & set(e['celdas'])), '| vacías ∩ conflictos', len(set(e['vacias']) & set(e['conflictos'])))
