// Por qué no cuadra un control cuando ningún dato lo arregla (botón "Ajustar" de la revisión).
// Los dos lados de la comparación se descomponen en sumandos siguiendo las fórmulas que son sumas, y se
// cancelan los que otros controles del formato ya igualan (K766 = T766 porque U766 dice OK). Si lo que
// queda está en un solo lado y suma la diferencia, eso la explica: un monto que un lado suma y el otro no
// considera. Con los demás controles cuadrados, el control solo dice OK si ese monto es 0: no es un dato
// mal puesto sino una limitación del control, y se propone justificarlo en el comentario más cercano.
// Sin reglas escritas para ninguna ficha.
//
//   diagnosticarControl({ ctx, comparar, par, hoja, celda, a, b }) → { motivo, diagnostico } | null
//   explicarPendientes({ ctx, par, a, b, constante }) → { motivo, pendientes } | null: no cuadra porque
//     depende de celdas de ingreso todavía vacías (cronograma sin llenar, secciones pendientes…).
import { analizar, celdasDe, NoSoportada } from './formula.mjs';
import { avisa, efectos } from './impacto.mjs';
import { precedentes } from './mapa.mjs';

const MAX_RONDAS = 10;
const MAX_TERMINOS = 400;
const MAX_RANGO = 500;
const MAX_INGRESOS = 12;
const TOLERANCIA = 0.05; // redondeos que arrastran las sumas (ROUND de cada parte)
const CERO = 0.005;
const COMENTARIO = /comentario|aclaraci|observaci|justific|sustent/i;
const UNA_REF = /^\+?\s*(?:(?:'((?:[^']|'')+)'|([A-Za-z_][\w.]*))!)?\$?([A-Z]{1,3})\$?(\d+)$/;

const clave = (h, c) => `${h}!${c}`;
const separar = (k) => {
  const i = k.lastIndexOf('!');
  return [k.slice(0, i), k.slice(i + 1)];
};
const num = (v) => (typeof v === 'number' && Number.isFinite(v) ? v : 0);
const fmt = (n) => n.toLocaleString('es-PE', { maximumFractionDigits: 2 });
const filaDe = (celda) => Number(/(\d+)$/.exec(celda)?.[1] ?? 0);

/** Sumandos de una expresión: { t: Map("hoja!celda" → coeficiente), c: constante } o null si no es una suma. */
function lineal(expr, hoja) {
  let ast;
  try {
    ast = analizar(expr);
  } catch (e) {
    if (e instanceof NoSoportada) return null;
    throw e;
  }
  const escalar = (x, f) => x && { t: new Map([...x.t].map(([k, v]) => [k, v * f])), c: x.c * f };
  const juntar = (x, y, f = 1) => {
    if (!x || !y) return null;
    const t = new Map(x.t);
    for (const [k, v] of y.t) t.set(k, (t.get(k) ?? 0) + v * f);
    return { t, c: x.c + y.c * f };
  };
  const ir = (n) => {
    switch (n.k) {
      case 'val':
        return typeof n.v === 'number' ? { t: new Map(), c: n.v } : n.v === null ? { t: new Map(), c: 0 } : null;
      case 'ref':
        return { t: new Map([[clave(n.hoja ?? hoja, n.celda), 1]]), c: 0 };
      case 'rango': {
        let celdas;
        try {
          celdas = celdasDe(n.a, n.b);
        } catch {
          return null;
        }
        if (celdas.length > MAX_RANGO) return null;
        return { t: new Map(celdas.map((c) => [clave(n.hoja ?? hoja, c), 1])), c: 0 };
      }
      case 'neg':
        return escalar(ir(n.e), -1);
      case 'bin': {
        const [x, y] = [ir(n.izq), ir(n.der)];
        if (n.op === '+') return juntar(x, y);
        if (n.op === '-') return juntar(x, y, -1);
        if (!x || !y) return null;
        if (n.op === '*' && !x.t.size) return escalar(y, x.c);
        if (n.op === '*' && !y.t.size) return escalar(x, y.c);
        if (n.op === '/' && !y.t.size && y.c) return escalar(x, 1 / y.c);
        return null;
      }
      case 'fn':
        if (n.fn === 'SUM' || n.fn === 'SUMA') return n.args.reduce((s, a) => juntar(s, ir(a)), { t: new Map(), c: 0 });
        // El redondeo de cada parte se absorbe en la tolerancia; IFERROR(x, …) vale x cuando x se calcula.
        if (/^(ROUND|REDONDEAR|IFERROR|SI\.ERROR)$/.test(n.fn) && n.args[0]) return ir(n.args[0]);
        return null;
    }
    return null;
  };
  return ir(ast);
}

