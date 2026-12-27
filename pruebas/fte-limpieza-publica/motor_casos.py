"""Motor de los casos de prueba de la ficha de limpieza pública (plantilla conocimiento/plantillas/fte-limpieza-publica).

Cada caso es un módulo con datos ficticios (caso_*.py): lo propio del proyecto se escribe ahí y los precios, metrados y gastos
menudos los pone el motor con una semilla fija. Se calcula la ficha con Collabora para conocer las cantidades y los totales que
salen solos (los comprueba aparte probar_formulas.py) y con todo eso se escriben los documentos que se suben a la herramienta y
lo que el llenado debe proponer (esperado.json; formato en pruebas/llenado/evaluar.mjs). Cada sección escribe su parte y anota
las celdas que escribe. Los formatos de documento son los del motor de saneamiento rural.

Uso:  python pruebas/fte-limpieza-publica/generar_casos.py [caso …]   (openpyxl, python-docx, python-pptx, reportlab, Pillow)
"""
import datetime
import json
import random
import re
import unicodedata
import warnings
from pathlib import Path

import openpyxl

from calculo import PLANTILLA, calcular, modulo, pb as B

warnings.filterwarnings("ignore")
rural = modulo("motor_rural", Path(__file__).resolve().parents[1] / "fte-saneamiento-rural" / "motor_casos.py")
AVISO = rural.AVISO = "CASO DE PRUEBA – DATOS FICTICIOS PARA VALIDAR EL LLENADO DE LA FICHA DE LIMPIEZA PÚBLICA (no es un documento oficial)"
Bloques, F, cont, inicio, num = rural.Bloques, datetime.date, rural.cont, rural.inicio, rural.num
_A = json.loads((PLANTILLA / "anexos.json").read_text(encoding="utf-8"))
HOJA = {"": B.FI, **{h["codigo"]: h["hoja"] for h in _A["hojas"]}}
HOJAS = {"(principal)": B.FI, **{h["codigo"]: h["hoja"] for h in _A["hojas"]}}
CAMPOS = {c["id"]: c for h in _A["hojas"] for c in h["campos"]} | {c["id"]: c for c in json.loads((PLANTILLA / "campos.json").read_text(encoding="utf-8"))}
sin_tildes = lambda t: unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()  # noqa: E731
UBIGEO = {sin_tildes(" | ".join(f.split(" | ")[1:])): f.split(" | ")[0] for f in _A["catalogos"]["ubigeo"]}
_V = openpyxl.load_workbook(PLANTILLA / "base.xlsx", data_only=True)
MESES = "enero febrero marzo abril mayo junio julio agosto setiembre octubre noviembre diciembre".split()
FIN, FIS = "V X Z AB AD AF AH AJ AL AN AP AR".split(), "Y AA AC AE AG AI AK AM AO AQ AS AU".split()
ANIOS = "Q T W Z AC AF AI AL AO AR".split()

# acción de 2.6 → sus filas de 3.4; medio de primer nivel → sus acciones; medio fundamental → sus acciones
ACC = {251: [372], 252: [373], 253: [374], 254: [375], 255: [376], 256: [377], 257: [378, 379], 258: [380], 259: [381], 260: [382], **{261 + k: [383 + k] for k in range(10)}, **{271 + k: [393 + k] for k in range(6)},
       277: [399, 400], 278: [401, 402], 279: [403], 280: [404, 405], 281: [406], 282: [407, 408], 283: [409], 284: [410], 285: [411], 286: [412], 287: [413, 414], 288: [415], 289: [416], 290: [417, 418], 291: [419]}
DIRECTA = {(172, 231): range(251, 252), (173, 232): range(252, 255), (174, 233): range(255, 261), (177, 236): range(261, 271), (181, 240): range(271, 277), (183, 242): range(277, 287), (185, 244): range(287, 292)}
INDIRECTA = {172: [251], 173: [252, 253, 254], 174: [255, 256], 175: [257, 258], 176: [259, 260], 177: [261], 178: [262, 263, 264, 265], 179: [266], 180: [267, 268, 269, 270], 181: [271], 182: range(272, 277), 183: range(277, 282), 184: range(282, 287),
             185: [287, 288], 186: [289, 290, 291]}
F351 = dict(zip(range(372, 420), [431, 433, 434, 435, *range(437, 444), *range(445, 455), *range(456, 462), *range(463, 477), *range(478, 485)]))
F353 = dict(zip(range(372, 420), [544, 546, 547, 548, *range(550, 557), *range(558, 568), *range(569, 575), *range(576, 590), *range(591, 598)]))

PRECIOS = [("^Grasa", 19), ("^Filtro (de|sec|hid)", 88), ("^Lavados? de (Coches|Lockers)|^Pintado", 25), ("^Lavado", 90), ("^P[óo]liza", 4200), ("^SOAT", 380), ("^Aceite", 240), ("^Petr[óo]leo|^Combustible", 16.4), ("^Sistema hidr", 1350), ("^Revisi", 780), ("^Repuestos", 2400), ("^Calibraci", 320), ("^Mantenimiento de papeleras", 12), ("^Choferes", 1950),
    ("Papeleras", 385), ("Contenedores superf", 2150), ("Contenedores soterr", 38500), ("Coches de barrido", 420), ("lockers?$", 780), ("barredora mec", 465000), ("Conos", 32), ("Escobas de paja|Escoba de paja", 16), ("Escobill", 21), ("Escobas met", 14), ("Escobas", 15),
    ("Recogedor|Recojedor", 24), ("Bolsas de (120|Poli)", 310), ("Punz", 11), ("Camisaco", 58), ("Pantal", 52), ("Polo", 22), ("Gorro", 14), ("Poncho", 38), ("Guantes? nylon", 9), ("Guantes", 26), ("Mascarillas? de Drill", 6), ("Masca?rillas?.*filtro", 74), ("Filtros para masc", 19),
    ("Zapatillas", 65), ("Mochila", 45), ("Botas", 48), ("Bot[ií]n", 118), (r"Compactador 4", 268000), (r"Compactador 6", 312000), (r"Compactador 8", 356000), (r"Compactador 10", 398000), (r"Compactador 12", 436000), (r"Compactador 15", 489000), ("Baranda 4", 118000), ("Baranda 8", 162000),
    ("^cami[oó]n$|Camión Baranda", 135000), ("Trim[oó]vil", 14800), ("Triciclo", 1650), ("vehículo 1", 14800), ("vehículo 2", 1650), ("Manta", 85), ("Pala", 34), ("Zapas", 29), ("Rastrillo", 31), ("Botiqu", 65), ("Extintor", 125), ("Faja transp", 48500), ("Fajas?", 42), ("Lentes", 13),
    ("Balanza elec", 1980), ("Balanza", 96000), ("Medidor", 460), ("Termómetro", 235), ("Minicargador", 168000), ("Volteadora", 298000), ("Trinche", 36), ("Carretilla", 185), ("Lampas", 33), ("Zarandas", 76), ("Costalillos", 2), ("Casco", 24), ("Chalecos", 28), ("Mesa de seg", 3850),
    ("Monta ?carga manual", 2450), ("Prensa", 28500), ("Criba", 142000), ("Monta carga", 92000), ("Kit de herr|Kit Herr", 148), ("Zacas|Sacas", 34), ("Bomba", 6800), ("Generador", 11900), ("compactador o tractor", 890000), ("Volquete", 415000), ("Picos", 38), ("Rodillo", 640),
    ("Escritorio", 520), ("Archivador", 410), ("Pizarra", 180), ("Mesa para", 390), ("Sillas", 65), ("Cocina", 460), ("organización o modelo", 28000), ("instrumentos de gesti", 24000), ("planes de ruta", 18500), ("manuales de oper", 21000), ("talleres de capac", 26500), ("sistema contable", 32000),
    ("equipo de cómputo", 6900), ("software", 8800), ("camioneta", 128000), ("normas y sanciones", 9800), ("Indicadores", 11200), ("carteles", 7600), ("KIT educ", 145), ("promotores", 12400), ("proyectos escolares", 9900), ("feria", 13800), ("^Otros", 5200),
    # operación y mantenimiento
    ("Mantenimiento de papeleras", 12), ("Mantenimiento de contenedor sot", 850), ("Mantenimiento de contenedor sup", 95), ("Barrenderos", 1180), ("Choferes", 1950), ("Ayudantes", 1250), ("Operario", 1220), ("Maquinista", 2100), ("Supervisor", 3200), ("Asistente", 1900),
    ("[ÚU]tiles", 18), ("Alimentaci", 160), ("Repuestos", 2400), ("Pintado|Lavados? de (Coches|Lockers)", 25), ("SOAT", 380), ("P[óo]liza", 4200), ("Petr[óo]leo|Combustible", 16.4), ("Lavado", 90), ("Grasa", 19), ("Filtro", 88), ("Llantas", 1450), ("Bater", 690), ("Aceite", 240),
    ("Sistema hidr", 1350), ("Revisi[óo]n", 780), ("Calibraci", 320), ("Servicio de agua", 260), ("Servicio el", 410), ("Costales|Bolsas de rafia", 640), ("An[áa]lisis", 2900), ("control amb", 5200), ("Riego", 3800), ("Programa prev", 4600), ("Dotaci", 2700)]
