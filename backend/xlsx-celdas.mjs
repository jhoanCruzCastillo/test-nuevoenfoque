// Valores de celdas de las hojas de un .xlsx (los guardados en el archivo, incluido el último
// resultado de las fórmulas), sin abrir el libro entero: solo se descomprimen las partes necesarias.
import fsp from 'node:fs/promises';
import { inflate, readZip } from './xlsx-lock.mjs';

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const desescapar = (s) =>
  s.replace(/&(#x[\da-f]+|#\d+|\w+);/gi, (m, e) =>
    e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : Number(e.slice(1))) : (ENT[e] ?? m),
  );
const textoDe = (xml) => desescapar([...xml.matchAll(/<t\b[^>]*>([\s\S]*?)<\/t>/g)].map((m) => m[1]).join(''));
const nombreDe = (attrs) => desescapar((/\bname="([^"]*)"/.exec(attrs) || [])[1] ?? '');

/**
 * Valores de varias hojas de un libro, descomprimiéndolo una sola vez.
 * Las hojas que el libro no tiene no aparecen en el resultado.
 * @param {string} filePath libro .xlsx/.xlsm
 * @param {string[]} hojas nombres de las hojas
 * @returns {Promise<Map<string, Map<string, string|number>>>} hoja → (celda "L18" → valor); cada mapa
 *   trae además `.formulas`: el Set de celdas con fórmula, `.formula(celda)`: el texto de su fórmula, y
 *   `.mostrado(celda)`: el valor como se ve en la
 *   ficha cuando el formato numérico rellena con ceros (un DNI 6125489 con formato "00000000" → "06125489").
 */
export async function leerHojas(filePath, hojas) {
  const entries = readZip(await fsp.readFile(filePath));
  const parte = (n) => {
    const e = entries.find((x) => x.name === n);
    return e ? inflate(e).toString('utf8') : null;
  };
  const wb = parte('xl/workbook.xml');
  if (!wb) throw new Error('no parece un libro de Excel (.xlsx)');
  const rels = [...(parte('xl/_rels/workbook.xml.rels') ?? '').matchAll(/<Relationship\b([^>]*)\/?>/g)].map((m) => m[1]);
  const ss = parte('xl/sharedStrings.xml');
  const compartidos = ss ? [...ss.matchAll(/<si\b[^>]*>([\s\S]*?)<\/si>/g)].map((m) => textoDe(m[1])) : [];
  const hojasLibro = [...wb.matchAll(/<sheet\b([^>]*)\/?>/g)].map((m) => m[1]);
  const relleno = rellenoPorEstilo(parte('xl/styles.xml') ?? '');

  const out = new Map();
  for (const hoja of hojas) {
    const sheet = hojasLibro.find((a) => nombreDe(a) === hoja);
    if (!sheet) continue;
    const rid = /\br:id="([^"]+)"/.exec(sheet)?.[1];
    const rel = rels.find((a) => a.includes(`Id="${rid}"`));
    let target = /\bTarget="([^"]+)"/.exec(rel ?? '')?.[1];
    if (!target) continue;
    target = target.startsWith('/') ? target.slice(1) : `xl/${target.replace(/^\.\//, '')}`;
    out.set(hoja, celdasDe(parte(target) ?? '', compartidos, relleno));
  }
  return out;
}

/**
 * @param {string} filePath libro .xlsx/.xlsm
 * @param {string} hoja nombre de la hoja
 * @returns {Promise<Map<string, string|number>>} celda ("L18") → valor (solo celdas con valor)
 */
export async function leerCeldas(filePath, hoja) {
  const m = (await leerHojas(filePath, [hoja])).get(hoja);
  if (!m) throw new Error(`el libro no tiene la hoja "${hoja}"`);
  return m;
}