/** "hoja!celda" de una expresión que es una sola referencia, o null. */
function unaRef(expr, hoja) {
  const m = UNA_REF.exec(expr.trim());
  return m ? clave(m[1]?.replace(/''/g, "'") ?? m[2] ?? hoja, `${m[3]}${m[4]}`) : null;
}

/**
 * Celdas que otros controles en OK declaran iguales ("K766=T766" con U766 en OK), unidas en grupos.
 * @returns {{ grupo: (k: string) => string, enlace: Map<string, { otro: string, control: string }> }}
 */
function igualdades(ctx, comparar, propio) {
  const padre = new Map();
  const raiz = (k) => {
    let r = k;
    while (padre.has(r) && padre.get(r) !== r) r = padre.get(r);
    return r;
  };
  const enlace = new Map();
  for (const n of ctx.mapa.nodos.values()) {
    const p = comparar(n.hoja, n.celda);
    if (!p || `${p.hoja}!${p.celda}` === propio) continue;
    const [x, y] = [unaRef(p.izq, p.hoja), unaRef(p.der, p.hoja)];
    if (!x || !y || x === y) continue;
    // Un control que avisa por céntimos (CORREGIR GG por 0.01) iguala sus dos lados para explicar otra
    // diferencia: se anota como redondeo pendiente, no como OK.
    if (Math.abs(num(ctx.guardado(...separar(x))) - num(ctx.guardado(...separar(y)))) > TOLERANCIA) continue;
    const control = clave(n.hoja, n.celda);
    const redondeo = avisa(ctx.guardado(n.hoja, n.celda));
    if (!enlace.has(x)) enlace.set(x, { otro: y, control, redondeo });
    if (!enlace.has(y)) enlace.set(y, { otro: x, control, redondeo });
    const [rx, ry] = [raiz(x), raiz(y)];
    if (rx !== ry) padre.set(rx, ry);
  }
  return { grupo: raiz, enlace };
}

/** Texto fijo más cercano a la izquierda en la misma fila (el rótulo de un monto). */
function rotuloFila(ctx, h, c) {
  const m = /^([A-Z]+)(\d+)$/.exec(c);
  if (!m) return '';
  const col = [...m[1]].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
  for (let x = col - 1; x >= 1; x--) {
    let letras = '';
    for (let n = x; n > 0; n = Math.floor((n - 1) / 26)) letras = String.fromCharCode(65 + ((n - 1) % 26)) + letras;
    const v = ctx.guardado(h, `${letras}${m[2]}`);
    if (typeof v === 'string' && v.trim().length >= 3 && !/^[-xX✓]$/.test(v.trim()) && !avisa(v)) return v.trim().replace(/\s+/g, ' ');
  }
  return ctx.mapa.rotulo(h, c) ?? '';
}

/**
 * Sumandos que explican la diferencia: los que quedan en un solo lado después de cancelar lo que otros
 * controles igualan. Solo se abren las celdas cuya fórmula es una suma, y primero las que llevan a una
 * celda que se puede cancelar (así el resultado queda al nivel del rótulo: «Total de otros factores…»).
 */