PARTIDA = [("glb", (1, 1), (900, 9500)), ("m2", (18, 640), (3, 58)), ("m3", (9, 420), (18, 390)), ("kg", (120, 2600), (4, 7)), ("ml|^m$", (12, 380), (6, 95)), ("mes", (3, 8), (600, 1800)), ("ha", (.4, 2.6), (900, 2600)), ("", (1, 24), (25, 640))]
OTRO = {604: 406, 610: 412, 617: 415, 621: 419}  # «Otros» del planteamiento → su nombre en 3.4


class Esperado(rural.Esperado):
    def salida(self, caso):
        return {**super().salida(caso), "plantilla": "fte-limpieza-publica", "hojas": HOJAS}


def hoja_ref(cid):
    a, _, b = cid.rpartition("!")
    return HOJA[a], b


def a_celdas(X):
    """Las respuestas esperadas (fechas y porcentajes escritos) como las guarda el Excel."""
    d = {}
    for cid, v in X.items():
        h, ref = hoja_ref(cid)
        r = CAMPOS[cid].get("validacion") or {}
        if isinstance(v, F):
            v = (v - F(1899, 12, 30)).days
        elif isinstance(v, str) and r.get("porcentaje"):
            v = float(v.rstrip(" %")) / 100
        elif isinstance(v, str) and r.get("tipo") == "lista":
            ops = [o for o in r["valores"] if o.split() == v.split()]
            assert len(ops) == 1, (cid, v, r["valores"])
            v = float(ops[0]) if re.fullmatch(r"[\d.]+", ops[0]) else ops[0]
        d.setdefault(h, {})[ref] = v
    return d


def nombre(cid):
    """El renglón de la celda, sin el grupo que le antepone la ficha."""
    return CAMPOS[cid]["etiqueta"]


def corto(cid):
    return re.sub(r"^[^:]{3,75}: ", "", nombre(cid), count=1) if ": " in nombre(cid) else nombre(cid)


