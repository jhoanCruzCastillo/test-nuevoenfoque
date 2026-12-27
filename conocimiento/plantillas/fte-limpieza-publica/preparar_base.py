"""Prepara la ficha en blanco de la plataforma (base.xlsx) a partir del Excel oficial de la Ficha Técnica Estándar y/o Simplificada
«Servicio de limpieza pública» (fuentes/minam/1_FORMATO_FTE_LIMPIEZA_PUBLICA_MINAM.xlsm, R.M. N° 101-2018-MINAM).

El Excel oficial trae 114 casillas y 22 listas flotantes que solo funcionan con macros, filas ocultas que las macros abrían,
vínculos a libros que no existen y textos de ejemplo. Hace, en este orden:

  a) limpiar_libro.py: quita los vínculos a otros libros y los nombres rotos.
  b) Quita las macros, los botones y las tres hojas que solo son imágenes de criterios (pasan a la guía); muestra las filas ocultas.
  c) Vacía los datos del ejemplo y deja escribir solo en las celdas de ingreso (INGRESOS) y en las que traen un valor de fábrica
     que se puede cambiar (EDITABLES). Cada casilla flotante pasa a ser una celda donde se marca «X».
  d) Corrige las fórmulas del formato (FORMULAS: cada una con su motivo).
  e) Listas desplegables como validaciones corrientes, y las que faltaban.
  f) Celdas auxiliares (columna XFD) para las reglas de revisión de plantilla.json.
  g) Erratas de los rótulos; textos del ejemplo fuera también de los textos compartidos.

Uso:  python -I preparar_base.py [entrada] [salida] [--collabora http://localhost:9980]
"""
import importlib.util
import os
import re
import sys
import tempfile
import zipfile
from xml.parsers.expat import ParserCreate

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('preparar_ciai', os.path.join(AQUI, '..', 'fte-ciai', 'preparar_base.py'))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
celdas, escapar, letras, numero = H.celdas, H.escapar, H.col_letras, H.col_num

FUENTE = os.path.join(H.CONOCIMIENTO, 'fuentes', 'minam', '1_FORMATO_FTE_LIMPIEZA_PUBLICA_MINAM.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')

FI, DA, PO, DO, DF, PT = 'FICHA', 'DATOS', 'Población Y RR.SS', 'Demanda Oferta', 'Disp Final', 'Planteamiento Técnico'
CE, PI, PV, PR, EX = 'Costos Equip y Consul', 'P. Val. Inor', 'P.Val. Orgánico', 'P. Relleno Sanitario', 'Exp Técnico y otros'
OM, RE, CA, CF, RQ, SEL = 'O&M', 'REINV', 'Costos Alter.', 'CEF-Tarifa', 'REQ. EJECU', 'BASE'
ORDEN = [FI, DA, PO, DO, DF, PT, CE, PI, PV, PR, EX, OM, RE, CA, CF, RQ, SEL]
QUITAR = ['Condiciones Estándar', 'Criterios Técnicos', 'Estudios Básicos']   # imágenes: su contenido está en instructivo/criterios.md
AREA_IMPRESION = {FI: '$A$1:$BA$816', DA: '$A$1:$AZ$280', PO: '$A$1:$F$32', DO: '$A$1:$S$104', DF: '$A$1:$N$39', PT: '$A$1:$O$625',
                  CE: '$A$2:$J$363', PV: '$A$1:$N$176', EX: '$A$2:$G$104', RQ: '$A$1:$B$21', RE: '$A$1:$N$185', CA: '$B$1:$P$102', CF: '$B$1:$P$106'}
MOSTRAR = {PT: [*range(56, 95), *range(196, 199), *range(246, 339)], OM: [20]}   # filas que solo abría una macro


def q(h):
    return "'" + h + "'!"


def rs(cols, *tramos):
    """rs('X Z', (496, 515)) → ['X496:X515', 'Z496:Z515']."""
    return [f'{c}{a}:{c}{b}' for a, b in tramos for c in cols.split()]


