"""Arma la ficha en blanco (base.xlsx) de la FTE «Infraestructura de Riego» (MIDAGRI) a partir del formato
oficial (.xlsm, R.M. N° 0044-2021-MIDAGRI).

El formato oficial no se puede usar tal cual en la plataforma:
  - el balance hídrico lo calcula un formulario de macros (evapotranspiración, precipitación efectiva, calendario
    y Kc de los cultivos) y lo escribe como valores en ReporteBalance; las macros no corren en Collabora;
  - muestra y oculta filas con macros según contadores («Número de involucrados a analizar»…);
  - trae residuos de un caso de ejemplo (estaciones de Piura, medidas de riesgo, índice de cobertura «8.9»…);
  - tiene fórmulas que se equivocan (ver FORMULAS: cada una lleva su motivo).

Este script edita el XML dentro del zip (nunca guarda con openpyxl: perdería validaciones, controles y formatos
condicionales) y deja:
  a) sin vínculos externos, nombres rotos ni calcChain (herramientas/limpiar_libro.py);
  b) las celdas de ingreso desbloqueadas y VACÍAS, y todo lo demás bloqueado. Son de ingreso las que el formato
     trae desbloqueadas (sin fórmula y en una fila visible), menos NO_SE_LLENAN y más INGRESOS;
  c) visibles las filas que las macros mostrarían, para las ALTERNATIVAS 1 y 2 (la 3 y la 4 quedan ocultas), con
     los contadores en ese máximo (MOSTRAR, CONTADORES);
  d) con FORMULAS en lugar de las macros del balance hídrico (hoja ReporteBalance). Se conserva el método oficial;
     las diferencias, a propósito, están en el motivo de cada una;
  e) con tres cuadros nuevos en ReporteBalance (filas 196 a 244) para los datos del estudio que el formulario de
     macros pedía aparte: parámetros de los cultivos y Kc mensuales;
  f) sin macros: el libro queda como .xlsx;
  g) con los valores en caché de la ficha EN BLANCO (opción --collabora).

Uso:
  python preparar_base.py [FORMATO_OFICIAL.xlsm] [SALIDA.xlsx] [--collabora http://localhost:9980]
"""
import io
import os
import re
import subprocess
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CONOCIMIENTO = os.path.normpath(os.path.join(AQUI, '..', '..'))
FUENTE = os.path.join(CONOCIMIENTO, 'fuentes', 'midagri', '1_FORMATO_FTE_RIEGO_MIDAGRI.xlsm')
SALIDA = os.path.join(AQUI, 'base.xlsx')
LIMPIAR = os.path.join(CONOCIMIENTO, 'herramientas', 'limpiar_libro.py')

DG, AE, UP, INV, PO, HE, BR, AT, GE, SO, CT, ES, ML, CO, PF = (
    'DATOS GENERALES', 'AREA DE ESTUDIO', 'UNIDAD PRODUCTORA', 'INVOLUCRADOS', 'PROBLEMA-OBJETIVO', 'HORIZONTE DE EVALUACIÓN',
    'BRECHA DE SERVICIO', 'ANALISIS TÉCNICO', 'GESTIÓN', 'SOSTENIBILIDAD', 'COSTO TOTAL', 'EVALUACION SOCIAL', 'MARCO LOGICO',
    'CONCLUSIONES', 'Protocolo final')
RB, HSP, HCP, EA, BC, BD = 'ReporteBalance', 'BalanceHSP', 'BalanceHCP', 'Evaluacion_economicaAnexo', 'BaseDatosCultivos', 'Base de datos'
P = DG
XFA = 16381  # columnas auxiliares del formato (celdas enlazadas a casillas y botones: XFA a XFD)
CULTIVOS = 11  # máximo de cultivos del formato
MESES = 'BCDEFGHIJKLM'  # columnas de enero a diciembre en ReporteBalance
DIAS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

# c) Filas que se muestran.
MOSTRAR = {
    AE: [(46, 48), (60, 69)],
    INV: [(30, 39)],
    PO: [(114, 123)],
    HE: [(22, 27)],
    AT: [(64, 68), (90, 106), (121, 143)],
    SO: [(50, 58)],
    CT: [(15, 19), (22, 29), (31, 36), (55, 62), (76, 81), (105, 152), (165, 194), (435, 459), (525, 532), (534, 539), (542, 549),
         (563, 568), (587, 623), (636, 661), (819, 826), (828, 833), (836, 843), (857, 862), (865, 897), (910, 918)],
    ES: [(38, 176)],
    ML: [(18, 23)],
}
# Contadores de las macros: en el máximo visible.
CONTADORES = {AE: {'X43': 4, 'K58': 10, 'Y58': 10}, INV: {'F26': 10}, PO: {'G20': 2, 'P101': 2}, SO: {'N46': 10},
              CT: {'M30': 6, 'M75': 6, 'M120': 6, 'M165': 6}, HE: {}}

# b) Desbloqueadas de fábrica que NO se llenan: contadores, dibujo del cronograma, constantes y residuos.
NO_SE_LLENAN = {
    DG: ['C25'],
    BR: ['D43', 'F43:F46'],
    GE: ['J17:X45'],
    CT: ['G411', 'G437'],
    ES: ['B18', 'J27:X650'],
    HE: ['L16:O29'],
    PO: ['P101'],
    SO: ['E35:L35'],
    RB: ['A1:N645'],
    EA: ['A1:P261'],
}
# b) Celdas de ingreso que el formato deja bloqueadas (las llenaba una macro) o que faltaban.
INGRESOS = {
    AE: ['I90:I105'],                                                     # fuente de información de cada peligro
    UP: ['G48:G61', 'I48:I61', 'B68', *[f'G{r}' for r in range(96, 132)], 'N204:N206', 'Q204:Q206', 'S204:S206'],
    INV: ['E31:E39', 'H31:H39', 'K31:K39', 'N31:N39'],                    # la matriz solo estaba libre en su primera fila
    AT: ['I126:I143', 'K126:K143', 'G239:G242'],                          # metas de la alternativa 2; exposición
    GE: ['H64:H68', 'H70', 'H72:H74'],                                    # estado situacional de las condiciones previas
    CT: ['F584', 'F658'],
    SO: ['E20', 'B33', 'E50:E58', 'H50:H58', 'J50:J58', 'L50:L58'],       # riesgos: solo estaba libre el tipo
    CO: ['B12:B15', 'B19:B23'],
    PF: ['K8', 'K10:K18', 'K20:K33', 'K35:K43'],
    RB: ['C4', 'D6', 'B12', 'H12', 'B13', 'H13', 'F15', 'J15', 'B20:B31', 'C50', 'B52', 'F52', 'K52', 'D54', 'C56', 'D59:H70', 'C75', 'D77',
         'D80:D91', 'J81', 'J83:J87', 'A101:A111', 'D101:E111', 'G101:G111', 'J101:K111',
         'C149', 'C151', 'C153', 'C155', 'C157', 'I149', 'I151', 'I153', 'I155', 'I157',
         'A200:A214', 'D200:J214', 'B220:M230', 'B235:M245'],
    EA: ['C18:C28', 'C30:C40', 'C42:C52', 'C127:C137', 'C139:C149', 'N151:N161'],
}
# Celdas de prosa que conservan su encabezado de fábrica: el texto se escribe debajo de él.
ENCABEZADOS = {CO: {
    'B12': '7. Atributo 1: Que se encuentra alineado al cierre de brechas de infraestructura y/o servicios públicos.',
    'B13': '8. Atributo 2: Su contribución al bienestar de la población beneficiaria en particular y del resto de la sociedad en general.',
    'B14': '9. Atributo 3: Que asegure las condiciones para que dicho bienestar social generado sea sostenible durante la fase de funcionamiento del proyecto.',
    'B15': '10. JUICIO TÉCNICO SOBRE PROFUNDIZACIÓN DE LA INFORMACIÓN EMPLEADA EN LA ELABORACIÓN DEL ESTUDIO DE PRE INVERSIÓN',
    'B21': 'Variables críticas que pueden influir en la estimación de los costos de inversión',
    'B22': 'Las condiciones que podrían afectar la sostenibilidad del proyecto',
    'B23': 'Otros aspectos:',
}}
# Residuos de texto o valor del ejemplo en celdas que no son de ingreso.
VACIAR = {DG: ['C25'], ES: ['H24'], EA: ['D231'], RB: ['A20:A31', 'E19', 'C98', 'I98', 'B117:M127', 'B132:M142']}

FORMULAS, AUXILIARES, TEXTOS = {}, {}, {}


def f(hoja, celda, formula, motivo):
    assert celda not in FORMULAS.setdefault(hoja, {}), ('fórmula repetida', hoja, celda)
    FORMULAS[hoja][celda] = (formula, motivo)


