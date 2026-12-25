"""Prepara la ficha en blanco (base.xlsx) de la plantilla fte-salud-mental a partir del formato oficial del MINSA
(FTE de Centros de Salud Mental Comunitaria, Informe N° D000011-2026-OGPPM-OPMI-MINSA).

El formato oficial (.xlsm) viene LLENO con el ejemplo de un CSMC real (nombres de responsables, códigos RENIPRESS, mapas,
costos) y con errores de fórmula. Aquí:
  a) limpiar_libro.py --reapuntar: vínculos externos (176), nombres rotos, calcChain;
  b) celdas de ingreso (INGRESOS): se vacían y quedan desbloqueadas; EDITABLES conserva su valor o su fórmula de fábrica y
     también se puede cambiar; todo lo demás queda bloqueado. Hojas protegidas sin contraseña;
  c) fórmulas corregidas (FORMULAS), cada una con su motivo; valores de fábrica sueltos (VACIAR);
  d) listas desplegables solo en celdas que se llenan; rotas fuera; LISTAS alinea las que no coincidían;
  e) erratas de los rótulos (TEXTOS) y textos fijos de una celda (VALORES);
  f) macros fuera (solo insertaban filas): el libro pasa a .xlsx; mapas de ejemplo, trazos de lápiz y nombres de personas
     (comentarios, propiedades del archivo) fuera;
  g) valores en caché recalculados con Collabora (--collabora URL).

Uso: python preparar_base.py [formato.xlsm] [salida.xlsx] [--collabora http://localhost:9980]
Las herramientas de bajo nivel (Hoja, Estilos, listas…) son las de fte-ciai/preparar_base.py.
"""
import importlib.util
import os
import re
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CONOCIMIENTO = os.path.normpath(os.path.join(AQUI, '..', '..'))
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'minsa', '1_FORMATO_FTE_CSMC.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
_spec = importlib.util.spec_from_file_location('preparar_ciai', os.path.join(AQUI, '..', 'fte-ciai', 'preparar_base.py'))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
celdas, col_letras, escapar = H.celdas, H.col_letras, H.escapar

A, P, ALT, G, SH, SI, SJ, SK = 'Sección A', 'FTE Sección B-F', 'Alt 2', 'Sección G', 'Sección H', 'Sección I', 'Sección J', 'Sección K'
DEM = 'Dem 1'


def filas(cols, *tramos):
    """'M N', (122,142), 150 → ['M122:M142','N122:N142','M150','N150']"""
    out = []
    for t in tramos:
        a, b = t if isinstance(t, tuple) else (t, t)
        out += [f'{c}{a}:{c}{b}' if b > a else f'{c}{a}' for c in cols.split()]
    return out


# Años 1 a 13 y periodos 1 a 12 de los cuadros de costos (las columnas no son correlativas).
AN1 = 'I K M O Q S U W Y Z AB AC AE'.split()
AN2 = 'I K M O Q S U W Y AA AC AD AF'.split()
PER1 = 'I J L M N P R T V X Y AA'
PER2 = 'I J L M N P R T V X Z AB'
FISICO = 'L M N O P Q R S T U V W'
EDADES = [f'{col_letras(c)}{{0}}:{col_letras(c)}{{1}}' for c in range(9, 42)]  # I a AO
CARTERA = [(102, 122), 124, (126, 132), (134, 138), 140, (142, 144)]  # G2.3: las filas que faltan son títulos
TABLAS_H = [(37, 47), (54, 64), (73, 83), (91, 101)]

