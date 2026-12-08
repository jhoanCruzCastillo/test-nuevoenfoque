// Dependencias reales de una celda: las celdas que de verdad entran en su valor, siguiendo las fórmulas del
// libro (todas sus hojas, también las de cálculo que no se llenan, como Data) hasta las celdas que llena el
// usuario. Cada fórmula se calcula con los valores guardados para saber qué lee: en un IF solo la rama que
// se toma, en un SUMIF solo las filas que cumplen, en un BUSCARV solo la celda que devuelve. Lo que solo se
// usa para buscar o elegir (la columna del criterio) no cuenta. Sin reglas escritas para ninguna ficha.
//
//   trazar({ libro, ingreso, tablas, desde })  → { nodos, entradas }
//   causasProbables(traza, { ingreso, tablas, libro }) → celdas de ingreso ordenadas: primero las vacías de
//     una fila de tabla que tiene otros datos (la fila quedó a medias), luego las vacías, luego las llenas.
//   camino(traza, clave) → de la celda de ingreso hasta la celda de partida.
//   bloquesDeCeldas(esquema, celdas) → bloques de la ficha donde están esas celdas (para buscar en archivos).
import { evaluarFormula } from './formula.mjs';
import { precedentes } from './mapa.mjs';

const MAX_CELDAS = 3000; // celdas que se visitan como máximo
const MAX_PROFUNDIDAD = 40;
const MAX_ABANICO = 60; // de un rango grande se siguen, como mucho, estas celdas (las sospechosas)
const MAX_SIN_CALCULO = 24; // fórmula que no se sabe calcular: se siguen sus referencias solo si son pocas

