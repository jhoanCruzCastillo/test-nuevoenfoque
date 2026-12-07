// Mapa de condiciones de una ficha: qué celdas del formato deciden algo, de qué dependen y a qué afectan.
// Se lee solo de las fórmulas del formato en blanco (una vez por plantilla), sin configurar nada, así que
// sirve para cualquier ficha nueva.
//
// Nodos del mapa:
//   control:   la fórmula escribe un aviso cuando algo no cuadra («CORREGIR GG DE INFRA», «no coincide», «X»
//              frente a «OK»). Ver ALERTA/OKEY.
//   decision:  la fórmula elige un texto («PROYECTO DE INVERSIÓN» / «IOARR», «CONTINUAR…» / «NO PROCEDE…») y
//              otra fórmula pregunta por ese texto (IF(I6="IOARR";…)): de su valor depende otra parte de la ficha.
// Enlaces: padres (nodos de los que depende, aunque haya celdas calculadas en medio) e hijos (al revés).
// Con eso la revisión agrupa los avisos en causa → consecuencias, y la guía y la IA saben qué decide cada celda.
import { leerHojas } from '../xlsx-celdas.mjs';

/** Textos con que un formato avisa (los de siempre; cada ficha puede añadir los suyos en revision.alertas). */
export const ALERTA =
  /corregir|verificar|revis|no coincide|no cuadra|error|incorrect|inconsisten|diferencia|eliminar|incrementar|excede|supera|falta|debe|no procede|no es pertinente|adjuntar|insuficiente|(?<!no )existe duplicaci/i;
/** Textos con que un control dice que todo está bien. */
const OKEY = /^(ok|validaci[oó]n\s*=\s*ok|correcto|conforme|cuadra|s[ií])$/i;

const MAX_PROFUNDIDAD = 8; // celdas calculadas entre un nodo y sus padres
const MAX_RANGO = 400; // celdas de un rango que se siguen (SUM de columnas enteras, no)

const colNum = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const colLetras = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};
const REF = /(?:(?:'((?:[^']|'')+)'|([A-Za-z_][\w.]*))!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?(?![\w(])/g;
const HOJA_REF = String.raw`(?:(?:'(?:[^']|'')+'|[A-Za-z_][\w.]*)!)?\$?[A-Z]{1,3}\$?\d+`;
/** "U766 = "OK"", ""OK" <> U766": una celda que se compara con un texto. */
const COMPARA = new RegExp(String.raw`(${HOJA_REF})\s*(?:=|<>)\s*"|"\s*(?:=|<>)\s*(${HOJA_REF})`, 'g');

export const sinTextos = (f) => f.replace(/"(?:[^"]|"")*"/g, '""');
export const literales = (f) => [...f.matchAll(/"((?:[^"]|"")*)"/g)].map((m) => m[1].replace(/""/g, '"'));

/**
 * Textos que la fórmula puede escribir, sin los que solo compara: en IF(C6="NO SE REQUIERE…";"IOARR";…)
 * escribe "IOARR", y "NO SE REQUIERE…" es la pregunta. Lo concatenado ("Eliminar "&L581) sí cuenta.
 */
export function salidasDe(f) {
  const out = [];
  for (const m of f.matchAll(/"((?:[^"]|"")*)"/g)) {
    const antes = f.slice(0, m.index).trimEnd().slice(-1);
    const despues = f.slice(m.index + m[0].length).trimStart().slice(0, 1);
    if ('=<>'.includes(antes) && antes !== '' ) continue;
    if ('=<>'.includes(despues) && despues !== '') continue;
    out.push(m[1].replace(/""/g, '"'));
  }
  return out;
}

/** "FICHA!$U$766" → ["FICHA", "U766"] (hoja propia si no la dice). */
function unaRef(txt, hojaPropia) {
  const m = new RegExp(REF.source).exec(txt);
  if (!m) return null;
  return [m[1]?.replace(/''/g, "'") ?? m[2] ?? hojaPropia, `${m[3]}${m[4]}`];
}

/** Celdas que lee una fórmula, con los rangos chicos expandidos: [hoja, celda][]. */
export function precedentes(f, hoja) {
  const out = [];
  for (const m of sinTextos(f).matchAll(REF)) {
    const h = m[1]?.replace(/''/g, "'") ?? m[2] ?? hoja;
    if (!m[5]) {
      out.push([h, `${m[3]}${m[4]}`]);
      continue;
    }
    const [c1, c2] = [colNum(m[3]), colNum(m[5])].sort((a, b) => a - b);
    const [f1, f2] = [Number(m[4]), Number(m[6])].sort((a, b) => a - b);
    if ((c2 - c1 + 1) * (f2 - f1 + 1) > MAX_RANGO) continue;
    for (let r = f1; r <= f2; r++) for (let c = c1; c <= c2; c++) out.push([h, `${colLetras(c)}${r}`]);
  }
  return out;
}

/** ¿La fórmula puede escribir un aviso? (un literal que suena a aviso, o "X" frente a "OK"). */
export function esControl(lits, alertas = null) {
  const t = lits.map((l) => l.trim()).filter(Boolean);
  if (t.some((l) => ALERTA.test(l) || alertas?.test(l))) return true;
  return t.some((l) => /^x$/i.test(l)) && t.some((l) => OKEY.test(l));
}

const posicion = (celda) => {
  const m = /^([A-Z]+)(\d+)$/.exec(celda);
  return m ? { fila: Number(m[2]), col: colNum(m[1]) } : { fila: 0, col: 0 };
};