# ---------------------------------------------------------------- celdas de ingreso (las verdes y las celestes del formato)
CAUSAS_D, CAUSAS_I = ['B172', 'B173', 'B174', 'B177', 'B181', 'B183', 'B185'], ['U172:U186']
EFECTOS = ['B190:B193', 'U190', 'U191']
MEDIOS = ['B231', 'B232', 'B233', 'B236', 'B240', 'B242', 'B244', 'U231:U245']
ACCIONES, TERRENOS = ['AB251:AB291'], ['U297:U301']
ESTUDIOS = ['Y305:Y309', 'Y313:Y320']
MARCAS = [*CAUSAS_D, *CAUSAS_I, *EFECTOS, *MEDIOS, *ACCIONES, *TERRENOS, *ESTUDIOS]
FASES = [(431, 431), (433, 435), (437, 443), (445, 454), (456, 461), (463, 476), (478, 484)]
FISICO = [(544, 544), (546, 548), (550, 556), (558, 567), (569, 574), (576, 589), (591, 602)]
DETALLE = ['AK372:AK405', 'AK407:AK411', 'AK413:AK414', 'AK416:AK418']
INGRESOS = {
    FI: ['AU6', 'B17', 'B20', 'O20', 'AB20', 'AO20', 'AC29', 'AC31', 'AC34', 'AC36', 'S40:S44', 'S47:S48', 'V51', 'AN51', 'AP51', 'AR51', 'AN53', 'AP53', 'AR53',
         'S56:S59', 'O69', 'Q70', 'AA70', 'AN70', 'O71', 'AE115', 'P124:P126', 'W124:W126', 'AE124:AE126', 'AE128', 'AE130:AE133', 'AE135:AE136',
         *rs('B G P AA AK', (202, 207)), *MARCAS, 'V301', 'AP301', 'H326', *DETALLE, 'AK406', 'AK412', 'AK415', 'AK419',
         *rs('AK AO AS AW', *[f for f in FASES if f[0] != 431]), 'AK431', 'AO431', 'AS431', 'AW431', 'X445', 'AD445', 'X450', 'AD450', 'X456', 'AD456',
         'Q489', 'W489', 'F491', 'P491', *rs('V X Z AB AD AF AH AJ AL AN AP AR', (496, 515)), *rs('Y AA AC AE AG AI AK AM AO AQ AS AU', *FISICO), 'AW598:AW602',
         *[c + '651' for c in 'Q T W Z AC AF AI AL AO AR'.split()], 'O658', 'R658', 'B685', 'B690', 'S693:S694', 'X693:X694', 'AG693:AG694',
         *rs('L O S W AF', (702, 708)), 'B708', 'R712', 'R714', *rs('B N AA', (720, 722), (724, 725)), 'Z744', 'Z747:Z753', 'Q781:Q783', 'Q785:Q788', 'B793'],
    DA: ('N7:N9 AQ14 Q14:Q16 AQ16:AQ19 Q18 Q23:Q24 AQ24 Q26:Q32 AQ30:AQ32 H40:H43 L40:L43 AF40:AF43 AJ40:AJ43 H47:H50 L47:L50 H56:H59 L56:L59 AF56:AF59 AJ56:AJ59 '
         'H63:H66 L63:L66 N71:N73 J78:J81 N78:N81 AJ78:AJ81 AN78:AN81 J86:J91 N86:N91 AJ86:AJ91 AN86:AN91 J97:J100 N97:N100 J105:J110 N105:N110 B118:B127 G118:G127 '
         'K118:K127 AF118:AF127 AI118:AI127 AL118:AL127 AO118:AO127 Y130 AU130 B134 V134 R137:R138 V137:V138 AA137:AA138 AF137:AF138 AK137:AK138 AQ137:AQ138 '
         'R142:R149 V142:V149 AA142:AA149 AF142:AF149 AK142:AK149 AP142:AP149 AV142:AV149 R151:R160 V151:V160 AA151:AA160 AF151:AF160 AK151:AK160 AP151:AP160 AV151:AV160 '
         'R165:R166 V165:V166 AA165:AA166 AF165:AF166 AK165:AK166 AP165:AP166 AV165:AV166 R169:R179 V169:V179 AA169:AA179 AF169:AF179 AK169:AK179 AP169:AP179 AV169:AV179 '
         'R184:R187 V184:V187 AA184:AA187 AF184:AF187 AL184:AL187 W194:W195 W197:W210 W213:W227 W229:W240 W242:W248 W250:W259 W261:W263 W266:W270 W272:W276').split(),
    PT: ('C11:D11 C15:D18 G15:H18 C24:D24 C28:D31 G28:H31 C37:F39 C50 C54 C55 B69 B111 B112 C111:C112 C141 C142 C148 C153:C158 G153:H158 J153:J158 L153:M158 '
         'C162:C164 G162:H164 J162:J164 L162:M164 C177:C179 B184 C184 G184:H184 J184 L184:M184 B188 B189 C188:C190 G188:H190 J188:J190 L188:M190 C202 '
         'C250 C256:C265 G256:H265 J256:J265 L256:M265 C272:C274 C279 G279 H279 J279 L279:M279 C283:C284 G283:G284 H283:H284 J283:J284 L283:M284 C296 '
         'C344:C346 J344:J346 C353 J353 C358 J358 J363 C366:C369 J366:J370 C377:C379 J377:J380 J385:J388 C387 J392 J398 C424 C434 C439:C441 C445 F458:F463 C479 '
         'C487 C492:C495 C499 F511:F516 C533 C542 C547:C550 C554:C556 B555 F568:F573 C591 D597:D610 D615:D621').split(),
    CE: ('H9:H11 H22:H23 H27:H29 H32:H38 H41:H50 H59:H64 H67:H76 H79:H81 H86 H88 H91:H93 H95:H96 H100:H107 H111:H123 H125:H129 H138:H141 H144 H146:H147 H150:H154 '
         'H157:H169 H175:H179 H181:H184 H186:H189 H192 H195:H198 H201:H213 H221:H223 H226:H229 H232:H235 H239 H242 H245:H247 H251:H256 H259:H263 H266:H270 '
         'H274:H284 H287:H297 H300:H310 H314:H319 H326:H339 H344:H350').split(),
    EX: 'D9:F19 C19 C28:F38 C41:F42 C45:F45 D48:D53 F48:F53 C63:F65 C77:F81 C84:F84 C93:F95 C98:F98'.split(),
    OM: ('H9:H11 H19 H22:H27 H29:H31 H33:H42 H44 H51 H53:H54 H60:H61 H63:H68 H70:H72 H74:H83 H85:H86 D86:G86 H88 D95:H95 H97:H99 H107:H108 H110:H117 H119:H120 '
         'H122:H134 H136:H140 H142:H150 D152:D156 H152:H160 H162:H165 H171:H172 H174:H181 H183:H184 H186:H198 H200:H204 H206:H214 D216:D220 H216:H224 H226:H228 '
         'H236 H238:H240 H248 H250:H253 H255:H267 D269:G270 H269:H271 H273:H275 D274:D275 D277:D285 H277:H285 D287:D294 H287:H294 D296:D297 H296:H297 D303 H303 '
         'D305:D307 H305:H307 D315:H315 D317:H327 D329:H339 D341:H344 D346:H348 D350:H362 D364:H369 D371:H371 D378:H378 D380:H384 D393:H394 D396:H402 D404:H413 '
         'D415:H417 D419:H420 D422:H435 D437:H442 D444:H446 D448:H451 D457:H457 D459:H462 D471:H472 D474:H474 D476:H477').split(),
    RE: 'G7:G9 G17 E23 E32:E37 E39:E48 E55:E57 E64 E66 E74:E76 E78:E79 G87:G88 D96:E96 E98 E105 E107 C130:M130 C133:M133'.split(),
}

# Presupuestos: metrado y precio de cada partida con unidad (las filas de título solo suman).
PARTIDAS = {
    (PV, 'D:E'): '12:13 15:19 21 23 25:29 31:34 37 39:41 43:44 47 49:50 52:53 55:56 59:60 62:65 67 69 72:73 75:77 79 81:83 85 88:89 91 93:94 96:98 100:103 105 107 109 111:118 120 122:145 147:151',
    (PV, 'L:M'): '12:13 15:19 21 23 25:29 31 33:34 36:39 42 44:46 48:49 52 54:55 57:58 60:61 64:65 67:70 72 74 77:78 80:82 84 86:88 90 93:94 96 98:99 101:103 105:108 110 112 114 116:123 125 127:150 152:156',
    (PI, 'D:E'): '12:13 15:18 20 22:25 27:34 36 38:40 42 44 46:69 71:72 74:80 83:86 88:93 96 98:100 102:104 106:111 113 115:116 118:119 121 123:124 126:130 132 134 136:138 140:142 144:152 154:158',
    (PI, 'L:M'): ('12:13 15:18 20 22:25 27:34 36 38:40 42 44 46:69 71:72 74:80 84 86:88 90:93 95:100 102:103 105:107 109:110 112 114:115 117:119 121 123 125:127 129:133 135:155 157:163 166 '
                  '168:170 172:175 177:184 186 188:189 191:192 194:195 197 199:202 204 206:207 209:211 213:220 223 225:227 229:232 234:239 241 243:244 246 248 250 252:253 255 257 259:261 263:271 '
                  '274 276:278 280:282 284:289 291 293:295 297:298 300 302:303 305:308 310 312 314:316 318:321 323:331 334:337 339:344 347 349:351 353:355 357:362 364 366:367 369:370 372 '
                  '374:375 377:381 383 385 387:389 391:393 395:403 406 408:411 413:416 418:420 422 424:426 428:429 431:432 434:435 437:439 441 443:444 446:448 450 452:456 458:464 466:470'),
    (PR, 'D:E'): ('11 13 15:16 18:19 21 23 25:26 28:29 31:32 34 36:40 42 44:46 48:50 53:54 57:59 61 63:64 66:74 77:81 83 87:89 91:92 94:96 98:104 107 109:110 112:115 117:118 120 122:124 126:128 '
                  '131:133 135 137 139:145 147 149:150 152 154:155 159 161:163 165:166 170:171 174:180 182:187 190 192:194 196:197 199 201:204 206:207 210 212:214 217 219 221 223:224 226 229:231 '
                  '233 235 238 240 242:244 246:250 252:256'),
}
for (_h, _c), _t in PARTIDAS.items():
    _a, _b = _c.split(':')
    INGRESOS.setdefault(_h, []).extend(f"{_a}{r.split(':')[0]}:{_b}{r.split(':')[-1]}" for r in _t.split())
