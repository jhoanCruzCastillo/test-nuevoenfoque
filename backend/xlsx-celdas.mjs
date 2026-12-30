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
  const libro = await abrirLibro(filePath);
  const out = new Map();
  for (const hoja of hojas) {
    const m = libro.hoja(hoja);
    if (m) out.set(hoja, m);
  }
  return out;
}

/**
 * Libro abierto una vez, con sus hojas leídas a pedido (y guardadas): sirve para seguir fórmulas que pasan
 * por hojas de cálculo que no se llenan (Data, resúmenes) sin descomprimir el archivo de nuevo.
 * @param {string} filePath libro .xlsx/.xlsm
 * @returns {Promise<{ nombres: string[], visibles: string[], hoja: (nombre: string) => (Map<string, string|number> & { formulas: Set<string>, formula: (c: string) => string|undefined }) | null }>}
 */
export async function abrirLibro(filePath) {
  return libroDe(await fsp.readFile(filePath));
}

/** Igual que `abrirLibro`, sobre el libro ya leído (síncrono). */
export function libroDe(buf) {
  const entries = readZip(buf);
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

  const leidas = new Map();
  const hoja = (nombre) => {
    if (leidas.has(nombre)) return leidas.get(nombre);
    let m = null;
    const sheet = hojasLibro.find((a) => nombreDe(a) === nombre);
    if (sheet) {
      const rid = /\br:id="([^"]+)"/.exec(sheet)?.[1];
      const rel = rels.find((a) => a.includes(`Id="${rid}"`));
      let target = /\bTarget="([^"]+)"/.exec(rel ?? '')?.[1];
      if (target) {
        target = target.startsWith('/') ? target.slice(1) : `xl/${target.replace(/^\.\//, '')}`;
        m = celdasDe(parte(target) ?? '', compartidos, relleno);
      }
    }
    leidas.set(nombre, m);
    return m;
  };
  const visibles = hojasLibro.filter((a) => !/\bstate="(hidden|veryHidden)"/.test(a)).map(nombreDe);
  return { nombres: hojasLibro.map(nombreDe), visibles, hoja };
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
 * @param {string} filePath libro .xlsx/.xlsm
 * @param {string[]} hojas nombres de las hojas
 * @returns {Promise<(hoja: string, celda: string) => boolean>}
 */
export async function celdasTexto(filePath, hojas) {
  const formato = await formatosDeCeldas(filePath, hojas);
  return (hoja, celda) => formato(hoja, celda) === 'texto';
}

/** Formatos de número integrados de Excel por su id. */
const FORMATO_INTEGRADO = (id) => {
  const n = Number(id);
  if (n === 49) return 'texto';
  if (n === 9 || n === 10) return 'porcentaje';
  if ((n >= 14 && n <= 22) || (n >= 45 && n <= 47) || (n >= 27 && n <= 36) || (n >= 50 && n <= 58)) return 'fecha';
  if ((n >= 1 && n <= 8) || (n >= 11 && n <= 13) || (n >= 37 && n <= 44) || n === 48) return 'numero';
  return 'general';
};

