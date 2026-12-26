"""Genera los datos de la plantilla a partir de base.xlsx (ver preparar_base.py) y de indicaciones.md:

  campos.json     campos de la hoja principal («DATOS GENERALES», sección 1)
  anexos.json     campos de las demás hojas, con los numerales oficiales del formato como secciones
  secciones.json  numerales del formato y sus partes
  instructivo/    las indicaciones de cada numeral, un archivo por numeral

indicaciones.md reúne el Instructivo oficial del Formato N° 06-B (actualizado al 26 de febrero de 2019), las notas del propio
formato, la Directiva N° 001-2019-EF/63.01, sus Anexos N° 10 y 11 y la Guía General.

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
B = _modulo('preparar_6b', SALIDA / 'preparar_base.py')
import openpyxl  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

XLSX = SALIDA / 'base.xlsx'
LUGAR = [('Departamento', 't'), ('Provincia', 't'), ('Distrito', 't'), ('Localidad o centro poblado', 't')]
T = lambda *cs: {c: (n, 't') for c, n in cs}
anios = lambda cols, ini=1: {c: (f'Año {j + ini}', 'n') for j, c in enumerate(cols)}
X = ('Marcar (X)', 't')


def fila(f, sec, rotulo, cols):
    """Una fila del formato: `cols` es {columna: (nombre, tipo)}."""
    return [(f'{c}{f}', sec, rotulo, nombre, tipo) for c, (nombre, tipo) in cols.items()]


def generales():
    out = [(f'R{r}', '1.01', n, '', 't') for r, n in ((8, 'Nivel de gobierno de la Unidad Formuladora'), (10, 'Entidad a la que pertenece la Unidad Formuladora'),
                                                     (12, 'Nombre de la Unidad Formuladora (UF)'), (14, 'Responsable de la Unidad Formuladora (persona)'))]
    out += [(f'G{r}', '1.02', n, '', 't') for r, n in ((20, 'Función'), (22, 'División funcional'), (24, 'Grupo funcional'), (26, 'Sector responsable'), (28, 'Tipología de proyecto'))]
    out += [('B35', '1.03', 'Nombre del proyecto: naturaleza de la intervención', '', 't'), ('J35', '1.03', 'Nombre del proyecto: objeto de la intervención', '', 't'),
            ('Q35', '1.03', 'Nombre del proyecto: localización', '', 't'), ('M42', '1.04', 'Servicios públicos con brecha identificada y priorizada', '', 't')]
    for k in range(B.INDICADORES):
        out += fila(B.A104 + k, '1.04', f'Indicador de brecha {k + 1}', {**T(('B', 'Nombre del indicador'), ('M', 'Unidad de medida'), ('Q', 'Espacio geográfico')), 'U': ('Año', 'n'), 'Y': ('Valor', 'n')})
    return out + [(f'M{B.A104C}', '1.04', 'Contribución al cierre de la brecha: capacidad de producción que aporta el proyecto', '', 'n')]


def area():
    out = []
    for sec, ini, que in (('2.01', B.A201, 'Área de estudio'), ('2.02', B.A202, 'Área de influencia')):
        for k in range(B.LOCALIDADES):
            out += fila(ini + k, sec, f'{que}: localidad {k + 1}', {**dict(zip('CGKO', LUGAR)), 'S': ('Ubigeo del distrito', 'u')})
    out += [(f'T{B.LEY2}', '2.03', 'Leyenda del croquis', '', 't'), (f'G{B.FUE2}', '2.03', 'Fuente de información del croquis', '', 't')]
    for k in range(B.SUELOS):
        out += fila(B.SUELO + k, '2.04.A', f'Uso del suelo {k + 1}', T(('B', 'Tipo de suelo'), ('E', 'Área (con su unidad)'), ('H', 'Descripción'), ('K', 'Fuente de información')))
    out += [(f'{c}{B.CLIMA}', '2.04.B', f'{n} de la zona', '', 't') for c, n in (('B', 'Altitud'), ('E', 'Temperatura'), ('I', 'Humedad'), ('L', 'Precipitación'))]
    out.append((f'B{B.ACCESO}', '2.04.C', 'Características de accesibilidad y dinámica económica', '', 't'))
    for sec, c1, c2, que, n1 in (('2.04.D', 'B', 'H', 'Acceso a servicios públicos', 'Servicio público'), ('2.04.E', 'P', 'V', 'Recursos e insumos para el proyecto', 'Recurso')):
        for k in range(B.SERV_PUB):
            out += fila(B.SPUB + k, sec, f'{que} {k + 1}', T((c1, n1), (c2, 'Descripción')))
    for k, n in enumerate(B.PELIGROS):
        out += fila(B.PELI + k, '2.05', f'Peligro: {n[0].lower() + n[1:]}', T(('G', '¿Hay antecedentes de ocurrencia? (Sí/No)'), ('I', 'Características de lo ocurrido (intensidad, frecuencia, área de impacto)'),
                                                                               ('Q', '¿Hay información de cambios futuros o peligros nuevos? (Sí/No)'), ('S', 'Características de los cambios o de los nuevos peligros')))
    return out


def unidad():
    out = [(f'F{B.A301}', '3.01', 'Nombre de la Unidad Productora', '', 't'), (f'J{B.A302}', '3.02', 'Código de la Unidad Productora (el que da el Sector)', '', 't')]
    for k in range(B.UPS):
        out += fila(B.A303 + k, '3.03', f'Unidad Productora: localización {k + 1}', {**dict(zip('CFIL', LUGAR)), 'O': ('Coordenadas geográficas (latitud, longitud)', 't')})
    for k in range(B.PROCESOS):
        out += fila(B.A304 + k, '3.04', f'Proceso actual {k + 1}', T(('C', 'Nombre del proceso'), ('G', 'En qué consiste'), ('K', 'Situación actual')))
    for k, r in enumerate(B.C305):
        for que, d, n in B.FACTORES_UP:
            for j in range(n):
                out += fila(r + d + j, '3.05', f'Proceso actual {k + 1}, {que}' + (f': activo {j + 1}' if n > 1 else ''),
                            T(('E', 'Activo estratégico esencial'), ('G', 'Norma técnica'), ('I', 'Cumple la norma (X)'), ('J', 'Estado situacional'), ('O', 'Acciones correctivas')))
    out += [(f'I{B.PLAN_O + 1}', '3.06.A', 'SÍ se dispone de un plan operativo aprobado', *X), (f'J{B.PLAN_O + 1}', '3.06.A', 'NO se dispone de un plan operativo aprobado', *X),
            (f'B{B.DOC_O}', '3.06.A', 'Documento del plan operativo aprobado', '', 't')]
    for k in range(B.MANTENIDOS):
        out += fila(B.A306 + k, '3.06.B', f'Mantenimiento {k + 1}', {**T(('B', 'Activo esencial que recibe mantenimiento'), ('D', 'Rutinario (X)'), ('E', 'Periódico (X)'), ('F', 'Correctivo (X)'), ('G', 'Fecha del último mantenimiento'),
                                                                      ('I', 'Acciones de mantenimiento realizadas')), 'K': ('Costo del último mantenimiento (S/)', 'n'),
                                                                     **T(('M', '¿Hay fondos este año para ejecutarlo?'), ('O', '¿La entidad dispone de materiales, personal y gestión?'), ('Q', 'Restricciones'),
                                                                         ('T', 'Órgano o área técnica responsable'))})
    for k in range(B.SERVICIOS):
        out += fila(B.A307 + k, '3.07', f'Producción histórica: servicio {k + 1}', {**T(('B', 'Servicio'), ('D', 'Unidad de medida')), **{c: (f'Año -{5 - j}', 'n') for j, c in enumerate('FGHIJ')}})
    for k, n in enumerate(B.PELIGROS):
        out += fila(B.A308 + k, '3.08', f'Exposición de la UP: {n[0].lower() + n[1:]}', T(('G', 'Bajo (X)'), ('H', 'Medio (X)'), ('I', 'Alto (X)')))
    vul = ['Fragilidad: tipo de construcción', 'Fragilidad: aplicación de normas de construcción', 'Resiliencia: capacidad de los operadores para responder ante un evento natural',
           'Resiliencia: capacidad de respuesta de la organización (entidad) ante una contingencia', 'Resiliencia: capacidad financiera de la entidad para la respuesta', 'Resiliencia: existencia de recursos financieros para la respuesta']
    for k, n in enumerate(vul):
        out += fila(B.A309 + k, '3.09', n, T(('J', 'Bajo (X)'), ('K', 'Medio (X)'), ('L', 'Alto (X)'), ('M', 'Muy alto (X)')))
    out += [(f'N{B.LEY3}', '3.10', 'Leyenda del mapa de peligros', '', 't'), (f'E{B.FUE3}', '3.10', 'Fuente de información del mapa de peligros', '', 't')]
    for k in range(B.EXPUESTOS):
        out += fila(B.A310 + k, '3.10', f'UP o activo expuesto {k + 1}', T(('N', 'Nombre'), ('Q', 'Coordenadas de ubicación')))
    return out


def involucrados():
    out = [(f'B{B.A401}', '4.01', 'Total de la población afectada', '', 'n'), (f'E{B.A401}', '4.01', 'Tipo de población afectada', '', 't'), (f'H{B.A401}', '4.01', 'Unidad de medida de la población afectada', '', 't'),
           (f'K{B.A401}', '4.01', 'Fuente de información de la población afectada', '', 't')]
    var = ['Población de 0 a 14 años', 'Población de 15 a 19 años', 'Población de 20 a 59 años', 'Población de 60 años a más', 'Hombres', 'Mujeres', 'Personas con discapacidad', 'Población infantil', 'Población por niveles de ingresos',
           'Número de hogares', 'Población con acceso a salud (%)', 'Población con acceso a saneamiento (%)', 'Población con acceso a electrificación (%)', 'Población con acceso a educación básica regular (%)',
           'Población económicamente activa (% PEA)', 'Otra característica de la población']
    for k, n in enumerate(var):
        out += fila(B.A402 + k, '4.02', n, {'G': ('Valor', 't' if k in (8, 15) else 'n'), 'I': ('Fuente de información', 't')})
    for k in range(B.AGENTES):
        cols = T(('E', 'Posición (cooperante, beneficiario, oponente, perjudicado)'), ('H', 'Problemas percibidos'), ('K', 'Intereses o expectativas'), ('N', 'Contribución al proyecto'))
        out += fila(B.A403 + k, '4.03', 'Involucrado 1: la población afectada' if k == 0 else f'Involucrado {k + 1}', cols if k == 0 else {'B': ('Agente (entidad, organización o grupo)', 't'), **cols})
    return out


def problema():
    out = fila(B.A501, '5.01.A', 'Problema central', {**T(('B', 'Descripción'), ('F', 'Indicador'), ('J', 'Descripción del indicador'), ('M', 'Unidad de medida')), 'N': ('Valor', 'n')})
    for k, r in enumerate(B.CAUSA):
        out += [(f'B{r}', '5.01.B', f'Causa directa {k + 1}', '', 't'), (f'F{r}', '5.01.B', f'Sustento de la causa directa {k + 1}', '', 't')]
        out += [(f'J{r + j}', '5.01.B', f'Causa indirecta {k + 1}.{j + 1}', '', 't') for j in range(3)]
    for k, r in enumerate(B.EFECTO):
        out += [(f'B{r}', '5.01.C', f'Efecto directo {k + 1}', '', 't'), (f'F{r}', '5.01.C', f'Sustento del efecto directo {k + 1}', '', 't')]
        out += [x for j in range(3) for x in ((f'J{r + j}', '5.01.C', f'Efecto indirecto {k + 1}.{j + 1}', '', 't'), (f'N{r + j}', '5.01.C', f'Sustento del efecto indirecto {k + 1}.{j + 1}', '', 't'))]
    out.append((f'B{B.OBJ}', '5.02.A', 'Descripción del objetivo central', '', 't'))
    for k, fs in enumerate(B.MEDIO):
        out.append((f'C{fs[0]}', '5.02.B', f'Medio fundamental {k + 1}', '', 't'))
        out += [(f'G{r}', '5.02.B', f'Acción {k + 1}.{j + 1} (del medio fundamental {k + 1})', '', 't') for j, r in enumerate(fs)]
    for k, r in enumerate(B.FIN):
        out.append((f'B{r}', '5.02.C', f'Fin directo {k + 1}', '', 't'))
        out += [(f'F{r + j}', '5.02.C', f'Fin indirecto {k + 1}.{j + 1}', '', 't') for j in range(3)]
    for k, r in enumerate(B.ALTERNATIVA):
        out.append((f'B{r}', '5.03', f'Descripción de la alternativa {k + 1}', '', 't'))
        out += [(f'{c}{r + j}', '5.03', f'Alternativa {k + 1}: acción {n} {j + 1}', '', 't') for c, n in (('F', 'excluyente (Ae)'), ('J', 'independiente (Ai)'), ('N', 'complementaria (Ac)')) for j in range(B.ACC_ALT)]
    return out


def horizonte():
    return [(f'{c}{B.F(B.HORI, r)}', '6.01', n, f'Alternativa {k + 1}', 'n') for r, n in (
        (17, 'Años de la ejecución del proyecto'), (24, 'Vida útil de la infraestructura (años, vida útil de diseño)'), (25, 'Vida útil de la tecnología (años, por obsolescencia)'),
        (26, 'Vida útil de otros activos principales (años)'), (28, 'Años que durará la demanda por el servicio')) for k, c in enumerate('HJL')]


def brecha():
    out = [(f'B{B.A701}', '7.01', 'Definición y caracterización del servicio o de la cartera de servicios', '', 't')]
    for k, n in enumerate(('Población total', 'Población de referencia', 'Población demandante potencial', 'Población demandante efectiva', 'Población demandante objetivo')):
        out += fila(B.A702 + k, '7.02.A', n, anios(B.ANIO_D))
    for k in range(B.SERVICIOS):
        out += fila(B.VARIAB + k, '7.02.B', f'Variable de la demanda {k + 1}', {'B': ('Servicio o variable', 't'), 'E': ('Tasa de crecimiento anual', 'p'), 'H': ('Consumo per cápita o concentración', 't')})
    out.append((f'B{B.SUP_D}', '7.02.B', 'Parámetros, supuestos y fuentes de la demanda', '', 't'))
    for sec, ini, que in (('7.03', B.A703, 'Demanda'), ('7.05', B.A705, 'Oferta sin proyecto'), ('7.06', B.A706, 'Brecha')):
        for k in range(B.SERVICIOS):
            out += fila(ini + k, sec, f'{que}: servicio {k + 1}', {**T(('B', 'Servicio'), ('C', 'Descripción'), ('E', 'Unidad de medida')), **anios(B.ANIO_B)})
    for k, (a, t) in enumerate(zip(B.A704, B.T704)):
        s = f'Oferta optimizada: servicio {k + 1}'
        out.append((f'B{a}', '7.04', f'{s}: nombre', '', 't'))
        for j in range(B.ACTIVOS_O):
            r = a + 2 * j
            out += fila(r, '7.04', f'{s}, activo {j + 1}', {**T(('D', 'Unidad de medida')), 'G': ('Capacidad actual', 'n'), 'I': ('Acción de optimización 1', 't')})
            out.append((f'E{r}', '7.04', f'{s}, activo {j + 1}: nombre del activo', '', 't'))
            out += [(f'I{r + 1}', '7.04', f'{s}, activo {j + 1}', 'Acción de optimización 2', 't'), (f'L{r}', '7.04', f'{s}, activo {j + 1}', 'Capacidad optimizada', 'n')]
        out += [(f'G{t}', '7.04', f'{s}: total de la capacidad actual', '', 'n'), (f'L{t}', '7.04', f'{s}: total de la capacidad optimizada', '', 'n')]
    return out + [(f'B{B.SUP_O}', '7.04', 'Parámetros, supuestos y fuentes de la oferta', '', 't')]


def tecnico():
    out = [(f'B{B.A801}', '8.01', 'Criterio o factor condicionante del tamaño (¿cuánto producir?)', '', 't')]
    for k in range(3):
        out += fila(B.A801T + k, '8.01', f'Alternativa de tamaño {k + 1}', {'C': ('Alternativa de tamaño', 't'), 'F': ('Unidad de medida', 't'), 'G': ('Valor', 'n'), 'H': ('Criterio o factor condicionante', 't')})
    out.append((f'B{B.A802}', '8.02', 'Criterio o factor condicionante de la localización (¿dónde producir?)', '', 't'))
    for k in range(3):
        out += fila(B.A802T + k, '8.02', f'Alternativa de localización {k + 1}', T(('C', 'Descripción'), ('F', 'Coordenadas'), ('H', 'Criterio o factor condicionante')))
    tec = T(('G', 'Tipo de tecnología'), ('I', 'Factor 1 que condiciona la tecnología'), ('J', 'Factor 2 que condiciona la tecnología'), ('K', 'Factor 3 que condiciona la tecnología'), ('L', 'Sustento'))
    for k, r in enumerate(B.C803):
        for que, d in B.FACTORES_T:
            for j, (activo, opcion) in enumerate(((1, 1), (1, 2), (2, 1), (3, 1), (3, 2))):
                f = r + d + j
                out += fila(f, '8.03', f'Proceso con proyecto {k + 1}, {que}: activo {activo}' + (f', opción {opcion}' if activo != 2 else ''),
                            tec)
                if f'E{f}' in INGRESO_TEC:
                    out.append((f'E{f}', '8.03', f'Proceso con proyecto {k + 1}, {que}, activo {activo}: nombre del activo', '', 't'))
        out += fila(r + 15, '8.03', f'Proceso con proyecto {k + 1}, otro factor', tec)
        out.append((f'E{r + 15}', '8.03', f'Proceso con proyecto {k + 1}, otro factor: nombre del activo', '', 't'))
    out.append((f'B{B.A804}', '8.04', 'Medidas de reducción del riesgo de desastres', '', 't'))
    for k in range(3):
        out.append((f'B{B.A805 + 3 * k}', '8.05', f'Alternativa de solución {k + 1}: descripción', '', 't'))
        for j in range(3):
            out += fila(B.A805 + 3 * k + j, '8.05', f'Alternativa de solución {k + 1}, alternativa técnica {j + 1}', T(
                ('D', 'Tamaño'), ('F', 'Localización'), ('H', 'Tecnología'), ('J', 'Resultado final (técnicamente factible o no)'), ('L', 'Resumen del diseño técnico preliminar'), ('N', 'Documentos que lo respaldan')))
    return out


INGRESO_TEC = {f'E{r}' for r in B.TEC_ACTIVO}
OTROS = ['Gestión del proyecto', 'Expediente técnico o documento equivalente', 'Supervisión', 'Liquidación', 'Otros (línea de base, etc.)']


def nombre_accion(k, j):
    return f'Componente {k + 1}: acción {j + 1}' if k < len(B.ACCIONES) else f'Riesgo y mitigación ambiental: medida {j + 1}'


def costos():
    out = []
    for k, (t, fs) in enumerate(B.C901):
        if k < len(B.ACCIONES):
            out.append((f'B{t}', '9.01.A', f'Nombre del componente {k + 1}', '', 't'))
        for j, r in enumerate(fs):
            out += fila(r, '9.01.A', nombre_accion(k, j), {
                'B': ('Acción', 't'), 'E': ('Activo', 't'), 'G': ('Tipo de factor productivo', 't'), 'I': ('Unidad física: unidad de medida', 't'), 'J': ('Unidad física: cantidad', 'n'),
                'K': ('Dimensión física: unidad de medida', 't'), 'L': ('Dimensión física: cantidad', 'n'), 'M': ('Costo unitario (S/)', 'n'), 'N': ('Costo total (S/)', 'n')})
    out += [(f'E{B.OTROS + k}', '9.01.B', n, 'Costo a precios de mercado (S/)', 'n') for k, n in enumerate(OTROS)]
    for k in range(B.REINVERSIONES):
        out += fila(B.A902 + k, '9.02', f'Reinversión {k + 1}', {**T(('B', 'Activo'), ('D', 'Unidad de medida')), 'E': ('Cantidad', 'n'), **{c: (f'Año {n + 1} (S/)', 'n') for n, c in enumerate(B.ANIO_B)}})
    out += [(f'G{B.FECHA_OP}', '9.03', 'Fecha prevista de inicio de operaciones (mes y año)', '', 't'), (f'G{B.HOR_F}', '9.03', 'Horizonte de funcionamiento (años)', '', 'n')]
    for s, sit in enumerate(('sin proyecto', 'con proyecto')):
        for j, n in ((1, 'Operación, personal'), (2, 'Operación, bienes'), (3, 'Operación, servicios'), (4, 'Operación, otros'), (6, 'Mantenimiento')):
            out += fila(B.A903 + 7 * s + j, '9.03', f'{n}: costo anual {sit} (S/)', anios(B.ANIO_B))
    out += [(f'F{B.INI_E}', '9.04.A', 'Fecha prevista de inicio de ejecución (mes y año)', '', 't'), (f'F{B.TIPO_P}', '9.04.A', 'Tipo de periodo del cronograma', '', 't'),
            (f'F{B.NUM_P}', '9.04.A', 'Número de periodos del cronograma', '', 'n')]
    per = lambda cols: {c: (f'Periodo {j + 1}', 'n') for j, c in enumerate(cols)}
    for k, (t, fs) in enumerate(B.C904):
        for j, r in enumerate(fs):
            out += fila(r, '9.04.A', nombre_accion(k, j), per(B.PER_4))
    for k, n in enumerate(OTROS):
        out += fila(B.OTROS4 + k, '9.04.B', n if k < 4 else 'Otros costos (estudio de línea de base)', per(B.PER_O))
    out += [(f'P{B.CONCURR}', '9.04.C', 'Control concurrente (S/)', '', 'n'), (f'C{B.AP_SI}', '9.04.C', 'Los beneficiarios SÍ aportan a la inversión', *X), (f'H{B.AP_SI}', '9.04.C', 'Monto del aporte de los beneficiarios (S/)', '', 'n'),
            (f'C{B.AP_NO}', '9.04.C', 'Los beneficiarios NO aportan a la inversión', *X)]
    for k, (_, fs) in enumerate(B.C905):
        for j, r in enumerate(fs):
            out += fila(r, '9.05', nombre_accion(k, j), per(B.PER_5))
    return out


def social():
    out = []
    for k in range(B.BENEFICIOS):
        out += fila(B.A1001 + k, '10.01.A', f'Beneficio social {k + 1}', T(('B', 'Procedencia del beneficio'), ('C', 'Tipo de beneficio'), ('E', 'Descripción'), ('H', 'Procedimiento de cálculo'), ('K', 'Fuentes de información')))
    for k, n in enumerate(('Beneficios directos', 'Beneficios indirectos', 'Externalidades positivas', 'Beneficios intangibles')):
        out += fila(B.A1001B + k, '10.01.B', f'{n} (S/)', anios(B.ANIO_S))
    comp, fac = ('Composición porcentual', 'p'), ('Factor de corrección', 'n')
    for k, t in enumerate(B.C1002):
        for j, n in enumerate(B.LINEAS_S):
            out += fila(t + 1 + j, '10.02.A', (f'Componente {k + 1}' if k < len(B.ACCIONES) else 'Medidas de riesgo y mitigación ambiental') + f': {n[0].lower() + n[1:]}', {'C': comp, **({'E': fac} if j else {})})
    for r, n, ls in B.OYM_L:
        for q, x in ls:
            out += fila(q, '10.02.B', f'{"Operación, " + n.lower() if n != "Mantenimiento" else n}: {x[0].lower() + x[1:]}', {'C': comp, **({'E': fac} if x != B.LINEAS_S[0] else {})})
    lineas = [(4, 'beneficios directos'), (5, 'beneficios indirectos'), (6, 'externalidades positivas'), (10, 'costos de inversión'), (11, 'costos de reinversión'), (12, 'costos de operación incremental'),
              (13, 'costos de mantenimiento incremental'), (14, 'externalidades negativas')]
    for k, t in enumerate(B.C1003):
        for d, n in lineas:
            out += fila(t + d, f'10.03.{"ABC"[k]}', f'Alternativa {k + 1}, flujo social: {n}', anios(B.ANIO_F, 0))
    filas = [('Valor Actual Neto social (VAN)', 'n'), ('Tasa Interna de Retorno social (TIR)', 'p'), ('Valor Anual Equivalente (VAE)', 'n'), ('Valor Actual de los Costos sociales (VAC)', 'n'),
             ('Costo Anual Equivalente (CAE)', 'n'), ('Costo por capacidad de producción', 'n'), ('Costo por beneficiario directo', 'n')]
    out += [(f'{c}{B.A1004 + k}', '10.04', n, f'Alternativa {j + 1}', t) for k, (n, t) in enumerate(filas) for j, c in enumerate('FGH')]
    out.append((f'B{B.A1005T}', '10.05', 'Variables que afectan la rentabilidad y sustento de sus rangos de variación', '', 't'))
    pct = [75, 50, 20, 0, -20, -50, -75]
    for k, b in enumerate(pct):
        out += fila(B.A1005 + k, '10.05', f'Sensibilidad: total de beneficiarios {b:+d} %'.replace('+0', '0'), {c: (f'Costos {v:+d} %'.replace('+0', '0'), 'n') for c, v in zip(B.SENS, pct)})
    return out


def sostenibilidad():
    S = B.S
    f0 = anios(B.ANIO_T, 0)
    out = [(f'K{S(12)}', '11.01', '¿Aplica la sostenibilidad financiera con tarifa predeterminada? (Sí/No)', '', 't')]
    for k in range(B.TARIFAS):
        out += fila(S(20) + k, '11.01', f'Tarifa vigente {k + 1}', {'B': ('Servicio', 't'), 'E': ('Tarifa que se cobra a los usuarios (S/)', 'n')})
    out += fila(S(29), '11.01', 'Ingresos (tarifa por cantidad, S/)', f0) + [(f'B{S(36)}', '11.01', 'Análisis del flujo de caja: grado de autosostenibilidad', '', 't'),
                                                                          (f'K{S(38)}', '11.02', '¿Aplica la sostenibilidad financiera con tarifa por determinar? (Sí/No)', '', 't')]
    for k, r in enumerate((45, 46, 47)):
        out += fila(S(r), '11.02', f'Demanda para la tarifa: servicio {k + 1}', f0)
    out += [(f'B{S(56)}', '11.02', 'Análisis de la disposición a pagar del usuario', '', 't'), (f'D{S(58)}', '11.02', 'Fuente de información de la disposición a pagar', '', 't')]
    out += fila(S(64), '11.03', 'Evaluación privada: ingresos con tarifa (S/)', f0) + fila(S(65), '11.03', 'Evaluación privada: inversión (S/)', f0)
    out.append((f'D{S(69)}', '11.03', 'Tasa de descuento privada', '', 'p'))
    items = ['Órgano técnico responsable de la operación y mantenimiento', 'Disponibilidad oportuna de recursos para la operación y mantenimiento', 'Arreglos institucionales para la fase de Funcionamiento',
             'Capacidad de gestión del operador']
    out += [x for k, n in enumerate(items) for x in fila(B.A1104 + k, '11.04', n, T(('G', 'Descripción'), ('K', 'Fuente de información')))]
    for k in range(B.RIESGOS):
        out += fila(B.A1105 + k, '11.05', f'Riesgo {k + 1}', T(('B', 'Tipo de riesgo'), ('E', 'Descripción del riesgo'), ('H', 'Probabilidad de ocurrencia'), ('J', 'Impacto'), ('L', 'Medidas de mitigación')))
    return out


def gestion():
    out = [('F4', '12.01', 'Duración del plan de implementación: años', '', 'n'), ('G4', '12.01', 'Duración del plan de implementación: meses', '', 'n')]
    cols = {'F': ('Fecha de inicio', 'f'), 'G': ('Fecha de fin', 'f'), 'H': ('Órgano responsable', 't')}
    sel = ['convocatoria', 'integración de bases', 'buena pro', 'suscripción del contrato']
    for (ini, s, a, b, x), etapa, ultima in zip(B.PASOS.values(), ('Expediente técnico', 'Supervisión', 'Ejecución'), ('elaboración del ET o ED', 'supervisión del PI', None)):
        for r, n in zip(range(a, b + 1), sel):
            out += fila(r, '12.01', f'{etapa}: {n}', cols)
        if ultima:
            out += fila(x, '12.01', f'{etapa}: {ultima}', cols)
    for k, r in enumerate(B.PASO_ACCION):
        out += fila(r, '12.01', f'Ejecución contractual: acción {k + 1}', {'B': ('Nombre de la acción', 't'), **cols})
    for r, n in zip(B.CIERRE, ('Recepción', 'Liquidación física y financiera', 'Transferencia')):
        out += fila(r, '12.01', n, cols)
    modos = ['Administración directa', 'Administración indirecta – por contrata', 'Administración indirecta – Asociación Público Privada (APP)', 'Administración indirecta – Núcleo Ejecutor',
             'Administración indirecta – Ley 29230 (Obras por Impuestos)']
    fuentes = ['Recursos ordinarios', 'Recursos directamente recaudados', 'Recursos por operaciones oficiales de crédito', 'Donaciones y transferencias', 'Recursos determinados']
    reqs = ['saneamiento técnico legal', 'factibilidad de servicios de agua, desagüe y electricidad', 'certificado de parámetros urbanísticos', 'cumplimiento de permisos y autorizaciones', 'otros']
    out += [(f'G{B.A1202 + k}', '12.02', f'Modalidad de ejecución: {n}', *X) for k, n in enumerate(modos)]
    for ini, que in ((B.A1203E, 'Condición previa para la ejecución'), (B.A1203F, 'Condición previa para el funcionamiento')):
        for k, n in enumerate(reqs):
            out += fila(ini + k, '12.03', f'{que}: {n}', {'G': X, 'H': ('Estado situacional', 't')})
    out.append((f'B{B.A1204}', '12.04', 'Entidad u órgano que estará a cargo de la operación y mantenimiento', '', 't'))
    return out + [(f'G{B.A1205 + k}', '12.05', f'Fuente de financiamiento: {n}', *X) for k, n in enumerate(fuentes)]


def ambiental():
    cols = {'B': ('Impacto negativo', 't'), 'F': ('Medida de mitigación', 't'), 'I': ('Costo (S/)', 'n')}
    return [x for ini, n, que in ((B.AMB_E, B.IMPACTOS_E, 'Durante la ejecución'), (B.AMB_F, B.IMPACTOS_F, 'Durante el funcionamiento')) for k in range(n)
            for x in fila(ini + k, '13.01', f'{que}: impacto {k + 1}', cols)]


def marco():
    niveles = [(B.ML_FIN, 'Fin'), (B.ML_PRO, 'Propósito'), *((B.ML_C + k, f'Componente {k + 1}') for k in range(B.ML_COMP)), *((B.ML_A + k, f'Acción {k + 1}') for k in range(B.ML_ACC))]
    return [x for r, n in niveles for x in fila(r, '14.01', f'Marco lógico: {n[0].lower() + n[1:]}', T(('E', 'Indicadores'), ('H', 'Medios de verificación'), ('K', 'Supuestos')))]


def protocolo():
    ws = openpyxl.load_workbook(XLSX)[B.PROT]
    out = []
    for r in B.CRITERIOS:
        n, pregunta = ws[f'B{r}'].value, re.sub(r'\s+', ' ', str(ws[f'C{r}'].value)).strip()
        assert pregunta.startswith('¿'), (r, pregunta)
        out += fila(r, '18.01', f'Criterio {n}: {pregunta}', {'J': ('Sí cumple (X)', 't'), 'K': ('Comentarios', 't')})
    return out


HOJAS = [
    ('AREA', B.AREA, 'Sección 2: diagnóstico del área de estudio', area), ('UP', B.UP, 'Sección 3: diagnóstico de la unidad productora', unidad), ('INVO', B.INVO, 'Sección 4: diagnóstico de los involucrados', involucrados),
    ('PROB', B.PROB, 'Sección 5: problema y objetivo', problema), ('HORI', B.HORI, 'Sección 6: horizonte de evaluación', horizonte), ('BREC', B.BREC, 'Sección 7: brecha de servicio', brecha),
    ('TECN', B.TECN, 'Sección 8: análisis técnico', tecnico), ('COST', B.COST, 'Sección 9: costos del proyecto', costos), ('EVAL', B.EVAL, 'Sección 10: evaluación social', social),
    ('SOST', B.SOST, 'Sección 11: sostenibilidad', sostenibilidad), ('GEST', B.GEST, 'Sección 12: gestión del proyecto', gestion), ('AMBI', B.AMBI, 'Sección 13: impacto ambiental', ambiental),
    ('MARC', B.MARC, 'Sección 14: marco lógico', marco), ('CONC', B.CONC, 'Sección 15: conclusiones y recomendaciones', lambda: [('B6', '15.01', 'Conclusiones y recomendaciones', '', 't')]),
    ('FIRM', B.FIRM, 'Sección 16: firmas (no se llenan con la IA)', None), ('ANEX', B.ANEX, 'Sección 17: anexos (no se llena)', None), ('PROT', B.PROT, 'Sección 18: protocolo de evaluación', protocolo),
]
# Numerales de cada hoja y sus partes: id, título (None: el de indicaciones.md) y filas en la hoja principal.
FILAS_P = {'1': (1, B.F(B.P, 62)), '1.01': (3, 15), '1.02': (17, 29), '1.03': (30, 36), '1.04': (38, B.F(B.P, 62))}
HOJA_DE = {str(k + 2): c for k, (c, *_) in enumerate(HOJAS)}
PARTES = [('2.04.A', 'Uso del suelo'), ('2.04.B', 'Clima'), ('2.04.C', 'Accesibilidad y dinámica económica'), ('2.04.D', 'Acceso a servicios públicos'), ('2.04.E', 'Recursos e insumos para el proyecto'),
          ('3.06.A', 'Plan operativo aprobado'), ('3.06.B', 'Mantenimiento de los activos esenciales'),
          ('5.01.A', 'Problema central y su indicador'), ('5.01.B', 'Causas del problema y su sustento'), ('5.01.C', 'Efectos del problema y su sustento'),
          ('5.02.A', 'Objetivo central'), ('5.02.B', 'Medios fundamentales y acciones'), ('5.02.C', 'Fines directos e indirectos'),
          ('7.02.A', 'Población por año'), ('7.02.B', 'Variables, parámetros y supuestos de la demanda'),
          ('9.01.A', 'Costo de las acciones por componente'), ('9.01.B', 'Otros costos de inversión'), ('9.04.A', 'Cronograma de inversión de las acciones (soles por periodo)'),
          ('9.04.B', 'Cronograma de los otros costos de inversión (soles por periodo)'), ('9.04.C', 'Control concurrente y aporte de los beneficiarios'),
          ('10.01.A', 'Descripción de los beneficios sociales'), ('10.01.B', 'Beneficios sociales por año'), ('10.02.A', 'Costos de inversión a precios sociales'), ('10.02.B', 'Costos de operación y mantenimiento a precios sociales'),
          ('10.03.A', 'Flujo de la alternativa 1'), ('10.03.B', 'Flujo de la alternativa 2'), ('10.03.C', 'Flujo de la alternativa 3')]


def indicaciones():
    """Un archivo por numeral, y la lista de secciones."""
    texto = (SALIDA / 'indicaciones.md').read_text(encoding='utf-8')
    formato = openpyxl.load_workbook(B.FUENTE, data_only=True)[B.CONC]['B6'].value
    texto = texto.replace('@CONCLUSIONES@', re.sub(r'\s*\n\s*', '\n', formato.split('en términos de lo siguiente:')[-1].strip()))
    (SALIDA / 'instructivo').mkdir(exist_ok=True)
    for f in (SALIDA / 'instructivo').glob('*.md'):
        f.unlink()
    trozos = re.findall(r'^# (\d+(?:\.\d\d)?) (.+)\n([\s\S]*?)(?=^# |\Z)', texto, re.M)
    ids = {t[0] for t in trozos}
    out = []
    for nid, titulo, cuerpo in trozos:
        archivo = f'instructivo/{nid}.md'
        (SALIDA / archivo).write_text(f'# {nid} {titulo}\n\n{cuerpo.strip()}\n', encoding='utf-8', newline='\n')
        f1, f2 = FILAS_P.get(nid, (0, 0))
        out.append({'id': nid, 'titulo': titulo, 'padre': C.padre_de(nid, ids), 'archivo': archivo, 'caracteres': len(cuerpo.strip()), 'filaIni': f1, 'filaFin': f2})
    por_id = {s['id']: s for s in out}
    for nid, titulo in PARTES:
        padre = por_id[C.padre_de(nid, por_id)]
        out.append({'id': nid, 'titulo': titulo, 'padre': padre['id'], 'archivo': padre['archivo'], 'caracteres': padre['caracteres'], 'filaIni': 0, 'filaFin': 0})
    return sorted(out, key=lambda s: C.orden(s['id']))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    base = C.Base(XLSX)
    secciones = indicaciones()
    titulos = {s['id']: s['titulo'] for s in secciones}
    por_id = {s['id']: s for s in secciones}
    for num, cod in HOJA_DE.items():
        titulo = next(t for c, _, t, _ in HOJAS if c == cod)
        secciones.append({'id': cod, 'titulo': titulo, 'padre': None, 'archivo': por_id[num]['archivo'], 'caracteres': por_id[num]['caracteres'], 'filaIni': 0, 'filaFin': 0})

    def lista(hoja, datos, codigo=None):
        ws = base.wb[hoja]
        cs = [C.campo(base, ws, *d, codigo=codigo) for d in datos]
        assert len({c['id'] for c in cs}) == len(cs), ('campos repetidos', hoja)
        for c in cs:
            assert c['seccion'] in titulos, ('sección sin título', c['id'], c['seccion'])
        # las celdas desbloqueadas y los campos son las mismas, en los dos sentidos (el croquis y las firmas no son campos)
        tapadas = {f'{get_column_letter(k)}{r}' for m in ws.merged_cells.ranges for r in range(m.min_row, m.max_row + 1)
                   for k in range(m.min_col, m.max_col + 1) if (r, k) != (m.min_row, m.min_col)}
        libres = {x.coordinate for x in list(ws._cells.values()) if x.protection.locked is False} - tapadas
        faltan = libres - {c['celda'] for c in cs} - set(B.EDITABLES.get(hoja, []))
        assert not faltan, (hoja, 'celdas de ingreso sin campo', sorted(faltan)[:20])
        return cs

    campos = lista(B.P, generales())
    ciai = json.loads((SALIDA.parent / 'fte-ciai' / 'anexos.json').read_text(encoding='utf-8'))
    anexos = {'catalogos': {'ubigeo': ciai['catalogos']['ubigeo']}, 'hojas': []}  # los 1 874 distritos del INEI
    for num, (cod, hoja, titulo, f) in zip(HOJA_DE, HOJAS):
        cs = lista(hoja, f() if f else [], cod)
        fs = C.filas_de_numerales(base.wb[hoja], titulos)
        propios = [i for i in titulos if i.split('.')[0] == num]
        bs = [{'id': i, 'titulo': titulos[i], **({'filaIni': fs[i][0], 'filaFin': fs[i][1]} if i in fs else {})} for i in sorted(propios, key=C.orden)]
        anexos['hojas'].append({'codigo': cod, 'hoja': hoja, 'titulo': titulo, 'bloques': bs, 'campos': cs, 'tablas': []})

    def escribir(nombre, datos):
        (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    escribir('campos.json', campos)
    escribir('secciones.json', secciones)
    escribir('anexos.json', anexos)
    print(f'campos.json: {len(campos)} campos de la hoja principal')
    for h in anexos['hojas']:
        print(f'  {h["codigo"]} {h["hoja"]}: {len(h["campos"])} campos; filas de {[b["id"] for b in h["bloques"] if "filaIni" in b]}')
    print(f'total: {len(campos) + sum(len(h["campos"]) for h in anexos["hojas"])}; secciones {len(secciones)}')


if __name__ == '__main__':
    main()
