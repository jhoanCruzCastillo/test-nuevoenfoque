"""Comprueba las fórmulas de ReporteBalance contra una versión en Python de las macros del formato oficial.

Cubre los 3 métodos de ETo de las macros (y el valor directo), los 5 de precipitación efectiva, siembras en todos los
meses, etapas que cruzan el año, cultivos repetidos y Kc mensuales del estudio. Necesita Collabora en :9980.

Uso:  python pruebas/fte-riego/probar_formulas.py
"""
import math
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import calculo as c

M = "BCDEFGHIJKLM"
D = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
MES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
PE = ["Porcentaje Fijo", "Precipitación Confiable", "Fórmulas empíricas", "USDA Soil Conservation Service", "Precipitación no considerada"]


def tablas():
    v = c.leer(c.convertir((c.PLANTILLA / "base.xlsx").read_bytes()))["BaseDatosCultivos"]
    fm = {int(v[f"AO{r}"]): [v[f"{x}{r}"] for x in ("AP", "AQ", "AR", "AS", "AT", "AU", "AV", "AW", "AX", "AY", "AZ", "BA")] for r in range(30, 49)}
    sb = [(v[f"AO{r}"], v[f"AP{r}"]) for r in range(53, 149) if isinstance(v.get(f"AP{r}"), float)]
    cat = {v[f"B{r}"]: [v.get(f"{x}{r}", 0.0) for x in "CDEFHIJ"] for r in range(191, 2, -1) if isinstance(v.get(f"B{r}"), str)}
    return fm, sb, cat


def penman(tmin, tmax, hr, vv, hs, z, lat, m, sb):  # Function ETP, módulo «Functions»
    u, tm = vv * 0.0115741, (tmin + tmax) / 2
    es = lambda t: 0.6108 * math.exp(17.27 * t / (t + 237.3))
    g = 0.000665 * 101.3 * ((293 - 0.0065 * z) / 293) ** 5.26
    pend = 4098 * es(tm) / (tm + 237.3) ** 2
    c1 = 1 + 0.34 * u
    c2, c3, c4 = pend / (pend + g * c1), g / (pend + g * c1), 900 / (tm + 273) * u
    esm = (es(tmin) + es(tmax)) / 2
    ea = esm * hr / 100
    j = int(275 * m / 9 - 30 + 15) - 2 + (2 if m < 3 else 0)
    dr, de, fi = 1 + 0.033 * math.cos(2 * math.pi * j / 365), 0.409 * math.sin(2 * math.pi * j / 365 - 1.39), -lat * math.pi / 180
    ws = math.acos(-math.tan(de) * math.tan(fi))
    ra = 37.586031360582 * dr * (ws * math.sin(fi) * math.sin(de) + math.cos(fi) * math.cos(de) * math.sin(ws))
    rs = (0.25 + 0.5 * hs / (7.63943726841098 * ws)) * ra

    def tk(t):
        (a, x), (b, y) = next((p, q) for p, q in zip(sb, sb[1:]) if p[0] <= t <= q[0])
        return x + (y - x) * (t - a) / (b - a)
    rnl = (tk(tmax) + tk(tmin)) / 2 * (0.34 - 0.14 * math.sqrt(ea)) * (1.35 * rs / ((0.75 + 2 * z / 100000) * ra) - 0.35)
    return 0.408 * (0.77 * rs - rnl) * c2 + (esm - ea) * c3 * c4, rs


def hargreaves(t, hr, z, lat, m, fm):
    return (t * 9 / 5 + 32) * fm[int(lat)][m - 1] * (1 + 0.04 * z / 2000) * (1 if hr <= 64 else 0.166 * math.sqrt(100 - hr))


def pe(metodo, pp, pf, z, a, b, cc, d):
    return [pp * pf, max(0, 0.6 * pp - 10) if pp <= 70 else 0.8 * pp - 24, max(0, a * pp - b if pp <= z else cc * pp - d),
            pp * (125 - 0.2 * pp) / 125 if pp <= 250 else 125 + 0.1 * pp, 0][metodo]


def kc(ms, di, dd, dm, df, ki, km, kf):  # formulario CalendarioCultivo
    tot = di + dd + dm + df
    fin = date(2020, ms, 1) + timedelta(days=int(tot))
    nm = min(11, (fin.year - 2020) * 12 + fin.month - ms)
    out = [None] * 12
    for k in range(nm + 1):
        i = (ms - 1 + k) % 12
        dia = 15 + sum(D[(ms - 1 + n) % 12] for n in range(k))
        out[i] = (ki if dia <= di else ki + (km - ki) * (dia - di) / dd if dia <= di + dd else km if dia <= di + dd + dm
                  else km + (kf - km) * (dia - di - dd - dm) / df if dia <= tot else kf)
    return out