function residuo(ctx, par, dif, eq) {
  const izq = lineal(par.izq, par.hoja);
  const der = lineal(par.der, par.hoja);
  if (!izq || !der || Math.abs(izq.c - der.c) > CERO) return null;
  const valor = (k) => num(ctx.guardado(...separar(k)));
  const ancla = (k) => eq.enlace.has(k);
  let D = new Map(izq.t);
  for (const [k, v] of der.t) D.set(k, (D.get(k) ?? 0) - v);
  const cuadran = new Map(); // grupo cancelado → celdas que lo forman
  const sumas = new Map(); // celda → sus sumandos (null si su fórmula no es una suma)
  const sumandos = (k) => {
    if (!sumas.has(k)) {
      const f = ctx.formula(...separar(k));
      sumas.set(k, f ? lineal(f, separar(k)[0]) : null);
    }
    return sumas.get(k);
  };

  for (let ronda = 0; ronda < MAX_RONDAS; ronda++) {
    // Cancelar dentro de cada grupo de celdas iguales.
    const grupos = new Map();
    for (const [k, c] of D) {
      if (Math.abs(c) < 1e-9 || Math.abs(valor(k)) < CERO) continue;
      const g = eq.grupo(k);
      if (!grupos.has(g)) grupos.set(g, []);
      grupos.get(g).push({ k, c });
    }
    D = new Map();
    for (const [g, xs] of grupos) {
      const total = xs.reduce((s, x) => s + x.c, 0);
      if (xs.some((x) => x.c > 0) && xs.some((x) => x.c < 0)) cuadran.set(g, [...new Set([...(cuadran.get(g) ?? []), ...xs.map((x) => x.k)])]);
      if (Math.abs(total) < 1e-9) continue;
      D.set(xs.find((x) => Math.sign(x.c) === Math.sign(total))?.k ?? xs[0].k, total);
    }
    const terminos = [...D].map(([k, c]) => ({ k, c, v: valor(k) }));
    if (!terminos.length) return null;
    const signo = Math.sign(terminos[0].c);
    const suma = terminos.reduce((s, t) => s + t.c * t.v, 0);
    if (cuadran.size && terminos.every((t) => Math.sign(t.c) === signo) && Math.abs(suma - dif) <= TOLERANCIA + 0.01 * terminos.length)
      return { terminos, lado: signo > 0 ? 'izq' : 'der', cuadran: [...cuadran.values()] };

    // Abrir sumas: primero las que llevan a algo cancelable; si ninguna, todas.
    const grupoEn = new Map([...D].map(([k, c]) => [eq.grupo(k), Math.sign(c)]));
    const abribles = [...D.keys()].filter((k) => !ancla(k) && sumandos(k)?.t.size && Math.abs(sumandos(k).c) < CERO);
    const utiles = abribles.filter((k) => [...sumandos(k).t.keys()].some((x) => ancla(x) || (grupoEn.has(eq.grupo(x)) && grupoEn.get(eq.grupo(x)) !== Math.sign(D.get(k)))));
    const abrir = utiles.length ? utiles : abribles;
    if (!abrir.length) return null;
    for (const k of abrir) {
      const c = D.get(k);
      D.delete(k);
      for (const [x, v] of sumandos(k).t) D.set(x, (D.get(x) ?? 0) + c * v);
    }
    if (D.size > MAX_TERMINOS) return null;
  }
  return null;
}

/** Celdas de ingreso con monto de las que salen los sumandos (lo que habría que poner en 0). */
function ingresosDe(ctx, claves) {
  const out = [];
  const vistos = new Set();
  let nivel = [...claves];
  for (let prof = 0; nivel.length && prof < 14 && out.length < MAX_INGRESOS; prof++) {
    const sig = [];
    for (const k of nivel) {
      if (vistos.has(k)) continue;
      vistos.add(k);
      const [h, c] = separar(k);
      const f = ctx.formula(h, c);
      if (f) sig.push(...precedentes(f, h).map(([h2, c2]) => clave(h2, c2)));
      else if (ctx.mapa.ingreso.has(k) && Math.abs(num(ctx.guardado(h, c))) >= CERO) out.push(k);
    }
    nivel = sig;
  }
  return out;
}

/** Campo de comentarios o aclaraciones más cercano al control, en su misma hoja. */
function comentarioCercano(ctx, hoja, celda) {
  const fila = filaDe(celda);
  let mejor = null;
  for (const c of ctx.esquema.porId.values()) {
    if (!c.celda || (c.hoja ?? ctx.esquema.hoja) !== hoja) continue;
    const nombre = [c.etiqueta, c.columna, c.nombre].filter(Boolean).join(' ');
    if (!COMENTARIO.test(nombre)) continue;
    const d = Math.abs((c.fila ?? filaDe(c.celda)) - fila);
    if (!mejor || d < mejor.d) mejor = { d, c, nombre };
  }
  if (!mejor) return null;
  const actual = ctx.guardado(hoja, mejor.c.celda);
  return { hoja, celda: mejor.c.celda, nombre: mejor.nombre.replace(/\s+/g, ' ').slice(0, 120), actual: typeof actual === 'string' ? actual : actual ?? null };
}