/**
 * Celdas con formato de número "Texto" (@) de varias hojas. En esas celdas Calc guarda tal cual lo que se
 * teclea, así que no hace falta (y estorba) el apóstrofo que en las demás conserva los ceros a la izquierda.
 * Mira el estilo de la celda y, si la celda no está en el XML, el de su fila o su columna.
 * @param {string} filePath libro .xlsx/.xlsm
 * @param {string[]} hojas nombres de las hojas
 * @returns {Promise<(hoja: string, celda: string) => boolean>}
 */
export async function celdasTexto(filePath, hojas) {
  const entries = readZip(await fsp.readFile(filePath));
  const parte = (n) => {
    const e = entries.find((x) => x.name === n);
    return e ? inflate(e).toString('utf8') : null;
  };
  const wb = parte('xl/workbook.xml');
  if (!wb) throw new Error('no parece un libro de Excel (.xlsx)');
  // Estilos de celda (cellXfs) cuyo formato numérico es texto: el 49 integrado o uno propio que es "@".
  const estilos = parte('xl/styles.xml') ?? '';
  const propiosTexto = new Set(
    [...estilos.matchAll(/<numFmt\b([^>]*)\/?>/g)]
      .filter((m) => desescapar(/\bformatCode="([^"]*)"/.exec(m[1])?.[1] ?? '').trim() === '@')
      .map((m) => /\bnumFmtId="(\d+)"/.exec(m[1])?.[1]),
  );
  const xfs = /<cellXfs\b[^>]*>([\s\S]*?)<\/cellXfs>/.exec(estilos)?.[1] ?? '';
  const estiloTexto = [...xfs.matchAll(/<xf\b([^>]*?)(?:\/>|>[\s\S]*?<\/xf>)/g)].map((m) => {
    const id = /\bnumFmtId="(\d+)"/.exec(m[1])?.[1] ?? '0';
    return id === '49' || propiosTexto.has(id);
  });
  const esTextoEstilo = (s) => s !== undefined && !!estiloTexto[Number(s)];

  const rels = [...(parte('xl/_rels/workbook.xml.rels') ?? '').matchAll(/<Relationship\b([^>]*)\/?>/g)].map((m) => m[1]);
  const hojasLibro = [...wb.matchAll(/<sheet\b([^>]*)\/?>/g)].map((m) => m[1]);
  const porHoja = new Map();
  for (const hoja of hojas) {
    const sheet = hojasLibro.find((a) => nombreDe(a) === hoja);
    if (!sheet) continue;
    const rid = /\br:id="([^"]+)"/.exec(sheet)?.[1];
    const rel = rels.find((a) => a.includes(`Id="${rid}"`));
    let target = /\bTarget="([^"]+)"/.exec(rel ?? '')?.[1];
    if (!target) continue;
    target = target.startsWith('/') ? target.slice(1) : `xl/${target.replace(/^\.\//, '')}`;
    const xml = parte(target) ?? '';
    const celdas = new Map(); // "C69" → es texto
    for (const m of xml.matchAll(/<c\b([^>]*?)(?:\/>|>)/g)) {
      const ref = /\br="([A-Z]+\d+)"/.exec(m[1])?.[1];
      if (ref) celdas.set(ref, esTextoEstilo(/\bs="(\d+)"/.exec(m[1])?.[1]));
    }
    const filas = new Map(); // fila → es texto (solo filas con formato propio)
    for (const m of xml.matchAll(/<row\b([^>]*)>/g)) {
      if (!/\bcustomFormat="(1|true)"/.test(m[1])) continue;
      const r = /\br="(\d+)"/.exec(m[1])?.[1];
      if (r) filas.set(Number(r), esTextoEstilo(/\bs="(\d+)"/.exec(m[1])?.[1]));
    }
    const columnas = []; // [desde, hasta, es texto]
    for (const m of xml.matchAll(/<col\b([^>]*?)\/?>/g)) {
      const min = Number(/\bmin="(\d+)"/.exec(m[1])?.[1]);
      const max = Number(/\bmax="(\d+)"/.exec(m[1])?.[1]);
      if (min && max) columnas.push([min, max, esTextoEstilo(/\bstyle="(\d+)"/.exec(m[1])?.[1])]);
    }
    porHoja.set(hoja, { celdas, filas, columnas });
  }
  return (hoja, celda) => {
    const h = porHoja.get(hoja);
    if (!h) return false;
    if (h.celdas.has(celda)) return h.celdas.get(celda);
    const m = /^([A-Z]+)(\d+)$/.exec(celda);
    if (!m) return false;
    const fila = Number(m[2]);
    if (h.filas.has(fila)) return h.filas.get(fila);
    const col = [...m[1]].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
    return h.columnas.some(([a, b, t]) => t && col >= a && col <= b);
  };
}

