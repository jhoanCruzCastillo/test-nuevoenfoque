"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la hoja principal
  secciones.json  numerales del formato (0 a 15 y B) y sus filas
  anexos.json     la hoja del test de riesgo (la verificación la llena la OPMI: no tiene campos)
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

El instructivo aparte de este formato no está en el proyecto: indicaciones.md reúne las notas del propio formato, la Directiva
N° 001-2019-EF/63.01 y su Anexo N° 10, el Reglamento y la Guía General del MEF, y dice de dónde sale cada indicación.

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


C = _modulo('generar_ciai', SALIDA.parent / 'fte-ciai' / 'generar.py')  # agrega site-packages y trae Base, campo…
B = _modulo('preparar_5a', SALIDA / 'preparar_base.py')
from openpyxl.utils import get_column_letter  # noqa: E402

XLSX = SALIDA / 'base.xlsx'
F, c = B.F, B.c
X = 'Marcar (X)'
ORGANO = ('Nivel de gobierno', 'Sector', 'Entidad', 'Nombre de la unidad orgánica', 'Responsable (persona)')
CADENA = ('Función', 'División funcional', 'Grupo funcional', 'Sector responsable', 'Servicio', 'Tipología de la inversión')
LUGAR = ('Departamento', 'Provincia', 'Distrito', 'Centro poblado')
FACTORES = ['infraestructura', 'equipo', 'mobiliario', 'vehículo', 'terreno', 'intangible', 'infraestructura natural']
OTROS = ['gestión del proyecto', 'expediente técnico', 'supervisión', 'liquidación']
PROGRAMA = ['total de proyectos', 'total de IOARR', 'gestión del programa', 'estudios de base']
RIESGOS = ['Desarrollo del proyecto', 'Construcción', 'Ambiental', 'Licitación', 'Mercado', 'Operacionales', 'Social', 'Administrativos', 'Financiero', 'Otros']
BENEFICIOS = ['Beneficios directos: ahorro o liberación de recursos', 'Beneficios directos: mayor consumo del bien o del servicio', 'Beneficios indirectos', 'Externalidades positivas', 'Intangibles', 'Otros']
DOCUMENTOS = ['Ficha técnica simplificada', 'Ficha técnica estándar', 'Ficha técnica de baja y mediana complejidad', 'Estudio de preinversión a nivel de perfil']
ELABORA = ['administración directa', 'administración indirecta', 'mixta']
MODOS = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – asociación público privada', 'Administración indirecta – obras por impuestos',
         'Administración indirecta – por convenio', 'Administración indirecta – gobierno a gobierno', 'Catálogos electrónicos de acuerdo marco']
FUENTES = ['Recursos ordinarios', 'Recursos directamente recaudados', 'Recursos por operaciones oficiales de crédito', 'Donaciones y transferencias', 'Recursos determinados']
MODALIDAD = ['Recursos de la entidad', 'FIDT u otros', 'Financiamiento del sector del Gobierno Nacional', 'Convenio con gobierno local', 'Convenio con gobierno regional']


def uno(sec, celda, nombre, tipo='t', columna=''):
    return (celda, sec, nombre, columna, tipo)


def marca(sec, ref, nombre):
    return uno(sec, c(ref), nombre, 't', X)


def fila(sec, f, rotulo, columnas, nombres, tipos=''):
    """Una fila de un cuadro: «E H N» con sus nombres; `tipos` da una letra por columna (t si falta)."""
    cs = columnas.split()
    assert len(cs) == len(nombres), (sec, rotulo)
    return [(f'{x}{f}', sec, rotulo, n, tipos[k] if tipos else 't') for k, (x, n) in enumerate(zip(cs, nombres))]


def cuadro(sec, filas, rotulo, columnas, nombres, tipos=''):
    return [x for k, f in enumerate(filas) for x in fila(sec, f, f'{rotulo} {k + 1}', columnas, nombres, tipos)]