INGRESOS = {
    A: ['C6', 'C10', 'C14', 'C18', 'I18'],
    P: ['I5', 'Q21', *filas('K AA', (30, 33)), 'K37:K41', *filas('Q U X', (50, 55)), 'AA51', 'AD51', 'AE62', 'C71', 'W71',
        *filas('K L M N O', (75, 79), 89, 90), *filas('N O P Q R', (95, 115)), 'D119', *filas('M N R T W Z AC', (122, 142)),
        *filas('C F I L O', (161, 165)), 'D173', 'J182', 'C186', 'K186', 'M186', 'O186', *filas('J Q U AA', (192, 204)),
        'K210', 'T210', *filas('N S', (219, 222), (224, 227), 228),
        *filas('V', 346, 348, 352, 354, 358, 377, 378, 380, 381, 382, 384, 385, 390, 394, 395, 397, 404, 408),
        'I418', 'D421', 'I430', 'D432', *filas('N O P Q', (440, 447)), *filas('C G M P S', (451, 456)),
        *filas('T X', (461, 468)), 'X470', 'X471', *filas('T', (472, 479), 481, 482),
        *filas('U W', (489, 496), 498, 499, (500, 507), 509, 510, (512, 516)), *filas('Y Z', 489, 499, 500, 509, 510),
        *filas('AB AD', 489, 499, 500, 509, 510, (512, 516)), 'I523', 'I524', 'I525',
        *filas(FISICO, (530, 540)), *filas(PER1, (545, 555)), 'I572:I575', *filas(' '.join(AN1), (580, 581)),
        'D621:D626', 'P631', 'T633', 'S635', *filas('C I U X AA', (639, 643)), 'J659:J661', 'J663', 'H671', 'H673', 'C676',
        'W687:W692', 'W694:W704', 'O707'],
    ALT: ['D5', 'D8', 'M17', 'D19', *filas('N O P Q', (27, 34)), *filas('C G M P S', (38, 43)), *filas('T X', (48, 55)),
          'X57', 'X58', *filas('T', (59, 66), 68, 69), *filas('U W', (76, 83), 85, 86, (87, 94), 96, 97, (99, 103)),
          *filas('Y AA', 76, 86, 87, 96, 97), *filas('AC AE', 76, 86, 87, 96, 97, (99, 103)), 'I110', 'I111', 'I112',
          *filas(FISICO, (117, 127)), *filas(PER2, (132, 142)), 'P206', 'T208', 'S210', *filas('C I U X AB', (214, 218))],
    G: ['D7', 'E7', 'D8', 'E8', 'D9', 'D10', 'F9:F15', 'C19', 'C24:C28', *[e.format(24, 28) for e in EDADES],
        *filas('AP AQ AR AS AT AV AW AX AY', (24, 28)), *filas('J S AB', 41, 54),
        *filas('C H I J K L M N O P Q R S T U V W X Z AA AB AD AE AF AG AH', (43, 47)),
        *filas('C H I J K L M N O Q R S T U V W X Z AA AB AC AD AE AF AG AH', (56, 60)),
        *filas('J N S W AC AH', 48, 49, 61, 62), *filas('C E', (90, 97)), *filas('E F G H I J', *CARTERA),
        *filas('E J', 150, 151), *filas('C F', (155, 164)), 'F165', *filas('F G H I J', 172, 173)],
    SH: [*filas('C D E F', (8, 28)), *filas('G H I T U V', *TABLAS_H)],
    SJ: [*filas('C', 28, 29, (31, 40), 43), *filas('C D E F G H I J K L M N O', 70, 71, (73, 82), 85), 'C91:C103'],
    SK: ['D5', 'B8', 'E13', 'E14', 'F14', 'E15', 'B17', 'E23', 'J23:J27', 'B33', *filas('C F I L', 30), *filas('H I J', (40, 42), (77, 86), 88, 89),
         *filas('D E F G H I K M O', (48, 66)), *filas('H I K M O', 68, 69)],
}

# Se pueden cambiar, pero conservan su valor o su fórmula: textos generales del formato, parámetros epidemiológicos
# nacionales y proyecciones que repiten el año anterior.
EDITABLES = {
    P: ['L148', 'L153:L156', *filas('W', 346, 352, 358, 382, 384, 385, 388, 390, 394, 397, 404, 408), 'W377', 'W378', 'W380', 'W381',
        *filas('R', (472, 479), 481, 482), *filas(' '.join(AN1[1:]), (572, 575)), *filas(' '.join(AN1), 564, 587), 'F711', 'U711'],
    ALT: [*filas('R', (59, 66), 68, 69), *filas(' '.join(AN2), (159, 162), 151, (167, 168), 174)],
    G: [*filas('I L', (155, 164))],
    SH: ['A2'],
    SI: ['C8', *filas('N', 12, 14, 18, 20, 24, 43, 44, (46, 48), 50, 51, 56, 60, 61, 63, 70, 74),
         *filas('O', 12, 18, 24, 43, 44, (46, 48), 50, 51, 54, 56, 60, 63, 70, 74)],
    SJ: [f'{c}{a}:{c}{b}' for c in 'DEFGHIJKLMNO' for a, b in ((28, 29), (31, 40))],
}