def aux(hoja, celda, formula):
    AUXILIARES.setdefault(hoja, {})[celda] = formula


# ---- ReporteBalance: lo que calculaba el formulario «DatosBalanceHidrico»
MES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Setiembre', 'Octubre', 'Noviembre', 'Diciembre']
TANQUE, HARGREAVES, PENMAN, DIRECTO = 'Tanque Evaporimetro', 'Hargreaves', 'Penman-Monteith', 'ETo del estudio (mm/día)'
PE = ['Porcentaje Fijo', 'Precipitación Confiable', 'Fórmulas empíricas', 'USDA Soil Conservation Service', 'Precipitación no considerada']
M_VOL = 'Volumen mensual = caudal × segundos del mes (lo escribía la macro GuardarDatos_Click).'
M_ETO = 'Evapotranspiración: mismo cálculo de la macro CommandButton4_Click y de ETP(); el tanque escribía mm/día en la columna I y el balance lee la J.'
M_PE = 'Precipitación efectiva: misma función pe() de las macros.'
M_KC = ('Kc mensual: misma regla del formulario CalendarioCultivo (Kc del día 15 de cada mes según las etapas del cultivo). La macro copiaba a «con '
        'proyecto» los Kc de «sin proyecto»; aquí cada situación usa sus propios cultivos.')
for i, dias in enumerate(DIAS):
    r = 20 + i
    TEXTOS.setdefault(RB, {})[f'A{r}'] = MES[i]
    f(RB, f'C{r}', f'IF(B{r}="","",B{r}*86400*{dias})', M_VOL)
f(RB, 'C32', 'IF(COUNT(C20:C31)=0,"",SUM(C20:C31))', M_VOL)

ENCABEZADOS = {
    'D': ('EVAPORACIÓN (mm/día)', 'TEMPERATURA MEDIA (°C)', 'TEMPERATURA MÍNIMA (°C)', 'ETo DEL ESTUDIO (mm/día)'),
    'E': ('COEFICIENTE DEL TANQUE', 'HUMEDAD RELATIVA (%)', 'TEMPERATURA MÁXIMA (°C)', ''),
    'F': ('', 'FACTOR POR LATITUD: columna O', 'HUMEDAD RELATIVA (%)', ''),
    'G': ('', 'CORRECCIÓN POR ALTITUD: columna P', 'VELOCIDAD DEL VIENTO (km/día)', ''),
    'H': ('', 'CORRECCIÓN POR HR: columna Q', 'HORAS DE SOL (h/día)', ''),
    'I': ('', 'ETo (mm/mes)', 'RADIACIÓN SOLAR (MJ/m2/día)', ''),
}
for c, (t, h, p, d) in ENCABEZADOS.items():
    f(RB, f'{c}58', f'IF($D$54="{TANQUE}","{t}",IF($D$54="{HARGREAVES}","{h}",IF($D$54="{PENMAN}","{p}",IF($D$54="{DIRECTO}","{d}",""))))', M_ETO)
TEXTOS[RB]['J58'] = 'ETo (mm/día)'
for c, t in {'O': 'Factor por latitud', 'P': 'Corrección por altitud', 'Q': 'Corrección por HR', 'R': 'Declinación (rad)', 'S': 'Ángulo horario (rad)',
             'T': 'Ra (MJ/m2/día)', 'U': 'Rs (MJ/m2/día)', 'V': 'es (kPa)', 'W': 'Pendiente (kPa/°C)', 'X': 'Rn (MJ/m2/día)'}.items():
    aux(RB, f'{c}58', f'"{t}"')
aux(RB, 'S56', '-$F$52*PI()/180')                                        # latitud sur, en radianes
aux(RB, 'S55', '0.000665*101.3*((293-0.0065*N($B$52))/293)^5.26')        # constante psicrométrica
for i, dias in enumerate(DIAS):
    r, m = 59 + i, i + 1
    j = int(275 * m / 9 - 30 + 15) - 2 + (2 if m < 3 else 0)             # día juliano del día 15 (radiacione())
    es = lambda t: f'0.6108*EXP(17.27*{t}/({t}+237.3))'
    sb = lambda t: f'0.000000004903*({t}+273.16)^4'                      # tabla de Stefan-Boltzmann del formato, como ecuación
    hay = f'OR($D$54<>"{HARGREAVES}",D{r}="",E{r}="",$F$52="")'
    pen = f'OR($D$54<>"{PENMAN}",COUNT(D{r}:H{r})<5,$F$52="")'
    aux(RB, f'O{r}', f'IF({hay},"",VLOOKUP(MAX(1,MIN(19,INT($F$52))),{BC}!$AO$30:$BA$48,{m + 1},FALSE))')
    aux(RB, f'P{r}', f'IF({hay},"",1+0.04*(N($B$52)/2000))')
    aux(RB, f'Q{r}', f'IF({hay},"",IF(E{r}<=64,1,0.166*SQRT(100-E{r})))')
    aux(RB, f'R{r}', f'0.409*SIN(2*PI()*{j}/365-1.39)')
    aux(RB, f'S{r}', f'IF($F$52="","",ACOS(-TAN(R{r})*TAN($S$56)))')
    aux(RB, f'T{r}', f'IF($F$52="","",37.586031360582*(1+0.033*COS(2*PI()*{j}/365))*(S{r}*SIN($S$56)*SIN(R{r})+COS($S$56)*COS(R{r})*SIN(S{r})))')
    aux(RB, f'U{r}', f'IF({pen},"",(0.25+0.5*H{r}/(7.63943726841098*S{r}))*T{r})')
    aux(RB, f'V{r}', f'IF({pen},"",({es(f"D{r}")}+{es(f"E{r}")})/2)')
    aux(RB, f'W{r}', f'IF({pen},"",4098*{es(f"((D{r}+E{r})/2)")}/((D{r}+E{r})/2+237.3)^2)')
    aux(RB, f'X{r}', f'IF({pen},"",0.77*U{r}-({sb(f"E{r}")}+{sb(f"D{r}")})/2*(0.34-0.14*SQRT(V{r}*F{r}/100))*(1.35*U{r}/((0.75+2*N($B$52)/100000)*T{r})-0.35))')
    u = f'(G{r}*0.0115741)'
    f(RB, f'I{r}', f'IF($D$54="{HARGREAVES}",IF({hay},"",(D{r}*9/5+32)*O{r}*P{r}*Q{r}),IF($D$54="{PENMAN}",U{r},""))', M_ETO)
    f(RB, f'J{r}', f'IF(D{r}="","",IF($D$54="{TANQUE}",IF(AND(E{r}="",$C$56=""),"",D{r}*IF(E{r}="",$C$56,E{r})),IF($D$54="{HARGREAVES}",IF(I{r}="","",I{r}/{dias}),'
      f'IF($D$54="{DIRECTO}",D{r},IF($D$54="{PENMAN}",IF(X{r}="","",0.408*X{r}*W{r}/(W{r}+$S$55*(1+0.34*{u}))'
      f'+(V{r}-V{r}*F{r}/100)*$S$55/(W{r}+$S$55*(1+0.34*{u}))*900/((D{r}+E{r})/2+273)*{u}),"")))))', M_ETO)
    # Precipitación efectiva
    q = 80 + i
    f(RB, f'E{q}', f'IF($D$77="{PE[4]}",0,IF(D{q}="","",IF($D$77="{PE[0]}",IF($J$81="","",D{q}*$J$81),IF($D$77="{PE[1]}",IF(D{q}<=70,MAX(0,0.6*D{q}-10),0.8*D{q}-24),'
      f'IF($D$77="{PE[2]}",IF(COUNT($J$83:$J$87)<5,"",MAX(0,IF(D{q}<=$J$83,$J$84*D{q}-$J$85,$J$86*D{q}-$J$87))),'
      f'IF($D$77="{PE[3]}",IF(D{q}<=250,D{q}*(125-0.2*D{q})/125,125+0.1*D{q}),""))))))', M_PE)
for c in 'DEFGHIJ':
    f(RB, f'{c}71', f'IF(COUNT({c}59:{c}70)=0,"",AVERAGE({c}59:{c}70))', M_ETO)
for c in 'DE':
    f(RB, f'{c}92', f'IF(COUNT({c}80:{c}91)=0,"",SUM({c}80:{c}91))', M_PE)

f(RB, 'C98', 'COUNTA(A101:A111)', 'Número de cultivos (lo escribía la macro).')
f(RB, 'I98', 'COUNTA(G101:G111)', 'Número de cultivos (lo escribía la macro).')
f(RB, 'E112', 'SUM(E101:E111)', 'Área total de la cédula de cultivos (lo escribía la macro).')
f(RB, 'K112', 'SUM(K101:K111)', 'Área total de la cédula de cultivos (lo escribía la macro).')
# Situación: (nombre, siembra, área) de la cédula; 1.ª fila del calendario, de los Kc y de los Kc del estudio; 1.ª columna auxiliar
AUX_COL = ['ms', 'est', 'cat', 'ki', 'km', 'kf', 'di', 'dd', 'dm', 'df', 't', 'nm']