INGRESOS[PV] += ['B157:B159', 'J162:J164']
INGRESOS[PI] += ['C164:C166', 'K476:K478']
INGRESOS[PR] += ['B178', 'B252:C256', 'C260:C262']  # B178: geomembrana o arcilla; el formato oficial perdió la lista de esa celda

# ---------------------------------------------------------------- celdas con valor de fábrica que se pueden cambiar
OTROS = 'Otros (especifique)'
EDITABLES = {
    FI: ['U10', 'U12', 'AC281', 'AC286', 'AC288', 'AC291'],
    DA: ['Q19'],
    PT: ['B153:B158', 'B162:B164', 'B190', 'B256:B265', 'B279', 'B283:B284', 'B610', 'B621'],
    EX: ['B19', 'B38'],
    CA: ['D87:D99'],
    CF: ['C10', 'C65:C66', 'C68:C69'],
}
VACIAR = {FI: celdas(['BE17', 'BE28:BE29', 'BE33:BE34', 'BE51:BG51', 'BE53:BG53', 'BE71', 'BE202:BF207', 'BF297:BF301', 'BB438', 'G789', 'BA616']),
          PT: celdas(['Q215', 'Q309'])}

# ---------------------------------------------------------------- d) fórmulas corregidas
FORMULAS, MOTIVOS = {}, {}


def pon(hoja, ref, formula, motivo):
    assert ref not in FORMULAS.setdefault(hoja, {}), (hoja, ref)
    FORMULAS[hoja][ref] = formula
    MOTIVOS.setdefault(motivo, []).append(f'{hoja}!{ref}')


p, ce, om, do = q(PT), q(CE), q(OM), q(DO)
ANIO10 = 'Q T W Z AC AF AI AL AO AR'.split()          # FICHA: columnas de los años 1 a 10
REQ = 'DEFG'

# --- Población, generación y oferta
M = 'la población crecía con la tasa de la generación per cápita (Q19) y no con la tasa de crecimiento poblacional (Q18)'
for r in range(8, 20):
    for c in 'DE':
        pon(PO, f'{c}{r}', f'POWER((1+DATOS!$Q$18),(C{r}-$C$7))*${c}$7', M)
pon(DA, 'AQ26', 'IFERROR(AQ24/AQ25,0)', 'faltaba el rendimiento del barrido (t por km): toda la demanda de barrido salía 0')
pon(DO, 'I14', 'DATOS!AQ30*0.05*DATOS!AQ31*DATOS!Q26/1000', 'el residuo de las papeleras no llevaba su capacidad (50 litros = 0.05 m3)')
M = 'el déficit de almacenamiento estaba al revés (oferta menos demanda)'
for r in range(72, 84):
    pon(DO, f'D{r}', f'B{r}-C{r}', M)
M = 'el año 1 de operación no se acumulaba en el relleno: el volumen, el área y las toneladas del costo/eficacia salían con 9 años'
pon(DF, 'J23', 'I23*0.2', M)
pon(DF, 'K23', 'I23+J23', M)
pon(DF, 'L23', 'K23', M)
pon(DF, 'M23', 'IFERROR((L23/$H$15)/10000,0)', M)
pon(DF, 'L24', 'K24+L23', M)
pon(DF, 'H33', 'SUM(H23:H32)', M)
pon(DF, 'K33', 'SUM(K23:K32)', M)

# --- Planteamiento técnico
M = 'la demanda de barrido en km/día tomaba las toneladas por año'
for c, r in zip('CDEF', (16, 19, 22, 25)):
    pon(PT, f'{c}46', f'{do}R{r}', M)
M = 'cada variante (barrido manual o mixto; hasta o más de 10 mil habitantes) solo cuenta si está marcada; antes se sumaban las dos'
for c in 'CDEF':
    pon(PT, f'{c}60', f'IF($C$54="X",{c}46,0)', M)
    pon(PT, f'{c}61', f'IFERROR(ROUNDUP({c}60/$C$50,0),0)', M)
    pon(PT, f'{c}62', 'IF($C$54="X",DATOS!$N$71,0)', M)
    pon(PT, f'{c}99', f'IF($C$55="X",{c}46,0)', M)
    pon(PT, f'{c}100', f'IF($C$55="X",{c}47,0)', M)
    pon(PT, f'{c}102', 'IF($C$55="X",DATOS!$N$71,0)', M)
pon(PT, 'C147', f'IF($C$141="X",{do}H83,0)', M)
pon(PT, 'C249', f'IF($C$142="X",{do}H83,0)', M)
M = 'los argumentos de IFERROR estaban al revés: los lockers daban siempre 0'
for c in REQ:
    pon(PT, f'{c}69', f'IFERROR(ROUNDUP({c}68/MID($B$69,11,2),0)*$C$69,0)', M)
    pon(PT, f'{c}111', f'IFERROR(ROUNDUP({c}110/MID($B$111,11,2),0)*$C$111,0)', M)
pon(PT, 'C78', '30*5', 'las bolsas del barrido manual se multiplicaban dos veces por los barrenderos; se deja como en el barrido mixto')
pon(PT, 'E79', 'C79*D79', 'los punzones se dividían entre mil (eso vale para las bolsas, que van en millares)')
pon(PT, 'F84', 'C64', 'los kits de protección del año 0 tomaban los barrenderos del año 4')
pon(PT, 'D164', 'IF(ISNUMBER(FIND("Compactador",B164)),0.5,DATOS!$Q$26/1000)', 'la densidad del vehículo «Otros» apuntaba a una celda vacía')
M = 'la recolección por vehículo multiplicaba densidad × efectividad × capacidad en vez de capacidad × turnos × viajes'
for r in (189, 190, 279, 283, 284):
    pon(PT, f'I{r}', f'F{r}*G{r}*H{r}', M)
for r in (279, 283, 284):
    pon(PT, f'K{r}', f'I{r}*J{r}', 'faltaba la recolección total de los vehículos')
pon(PT, 'D206', 'C206*($J$165+$J$191)', 'los choferes de los trimóviles contaban solo los vehículos «Otros»')
pon(PT, 'D207', 'SUM(D205:D206)', 'el total de choferes no incluía a los de los vehículos no convencionales')
pon(PT, 'F454', 'IF(C454>0,1,0)', 'los rodillos se multiplicaban por sí mismos')
M = 'las herramientas se multiplicaban dos veces por los operarios'
for r in [*range(504, 508), *range(561, 565)]:
    pon(PT, f'E{r}', f'C{r}*D{r}', M)