/** Celdas de ingreso vacías (y visibles) de las que depende una expresión, agrupadas por su rótulo. */
function vaciasDe(ctx, expr, hoja) {
  const grupos = new Map(); // rótulo → celdas
  const vistos = new Set();
  let total = 0;
  let nivel = precedentes(expr, hoja).map(([h, c]) => clave(h, c));
  for (let prof = 0; nivel.length && prof < 14 && vistos.size < 6000; prof++) {
    const sig = [];
    for (const k of nivel) {
      if (vistos.has(k)) continue;
      vistos.add(k);
      const [h, c] = separar(k);
      const f = ctx.formula(h, c);
      if (f) {
        sig.push(...precedentes(f, h).map(([h2, c2]) => clave(h2, c2)));
        continue;
      }
      const v = ctx.guardado(h, c);
      if (!ctx.mapa.ingreso.has(k) || (v !== undefined && v !== null && String(v).trim() !== '')) continue;
      const m = /^([A-Z]+)(\d+)$/.exec(c);
      const col = [...m[1]].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
      if (!ctx.visible({ hoja: h, fila: Number(m[2]), col })) continue;
      const campo = ctx.mapa.ingreso.get(k);
      const nombre = (campo?.etiqueta || rotuloFila(ctx, h, c) || '').replace(/\s+/g, ' ').slice(0, 80);
      const g = `${h}|${nombre}`;
      if (!grupos.has(g)) grupos.set(g, { hoja: h, nombre, celdas: [] });
      grupos.get(g).celdas.push(c);
      total++;
    }
    nivel = sig;
  }
  return { total, grupos: [...grupos.values()] };
}

/**
 * El control no cuadra porque faltan datos: un lado (o la condición) depende de celdas de ingreso vacías.
 * @returns {{ motivo: string, pendientes: { hoja, nombre, celdas: string[] }[] } | null}
 */
export function explicarPendientes({ ctx, par, a, b, constante }) {
  const desc = (lado) => lado.replace(/\$/g, '').replace(/^\+/, '');
  // Si un lado está en 0, lo que falta es lo de ese lado; si no, lo de los dos.
  const enCero = !constante && Math.abs(a) < CERO ? [par.izq] : !constante && Math.abs(b) < CERO ? [par.der] : [par.izq, ...(constante ? [] : [par.der])];
  const vacias = enCero.map((e) => vaciasDe(ctx, e, par.hoja));
  const total = vacias.reduce((s, v) => s + v.total, 0);
  if (!total) return null;
  const grupos = vacias.flatMap((v) => v.grupos).sort((x, y) => y.celdas.length - x.celdas.length);
  const lista = grupos
    .slice(0, 4)
    .map((g) => `${g.nombre ? `«${g.nombre}»` : 'sin rótulo'} (${g.celdas.length > 1 ? `${g.celdas[0]}…${g.celdas.at(-1)}, ${g.celdas.length} celdas` : g.celdas[0]}${g.hoja !== par.hoja ? `, ${g.hoja}` : ''})`)
    .join('; ');
  const mas = grupos.length > 4 ? ` y ${grupos.length - 4} grupo(s) más` : '';
  const cabeza = constante
    ? `${desc(par.izq)} = ${fmt(a)} y debería ser ${fmt(b)}.`
    : `${desc(par.izq)} = ${fmt(a)} y ${desc(par.der)} = ${fmt(b)}.`;
  const cero = !constante && enCero.length === 1;
  const motivo = `${cabeza} ${cero ? `${desc(enCero[0])} todavía no suma nada: depende` : 'Depende'} de ${total} celda(s) aún vacía(s): ${lista}${mas}. ${cero ? `Llénalas (el total debe llegar a ${fmt(enCero[0] === par.izq ? b : a)})` : 'Complétalas'} y vuelve a revisar.`;
  return { motivo, pendientes: grupos.slice(0, 8).map((g) => ({ hoja: g.hoja, nombre: g.nombre, celdas: g.celdas.slice(0, 40) })) };
}

/**
 * @param {{ ctx: any, comparar: (h: string, c: string) => ({ hoja, celda, izq, der } | null),
 *   par: { hoja, celda, izq, der }, hoja: string, celda: string, a: number, b: number }} p
 *   hoja/celda: el control que avisa; par: la igualdad que decide (puede estar en otra celda); a/b: sus lados.
 */
