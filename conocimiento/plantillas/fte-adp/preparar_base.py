"""Arma la ficha en blanco (base.xlsx) de la FTE «Apoyo al Desarrollo Productivo Agropecuario / Forestal
Sostenible» (MIDAGRI) a partir del formato oficial (.xlsm).

El formato oficial no se puede usar tal cual en la plataforma:
  - trae un caso de ejemplo cargado (café en San Ramón, papa/cuy/achiote en las hojas de VNP…);
  - muestra y oculta filas con macros (VBA) según contadores («Número de localizaciones a analizar»…), y las
    macros no corren en Collabora;
  - tiene un vínculo a un libro externo y nombres definidos rotos (Collabora abre un aviso modal);
  - pesa 29 MB, de los cuales 24 MB son las macros (imágenes de los formularios de ayuda).

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería las validaciones x14, los
controles y los formatos condicionales) y deja:
  a) sin vínculo externo, sin nombres rotos ni calcChain (conocimiento/herramientas/limpiar_libro.py);
  b) sin los datos del ejemplo: se vacían las celdas de ingreso (desbloqueadas y sin fórmula) de las hojas
     protegidas y, en las hojas sin proteger (VNP, Conclusiones), las celdas de dato; las casillas quedan sin
     marcar; no se tocan fórmulas, rótulos ni listas;
  c) visibles todas las filas que las macros mostrarían con los contadores al máximo, para las ALTERNATIVAS 1
     Y 2 (las alternativas 3 y 4 quedan ocultas: límite de esta primera versión); los contadores quedan en
     ese máximo;
  d) desbloqueadas las celdas de ingreso que las macros desbloqueaban al vuelo;
  e) sin macros (vbaProject.bin) ni llamadas a macros: el libro queda como .xlsx;
  h) con la fórmula que trae a 12.01 los beneficios directos (el valor neto de la producción incremental) desde
     la hoja Agricola, Pecuaria o Forestal según el tipo de proyecto: en el formato oficial lo hace una macro;
  i) con la alternativa 2 calculando su inversión, que en el formato oficial no sale (buscaba la naturaleza y
     el activo de sus metas físicas en una columna vacía, a partir del texto de la opción de 5.03, y usaba
     nombres sin definir): sus metas físicas (8.06, ANALISIS TÉCNICO!B126:E155) pasan a ser celdas de ingreso
     con las mismas listas y fórmulas de la alternativa 1, su costo se calcula igual que en la alternativa 1 y
     5.03 de la alternativa 2 usa la misma lista fija de acciones; además se repone la fórmula de una celda
     auxiliar que el formato trae pisada por un texto del ejemplo (PROBLEMA-OBJETIVO!X109);
  j) con cinco indicadores auxiliares en COSTO TOTAL!XFD2:XFD6 (fuera de lo que se ve) para las reglas de la
     revisión: % de módulos demostrativos, estructura de costos y costo directo por productor;
  k) sin espacios sobrantes en los nombres de las agencias agrarias y las municipalidades («AGENCIA AGRARIA
     OXAPAMPA »), en la lista desplegable y en la tabla de códigos a la vez: 3.01 busca el texto exacto y el código
     de la unidad productora daba #N/A al escribir el nombre como está en los documentos;
  f) sin los valores en caché de las fórmulas (eran los del ejemplo): Excel y Collabora las calculan al abrir.

  g) con los valores en caché de la ficha EN BLANCO (opción --collabora): el libro recién armado se manda a
     Collabora (convert-to), que lo recalcula, y de esa copia solo se toman los valores de las fórmulas. Así
     la plataforma sabe qué muestra el formato de fábrica (p. ej. los #DIV/0! de las hojas de VNP vacías) y
     no lo confunde con un error de quien llena. Sin --collabora la ficha sirve igual, pero sin esa línea
     de base.

Uso:
  python preparar_base.py [FORMATO_OFICIAL.xlsm] [SALIDA.xlsx] [--collabora http://localhost:9980]
  python preparar_base.py --mostrar-json     imprime las filas mostradas (para plantilla.json → mostrarFilas)
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CONOCIMIENTO = os.path.normpath(os.path.join(AQUI, '..', '..'))
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'midagri', '1_FORMATO_FTE_ADP_MIDAGRI.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

XFA = 16381  # primeras columnas auxiliares (celdas enlazadas a casillas y botones de opción: XFA:XFD)

# c) Filas que se muestran (alternativas 1 y 2, contadores al máximo). hoja → [(desde, hasta, qué)]
MOSTRAR = {
    'AREA DE ESTUDIO': [
        (20, 38, '2.01 localizaciones 2 a 20 del área de estudio'),
        (46, 63, '2.02 localizaciones 3 a 20 del área de influencia'),
        (81, 82, '2.04 tipos de suelo 3 y 4'),
        (96, 108, '2.04 servicios públicos, recursos e insumos y vías (filas 3 en adelante)'),
    ],
    'INVOLUCRADOS': [(32, 40, '4.03 involucrados 2 a 10')],
    'PROBLEMA-OBJETIVO': [
        (35, 35, '5.01 efecto indirecto 2 del primer efecto directo'),
        (37, 39, '5.01 segundo efecto directo y sus efectos indirectos'),
        (89, 89, '5.02 fin indirecto 2'),
        (91, 93, '5.02 fines del segundo efecto directo'),
        (109, 118, '5.03 alternativa 2'),
    ],
    'ANALISIS TÉCNICO': [(64, 68, '8.05 resumen de la alternativa 2'), (121, 157, '8.06 metas físicas de la alternativa 2')],
    'GESTIÓN': [
        (47, 79, '9.01 plan de implementación de la alternativa 2'),
        (157, 165, '9.02 modalidad de ejecución de la alternativa 2'),
        (218, 227, '9.05 fuente de financiamiento de la alternativa 2'),
    ],
    'SOSTENIBILIDAD': [(28, 36, '10.02 riesgos 2 a 10')],
    'COSTO TOTAL': [
        (25, 29, '11.01 alternativa 1: acciones de infraestructura 5 a 9'),
        (32, 36, '11.01 alternativa 1: medidas de reducción del riesgo (infraestructura) 2 a 6'),
        (56, 74, '11.01 alternativa 1: acciones intangibles 3 a 21'),
        (76, 81, '11.01 alternativa 1: medidas de reducción del riesgo (intangibles)'),
        (105, 194, '11.01 alternativa 2'),
        (435, 460, '11.02 operación y mantenimiento de la alternativa 2'),
        (528, 532, '11.03 alternativa 1: acciones de infraestructura 5 a 9'),
        (535, 539, '11.03 alternativa 1: medidas de reducción del riesgo (infraestructura)'),
        (543, 561, '11.03 alternativa 1: acciones intangibles 3 a 21'),
        (563, 568, '11.03 alternativa 1: medidas de reducción del riesgo (intangibles)'),
        (587, 661, '11.03 cronograma de inversión de la alternativa 2'),
        (822, 826, '11.04 alternativa 1: acciones de infraestructura 5 a 9'),
        (829, 833, '11.04 alternativa 1: medidas de reducción del riesgo (infraestructura)'),
        (837, 855, '11.04 alternativa 1: acciones intangibles 3 a 21'),
        (857, 862, '11.04 alternativa 1: medidas de reducción del riesgo (intangibles)'),
        (865, 918, '11.04 cronograma de metas físicas de la alternativa 2'),
    ],
    'EVALUACION SOCIAL': [(587, 605, '12.03 flujo de beneficios y costos de la alternativa 2')],
}
MOTIVO = (
    'El formato oficial muestra estas filas con macros (VBA) según un contador; las macros no corren en la '
    'plataforma, así que se dejan visibles con el contador al máximo (alternativas 1 y 2).'
)

# c) Contadores (solo los leían las macros; ninguna fórmula depende de ellos): quedan en las filas visibles.
CONTADORES = {
    'AREA DE ESTUDIO': {'W16': 20, 'W41': 20, 'W74': 4, 'K92': 10, 'Y92': 10, 'AM92': 8},
    'UNIDAD PRODUCTORA': {'P19': 3, 'P36': 15},
    'INVOLUCRADOS': {'F27': 10},
    'PROBLEMA-OBJETIVO': {'G20': 4, 'P96': 2},
    'SOSTENIBILIDAD': {'N23': 10},
    'COSTO TOTAL': {'M30': 6, 'M75': 6, 'M120': 6, 'M165': 6},
    'EVALUACION SOCIAL': {'L14': 1},
}

# b) Celdas desbloqueadas con un valor que NO es dato del ejemplo (se conservan).
CONSERVAR = {'AREA DE ESTUDIO': {'V114'}}
# Hojas protegidas donde lo desbloqueado no es dato (rótulos de las firmas, menú).
SIN_VACIAR = {'MENÚ', 'FIRMAS', 'Personal ', 'ANEXOS'}
# b) Fórmulas rotas de fábrica (#REF!) en celdas de ingreso: quedan como celdas vacías para llenar.
FORMULAS_ROTAS = {'EVALUACION SOCIAL': {'H33'}}
# h) Beneficios directos de 12.01 (fila 32, años 0 a 10 del flujo): en el formato oficial los copia una macro
#    desde la hoja de valor neto de la producción (VNP incremental = con proyecto − sin proyecto) que
#    corresponde al tipo de proyecto. Sin macros, lo hace esta fórmula.
VNP = "IF('DATOS GENERALES'!$M$57=\"AGRICOLA\",Agricola!{c}232,IF('DATOS GENERALES'!$M$57=\"PECUARIO\",Pecuaria!{c}232,IF('DATOS GENERALES'!$M$57=\"FORESTAL\",Forestal!{c}216,\"\")))"
# Metas físicas de la alternativa 2 (8.06): igual que la alternativa 1 (ver INGRESOS_NUEVOS).
ALT1_FACTOR = "IFERROR(VLOOKUP(D{f},'Base de datos'!$CC$3:$CD$23,2,FALSE),\"\")"
ALT1_UNIDAD = "IF(F{f}=\"\",\"\",IF(F{f}=\"Infraestructura\",\"Nro de estructuras \",IF(F{f}=\"Equipos\",\"Nro de equipos\",IF(F{f}=\"Vehiculos\",\"Nro de motos\",\"Nro de capacitaciones\"))))"
ALT1_DIMENSION = "IFERROR(IF(F{f}=\"\",\"\",IF(F{f}=\"Infraestructura\",\"metros\",\"\")),\"\")"
ALT2_FACTOR_COSTO = "IFERROR(INDEX('ANALISIS TÉCNICO'!$B$126:$M$155,MATCH({k},'ANALISIS TÉCNICO'!$M$126:$M$155,0),5),\"\")"
# j) Indicadores auxiliares de la alternativa 1 para la revisión (plantilla.json → revision.reglas), en la
#    columna XFD de COSTO TOTAL (fuera de lo que se ve, como las celdas enlazadas a las casillas):
PRODUCTORES = ("IF('DATOS GENERALES'!$M$57=\"AGRICOLA\",SUM(Agricola!$C$114:$C$123),"
               "IF('DATOS GENERALES'!$M$57=\"PECUARIO\",SUM(Pecuaria!$C$114:$C$123),\"\"))")
AUXILIARES = {
    'COSTO TOTAL': {
        # % del costo total que son los módulos demostrativos (con su parte de indirectos): tope 30 % (MEF, 2026)
        'XFD2': 'IFERROR(ROUND(100*SUMIF($E$21:$E$29,"Módulos demostrativos",$AA$21:$AA$29)/$M$103,1),"")',
        # % del costo total que son los costos directos: el instructivo recomienda 90 / 5 / 5
        'XFD3': 'IFERROR(ROUND(100*SUM($N$37,$N$82)/$M$103,1),"")',
        'XFD4': 'IFERROR(ROUND(100*SUM($M$45,$M$90)/$M$103,1),"")',  # % de costos indirectos
        'XFD5': 'IFERROR(ROUND(100*$M$101/$M$103,1),"")',  # % de otros costos
        # costo directo por productor (familias con proyecto de la hoja de VNP): el instructivo lo estima en 1.5 UIT
        'XFD6': f'IFERROR(IF($M$103="","",ROUND(SUM($N$37,$N$82)/{PRODUCTORES},2)),"")',
    },
    # Metas de 8.06 con un activo de infraestructura y sin dimensión física: el formato las costea por la
    # dimensión, así que su costo queda en 0 (le pasa a «Equipo de asistencia técnica», repetido en la lista).
    'ANALISIS TÉCNICO': {
        'XFD89': 'SUMPRODUCT(($F$89:$F$118="Infraestructura")*($K$89:$K$118="")*($D$89:$D$118<>""))',
        'XFD126': 'SUMPRODUCT(($F$126:$F$155="Infraestructura")*($K$126:$K$155="")*($D$126:$D$155<>""))',
    },
}
FORMULAS_NUEVAS = {
    'EVALUACION SOCIAL': {f'{c}32': VNP.format(c=c) for c in 'CDEFGHIJKLM'},
    # Defecto de fábrica: en la columna auxiliar X (acciones de la alternativa 1) la fila 109 trae escrito un
    # texto del ejemplo («ntación de pasantías ») en lugar de la fórmula de sus vecinas.
    # Y la numeración de las acciones de 5.03 (columnas auxiliares U y AD): si la alternativa no tenía acciones
    # excluyentes, contaba las filas vacías y la lista ordenada de acciones salía vacía.
    'PROBLEMA-OBJETIVO': {
        'X109': 'IFERROR(VLOOKUP(W109,$U$99:$V$128,2,FALSE),"")',
        **{f'U{r}': f'COUNTIF($T$98:T{r},"c")' for r in range(99, 129)},
        **{f'AD{r}': f'COUNTIF($AC$98:AC{r},"c")' for r in range(99, 129)},
    },
    # Alternativa 2 de 8.06: factor de producción, unidad de medida y unidad de la dimensión con las mismas
    # fórmulas de la alternativa 1 (de fábrica el factor usaba nombres sin definir, la unidad era siempre
    # «Unidad» y la de la dimensión salía de una tabla de otra ficha).
    'ANALISIS TÉCNICO': {
        **{f'F{126 + i}': ALT1_FACTOR.format(f=126 + i) for i in range(30)},
        **{f'H{126 + i}': ALT1_UNIDAD.format(f=126 + i) for i in range(30)},
        **{f'J{126 + i}': ALT1_DIMENSION.format(f=126 + i) for i in range(30)},
    },
    # Alternativa 2 de 11.01, tabla de infraestructura: de fábrica el factor era siempre «Infraestructura» (y el
    # costo, costo unitario × dimensión). Ahora trae el factor de la meta, como en la alternativa 1: solo la
    # infraestructura se costea por su dimensión; lo demás, por su cantidad.
    'COSTO TOTAL': {f'G{111 + i}': ALT2_FACTOR_COSTO.format(k=i + 1) for i in range(9)},
}
# h2) Celdas con fórmula de fábrica que pasan a ser de ingreso. Naturaleza y activo de las metas físicas de la
#     alternativa 2 (8.06): el formato oficial los buscaba en la columna Q de 5.02 (vacía) a partir del texto de
#     la opción elegida en 5.03 («a 1.1  Adquisicion Modulos demostrativos»), así que nunca aparecían ni se
#     costeaba la alternativa 2. Ahora se eligen de las mismas listas que en la alternativa 1 (filas 89-118), y
#     5.03 de la alternativa 2 usa la misma lista fija de acciones que la alternativa 1 (ver VALIDACIONES).
#     «modelo»: fila de la que se copia el estilo (celda de ingreso desbloqueada), columna a columna.
INGRESOS_NUEVOS = {'ANALISIS TÉCNICO': {'rangos': ['B126:E155'], 'modelo': 89}}
# h3) Listas: «cambiar» reemplaza la lista de una validación que ya existe (por su rango exacto); «agregar» pone
#     una validación de lista nueva.
LISTA_ACCIONES = "'Base de datos'!$BX$3:$BX$25"
VALIDACIONES = {
    'PROBLEMA-OBJETIVO': {'cambiar': {'F109:I138': LISTA_ACCIONES, 'J109:M138': LISTA_ACCIONES, 'N109:Q138': LISTA_ACCIONES}},
    'ANALISIS TÉCNICO': {'agregar': {'B126:C155': 'NATURALEZA12', 'D126:E155': "'Base de datos'!$CC$3:$CC$23"}},
}
# i) Nombres que el formato usa en fórmulas de la alternativa 2 y no define (vienen de otra ficha). Ya no los usa
#    ninguna fórmula de las metas (ver FORMULAS_NUEVAS); se dejan definidos por si otra celda los nombra.
NOMBRES_NUEVOS = {
    'Infraestructura': "'Base de datos'!$CC$3:$CC$19",  # activos de infraestructura y equipos (lo que no es intangible)
    'Intangibles': "'Base de datos'!$CC$20:$CC$22",
}
# b) Hojas sin proteger con datos del ejemplo: valor neto de la producción (VNP).
HOJAS_VNP = ['Agricola', 'Pecuaria', 'Forestal']
# b) Textos heredados de otra ficha (defensas ribereñas) en Conclusiones: queda solo el encabezado (1.ª línea)
#    o la celda vacía.
CONCLUSIONES = {'B12': 'titulo', 'B13': 'titulo', 'B14': 'titulo', 'B15': 'titulo', 'B19': 'vaciar', 'B20': 'vaciar',
                'B21': 'titulo', 'B22': 'titulo', 'B23': 'titulo'}

# d) Celdas de ingreso bloqueadas en el archivo guardado (las macros las desbloquean al marcar una casilla o
#    el formato las dejó bloqueadas por error).
DESBLOQUEAR = {
    'AREA DE ESTUDIO': ['G71'],  # fuente de información del croquis (2.03)
    'DATOS GENERALES': ['M57:T57'],  # tipo de proyecto (agrícola, pecuario, forestal): lista, bloqueada de fábrica
    'UNIDAD PRODUCTORA': ['B50:J50'],
    'COSTO TOTAL': ['F584:G584', 'F658:G658'],  # aporte de los beneficiarios (11.03), que se resta en F586 y F660
    'GESTIÓN': ['H190:J194', 'H196:J200'],  # estado situacional de las condiciones previas (9.03)
    'Protocolo final': ['K8:M8', 'K10:M18', 'K20:M33', 'K35:M43'],  # comentarios de cada criterio
}

# k) Nombres sin espacios de más («Base de datos»): lista desplegable (AS) y tablas de códigos (BM agencias, BJ
# municipalidades). No se toca AQ («MIDAGRI »): las fórmulas comparan ese texto con su espacio.
SIN_ESPACIOS = ['AS84:AS290', 'AS347:AS4214', 'BM6:BM237', 'BJ90:BJ2009']

CELDA = re.compile(r'<c\b([^>]*?)(/>|>(.*?)</c>)', re.S)
FILA = re.compile(r'<row\b([^>]*?)(/>|>(.*?)</row>)', re.S)


def col_num(letras):
    n = 0
    for ch in letras:
        n = n * 26 + ord(ch) - 64
    return n


def partir(ref):
    m = re.match(r'([A-Z]+)(\d+)$', ref)
    return col_num(m.group(1)), int(m.group(2))


def en_rangos(rangos):
    cajas = []
    for rg in rangos:
        a, b = (rg.split(':') + [rg])[:2]
        (c1, r1), (c2, r2) = partir(a), partir(b)
        cajas.append((c1, r1, c2, r2))
    return lambda col, fila: any(c1 <= col <= c2 and r1 <= fila <= r2 for c1, r1, c2, r2 in cajas)


def desescapar(s):
    return s.replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'").replace('&amp;', '&')


def escapar(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def hojas_del_libro(files):
    wb = files['xl/workbook.xml'].decode('utf-8')
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    destino = {}
    for m in re.finditer(r'<Relationship\b[^>]*>', rels):
        destino[re.search(r'\bId="([^"]+)"', m.group(0)).group(1)] = re.search(r'\bTarget="([^"]+)"', m.group(0)).group(1)
    out = {}
    for m in re.finditer(r'<sheet\b([^>]*)/>', wb):
        nombre = desescapar(re.search(r'\bname="([^"]*)"', m.group(1)).group(1))
        t = destino[re.search(r'\br:id="([^"]+)"', m.group(1)).group(1)].lstrip('/')
        out[nombre] = t if t.startswith('xl/') else 'xl/' + t
    return out


class Estilos:
    """cellXfs de styles.xml: saber si un estilo bloquea y crear su variante desbloqueada."""

    def __init__(self, xml):
        self.xml = xml
        self.m = re.search(r'<cellXfs\b[^>]*>(.*?)</cellXfs>', xml, re.S)
        self.xfs = [x.group(0) for x in re.finditer(r'<xf\b[^>]*?(?:/>|>.*?</xf>)', self.m.group(1), re.S)]
        self.nuevos = []
        self.cache = {}

    def bloqueado(self, i):
        xf = (self.xfs + self.nuevos)[i] if 0 <= i < len(self.xfs) + len(self.nuevos) else self.xfs[0]
        return not re.search(r'<protection\b[^>]*\blocked="(?:0|false)"', xf)

    def desbloqueado(self, i):
        if not self.bloqueado(i):
            return i
        if i in self.cache:
            return self.cache[i]
        xf = self.xfs[i]
        prot = '<protection locked="0"/>'
        if re.search(r'<protection\b', xf):
            xf = re.sub(r'<protection\b[^>]*?(?:/>|>.*?</protection>)', prot, xf, flags=re.S)
        elif xf.endswith('/>'):
            xf = xf[:-2] + f'>{prot}</xf>'
        else:
            xf = xf.replace('</xf>', f'{prot}</xf>')
        xf = re.sub(r'\bapplyProtection="[^"]*"', 'applyProtection="1"', xf) if 'applyProtection=' in xf else xf.replace('<xf', '<xf applyProtection="1"', 1)
        self.cache[i] = len(self.xfs) + len(self.nuevos)
        self.nuevos.append(xf)
        return self.cache[i]

    def a_xml(self):
        if not self.nuevos:
            return self.xml
        total = len(self.xfs) + len(self.nuevos)
        bloque = self.m.group(0)
        nuevo = re.sub(r'^<cellXfs\b[^>]*>', f'<cellXfs count="{total}">', bloque)
        nuevo = nuevo[: -len('</cellXfs>')] + ''.join(self.nuevos) + '</cellXfs>'
        return self.xml[: self.m.start()] + nuevo + self.xml[self.m.end():]


def estilo_de(attrs):
    m = re.search(r'\bs="(\d+)"', attrs)
    return int(m.group(1)) if m else 0


def con_estilo(attrs, s):
    return re.sub(r'\bs="\d+"', f's="{s}"', attrs) if re.search(r'\bs="\d+"', attrs) else f'{attrs} s="{s}"'


def sin_tipo(attrs):
    return re.sub(r'\s+t="[^"]*"', '', attrs)


def textos_compartidos(files):
    xml = files['xl/sharedStrings.xml'].decode('utf-8')
    out = []
    for si in re.finditer(r'<si>(.*?)</si>|<si/>', xml, re.S):
        cuerpo = re.sub(r'<rPh\b.*?</rPh>', '', si.group(1) or '', flags=re.S)
        out.append(desescapar(''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', cuerpo, re.S))))
    return out


def validaciones(xml, cambios, cuenta):
    """h3) Cambia la lista de validaciones que ya existen (por rango) y agrega validaciones de lista nuevas."""
    for rango, lista in cambios.get('cambiar', {}).items():
        patron = re.compile(r'(<dataValidation\b[^>]*\bsqref="%s"[^>]*>\s*<formula1>)(.*?)(</formula1>)' % re.escape(rango), re.S)
        assert patron.search(xml), ('no está la validación', rango)
        xml = patron.sub(lambda m: m.group(1) + escapar(lista) + m.group(3), xml)
        cuenta['listas'] += 1
    nuevas = cambios.get('agregar', {})
    if nuevas:
        for rango in nuevas:
            assert f'sqref="{rango}"' not in xml, ('ya hay una validación en', rango)
        bloque = ''.join(
            f'<dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" sqref="{rango}"><formula1>{escapar(lista)}</formula1></dataValidation>'
            for rango, lista in nuevas.items())
        m = re.search(r'<dataValidations\b([^>]*)>', xml)
        assert m, 'la hoja no tiene validaciones'
        attrs = re.sub(r'\bcount="(\d+)"', lambda c: f'count="{int(c.group(1)) + len(nuevas)}"', m.group(1))
        xml = xml[:m.start()] + f'<dataValidations{attrs}>' + bloque + xml[m.end():]
        cuenta['listas'] += len(nuevas)
    return xml


def quitar_espacios(files, ruta, compartidos):
    """k) Las celdas de SIN_ESPACIOS pasan a apuntar a su texto recortado (los textos originales no cambian: otras
    celdas los usan). Devuelve cuántas celdas cambió."""
    toca = en_rangos(SIN_ESPACIOS)
    indice, nuevos, cambiadas = {}, [], 0
    for i, t in enumerate(compartidos):
        indice.setdefault(t, i)

    def celda(m):
        nonlocal cambiadas
        a, dentro = m.group(1), m.group(3) or ''
        ref = re.search(r'\br="([A-Z]+)(\d+)"', a)
        if 't="s"' not in a or not ref or not toca(col_num(ref.group(1)), int(ref.group(2))):
            return m.group(0)
        n = int(re.search(r'<v>(\d+)</v>', dentro).group(1))
        limpio = ' '.join(compartidos[n].split())
        if limpio == compartidos[n] or not limpio:
            return m.group(0)
        if limpio not in indice:
            indice[limpio] = len(compartidos) + len(nuevos)
            nuevos.append(limpio)
        cambiadas += 1
        return m.group(0).replace(f'<v>{n}</v>', f'<v>{indice[limpio]}</v>')

    files[ruta] = CELDA.sub(celda, files[ruta].decode('utf-8')).encode('utf-8')
    xml = files['xl/sharedStrings.xml'].decode('utf-8')
    xml = re.sub(r'(<sst\b[^>]*?\buniqueCount=")(\d+)', lambda m: m.group(1) + str(int(m.group(2)) + len(nuevos)), xml, count=1)
    files['xl/sharedStrings.xml'] = xml.replace('</sst>', ''.join(f'<si><t>{escapar(t)}</t></si>' for t in nuevos) + '</sst>').encode('utf-8')
    return cambiadas


def preparar(fuente, salida):
    # a) Vínculo externo, nombres rotos, calcChain.
    tmp = tempfile.NamedTemporaryFile(suffix='.xlsm', delete=False)
    tmp.close()
    try:
        r = subprocess.run([sys.executable, LIMPIAR, fuente, tmp.name, '--reapuntar'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode:
            raise SystemExit(f'limpiar_libro.py falló: {r.stderr}')
        print('a) limpiar_libro:', r.stdout.strip())
        with zipfile.ZipFile(tmp.name) as z:
            files = {n: z.read(n) for n in z.namelist()}
            fechas = {i.filename: i.date_time for i in z.infolist()}
    finally:
        os.unlink(tmp.name)

    hojas = hojas_del_libro(files)
    estilos = Estilos(files['xl/styles.xml'].decode('utf-8'))
    compartidos = textos_compartidos(files)
    cuenta = {'vaciadas': 0, 'casillas': 0, 'contadores': 0, 'mostradas': 0, 'desbloqueadas': 0, 'cache': 0, 'errores_cache': 0, 'rotas': 0, 'vnp': 0, 'nuevas': 0, 'auxiliares': 0, 'ingresos': 0, 'listas': 0}

    for nombre, ruta in hojas.items():
        if nombre == 'Base de datos':
            print(f'k) nombres sin espacios de más {quitar_espacios(files, ruta, compartidos)}')
            continue
        xml = files[ruta].decode('utf-8')
        protegida = bool(re.search(r'<sheetProtection\b[^>]*\bsheet="(?:1|true)"', xml))
        mostrar = MOSTRAR.get(nombre, [])
        contadores = CONTADORES.get(nombre, {})
        conservar = CONSERVAR.get(nombre, set())
        rotas = FORMULAS_ROTAS.get(nombre, set())
        nuevas = FORMULAS_NUEVAS.get(nombre, {})
        auxiliares = AUXILIARES.get(nombre, {})
        ingresos = INGRESOS_NUEVOS.get(nombre)
        es_ingreso = en_rangos(ingresos['rangos']) if ingresos else None
        modelo = {}
        if ingresos:  # estilo de la fila modelo, por columna
            for mm in re.finditer(r'<c r="([A-Z]+)%d"[^>]*?\bs="(\d+)"' % ingresos['modelo'], xml):
                modelo[col_num(mm.group(1))] = mm.group(2)
        desbloquear = en_rangos(DESBLOQUEAR[nombre]) if nombre in DESBLOQUEAR else None
        vaciar_ingresos = protegida and nombre not in SIN_VACIAR
        es_vnp = nombre in HOJAS_VNP

        def fila_nueva(mf):
            attrs, cierre, cuerpo = mf.group(1), mf.group(2), mf.group(3)
            n = int(re.search(r'\br="(\d+)"', attrs).group(1))
            # c) mostrar
            if re.search(r'\bhidden="(?:1|true)"', attrs) and any(a <= n <= b for a, b, _ in mostrar):
                attrs = re.sub(r'\s+hidden="[^"]*"', '', attrs)
                if re.search(r'\bht="0(?:\.0*)?"', attrs):
                    attrs = re.sub(r'\s+ht="[^"]*"', '', attrs)
                    attrs = re.sub(r'\s+customHeight="[^"]*"', '', attrs)
                cuenta['mostradas'] += 1
            extra = ''.join(f'<c r="{r}"><f>{escapar(f)}</f></c>' for r, f in auxiliares.items() if partir(r)[1] == n)
            for r in auxiliares:
                assert partir(r)[1] != n or f'r="{r}"' not in (cuerpo or ''), ('la celda auxiliar ya existe', nombre, r)
            if extra:
                attrs = re.sub(r'\s+spans="[^"]*"', '', attrs)
                cuenta['auxiliares'] += extra.count('<c ')
            if cierre == '/>':
                return f'<row{attrs}>{extra}</row>' if extra else f'<row{attrs}/>'

            # En las hojas de VNP el dato es el número suelto de las columnas C a L de una fila de producto.
            fila_vnp = None
            if es_vnp:
                celdas = {}
                for mc in CELDA.finditer(cuerpo):
                    ref = re.search(r'\br="([A-Z]+)\d+"', mc.group(1)).group(1)
                    celdas[ref] = mc
                fila_vnp = celdas

            def celda_nueva(mc):
                a, cola, dentro = mc.group(1), mc.group(2), mc.group(3) or ''
                ref = re.search(r'\br="([A-Z]+\d+)"', a).group(1)
                col, _ = partir(ref)
                tiene_f = '<f' in dentro
                tiene_v = '<v>' in dentro or '<is>' in dentro
                s = estilo_de(a)
                # d) desbloquear
                if desbloquear and not tiene_f and desbloquear(col, n) and estilos.bloqueado(s):
                    s = estilos.desbloqueado(s)
                    a = con_estilo(a, s)
                    cuenta['desbloqueadas'] += 1
                    cola = '/>' if not dentro else cola
                libre = not estilos.bloqueado(s)
                # h2) fórmula de fábrica que pasa a ser celda de ingreso (con el estilo de la fila modelo)
                if es_ingreso and es_ingreso(col, n):
                    cuenta['ingresos'] += 1
                    return f'<c r="{ref}" s="{modelo[col]}"/>'
                # c) contadores
                if ref in contadores:
                    cuenta['contadores'] += 1
                    return f'<c{sin_tipo(a)}><v>{contadores[ref]}</v></c>'
                # h) fórmula que reemplaza a una macro
                if ref in nuevas:
                    cuenta['nuevas'] += 1
                    return f'<c{sin_tipo(a)}><f>{escapar(nuevas[ref])}</f></c>'
                # b) fórmulas rotas de fábrica en celdas de ingreso
                if ref in rotas:
                    cuenta['rotas'] += 1
                    return f'<c{sin_tipo(a)}/>'
                if tiene_f:
                    # f) sin valor en caché (salvo los errores, que son la línea de base de «errores de fábrica»)
                    if re.search(r'\bt="e"', a):
                        cuenta['errores_cache'] += 1
                        return mc.group(0)
                    if '<v' in dentro:  # también <v xml:space="preserve"> (textos con espacios al borde)
                        cuenta['cache'] += 1
                        dentro = re.sub(r'<v\b[^>]*/>|<v\b[^>]*>.*?</v>', '', dentro, flags=re.S)
                        return f'<c{sin_tipo(a)}>{dentro}</c>'
                    return f'<c{a}>{dentro}</c>' if dentro else mc.group(0)
                if not tiene_v:
                    return f'<c{a}{cola}' if cola == '/>' else f'<c{a}>{dentro}</c>'
                # b) datos del ejemplo
                if vaciar_ingresos and libre and ref not in conservar:
                    if col >= XFA:
                        if re.search(r'\bt="b"', a):  # casilla o botón de opción: sin marcar
                            cuenta['casillas'] += 1
                            return f'<c{a}><v>0</v></c>'
                        return mc.group(0)
                    cuenta['vaciadas'] += 1
                    return f'<c{sin_tipo(a)}/>'
                if es_vnp and 2 <= col <= 12 and n > 5:
                    # Dato = el número suelto de la columna C de una fila de producto (D:L lo repiten con fórmulas)
                    # y el nombre del producto (columna B) de esas filas. No se tocan los encabezados (años) ni
                    # las filas TOTAL.
                    es_num = not re.search(r'\bt="(?:s|str|inlineStr|b|e)"', a)
                    rotulo = fila_vnp.get('B')
                    texto_b = ''
                    if rotulo is not None:
                        vb = re.search(r'<v>(.*?)</v>', rotulo.group(3) or '', re.S)
                        if vb and re.search(r'\bt="s"', rotulo.group(1)):
                            texto_b = compartidos[int(vb.group(1))]
                        elif vb:
                            texto_b = desescapar(vb.group(1))
                    total = texto_b.strip().upper().startswith('TOTAL')
                    d = fila_vnp.get('D')
                    serie = d is not None and '<f' in (d.group(3) or '')  # la fila es una serie anual que parte de C
                    if col == 3 and es_num and texto_b.strip() and not total and serie:
                        cuenta['vnp'] += 1
                        return f'<c{sin_tipo(a)}/>'
                    c = fila_vnp.get('C')
                    c_dato = c is not None and '<f' not in (c.group(3) or '') and '<v>' in (c.group(3) or '') and not re.search(r'\bt="(?:s|str)"', c.group(1))
                    if col == 2 and re.search(r'\bt="s"', a) and not total and c_dato and serie:
                        cuenta['vnp'] += 1  # nombre del producto del ejemplo
                        return f'<c{sin_tipo(a)}/>'
                if nombre == 'CONCLUSIONES' and ref in CONCLUSIONES:
                    cuenta['vaciadas'] += 1
                    if CONCLUSIONES[ref] == 'vaciar':
                        return f'<c{sin_tipo(a)}/>'
                    texto = compartidos[int(re.search(r'<v>(\d+)</v>', dentro).group(1))]
                    titulo = texto.split('\n')[0].strip()
                    return f'<c{sin_tipo(a)} t="inlineStr"><is><t xml:space="preserve">{escapar(titulo)}</t></is></c>'
                return mc.group(0)

            return f'<row{attrs}>{CELDA.sub(celda_nueva, cuerpo)}{extra}</row>'

        nuevo = FILA.sub(fila_nueva, xml)
        nuevo = validaciones(nuevo, VALIDACIONES.get(nombre, {}), cuenta)
        # una fórmula compartida no puede quedar sin su celda maestra
        maestras = set(re.findall(r'<f t="shared"[^>]*\bref="[^"]*"[^>]*\bsi="(\d+)"', nuevo)) | set(re.findall(r'<f t="shared"[^>]*\bsi="(\d+)"[^>]*\bref=', nuevo))
        huerfanas = set(re.findall(r'<f t="shared" si="(\d+)"/>', nuevo)) - maestras
        assert not huerfanas, (nombre, 'fórmulas compartidas sin maestra', huerfanas)
        # e) llamadas a macros en los controles de la hoja
        nuevo = re.sub(r'\s+macro="[^"]*"', '', nuevo)
        if nuevo != xml:
            files[ruta] = nuevo.encode('utf-8')

    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')

    # e) Macros fuera: vbaProject.bin, su relación y su tipo; el libro pasa a ser .xlsx.
    quitados = [n for n in files if re.search(r'vbaProject|vbaData|xl/customUI|customUI/', n)]
    for n in quitados:
        del files[n]
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    rels = re.sub(r'<Relationship\b[^>]*vbaProject[^>]*/>', '', rels)
    files['xl/_rels/workbook.xml.rels'] = rels.encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override\b[^>]*vbaProject[^>]*/>', '', ct)
    ct = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
    files['[Content_Types].xml'] = ct.encode('utf-8')
    macros = 0
    for n in list(files):
        if n.startswith('xl/drawings/') and n.endswith('.xml'):
            s = files[n].decode('utf-8')
            s2 = re.sub(r'\s+macro="[^"]*"', ' macro=""', s)
            macros += len(re.findall(r'\smacro="[^"]+"', s))
            if s2 != s:
                files[n] = s2.encode('utf-8')
        elif n.startswith('xl/drawings/') and n.endswith('.vml'):
            s = files[n].decode('utf-8', 'replace')
            s2 = re.sub(r'<x:FmlaMacro>.*?</x:FmlaMacro>', '', s, flags=re.S)
            macros += len(re.findall(r'<x:FmlaMacro>', s))
            if s2 != s:
                files[n] = s2.encode('utf-8')

    # f) Que se recalcule todo al abrir (ya no hay valores en caché).
    wb = files['xl/workbook.xml'].decode('utf-8')
    # i) nombres que faltan
    puestos = []
    for nombre, ref in NOMBRES_NUEVOS.items():
        if not re.search(r'<definedName\b[^>]*\bname="%s"' % re.escape(nombre), wb):
            wb = wb.replace('</definedNames>', f'<definedName name="{nombre}">{escapar(ref)}</definedName></definedNames>')
            puestos.append(nombre)
    print(f'i) nombres definidos que faltaban: {puestos}')
    if re.search(r'<calcPr\b[^>]*/>', wb):
        wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    else:
        wb = wb.replace('</workbook>', '<calcPr fullCalcOnLoad="1"/></workbook>')
    files['xl/workbook.xml'] = wb.encode('utf-8')

    # Las propiedades del archivo y la carpeta de guardado traen nombres de personas.
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import limpiar_partes
    files.update(limpiar_partes(files, 'MIDAGRI'))
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for n, data in files.items():
            zi = zipfile.ZipInfo(n, date_time=fechas.get(n, (2026, 1, 1, 0, 0, 0)))
            zi.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(zi, data)

    sin_comprimir = sum(len(d) for d in files.values())
    print(f'b) celdas de ingreso vaciadas {cuenta["vaciadas"]}; datos de VNP vaciados {cuenta["vnp"]}; casillas sin marcar {cuenta["casillas"]}; fórmulas rotas quitadas {cuenta["rotas"]}')
    print(f'h) fórmulas puestas (en lugar de una macro o de una fórmula rota de fábrica) {cuenta["nuevas"]}')
    print(f'h2) celdas con fórmula que pasan a ser de ingreso {cuenta["ingresos"]}; h3) listas cambiadas o agregadas {cuenta["listas"]}; j) celdas auxiliares {cuenta["auxiliares"]}')
    print(f'c) filas mostradas {cuenta["mostradas"]}; contadores {cuenta["contadores"]}')
    print(f'd) celdas desbloqueadas {cuenta["desbloqueadas"]} (estilos nuevos {len(estilos.nuevos)})')
    print(f'e) partes de macros quitadas {quitados}; llamadas a macros quitadas {macros}')
    print(f'f) fórmulas sin valor en caché {cuenta["cache"]} (errores en caché conservados {cuenta["errores_cache"]})')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; XML sin comprimir {sin_comprimir:,} bytes; {len(files)} partes')


def recalcular(salida, url):
    """g) Valores en caché de la ficha en blanco: los calcula Collabora y se copian a las fórmulas de la base."""
    import urllib.request
    import uuid

    with open(salida, 'rb') as fh:
        datos = fh.read()
    borde = uuid.uuid4().hex
    cuerpo = (
        f'--{borde}\r\nContent-Disposition: form-data; name="data"; filename="base.xlsx"\r\n'
        'Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n'
    ).encode() + datos + f'\r\n--{borde}--\r\n'.encode()
    req = urllib.request.Request(url.rstrip('/') + '/cool/convert-to/xlsx', data=cuerpo, headers={'Content-Type': f'multipart/form-data; boundary={borde}'})
    with urllib.request.urlopen(req, timeout=600) as r:
        recalculado = r.read()
    import io

    with zipfile.ZipFile(io.BytesIO(recalculado)) as z:
        conv = {n: z.read(n) for n in z.namelist() if n.startswith('xl/worksheets/') or n in ('xl/workbook.xml', 'xl/_rels/workbook.xml.rels', 'xl/sharedStrings.xml')}
    with zipfile.ZipFile(salida) as z:
        files = {n: z.read(n) for n in z.namelist()}
        fechas = {i.filename: i.date_time for i in z.infolist()}
    textos = []
    for si in re.finditer(r'<si>(.*?)</si>|<si/>', conv.get('xl/sharedStrings.xml', b'').decode('utf-8'), re.S):
        textos.append(''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', si.group(1) or '', re.S)))  # ya escapado
    hojas_conv = hojas_del_libro(conv)
    puestos = errores = 0
    for nombre, ruta in hojas_del_libro(files).items():
        if nombre == 'Base de datos' or nombre not in hojas_conv:
            continue
        valores = {}
        for mc in CELDA.finditer(conv[hojas_conv[nombre]].decode('utf-8')):
            a, dentro = mc.group(1), mc.group(3) or ''
            v = re.search(r'<v\b[^>]*>(.*?)</v>', dentro, re.S)
            if not v or v.group(1) == '':
                continue
            t = (re.search(r'\bt="([^"]*)"', a) or [None, 'n'])[1]
            valores[re.search(r'\br="([A-Z]+\d+)"', a).group(1)] = ('str', textos[int(v.group(1))]) if t == 's' else (t, v.group(1))

        def con_cache(mc):
            nonlocal puestos, errores
            a, dentro = mc.group(1), mc.group(3) or ''
            if '<f' not in dentro:
                return mc.group(0)
            ref = re.search(r'\br="([A-Z]+\d+)"', a).group(1)
            dentro = re.sub(r'<v\b[^>]*/>|<v\b[^>]*>.*?</v>', '', dentro, flags=re.S)
            a = sin_tipo(a)
            if ref not in valores:
                return f'<c{a}>{dentro}</c>'
            t, v = valores[ref]
            if t == 'str' and v == '':
                return f'<c{a}>{dentro}</c>'
            puestos += 1
            errores += t == 'e'
            return f'<c{a}{"" if t == "n" else f' t="{t}"'}>{dentro}<v>{v}</v></c>'

        xml = files[ruta].decode('utf-8')
        nuevo = CELDA.sub(con_cache, xml)
        if nuevo != xml:
            files[ruta] = nuevo.encode('utf-8')
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for n, data in files.items():
            zi = zipfile.ZipInfo(n, date_time=fechas.get(n, (2026, 1, 1, 0, 0, 0)))
            zi.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(zi, data)
    print(f'g) valores en caché de la ficha en blanco (Collabora): {puestos} fórmulas, {errores} con error de fábrica')
    print(f'{salida}: {os.path.getsize(salida):,} bytes')


def mostrar_json():
    return [{'hoja': h, 'filas': f'{a}:{b}', 'que': que, 'motivo': MOTIVO} for h, rs in MOSTRAR.items() for a, b, que in rs]


if __name__ == '__main__':
    if '--mostrar-json' in sys.argv:
        sys.stdout.reconfigure(encoding='utf-8')
        print(json.dumps(mostrar_json(), ensure_ascii=False, indent=2))
    else:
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
            recalcular(salida, collabora)