M = 'los maquinistas de las plantas de valorización no tenían cantidad (en el relleno son uno por máquina)'
pon(PT, 'C359', 'C377+C378+C379', M)
pon(PT, 'J359', 'J392', M)

# --- Costos de equipamiento
M = 'las cantidades del barrido mixto y de más de 10 mil habitantes no llegaban a los costos (siempre se tomaba la otra variante)'
for r in [*range(32, 39), *range(41, 51)]:
    a = r + 41 if r < 39 else r + 43
    b = r + 84 if r < 39 else r + 85
    pon(CE, f'E{r}', f'IF({p}$C$55="X",{p}E{b},{p}E{a})', M)
for r in range(100, 108):
    pon(CE, f'E{r}', f'IF({p}$C$142="X",{p}E{r + 205},{p}E{r + 111})', M)
M = 'el mobiliario solo contaba una de las tres variantes del relleno'
for k in range(6):
    pon(CE, f'F{314 + k}', f'{p}F{458 + k}+{p}F{511 + k}+{p}F{568 + k}', M)
M = 'el total de maquinaria sumaba también los equipos'
pon(CE, 'E193', 'SUM(E192)', M)
pon(CE, 'G193', 'SUM(G192)', M)
M = 'la cantidad de «Otros» se escribía otra vez; ahora sale del planteamiento técnico'
pon(CE, 'B339', f'{p}B610', M)
pon(CE, 'E339', f'{p}D610', M)
pon(CE, 'B350', f'{p}B621', M)
pon(CE, 'E350', f'{p}D621', M)

# --- Presupuestos de obra
M = 'subtotales del presupuesto: partidas sumadas dos veces, omitidas o sin metrado × precio'
for h, ref, f in ((PV, 'F9', 'F10+F119'), (PV, 'N9', 'N10+N124'), (PV, 'F52', 'D52*E52'), (PV, 'F53', 'D53*E53'), (PV, 'F107', 'D107*E107'), (PV, 'N89', 'N90'),
                  (PI, 'F81', 'F82+F87'), (PI, 'F94', 'SUM(F95,F97,F101,F105,F112,F114,F117,F120,F122,F125,F131,F133,F135,F139,F143)'), (PR, 'F181', 'SUM(F182:F187)')):
    pon(h, ref, f, M)
M = 'faltaba el costo de estos especialistas'
pon(EX, 'G45', 'C45*D45*E45*F45', 'el costo del asistente técnico no multiplicaba por la cantidad')
pon(EX, 'G95', 'E95*F95*D95*C95', M)

# --- Reposiciones y reinversión
M = 'la reposición de vehículos tomaba los viajes por turno en vez del número de vehículos'
pon(RE, 'D66', f'{p}J279', M)
pon(RE, 'D78', f'{p}J283', M)
pon(RE, 'D79', f'{p}J284', M)
pon(RE, 'D80', '0', M)

# --- Operación y mantenimiento
pon(OM, 'D27', f'{p}$E$79*D19', 'los punzones tomaban la fila de las bolsas')
for c in 'EFG':
    pon(OM, f'{c}27', f'{p}$E$79*{c}19', 'los punzones tomaban la fila de las bolsas')
M = 'el personal del barrido mixto se tomaba de la columna siguiente (año 4 en el año 1; el año 10 daba costos en soles)'
for r in range(75, 84):
    for c in REQ:
        pon(OM, f'{c}{r}', f'{p}$E${r + 52}*({c}60+{c}61)', M)
M = 'el lavado de coches y lockers del barrido mixto tomaba los del barrido manual'
for c in REQ:
    pon(OM, f'{c}97', f'{p}{c}110', M)
    pon(OM, f'{c}98', f'{p}{c}111', M)
M = 'el costo tomaba el precio unitario de otra fila'
for r, cs in ((116, 'IJKL'), (119, 'IJKL'), (120, 'IJKL'), (188, 'JKL'), (189, 'JKL'), (217, 'JKL'), (226, 'IJKL'), (228, 'IJKL'), (315, 'JKL')):
    for c in cs:
        pon(OM, f'{c}{r}', f'+{REQ["IJKL".index(c)]}{r}*$H${r}', M)
M = 'el SOAT de los años 4 a 6 tomaba la cantidad de las pólizas'
for c in 'DEFG':
    pon(OM, f'{c}44', f'IF({c}19>0,12,0)', 'los viáticos del barrido manual se cobraban aunque el barrido fuera mixto')
    pon(OM, f'{c}85', f'IF({c}60+{c}61>0,12,0)', 'los viáticos del barrido mixto se cobraban aunque el barrido fuera manual')
pon(OM, 'E154', 'D154', M)
pon(OM, 'E155', 'D155', M)
pon(OM, 'D157', 'D154+D155+D156', 'el aceite de motor contaba cada vehículo dos veces (póliza y SOAT)')
M = 'el combustible de estas filas no tenía costo en ningún año'
for r in (163, 164, 227):
    for a, b in zip('EFG', 'DEF'):
        pon(OM, f'{a}{r}', f'{b}{r}', M)
    for a, b in zip('IJKL', REQ):
        pon(OM, f'{a}{r}', f'+{b}{r}*$H${r}', M)
for c in REQ:
    pon(OM, f'{c}184', f'ROUNDUP(({c}171+{c}172)/5,0)*12', 'los botiquines se redondeaban después de multiplicar por 12')
pon(OM, 'D206', f'{p}J285+{p}J280+{p}J266', 'la grasa tomaba los viajes por turno en vez del número de vehículos')
M = 'el subtotal omitía una fila'
for c in 'IJKL':
    pon(OM, f'{c}304', f'SUM({c}305:{c}307)', M)
    pon(OM, f'{c}316', f'SUM({c}317:{c}327)', M)
    pon(OM, f'{c}473', f'+{c}474', 'el subtotal de combustible sumaba también el de los servicios')

# --- Costos de la alternativa
pon(CA, 'E13', f'{ce}I24+{ce}I30+{ce}I39+{ce}I51', 'el costo de barrido no incluía los equipos del barrido mixto')
M = 'los factores de corrección a precios sociales estaban corridos una fila'
pon(CA, 'E61', 'E20*D96', M)
pon(CA, 'E62', 'E21*D97', M)
pon(CA, 'E63', 'E22*D97', M)
pon(CA, 'E64', 'E23*D97', M)
M = 'la reinversión a precios sociales apuntaba a una fila vacía'
for k in range(10):
    pon(CA, f'{letras(6 + k)}66', f'REINV!{letras(4 + k)}181', M)
pon(CF, 'M38', "'Costos Alter.'!O70", 'el año 10 del flujo social dejaba fuera la reinversión')