def inicio():
    out = [marca('0', 'K8', 'Es un PROYECTO de inversión'), marca('0', 'S8', 'Es un PROGRAMA de inversión'), uno('0', c('J10'), 'Nombre de la idea del proyecto o programa de inversión'),
           uno('0', c('J12'), 'Código de idea (lo genera el Banco de Inversiones)')]
    for r, q in ((21, '¿La UF cuenta con las competencias para la formulación y evaluación?'), (22, '¿El proyecto contribuye a una o más brechas (al cierre de una brecha)?'), (23, '¿El proyecto se vincula a la Política General de Gobierno?'),
                 (24, '¿El proyecto se vincula a los objetivos estratégicos del PEI (un objetivo estratégico)?')):
        out += [marca('1.A', f'M{r}', f'{q} SÍ'), marca('1.A', f'O{r}', f'{q} NO')]
    out += [marca('1.A', 'W21', 'Cuenta con convenio de modelo 1 o 2: SÍ'), marca('1.A', 'Y21', 'Cuenta con convenio de modelo 1 o 2: NO'),
            marca('1.A', 'AF21', 'Cuenta con dispositivo legal que habilita la competencia: SÍ'), marca('1.A', 'AH21', 'Cuenta con dispositivo legal que habilita la competencia: NO'),
            marca('1.B', 'D29', '¿Se utilizará la metodología BIM? SÍ'), marca('1.B', 'F29', '¿Se utilizará la metodología BIM? NO'), marca('1.B', 'D32', 'Fase con BIM: formulación y evaluación'),
            marca('1.B', 'F32', 'Fase con BIM: ejecución'), marca('1.B', 'H32', 'Fase con BIM: funcionamiento'),
            marca('1.C', 'D37', 'Enfoque: PI (proyecto de inversión)'), marca('1.C', 'J37', 'Enfoque: PRED (proyecto de inversión para redes de servicio)'), marca('1.C', 'R37', 'Enfoque: PMP (proyecto de inversión multipropósito)'),
            uno('1.C', c('D39'), 'Tipología PMP'),
            uno('1.D', c('D44'), 'Convenio: tipo (modelo)'), uno('1.D', c('H44'), 'Convenio: número'), uno('1.D', c('M44'), 'Convenio: fecha de término', 'f'),
            uno('1.E', c('C50'), 'Dispositivo legal: número'), uno('1.E', c('F50'), 'Dispositivo legal: nombre'), uno('1.E', c('K50'), 'Dispositivo legal: fecha', 'f'),
            marca('1.E', 'R49', 'Competencia que habilita el dispositivo: PI'), marca('1.E', 'AB49', 'Competencia que habilita el dispositivo: PRED'), marca('1.E', 'AK49', 'Competencia que habilita el dispositivo: PMP'),
            uno('1.E', c('P51'), 'Dispositivo legal: tipología PMP'), uno('1.E', c('P53'), 'Dispositivo legal: función'), uno('1.E', c('AA53'), 'Dispositivo legal: división funcional'),
            uno('1.E', c('AE53'), 'Dispositivo legal: grupo funcional'), uno('1.E', c('AL53'), 'Dispositivo legal: servicio'), uno('1.E', c('AN53'), 'Dispositivo legal: tipología')]
    for sec, ini, de in (('2.1', 59, 'OPMI'), ('2.2', 66, 'Unidad Formuladora (UF)'), ('2.3', 78, 'Unidad Ejecutora de Inversiones (UEI)')):
        out += [uno(sec, c(f'J{ini + k}'), f'{de}: {n[0].lower()}{n[1:]}') for k, n in enumerate(ORGANO)]
    out += cuadro('2.2.1', B.UFS, 'UF secundaria', 'B E G N AA', ORGANO) + cuadro('2.3.1', B.UEIS, 'UEI secundaria', 'B E G N AA', ORGANO)
    out += [uno('2.4', c(f'J{90 + k}'), f'Unidad Ejecutora (UE) presupuestal: {n}') for k, n in enumerate(('entidad', 'código', 'nombre'))]
    out += cuadro('2.4.1', B.UES, 'UE secundaria', 'B J Q', ('Entidad', 'Código de la UE', 'Nombre de la UE'))
    out += [uno('3', c(f'F{101 + k}'), n) for k, n in enumerate(CADENA)]
    for k in range(B.SERVICIOS):
        out += [uno('3', c('F108', k), f'Servicio adicional {k + 1}: grupo funcional'), uno('3', c('F109', k), f'Servicio adicional {k + 1}: servicio')]
    return out + cuadro('3.9', B.FUN2, 'Responsabilidad funcional secundaria', 'B F M X AD AM', CADENA)