# Restos del ejemplo en celdas que no se llenan.
VACIAR = {P: ['X486', 'AI554', 'AI556', 'AI558'], ALT: ['X73'], SH: ['J37']}

VALORES = {
    P: {'I89': 'Atenciones', 'V464': 'm2'},
    ALT: {'V51': 'm2'},
    SH: {'A33': 'Consulta Externa: consultorios', 'A50': 'Consulta Externa: salas (acogida, seguimiento, evaluación integral)',
         'N50': 'Farmacia'},
    G: {'B95': '06', 'B96': '07', 'B97': '08'},
}

FORMULAS = {n: {} for n in (P, ALT, G, SH, SI, DEM)}
AGREGADAS = set()


def pon(hoja, ref, formula, motivo, nueva=False):
    FORMULAS[hoja][ref] = (formula, motivo)
    if nueva:
        AGREGADAS.add((hoja, ref))


def _formulas():
    d = 'sin datos daba #DIV/0!'
    # --- Demanda
    for r in range(9, 22):
        pon(DEM, f'D{r}', f'D{r - 1}*(1+PDE!$D$4)', 'la población adulta sumaba 1,012 personas por año en vez de crecer a la tasa')
    for r in range(51, 65):
        q = r - 23
        pon(DEM, f'D{r}', f'$D$49*$D$50*((D{q}/$D$27)+(J{q}/$J$27))', 'faltaba un paréntesis: la parte de medicina familiar quedaba sin multiplicar')
    for f in (253, 257, 261):
        n = {253: 194, 257: 196, 261: 198}[f]
        pon(P, f'L{f}', f"'Dem 1'!J{n}", 'el año 3 leía el año 1')
    pon(P, 'Y60', "'Sección G'!H29", 'solo sumaba cuatro de los cinco establecimientos que refieren')
    for c in range(42, 52):
        L = col_letras(c)
        pon(G, f'{L}29', f'SUM({L}24:{L}28)', 'no sumaba todos los establecimientos que refieren')
    for c, n in (('H', 2), ('J', 3), ('L', 4)):
        pon(G, f'{c}15', f'IFERROR(VLOOKUP(F15,UBIGEO!$A$2:$D$2090,{n},FALSE),"")', 'la fila 15 leía otro libro', nueva=c == 'H')
    for c, n in (('F', 7), ('G', 3)):
        pon(G, f'{c}151', f'IFERROR(VLOOKUP(E151,ES!$A$2:$G$9061,{n},FALSE),"")', 'la segunda fila no buscaba el nombre', nueva=True)
    for r in range(155, 166):
        pon(G, f'G{r}', f'IFERROR(F{r}/$F$166,0)', d)
    for r in (172, 173):
        pon(G, f'K{r}', f'IFERROR(AVERAGE(F{r}:J{r}),0)', d)
        pon(G, f'L{r}', f'IFERROR(K{r}/$K$174,0)', d)
    # --- Sección H
    for r in range(8, 29):
        pon(SH, f'I{r}', f'IF(OR(E{r}="",G{r}=0),"",IF(H{r}/G{r}>=-0.1,1,0))',
            'el cociente estaba invertido (área requerida entre brecha): un ambiente con 1 % menos de área salía como que no cumple')
    # --- Sección I: repite la E2.4.1
    for r in (12, 14, 18, 20, 24, 43, 44, *range(46, 49), 50, 51, 56, 60, 61, 63, 70, 74):
        pon(SI, f'N{r}', f"IF('FTE Sección B-F'!V{r + 334}=\"\",\"\",'FTE Sección B-F'!V{r + 334})",
            'la Sección I es el mismo PMF de E2.4.1: la cantidad se escribe una sola vez', nueva=True)
    pon(SI, 'E6', "'Sección G'!E19", 'nombre del CSMC', nueva=True)
    pon(SI, 'K6', "IF('Sección G'!C19=\"\",\"\",'Sección G'!C19)", 'código RENIPRESS', nueva=True)
    pon(SI, 'F7', "IF('FTE Sección B-F'!T71=\"\",\"\",'FTE Sección B-F'!T71&\", \"&'FTE Sección B-F'!P71&\", \"&'FTE Sección B-F'!M71)", 'distrito, provincia y departamento', nueva=True)

    # --- Costos, una alternativa por hoja
    def costos(h, an, per, f):
        n = f"'{P}'!$XFD$218" if h == ALT else '$XFD$217'
        U, W = f['total'], f['total']
        ini, fin = per[0], per[-1]
        for i, c in enumerate(per):
            abs_ = f'${f["tot"]}${f["suma"]}'
            pon(h, f'{c}{f["suma"] + 1}', f'IF({abs_}=0,0,{c}{f["suma"]}/{abs_})', d)
            pon(h, f'{c}{f["suma"] + 2}', f'{c}{f["suma"] + 1}*$W${W}', 'referencia fija al costo social total')
        # inversión por año: 4 trimestres por año; con periodos mensuales los 12 caen en el año 1
        s = f['suma'] + 2
        tr = [f'SUM({per[0]}{s}:{per[3]}{s})', f'SUM({per[4]}{s}:{per[7]}{s})', f'SUM({per[8]}{s}:{per[11]}{s})']
        m = 'con periodos mensuales repartía los 12 meses en tres años'
        pon(h, f'{an[0]}{f["inv"]}', f'IF($I${f["tipo"]}="meses",SUM({ini}{s}:{fin}{s}),{tr[0]})', m)
        for k in (1, 2):
            pon(h, f'{an[k]}{f["inv"]}', f'IF($I${f["tipo"]}="meses",0,{tr[k]})', m)
        for i, c in enumerate(an):
            y = i + 1
            eq = f'SUM($U${f["eq"][0]}:$V${f["eq"][1]})'
            r = f['rei']
            m = ('20 % del equipamiento en el año 5 y 30 % en el año 9 de operación (instructivo); estaba fijo en los años 9 y 12 '
                 'y sumaba el costo de mercado con el social')
            pon(h, f'{c}{r}', f'IF({y}={n}+5,0.2,IF({y}={n}+9,0.3,0))*{eq}', m, nueva=True)
            pon(h, f'{c}{r + 1}', f'{c}{r}', m, nueva=True)
            pon(h, f'{c}{r + 2}', f'{c}{r + 1}*0.847', m, nueva=True)
            pon(h, f'{c}{f["inv"] + 1}', f'{c}{r + 2}', m, nueva=True)
            m = 'el mantenimiento y la operación empezaban siempre en el año 4, aunque la ejecución durara 1 o 2 años'
            for q, t in ((0, 0.008), (1, 0.01)):
                pon(h, f'{c}{f["man"] + q}', f'IF({y}>{n},${f["tot"]}${f["suma"]}*{t},0)', m, nueva=True)
            pon(h, f'{c}{f["inv"] + 2}', f'IF({y}>{n},{c}{f["soc"]},0)', m, nueva=True)
        pon(h, f'M{f["inv"] + 4}', f'ROUND(SUM(I{f["inv"]}:N{f["inv"]})-W{W},2)', 'diferencias de redondeo')
        pon(h, f'O{f["inv"] + 4}', f'IF(M{f["inv"] + 4}<>0,"error: la inversión por años debe ser igual al costo social total (W{W})","")', 'citaba una celda que no existe')
        pon(h, f'J{f["et"]}', f'IFERROR({f["pet"]},0)', d)

    costos(P, AN1, PER1.split(), dict(total=517, suma=556, tot='AB', tipo=524, inv=609, eq=(500, 507), rei=564, man=595, soc=605,
                                     et=518, pet='U512/(U497+U498+U508)'))
    costos(ALT, AN2, PER2.split(), dict(total=104, suma=143, tot='AC', tipo=111, inv=196, eq=(87, 94), rei=151, man=182, soc=192,
                                      et=105, pet='U99/(U84+U85+U95)'))
    pon(P, 'W486', 'IFERROR(W489/U489,"")', d)
    pon(P, 'AD547', '(U500+U501+U502+U505+U506+U507)-AB547', 'faltaba el equipamiento biomédico')
    pon(ALT, 'U95', 'SUM(U87:V94)', 'faltaba el equipamiento biomédico')
    pon(ALT, 'W95', 'SUM(W87:X94)', 'faltaba el equipamiento biomédico')
    pon(ALT, 'AE134', '(U87+U88+U89+U92+U93+U94)-AC134', 'mezclaba mobiliario con equipamiento')
    pon(ALT, 'AE135', '(U90+U91)-AC135', 'mezclaba equipamiento con mobiliario')
    # la situación sin proyecto es la misma en las dos alternativas
    for a1, a2 in zip(AN1, AN2):
        for k in range(4):
            pon(ALT, f'{a2}{159 + k}', f"'{P}'!{a1}{572 + k}", 'la situación sin proyecto es la misma en las dos alternativas')
        for k in range(2):
            pon(ALT, f'{a2}{167 + k}', f"'{P}'!{a1}{580 + k}", 'la situación sin proyecto es la misma en las dos alternativas', nueva=True)
    # indicador de eficacia: atenciones de los años de operación
    for h, ref, q, n in ((P, 'I650', '', '$XFD$217'), (ALT, 'I225', f"'{P}'!", f"'{P}'!$XFD$218")):
        suma = {k: '+'.join(f'SUM({q}{c}{x}:V{y})' for x, y in ((235, 247), (249, 251), (253, 253), (255, 255), (257, 257), (259, 259), (261, 261)))
                for k, c in ((1, 'K'), (2, 'L'), (3, 'M'))}
        pon(h, ref, f'IF({n}=1,{suma[1]},IF({n}=2,{suma[2]},{suma[3]}))', 'sumaba siempre los años 4 a 13, aunque la operación empezara antes')
    for r in (391, 392):
        pon(P, f'N{r}', f'IFERROR(K{r}/M{r},"")', d)
    for r in (25, 26, 27, 28, 42, 57, 58):
        pon(SI, f'I{r}', f'IFERROR(G{r}/H{r},"")', d)
    for h, refs in ((P, (('I651', 'I649/I650'), ('I653', 'I649/I652'))), (ALT, (('I226', 'I224/I225'), ('I228', 'I224/I227')))):
        for ref, f in refs:
            pon(h, ref, f'IFERROR({f},0)', d)


