"""Genera anexos.json de la plantilla "fte-ebr": qué se llena en las hojas visibles fuera de FICHA.

Uso (desde la raíz del proyecto):
    python conocimiento/plantillas/fte-ebr/generar_anexos.py

En los anexos casi todo son fórmulas; lo que se llena es de dos tipos:
  campos  celdas fijas (ej. "% de gastos generales", "costo unitario de la UF para Aula de Primaria")
  tablas  listas de filas de largo variable (ambientes, obras exteriores, mobiliario…): la IA devuelve
          filas y el servidor las ubica en las primeras filas libres de la tabla

La especificación de abajo dice qué celdas y columnas son; los rótulos de las filas y el tamaño de las
celdas combinadas se leen del propio formato, así que si MINEDU mueve una etiqueta se nota al regenerar.
El Anexo 4 no aparece: es un resumen hecho solo con fórmulas.
"""
import json
import re
import sys
import warnings
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

warnings.filterwarnings('ignore')

SALIDA = Path(__file__).resolve().parent
EXTRA_CAMPOS = {
    'A2!J728': {'porcentajeDe': 'J745'},
    'A2!K728': {'porcentajeDe': 'J760'},
    'A2!M728': {'porcentajeDe': 'J776'},
}
XLSX = SALIDA.parent.parent / 'fuentes/minedu/1_FORMATO_FTE_EBR_MINEDU_2.xlsx'

ENTERO0 = {'tipo': 'numero', 'detalle': 'Número entero ≥ 0'}
ENTERO1 = {'tipo': 'numero', 'detalle': 'Número entero ≥ 1'}
NUM0 = {'tipo': 'numero', 'detalle': 'Número ≥ 0'}
FRACCION = {'tipo': 'numero', 'detalle': 'Número entre 0 y 1', 'ayuda': 'Fracción: 10 % se escribe 0.1'}
NATURALEZA = {'tipo': 'lista', 'valores': ['1', '2', '3', '4', '5'],
              'ayuda': '(1) construcción, (2) reforzamiento, (3) remodelación, (4) rehabilitación, (5) demolición'}
NIVELES = {'tipo': 'lista', 'valores': ['I', 'P', 'S', 'IP', 'PS', 'IS', 'IPS'],
           'ayuda': 'I = Inicial, P = Primaria, S = Secundaria (combinables: PS = Primaria y Secundaria)'}
UND_EXT = {'tipo': 'lista', 'valores': ['ml', 'm2', 'm3', 'und', 'glb', '%EDIF', 'kid']}
UND_PROV = {'tipo': 'lista', 'valores': ['ml', 'm2', 'm3', 'und', 'glb', '%EDIF', '%CT', 'kid']}
SI_NO = {'tipo': 'lista', 'valores': ['Si', 'No']}
M_E = {'tipo': 'lista', 'valores': ['M', 'E'], 'ayuda': 'M = mobiliario, E = equipamiento'}


def lista(ws, rango):
    """Valores de un rango del formato (para listas que salen de otra hoja)."""
    return {'tipo': 'lista', 'valores': [str(c.value).strip() for fila in ws[rango] for c in fila if c.value not in (None, '')]}


def texto(v):
    return re.sub(r'\s+', ' ', str(v)).strip() if v is not None else ''