export function diagnosticarControl({ ctx, comparar, par, hoja, celda, a, b }) {
  const dif = a - b;
  const eq = igualdades(ctx, comparar, `${par.hoja}!${par.celda}`);
  const r = residuo(ctx, par, dif, eq);
  if (!r) return null;

  const lugar = (k) => {
    const [h, c] = separar(k);
    return { hoja: h, celda: c, rotulo: rotuloFila(ctx, h, c), valor: num(ctx.guardado(h, c)) };
  };
  const terminos = r.terminos.map((t) => lugar(t.k));
  const cuadran = r.cuadran.slice(0, 4).map((ks) => ks.map((k) => ({ ...lugar(k), control: eq.enlace.get(k)?.control ?? null, redondeo: !!eq.enlace.get(k)?.redondeo })));
  const ingresos = ingresosDe(ctx, r.terminos.map((t) => t.k)).map((k) => {
    const [h, c] = separar(k);
    return { hoja: h, celda: c, nombre: rotuloFila(ctx, h, c) || ctx.mapa.ingreso.get(k)?.etiqueta || '', valor: num(ctx.guardado(h, c)) };
  });
  // Comprobación: con esos montos en 0, ¿el control cuadra y no se rompe otro?
  let comprobado = false;
  let rompe = [];
  if (ingresos.length) {
    const e = efectos(ctx, new Map(ingresos.map((x) => [clave(x.hoja, x.celda), 0])));
    comprobado = !e.dudoso && e.arregla.some((x) => x.hoja === hoja && x.celda === celda);
    rompe = e.rompe.map((x) => ({ hoja: x.hoja, celda: x.celda, rotulo: x.rotulo }));
  }
  const justificar = comentarioCercano(ctx, hoja, celda);

  const desc = (lado) => lado.replace(/\$/g, '').replace(/^\+/, '');
  const [conMonto, sinMonto] = r.lado === 'izq' ? [desc(par.izq), desc(par.der)] : [desc(par.der), desc(par.izq)];
  const ref = (x) => (x.hoja === par.hoja ? x.celda : `${x.hoja}!${x.celda}`);
  const nombreT = (t) => `${ref(t)}${t.rotulo ? ` «${t.rotulo.slice(0, 90)}»` : ''} = ${fmt(t.valor)}`;
  const listaT = terminos.slice(0, 4).map(nombreT).join(', ');
  const centimos = Math.abs(Math.abs(dif) - Math.abs(r.terminos.reduce((s, t) => s + t.c * t.v, 0)));
  const listaC = cuadran
    .map((g) => {
      const c = g.find((x) => x.control);
      return `${g.map(ref).join(' = ')}${c ? ` (${separar(c.control)[1]} ${c.redondeo ? 'difiere solo por céntimos de redondeo: corrígelo primero' : 'dice OK'})` : ''}`;
    })
    .join(', ');
  const motivo = [
    `${desc(par.izq)} = ${fmt(a)} y ${desc(par.der)} = ${fmt(b)}: la diferencia (${fmt(Math.abs(dif))}) es ${centimos >= 0.005 ? '' : 'exactamente '}${listaT}${centimos >= 0.005 ? ` (más ${fmt(centimos)} de redondeo)` : ''}, que ${conMonto} suma y ${sinMonto} no considera.`,
    `Lo demás ya cuadra entre sí: ${listaC}.`,
    `Con esos controles en OK, este solo puede decir OK si ese monto es 0${comprobado ? ' (comprobado con las fórmulas de la ficha)' : ''}: no es un dato mal puesto, parece una limitación del control del formato.`,
    `Si el monto es correcto, déjalo y justifícalo${justificar ? ` en ${justificar.celda} «${justificar.nombre.slice(0, 70)}»` : ' en los comentarios de la ficha'}.`,
  ].join(' ');
  const texto =
    `El control de ${celda} compara ${conMonto} (${fmt(r.lado === 'izq' ? a : b)}) con ${sinMonto} (${fmt(r.lado === 'izq' ? b : a)}). ` +
    `La diferencia de ${fmt(Math.abs(dif))} corresponde íntegramente a ${terminos
      .slice(0, 4)
      .map((t) => `${t.rotulo ? `«${t.rotulo.slice(0, 120)}»` : t.celda} (${fmt(t.valor)})`)
      .join(', ')}` +
    `${ingresos.length ? `, que proviene de ${ingresos.slice(0, 3).map((x) => `${x.nombre ? `«${x.nombre.slice(0, 80)}»` : x.celda} (${x.hoja}, ${x.celda})`).join(', ')}` : ''}` +
    `, monto que el total incluye y el control del formato no considera.`;

  return {
    motivo,
    diagnostico: {
      terminos,
      lado: r.lado,
      cuadran,
      ingresos,
      comprobado,
      rompe,
      justificacion: justificar ? { ...justificar, texto } : null,
    },
  };
}