# --- Hoja FICHA
pon(FI, 'AE100', q(PO) + 'D29', 'la generación no domiciliaria mostraba la generación total')
pon(FI, 'AE111', 'IFERROR(AE108/AE110,"")', 'el rendimiento de barrido por operario dividía una celda sin dato')
pon(FI, 'AC252', f'IF({p}$C$55="X",BASE!$F$37,BASE!$F$36)', 'el tipo de barrido se elegía otra vez aquí; sale de la marca del planteamiento técnico')
M = 'el año 1 de la demanda tomaba los datos del año de inversión'
for r, c in ((338, 'G'), (339, 'I'), (340, 'K')):
    pon(FI, f'AC{r}', f'{do}{c}16', M)
M = 'la brecha con título «t/día» mostraba toneladas por año'
for r in range(348, 359):
    for a, b in zip('E I M Q U Y AC AG AK'.split(), 'BCDEFGHIJ'):
        pon(FI, f'{a}{r}', f'{do}{b}{r - 275}', M)
M = 'las metas de equipos de protección y de maquinaria estaban cruzadas (o repetían la de otra acción)'
for r, x, ag in ((441, 'E82', 'I82'), (448, 'F157', 'I170'), (449, 'E148', 'I148'), (453, 'F201', 'I214'), (454, 'E192', 'I193'), (459, 'F312', 'I312'), (461, 'E249', 'I249')):
    pon(FI, f'X{r}', ce + x, M)
    pon(FI, f'AG{r}', ce + ag, M)
M = 'el nombre y la fuente de saneamiento físico legal dependían de casillas de macro'
pon(FI, 'V493', 'IF(W489="","AÑO","AÑO "&W489)', 'el año de inicio se escribía a mano en el título')
M = 'los cuadros por año avanzaban de tres en tres columnas: el año 2 mostraba el año 4 y desde el año 5 quedaban en cero'
for k, c in enumerate(ANIO10):
    for r, h, fila, ini in ((627, RE, 140, 4), (628, RE, 141, 4), (634, RE, 142, 4), (644, CA, 80, 5), (646, OM, 483, 3), (647, OM, 484, 3), (648, OM, 485, 3), (649, OM, 486, 3),
                            (650, OM, 487, 3), (653, OM, 489, 3), (654, OM, 490, 3), (655, OM, 491, 3), (664, CA, 29, 6), (665, CA, 30, 6), (671, CA, 70, 6), (672, CA, 71, 6)):
        pon(FI, f'{c}{r}', f'{q(h)}{letras(ini + k)}{fila}', M)
for c in 'QT':
    pon(FI, f'{c}673', f'{c}671-{c}672', 'los costos incrementales sociales de los años 1 y 2 sumaban en vez de restar')
M = 'el avance físico de los estudios sumaba solo el primer documento'
for k, c in enumerate('U W Y AA AC AE AG AI AK AM AO AQ'.split()):
    a = letras(numero('Y') + 2 * k)
    pon(FI, f'{c}614', f'SUMIF($U$598:$X$602,$P$614,{a}598:{a}602)', M)

# ---------------------------------------------------------------- textos fijos que se corrigen
_noc, _apr, _r = 'NO CONVENCIONALES', 'aprovechables', 'para la recolección y transporte de residuos sólidos'
METAS = [('Equipos de almacenamiento (papeleras y contenedores)', 431), ('Equipos para el barrido', 433), ('kit de herramientas para el barrido', 434),
         ('kit de equipos de protección personal para el barrido', 435), ('kit de herramientas para la recolección y transporte', 437),
         ('kit de equipos de protección personal para la recolección y transporte', 438), (f'Vehículos CONVENCIONALES {_r} NO aprovechables (hasta 10 mil habitantes)', 439),
         (f'Vehículos CONVENCIONALES {_r} NO aprovechables (más de 10 mil habitantes)', 440), (f'Vehículos {_noc} {_r} NO aprovechables', 441),
         (f'Vehículos CONVENCIONALES {_r} aprovechables', 442), (f'Vehículos {_noc} {_r} aprovechables', 443), ('m2 de planta de valorización de residuos orgánicos', 445),
         ('kit de herramientas para la valorización de orgánicos', 446), ('Equipos para la valorización de orgánicos', 447),
         ('kit de equipos de protección personal para la valorización de orgánicos', 448), ('Maquinaria para la valorización de orgánicos', 449),
         ('m2 de planta de valorización de residuos inorgánicos', 450), ('kit de herramientas para la valorización de inorgánicos', 451),
         ('Equipos para la valorización de inorgánicos', 452), ('kit de equipos de protección personal para la valorización de inorgánicos', 453),
         ('Maquinaria para la valorización de inorgánicos', 454), ('m2 de relleno sanitario', 456), ('kit de herramientas para la disposición final', 457),
         ('Equipos para la disposición final', 458), ('kit de equipos de protección personal para el personal de la disposición final', 459), ('kit de mobiliario', 460),
         ('Maquinaria para la disposición final', 461)]