/**
 * Estilos de celda (índice de cellXfs) cuyo formato numérico rellena con ceros a la izquierda ("00000000"
 * para un DNI, "000000" para un ubigeo) → cuántas cifras muestra.
 */
function rellenoPorEstilo(estilos) {
  const anchos = new Map();
  for (const m of estilos.matchAll(/<numFmt\b([^>]*)\/?>/g)) {
    const codigo = desescapar(/\bformatCode="([^"]*)"/.exec(m[1])?.[1] ?? '').trim();
    if (/^0{2,}$/.test(codigo)) anchos.set(/\bnumFmtId="(\d+)"/.exec(m[1])?.[1], codigo.length);
  }
  const xfs = /<cellXfs\b[^>]*>([\s\S]*?)<\/cellXfs>/.exec(estilos)?.[1] ?? '';
  return [...xfs.matchAll(/<xf\b([^>]*?)(?:\/>|>[\s\S]*?<\/xf>)/g)].map((m) => anchos.get(/\bnumFmtId="(\d+)"/.exec(m[1])?.[1] ?? '0') ?? 0);
}

/** Celdas con valor de la parte XML de una hoja. */
function celdasDe(xml, compartidos, relleno = []) {
  const out = new Map();
  /** Celdas con fórmula (su valor es el último resultado guardado). */
  const formulas = new Set();
  Object.defineProperty(out, 'formulas', { value: formulas });
  /** Texto de la fórmula de una celda (sin el "="), si está escrito en ella (no en las fórmulas compartidas). */
  const textos = new Map();
  Object.defineProperty(out, 'formula', { value: (celda) => textos.get(celda) });
  /** Celdas numéricas cuyo formato rellena con ceros → cifras que muestra. */
  const anchos = new Map();
  Object.defineProperty(out, 'mostrado', {
    value: (celda) => {
      const v = out.get(celda);
      const n = anchos.get(celda);
      return n && typeof v === 'number' && Number.isInteger(v) && v >= 0 ? String(v).padStart(n, '0') : v;
    },
  });
  for (const m of xml.matchAll(/<c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)) {
    const attrs = m[1];
    const cuerpo = m[2];
    if (!cuerpo) continue;
    const ref = /\br="([A-Z]+\d+)"/.exec(attrs)?.[1];
    if (!ref) continue;
    const t = /\bt="(\w+)"/.exec(attrs)?.[1];
    if (/<f\b/.test(cuerpo)) {
      formulas.add(ref);
      const f = /<f\b[^>]*>([\s\S]*?)<\/f>/.exec(cuerpo)?.[1];
      if (f) textos.set(ref, desescapar(f));
    }
    let v;
    if (t === 'inlineStr') v = textoDe(cuerpo);
    else {
      const crudo = /<v>([\s\S]*?)<\/v>/.exec(cuerpo)?.[1];
      if (crudo === undefined) continue;
      if (t === 's') v = compartidos[Number(crudo)] ?? '';
      else if (t === 'str' || t === 'e') v = desescapar(crudo);
      else if (t === 'b') v = crudo === '1' ? 'VERDADERO' : 'FALSO';
      else {
        v = Number(crudo);
        const ancho = relleno[Number(/\bs="(\d+)"/.exec(attrs)?.[1] ?? 0)];
        if (ancho) anchos.set(ref, ancho);
      }
    }
    if (v !== '' && v !== undefined && !(typeof v === 'number' && Number.isNaN(v))) out.set(ref, v);
  }
  return out;
}