def identificacion():
    n = 'Naturaleza de intervención: '
    out = [marca('4.1', 'H118', n + 'ampliación'), marca('4.1', 'K118', n + 'recuperación'), marca('4.1', 'R118', n + 'mejoramiento y ampliación'), marca('4.1', 'V118', n + 'creación'), marca('4.1', 'AA118', n + 'mejoramiento')]
    out += cuadro('4.2', B.AREA, 'Área de influencia', 'E H N W AC', (*LUGAR, 'Coordenada latitud/longitud'))
    out += [uno('4.2', c('E128'), 'Área de influencia fuera del Perú: país'), uno('4.2', c('J128'), 'Área de influencia fuera del Perú: ciudad')]
    out += cuadro('4.3', B.UP, 'Unidad productora', 'B F S W AD AL AM AO', ('Código de la UP', 'Nombre de la UP', 'Tipo de UP', *LUGAR, 'Coordenada latitud/longitud'))
    out += cuadro('4.3', B.UPX, 'Unidad productora fuera del Perú', 'B S W AC', ('Nombre de la UP', 'Tipo de UP', 'País', 'Ciudad'))
    out += cuadro('4.3.1', B.ANP, 'UP en área natural protegida', 'B F', ('Nombre de la UP', 'ANP o zona de amortiguamiento')) + cuadro('4.3.1', B.ECO, 'UP en ecosistema', 'B F', ('Nombre de la UP', 'Denominación del ecosistema'))
    out += cuadro('4.3.1', B.PEL, 'UP en zona de peligro', 'B F', ('Nombre de la UP', 'Peligro'))
    pob = ('Descripción', 'Unidad de medida', 'Cantidad', 'Año', *LUGAR)
    return out + cuadro('4.4', B.DIR, 'Población directa', 'B G H J K P V AA', pob, 'ttnntttt') + cuadro('4.4', B.IND, 'Población indirecta', 'B G H J K P V AA', pob, 'ttnntttt')


def sustento():
    out = cuadro('5', B.BRE, 'Indicador de brecha', 'B F O R V AA', ('Servicio', 'Nombre del indicador de brecha', 'Tipo (calidad o cobertura)', 'Valor actual de la brecha', 'Unidad de medida', 'Contribución del proyecto al cierre'), 'tttntn')
    out += cuadro('6', B.PLA, 'Alineamiento', 'B G R AA', ('Eje de la Política General de Gobierno', 'Lineamiento de la Política General de Gobierno', 'Objetivo estratégico institucional (PEI)', 'Acción estratégica institucional (PEI)'))
    out += cuadro('7.1', B.HIP, 'Hipótesis', 'B F', ('Hipótesis del problema', 'Descripción')) + [uno('7.2', f'B{r}', f'Alternativa de solución {k + 1}') for k, r in enumerate(B.ALT)]
    for sec, filas, nombres in (('8.1', [*B.FACTOR, *B.OTROS], FACTORES + OTROS), ('8.2', B.PROG, PROGRAMA)):
        out += [uno(sec, f'J{r}', f'Costo {"del programa" if sec == "8.2" else "del proyecto"}: {n}', 'n', 'Costo referencial (S/)') for r, n in zip(filas, nombres)]
    q = '¿La entidad que hace la inversión, con su unidad ejecutora, asumirá también el financiamiento de la operación y mantenimiento?'
    out += [marca('9', 'M247', f'{q} SÍ'), marca('9', 'O247', f'{q} NO')]
    e = ('Código de la entidad', 'Nombre de la entidad', 'Descripción adicional')
    out += fila('9.1', F(253), 'Operación y mantenimiento: entidad principal', 'E H R', e) + cuadro('9.1', B.ENT2, 'Operación y mantenimiento: entidad secundaria', 'B F L', e)
    out += fila('9.1', F(261), 'Operación y mantenimiento: unidad ejecutora', 'E J', ('Código', 'Nombre')) + cuadro('9.1', B.UE2, 'Operación y mantenimiento: unidad ejecutora secundaria', 'B F', ('Código', 'Nombre'))
    out.append(uno('9.1', c('E268'), 'Operación y mantenimiento: entidad privada (JASS, junta de usuarios…)'))
    for sec, filas, nombres, que in (('10.1', B.RIE, RIESGOS, 'Riesgo'), ('10.2', B.BEN, BENEFICIOS, 'Beneficio')):
        out += [x for r, n in zip(filas, nombres) for x in (uno(sec, f'B{r}', f'{que}: {n}', 't', X), uno(sec, f'G{r}', f'{que}: {n}', 't', 'Descripción'))]
    for sec, filas, nombres, que in (('11.2', B.DOC, DOCUMENTOS, 'Documento técnico'), ('11.4', B.ELA, ELABORA, 'Elaboración del documento técnico'), ('12', B.MOD, MODOS, 'Modalidad de ejecución'),
                                     ('13', B.FTE, FUENTES, 'Fuente de financiamiento'), ('14', B.FIN, MODALIDAD, 'Modalidad de financiamiento')):
        out += [uno(sec, f'D{r}', f'{que}: {n}', 't', X) for r, n in zip(filas, nombres)]
    return out + [uno('11.3', c('H320'), 'Costo aproximado del estudio de preinversión o ficha técnica (S/)', 'n'), uno('B.1', c('H376'), 'Costo actualizado de elaboración del documento técnico (S/)', 'n'),
                  uno('B.1', c('H379'), 'Elaboración del documento técnico: fecha de inicio', 'f'), uno('B.1', c('K379'), 'Elaboración del documento técnico: fecha de fin', 'f')]