const filaDe = (celda) => Number(/(\d+)$/.exec(celda)?.[1] ?? 0);
const columnaDe = (celda) => /^([A-Z]+)/.exec(celda)?.[1] ?? '';
export const vacio = (v) => v === undefined || v === null || String(v).trim() === '' || String(v).trim() === '-';
/** Valores que suelen estar detrás de un error o de un total que no cuadra. */
const sospechoso = (v) => vacio(v) || v === 0 || (typeof v === 'string' && /^#/.test(v.trim()));

/** Tablas de la ficha por hoja, para saber a qué fila de tabla pertenece una celda. */
function indiceTablas(tablas) {
  const porHoja = new Map();
  for (const t of tablas ?? []) {
    if (!porHoja.has(t.hoja)) porHoja.set(t.hoja, []);
    porHoja.get(t.hoja).push(t);
  }
  return (hoja, celda) => {
    const f = filaDe(celda);
    return (porHoja.get(hoja) ?? []).find((t) => t.filaIni <= f && f <= t.filaFin) ?? null;
  };
}

/**
 * Sigue las dependencias de las celdas `desde` hacia arriba (lo que leen, lo que leen esas…).
 * @param {{ libro: { hoja: (n: string) => any }, ingreso: Map<string, any>, tablas?: any[], desde: [string, string][], maxCeldas?: number }} p
 * @returns {{ nodos: Map<string, { hoja: string, celda: string, valor: any, padre: string|null, prof: number }>, entradas: string[] }}
 */
export function trazar({ libro, ingreso, tablas = [], desde, maxCeldas = MAX_CELDAS }) {
  const valorEn = (h, c) => libro.hoja(h)?.get(c);
  const formulaEn = (h, c) => libro.hoja(h)?.formula?.(c);
  const tablaEn = indiceTablas(tablas);
  // Una fila de tabla sin ningún dato no es la causa de nada (las tablas tienen cientos de filas vacías).
  const filaVacia = (h, c) => {
    const t = tablaEn(h, c);
    const f = filaDe(c);
    return !!t && (t.columnas ?? []).every((col) => vacio(valorEn(h, `${col.col}${f}`)));
  };

  const nodos = new Map();
  const cola = [];
  const agregar = (h, c, padre, prof) => {
    const k = `${h}!${c}`;
    if (nodos.has(k)) return;
    nodos.set(k, { hoja: h, celda: c, valor: valorEn(h, c) ?? null, padre, prof });
    cola.push(k);
  };
  for (const [h, c] of desde) agregar(h, c, null, 0);

  for (let i = 0; i < cola.length && nodos.size < maxCeldas; i++) {
    const k = cola[i];
    const n = nodos.get(k);
    if (n.prof >= MAX_PROFUNDIDAD) continue;
    const f = formulaEn(n.hoja, n.celda);
    if (!f) continue;
    let lee = leidas(f, n.hoja, valorEn).filter(([h, c]) => !nodos.has(`${h}!${c}`));
    if (lee.length > MAX_ABANICO) {
      // Un total de una tabla entera: se siguen las filas con datos y, de ellas, las que tienen algo raro.
      lee = lee.filter(([h, c]) => !filaVacia(h, c));
      if (lee.length > MAX_ABANICO) lee = lee.filter(([h, c]) => sospechoso(valorEn(h, c))).slice(0, MAX_ABANICO);
    } else lee = lee.filter(([h, c]) => !filaVacia(h, c));
    for (const [h, c] of lee) agregar(h, c, k, n.prof + 1);
  }
  const entradas = [...nodos.keys()].filter((k) => {
    const n = nodos.get(k);
    return ingreso.has(k) && !formulaEn(n.hoja, n.celda);
  });
  return { nodos, entradas };
}

/** Celdas que una fórmula usa para su resultado (rol 'valor'); si no se sabe calcular, sus referencias. */
function leidas(f, hoja, valorEn) {
  const lee = new Map();
  try {
    evaluarFormula(f, hoja, valorEn, (h, c, rol) => {
      if (rol === 'valor') lee.set(`${h}!${c}`, [h, c]);
    });
    return [...lee.values()];
  } catch {
    // INDIRECT, funciones que el evaluador no conoce…: solo si lee pocas celdas (si no, sería seguir medio libro).
    const ps = precedentes(f, hoja);
    return ps.length <= MAX_SIN_CALCULO ? ps : [...lee.values()];
  }
}

/**
 * Celdas de ingreso de una traza, de la causa más probable a la menos: vacías en una fila de tabla que
 * tiene otros datos (la fila quedó a medias), vacías sueltas y, al final, las llenas; a igual tipo, la más
 * cercana. Cada una con su nombre y, si es de una tabla, el rótulo de su fila.
 */
export function causasProbables(traza, { ingreso, tablas = [], libro }) {
  const tablaEn = indiceTablas(tablas);
  const valorEn = (h, c) => libro.hoja(h)?.get(c);
  const out = [];
  for (const k of traza.entradas) {
    const n = traza.nodos.get(k);
    const campo = ingreso.get(k);
    const t = tablaEn(n.hoja, n.celda);
    const f = filaDe(n.celda);
    let filaRotulo = null;
    let conDatos = false;
    if (t) {
      const cols = (t.columnas ?? []).map((c) => c.col);
      conDatos = cols.some((c) => c !== columnaDe(n.celda) && !vacio(valorEn(n.hoja, `${c}${f}`)));
      const textos = [...(t.clave ?? []), ...cols].map((c) => valorEn(n.hoja, `${c}${f}`));
      filaRotulo = textos.find((v) => typeof v === 'string' && v.trim().length >= 3)?.trim().replace(/\s+/g, ' ').slice(0, 60) ?? null;
    }
    const falta = vacio(n.valor);
    out.push({
      hoja: n.hoja,
      celda: n.celda,
      valor: falta ? null : n.valor,
      falta,
      nombre: (t ? (campo?.columna ?? campo?.etiqueta) : (campo?.etiqueta ?? campo?.nombre)) ?? '',
      filaRotulo,
      tabla: t?.id ?? null,
      rango: falta ? (t && conDatos ? 0 : 1) : 2,
      prof: n.prof,
    });
  }
  return out.sort((a, b) => a.rango - b.rango || a.prof - b.prof);
}

/** De la celda `clave` (una entrada de la traza) hasta la celda de partida, con sus valores. */
export function camino(traza, clave) {
  const out = [];
  for (let k = clave; k && out.length < 60; k = traza.nodos.get(k)?.padre) {
    const n = traza.nodos.get(k);
    out.push({ hoja: n.hoja, celda: n.celda, valor: n.valor });
  }
  return out;
}

/** Bloques de la ficha (numerales o anexos) donde están unas celdas: un campo o una celda de una tabla. */
export function bloquesDeCeldas(esquema, celdas) {
  const tablaEn = indiceTablas([...esquema.tablas.values()]);
  const campos = new Map([...esquema.porId.values()].filter((c) => c.celda).map((c) => [`${c.hoja ?? esquema.hoja}!${c.celda}`, c]));
  const out = [];
  for (const { hoja, celda } of celdas) {
    const c = campos.get(`${hoja}!${celda}`);
    let b = c ? esquema.bloqueDe(c.id) : null;
    if (!b) {
      const t = tablaEn(hoja, celda);
      if (t && (t.columnas ?? []).some((x) => x.col === columnaDe(celda))) b = esquema.bloqueDe(t.id);
    }
    if (b && !out.includes(b)) out.push(b);
  }
  return out;
}