VALORES = {
    FI: {**{f'S{754 + k}': t for k, (t, _) in enumerate(METAS)}, 'F125': 'Ubicación UTM - WGS84', 'F126': 'Ubicación UTM - WGS84'},
    CE: {'B66': 'VEHÍCULO CONVENCIONAL - MAYOR A 10 MIL HABITANTES'},
    PT: {'B420': 'Cantidad total de residuos sólidos generados  (T/Día)', 'B163': 'Vehículo tipo Triciclo', 'B259': 'Camión Compactador 8 m3 sin alza contenedor'},  # repetían el de otra fila
    RE: {'B38': 'Población mayor a 10 mil habitantes'},
    CF: {'C10': 0.08},   # venía vacía: el costo social se calculaba sin descontar. Tasa Social de Descuento General, Anexo 11 del Invierte.pe
}
# Una celda combinada que tapaba el rótulo de otra fila: se parte en dos.
SEPARAR = {FI: {'S754:AB755': ['S754:AB754', 'S755:AB755']}}
ESTILOS = {FI: {'AR53': 'AR51', 'S755': 'S754'}}
# Celdas auxiliares en la última columna (XFD): solo las usan las reglas de revisión de plantilla.json.
_P = "'" + PO + "'!"
_medios = [('B231', 'AB251:AB251'), ('B232', 'AB252:AB254'), ('B233', 'AB255:AB260'), ('B236', 'AB261:AB270'), ('B240', 'AB271:AB276'), ('B242', 'AB277:AB286'), ('B244', 'AB287:AB291')]
_fis = 'Y AA AC AE AG AI AK AM AO AQ AS AU'.split()
AUXILIARES = {
    FI: {
        'XFD231': '+'.join(f'(B{a}<>B{b})' for a, b in ((172, 231), (173, 232), (174, 233), (177, 236), (181, 240), (183, 242), (185, 244))),   # causas directas sin su medio
        'XFD232': 'SUMPRODUCT(--(U172:U186<>U231:U245))',                                      # causas indirectas sin su medio
        'XFD251': '+'.join(f'((B{m[1:]}="X")<>(COUNTIF({r},"X")>0))' for m, r in _medios),     # medios sin acción, o acciones sin su medio
        'XFD431': 'SUMPRODUCT((AK431:AK484<>"")*(AO431:AO484<>"")*(AO431:AO484<AK431:AK484))', # fechas al revés
        'XFD432': 'SUMPRODUCT((AS431:AS484<>"")*(AW431:AW484<>"")*(AW431:AW484<AS431:AS484))',
        'XFD496': 'IF(SUM(V496:AS515)=0,"",SUMPRODUCT(--(ABS(' + '+'.join(f'{c}496:{c}515' for c in 'V X Z AB AD AF AH AJ AL AN AP AR'.split()) + '-AT496:AT515)>1)))',
        'XFD516': 'IF(SUM(V496:AS515)=0,"",ROUND(SUM(V496:AS515)-AT516,0))',                    # cronograma financiero menos costo
        'XFD544': 'IF(SUM(Y544:AV597)=0,"",' + '+'.join(f'SUMPRODUCT(--(ABS({"+".join(f"{c}{a}:{c}{z}" for c in _fis)}-AW{a}:AW{z})>0.01))' for a, z in ((544, 544), (546, 548), (550, 556), (558, 567), (569, 574), (576, 589), (591, 597))) + ')',
        'XFD651': 'IF(SUM(Q651:AT651)=0,"",SUM(Q651:AT651))',
        'XFD679': 'IF(AS534=0,"",S679)',
        'XFD326': 'IF(H326="","",IF(P491="","",P491*IF(F491="Meses",1,IF(F491="Bimestres",2,IF(F491="Trimestres",3,6)))-H326))',   # cronograma menos periodo de ejecución
    },
    DA: {
        'XFD15': 'IF(OR(Q14="",Q15=""),"",Q15-Q14)', 'XFD8': 'IF(OR(N7="",N8=""),"",N8-N7)', 'XFD9': 'IF(OR(N8="",N9=""),"",N9-N8)', 'XFD23': 'IF(OR(Q23="",N8=""),"",N8-Q23)',
        'XFD18': 'IF(Q18="","",Q18)', 'XFD24': 'IF(Q24="","",Q24)', 'XFD26': 'IF(Q26="","",Q26)',
    },
    PT: {
        'XFD141': f'IF(OR({_P}E9=0,AND(C141="",C142="")),"",IF(C141="X",MAX(0,ROUND({_P}E9,0)-10000),MAX(0,10000-ROUND({_P}E9,0))))',   # habitantes que contradicen la marca
        'XFD149': 'IF(OR(C141<>"X",C149=0),"",ROUND(C149-K167,2))', 'XFD251': 'IF(OR(C142<>"X",C251=0),"",ROUND(C251-K268,2))',            # t/día sin recoger
        'XFD353': 'IF(OR(C347=0,C353=""),"",IF(C353=IF(C347<=2,"MANUAL",IF(C347<=10,"SEMIMECANIZADO","MECANIZADO")),0,1))',
        'XFD354': 'IF(OR(J347=0,J353=""),"",IF(J353=IF(J347<=4,"MANUAL",IF(J347<=50,"SEMIMECANIZADO","MECANIZADO")),0,1))',
        'XFD424': 'IF(OR(C420=0,C424=""),"",IF(C424=IF(C420<=6,"MANUAL",IF(C420<=50,"SEMIMECANIZADO","MECANIZADO")),0,1))',
        'XFD346': f'IF(OR(C346="",{_P}E9=0),"",ROUND(IF({_P}E9<=10000,0.2,0.1)-C346,4))',                                               # lo que falta para el mínimo de valorización
        'XFD148': 'IF(C141="X",IF(C148="","",C148),IF(C142="X",IF(C250="","",C250),""))',
    },
    CE: {'XFD9': 'SUMPRODUCT(ISNUMBER(G9:G350)*(H9:H350="")*(G9:G350>0)*(D9:D350<>""))'},   # equipos con cantidad y sin precio
    OM: {'XFD9': 'SUMPRODUCT(ISNUMBER(D9:D477)*(H9:H477="")*(D9:D477>0)*(C9:C477<>""))'},
    PV: {'XFD8': 'IF(AND(F152>0,N157>0),1,0)'}, PI: {'XFD8': 'IF(AND(F159>0,N471>0),1,0)'},
}

# ---------------------------------------------------------------- listas
MARCA = '"X"'


def b(c, a, z):
    return f'BASE!${c}${a}:${c}${z}'


SINO, ESTADO = b('C', 6, 7), b('E', 7, 9)
RANGOS_DETALLE = {372: (116, 122), 373: (124, 127), 374: (129, 130), 375: (132, 132), 376: (134, 134), 377: (136, 136), 378: (139, 155), 379: (169, 201), 380: (158, 160),
                  381: (203, 203), 382: (164, 166), 383: (209, 211), 384: (213, 213), 385: (215, 215), 386: (217, 217), 387: (219, 220), 388: (222, 227), 389: (229, 229),
                  390: (231, 234), 391: (236, 236), 392: (238, 239), 393: (241, 243), 394: (245, 248), 395: (250, 253), 396: (255, 255), 397: (257, 257), 398: (259, 266)}
RANGOS_DETALLE.update({399 + k: (267 + 2 * k, 268 + 2 * k) for k in range(7)})
RANGOS_DETALLE.update({407: (281, 282), 408: (283, 284), 409: (285, 287), 410: (288, 289), 411: (290, 291), 413: (292, 293), 414: (294, 295), 416: (296, 297), 417: (298, 299), 418: (300, 301)})
LISTAS = {
    FI: {**{m: MARCA for m in MARCAS}, 'B17': b('B', 6, 9), 'AC29': SINO, 'AC34': SINO, 'O71': b('A', 7, 9), 'AN51': b('I', 6, 36), 'AN53': b('I', 6, 36), 'AP51': b('J', 6, 17),
         'AP53': b('J', 6, 17), 'AR51': b('K', 6, 29), 'AR53': b('K', 6, 29), 'G202:G207': b('G', 7, 10), 'P202:P207': b('G', 13, 16), 'F491': b('A', 328, 331),
         'B690': b('G', 319, 321), 'L702:L708': SINO, 'O702:O708': b('G', 315, 317), 'S702:S708': b('G', 315, 317), 'R712': b('F', 6, 11), 'R714': b('F', 317, 321),
         **{f'AK{r}': b('G', a, z) for r, (a, z) in RANGOS_DETALLE.items()}},
    DA: {'G118:G127': b('D', 7, 10), **{r: SINO for r in ('AF137:AF138', 'AK142:AK149', 'AK151:AK160', 'AK165:AK166', 'AK169:AK179', 'AA184:AA187')},
         **{r: ESTADO for r in ('AK137:AK138', 'AP142:AP149', 'AP151:AP160', 'AP165:AP166', 'AP169:AP179', 'AF184:AF187')}},
    PT: {'C50': b('B', 315, 320), **{r: MARCA for r in ('C54', 'C55', 'C141', 'C142')}, 'B69': b('B', 306, 308), 'B111': b('B', 306, 308), 'B112': b('B', 311, 313),
         'B153:B158': b('D', 317, 322), 'B162:B163': b('E', 317, 318), 'B256:B265': b('D', 324, 333), 'B188': b('E', 309, 310), 'B189': b('E', 309, 310), 'B283:B284': b('E', 309, 310),
         'B184': b('E', 307, 307), 'B279': b('E', 307, 307), 'C202': b('E', 312, 313), 'C296': b('E', 312, 313), 'C353': b('A', 306, 308), 'J353': b('A', 306, 308),
         'C424': b('A', 306, 308), 'J363': b('A', 321, 322), 'B555': b('B', 331, 334)},
    PR: {'B178': '"SUMINISTRO Y COLOCACION DE GEOMEMBRANAS,SUMINISTRO Y COLOCACION DE ARCILLA"'},
}