/**
 * Arma el mapa a partir de los valores y fórmulas de un libro (el formato en blanco).
 * @param {Map<string, Map<string, any>>} libro  hoja → celdas (ver leerHojas: .formulas, .formula)
 * @param {{ ingreso?: Map<string, any>, alertas?: RegExp | null }} op  ingreso: "hoja!celda" → campo
 */
export function armarMapa(libro, { ingreso = new Map(), alertas = null } = {}) {
  const formula = (h, c) => libro.get(h)?.formula?.(c);

  // 1. Celdas por las que otra fórmula pregunta con un texto (IF(I6="IOARR";…)).
  const comparadas = new Set();
  for (const [hoja, m] of libro) {
    for (const celda of m.formulas ?? []) {
      const f = m.formula(celda);
      if (!f || !f.includes('"')) continue;
      for (const x of f.matchAll(COMPARA)) {
        const r = unaRef(x[1] ?? x[2], hoja);
        if (r) comparadas.add(`${r[0]}!${r[1]}`);
      }
    }
  }

  // 2. Nodos: controles y decisiones.
  const nodos = new Map();
  for (const [hoja, m] of libro) {
    for (const celda of m.formulas ?? []) {
      const f = m.formula(celda);
      if (!f || !f.includes('"')) continue;
      const lits = salidasDe(f).filter((l) => l.trim());
      if (!lits.length) continue;
      const key = `${hoja}!${celda}`;
      // avisa: puede escribir un aviso. decide: elige un texto y otra fórmula pregunta por él.
      const avisa = esControl(lits, alertas);
      const decide = comparadas.has(key) && /\bIF\s*\(/i.test(f);
      if (!avisa && !decide) continue;
      nodos.set(key, {
        key,
        hoja,
        celda,
        ...posicion(celda),
        tipo: decide ? 'decision' : 'control',
        avisa,
        formula: f,
        salidas: [...new Set(lits.map((l) => l.trim()))].slice(0, 8),
        padres: [],
        hijos: [],
        entradas: [],
      });
    }
  }

  // 3. Padres de cada nodo: los nodos a los que se llega siguiendo sus precedentes (sin pasar a través de
  //    otro nodo), y las celdas de ingreso de las que depende directamente o por celdas calculadas.
  for (const n of nodos.values()) {
    const vistos = new Set([n.key]);
    const padres = new Set();
    const entradas = new Set();
    let nivel = precedentes(n.formula, n.hoja);
    for (let prof = 0; nivel.length && prof < MAX_PROFUNDIDAD; prof++) {
      const sig = [];
      for (const [h, c] of nivel) {
        const k = `${h}!${c}`;
        if (vistos.has(k)) continue;
        vistos.add(k);
        if (nodos.has(k)) {
          padres.add(k);
          continue;
        }
        if (ingreso.has(k)) entradas.add(k);
        const f = formula(h, c);
        if (f) sig.push(...precedentes(f, h));
      }
      nivel = sig;
    }
    n.padres = [...padres];
    n.entradas = [...entradas].slice(0, 40);
  }
  for (const n of nodos.values()) for (const p of n.padres) nodos.get(p)?.hijos.push(n.key);

  /** Nodos de los que depende un nodo, hasta el final de la cadena (sin repetir). */
  const ancestros = (key) => {
    const out = new Set();
    const pila = [...(nodos.get(key)?.padres ?? [])];
    while (pila.length) {
      const k = pila.pop();
      if (out.has(k) || k === key) continue;
      out.add(k);
      pila.push(...(nodos.get(k)?.padres ?? []));
    }
    return out;
  };
  return { nodos, ancestros, ingreso };
}

/** Mapas ya armados, por plantilla (el formato en blanco no cambia mientras corre el servidor). */
const cache = new Map();

/**
 * Mapa de condiciones de una plantilla, leído de su formato en blanco.
 * @param {any} plantilla
 * @param {import('./esquema.mjs').Esquema} esquema
 */
export function mapaDe(plantilla, esquema) {
  if (!cache.has(plantilla.id)) {
    // Celdas que llena el usuario: los campos y las celdas de las tablas de los anexos.
    const ingreso = new Map([...esquema.porId.values()].filter((c) => c.celda).map((c) => [`${c.hoja ?? esquema.hoja}!${c.celda}`, c]));
    for (const t of esquema.tablas.values())
      for (let f = t.filaIni; f <= t.filaFin; f++)
        for (const col of t.columnas ?? [])
          ingreso.set(`${t.hoja}!${col.col}${f}`, { id: `${t.id}.${col.col}${f}`, etiqueta: `${t.titulo ?? t.id} · ${col.etiqueta ?? col.col}`, hoja: t.hoja, celda: `${col.col}${f}` });
    const extra = plantilla.manifiesto?.revision?.alertas ?? [];
    const alertas = extra.length ? new RegExp(extra.join('|'), 'i') : null;
    const p = plantilla.rutaBase
      ? leerHojas(plantilla.rutaBase, esquema.hojas).then((libro) => armarMapa(libro, { ingreso, alertas }))
      : Promise.resolve(armarMapa(new Map(), { ingreso, alertas }));
    cache.set(plantilla.id, p.catch((e) => {
      console.warn(`[mapa] ${plantilla.id}: ${e.message}`);
      return armarMapa(new Map());
    }));
  }
  return cache.get(plantilla.id);
}