def main():
    wb = openpyxl.load_workbook(XLSX)
    a1 = wb['Anexo 1. Registro de C.U']
    activos_infra = lista(a1, 'B25:B46')
    activos_ext = lista(a1, 'B47:B52')
    tipos_ambiente = lista(wb['Data'], 'Z26:Z39')

    # ---------------------------------------------------------------- especificación
    # campos: (celda, etiqueta, regla). Una etiqueta con {B} toma el texto de esa columna en la misma fila.
    # filas:  campo repetido en un tramo de filas: (columna, fila inicial, fila final, etiqueta con {X}, regla)
    hojas = [
        {
            'codigo': 'A1', 'hoja': 'Anexo 1. Registro de C.U',
            'titulo': 'Anexo 01 · Costos unitarios referenciales de activos estratégicos',
            'bloques': [
                {'id': 'A1.1', 'titulo': 'Fuente, fecha y costos indirectos de los costos unitarios', 'campos': [
                    ('B13', 'Fuente de los costos unitarios asumidos por la UF (ej. "Costos referenciales según ratios de la entidad")', None),
                    ('B19', 'Fecha de actualización de los costos unitarios (dd/mm/aaaa)', None),
                    ('I15', 'Gastos generales (% del costo directo)', FRACCION),
                    ('I17', 'Utilidad (% del costo directo)', FRACCION),
                    ('I19', 'IGV', FRACCION),
                ]},
                {'id': 'A1.2', 'titulo': 'Costo unitario total estimado por la UF por activo (S/ por m2, incluye CD+GG+U+IGV)',
                 'filas': [('F', 25, 46, 'Costo unitario estimado por la UF (S//m2, con CD+GG+U+IGV): {B}', NUM0)]},
            ],
        },
        {
            'codigo': 'A2', 'hoja': 'Anexo 2. Presup. Infraestruct.',
            'titulo': 'Anexo 02 · Presupuesto de infraestructura',
            'bloques': [
                {'id': 'A2.1', 'titulo': 'Edificaciones de la propuesta', 'campos': [
                    ('O19', 'Número de edificaciones (pabellones o bloques) de la propuesta', {'tipo': 'numero', 'detalle': 'Número entero entre 1 y 20'}),
                ]},
                # Paso 4: si las aulas de la propuesta no son las de la demanda estimada (N581:N583 dice
                # «Incrementar…» o «Eliminar…»), el formato pide justificar la variación en este recuadro.
                {'id': 'A2.4', 'titulo': 'Aulas de la propuesta frente a la demanda estimada', 'campos': [
                    ('E588', 'Justificación de la variación entre las aulas de la demanda estimada y las de la propuesta técnica', None),
                ]},
                {'id': 'A2.5', 'titulo': 'Resumen de obras exteriores (una fila por activo)',
                 'filas': [('D', 599, 603, 'N° de piso · {J}', ENTERO0),
                           ('E', 599, 604, 'Naturaleza de acción · {J}', NATURALEZA),
                           ('F', 599, 604, 'Nombre más significativo · {J}', None),
                           ('L', 599, 604, 'Niveles educativos que atiende · {J}', NIVELES)]},
                {'id': 'A2.8', 'titulo': 'Costos indirectos (gastos generales y utilidad)', 'campos': [
                    ('J728', 'Monto de gastos generales de las obras civiles (S/)', NUM0),
                    ('K728', 'Monto de gastos generales de las obras de contingencia (S/)', NUM0),
                    ('M728', 'Monto de gastos generales del mobiliario y equipamiento (S/)', NUM0),
                    ('J730', 'Utilidad de las obras civiles (fracción: 10 % = 0.1)', FRACCION),
                    ('K730', 'Utilidad de las obras de contingencia (fracción)', FRACCION),
                    ('M730', 'Utilidad del mobiliario y equipamiento (fracción)', FRACCION),
                ]},
            ],
            'tablas': [
                {'id': 'A2.edif', 'titulo': 'Detalle de cada edificación', 'filaIni': 23, 'filaFin': 42, 'clave': ['O'],
                 'nota': 'Una fila por edificación, en orden (la fila 1 es la edificación N° 1).',
                 'columnas': [('M', 'N° de pisos', ENTERO1), ('N', 'Niveles educativos', NIVELES),
                              ('O', 'Nombre de la edificación (ej. "Pabellón A - Aulas de primaria")', None)]},
                {'id': 'A2.amb', 'titulo': 'Programa arquitectónico: ambientes de las edificaciones', 'filaIni': 70, 'filaFin': 572,
                 'clave': ['C', 'D', 'F'],
                 'nota': 'Una fila por ambiente (cada aula, SS.HH., biblioteca…). Activo estratégico: exactamente uno de la lista.',
                 'columnas': [('C', 'N° de edificación', ENTERO1), ('D', 'N° de piso', ENTERO1),
                              ('E', 'Naturaleza de acción', NATURALEZA), ('F', 'Nombre del ambiente', None),
                              ('H', 'Metrado (área en m2)', NUM0), ('J', 'Activo estratégico', activos_infra),
                              ('L', 'Niveles educativos', NIVELES)]},
                {'id': 'A2.ext', 'titulo': 'Detalle de costos de obras exteriores', 'filaIni': 610, 'filaFin': 675, 'clave': ['D', 'J'],
                 'nota': 'Una fila por obra exterior (cerco, muro, losa, patio…), con su costo unitario directo (sin GG, utilidad ni IGV).',
                 'columnas': [('B', 'Naturaleza de acción', NATURALEZA), ('D', 'Nombre de la estructura o ambiente exterior', None),
                              ('H', 'Metrado', NUM0), ('I', 'Unidad', UND_EXT), ('J', 'Activo estratégico', activos_ext),
                              ('L', 'Niveles educativos', NIVELES), ('M', 'Costo unitario directo (S/ por unidad)', NUM0)]},
                {'id': 'A2.prov', 'titulo': 'Obras provisionales, trabajos preliminares, seguridad y salud', 'filaIni': 681, 'filaFin': 699,
                 'clave': ['D'],
                 'nota': 'Actividades que no generan activos (cartel de obra, almacén, limpieza del terreno, trazo y replanteo…).',
                 'columnas': [('B', 'Naturaleza de acción', NATURALEZA), ('D', 'Nombre de la actividad', None),
                              ('H', 'Metrado', NUM0), ('I', 'Unidad', UND_PROV),
                              ('J', 'Tipo de activo', {'tipo': 'lista', 'valores': ['otros']}),
                              ('L', 'Niveles educativos', NIVELES), ('M', 'Costo unitario directo (S/)', NUM0)]},
                {'id': 'A2.cont', 'titulo': 'Obras de contingencia', 'filaIni': 706, 'filaFin': 713, 'clave': ['D'],
                 'nota': 'Aulas provisionales u otras obras temporales mientras dura la obra.',
                 'columnas': [('D', 'Nombre de la actividad', None), ('H', 'Cantidad', NUM0),
                              ('I', 'Unidad física', {'tipo': 'lista', 'valores': ['amb', 'est', 'glb']}),
                              ('J', 'Metrado', NUM0), ('K', 'Unidad de medida', {'tipo': 'lista', 'valores': ['ml', 'm2', 'glb']}),
                              ('L', 'Niveles educativos', NIVELES), ('M', 'Costo unitario directo (S/)', NUM0)]},
                {'id': 'A2.otros', 'titulo': 'Costos de inversión de otros factores productivos', 'filaIni': 786, 'filaFin': 788,
                 'clave': ['E'],
                 'nota': 'Inversiones que no son infraestructura, mobiliario ni equipo (intangibles): capacitación, gestión del riesgo, plan de mantenimiento, estudios u otros que el proyecto justifique. Una fila por concepto, con su monto a precios de mercado (incluye IGV).',
                 'columnas': [('E', 'Descripción', None), ('H', 'Monto total a precios de mercado (S/)', NUM0)]},
            ],
        },
        {
            'codigo': 'A3', 'hoja': 'Anexo 3. Presup de MOB y EQUIP',
            'titulo': 'Anexo 03 · Presupuesto de mobiliario y equipo',
            'bloques': [
                {'id': 'A3.1', 'titulo': 'Cantidad de kits de mobiliario y de equipos (según número de ambientes)',
                 'filas': [('I', 40, 52, 'Cantidad de kits · {D}', ENTERO0), ('I', 59, 71, 'Cantidad de kits · {D}', ENTERO0)]},
                {'id': 'A3.2', 'titulo': 'Transporte y embalaje', 'campos': [
                    ('F78', 'Porcentaje que se incrementa por transporte y embalaje (fracción: 5 % = 0.05)', FRACCION),
                ]},
            ],
            'tablas': [
                {'id': 'A3.det', 'titulo': 'Detalle de mobiliario y equipo por tipo de ambiente', 'filaIni': 86, 'filaFin': 1335,
                 'clave': ['B', 'D'],
                 'nota': 'Una fila por artículo y tipo de ambiente (ej. "Carpeta unipersonal" en Aula de Educación Primaria). '
                         'Precio unitario de mercado con IGV y sin transporte.',
                 'columnas': [('B', 'Tipo de ambiente', tipos_ambiente), ('D', 'Nombre del mobiliario o equipo', None),
                              ('E', '¿Es activo estratégico?', SI_NO), ('F', 'Tipo', M_E),
                              ('G', 'N° de ambientes', ENTERO1), ('I', 'Cantidad en cada ambiente', NUM0),
                              ('K', 'Precio unitario de mercado (S/, con IGV, sin transporte)', NUM0)]},
            ],
        },
        {
            'codigo': 'A5', 'hoja': 'Anexo 5. Evaluación Eco.',
            'titulo': 'Anexo 05 · Evaluación económica (costo-eficiencia)',
            'bloques': [
                {'id': 'A5.1', 'titulo': 'Factores de conversión a precios sociales', 'campos': [
                    ('F7', 'Tasa social de descuento · alternativa 1 (fracción: 8 % = 0.08)', FRACCION),
                    ('D8', 'Factor de corrección de la inversión · alternativa 1', FRACCION),
                    ('F8', 'Valor residual · alternativa 1 (fracción)', FRACCION),
                    ('D9', 'Factor de corrección de mantenimiento y operación · alternativa 1', FRACCION),
                    ('M7', 'Tasa social de descuento · alternativa 2 (fracción)', FRACCION),
                    ('K8', 'Factor de corrección de la inversión · alternativa 2', FRACCION),
                    ('M8', 'Valor residual · alternativa 2 (fracción)', FRACCION),
                    ('K9', 'Factor de corrección de mantenimiento y operación · alternativa 2', FRACCION),
                ]},
                {'id': 'A5.2', 'titulo': 'Alternativa 2: costos anuales sin proyecto y de mantenimiento (año 1; los demás años se copian solos)',
                 'campos': [('J18', 'Costo anual sin proyecto · alternativa 2 (S/)', NUM0),
                            ('L18', 'Costo anual de mantenimiento con proyecto · alternativa 2 (S/)', NUM0)]},
            ],
        },
    ]

    # ---------------------------------------------------------------- expansión
    salida = {'hojas': []}
    total_campos = total_tablas = 0
    for h in hojas:
        nombre = next(n for n in wb.sheetnames if n.startswith(h['hoja'][:12]))  # tolera tildes rotas en el nombre
        ws = wb[nombre]
        comb = {}
        for rg in ws.merged_cells.ranges:
            for r in range(rg.min_row, rg.max_row + 1):
                for c in range(rg.min_col, rg.max_col + 1):
                    comb[(r, c)] = (rg.min_row, rg.min_col, rg.max_row, rg.max_col)

        def celda(coord, seccion, etiqueta, regla):
            m = re.match(r'([A-Z]+)(\d+)', coord)
            c, r = column_index_from_string(m.group(1)), int(m.group(2))
            r1, c1, r2, c2 = comb.get((r, c), (r, c, r, c))
            if (r1, c1) != (r, c):
                raise SystemExit(f'{nombre}!{coord} no es la celda superior izquierda de su combinación')
            if ws.cell(r, c).protection.locked:
                raise SystemExit(f'{nombre}!{coord} está bloqueada: no se puede escribir')
            etq = re.sub(r'\{([A-Z]+)\}', lambda mm: texto(ws[f'{mm.group(1)}{r}'].value), etiqueta)
            rango = coord if (r1, c1) == (r2, c2) else f'{coord}:{get_column_letter(c2)}{r2}'
            ej = ws.cell(r, c).value
            if hasattr(ej, "strftime"):  # fecha de muestra del formato: como se escribiría (dd/mm/aaaa)
                ej = ej.strftime("%d/%m/%Y")
            return {'id': f"{h['codigo']}!{coord}", 'hoja': nombre, 'celda': coord, 'rango': rango,
                    'fila': r1, 'col': c1, 'filaFin': r2, 'colFin': c2, 'seccion': seccion, 'etiqueta': etq,
                    'ejemplo': '' if ej is None or str(ej).startswith('=') else texto(ej), 'validacion': regla}

        hoja_out = {'codigo': h['codigo'], 'hoja': nombre, 'titulo': h['titulo'], 'bloques': [], 'campos': [], 'tablas': []}
        for b in h.get('bloques', []):
            hoja_out['bloques'].append({'id': b['id'], 'titulo': b['titulo']})
            for coord, etq, regla in b.get('campos', []):
                hoja_out['campos'].append(celda(coord, b['id'], etq, regla))
            for col, ini, fin, etq, regla in b.get('filas', []):
                for r in range(ini, fin + 1):
                    hoja_out['campos'].append(celda(f'{col}{r}', b['id'], etq, regla))
        for t in h.get('tablas', []):
            cols = []
            for col, nom, regla in t['columnas']:
                c = column_index_from_string(col)
                r1, c1, r2, c2 = comb.get((t['filaIni'], c), (t['filaIni'], c, t['filaIni'], c))
                if ws.cell(t['filaIni'], c).protection.locked:
                    raise SystemExit(f'{nombre}!{col}{t["filaIni"]} está bloqueada')
                cols.append({'col': col, 'colFin': get_column_letter(c2), 'nombre': nom, 'validacion': regla})
            hoja_out['tablas'].append({'id': t['id'], 'seccion': t['id'], 'titulo': t['titulo'], 'filaIni': t['filaIni'],
                                       'filaFin': t['filaFin'], 'clave': t['clave'], 'nota': t.get('nota', ''),
                                       'columnas': cols})
            hoja_out['bloques'].append({'id': t['id'], 'titulo': t['titulo']})
        total_campos += len(hoja_out['campos'])
        total_tablas += len(hoja_out['tablas'])
        salida['hojas'].append(hoja_out)

    # Datos extra de algunos campos (ver propuesta.mjs, enMonto): el documento suele dar los gastos generales
    # como un % del costo directo y la celda pide el monto; porcentajeDe es esa celda base.
    for h in salida['hojas']:
        for c in h['campos']:
            c.update(EXTRA_CAMPOS.get(c['id'], {}))
    (SALIDA / 'anexos.json').write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'anexos: {len(salida["hojas"])} hojas · {total_campos} campos fijos · {total_tablas} tablas')
    for h in salida['hojas']:
        filas = sum(t['filaFin'] - t['filaIni'] + 1 for t in h['tablas'])
        print(f"  {h['codigo']} {h['hoja']}: {len(h['campos'])} campos · {len(h['tablas'])} tablas ({filas} filas)")


if __name__ == '__main__':
    sys.exit(main())