# ---------------------------------------------------------------- erratas de los rótulos y de las listas
TEXTOS = {'Demandad a cubrir': 'Demanda a cubrir', 'Recojedor': 'Recogedor', '3,7.2 ¿': '3.7.2 ¿'}
QUEDAN = ('CORONEL PORTILLO', 'CALLER')  # restos del ejemplo que no pueden quedar en el libro


def quitar_hojas(files, hojas):
    """b) Fuera las hojas de imágenes; todas a la vista menos la de listas."""
    wb, rels = files['xl/workbook.xml'].decode('utf-8'), files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    etiquetas = {}
    for nombre in list(hojas):
        t = re.search(r'<sheet\b[^>]*name="' + re.escape(escapar(nombre)) + r'"[^>]*/>', wb).group(0)
        if nombre in QUITAR:
            rid = re.search(r'r:id="([^"]+)"', t).group(1)
            rels = re.sub(rf'<Relationship\b[^>]*\bId="{rid}"[^>]*/>', '', rels)
            ruta = hojas.pop(nombre)
            del files[ruta]
            files.pop(ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels', None)
        else:
            etiquetas[nombre] = re.sub(r'\s+state="[^"]*"', '', t) if nombre != SEL else t
    assert set(etiquetas) == set(ORDEN), set(etiquetas) ^ set(ORDEN)
    wb = re.sub(r'<sheets>.*?</sheets>', lambda m: '<sheets>' + ''.join(etiquetas[n] for n in ORDEN) + '</sheets>', wb, flags=re.S)
    nombres = ''.join(f'<definedName name="_xlnm.Print_Area" localSheetId="{k}">\'{escapar(n)}\'!{AREA_IMPRESION[n]}</definedName>' for k, n in enumerate(ORDEN) if n in AREA_IMPRESION)
    wb = re.sub(r'<definedNames>.*?</definedNames>', lambda m: f'<definedNames>{nombres}</definedNames>', wb, flags=re.S)
    files['xl/workbook.xml'], files['xl/_rels/workbook.xml.rels'] = wb.encode('utf-8'), rels.encode('utf-8')


def quitar_partes(files, hojas):
    """Botones, fotos del ejemplo, macros, impresoras y todo lo que ya nadie usa: se recorre el libro desde sus relaciones."""
    for nombre, ruta in hojas.items():
        rel = ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels'
        if rel in files:
            patron = r'<Relationship\b[^>]*Type="[^"]*/(?:printerSettings|ctrlProp|vmlDrawing|drawing|image|control|oleObject|package)"[^>]*/>'
            files[rel] = re.sub(patron, '', files[rel].decode('utf-8')).encode('utf-8')
        s = re.sub(r'(<pageSetup\b[^>]*?)\s+r:id="[^"]*"', r'\1', files[ruta].decode('utf-8'))
        k = s.index('</sheetData>')
        resto = re.sub(r'<legacyDrawing\b[^>]*/>', '', s[k:])
        if '<controls>' in resto:
            resto = re.sub(r'<mc:AlternateContent\b.*</mc:AlternateContent>', '', resto, flags=re.S)
        s = s[:k] + re.sub(r'<controls>.*?</controls>|<oleObjects>.*?</oleObjects>|<drawing\b[^>]*/>|<picture\b[^>]*/>', '', resto, flags=re.S)
        files[ruta] = s.encode('utf-8')
    wr = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    files['xl/_rels/workbook.xml.rels'] = re.sub(r'<Relationship\b[^>]*Type="[^"]*/(?:vbaProject|externalLink|calcChain)"[^>]*/>', '', wr).encode('utf-8')
    usadas, cola = {'[Content_Types].xml', '_rels/.rels'}, ['_rels/.rels']
    while cola:
        rel = cola.pop()
        base = os.path.dirname(os.path.dirname(rel))
        for t in re.findall(r'<Relationship\b[^>]*>', files[rel].decode('utf-8')):
            if 'TargetMode="External"' in t:
                continue
            d = re.search(r'\bTarget="([^"]+)"', t).group(1)
            d = d.lstrip('/') if d.startswith('/') else os.path.normpath(os.path.join(base, d)).replace('\\', '/')
            if d in usadas or d not in files:
                continue
            usadas.add(d)
            r = f'{os.path.dirname(d)}/_rels/{os.path.basename(d)}.rels'
            if r in files:
                usadas.add(r)
                cola.append(r)
    for n in [n for n in files if n not in usadas]:
        del files[n]
    for n in [n for n in files if n.startswith('xl/charts/chart')]:  # los números del ejemplo, guardados en el gráfico
        files[n] = re.sub(r'<c:pt\b.*?</c:pt>', '', files[n].decode('utf-8'), flags=re.S).encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override\b[^>]*PartName="/([^"]+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in files else '', ct)
    ct = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
    files['[Content_Types].xml'] = ct.encode('utf-8')
    if 'docProps/app.xml' in files:  # nombraba las hojas quitadas
        files['docProps/app.xml'] = (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                                     b'<Application>Microsoft Excel</Application></Properties>')
    core = files['docProps/core.xml'].decode('utf-8')
    files['docProps/core.xml'] = re.sub(r'(<dc:creator>|<cp:lastModifiedBy>)[^<]*', r'\1MINAM', core).encode('utf-8')
    for c in [x for x in files if re.fullmatch(r'xl/comments\d*\.xml', x)]:  # los autores de los comentarios son personas
        files[c] = re.sub(r'<author>[^<]*', '<author>MINAM', files[c].decode('utf-8')).encode('utf-8')