/** Qué dice un código de formato propio: "#,##0.00" → numero, "dd/mm/yyyy" → fecha, "@" → texto. */
function formatoDeCodigo(codigo) {
  // Sin lo que va entre comillas ("E-0"0 → 0), los colores/condiciones entre corchetes y los caracteres escapados.
  const c = codigo.replace(/"[^"]*"/g, '').replace(/\[[^\]]*\]/g, '').replace(/\\./g, '').replace(/_./g, '').replace(/\*./g, '');
  if (/^\s*@\s*$/.test(c)) return 'texto';
  if (/general/i.test(c) && !/[0#?]/.test(c)) return 'general';
  if (/[dmyhsaA]/i.test(c.replace(/general/gi, '')) && !/[0#?]/.test(c)) return 'fecha';
  if (/%/.test(c)) return 'porcentaje';
  if (/[0#?]/.test(c)) return 'numero';
  return 'general';
}

/**
 * Formato de número de cada celda de varias hojas: 'numero' | 'porcentaje' | 'fecha' | 'texto' | 'general'.
 * Mira el estilo de la celda y, si la celda no está en el XML, el de su fila o su columna.
 * @param {string} filePath libro .xlsx/.xlsm
 * @param {string[]} hojas nombres de las hojas
 * @returns {Promise<(hoja: string, celda: string) => string>}
 */
export async function formatosDeCeldas(filePath, hojas) {
  const entries = readZip(await fsp.readFile(filePath));
  const parte = (n) => {
    const e = entries.find((x) => x.name === n);
    return e ? inflate(e).toString('utf8') : null;
  };
  const wb = parte('xl/workbook.xml');
  if (!wb) throw new Error('no parece un libro de Excel (.xlsx)');
  const estilos = parte('xl/styles.xml') ?? '';
  const propios = new Map(
    [...estilos.matchAll(/<numFmt\b([^>]*)\/?>/g)].map((m) => [
      /\bnumFmtId="(\d+)"/.exec(m[1])?.[1],
      formatoDeCodigo(desescapar(/\bformatCode="([^"]*)"/.exec(m[1])?.[1] ?? '')),
    ]),
  );
  const xfs = /<cellXfs\b[^>]*>([\s\S]*?)<\/cellXfs>/.exec(estilos)?.[1] ?? '';
  const porEstilo = [...xfs.matchAll(/<xf\b([^>]*?)(?:\/>|>[\s\S]*?<\/xf>)/g)].map((m) => {
    const id = /\bnumFmtId="(\d+)"/.exec(m[1])?.[1] ?? '0';
    return propios.get(id) ?? FORMATO_INTEGRADO(id);
  });
  const deEstilo = (s) => (s === undefined ? 'general' : (porEstilo[Number(s)] ?? 'general'));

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
    const celdas = new Map(); // "C69" → formato
    for (const m of xml.matchAll(/<c\b([^>]*?)(?:\/>|>)/g)) {
      const ref = /\br="([A-Z]+\d+)"/.exec(m[1])?.[1];
      if (ref) celdas.set(ref, deEstilo(/\bs="(\d+)"/.exec(m[1])?.[1]));
    }
    const filas = new Map(); // fila → formato (solo filas con formato propio)
    for (const m of xml.matchAll(/<row\b([^>]*)>/g)) {
      if (!/\bcustomFormat="(1|true)"/.test(m[1])) continue;
      const r = /\br="(\d+)"/.exec(m[1])?.[1];
      if (r) filas.set(Number(r), deEstilo(/\bs="(\d+)"/.exec(m[1])?.[1]));
    }
    const columnas = []; // [desde, hasta, formato]
    for (const m of xml.matchAll(/<col\b([^>]*?)\/?>/g)) {
      const min = Number(/\bmin="(\d+)"/.exec(m[1])?.[1]);
      const max = Number(/\bmax="(\d+)"/.exec(m[1])?.[1]);
      if (min && max) columnas.push([min, max, deEstilo(/\bstyle="(\d+)"/.exec(m[1])?.[1])]);
    }
    porHoja.set(hoja, { celdas, filas, columnas });
  }
  return (hoja, celda) => {
    const h = porHoja.get(hoja);
    if (!h) return 'general';
    if (h.celdas.has(celda)) return h.celdas.get(celda);
    const m = /^([A-Z]+)(\d+)$/.exec(celda);
    if (!m) return 'general';
    const fila = Number(m[2]);
    if (h.filas.has(fila)) return h.filas.get(fila);
    const col = [...m[1]].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
    return h.columnas.find(([a, b]) => col >= a && col <= b)?.[2] ?? 'general';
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

/** ¿Fila o columna oculta a propósito? Un grupo plegado (con nivel de esquema) no cuenta. */
const escondida = (attrs) => /\bhidden="(?:1|true)"/.test(attrs) && !/\boutlineLevel="[1-9]/.test(attrs);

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
  /** ¿Está en una fila o una columna oculta? Las de un grupo plegado (con nivel de esquema) no cuentan: quien llena las abre. */
  let ocultas = null;
  Object.defineProperty(out, 'oculta', {
    value: (celda) => {
      ocultas ??= {
        columnas: [...xml.matchAll(/<col\b([^>]*)>/g)].map((m) => m[1]).filter(escondida).map((a) => [Number(/\bmin="(\d+)"/.exec(a)?.[1]), Number(/\bmax="(\d+)"/.exec(a)?.[1])]),
        filas: new Set([...xml.matchAll(/<row\b([^>]*)>/g)].map((m) => m[1]).filter(escondida).map((a) => Number(/\br="(\d+)"/.exec(a)?.[1]))),
      };
      const { fila, col } = posicionDe(celda);
      return ocultas.filas.has(fila) || ocultas.columnas.some(([a, b]) => col >= a && col <= b);
    },
  });
  // Fórmulas compartidas de Excel: la primera celda trae el texto y las demás solo el número del grupo
  // (si="3"); su fórmula es la de la primera, con las referencias relativas movidas.
  const maestras = new Map(); // si → { f, fila, col }
  const copias = []; // [celda, si]
  for (const m of xml.matchAll(/<c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)) {
    const attrs = m[1];
    const cuerpo = m[2];
    if (!cuerpo) continue;
    const ref = /\br="([A-Z]+\d+)"/.exec(attrs)?.[1];
    if (!ref) continue;
    const t = /\bt="(\w+)"/.exec(attrs)?.[1];
    if (/<f\b/.test(cuerpo)) {
      formulas.add(ref);
      const fm = /<f\b([^>]*?)(?:\/>|>([\s\S]*?)<\/f>)/.exec(cuerpo);
      const f = fm?.[2];
      const si = /\bt="shared"/.test(fm?.[1] ?? '') ? /\bsi="(\d+)"/.exec(fm[1])?.[1] : undefined;
      if (f) {
        textos.set(ref, desescapar(f));
        if (si !== undefined && !maestras.has(si)) maestras.set(si, { f: desescapar(f), ...posicionDe(ref) });
      } else if (si !== undefined) copias.push([ref, si]);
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
  for (const [ref, si] of copias) {
    const mf = maestras.get(si);
    if (!mf) continue;
    const p = posicionDe(ref);
    textos.set(ref, trasladar(mf.f, p.fila - mf.fila, p.col - mf.col));
  }
  return out;
}

const colNum = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const colLetras = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};
const posicionDe = (celda) => {
  const m = /^([A-Z]+)(\d+)$/.exec(celda);
  return { fila: Number(m[2]), col: colNum(m[1]) };
};

/**
 * Una fórmula copiada a otra celda (dFila filas abajo, dCol columnas a la derecha): las referencias
 * relativas se mueven y las fijas ($A$1) no. Los textos y los nombres de hoja entre comillas quedan igual.
 */
export function trasladar(f, dFila, dCol) {
  if (!dFila && !dCol) return f;
  let out = '';
  let i = 0;
  while (i < f.length) {
    const ch = f[i];
    if (ch === '"' || ch === "'") {
      let j = i + 1;
      while (j < f.length && !(f[j] === ch && f[j + 1] !== ch)) j += f[j] === ch ? 2 : 1;
      out += f.slice(i, j + 1);
      i = j + 1;
      continue;
    }
    const resto = f.slice(i);
    const r = /^(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\dA-Za-z_.(!])/.exec(resto);
    if (r && !/[A-Za-z0-9_.]/.test(f[i - 1] ?? '')) {
      const col = r[1] ? r[2] : colLetras(Math.max(1, colNum(r[2]) + dCol));
      const fila = r[3] ? r[4] : String(Math.max(1, Number(r[4]) + dFila));
      out += `${r[1]}${col}${r[3]}${fila}`;
      i += r[0].length;
      continue;
    }
    // Una palabra entera (función, nombre definido, hoja sin comillas): no se parte.
    const w = /^[A-Za-z_][A-Za-z0-9_.]*/.exec(resto);
    if (w) {
      out += w[0];
      i += w[0].length;
      continue;
    }
    out += ch;
    i++;
  }
  return out;
}