# Primera fila de cada numeral en el formato oficial.
INICIO = {'0': 1, '1': 17, '1.A': 19, '1.B': 27, '1.C': 36, '1.D': 42, '1.E': 47, '2': 56, '2.1': 58, '2.2': 65, '2.2.1': 71, '2.3': 77, '2.3.1': 83, '2.4': 89, '2.4.1': 93, '3': 99, '3.9': 112, '4': 116, '4.1': 118,
          '4.2': 120, '4.3': 134, '4.3.1': 155, '4.4': 174, '5': 182, '6': 190, '7': 197, '7.1': 199, '7.2': 204, '8': 209, '8.1': 211, '8.2': 236, '9': 245, '9.1': 250, '10': 272, '10.1': 274, '10.2': 288,
          '11': 299, '11.1': 301, '11.2': 308, '11.3': 320, '11.4': 322, '12': 328, '13': 338, '14': 349, '15': 358, 'B': 371, 'B.1': 374}
FIN = F(388)


def secciones():
    """Un archivo por numeral, y la lista de secciones con sus filas en la base."""
    texto = (SALIDA / 'indicaciones.md').read_text(encoding='utf-8')
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    trozos = re.findall(r'^# (TEST|B(?:\.\d)?|\d+(?:\.[\dA-E]+)*) (.+)\n([\s\S]*?)(?=^# |\Z)', texto, re.M)
    ids = [t[0] for t in trozos]
    assert ids == [*INICIO, 'TEST'], set(ids) ^ set(INICIO)
    out = []
    for i, (nid, titulo, cuerpo) in enumerate(trozos):
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{cuerpo.strip()}\n', encoding='utf-8', newline='\n')
        if nid == 'TEST':
            continue
        sig = next((x for x in ids[i + 1:-1] if not x.startswith(nid + '.')), None)  # un numeral contiene a sus subnumerales
        out.append({'id': nid, 'titulo': titulo, 'padre': C.padre_de(nid, set(ids)), 'archivo': archivo, 'caracteres': len(cuerpo.strip()),
                    'filaIni': F(INICIO[nid]), 'filaFin': F(INICIO[sig]) - 1 if sig else FIN})
    return out


def libres_de(ws):
    tapadas = {f'{get_column_letter(k)}{r}' for m in ws.merged_cells.ranges for r in range(m.min_row, m.max_row + 1) for k in range(m.min_col, m.max_col + 1) if (r, k) != (m.min_row, m.min_col)}
    return {x.coordinate for x in list(ws._cells.values()) if x.protection.locked is False} - tapadas


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = C.Base(XLSX)
    ws, test = base.wb[B.P], base.wb[B.TEST]
    secs = secciones()
    filas_de = {s['id']: (s['filaIni'], s['filaFin']) for s in secs}
    campos = sorted((C.campo(base, ws, *d) for d in (*inicio(), *identificacion(), *sustento())), key=lambda x: (x['fila'], x['col']))
    preguntas = [C.campo(base, test, f'E{r}', 'TEST', f'Pregunta {r - 3}: {" ".join(str(test[f"D{r}"].value).split())}', '', 't', codigo='TEST') for r in range(4, 17)]
    vis = [(x['seccion'], x['etiqueta'], x['columna']) for x in campos]
    assert len(set(vis)) == len(vis), [v for v in vis if vis.count(v) > 1][:5]
    for x in campos:
        a, b = filas_de[x['seccion']]
        assert a <= x['fila'] <= b, ('campo fuera de su numeral', x['id'], x['seccion'], a, b)
    # las celdas desbloqueadas y los campos son las mismas, en los dos sentidos, salvo lo que escribe la persona (EDITABLES)
    for hoja, cs in ((ws, campos), (test, preguntas), (base.wb[B.OPMI], [])):
        debe = {x['celda'] for x in cs} | set(B.celdas(B.EDITABLES[hoja.title]))
        assert libres_de(hoja) == debe, (hoja.title, 'celdas de ingreso sin campo', sorted(libres_de(hoja) ^ debe)[:20])

    def escribir(nombre, datos):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    escribir('campos.json', campos)
    escribir('secciones.json', secs)
    escribir('anexos.json', {'catalogos': {}, 'hojas': [{'codigo': 'TEST', 'hoja': B.TEST, 'titulo': 'Test de riesgo o incertidumbre (numeral 11.1)',
             'bloques': [{'id': 'TEST', 'titulo': 'Test de riesgo o incertidumbre del proyecto de inversión', 'filaIni': 1, 'filaFin': 25}], 'campos': preguntas, 'tablas': []}]})
    print(f'campos: {len(campos)} + {len(preguntas)} del test; secciones {len(secs)}')


if __name__ == '__main__':
    main()