def caso(n, fm, sb, cat):
    rnd = random.Random(n)
    met, mpe = n % 4, n % 5
    lat, z = rnd.uniform(3.5, 17.9), rnd.choice([12, 180, 1450, 3300, 3950])
    pf, em = 0.75, (45, 0.8, 3, 0.9, 7.5)
    R = {"C4": "Río", "D54": ["Tanque Evaporimetro", "Hargreaves", "Penman-Monteith", "ETo del estudio (mm/día)"][met], "D77": PE[mpe], "B52": z, "F52": lat, "C56": 0.8,
         "J81": pf, **{f"J{83 + i}": v for i, v in enumerate(em)}, "C149": 0.75, "C151": 0.8, "C153": 0.45, "C155": 18, "C157": 10,
         "I149": 0.95, "I151": 0.9, "I153": 0.45, "I155": 18, "I157": 10}
    eto, pes, q, rad = [], [], [], []
    for i in range(12):
        r, m = 59 + i, i + 1
        if met == 0:
            ev = rnd.uniform(2, 8)
            cta = None if i % 3 else 0.7
            R[f"D{r}"] = ev
            if cta:
                R[f"E{r}"] = cta
            eto.append(ev * (cta or 0.8))
        elif met == 1:
            t, hr = rnd.uniform(8, 27), rnd.uniform(50, 90)
            R[f"D{r}"], R[f"E{r}"] = t, hr
            eto.append(hargreaves(t, hr, z, lat, m, fm) / [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][i])
        elif met == 2:
            tn = rnd.uniform(3, 18)
            v = (tn, tn + rnd.uniform(6, 14), rnd.uniform(45, 90), rnd.uniform(60, 350), rnd.uniform(3, 10))
            R.update(zip((f"{x}{r}" for x in "DEFGH"), v))
            e, rs = penman(*v, z, lat, m, sb)
            eto.append(e)
            rad.append(rs)
        else:
            eto.append(rnd.uniform(2, 7))
            R[f"D{r}"] = eto[-1]
        pp = rnd.choice([0, 12, 60, 140, 290]) * rnd.random()
        R[f"D{80 + i}"], R[f"B{20 + i}"] = pp, rnd.uniform(0.2, 2)
        pes.append(pe(mpe, pp, pf, *em))
        q.append(R[f"B{20 + i}"])
    nombres = [k for k, v in cat.items() if sum(v[:4]) > 0 and all(v[1:4:2])]
    esp = {}
    for lado, (nc, sc, ac, f0, k0, ef) in enumerate((("A", "D", "E", 101, 167, "C"), ("G", "J", "K", 101, 182, "I"))):
        hoja = ("BalanceHSP", "BalanceHCP")[lado]
        tot = [0.0] * 12
        efi = R[f"{ef}149"] * R[f"{ef}151"] * R[f"{ef}153"]
        elegidos = rnd.sample(nombres, 9)
        elegidos += [elegidos[0], "Cultivo del estudio"]  # el mismo cultivo dos veces y uno que no está en el catálogo
        for i, nom in enumerate(elegidos):
            ms = (n + i) % 12 + 1
            ha = rnd.uniform(5, 150)
            R[f"{nc}{f0 + i}"], R[f"{sc}{f0 + i}"], R[f"{ac}{f0 + i}"] = nom, MES[ms - 1], ha
            if nom == "Cultivo del estudio":
                p = [20, 30, 40, 25, 0.4, 1.12, 0.7]
                R.update({"A200": nom, "D200": 0.4, "E200": 1.12, "F200": 0.7, "G200": 20, "H200": 30, "I200": 40, "J200": 25})
            else:
                p = cat[nom]
            k = kc(ms, *p[:4], *p[4:])
            if i == 3:  # Kc mensuales del estudio
                k = [None if x in (2, 3) else 0.9 + x / 100 for x in range(12)]
                R.update({f"{M[x]}{(220, 235)[lado] + i}": v for x, v in enumerate(k) if v})
            for x in range(12):
                esp["ReporteBalance", f"{M[x]}{k0 + i}"] = k[x] or 0
                if k[x]:
                    lam = max(0, eto[x] * D[x] * k[x] - pes[x])
                    tot[x] += lam * 10 * 1000 / (3600 * D[x] * R[f"{ef}155"]) / efi * ha
        for x in range(12):
            esp[hoja, f"{'CDEFGHIJKLMN'[x]}21"] = tot[x]
        esp[hoja, "O22"] = sum(t * D[x] * 86400 / 1e9 for x, t in enumerate(tot))
        esp[hoja, "O58"] = sum(v * D[x] * 86400 / 1e6 for x, v in enumerate(q))
    for x in range(12):
        esp["ReporteBalance", f"J{59 + x}"], esp["ReporteBalance", f"E{80 + x}"] = eto[x], pes[x]
        if rad:
            esp["ReporteBalance", f"I{59 + x}"] = rad[x]
    esp["ReporteBalance", "C32"] = sum(v * D[x] * 86400 for x, v in enumerate(q))
    v = c.calcular({"ReporteBalance": R})
    malas = [(h, r, e, v[h].get(r)) for (h, r), e in esp.items()
             if abs((v[h].get(r) if isinstance(v[h].get(r), float) else 0) - e) > max(1e-6, abs(e) * (3e-3 if met == 2 else 1e-9))]
    return n, len(esp), malas


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = tablas()
    total = 0
    with ThreadPoolExecutor(2) as ex:
        for n, cuantas, malas in ex.map(lambda n: caso(n, *T), range(int(sys.argv[1]) if len(sys.argv) > 1 else 6)):
            total += len(malas)
            print(f"caso {n}: {cuantas} valores, {len(malas)} distintos", *malas[:6], sep="\n   " if malas else " ")
    raise SystemExit(1 if total else 0)