def textos(files, hojas, cuenta):
    """g) Erratas; los textos que ya ninguna celda usa (nombres de personas del ejemplo) se vacían sin mover los demás."""
    ss = files['xl/sharedStrings.xml'].decode('utf-8')
    usados = {int(v) for ruta in hojas.values() for v in re.findall(r'<c\b[^>]*\bt="s"[^>]*><v>(\d+)</v>', files[ruta].decode('utf-8'))}
    k = -1

    def uno(m):
        nonlocal k
        k += 1
        if k not in usados:
            cuenta['textos_quitados'] += 1
            return '<si><t/></si>'
        return m.group(0)
    ss = re.sub(r'<si>.*?</si>|<si/>', uno, ss, flags=re.S)
    for mal, bien in TEXTOS.items():
        assert mal in ss, ('no está el texto', mal)
        cuenta['textos'] += ss.count(mal)
        ss = ss.replace(mal, bien)
    files['xl/sharedStrings.xml'] = ss.encode('utf-8')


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
    quitar_hojas(files, hojas)
    estilos = H.Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = dict.fromkeys(('vaciadas', 'desbloqueadas', 'bloqueadas', 'formulas', 'agregadas', 'listas', 'listas_rotas', 'listas_repuestas',
                            'auxiliares', 'combinadas', 'estilos_columna', 'textos', 'textos_quitados', 'mostradas'), 0)
    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        for junta, partes in SEPARAR.get(nombre, {}).items():
            assert xml.count(f'ref="{junta}"') == 1, junta
            xml = re.sub(rf'<mergeCell\b[^>]*ref="{junta}"[^>]*/>', ''.join(f'<mergeCell ref="{x}"/>' for x in partes), xml)
        n = len(re.findall(r'<mergeCell\b', xml))
        xml = re.sub(r'<mergeCells\b[^>]*>', f'<mergeCells count="{n}">', xml)
        for n in MOSTRAR.get(nombre, []):
            xml, k = re.subn(rf'(<row\b[^>]*\br="{n}"[^>]*?)\s+hidden="1"', r'\1', xml)
            cuenta['mostradas'] += k
        h = H.Hoja(xml)
        ingresos, editables = set(celdas(INGRESOS.get(nombre, []))), set(celdas(EDITABLES.get(nombre, [])))
        libres, vaciar = ingresos | editables, set(VACIAR.get(nombre, []))
        valores, formulas = VALORES.get(nombre, {}), FORMULAS.get(nombre, {})
        assert not ingresos & editables, (nombre, 'ingreso y editable', ingresos & editables)
        assert not ingresos & (set(valores) | set(formulas)), (nombre, 'ingreso con fórmula', ingresos & (set(valores) | set(formulas)))
        assert not vaciar & (set(valores) | set(formulas) | ingresos), (nombre, 'vaciar', vaciar & (set(valores) | set(formulas)))
        for m in re.finditer(r'<mergeCell\b[^>]*\bref="([^"]+)"', xml):
            tapadas = set(celdas([m.group(1)])[1:]) & (libres | set(formulas) | set(valores))
            assert not tapadas, (nombre, 'tapada por', m.group(1), tapadas)
        for ref, f in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ref
            c[1] = f'<f>{escapar(f)}</f>'
            cuenta['auxiliares'] += 1
        for ref in [*libres, *formulas, *valores]:
            h.celda(ref, crear=True)
        for ref, de in ESTILOS.get(nombre, {}).items():
            c = h.celda(ref)
            c[0] = H.con_estilo(c[0], H.estilo_de(h.celda(de)[0]))
        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{letras(col)}{n}'
                if ref in formulas:
                    cuenta['formulas' if dentro and '<f' in dentro else 'agregadas'] += 1
                    a, dentro = H.sin_tipo(a), f'<f>{escapar(formulas[ref])}</f>'
                elif ref in valores:
                    v = valores[ref]
                    a, dentro = (H.sin_tipo(a) + ' t="inlineStr"', f'<is><t>{escapar(v)}</t></is>') if isinstance(v, str) else (H.sin_tipo(a), f'<v>{v}</v>')
                elif ref in ingresos or ref in vaciar:
                    cuenta['vaciadas'] += bool(dentro)
                    a, dentro = H.sin_tipo(a), None
                elif dentro is not None and '<f' in dentro and col < 16384:
                    dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                    a = H.sin_tipo(a)
                    assert not re.search(r'#REF!|\[\d+\]', dentro), (nombre, ref, dentro)
                s, libre = H.estilo_de(a), ref in libres
                if estilos.bloqueado(s) == libre:
                    a = H.con_estilo(a, estilos.con_bloqueo(s, not libre))
                    cuenta['desbloqueadas' if libre else 'bloqueadas'] += 1
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')
        nuevo = H.listas(h.xml(), LISTAS.get(nombre, {}), libres, cuenta)
        nuevo = H.proteger(H.bloquear_columnas_y_filas(nuevo, estilos, cuenta))
        compartidas = re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo)
        maestras = {re.search(r'\bsi="(\d+)"', t).group(1) for t in compartidas if ' ref="' in t}
        assert not {re.search(r'\bsi="(\d+)"', t).group(1) for t in compartidas} - maestras, (nombre, 'fórmulas compartidas sin maestra')
        nuevo = re.sub(r'\s+macro="[^"]*"|\s+tabSelected="[01]"|\s+topLeftCell="[^"]*"', '', nuevo)
        nuevo = re.sub(r'(<sheetPr\b[^>]*?)\s+codeName="[^"]*"', r'\1', nuevo)
        nuevo = re.sub(r'<selection\b[^>]*/>', '', nuevo)
        if nombre == FI:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')
    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')
    quitar_partes(files, hojas)
    textos(files, hojas, cuenta)
    todo = '\n'.join(d.decode('utf-8') for n, d in files.items() if n.endswith('.xml'))
    assert not [x for x in QUEDAN if x in todo], ('restos del ejemplo', [x for x in QUEDAN if x in todo])
    wb = files['xl/workbook.xml'].decode('utf-8')
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', '<workbookView activeTab="0"', wb, count=1)
    wb = re.sub(r'(<workbookPr\b[^>]*?)\s+codeName="[^"]*"', r'\1', wb)
    wb = re.sub(r'<mc:AlternateContent\b.*?</mc:AlternateContent>|<x15ac:absPath\b[^>]*/>|<externalReferences>.*?</externalReferences>', '', wb, flags=re.S)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')
    for n, d in files.items():
        if n.endswith(('.xml', '.rels')):
            ParserCreate().Parse(d, True)  # bien formado
    H.escribir(salida, files, fechas)
    print(f'b) hojas quitadas {len(QUITAR)}; quedan {len(hojas)}; filas a la vista {cuenta["mostradas"]}')
    print(f'c) celdas de ingreso {sum(len(set(celdas(r))) for r in INGRESOS.values())} ({cuenta["vaciadas"]} traían datos del ejemplo); editables con valor de fábrica '
          f'{sum(len(celdas(r)) for r in EDITABLES.values())}; bloqueadas {cuenta["bloqueadas"]}, desbloqueadas {cuenta["desbloqueadas"]}')
    print(f'd) fórmulas corregidas {cuenta["formulas"]}, agregadas {cuenta["agregadas"]}, auxiliares {cuenta["auxiliares"]}')
    for m, refs in MOTIVOS.items():
        print(f'   {len(refs):4}  {refs[0]}{" …" if len(refs) > 1 else ""}: {m}')
    print(f'e) celdas con lista {cuenta["listas"]}; g) erratas {cuenta["textos"]}, textos sin uso vaciados {cuenta["textos_quitados"]}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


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
