// Filas y columnas ocultas de un .xlsx/.xlsm: cuáles hay y cómo mostrar las que el instructivo pide llenar.
//
// Regla del proyecto: una celda que la ficha no muestra no se llena, no se revisa y no aparece en la guía
// (si el formato la oculta y nada la vuelve a mostrar, nadie la verá, tampoco al exportar a PDF). Cuando el
// instructivo sí pide una parte que el formato oficial trae oculta por error, la plantilla la declara en
// "mostrarFilas" y el servidor la hace visible en la ficha en blanco y en cada ficha al abrirla.
// Sin dependencias: solo zlib de Node, con el lector/escritor de zip de xlsx-lock.mjs.
import crypto from 'node:crypto';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import { inflate, readZip, setContent, writeZip } from './xlsx-lock.mjs';

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const desescapar = (s) => s.replace(/&(\w+);/g, (m, e) => ENT[e] ?? m);
const esVerdad = (attrs, nombre) => new RegExp(`\\b${nombre}="(?:1|true)"`).test(attrs);

/** Parte XML de cada hoja pedida: hoja → { entry, oculta (la hoja entera) }. */
export function hojasDe(entries, hojas) {
  const byName = new Map(entries.map((e) => [e.name, e]));
  const wb = byName.get('xl/workbook.xml');
  const relsE = byName.get('xl/_rels/workbook.xml.rels');
  if (!wb || !relsE) throw new Error('no parece un libro de Excel (.xlsx)');
  const rels = inflate(relsE).toString('utf8');
  const targets = new Map(
    [...rels.matchAll(/<Relationship\b[^>]*>/g)].map((m) => [/\bId="([^"]+)"/.exec(m[0])?.[1], /\bTarget="([^"]+)"/.exec(m[0])?.[1]]),
  );
  const out = new Map();
  for (const m of inflate(wb).toString('utf8').matchAll(/<sheet\b([^>]*)\/?>/g)) {
    const nombre = desescapar(/\bname="([^"]*)"/.exec(m[1])?.[1] ?? '');
    if (!hojas.includes(nombre)) continue;
    const t = targets.get(/\br:id="([^"]+)"/.exec(m[1])?.[1]);
    if (!t) continue;
    const ruta = (t.startsWith('/') ? t.slice(1) : `xl/${t}`).replace(/\/\.\//g, '/');
    const entry = byName.get(ruta);
    if (entry) out.set(nombre, { entry, oculta: /\bstate="(?:hidden|veryHidden)"/.test(m[1]) });
  }
  return out;
}

/** "530:551" | "530" | [530, 551] → [desde, hasta]. */
function rangoFilas(x) {
  if (Array.isArray(x)) return [Number(x[0]), Number(x[1] ?? x[0])];
  const [a, b] = String(x).split(':').map(Number);
  return [a, b || a];
}

/**
 * Qué no se ve en cada hoja: filas ocultas, columnas ocultas y si la hoja entera está oculta.
 * @param {Buffer} buf libro .xlsx/.xlsm
 * @param {string[]} hojas nombres de las hojas
 * @returns {Map<string, { filas: Set<number>, columnas: [number, number][], hoja: boolean, oculta: (fila: number, col: number) => boolean }>}
 */
export function ocultasDe(buf, hojas) {
  const out = new Map();
  for (const [nombre, { entry, oculta }] of hojasDe(readZip(buf), hojas)) {
    const xml = inflate(entry).toString('utf8');
    const filas = new Set();
    for (const m of xml.matchAll(/<row\b([^>]*?)\/?>/g)) {
      if (esVerdad(m[1], 'hidden')) filas.add(Number(/\br="(\d+)"/.exec(m[1])?.[1]));
    }
    const columnas = [];
    for (const m of xml.matchAll(/<col\b([^>]*?)\/?>/g)) {
      if (esVerdad(m[1], 'hidden')) columnas.push([Number(/\bmin="(\d+)"/.exec(m[1])?.[1]), Number(/\bmax="(\d+)"/.exec(m[1])?.[1])]);
    }
    out.set(nombre, {
      filas,
      columnas,
      hoja: oculta,
      oculta: (fila, col) => oculta || filas.has(fila) || columnas.some(([a, b]) => col >= a && col <= b),
    });
  }
  return out;
}

/**
 * Muestra las filas pedidas (quita su marca de oculta; el alto queda el que tenían en el formato).
 * @param {Buffer} buf libro .xlsx/.xlsm
 * @param {{ hoja: string, filas: string | number[] }[]} pedidos p. ej. [{ hoja: 'FTE Sección B-F', filas: '530:551' }]
 * @returns {{ buf: Buffer | null, filas: number }} el libro nuevo (null si no había nada que mostrar)
 */
export function mostrarFilas(buf, pedidos) {
  if (!pedidos?.length) return { buf: null, filas: 0 };
  const entries = readZip(buf);
  const hojas = hojasDe(
    entries,
    pedidos.map((p) => p.hoja),
  );
  let total = 0;
  for (const [nombre, { entry }] of hojas) {
    const rangos = pedidos.filter((p) => p.hoja === nombre).map((p) => rangoFilas(p.filas));
    const dentro = (r) => rangos.some(([a, b]) => r >= a && r <= b);
    let n = 0;
    const xml = inflate(entry)
      .toString('utf8')
      .replace(/<row\b([^>]*?)(\/?)>/g, (whole, attrs, cierre) => {
        if (!esVerdad(attrs, 'hidden') || !dentro(Number(/\br="(\d+)"/.exec(attrs)?.[1]))) return whole;
        n++;
        // Una fila oculta con alto 0 quedaría igual de invisible: se le quita el alto propio.
        let a = attrs.replace(/\s+hidden="[^"]*"/, '');
        if (/\bht="0(?:\.0*)?"/.test(a)) a = a.replace(/\s+ht="[^"]*"/, '').replace(/\s+customHeight="[^"]*"/, '');
        return `<row${a}${cierre}>`;
      });
    if (n) {
      setContent(entry, Buffer.from(xml, 'utf8'));
      total += n;
    }
  }
  return { buf: total ? writeZip(entries) : null, filas: total };
}

/** `mostrarFilas` sobre un archivo en disco (escritura atómica). Devuelve cuántas filas se mostraron. */
export async function mostrarFilasEn(filePath, pedidos) {
  if (!pedidos?.length) return 0;
  const r = mostrarFilas(await fsp.readFile(filePath), pedidos);
  if (!r.buf) return 0;
  const tmp = `${filePath}.${crypto.randomBytes(6).toString('hex')}.filas`;
  await fsp.writeFile(tmp, r.buf);
  await fsp.rename(tmp, filePath);
  return r.filas;
}

/** Igual que `mostrarFilasEn`, síncrono (para preparar la ficha en blanco al cargar las plantillas). */
export function mostrarFilasEnSync(filePath, pedidos) {
  if (!pedidos?.length) return 0;
  const r = mostrarFilas(fs.readFileSync(filePath), pedidos);
  if (!r.buf) return 0;
  const tmp = `${filePath}.${crypto.randomBytes(6).toString('hex')}.filas`;
  fs.writeFileSync(tmp, r.buf);
  fs.renameSync(tmp, filePath);
  return r.filas;
}