_formulas()

# Años de ejecución de cada alternativa (E2.1): de 1 a 3; sin duraciones, 3 como en el formato.
AUXILIARES = {P: {'XFD217': 'IF(P217>0,MIN(3,ROUNDUP(P217/12,0)),3)', 'XFD218': 'IF(U217>0,MIN(3,ROUNDUP(U217/12,0)),3)'}}

_MEDIDAS = '"Muro de contención,Desvío de cauce,Instalación de pilotes,Instalación de geomallas,Siembra de árboles,Sensibilización,Convenio,Cesión en uso"'
_CLASE = '"Mutuamente excluyente,Complementaria,Independiente"'
COMBINAR = {P: [f'R{r}:AE{r}' for r in (98, 99, 100, 110, 111, 112)] + [f'{a}{r}:{b}{r}' for r in (52, 53, 54) for a, b in (('U', 'W'), ('X', 'Y'))]}

LISTAS = {P: {'X639:X643': _MEDIDAS, 'Q192:Q204': _CLASE, 'AA192:AA204': _CLASE}, ALT: {'X214:X218': _MEDIDAS}}

TEXTOS = {
    'Atemción': 'Atención', 'adolesncentes': 'adolescentes', 'prubas': 'pruebas', 'Actidad': 'Actividad', 'INVERSIONBES': 'INVERSIONES',
    'Reisgo': 'Riesgo', 'Cengtro': 'Centro', 'Beneficirio': 'Beneficiario', 'ADCCIONES': 'ADICCIONES', 'Mobiliairio': 'Mobiliario',
    'Mobiliairo': 'Mobiliario', 'Establecimito': 'Establecimiento', 'Psqiuitria': 'Psiquiatría', 'altervativas': 'alternativas',
    'pretoleo': 'petróleo', 'trabajardor': 'trabajador', 'esudio': 'estudio', 'VALORACÍON': 'VALORACIÓN', 'PREVENCIÓIN': 'PREVENCIÓN',
}