class Caso:
    """Los datos del caso (X: celda → valor) y la ficha calculada con ellos (L)."""

    def __init__(self, m):
        self.m, self.az, self.X = m, random.Random(m.SEMILLA), {}
        for cod, d in m.DATOS.items():
            for ref, v in d.items():
                self.X[f"{cod}!{ref}" if cod else ref] = v
        self.marcas()
        for i, v in self.X.items():
            assert not (CAMPOS[i].get("validacion") or {}).get("porcentaje") or isinstance(v, str), (i, v, "porcentaje sin signo")
        self.obras()
        self.calcula()
        self.equipos()
        self.operacion()
        self.sin_proyecto()
        self.reposicion()
        self.calcula()
        self.cronogramas()
        self.calcula()

    def calcula(self):
        self.L = calcular(a_celdas(self.X))
        return self.L

    def n(self, h, ref):
        v = self.L[h].get(ref)
        return v if isinstance(v, (int, float)) else 0

    def cel(self, cod, seccion=None, col=None):
        return [c for c in CAMPOS.values() if hoja_ref(c["id"])[0] == HOJA[cod] and (not seccion or c["seccion"] == seccion) and (not col or re.fullmatch(col + r"\d+", c["celda"]))]

    def precio(self, texto):
        for p, v in PRECIOS:
            if re.search(p, texto, re.I):
                x = v * self.m.PRECIO * self.az.uniform(.94, 1.07)
                return round(x, -3) if x > 90000 else round(x, -2) if x > 9000 else round(x, -1) if x > 900 else round(x) if x > 60 else round(x, 1)
        raise AssertionError(f"sin precio: {texto}")

    # --- marcas de 2.2, 2.5 y 2.6 a partir de las acciones del proyecto
    def marcas(self):
        A = self.m.ACCIONES
        for (c, m), r in DIRECTA.items():
            if any(a in r for a in A):
                self.X[f"B{c}"] = self.X[f"B{m}"] = "X"
        for k, (f, r) in enumerate(INDIRECTA.items()):
            if any(a in r for a in A):
                self.X[f"U{f}"] = self.X[f"U{231 + k}"] = "X"
        for a in A:
            self.X[f"AB{a}"] = "X"
        for r, v in self.m.DETALLES.items():
            ops = CAMPOS[f"AK{r}"]["validacion"]["valores"] if CAMPOS[f"AK{r}"].get("validacion") else [v]
            ops = [o for o in ops if all(sin_tildes(p) in sin_tildes(o) for p in ([v] if isinstance(v, str) else v))]
            ops = [o for o in ops if o.strip().endswith(v)] or ops
            assert len(ops) == 1, (r, v, ops)
            self.X[f"AK{r}"] = " ".join(ops[0].split())
        for a in A:  # las de una sola opción, salvo la que el caso no hace
            for r in ACC[a]:
                ops = (CAMPOS[f"AK{r}"].get("validacion") or {}).get("valores") or []
                if len(ops) == 1 and r not in self.m.OMITE:
                    self.X[f"AK{r}"] = " ".join(ops[0].split())
        for f, v in self.m.EXP.items():  # expediente y afines: cantidad, participación, meses y costo
            for k, x in zip("CDEF", v):
                if f"EX!{k}{f}" in CAMPOS and x is not None:
                    self.X[f"EX!{k}{f}"] = x

    def obras(self):
        for sec, parte in self.m.OBRAS.items():
            cod = sec.split(".")[0]
            cs = self.cel(cod, sec, "[DL]")
            for c in cs:
                if c["columna"] != "metrado" or "mitigación" in c["etiqueta"] or self.az.random() > parte:
                    continue
                u = re.search(r"\[(.*?)\]", c["etiqueta"])[1].lower()
                a, p = next((a, p) for r, a, p in PARTIDA if re.search(r, u))
                met = self.az.uniform(*a)
                pre = CAMPOS[f"{cod}!{'E' if c['celda'][0] == 'D' else 'M'}{c['fila']}"]["id"]
                self.X[c["id"]] = int(met) if a[0] >= 1 and "m" not in u else round(met, 2)
                self.X[pre] = round(self.az.uniform(*p) * self.m.PRECIO, 2)
        if any(f"PRS!D{f}" in self.X for f in (178, 179, 180)):
            self.X["PRS!B178"] = "SUMINISTRO Y COLOCACION DE GEOMEMBRANAS"

    def equipos(self):
        for c in self.cel("CE"):
            if self.n(B.CE, f"G{c['fila']}") > 0:
                self.X[c["id"]] = self.precio(corto(c["id"]) if c["fila"] not in (326, 327, 328, 329, 330) else nombre(c["id"]))

    def operacion(self):
        """Los gastos que la ficha ya cuenta (tienen cantidad) y los que el caso agrega (OM: celda → cantidad por año)."""
        for ref, v in self.m.OM.items():
            v = v if isinstance(v, tuple) else (v,) * 4
            for c, x in zip("DEFG", v):
                if f"OM!{c}{ref}" in CAMPOS:
                    self.X[f"OM!{c}{ref}"] = x
        self.calcula()
        for c in self.cel("OM", col="H"):
            if any(self.n(B.OM, f"{k}{c['fila']}") > 0 for k in "DEFG"):
                x = self.precio(corto(c["id"]))
                self.X[c["id"]] = round(x) * 12 if c["columna"].startswith("costo ANUAL") else x

    def sin_proyecto(self):
        for ref, v in self.m.SIN.items():
            self.X[f"DAT!W{ref}"] = v

    def reposicion(self):
        if not self.m.REPONE:
            return
        for c in self.cel("RE", col="[GE]"):
            f = c["fila"]
            if f"RE!{c['celda']}" in self.X or f == 96 or not any(self.n(B.RE, f"{k}{f}") > 0 for k in "DEF"[: 3 if c["celda"][0] == "G" else 1]):
                continue
            t = str(self.L[B.RE].get(f"B{f}") or corto(c["id"]))
            self.X[c["id"]] = self.precio(re.sub("^(Adquisici[oó]n de )", "", t) if "camioneta" not in t and "cómputo" not in t else t)

    # --- 3.5
    def activas(self):
        return [r for r in range(372, 420) if self.n(B.FI, f"AG{F351[r]}") > 0]

    def cronogramas(self):
        m, P = self.m, self.m.PERIODOS
        self.X.update({"Q489": m.INICIO.month, "W489": m.INICIO.year, "F491": m.PERIODO, "P491": P})
        suma = lambda d, k: F(d.year + (d.month - 1 + k) // 12, (d.month - 1 + k) % 12 + 1, 1)  # noqa: E731
        dia = datetime.timedelta(1)
        self.reparto = {}
        for r in self.activas():
            obra = r in (383, 388, 393)
            ini = m.MESES_ET + (0 if obra else self.az.choice((0, 1, 2)))
            dur = max(1, min(m.MESES - ini, m.MESES - m.MESES_ET - 1 if obra else self.az.choice((2, 3, 4))))
            self.X.update({f"AK{F351[r]}": m.INICIO, f"AO{F351[r]}": suma(m.INICIO, m.MESES_ET) - dia, f"AS{F351[r]}": suma(m.INICIO, ini), f"AW{F351[r]}": suma(m.INICIO, ini + dur) - dia})
            por = {"Meses": 1, "Bimestres": 2, "Trimestres": 3}[m.PERIODO]
            self.reparto[r] = sorted({k // por for k in range(ini, ini + dur)})
        for r, f in F351.items():
            if r in self.reparto and self.n(B.FI, f"AW{F353[r]}"):
                self.parte(self.n(B.FI, f"AW{F353[r]}"), self.reparto[r], FIS, F353[r])
        ult, et = P - 1, sorted({k // {"Meses": 1, "Bimestres": 2, "Trimestres": 3}[m.PERIODO] for k in range(m.MESES_ET)})
        obra = [k for k in range(P) if k > et[-1]]
        for f in range(496, 516):
            tot = round(self.n(B.FI, f"AT{f}"), 2)
            if tot > 0:
                ks = {511: list(range(P)), 512: et, 513: et, 514: obra, 515: [ult]}.get(f) or obra[: 2 if f % 2 else 3]
                self.parte(tot, ks, FIN, f, 2)
        for f, ks in ((598, list(range(P))), (599, et[-1:]), (600, et[-1:]), (601, obra[-1:]), (602, [ult])):
            if self.n(B.FI, f"AT{f - 87}") > 0:
                self.parte(1, ks if f != 598 else [ult], FIS, f)
                self.X[f"AW{f}"] = 1

    def parte(self, tot, ks, cols, f, dec=0):
        """Reparte un total entre los periodos ks; el último lleva lo que falta."""
        if not dec and (tot != int(tot) or tot < len(ks)):
            ks = ks[-1:]
        q = [round(tot / len(ks), -2 if dec and tot > 2000 else dec) if dec else int(tot // len(ks))] * (len(ks) - 1)
        q.append(round(tot - sum(q), 2))
        self.X.update({f"{cols[k]}{f}": x for k, x in zip(ks, q)})


# ================================================================== secciones: (caso, documento, esperado)
def V(c, E, cid, muestra=None):
    """El valor de una celda para el documento; la anota como esperada. Sin dato, devuelve vacío."""
    v = c.X.get(cid)
    if v is None:
        return ""
    if cid not in E.celdas:
        E.pon(None, {cid: v})
        c.usadas.add(cid)
    return muestra(v) if muestra else v


def filas(c, E, ids, *extra):
    return [[corto(i), V(c, E, i), *[x(i) for x in extra]] for i in ids if i in c.X]


def lista(D, titulo, xs):
    D.p(titulo)
    for x in xs:
        D.p(f"• {x}")


def s_nombre(c, D, E):
    n = c.m.LUGAR
    D.h("Nombre del proyecto")
    D.p(f"{V(c, E, 'B17')} del servicio de limpieza pública en la localidad de {n[3]}, distrito {n[2]}, provincia {n[1]}, departamento {n[0]}")
    E.pon(None, dict(zip(("B20", "O20", "AB20", "AO20"), n)))
    c.usadas |= {"B20", "O20", "AB20", "AO20"}
    D.t("Ubicación", ["Dato", "Valor"], [["Coordenada este (UTM WGS84), m", V(c, E, "Q70")], ["Coordenada norte (UTM WGS84), m", V(c, E, "AA70")], ["Altitud (msnm)", V(c, E, "AN70")], ["Región natural", V(c, E, "O71", str.capitalize)]])
    E.pon(None, {"O69": UBIGEO[sin_tildes(f"{n[2]} | {n[1]} | {n[0]}")]})


def s_responsables(c, D, E):
    D.h("Responsabilidad institucional")
    D.t("Unidad Formuladora", ["Concepto", "Dato"], [[a, V(c, E, i)] for a, i in (("Sector o nivel de gobierno", "S40"), ("Pliego", "S41"), ("Nombre de la Unidad Formuladora", "S42"), ("Responsable de la Unidad Formuladora", "S43"), ("Responsable de la formulación", "S44")) if i in c.X])
    D.t("Unidad Ejecutora de Inversiones", ["Concepto", "Dato"], [[a, V(c, E, i)] for a, i in (("Sector o nivel de gobierno", "S56"), ("Pliego", "S57"), ("Nombre de la UEI", "S58"), ("Responsable de la UEI", "S59"))])
    if "S47" in c.X:
        D.p(f"La ficha técnica la elaboró {V(c, E, 'S47')}, por un costo de S/ {V(c, E, 'S48', num)}.")
    else:
        E.vacias += ["S47", "S48"]
    if "V51" in c.X:
        D.p(f"La formulación se delegó con el convenio N° {V(c, E, "V51")}, vigente desde el {V(c, E, 'AN51')} de {MESES[c.X['AP51'] - 1]} de {V(c, E, 'AR51')} hasta el {V(c, E, 'AN53')} de {MESES[c.X['AP53'] - 1]} de {V(c, E, 'AR53')}.")
        V(c, E, "AP51"), V(c, E, "AP53")
    else:
        E.vacias += ["V51", "AN51", "AR51"]
    if "AC29" in c.X:
        D.p("El proyecto no forma parte de un programa de inversión ni de un conglomerado." if c.X["AC29"] == "NO" and c.X["AC34"] == "NO" else f"El proyecto forma parte del conglomerado autorizado con código {V(c, E, 'AC36')}; no pertenece a un programa de inversión.")
        V(c, E, "AC29"), V(c, E, "AC34")
    if "AU6" in c.X:
        D.p(f"Fecha de registro de la ficha: {V(c, E, 'AU6', num)}.")


def s_situacion(c, D, E):
    D.h("Situación actual del servicio")
    for t in c.m.SITUACION:
        D.p(t)
    D.t("Indicadores del servicio actual", ["Indicador", "Valor"], [[a, V(c, E, i)] for a, i in (("Residuos acumulados en puntos críticos (t/día)", "AE115"), ("Residuos que se disponen en el botadero o relleno (t/día)", "AE128"), ("Servidores administrativos del área", "AE130"),
        ("Operarios de limpieza pública", "AE131"), ("Presupuesto municipal asignado al servicio (S/ al año)", "AE132"), ("Costo anual del servicio (S/)", "AE133"), ("Actividades de educación ambiental realizadas al año", "AE135"), ("Morosidad en el pago de arbitrios", "AE136")) if i in c.X])
    if "P124" in c.X:
        D.t("Áreas degradadas por residuos", ["Sitio", "Este (m)", "Norte (m)", "Área (ha)" if c.m.HECTAREAS else "Área (m2)"], [[f"Sitio {f - 123}", V(c, E, f"P{f}"), V(c, E, f"W{f}"), V(c, E, f"AE{f}", (lambda v: v / 10000) if c.m.HECTAREAS else None)] for f in (124, 125, 126) if f"P{f}" in c.X])


def s_poblacion(c, D, E):
    D.h("Población y generación de residuos")
    n = c.m.LUGAR
    dat = [(f"Población del distrito de {c.m.LUGAR[2]}, censo {c.X['DAT!N7']} (habitantes)", "Q14"), (f"Población urbana de {n[3]} que atenderá el proyecto, censo {c.X['DAT!N7']} (habitantes)", "Q15"), ("Viviendas urbanas", "Q16"), ("Tasa de crecimiento poblacional anual", "Q18"),
        ("Ingreso familiar promedio (S/ al mes)", "AQ14"), ("Tarifa promedio mensual de limpieza pública (S/)", "AQ16"), ("Tarifa promedio mensual de agua (S/)", "AQ17"), ("Tarifa promedio mensual de desagüe (S/)", "AQ18"), ("Tarifa promedio mensual de energía (S/)", "AQ19")]
    D.t("Datos de población", ["Dato", "Valor"], [[a, V(c, E, "DAT!" + i)] for a, i in dat if "DAT!" + i in c.X])
    D.p(f"La población base es la del censo de {V(c, E, 'DAT!N7')}. La ficha se formula en {V(c, E, 'DAT!N8')} y la inversión se ejecuta en {V(c, E, 'DAT!N9')}. La población beneficiaria proyectada al año de inversión es de {num(round(c.n(B.PO, 'E9')))} habitantes.")
    k = 1000 if c.m.KG_DIA else 1
    D.t(f"Estudio de caracterización de residuos sólidos {V(c, E, 'DAT!Q23')}", ["Parámetro", "Valor"], [["Generación per cápita domiciliaria (kg/hab/día)", V(c, E, "DAT!Q24")], ["Densidad suelta (kg/m3)", V(c, E, "DAT!Q26")]]
        + [[f"Generación de {a} ({'kg' if c.m.KG_DIA else 't'}/día)", V(c, E, f"DAT!Q{f}", lambda v: v * k)] for a, f in (("comercios", 27), ("restaurantes", 28), ("hoteles", 29), ("instituciones públicas y privadas", 30), ("colegios", 31), ("mercados", 32)) if f"DAT!Q{f}" in c.X])
    D.t("Barrido y almacenamiento público, diagnóstico", ["Dato", "Valor"], [[a, V(c, E, "DAT!" + i)] for a, i in (("Residuos que salen del barrido (t/día)", "AQ24"), ("Papeleras de 50 litros que se requieren en vías y espacios públicos", "AQ30"), ("Almacenamiento efectivo en papeleras", "AQ31"),
        ("Almacenamiento efectivo en contenedores", "AQ32")) if "DAT!" + i in c.X])


def s_existente(c, D, E):
    D.h("Recursos con que cuenta hoy la municipalidad")
    xs = [i for i in c.X if re.match(r"DAT!([HL](4[0-9]|5[0-9]|6[0-6])|A[FJ](4[0-3]|5[6-9]))$", i)]
    if xs:
        g = {}
        for i in xs:
            g.setdefault(nombre(i), {})[CAMPOS[i]["columna"][:3]] = i
        D.t("Almacenamiento público existente", ["Recipiente", "Capacidad (m3)", "Cantidad"], [[re.sub(r", tipo \d", "", k), V(c, E, v["cap"]), V(c, E, v["can"])] for k, v in g.items()])
    D.t("Personal y equipo de barrido", ["Recurso", "Cantidad"], [[re.sub(" con que cuenta la municipalidad", "", nombre(i)), V(c, E, i)] for i in ("DAT!N71", "DAT!N72", "DAT!N73") if i in c.X])
    km = 1000 if c.m.KM else 1
    for t, r in (("Vías y espacios con pavimento que REQUIEREN barrido", ("J", "N", range(78, 92))), ("Vías y espacios con pavimento que HOY SE BARREN", ("AJ", "AN", range(78, 92))), ("Vías y espacios sin pavimento (solo papeleo)", ("J", "N", range(97, 111)))):
        fs = [f for f in r[2] if f"DAT!{r[0]}{f}" in c.X]
        if fs:
            D.t(t, ["Tipo", "Longitud (km)" if c.m.KM else "Longitud (m)", "Aceras o lados"], [[corto(f"DAT!{r[0]}{f}"), V(c, E, f"DAT!{r[0]}{f}", lambda v: v / km), V(c, E, f"DAT!{r[1]}{f}")] for f in fs])
    fs = [f for f in range(118, 128) if f"DAT!G{f}" in c.X]
    if fs:
        D.t("Vehículos de recolección actuales", ["Vehículo", "Antigüedad (años)", "Capacidad (m3)", "N° de vehículos", "Viajes por turno", "Turnos por día", "Días por semana"], [[V(c, E, f"DAT!G{f}"), *[V(c, E, f"DAT!{k}{f}") for k in ("B", "K", "AF", "AI", "AL", "AO")]] for f in fs])
        E.vacias += [f"DAT!{k}{fs[-1] + 1}" for k in ("B", "G", "K", "AF")]
    D.t("Residuos por tipo", ["Dato", "t/día"], [[a, V(c, E, "DAT!" + i)] for a, i in (("Orgánicos generados", "Y130"), ("Inorgánicos generados", "AU130"), ("Orgánicos que se aprovechan hoy", "B134"), ("Inorgánicos que se aprovechan hoy", "V134")) if "DAT!" + i in c.X])
    for t, rs, ks in (("Equipos y programas de gestión existentes", range(184, 188), ("R", "V", "AA", "AF", "AL")),):
        fs = [f for f in rs if f"DAT!R{f}" in c.X]
        if fs:
            D.t(t, ["Descripción", "Cantidad", "Antigüedad (años)", "Operativo", "Estado", "Observación"], [[corto(f"DAT!R{f}"), *[V(c, E, f"DAT!{k}{f}") for k in ks]] for f in fs])


def _grupos(c, E, ids, cab):
    """Renglones con sus títulos de grupo intercalados: (grupo, [celdas de la fila])."""
    out, g0 = [], None
    for g, fila in ids:
        if g != g0:
            out.append([g.upper(), *[""] * (cab - 1)])
            g0 = g
        out.append(fila)
    return out


def s_sin_proyecto(c, D, E):
    ids = [i for i in c.X if i.startswith("DAT!W")]
    ids.sort(key=lambda i: CAMPOS[i]["fila"])
    xs = []
    for i in ids:
        g, r = nombre(i)[14:].split(": ", 1)
        a, cod = re.match(r"(.*) \(([\d.]+)\)$", r).groups()
        xs.append((g, [cod, a, V(c, E, i)]))
    D.h("Costos actuales de operación y mantenimiento (sin proyecto)")
    D.t("Costo anual del servicio actual, en soles", ["Código", "Rubro", "Costo anual (S/)"], _grupos(c, E, xs, 3) + [["", "TOTAL ANUAL SIN PROYECTO", c.n(B.FI, "Q643")]])
    E.controles["om-sin"] = round(c.n(B.FI, "Q643"), 2)


def s_problema(c, D, E):
    D.h("Problema, objetivo y acciones")
    D.p("Problema central: la población accede a un inadecuado servicio de limpieza pública.")
    marc = lambda ids: [corto(i) for i in ids if V(c, E, i)]  # noqa: E731
    lista(D, "Causas directas identificadas:", marc([f"B{a}" for a, _ in DIRECTA]))
    lista(D, "Causas indirectas:", marc([f"U{f}" for f in INDIRECTA]))
    lista(D, "Efectos directos:", marc([f"B{f}" for f in range(190, 194)]))
    lista(D, "Efectos indirectos:", marc(["U190", "U191"]))
    lista(D, "Medios de primer nivel:", marc([f"B{b}" for _, b in DIRECTA]))
    lista(D, "Medios fundamentales:", marc([f"U{231 + k}" for k in range(15)]))
    lista(D, "Acciones del proyecto:", marc([f"AB{a}" for a in range(251, 292)]))
    E.vacias += [i for i in (*[f"B{a}" for p in DIRECTA for a in p], *[f"U{f}" for f in INDIRECTA], *[f"AB{a}" for a in range(251, 292)], *[f"B{f}" for f in range(190, 194)]) if i not in c.X]


def s_involucrados(c, D, E):
    D.h("Involucrados")
    n = len(c.m.INVOLUCRADOS)
    for k, x in enumerate(c.m.INVOLUCRADOS):
        E.pon(None, {f"B{202 + k}": x[0], f"G{202 + k}": x[1], f"P{202 + k}": x[2].upper(), f"AA{202 + k}": inicio(x[3], 4), f"AK{202 + k}": inicio(x[4], 4)})
    D.t("Matriz de involucrados", ["Grupo", "Ámbito", "Posición", "Intereses", "Compromisos"], [list(x) for x in c.m.INVOLUCRADOS])
    E.vacias += [f"{k}{f}" for f in range(202 + n, 208) for k in ("B", "G", "P")]


def s_terreno(c, D, E):
    D.h("Terreno, estudios y permisos")
    ids = [f"U{f}" for f in range(297, 302)]
    for i in ids:
        if V(c, E, i):
            D.p(f"Situación legal del terreno: {corto(i).lower()}. {c.m.TERRENO}")
    ids += [f"Y{f}" for f in (*range(305, 310), *range(313, 321))]
    D.t("Estudios y requerimientos del proyecto", ["Requerimiento", "¿Aplica?"], [[corto(i).capitalize(), "Sí" if V(c, E, i) else "No"] for i in ids[5:]])
    E.vacias += [i for i in ids if i not in c.X]


def s_periodo(c, D, E):
    D.h("Horizonte de evaluación")
    D.p(f"La ejecución del proyecto toma {V(c, E, 'H326')} meses y el servicio funciona 10 años.")


def s_planteamiento(c, D, E):
    D.h("Planteamiento técnico por proceso")
    PT = lambda r: f"PT!{r}"  # noqa: E731
    lts = (lambda v: f"{v * 1000:g} litros") if c.m.LITROS else (lambda v: f"{v:g} m3")
    fs = [(PT(f"{a}{f}"), PT(f"{b}{f}")) for a, b, r in (("C", "D", (11, 24, 15, 16, 28, 29)), ("G", "H", (15, 28))) for f in r if PT(f"{a}{f}") in c.X]
    if fs:
        D.t("Recipientes nuevos", ["Recipiente", "Capacidad de cada uno", "Cantidad"], [[re.sub(r", tipo \d", "", nombre(a)), V(c, E, a, lts), V(c, E, b)] for a, b in fs])
    fs = [f for f in (37, 38, 39) if PT(f"D{f}") in c.X or PT(f"C{f}") in c.X]
    if fs:
        D.t("Recipientes por periodo de funcionamiento", ["Recipiente", "Años 1 a 3", "Años 4 a 6", "Años 7 a 9", "Año 10"], [[corto(PT(f"D{f}")), *[V(c, E, PT(f"{k}{f}")) for k in "CDEF"]] for f in fs])
    man = c.X.get("PT!C54") == "X"
    D.p(f"Barrido: se hará barrido {'manual en toda la ciudad' if man else 'mixto, manual y mecanizado'}, con un rendimiento de {V(c, E, 'PT!C50')} km por barrendero al día. Locker elegido: {V(c, E, 'PT!B69' if man else 'PT!B111')}.")
    V(c, E, "PT!C54" if man else "PT!C55")
    E.vacias.append("PT!C55" if man else "PT!C54")
    if not man:
        D.p(f"Se compra {V(c, E, 'PT!C112')} {V(c, E, 'PT!B112', str.lower)} para las avenidas y {V(c, E, 'PT!C111')} locker por grupo de barrenderos.")
    chico = c.X.get("PT!C141") == "X"
    V(c, E, "PT!C141" if chico else "PT!C142")
    E.vacias += ["PT!C142", "PT!C250", "PT!C256"] if chico else ["PT!C141", "PT!C148", "PT!C153"]
    d1, d2 = ("PT!C148", ("PT!C177", "PT!C178", "PT!C179")) if chico else ("PT!C250", ("PT!C272", "PT!C273", "PT!C274"))
    D.p(f"Recolección: la ciudad tiene {'menos' if chico else 'más'} de 10 mil habitantes. Los residuos no aprovechables se recogen {V(c, E, d1)} días por semana.")
    ap = [i for i in d2 if i in c.X]
    if ap:
        D.t("Recolección selectiva (aprovechables)", ["Dato", "Valor"], [[corto(i), V(c, E, i)] for i in ap])
    fs = [f for f in (range(153, 191) if chico else range(256, 285)) if PT(f"J{f}") in c.X]
    lib = {f: V(c, E, PT(f"B{f}")) for f in (184, 188, 189) if PT(f"J{f}") in c.X}
    D.t("Vehículos de recolección nuevos", ["Residuos", "Vehículo", "Capacidad (m3)", "N° de vehículos", "Turnos por día", "Viajes por turno", "Km al día en la ruta", "Km al día hasta el relleno"],
        [["No aprovechables" if "no aprovechables" in nombre(PT(f"J{f}")) else "Aprovechables", lib.get(f) or corto(PT(f"J{f}")), *[V(c, E, PT(f"{k}{f}")) for k in "CJGHLM"]] for f in fs])
    a = "PT!C202" if chico else "PT!C296"
    if a in c.X:
        D.p(f"Cada camión sale con un chofer y {V(c, E, a)} ayudantes.")


def s_valorizacion(c, D, E):
    D.h("Valorización")
    for t, col, ren in (("orgánicos (compostaje)", "C", (344, 345, 346, 353, 358, 366, 367, 368, 369, 377, 378, 379, 387)), ("inorgánicos (reciclaje)", "J", (344, 345, 346, 353, 363, 358, *range(366, 371), *range(377, 381), *range(385, 389), 392, 398))):
        ids = [f"PT!{col}{f}" for f in ren if f"PT!{col}{f}" in c.X]
        if ids:
            D.t(f"Planta de residuos {t}", ["Concepto", "Valor"], [[re.sub(r"generados en fuentes no", "de fuentes no", corto(i)) + (" por operario" if i in ("PT!C387", "PT!J398") else "") if ": " in nombre(i) else nombre(i), V(c, E, i)] for i in ids])
        else:
            E.vacias += [f"PT!{col}353", f"PT!{col}358"]


def s_disposicion(c, D, E):
    D.h("Disposición final")
    tipo = c.X["PT!C424"]
    r = {"MANUAL": range(434, 480), "SEMIMECANIZADO": range(487, 534), "MECANIZADO": range(542, 592)}[tipo]
    D.p(f"Se construye un relleno sanitario {V(c, E, 'PT!C424', str.lower)} para {num(round(c.n(B.PT, 'C420'), 2))} toneladas diarias. {c.m.RELLENO}")
    ids = sorted((i for i in c.X if re.match(r"PT!C\d+$", i) and CAMPOS[i]["fila"] in r), key=lambda i: CAMPOS[i]["fila"])
    D.t(f"Personal, equipos y parámetros del relleno {tipo.lower()}", ["Concepto", "Valor"], [[corto(i), V(c, E, i)] for i in ids])
    ids = sorted((i for i in c.X if re.match(r"PT!F\d+$", i) and CAMPOS[i]["fila"] in r), key=lambda i: CAMPOS[i]["fila"])
    if ids:
        D.t("Mobiliario del relleno", ["Mueble", "Kits"], [[corto(i), V(c, E, i)] for i in ids])
    E.vacias += [i for i in ("PT!C434", "PT!C487", "PT!C542") if i not in c.X]


def s_gestion(c, D, E):
    D.h("Gestión municipal y educación ambiental")
    for t, r in (("Fortalecimiento de la gestión", range(597, 611)), ("Educación y participación de la población", range(615, 622))):
        D.t(t, ["Actividad", "Cantidad", "Costo unitario (S/)", "Costo total (S/)"], [[c.X.get(f"AK{OTRO.get(f)}") or nombre(f"PT!D{f}"), V(c, E, f"PT!D{f}"), V(c, E, f"CE!H{f - 271}"), c.n(B.CE, f"I{f - 271}")] for f in r if f"PT!D{f}" in c.X])
    E.controles.update({"gestion": round(c.n(B.CA, "E17"), 2), "educacion": round(c.n(B.CA, "E18"), 2)})


def s_detalles(c, D, E):
    D.h("Aspectos técnicos de la alternativa")
    D.t("Tamaño y tecnología de cada acción", ["Acción", "Detalle"], [[nombre(f"AK{r}").split(" — ")[0], V(c, E, f"AK{r}")] for r in range(372, 420) if f"AK{r}" in c.X])
    E.vacias += [f"AK{r}" for a, rs in ACC.items() if a not in c.m.ACCIONES for r in rs]


def s_equipos(c, D, E):
    D.h("Presupuesto de equipamiento")
    for sec, t in (("CE.1", "Almacenamiento y barrido"), ("CE.2", "Recolección y transporte"), ("CE.3", "Planta de residuos orgánicos"), ("CE.4", "Planta de residuos inorgánicos"), ("CE.5", "Relleno sanitario")):
        xs = []
        for x in c.cel("CE", sec):
            f = x["fila"]
            if x["id"] in c.X:
                g, a = nombre(x["id"]).split(": ", 1)
                a = str(c.L[B.CE].get(f"B{f}") or a)
                xs.append((g, [a, V(c, E, x["id"], lambda v: ""), c.n(B.CE, f"G{f}"), c.X[x["id"]], c.n(B.CE, f"I{f}")]))
        if xs:
            D.t(t, ["Descripción", "Unidad", "Cantidad", "Costo unitario (S/)", "Costo total (S/)"], [[a, "" if q == "" else "Und.", q, p, s] for a, _, q, p, s in _grupos(c, E, xs, 5)])
    for i, r in (("almacenamiento", "E12"), ("barrido", "E13"), ("recoleccion", "E14")):
        if c.n(B.CA, r):
            D.p(f"Costo directo del componente {dict(almacenamiento='de almacenamiento', barrido='de barrido', recoleccion='de recolección y transporte')[i]}: S/ {num(round(c.n(B.CA, r), 2))}.")
            E.controles[i] = round(c.n(B.CA, r), 2)


def s_obras(c, D, E):
    D.h("Presupuesto de obras")
    for sec in c.m.OBRAS:
        cod = sec.split(".")[0]
        xs = []
        for x in c.cel(cod, sec):
            if x["columna"] != "metrado" or x["id"] not in c.X:
                continue
            m = re.match(r"(\S+) (.*) \[(.*)\] · (.*)$", x["etiqueta"])
            p = f"{cod}!{'E' if x['celda'][0] == 'D' else 'M'}{x['fila']}"
            a, b = V(c, E, x["id"]), V(c, E, p)
            geo = x["id"] == "PRS!D178"
            xs.append((m[4], [m[1], V(c, E, "PRS!B178") if geo else m[2], "m2" if geo else m[3], a, b, round(a * b, 2)]))
        t = next(b["titulo"] for h in _A["hojas"] for b in h["bloques"] if b["id"] == sec)
        D.t(t, ["Partida", "Descripción", "Unidad", "Metrado", "Precio unitario (S/)", "Parcial (S/)"], [["", r[0], "", "", "", ""] if r[1] == "" else r for r in _grupos(c, E, xs, 6)])
        ps = [x for x in c.cel(cod, sec) if x["columna"] == "porcentaje"]
        if ps:
            D.p(f"Sobre el costo directo: {', '.join(corto(x['id']) + ' ' + str(V(c, E, x['id'])) for x in ps)}.")
    if c.n(B.PR, "E268"):
        D.p(f"Costo total de la obra del relleno sanitario, con gastos generales, utilidad e IGV: S/ {num(round(c.n(B.PR, 'E268'), 2))}.")
        E.controles["obra-relleno"] = round(c.n(B.PR, "E268"), 2)
    E.vacias += [{"PVO.1": "PVO!L14", "PVO.2": "PVO!D14"}[s] for s in ("PVO.1", "PVO.2") if s not in c.m.OBRAS and {"PVO.1": "PVO!L14"}.get(s, "PVO!D14") in CAMPOS and any(k.startswith("PVO") for k in c.m.OBRAS)]


def s_estudios(c, D, E):
    D.h("Expediente técnico, gestión, supervisión y liquidación")
    TOT = {"EX.1": ("G20", "gestion-proyecto"), "EX.2": ("G55", "expediente"), "EX.3": ("G66", None), "EX.4": ("G86", "supervision"), "EX.5": ("G100", None)}
    for b in next(h for h in _A["hojas"] if h["codigo"] == "EX")["bloques"]:
        fs = sorted({CAMPOS[i]["fila"] for i in c.X if i.startswith("EX!") and CAMPOS[i]["seccion"] == b["id"]})
        if not fs:
            continue
        pers = [f for f in fs if not 48 <= f <= 53]
        D.t(b["titulo"], ["Concepto", "Cantidad", "Participación", "Tiempo (meses)", "Costo unitario (S/)", "Total (S/)"], [[corto(f"EX!F{f}"), *[V(c, E, f"EX!{k}{f}") if f"EX!{k}{f}" in c.X else "" for k in "CDEF"], c.n(B.EX, f"G{f}")] for f in pers])
        est = [f for f in fs if f not in pers]
        if est:
            D.t("Estudios del expediente técnico", ["Estudio", "Cantidad", "Costo (S/)"], [[corto(f"EX!F{f}"), V(c, E, f"EX!D{f}"), V(c, E, f"EX!F{f}")] for f in est])
        r, i = TOT[b["id"]]
        D.p(f"Costo total de {b['titulo'].lower()}: S/ {num(round(c.n(B.EX, r), 2))}.")
        if i:
            E.controles[i] = round(c.n(B.EX, r), 2)


def s_operacion(c, D, E):
    D.h("Operación y mantenimiento con proyecto")
    for b in next(h for h in _A["hojas"] if h["codigo"] == "OM")["bloques"]:
        xs = []
        for f in sorted({CAMPOS[i]["fila"] for i in c.X if i.startswith("OM!") and CAMPOS[i]["seccion"] == b["id"]}):
            g, a = nombre(f"OM!H{f}").split(": ", 1)
            for k in "DEFG":
                V(c, E, f"OM!{k}{f}")
            u = str(_V[B.OM][f"C{f}"].value or "").strip()
            xs.append((g, [re.sub(r" \(\d+\.º renglón\)", "", a), u, *[c.n(B.OM, f"{k}{f}") for k in "DEFG"], V(c, E, f"OM!H{f}", lambda v: v // 12 if c.m.MENSUAL and "ANUAL" in CAMPOS[f"OM!H{f}"]["columna"] else v)]))
        if xs:
            D.t(b["titulo"], ["Descripción", "Unidad", "Cant. anual años 1-3", "Cant. anual años 4-6", "Cant. anual años 7-9", "Cant. año 10", "Costo unitario (S/)"], _grupos(c, E, xs, 7))
    if c.m.MENSUAL:
        D.p("En las filas de personal, el costo unitario es el sueldo de un mes por persona, con beneficios; se pagan 12 meses al año.")
    D.p(f"Costo total de operación y mantenimiento con proyecto en el año 1: S/ {num(round(c.n(B.FI, 'Q655'), 2))}.")
    E.controles["om-con"] = round(c.n(B.FI, "Q655"), 2)


def s_reposicion(c, D, E):
    D.h("Reposición y reinversión")
    ids = [i for i in c.X if i.startswith("RE!") and CAMPOS[i]["seccion"] != "RE.4"]
    D.t("Costo de reposición de los bienes que cumplen su vida útil", ["Bien", "Costo unitario (S/)"], [[nombre(i), V(c, E, i)] for i in ids if i != "RE!D96"] + ([["Nueva celda o plataforma: área (m2)", V(c, E, "RE!D96")]] if "RE!D96" in c.X else []))
    for f, t in ((130, "Reinversión en obras del relleno (nuevas celdas), por año de funcionamiento"), (133, "Reposición del vehículo de supervisión, por año de funcionamiento")):
        xs = [i for i in c.X if re.fullmatch(rf"RE![C-M]{f}", i)]
        if xs:
            D.t(t, [CAMPOS[i]["columna"].split(" (")[0].capitalize() for i in xs], [[V(c, E, i) for i in xs]])


def s_metas_fechas(c, D, E):
    D.h("Metas y plazos de cada acción")
    fe = lambda v: num(v)  # noqa: E731
    D.t("Plazos", ["Acción", "Expediente: inicio", "Expediente: término", "Ejecución: inicio", "Ejecución: término"], [[nombre(f"AK{F351[r]}").split(" — ")[-1], *[V(c, E, f"{k}{F351[r]}", fe) for k in ("AK", "AO", "AS", "AW")]] for r in c.reparto])
    ids = [f for f in (445, 450, 456) if f"AD{f}" in c.X]
    if ids:
        D.t("Metas de infraestructura", ["Obra", "Espacios físicos", "Área (m2)"], [[nombre(f"AK{f}").split(" — ")[-1], V(c, E, f"X{f}"), V(c, E, f"AD{f}")] for f in ids])


def _periodos(c, P):
    s = {"Meses": "Mes", "Bimestres": "Bimestre", "Trimestres": "Trimestre"}[c.m.PERIODO]
    return [f"{s} {k + 1}" for k in range(P)]


def s_cronogramas(c, D, E):
    P = c.m.PERIODOS
    D.h("Cronogramas de ejecución")
    D.p(f"La ejecución empieza en {MESES[V(c, E, 'Q489') - 1]} de {V(c, E, 'W489')}. El cronograma va por {V(c, E, 'F491', str.lower)}: {V(c, E, 'P491')} en total.")
    D.t("Cronograma financiero, en soles", ["Componente", "Tipo de ítem", *_periodos(c, P), "Total (S/)"], [[*re.match(r"(.*) \(([^()]*)\)$", nombre(f"V{f}")[19:]).groups(), *[V(c, E, f"{FIN[k]}{f}") or 0 for k in range(P)], round(c.n(B.FI, f"AT{f}"), 2)] for f in range(496, 516) if c.n(B.FI, f"AT{f}") > 0]
        + [["COSTO TOTAL DE INVERSIÓN", "", *[c.n(B.FI, f"{FIN[k]}516") for k in range(P)], c.n(B.FI, "AS534")]])
    fs = [f for f in (*F353.values(), *range(598, 603)) if any(f"{k}{f}" in c.X for k in FIS)]
    D.t("Cronograma físico, en metas", ["Acción", *_periodos(c, P), "Meta total"], [[nombre(f"Y{f}")[15:], *[V(c, E, f"{FIS[k]}{f}") or 0 for k in range(P)], V(c, E, f"AW{f}") or c.n(B.FI, f"AW{f}")] for f in fs])
    E.controles["costo-total"] = round(c.n(B.FI, "AS534"), 2)
    E.vacias += [f"{FIN[k]}516" for k in ()] + [f"{FIN[P]}511", f"{FIS[P]}544"]


def s_sostenibilidad(c, D, E):
    D.h("Sostenibilidad")
    D.p(f"El área responsable de la operación y el mantenimiento es la {V(c, E, 'B685')}.")
    D.p({"SI": "La Unidad Ejecutora de Inversiones se hará cargo de la operación y el mantenimiento con su presupuesto institucional.", "NO": "La Unidad Ejecutora de Inversiones no asumirá la operación ni el mantenimiento: los asume la municipalidad distrital con los arbitrios.",
         "PARCIALMENTE": "La Unidad Ejecutora de Inversiones asumirá solo una parte de los costos de operación y mantenimiento; el resto lo cubren los arbitrios."}[V(c, E, "B690")])
    if "S693" in c.X:
        D.t("Acuerdos institucionales", ["Documento", "Entidad u organización", "Compromiso"], [[V(c, E, f"{k}{f}") for k in ("S", "X", "AG")] for f in (693, 694) if f"S{f}" in c.X])
    if "O658" in c.X:
        D.p(f"La operación empieza en {MESES[V(c, E, 'O658') - 1]} de {V(c, E, 'R658')}.")
    cp = [i for i in c.X if re.fullmatch(r"[A-Z]+651", i)]
    if cp:
        D.p("Costo del cierre parcial de las plataformas del relleno que se van llenando, en soles por año:")
        D.t("Cierre parcial de plataformas", [CAMPOS[i]["columna"].split(" (")[0].capitalize() for i in cp], [[V(c, E, i) for i in cp]])


def s_riesgos(c, D, E):
    D.h("Gestión del riesgo de desastres")
    D.t("Peligros en el área del proyecto", ["Peligro", "¿Ocurre?", "Frecuencia", "Intensidad", "Afectación", "Medida de mitigación"], [[corto(f"L{f}").capitalize(), V(c, E, f"L{f}"), *[V(c, E, f"{k}{f}") for k in ("O", "S", "W", "AF")]] for f in range(702, 708) if f"L{f}" in c.X])


def s_ejecucion(c, D, E):
    D.h("Ejecución y financiamiento")
    D.p(f"La obra se ejecuta por {V(c, E, 'R712', lambda v: v[0].lower() + v[1:])}. La fuente de financiamiento son los {V(c, E, 'R714', str.lower)}.")


def s_impactos(c, D, E):
    D.h("Impacto ambiental")
    for t, fs in (("Impactos durante la obra", (720, 721, 722)), ("Impactos durante el funcionamiento", (724, 725))):
        fs = [f for f in fs if f"B{f}" in c.X]
        if fs:
            D.t(t, ["Impacto negativo", "Medida de mitigación", "Costo (S/)"], [[V(c, E, f"B{f}"), V(c, E, f"N{f}"), V(c, E, f"AA{f}")] for f in fs])
        E.vacias += [f"B{f}" for f in ((722,) if t.endswith("obra") else (725,)) if f"B{f}" not in c.X]


def s_metas(c, D, E):
    D.h("Metas del proyecto")
    D.t("Indicadores del marco lógico", ["Indicador", "Meta"], [[corto(i), V(c, E, i)] for i in [f"Z{f}" for f in (744, *range(747, 754))] + [f"Q{f}" for f in (781, 782, 783, 785, 786, 787, 788)] if i in c.X])


def s_conclusiones(c, D, E):
    D.h("Conclusiones y recomendaciones")
    D.p(c.m.CONCLUSION)
    E.pon(None, {"B793": inicio(c.m.CONCLUSION, 6)})


TODAS = [f for k, f in list(globals().items()) if k.startswith("s_")]


# ================================================================== armar un caso
def armar(m, carpeta):
    c, E = Caso(m), Esperado()
    c.usadas = set()
    carpeta.mkdir(exist_ok=True)
    for v in carpeta.iterdir():
        if v.name[:2].isdigit():
            v.unlink()
    faltan = {s.__name__ for s in TODAS}
    for archivo, titulo, secciones in m.DOCUMENTOS:
        D = Bloques(archivo, titulo, "scan" in archivo.lower())
        for s in secciones:
            s(c, D, E) if callable(s) else D.p(s)
            faltan.discard(getattr(s, "__name__", ""))
        D.guarda(carpeta)
    assert faltan == set(getattr(m, "SIN_SECCION", ())), faltan
    sobran = [i for i in c.X if i not in c.usadas]
    if not faltan:
        assert not sobran, sobran[:20]
    # Cantidades y precios que el caso no trae: si se propone alguno, el costo sale de más.
    E.vacias += [i for i, x in CAMPOS.items() if re.match(r"(PVO|PVI|PRS|CE|EX|OM|RE)!|PT!D(59|6)|PT![CJ](3[6-9]|4[3-9]|5)", i) and i not in E.celdas and i not in E.conflictos]
    E.vacias = [v for v in dict.fromkeys(E.vacias) if v in CAMPOS]
    E.conflictos.update(m.CONFLICTOS)
    for k, v in m.CORRIGE.items():  # lo que cambia la fe de erratas
        assert k in E.celdas, k
        E.celdas[k] = v
    E.prohibidos.update(m.PROHIBIDOS)
    (carpeta / "esperado.json").write_text(json.dumps(E.salida(m), ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "LEEME.txt").write_text(f"{AVISO}\n\nCaso: {m.TITULO}\nPlantilla: fte-limpieza-publica. Lo genera generar_casos.py con los datos de {Path(m.__file__).name}.\n\n{m.LEEME.strip()}\n\n"
                                      f"Evaluar:  node pruebas/llenado/evaluar.mjs pruebas/fte-limpieza-publica/{carpeta.name}\n", encoding="utf-8")
    return E
