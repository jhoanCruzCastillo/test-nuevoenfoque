"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la única hoja
  secciones.json  numerales del formato (1 a 10.2) y sus filas
  anexos.json     vacío: el formato no tiene hojas anexas
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

Este formato no tiene instructivo aparte: indicaciones.md reúne las notas del propio formato, la Directiva N° 001-2019-EF/63.01, el
Reglamento y los Lineamientos de IOARR del MEF, y dice de dónde sale cada indicación.

Uso:  python -I generar.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

SALIDA = Path(__file__).resolve().parent


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


G = _modulo('generar_5a_para_5b', SALIDA.parent / 'fmt-5a' / 'generar.py')
B = _modulo('preparar_5b', SALIDA / 'preparar_base.py')
C, uno, cuadro, FUENTES, X = G.C, G.uno, G.cuadro, G.FUENTES, G.X
F, c = B.F, B.c
MODOS = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – asociación público privada', 'Administración indirecta – obras por impuestos',
         'Administración indirecta – núcleo ejecutor']


def campos_de():
    out = [uno('1', B.NOMBRE, 'Nombre de la idea de IOARR (agregado y simplificado)')]
    out += [uno('2', f'D{r}', n) for r, n in zip(B.CADENA, ('Función', 'División funcional', 'Grupo funcional', 'Sector responsable'))]
    for k, b in enumerate(B.BLOQUE):
        s, i = f'Servicio {k + 1}', f'Indicador de brecha {k + 1}'
        out += [uno('3', f'G{b}', f'{s}: servicio público con brecha'), uno('3', f'H{b + 2}', f'{i}: nombre'), uno('3', f'F{b + 4}', f'{i}: unidad de medida'), uno('3', f'H{b + 4}', f'{i}: espacio geográfico'),
                uno('3', f'J{b + 4}', f'{i}: año', 'n'), uno('3', f'L{b + 4}', f'{i}: valor', 'n'), uno('3', f'H{b + 6}', f'{i}: contribución al cierre de la brecha (valor)', 'n')]
    for sec, de in (('4', 'Unidad Formuladora (UF)'), ('5', 'Unidad Ejecutora de Inversiones (UEI)'), ('6', 'Unidad Ejecutora (UE) presupuestal')):
        out += [uno(sec, f'D{r}', f'{de}: {n}') for r, n in zip(B.ORGANOS[sec], ('sector', 'entidad', 'nombre', 'responsable (persona)'))]
    out += [uno('7', B.UPS, 'Nombre genérico de las unidades productoras')] + cuadro('7', B.LUG, 'Localización', 'B C D', ('Departamento', 'Provincia', 'Distrito'))
    out += cuadro('8', B.TIP, 'IOARR', 'B E', ('Tipo de IOARR', 'Costo referencial de la inversión (S/)'), 'tn')
    for sec, filas, nombres, que in (('9', B.MOD, MODOS, 'Modalidad de ejecución'), ('10', B.FTE, FUENTES, 'Fuente de financiamiento')):
        out += [uno(sec, f'E{r}', f'{que}: {n}', 't', X) for r, n in zip(filas, nombres)]
    q = '¿Una de las IOARR se financia total o parcialmente con recursos por operaciones oficiales de crédito?'
    out += [uno('10.1', B.SI_CREDITO, f'{q} SÍ', 't', X), uno('10.1', B.NO_CREDITO, f'{q} NO', 't', X)]
    return out + cuadro('10.2', B.UFS, 'UF que registrará el Formato 07-C', 'B E', ('Entidad', 'Nombre de la Unidad Formuladora'))


# Primera fila de cada numeral en el formato oficial.
INICIO = {'1': 7, '2': 10, '3': 18, '4': 29, '5': 37, '6': 45, '7': 52, '8': 63, '9': 71, '10': 81, '10.1': 90, '10.2': 97}
FIN = B.UFS[-1]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = C.Base(SALIDA / 'base.xlsx')
    ws = base.wb[B.P]
    # los numerales y su texto: igual que en el 05-A
    texto = (SALIDA / 'indicaciones.md').read_text(encoding='utf-8')
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    trozos = re.findall(r'^# (\d+(?:\.\d)?) (.+)\n([\s\S]*?)(?=^# |\Z)', texto, re.M)
    ids = [t[0] for t in trozos]
    assert ids == list(INICIO), set(ids) ^ set(INICIO)
    secs = []
    for i, (nid, titulo, cuerpo) in enumerate(trozos):
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{cuerpo.strip()}\n', encoding='utf-8', newline='\n')
        sig = next((x for x in ids[i + 1:] if not x.startswith(nid + '.')), None)  # un numeral contiene a sus subnumerales
        secs.append({'id': nid, 'titulo': titulo, 'padre': C.padre_de(nid, set(ids)), 'archivo': archivo, 'caracteres': len(cuerpo.strip()), 'filaIni': F(INICIO[nid]), 'filaFin': F(INICIO[sig]) - 1 if sig else FIN})
    filas_de = {s['id']: (s['filaIni'], s['filaFin']) for s in secs}
    campos = sorted((C.campo(base, ws, *d) for d in campos_de()), key=lambda x: (x['fila'], x['col']))
    vis = [(x['seccion'], x['etiqueta'], x['columna']) for x in campos]
    assert len(set(vis)) == len(vis), [v for v in vis if vis.count(v) > 1][:5]
    for x in campos:
        a, b = filas_de[x['seccion']]
        assert a <= x['fila'] <= b, ('campo fuera de su numeral', x['id'], x['seccion'], a, b)
    debe = {x['celda'] for x in campos}
    assert G.libres_de(ws) == debe, ('celdas de ingreso sin campo', sorted(G.libres_de(ws) ^ debe)[:20])
    for nombre, datos in (('campos.json', campos), ('secciones.json', secs), ('anexos.json', {'catalogos': {}, 'hojas': []})):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(f'campos: {len(campos)}; secciones {len(secs)}')


if __name__ == '__main__':
    main()