PROTECCION = {n: '<sheetProtection sheet="1" scenarios="1" formatCells="0" formatColumns="0" formatRows="0"/>' for n in (G, SK)}  # llevan mapas


# Cronograma físico: el formato muestra enteros y un avance de 0.2 (una supervisión en 5 meses) se veía como «0». Con #,##0.00.
DECIMALES = {P: ['L530:W540'], 'Alt 2': ['L117:W127']}


def preparar(fuente, salida):
    tmp = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
    tmp.close()
    try:
        print('a) limpiar_libro:', H.limpiar(fuente, tmp.name))
        with zipfile.ZipFile(tmp.name) as z:
            files = {n: z.read(n) for n in z.namelist()}
            fechas = {i.filename: i.date_time for i in z.infolist()}
    finally:
        os.unlink(tmp.name)

    hojas = H.hojas_del_libro(files)
    estilos = H.Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'agregadas', 'listas', 'listas_rotas', 'listas_repuestas',
                            'auxiliares', 'combinadas', 'estilos_columna', 'textos'), 0)
    for nombre in [*INGRESOS, *EDITABLES, *VACIAR, *VALORES, *FORMULAS, *LISTAS, *AUXILIARES]:
        assert nombre in hojas, ('no está la hoja', nombre)

    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        h = H.Hoja(xml)
        ingresos, editables = set(celdas(INGRESOS.get(nombre, []))), set(celdas(EDITABLES.get(nombre, [])))
        libres = ingresos | editables
        assert not ingresos & editables, (nombre, 'ingreso y editable', ingresos & editables)
        for m in re.finditer(r'<mergeCell\b[^>]*\bref="([^"]+)"', xml):
            tapadas = set(celdas([m.group(1)])[1:]) & libres
            assert not tapadas, (nombre, 'celda que se llena tapada por', m.group(1), tapadas)
        vaciar, valores, formulas = set(VACIAR.get(nombre, [])), VALORES.get(nombre, {}), FORMULAS.get(nombre, {})
        assert not ingresos & (set(valores) | set(formulas)), (nombre, 'ingreso con fórmula', ingresos & set(formulas))
        decimales = set(celdas(DECIMALES.get(nombre, [])))
        for ref, f in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ref
            c[1] = f'<f>{escapar(f)}</f>'
            cuenta['auxiliares'] += 1
        for ref in [*libres, *formulas, *valores]:
            h.celda(ref, crear=True)
        # las fórmulas compartidas de una celda que cambia se escriben enteras en este formato: no hay (se comprueba abajo)
        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{col_letras(col)}{n}'
                if ref in formulas:
                    tenia = dentro is not None and '<f' in dentro
                    assert tenia or (nombre, ref) in AGREGADAS, (nombre, ref, 'no tenía fórmula')
                    a, dentro = H.sin_tipo(a), f'<f>{escapar(formulas[ref][0])}</f>'
                    cuenta['formulas' if tenia else 'agregadas'] += 1
                elif ref in valores:
                    a, dentro = H.sin_tipo(a) + ' t="inlineStr"', f'<is><t>{escapar(valores[ref])}</t></is>'
                elif ref in ingresos or ref in vaciar:
                    if dentro:
                        cuenta['vaciadas'] += 1
                    a, dentro = H.sin_tipo(a), None
                elif dentro is not None and '<f' in dentro and col < 16384:
                    dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                    a = H.sin_tipo(a)
                s, libre = H.estilo_de(a), ref in libres
                if estilos.bloqueado(s) == libre:
                    a = H.con_estilo(a, estilos.con_bloqueo(s, not libre))
                    cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
                if ref in decimales:
                    a = H.con_estilo(a, estilos.con_formato(H.estilo_de(a), 4))
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')

        nuevo = H.combinar(h.xml(), COMBINAR.get(nombre, []), cuenta)
        nuevo = H.listas(nuevo, LISTAS.get(nombre, {}), libres, cuenta)
        nuevo = H.bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = H.proteger(nuevo)
        if nombre in PROTECCION:
            nuevo = nuevo.replace(H.PROTECCION, PROTECCION[nombre])
        compartidas = re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo)
        maestras = {re.search(r'\bsi="(\d+)"', t).group(1) for t in compartidas if ' ref="' in t}
        huerfanas = {re.search(r'\bsi="(\d+)"', t).group(1) for t in compartidas} - maestras
        assert not huerfanas, (nombre, 'fórmulas compartidas sin maestra', huerfanas)
        nuevo = re.sub(r'\s+macro="[^"]*"', '', nuevo)
        nuevo = re.sub(r'\s+tabSelected="[01]"', '', nuevo)
        nuevo = re.sub(r'(<sheetPr\b[^>]*?)\s+codeName="[^"]*"', r'\1', nuevo)
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')
    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')

    ss = files['xl/sharedStrings.xml'].decode('utf-8')
    for mal, bien in TEXTOS.items():
        assert mal in ss, ('no está el texto', mal)
        cuenta['textos'] += ss.count(mal)
        ss = ss.replace(mal, bien)
    files['xl/sharedStrings.xml'] = ss.encode('utf-8')

    quitar_partes(files, hojas)
    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', f'<workbookView activeTab="{list(hojas).index(P)}"', wb, count=1)
    wb = re.sub(r'(<workbookPr\b[^>]*?)\s+codeName="[^"]*"', r'\1', wb)
    wb = re.sub(r'<x15ac:absPath\b[^>]*/>', '', wb)  # carpeta de la computadora de quien lo guardó
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    H.escribir(salida, files, fechas)
    total = sum(len(set(celdas(r))) for r in INGRESOS.values())
    print(f'b) celdas de ingreso {total} en {len(INGRESOS)} hojas ({cuenta["vaciadas"]} traían datos del ejemplo); editables con valor de fábrica '
          f'{sum(len(celdas(r)) for r in EDITABLES.values())}; bloqueadas {cuenta["bloqueadas"]}, desbloqueadas {cuenta["desbloqueadas"]}')
    print(f'c) fórmulas corregidas {cuenta["formulas"]}, agregadas {cuenta["agregadas"]}, auxiliares {cuenta["auxiliares"]}')
    print(f'd) celdas con lista {cuenta["listas"]}; validaciones rotas quitadas {cuenta["listas_rotas"]}; alineadas {cuenta["listas_repuestas"]}')
    print(f'e) rótulos corregidos {cuenta["textos"]}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def quitar_partes(files, hojas):
    """f) macros, mapas y trazos del ejemplo, comentarios encadenados y nombres de personas."""
    def quitar(patron):
        for n in [n for n in files if re.search(patron, n)]:
            del files[n]
        for n in [n for n in files if n.endswith('.rels')]:
            s = files[n].decode('utf-8')
            files[n] = re.sub(r'<Relationship\b[^>]*Target="[^"]*(?:' + patron + r')[^"]*"[^>]*/>', '', s).encode('utf-8')
        ct = files['[Content_Types].xml'].decode('utf-8')
        files['[Content_Types].xml'] = re.sub(r'<Override\b[^>]*PartName="[^"]*(?:' + patron + r')[^"]*"[^>]*/>', '', ct).encode('utf-8')

    quitar('vbaProject|vbaData|customUI')
    quitar('threadedComments/|persons/')
    ct = files['[Content_Types].xml'].decode('utf-8')
    files['[Content_Types].xml'] = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml',
                                              'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml').encode('utf-8')
    for hoja in (G, SK):
        rels = files[hojas[hoja].replace('worksheets/', 'worksheets/_rels/') + '.rels'].decode('utf-8')
        dib = 'xl/drawings/' + re.search(r'\.\./drawings/(drawing\d+\.xml)"', rels).group(1)
        s = files[dib].decode('utf-8')
        files[dib] = re.sub(r'(<xdr:wsDr\b[^>]*>).*</xdr:wsDr>', r'\1</xdr:wsDr>', s, flags=re.S).encode('utf-8')
        files.pop(dib.replace('drawings/', 'drawings/_rels/') + '.rels', None)
    quitar(r'ink/ink\d+\.xml')
    usadas = {os.path.basename(t) for n, d in files.items() if n.endswith('.rels') for t in re.findall(r'Target="[^"]*media/([^"]+)"', d.decode('utf-8'))}
    for n in [n for n in files if n.startswith('xl/media/') and os.path.basename(n) not in usadas]:
        del files[n]
    for n in [n for n in files if re.match(r'xl/comments\d+\.xml$', n)]:
        s = re.sub(r'<author>[^<]*</author>', '<author>MINSA</author>', files[n].decode('utf-8'))
        s = re.sub(r'\[Comentario encadenado\].*?</t>', 'Dimensionar todos los establecimientos de salud del ámbito.</t>', s, flags=re.S)
        files[n] = s.encode('utf-8')
    core = files['docProps/core.xml'].decode('utf-8')
    core = re.sub(r'(<dc:creator>|<cp:lastModifiedBy>)[^<]*', r'\1MINSA', core)
    files['docProps/core.xml'] = core.encode('utf-8')
    for n in ('xl/printerSettings',):
        assert n not in files


if __name__ == '__main__':
    argv = sys.argv[1:]
    collabora = None
    if '--collabora' in argv:
        i = argv.index('--collabora')
        collabora = argv[i + 1]
        del argv[i:i + 2]
    sys.stdout.reconfigure(encoding='utf-8')
    salida = argv[1] if len(argv) > 1 else SALIDA
    preparar(argv[0] if argv else FUENTE, salida)
    if collabora:
        H.recalcular(salida, collabora)