def letra(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


for nom, sie, cal, kc, est, a0 in (('A', 'D', 117, 167, 220, 27), ('G', 'J', 132, 182, 235, 52)):
    X = {k: letra(a0 + n) for n, k in enumerate(AUX_COL)}
    D = [letra(a0 + 12 + n) for n in range(12)]                          # día del ciclo al día 15 de cada mes
    for k, c in X.items():
        aux(RB, f'{c}100', f'"{k}"')
    for i in range(CULTIVOS):
        r = 101 + i
        x = {k: f'${c}{r}' for k, c in X.items()}
        aux(RB, f"{X['ms']}{r}", f'IF({sie}{r}="","",IF(LOWER(LEFT(TRIM({sie}{r}),3))="sep",9,IFERROR(MATCH(LEFT(TRIM({sie}{r}),3)&"*",{BC}!$Z$3:$Z$14,0),"")))')
        aux(RB, f"{X['est']}{r}", f'IF({nom}{r}="","",IFERROR(MATCH({nom}{r},$A$200:$A$214,0),""))')
        aux(RB, f"{X['cat']}{r}", f'IF({nom}{r}="","",IFERROR(MATCH({nom}{r},{BC}!$B$3:$B$191,0),""))')
        for k, ce, cc in (('ki', 'D', 'H'), ('km', 'E', 'I'), ('kf', 'F', 'J'), ('di', 'G', 'C'), ('dd', 'H', 'D'), ('dm', 'I', 'E'), ('df', 'J', 'F')):
            aux(RB, f'{X[k]}{r}', f'IF({x["est"]}<>"",N(INDEX(${ce}$200:${ce}$214,{x["est"]})),IF({x["cat"]}<>"",N(INDEX({BC}!${cc}$3:${cc}$191,{x["cat"]})),""))')
        aux(RB, f"{X['t']}{r}", f'IF({x["di"]}="","",SUM({x["di"]}:{x["df"]}))')
        aux(RB, f"{X['nm']}{r}", f'IF(OR({x["ms"]}="",{x["t"]}=""),"",MIN(11,(YEAR(DATE(2020,{x["ms"]},1)+{x["t"]})-2020)*12+MONTH(DATE(2020,{x["ms"]},1)+{x["t"]})-{x["ms"]}))')
        f(RB, f'A{cal + i}', f'IF({nom}{r}="","",{nom}{r})', M_KC)
        f(RB, f'A{kc + i}', f'IF({nom}{r}="","",{nom}{r})', M_KC)
        TEXTOS[RB].setdefault(f'A{est + i}', None)
        f(RB, f'A{est + i}', f'IF({nom}{r}="","",{nom}{r})', 'Cuadro nuevo: Kc mensuales del estudio.')
        for n, c in enumerate(MESES):
            d = f'${D[n]}{r}'
            aux(RB, f'{D[n]}{r}', f'IF({x["ms"]}="","",MOD(DATE(2021,{n + 1},1)-DATE(2021,{x["ms"]},1),365)+15)')
            curva = (f'IF({d}<={x["di"]},{x["ki"]},IF({d}<={x["di"]}+{x["dd"]},{x["ki"]}+({x["km"]}-{x["ki"]})*({d}-{x["di"]})/{x["dd"]},'
                     f'IF({d}<={x["di"]}+{x["dd"]}+{x["dm"]},{x["km"]},IF({d}<={x["t"]},{x["km"]}+({x["kf"]}-{x["km"]})*({d}-{x["di"]}-{x["dd"]}-{x["dm"]})/{x["df"]},{x["kf"]}))))')
            f(RB, f'{c}{kc + i}', f'IF(${nom}{r}="","",IF(COUNT($B{est + i}:$M{est + i})>0,IF({c}{est + i}="","",{c}{est + i}),'
                                  f'IF(OR({x["ms"]}="",N({x["t"]})=0),"",IF(MOD({n + 1}-{x["ms"]},12)>{x["nm"]},"",{curva}))))', M_KC)
            f(RB, f'{c}{cal + i}', f'IF(N({c}{kc + i})>0,1,"")', M_KC)
for c in 'CI':
    f(RB, f'{c}159', f'IF(COUNT({c}149,{c}151,{c}153)<3,"",{c}149*{c}151*{c}153)', 'Eficiencia de riego = conducción × distribución × aplicación (la escribía la macro).')

# e) Cuadros nuevos (copian el estilo de «Factores de cultivo», filas 162-177)
TEXTOS[RB].update({
    'A196': 'Datos del estudio para los factores de cultivo (opcional)',
    'A198': 'Kc y duración de las etapas de los cultivos según el estudio. Si se deja vacío, el formato usa los del catálogo de la hoja BaseDatosCultivos (el nombre del cultivo debe ser el mismo).',
    'A199': 'Cultivo', 'D199': 'Kc inicial', 'E199': 'Kc medio', 'F199': 'Kc final', 'G199': 'Días etapa inicial', 'H199': 'Días etapa desarrollo', 'I199': 'Días etapa media', 'J199': 'Días etapa maduración',
    'A217': 'Kc mensuales del estudio, situación actual (si se llenan, reemplazan a los calculados)', 'A219': 'Cultivo',
    'A232': 'Kc mensuales del estudio, situación futura (si se llenan, reemplazan a los calculados)', 'A234': 'Cultivo',
})
for n, c in enumerate(MESES):
    TEXTOS[RB][f'{c}219'] = TEXTOS[RB][f'{c}234'] = MES[n][:3].upper()
TEXTOS[RB] = {k: v for k, v in TEXTOS[RB].items() if v is not None}
# Estilo de las celdas nuevas: destino → celda modelo de la misma hoja
ESTILO_DE = {RB: {
    **{f'{c}{r}': f'{c}162' for c in 'ABCDEFGHIJKLM' for r in (196,)},
    **{f'{c}199': 'B166' for c in 'ABCDEFGHIJ'}, **{f'{c}{r}': 'B167' for c in 'ABCDEFGHIJ' for r in range(200, 215)},
    **{f'{c}{r}': f'{c}166' for c in 'ABCDEFGHIJKLM' for r in (219, 234)},
    **{f'{c}{r}': f'{c}167' for c in 'ABCDEFGHIJKLM' for b in (220, 235) for r in range(b, b + 11)},
    **{f'{c}58': 'B166' for c in 'DEFGHIJ'},
}, EA: {**{f'N{r}': f'C{r}' for r in range(151, 162)}}}
UNIR = {RB: ['A196:M196', *[f'A{r}:C{r}' for r in range(199, 215)]]}

# ---- BalanceHSP y BalanceHCP
M_TRANSP = 'La misma transposición, celda a celda (la matriz TRANSPOSE no se recalcula en todos los programas).'
M_FILA = 'Tomaba el Kc y el área del cultivo buscándolo por su nombre: si el mismo cultivo se siembra dos veces, repetía el primero. Ahora toma su propia fila.'
M_DIAS = 'El módulo de riego usaba 31 días para todos los meses; ahora usa los días de cada mes, como el volumen mensual (fila 22).'
CM = 'CDEFGHIJKLMN'
for hoja in (HSP, HCP):
    for n, c in enumerate(CM):
        f(hoja, f'{c}54', f'N({RB}!B{20 + n})', M_TRANSP)
        for k in range(CULTIVOS):
            b = 137 + 15 * k
            f(hoja, f'{c}{b + 3}', f'IF(N({c}{123 + k})=0,"",{c}{123 + k})', M_FILA)
            f(hoja, f'{c}{b + 5}', f'N({RB}!E{80 + n})', M_TRANSP)
            f(hoja, f'{c}{b + 10}', f'IF({c}{b + 8}="","",IF({c}{b + 7}="","",IF({c}{b + 9}="","",{c}{b + 7}*(1000/(3600*{DIAS[n]}*{c}{b + 9}))/{c}{b + 8})))', M_DIAS)
            f(hoja, f'{c}{b + 11}', f'IF({c}{b + 3}="","",$B${123 + k})', M_FILA)
    for k in range(CULTIVOS):  # la columna «Has» del cuadro de Kc
        f(hoja, f'B{123 + k}', f'IF(B{10 + k}="","",B{10 + k})', M_FILA)

# ---- Anexo económico
M_PRECIO = 'El precio con proyecto era el de la misma fila sin proyecto aunque el cultivo cambiara; ahora es el de su cultivo, y la columna N recibe el de un cultivo nuevo.'
for i in range(CULTIVOS):
    r = 151 + i
    f(EA, f'C{r}', f'IF(N{r}<>"",N{r},IF(B{r}="","",IF(B{r}=B{42 + i},IF(C{42 + i}="","",C{42 + i}),IFERROR(INDEX($C$42:$C$52,MATCH(B{r},$B$42:$B$52,0)),""))))', M_PRECIO)
for r in (*range(42, 53), *range(151, 162)):
    f(EA, f'M{r}', f'IFERROR(AVERAGE(C{r}:L{r}),"")', 'Mostraba #DIV/0! en las filas sin cultivo.')
TEXTOS[EA] = {'N150': 'Precio (S/ por kg) de un cultivo que no está en la situación sin proyecto'}

# ---- Área de estudio
M_UBI = 'El ubigeo se buscaba solo por el nombre del distrito y salía mal cuando el nombre se repite en otra provincia; ahora se busca dentro de su provincia.'
for r in (19, 20, 21, 27, 28, 29):
    aux(AE, f'AD{r}', f"IFERROR(MATCH(MID(INDEX('{BD}'!$E$2:$E$222,MATCH(G{r},'{BD}'!$D$2:$D$222,0)),2,4),'{BD}'!$H$2:$H$2095,0),\"\")")
    for c, k in (('S', 1), ('W', 3)):
        f(AE, f'{c}{r}', f"IFERROR(INDEX('{BD}'!$H$2:$J$2095,$AD{r}-1+MATCH($K{r},OFFSET('{BD}'!$G$2,$AD{r}-1,0,45,1),0),{k}),\"\")", M_UBI)
for i in range(16):
    f(AE, f'AA{123 + i}', f'IF(UPPER(TRIM(G{90 + i}))="SI","c","b")', 'Un peligro sin marcar contaba como presente; ahora solo cuentan los marcados SI.')

# ---- Problema, objetivo y alternativas
M_COD = 'La acción se busca por su código («a 1.2»), no por el texto exacto de la lista.'
M_ORD = 'Si la alternativa no tenía acciones excluyentes, la numeración contaba las filas vacías y ninguna acción pasaba a metas ni a costos.'
for r in range(104, 134):
    f(PO, f'U{r}', f'COUNTIF($T$103:T{r},"c")', M_ORD)
    f(PO, f'AD{r}', f'COUNTIF($AC$103:AC{r},"c")', M_ORD)


def accion(c):
    return (f'IF({c}="","",IFERROR(INDEX($Q$56:$Q$88,(VALUE(MID(TRIM({c}),3,FIND(".",TRIM({c}))-3))-1)*3+VALUE(MID(TRIM({c}),FIND(".",TRIM({c}))+1,1))),MID({c},8,LEN({c})-2)))')


for alt, col in ((104, 'V'), (114, 'AE')):
    for b, c in ((104, 'F'), (114, 'J'), (124, 'N')):
        for i in range(10):
            f(PO, f'{col}{b + i}', accion(f'{c}{alt + i}'), M_COD)

# ---- Horizonte, brecha, análisis técnico
f(HE, 'H20', 'IFERROR(IF(AND(H22="",H26=""),"",MIN(H22,H26)),"")', 'Traía un 10 del ejemplo en lugar de la fórmula de las demás alternativas.')
M_HM3 = 'Las cantidades son millones de metros cúbicos (Hm3), no m3: vienen de la fila «MMC» del balance hídrico.'
TEXTOS[BR] = {'E37': 'Hm3 (millones de m3)', 'E59': 'Hm3 (millones de m3)', 'E65': 'Hm3 (millones de m3)'}
f(BR, 'F43', 'IFERROR(IF(D43="","","Hm3"),"")', M_HM3)
f(BR, 'F45', 'IFERROR(IF(D45="","","Hm3"),"")', M_HM3)
for i in range(30):
    f(AT, f'J{126 + i}', f"IFERROR(IF(F{126 + i}=\"Infraestructura\",INDEX('{BD}'!$Y$127:$Z$142,MATCH(D{126 + i},Infraestructura,0),1),\"\"),\"\")",
      'La unidad de la dimensión de la alternativa 2 salía de otra tabla (a partir del 7.º activo daba error).')

M_EQU = 'Las compuertas son equipos: la tabla las rotulaba como intangibles.'
for r in (*range(89, 119), *range(126, 156)):
    f(AT, f'F{r}', f'IFERROR(IF(D{r}="","",IF(COUNTIF(Infraestructura,D{r})>0,"Infraestructura",IF(COUNTIF(Equipos,D{r})>0,"Equipos","Intangibles"))),"")', M_EQU)
for r0, filas in ((12, [*range(63, 70), 90]), (22, [*range(79, 83), 91]), (32, [*range(84, 89), 92]), (42, [*range(94, 99), 102])):
    for i, z in enumerate(filas):
        aux(BD, f'AZ{r0 + i}', f'$Z${z}')

# ---- Sostenibilidad y costos
f(SO, 'F20', f'N({HCP}!O22)*1000000', 'Traía el volumen del ejemplo (22 825 259 m3); ahora es la demanda anual con proyecto del balance hídrico.')
f(SO, 'H20', f"N('{UP}'!F31)", 'Apuntaba a una celda equivocada; la tarifa actual está en 3.04.')
M_OYM = 'La fila (b) estaba vacía y la cobertura salía sin costo; ahora trae la operación y el mantenimiento con proyecto de 11.02, año por año.'
for c in 'FGHIJKLMNO':
    f(SO, f'{c}27', f"N('{CT}'!{c}423)+N('{CT}'!{c}428)", M_OYM)
f(BR, 'L48', 'IFERROR(IF(AND(L43="",L45=""),G48,N(L45)+N(L43)),"")',
  'El instructivo (7.04) pide poner la oferta actual cuando no hay optimización; vacía, la oferta y la brecha salían como si no hubiera agua.')
M_SOLES = 'DOLLAR usa la moneda del programa (en el editor web salía «$»); el monto se escribe siempre en soles.'
SOLES = '"S/ "&TEXT(%s,"#,##0.00")'
f(ML, 'E24', f"""IFERROR("- Costo de la Inversión, por un monto que asciende a "&{SOLES % f"'{CT}'!M103"},"")""", M_SOLES)
f(ML, 'E35', f"""IFERROR("- Costo Directo de la Inversión, por un monto que asciende a "&{SOLES % f"('{CT}'!M92+'{CT}'!M47)"},"")""", M_SOLES)
f(CO, 'B9', f"""IFERROR("4. Los costos del proyecto a precios privados de la alternativa seleccionada asciende a "&{SOLES % f"'{ES}'!D252"}&",  a precios sociales a la suma de "&{SOLES % f"'{ES}'!F252"}"""
  f"""&". Con respecto a los costos de O&M debemos indicar que estos asciende a "&{SOLES % f"'{ES}'!D263"}&" a precios privados y a "&{SOLES % f"('{ES}'!F263+'{ES}'!F289)"}&" a precios sociales.","")""", M_SOLES)
f(CO, 'B10', f"""IFERROR("5. Los indicadores de rentabilidad obtenidos para la alternativa propuesta son: Valor Actual Neto a Precios Sociales (VANS) "&{SOLES % f"'{ES}'!F325"}"""
  f"""&" y la Tasa Interna de Retorno Social (TIRS) "&ROUND('{ES}'!F326*100,2)&"%.","")""", M_SOLES)
for n, k in ((586, 578), (660, 652)):
    f(CT, f'F{n}', f'IF(L{k}="","",L{k}-N(F{n - 2}))', 'Sin aporte de los beneficiarios quedaba vacío; ahora el total se financia con fondos públicos.')

M_UND = 'Las compuertas no tienen dimensión física (el formato no les pone unidad) y su costo salía 0; ahora se costean por unidad física. Las demás, por su dimensión.'
for r in (*range(21, 30), *range(111, 120)):
    f(CT, f'N{r}', f'IFERROR(IF(G{r}="","",IF(K{r}="",M{r}*J{r},M{r}*L{r})),"")', M_UND)
# Indicadores para las reglas de la revisión (fuera de lo que se ve).
aux(CT, 'XFD2', 'IFERROR(ROUND(100*$M$92/$M$103,2),"")')
for r in (89, 126):
    aux(AT, f'XFD{r}', f'SUMPRODUCT(($J${r}:$J${r + 17}<>"")*($K${r}:$K${r + 17}="")*($D${r}:$D${r + 17}<>""))')
aux(AE, 'XFD2', 'COUNTIF($G$90:$G$105,"SI")')
_C = [37 + 7 * i for i in range(20)]
aux(ES, 'XFD2', '+'.join(f'IF(AND(N($D${r})>0,ABS(N($C${r})-1)>0.005),1,0)' for r in _C))

# ---- Evaluación social: sensibilidad
M_SENS = ('La tabla de datos (TABLE) no se conserva fuera de Excel; el VAN es lineal en beneficios e inversión, así que cada celda es el VAN base más '
          'la variación de ambos (mismo resultado).')
TEXTOS[ES] = {'W339': 0.5}  # traía 0.2 para la variación de −50 %
for i in range(7):
    for c in 'RSTUVWX':
        f(ES, f'{c}{340 + i}', f'IF(N($F$252)=0,"",$F$325+($Q{340 + i}-1)*(N($C$304)+NPV(0.08,$D$304:$M$304))-({c}$339-1)*N($C$311))', M_SENS)

# ---- Resumen de la gestión del riesgo
M_RES = 'Al máximo del segundo elemento le faltaban dos peligros y la fragilidad por mantenimiento del tercero era un 0 escrito a mano.'
f('Resumen', 'F249', 'IFERROR(MAX(' + ','.join(f'Vulnerabilidad_AT!J{r}' for r in range(11, 42, 6)) + '),"")', M_RES)
f('Resumen', 'F252', 'IFERROR(MAX(' + ','.join(f'Vulnerabilidad_AT!P{r}' for r in range(12, 43, 6)) + '),"")', M_RES)

# d) Listas nuevas o cambiadas: hoja → {rango: fórmula o None (quitar)}
SI_NO = '"Si,No"'
LISTAS = {
    UP: {'I48:I61': SI_NO, 'G96:G131': SI_NO},
    INV: {'E31:E39': '"Cooperante,Beneficiario,Oponente,Perjudicado"'},
    AT: {'G239:G242': SI_NO},
    SO: {'H50:H58': '"Baja,Media,Alta"', 'J50:J58': '"Bajo,Medio,Alto"'},
    RB: {'D54': f'"{TANQUE},{HARGREAVES},{PENMAN},{DIRECTO}"', 'D77': f'"{",".join(PE)}"',
         'D101:D111': f'{BC}!$Z$3:$Z$14', 'J101:J111': f'{BC}!$Z$3:$Z$14'},
}
# Formatos de número de celdas de ingreso o cálculo (id de numFmt: 1 = 0, 2 = 0.00, 3 = #,##0, 4 = #,##0.00, 9 = 0 %, 14 = fecha)
FORMATOS = {
    RB: {2: ['D59:J71', 'D80:E92', 'B167:M177', 'B182:M192', 'B220:M230', 'B235:M245', 'D200:F214', 'J83:J87', 'E101:E112', 'K101:K112'],
         3: ['C20:C32'], 9: ['C149', 'C151', 'C153', 'I149', 'I151', 'I153', 'J81'], 10: ['C159', 'I159'], 1: ['G200:J214', 'C98', 'I98'], 0: ['B20:B31']},
    EA: {4: ['N151:N161']},
}
NOMBRES = {
    'Ai': f"'{PO}'!$XFC$56:$XFC$65", 'Ac': f"'{PO}'!$XFD$56:$XFD$65",  # la lista se cortaba en la 3.ª y la 6.ª acción
    # compuertas y «Adquisición» están en el catálogo y en el instructivo, pero las listas de 5.02 no llegaban hasta ellas
    **{f'_cd1{k}': f"'{BD}'!$AZ${2 + 10 * k}:$AZ${2 + 10 * k + n}" for k, n in ((1, 7), (2, 4), (3, 5))},
    **{f'_cd1{k}1': f"'{BD}'!$AZ$42:$AZ$47" for k in (1, 2, 3)},
    'Equipos': f"'{BD}'!$Z$90:$Z$92", 'Intangibles': f"'{BD}'!$Z$71:$Z$77",
}
# Columnas auxiliares de cálculo de los Kc en ReporteBalance: AA a BX
COLUMNAS_OCULTAS = {RB: (27, 76)}
INGRESO_FINAL = {}
PROTECCION = '<sheetProtection sheet="1" objects="1" scenarios="1" formatCells="0" formatColumns="0" formatRows="0"/>'

CELDA = re.compile(r'<c\b([^>]*?)(/>|>(.*?)</c>)', re.S)
FILA = re.compile(r'<row\b([^>]*?)(/>|>(.*?)</row>)', re.S)


def col_num(letras):
    n = 0
    for ch in letras:
        n = n * 26 + ord(ch) - 64
    return n


def col_letras(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def partir(ref):
    m = re.match(r'\$?([A-Z]+)\$?(\d+)$', ref)
    return col_num(m.group(1)), int(m.group(2))


def celdas(rangos):
    out = []
    for rg in rangos:
        a, b = (rg.split(':') + [rg])[:2]
        (c1, r1), (c2, r2) = partir(a), partir(b)
        out += [f'{col_letras(c)}{r}' for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
    return out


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
    """cellXfs de styles.xml: saber si un estilo bloquea y crear variantes (bloqueada, desbloqueada, %)."""

    def __init__(self, xml):
        self.xml = xml
        self.m = re.search(r'<cellXfs\b[^>]*>(.*?)</cellXfs>', xml, re.S)
        self.xfs = [x.group(0) for x in re.finditer(r'<xf\b[^>]*?(?:/>|>.*?</xf>)', self.m.group(1), re.S)]
        self.nuevos = []
        self.cache = {}

    def xf(self, i):
        todos = self.xfs + self.nuevos
        return todos[i] if 0 <= i < len(todos) else self.xfs[0]

    def bloqueado(self, i):
        return not re.search(r'<protection\b[^>]*\blocked="(?:0|false)"', self.xf(i))

    def _nuevo(self, clave, xf):
        if clave not in self.cache:
            self.cache[clave] = len(self.xfs) + len(self.nuevos)
            self.nuevos.append(xf)
        return self.cache[clave]

    def con_bloqueo(self, i, bloquear):
        if self.bloqueado(i) == bloquear:
            return i
        xf = self.xf(i)
        prot = '' if bloquear else '<protection locked="0"/>'
        xf = re.sub(r'<protection\b[^>]*?(?:/>|>.*?</protection>)', '', xf, flags=re.S)
        if prot:
            xf = xf[:-2] + f'>{prot}</xf>' if xf.endswith('/>') else xf.replace('</xf>', f'{prot}</xf>')
        elif re.fullmatch(r'<xf\b[^>]*></xf>', xf):
            xf = xf[:-len('></xf>')] + '/>'
        xf = re.sub(r'\bapplyProtection="[^"]*"', 'applyProtection="1"', xf) if 'applyProtection=' in xf else xf.replace('<xf', '<xf applyProtection="1"', 1)
        return self._nuevo(('b', i, bloquear), xf)

    def con_formato(self, i, num_fmt):
        xf = self.xf(i)
        xf = re.sub(r'\bnumFmtId="\d+"', f'numFmtId="{num_fmt}"', xf) if 'numFmtId=' in xf else xf.replace('<xf', f'<xf numFmtId="{num_fmt}"', 1)
        xf = re.sub(r'\bapplyNumberFormat="[^"]*"', 'applyNumberFormat="1"', xf) if 'applyNumberFormat=' in xf else xf.replace('<xf', '<xf applyNumberFormat="1"', 1)
        return self._nuevo(('f', i, num_fmt), xf)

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


class Hoja:
    """Filas y celdas de una hoja, editables y serializables en orden."""

    def __init__(self, xml):
        if '<sheetData/>' in xml:
            xml = xml.replace('<sheetData/>', '<sheetData></sheetData>')
        i, j = xml.index('<sheetData'), xml.index('</sheetData>') + len('</sheetData>')
        self.antes, self.despues = xml[:i], xml[j:]
        cuerpo = xml[i:j]
        self.filas = {}  # n → [attrs, {col: [attrs, interior|None]}]
        for mf in FILA.finditer(cuerpo):
            n = int(re.search(r'\br="(\d+)"', mf.group(1)).group(1))
            cs = {}
            for mc in CELDA.finditer(mf.group(3) or ''):
                ref = re.search(r'\br="([A-Z]+\d+)"', mc.group(1)).group(1)
                cs[partir(ref)[0]] = [mc.group(1), mc.group(3) if mc.group(2) != '/>' else None]
            self.filas[n] = [mf.group(1), cs]

    def celda(self, ref, crear=False):
        col, n = partir(ref)
        if n not in self.filas:
            if not crear:
                return None
            self.filas[n] = [f' r="{n}"', {}]
        cs = self.filas[n][1]
        if col not in cs:
            if not crear:
                return None
            cs[col] = [f' r="{ref}"', None]
            self.filas[n][0] = re.sub(r'\s+spans="[^"]*"', '', self.filas[n][0])
        return cs[col]

    def xml(self):
        partes = []
        for n in sorted(self.filas):
            attrs, cs = self.filas[n]
            cuerpo = ''.join(f'<c{a}/>' if dentro is None else f'<c{a}>{dentro}</c>' for _, (a, dentro) in sorted(cs.items()))
            partes.append(f'<row{attrs}>{cuerpo}</row>' if cuerpo else f'<row{attrs}/>')
        return f'{self.antes}<sheetData>{"".join(partes)}</sheetData>{self.despues}'


DV = re.compile(r'<((?:x14:)?)dataValidation\b([^>]*?)(?<!/)>(.*?)</\1dataValidation>', re.S)
ROTA = re.compile(r'#REF!|\[\d+\]|\.xls')


def rangos(refs):
    """Celdas sueltas → rangos por columna."""
    out, por_col = [], {}
    for r in refs:
        c, n = partir(r)
        por_col.setdefault(c, []).append(n)
    for c, ns in sorted(por_col.items()):
        ns = sorted(set(ns))
        ini = ant = ns[0]
        for n in [*ns[1:], None]:
            if n is not None and n == ant + 1:
                ant = n
                continue
            out.append(f'{col_letras(c)}{ini}' + (f':{col_letras(c)}{ant}' if ant > ini else ''))
            ini = ant = n
    return out


def listas(xml, cambios, ingresos, cuenta):
    """d) Todas las listas de la hoja (corrientes y x14) como validaciones corrientes, solo en celdas de ingreso."""
    de = {}
    for m in DV.finditer(xml):
        tipo = re.search(r'\btype="([^"]*)"', m.group(2))
        sq = re.search(r'\bsqref="([^"]*)"', m.group(2)) or re.search(r'<xm:sqref>(.*?)</xm:sqref>', m.group(3), re.S)
        f = re.search(r'<(?:x14:)?formula1>(.*?)</(?:x14:)?formula1>', m.group(3), re.S)
        if not tipo or tipo.group(1) != 'list' or not f:
            continue
        formula = desescapar(re.sub(r'<[^>]+>', '', f.group(1))).strip()
        if ROTA.search(formula):
            cuenta['listas_rotas'] += 1
            continue
        for ref in celdas(sq.group(1).split()):
            if ref in ingresos:
                de[ref] = formula
    for rango, formula in cambios.items():
        for ref in celdas([rango]):
            assert ref in ingresos, ('lista en una celda que no es de ingreso', rango)
            if formula is None:
                de.pop(ref, None)
            else:
                if de.get(ref) != formula:
                    cuenta['listas_repuestas'] += 1
                de[ref] = formula
    xml = re.sub(r'<dataValidations\b.*?</dataValidations>|<dataValidations\b[^>]*/>', '', xml, flags=re.S)
    xml = re.sub(r'<ext\b[^>]*>\s*<x14:dataValidations\b.*?</x14:dataValidations>\s*</ext>', '', xml, flags=re.S)
    xml = re.sub(r'<extLst>\s*</extLst>', '', xml)
    assert 'x14:dataValidation' not in xml
    if not de:
        return xml
    por_formula = {}
    for ref, f in de.items():
        por_formula.setdefault(f, []).append(ref)
    bloque = ''.join('<dataValidation type="list" allowBlank="1" showInputMessage="1" showErrorMessage="1" '
                     f'sqref="{" ".join(rangos(refs))}"><formula1>{escapar(f)}</formula1></dataValidation>'
                     for f, refs in por_formula.items())
    cuenta['listas'] += len(de)
    # Va después de mergeCells/phoneticPr/conditionalFormatting y antes de hyperlinks, printOptions…
    i = xml.index('</sheetData>')
    i += re.search(r'<(?:hyperlinks|printOptions|pageMargins|pageSetup|headerFooter|rowBreaks|colBreaks|customProperties|'
                   r'ignoredErrors|drawing|legacyDrawing|extLst)\b|</worksheet>', xml[i:]).start()
    return xml[:i] + f'<dataValidations count="{len(por_formula)}">{bloque}</dataValidations>' + xml[i:]


def proteger(xml):
    xml = re.sub(r'<sheetProtection\b[^>]*/>', '', xml)
    m = re.search(r'</sheetData>(<sheetCalcPr\b[^>]*/>)?', xml)
    return xml[:m.end()] + PROTECCION + xml[m.end():]


def bloquear_columnas_y_filas(xml, estilos, cuenta):
    """Estilos de columna y de fila desbloqueados (celdas vacías que no existen en el XML): se bloquean."""
    def col(m):
        a = m.group(0)
        s = re.search(r'\bstyle="(\d+)"', a)
        if s and not estilos.bloqueado(int(s.group(1))):
            cuenta['estilos_columna'] += 1
            return a.replace(s.group(0), f'style="{estilos.con_bloqueo(int(s.group(1)), True)}"')
        return a
    i = xml.find('<sheetData')
    cabeza = re.sub(r'<col\b[^>]*/>', col, xml[:i])
    return cabeza + xml[i:]


def limpiar(fuente, destino):
    codigo = ('import runpy, site, sys; sys.path.append(site.getusersitepackages()); '
              'sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")')
    r = subprocess.run([sys.executable, '-I', '-c', codigo, LIMPIAR, fuente, destino, '--reapuntar'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        raise SystemExit(f'limpiar_libro.py falló: {r.stderr}')
    return r.stdout.strip()

def expandir_compartidas(h, tocadas):
    """Si se toca una celda de un grupo de fórmulas compartidas, todo el grupo pasa a fórmulas propias."""
    from openpyxl.formula.translate import Translator
    maestras, miembros = {}, {}
    for n, (_, cs) in h.filas.items():
        for col, (a, dentro) in cs.items():
            m = re.search(r'<f\b([^>]*\bt="shared"[^>]*?)(?:/>|>(.*?)</f>)', dentro or '', re.S)
            if m:
                si = re.search(r'\bsi="(\d+)"', m.group(1)).group(1)
                ref = f'{col_letras(col)}{n}'
                miembros.setdefault(si, []).append((ref, cs[col]))
                if m.group(2):
                    maestras[si] = (ref, desescapar(m.group(2)))
    for si, lista in miembros.items():
        if not any(ref in tocadas for ref, _ in lista):
            continue
        origen, formula = maestras[si]
        for ref, c in lista:
            propia = Translator('=' + formula, origin=origen).translate_formula(ref)[1:]
            c[1] = re.sub(r'<f\b[^>]*\bt="shared"[^>]*?(?:/>|>.*?</f>)', lambda _: f'<f>{escapar(propia)}</f>', c[1], count=1, flags=re.S)


def enlazadas(files, ruta):
    """Celdas enlazadas a las casillas y botones de opción de la hoja (dibujo VML)."""
    rels = files.get(ruta.replace('worksheets/', 'worksheets/_rels/') + '.rels', b'').decode('utf-8')
    out = set()
    for t in re.findall(r'\bTarget="([^"]+\.vml)"', rels):
        vml = files[os.path.normpath(os.path.join(os.path.dirname(ruta), t)).replace('\\', '/')].decode('utf-8', 'replace')
        for m in re.findall(r'<x:FmlaLink>(.*?)</x:FmlaLink>', vml, re.S):
            ref = m.split('!')[-1].replace('$', '').strip()
            if re.fullmatch(r'[A-Z]+\d+', ref):
                out.add(ref)
    return out


def quitar_macros(files):
    """f) vbaProject.bin, su relación, su tipo y las llamadas a macros de los controles; el libro pasa a ser .xlsx."""
    quitados = [n for n in files if re.search(r'vbaProject|vbaData|xl/customUI|customUI/', n)]
    for n in quitados:
        del files[n]
    rels = files['xl/_rels/workbook.xml.rels'].decode('utf-8')
    files['xl/_rels/workbook.xml.rels'] = re.sub(r'<Relationship\b[^>]*vbaProject[^>]*/>', '', rels).encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    ct = re.sub(r'<Override\b[^>]*vbaProject[^>]*/>', '', ct)
    ct = re.sub(r'<Default\b[^>]*Extension="bin"[^>]*vbaProject[^>]*/>', '', ct)
    ct = ct.replace('application/vnd.ms-excel.sheet.macroEnabled.main+xml', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml')
    files['[Content_Types].xml'] = ct.encode('utf-8')
    macros = 0
    for n in list(files):
        if n.startswith('xl/drawings/') and n.endswith('.xml'):
            s = files[n].decode('utf-8')
            macros += len(re.findall(r'\smacro="[^"]+"', s))
            files[n] = re.sub(r'\s+macro="[^"]*"', ' macro=""', s).encode('utf-8')
        elif n.startswith('xl/drawings/') and n.endswith('.vml'):
            s = files[n].decode('utf-8', 'replace')
            macros += len(re.findall(r'<x:FmlaMacro>', s))
            files[n] = re.sub(r'<x:FmlaMacro>.*?</x:FmlaMacro>', '', s, flags=re.S).encode('utf-8')
    return quitados, macros


def recortar_lugares(h, files):
    """i) Provincias, distritos y códigos con un espacio al final («Morropón », «_0201 »): la lista rechazaba el nombre bien
    escrito y el ubigeo no salía."""
    textos = [''.join(re.findall(r'<t\b[^>]*>(.*?)</t>', si.group(1) or '', re.S))
              for si in re.finditer(r'<si>(.*?)</si>|<si/>', files['xl/sharedStrings.xml'].decode('utf-8'), re.S)]
    n = 0
    for _, cs in h.filas.values():
        for col, c in cs.items():
            if col > 8 or not re.search(r'\bt="s"', c[0]):
                continue
            t = textos[int(re.search(r'<v>(\d+)</v>', c[1]).group(1))]
            if t.strip() and t != t.strip():
                c[0], c[1] = sin_tipo(c[0]) + ' t="inlineStr"', f'<is><t>{t.strip()}</t></is>'
                n += 1
    return n


def arreglar_dibujos(files, hojas):
    """h) Imágenes del ejemplo de fábrica y un botón que, al verse las filas de la alternativa 2, se estiraba encima de ellas."""
    def dibujo(hoja):
        rels = files[hojas[hoja].replace('worksheets/', 'worksheets/_rels/') + '.rels'].decode('utf-8')
        return 'xl/drawings/' + re.search(r'drawings/(drawing\d+\.xml)"', rels).group(1)

    def cambiar(hoja, patron, nuevo, veces):
        n = dibujo(hoja)
        s, k = re.subn(patron, nuevo, files[n].decode('utf-8'), flags=re.S)
        assert k == veces, ('dibujo distinto del esperado', hoja, k)
        files[n] = s.encode('utf-8')
        usados = set(re.findall(r'r:(?:embed|link|id)="([^"]+)"', s))
        rel = n.replace('drawings/', 'drawings/_rels/') + '.rels'
        if rel in files:
            files[rel] = re.sub(r'<Relationship\b[^>]*/>', lambda m: m.group(0) if re.search(r'\bId="([^"]+)"', m.group(0)).group(1) in usados else '',
                                files[rel].decode('utf-8')).encode('utf-8')

    # la foto de una camioneta en el croquis de la fuente y tres mapas de peligros de otras zonas
    cambiar(RB, r'<xdr:twoCellAnchor\b(?:(?!</xdr:twoCellAnchor>).)*<xdr:pic>.*?</xdr:twoCellAnchor>', '', 1)
    cambiar('Area de Impacto', r'<a:blipFill\b.*?</a:blipFill>',
            '<a:solidFill><a:schemeClr val="accent2"><a:lumMod val="20000"/><a:lumOff val="80000"/></a:schemeClr></a:solidFill>', 3)
    cambiar(AT, r'(<xdr:from><xdr:col>8</xdr:col><xdr:colOff>\d+</xdr:colOff>)<xdr:row>119</xdr:row><xdr:rowOff>\d+</xdr:rowOff>(</xdr:from>'
                r'<xdr:to><xdr:col>12</xdr:col><xdr:colOff>\d+</xdr:colOff>)<xdr:row>234</xdr:row><xdr:rowOff>\d+</xdr:rowOff>',
            r'\1<xdr:row>233</xdr:row><xdr:rowOff>20000</xdr:rowOff>\2<xdr:row>235</xdr:row><xdr:rowOff>0</xdr:rowOff>', 1)
    # las imágenes que ya nadie usa salen del libro
    usadas = {m for n, d in files.items() if n.endswith('.rels') for m in re.findall(r'media/([^"]+)"', d.decode('utf-8'))}
    sobran = [n for n in files if n.startswith('xl/media/') and n.split('/')[-1] not in usadas]
    for n in sobran:
        del files[n]
    return sobran


def preparar(fuente, salida):
    tmp = tempfile.NamedTemporaryFile(suffix='.xlsm', delete=False)
    tmp.close()
    try:
        print('a) limpiar_libro:', limpiar(fuente, tmp.name))
        with zipfile.ZipFile(tmp.name) as z:
            files = {n: z.read(n) for n in z.namelist()}
            fechas = {i.filename: i.date_time for i in z.infolist()}
    finally:
        os.unlink(tmp.name)

    hojas = hojas_del_libro(files)
    estilos = Estilos(files['xl/styles.xml'].decode('utf-8'))
    cuenta = {k: 0 for k in ('vaciadas', 'ingresos', 'bloqueadas', 'formulas', 'cache', 'errores_cache', 'listas', 'listas_rotas',
                             'listas_repuestas', 'auxiliares', 'estilos_columna', 'formatos', 'mostradas', 'casillas', 'textos', 'total')}
    for nombre in [x for d in (INGRESOS, NO_SE_LLENAN, FORMULAS, LISTAS, FORMATOS, AUXILIARES, VACIAR, TEXTOS, MOSTRAR, CONTADORES, ESTILO_DE, UNIR) for x in d]:
        assert nombre in hojas, ('no está la hoja', nombre)

    for nombre, ruta in hojas.items():
        xml = files[ruta].decode('utf-8')
        h = Hoja(xml)
        protegida = bool(re.search(r'<sheetProtection\b[^>]*\bsheet="(?:1|true)"', xml))
        formulas, textos = FORMULAS.get(nombre, {}), TEXTOS.get(nombre, {})
        contadores, encabezados = CONTADORES.get(nombre, {}), ENCABEZADOS.get(nombre, {})
        vaciar = set(celdas(VACIAR.get(nombre, [])))
        enlaces = enlazadas(files, ruta)
        expandir_compartidas(h, set(formulas) | set(textos) | vaciar)
        if nombre == BD:
            print('i) nombres de lugares sin el espacio final:', recortar_lugares(h, files))

        # c) filas que se muestran
        for a, b in MOSTRAR.get(nombre, []):
            for n in range(a, b + 1):
                if n in h.filas and re.search(r'\bhidden="(?:1|true)"', h.filas[n][0]):
                    at = re.sub(r'\s+hidden="[^"]*"', '', h.filas[n][0])
                    if re.search(r'\bht="0(?:\.0*)?"', at):
                        at = re.sub(r'\s+(?:ht|customHeight)="[^"]*"', '', at)
                    h.filas[n][0] = at
                    cuenta['mostradas'] += 1

        # celdas nuevas y su estilo
        modelos = {**ESTILO_DE.get(nombre, {})}
        unir = UNIR.get(nombre, [])
        for ref, m in modelos.items():
            h.celda(ref, crear=True)[0] = f' r="{ref}" s="{estilo_de(h.celda(m)[0])}"'
        for ref, fx in AUXILIARES.get(nombre, {}).items():
            c = h.celda(ref, crear=True)
            assert c[1] is None, ('la celda auxiliar ya tiene algo', nombre, ref)
            c[1] = f'<f>{escapar(fx)}</f>'
            cuenta['auxiliares'] += 1

        # b) celdas de ingreso: las desbloqueadas de fábrica, sin fórmula, visibles y primeras de su celda combinada
        combinadas = [m.group(1) for m in re.finditer(r'<mergeCell\b[^>]*\bref="([^"]+)"', xml)] + unir
        tapadas = {r for rg in combinadas for r in celdas([rg])[1:]}
        fuera = set(celdas(NO_SE_LLENAN.get(nombre, []))) | set(contadores)
        ocultas = {n for n, (at, _) in h.filas.items() if re.search(r'\bhidden="(?:1|true)"', at)}
        ingresos = set(celdas(INGRESOS.get(nombre, [])))
        assert not ingresos & tapadas, (nombre, 'celda de ingreso tapada', sorted(ingresos & tapadas)[:9])
        if protegida:
            for n, (_, cs) in h.filas.items():
                if n in ocultas:
                    continue
                for col, (a, dentro) in cs.items():
                    ref = f'{col_letras(col)}{n}'
                    if col < XFA and '<f' not in (dentro or '') and ref not in fuera and ref not in tapadas and ref not in enlaces and not estilos.bloqueado(estilo_de(a)):
                        ingresos.add(ref)
        ingresos -= set(formulas) | set(textos)
        for ref in [*ingresos, *formulas, *textos, *enlaces]:
            h.celda(ref, crear=True)
        formatos = {ref: nf for nf, rs in FORMATOS.get(nombre, {}).items() for ref in celdas(rs)}
        INGRESO_FINAL[nombre] = ingresos
        cuenta['total'] += len(ingresos)

        for n, (fattrs, cs) in h.filas.items():
            for col, c in cs.items():
                a, dentro = c
                ref = f'{col_letras(col)}{n}'
                tiene_f = dentro is not None and '<f' in dentro
                assert not (tiene_f and ref in ingresos), (nombre, 'celda de ingreso con fórmula', ref, dentro[:120])
                if ref in formulas:
                    a, dentro = sin_tipo(a), f'<f>{escapar(formulas[ref][0])}</f>'
                    cuenta['formulas'] += 1
                elif ref in textos:
                    v = textos[ref]
                    a, dentro = (sin_tipo(a), f'<v>{v}</v>') if isinstance(v, (int, float)) else (sin_tipo(a) + ' t="inlineStr"', f'<is><t xml:space="preserve">{escapar(v)}</t></is>')
                    cuenta['textos'] += 1
                elif ref in contadores:
                    a, dentro = sin_tipo(a), f'<v>{contadores[ref]}</v>'
                elif ref in enlaces and not tiene_f:
                    a, dentro = sin_tipo(a) + ' t="b"', '<v>0</v>'
                    cuenta['casillas'] += 1
                elif ref in encabezados:
                    a, dentro = sin_tipo(a) + ' t="inlineStr"', f'<is><t xml:space="preserve">{escapar(encabezados[ref])}</t></is>'
                    cuenta['textos'] += 1
                elif (ref in vaciar or ref in ingresos) and dentro is not None:
                    a, dentro = sin_tipo(a), None
                    cuenta['vaciadas'] += 1
                elif tiene_f and col < 16384:
                    # g) sin valor en caché (salvo errores: línea de base de «errores de fábrica»)
                    if re.search(r'\bt="e"', a):
                        cuenta['errores_cache'] += 1
                    elif re.search(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', dentro, re.S):
                        dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
                        a = sin_tipo(a)
                        cuenta['cache'] += 1
                s = estilo_de(a)
                libre = ref in ingresos or ref in enlaces
                if col < XFA or ref in enlaces:
                    if estilos.bloqueado(s) == libre:
                        s = estilos.con_bloqueo(s, not libre)
                        a = con_estilo(a, s)
                        cuenta['ingresos' if libre else 'bloqueadas'] += 1
                if ref in formatos:
                    a = con_estilo(a, estilos.con_formato(s, formatos[ref]))
                    cuenta['formatos'] += 1
                c[0], c[1] = a, dentro
            fm = re.search(r'\bs="(\d+)"', fattrs)  # filas con estilo propio desbloqueado
            if fm and 'customFormat="1"' in fattrs and not estilos.bloqueado(int(fm.group(1))):
                h.filas[n][0] = fattrs.replace(fm.group(0), f's="{estilos.con_bloqueo(int(fm.group(1)), True)}"')

        nuevo = listas(h.xml(), LISTAS.get(nombre, {}), ingresos, cuenta)
        nuevo = bloquear_columnas_y_filas(nuevo, estilos, cuenta)
        nuevo = proteger(nuevo)
        if unir:
            m = re.search(r'<mergeCells\b[^>]*>', nuevo)
            total = len(re.findall(r'<mergeCell\b', nuevo)) + len(unir)
            nuevo = nuevo[:m.start()] + f'<mergeCells count="{total}">' + nuevo[m.end():].replace('</mergeCells>', ''.join(f'<mergeCell ref="{r}"/>' for r in unir) + '</mergeCells>', 1)
        if nombre in COLUMNAS_OCULTAS:
            a, b = COLUMNAS_OCULTAS[nombre]
            cols = re.search(r'<cols>(.*?)</cols>', nuevo, re.S)
            previas = [x for x in re.findall(r'<col\b[^>]*/>', cols.group(1)) if int(re.search(r'\bmin="(\d+)"', x).group(1)) < a]
            previas = [re.sub(r'\bmax="(\d+)"', lambda m: f'max="{min(int(m.group(1)), a - 1)}"', x) for x in previas]
            nuevo = nuevo.replace(cols.group(0), f'<cols>{"".join(previas)}<col min="{a}" max="{b}" width="9" hidden="1" customWidth="1"/></cols>', 1)
        maestras = {re.search(r'\bsi="(\d+)"', t).group(1) for t in re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo) if ' ref="' in t}
        huerfanas = {re.search(r'\bsi="(\d+)"', t).group(1) for t in re.findall(r'<f\b[^>]*t="shared"[^>]*>', nuevo)} - maestras
        assert not huerfanas, (nombre, 'fórmulas compartidas sin maestra', huerfanas)
        nuevo = re.sub(r'\s+macro="[^"]*"', '', nuevo)
        nuevo = re.sub(r'\s+tabSelected="[01]"', '', nuevo)
        if nombre == P:
            nuevo = re.sub(r'<sheetView\b', '<sheetView tabSelected="1"', nuevo, count=1)
        files[ruta] = nuevo.encode('utf-8')

    files['xl/styles.xml'] = estilos.a_xml().encode('utf-8')
    quitados, macros = quitar_macros(files)
    print('h) imágenes del ejemplo quitadas:', arreglar_dibujos(files, hojas))

    wb = files['xl/workbook.xml'].decode('utf-8')
    for n, ref in NOMBRES.items():
        wb, veces = re.subn(r'(<definedName\b[^>]*\bname="%s"[^>]*>)[^<]*(</definedName>)' % re.escape(n), lambda m: m.group(1) + escapar(ref) + m.group(2), wb)
        assert veces, ('no está el nombre', n)
    wb = re.sub(r'\s+activeTab="\d+"|\s+firstSheet="\d+"', '', wb)
    wb = re.sub(r'<workbookView\b', f'<workbookView activeTab="{list(hojas).index(P)}"', wb, count=1)
    wb = re.sub(r'<calcPr\b([^>]*)/>', lambda m: '<calcPr' + re.sub(r'\s+(?:fullCalcOnLoad|calcMode|iterate)="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wb)
    files['xl/workbook.xml'] = wb.encode('utf-8')

    escribir(salida, files, fechas)
    print(f'b) celdas de ingreso {cuenta["total"]} en {sum(1 for v in INGRESO_FINAL.values() if v)} hojas (estaban bloqueadas {cuenta["ingresos"]}); '
          f'bloqueadas {cuenta["bloqueadas"]}; vaciadas {cuenta["vaciadas"]}; casillas sin marcar {cuenta["casillas"]}')
    print(f'c) filas mostradas {cuenta["mostradas"]}')
    print(f'd) fórmulas puestas o corregidas {cuenta["formulas"]}; auxiliares {cuenta["auxiliares"]}; textos {cuenta["textos"]}; formatos {cuenta["formatos"]}')
    print(f'e) celdas con lista {cuenta["listas"]}; validaciones rotas quitadas {cuenta["listas_rotas"]}; listas repuestas {cuenta["listas_repuestas"]}')
    print(f'f) partes de macros {quitados}; llamadas a macros {macros}')
    print(f'g) fórmulas sin valor en caché {cuenta["cache"]} (errores en caché conservados {cuenta["errores_cache"]})')
    print(f'{salida}: {os.path.getsize(salida):,} bytes; {len(files)} partes')


def escribir(salida, files, fechas):
    # Las propiedades del archivo y la carpeta de guardado traen nombres de personas.
    sys.path.insert(0, os.path.dirname(AQUI))
    from quitar_nombres import limpiar_partes
    files.update(limpiar_partes(files, 'MIDAGRI'))
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for n, data in files.items():
            zi = zipfile.ZipInfo(n, date_time=fechas.get(n, (2026, 1, 1, 0, 0, 0)))
            zi.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(zi, data)


def recalcular(salida, url):
    """j) Valores en caché de la ficha en blanco: los calcula Collabora y se copian a las fórmulas de la base."""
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
    errores_por_hoja = {}
    for nombre, ruta in hojas_del_libro(files).items():
        if nombre not in hojas_conv:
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
            dentro = re.sub(r'<v\b[^>]*>.*?</v>|<v\b[^>]*/>', '', dentro, flags=re.S)
            a = sin_tipo(a)
            if ref not in valores:
                return f'<c{a}>{dentro}</c>'
            t, v = valores[ref]
            if t == 'str' and v == '':
                return f'<c{a}>{dentro}</c>'
            puestos += 1
            if t == 'e':
                errores += 1
                errores_por_hoja.setdefault(nombre, []).append(f'{ref}={v}')
            return f'<c{a}{"" if t == "n" else f' t="{t}"'}>{dentro}<v>{v}</v></c>'

        xml = files[ruta].decode('utf-8')
        nuevo = CELDA.sub(con_cache, xml)
        if nuevo != xml:
            files[ruta] = nuevo.encode('utf-8')
    escribir(salida, files, fechas)
    print(f'j) valores en caché de la ficha en blanco (Collabora): {puestos} fórmulas, {errores} con error de fábrica')
    for nombre, lista in errores_por_hoja.items():
        print(f'   {nombre}: {len(lista)} → {", ".join(lista[:12])}{" …" if len(lista) > 12 else ""}')
    print(f'{salida}: {os.path.getsize(salida):,} bytes')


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
        recalcular(salida, collabora)
