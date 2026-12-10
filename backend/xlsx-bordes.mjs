// Bordes de las celdas como los trae el formato original, aunque Collabora los cambie al guardar.
//
// LibreOffice (Collabora) reescribe todos los estilos del libro en cada guardado y, al hacerlo, cambia
// bordes que nadie tocó: un borde grueso pasa a delgado, un lado desaparece o aparece. Se ve aunque no se
// escriba nada (basta abrir y guardar), pero se nota en las celdas que se llenan. La regla del proyecto es
// que la herramienta solo pone datos: el formato de la ficha no cambia.
//
// Después de cada guardado, cada celda vuelve a tener el borde que tiene en el libro de referencia (el
// formato base de su tipo de ficha, o el archivo tal como se subió). Solo el borde: valor, fórmula, número,
// relleno, letra y protección quedan como los guardó Collabora. Una hoja cuya estructura cambió (otras celdas
// combinadas) no se toca: no se sabría qué celda corresponde a cuál.
//
// Sin dependencias: solo zlib de Node, con el lector/escritor de zip de xlsx-lock.mjs.
import crypto from 'node:crypto';
import fsp from 'node:fs/promises';
import { inflate, readZip, setContent, writeZip } from './xlsx-lock.mjs';

const LADOS = ['left', 'right', 'top', 'bottom', 'diagonal'];
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const desescapar = (s) => s.replace(/&(\w+);/g, (m, e) => ENT[e] ?? m);

/** Partes del libro: hojas (nombre → entrada del zip) y styles.xml. */
function partes(entries) {
  const byName = new Map(entries.map((e) => [e.name, e]));
  const wb = byName.get('xl/workbook.xml');
  const relsE = byName.get('xl/_rels/workbook.xml.rels');
  const stylesE = byName.get('xl/styles.xml');
  if (!wb || !relsE || !stylesE) throw new Error('no parece un libro de Excel (.xlsx)');
  const rels = inflate(relsE).toString('utf8');
  const targets = new Map(
    [...rels.matchAll(/<Relationship\b[^>]*>/g)].map((m) => [/\bId="([^"]+)"/.exec(m[0])?.[1], /\bTarget="([^"]+)"/.exec(m[0])?.[1]]),
  );
  const hojas = new Map();
  for (const m of inflate(wb).toString('utf8').matchAll(/<sheet\b[^>]*>/g)) {
    const nombre = desescapar(/\bname="([^"]*)"/.exec(m[0])?.[1] ?? '');
    const t = targets.get(/\br:id="([^"]+)"/.exec(m[0])?.[1]);
    if (!t || !/worksheets\//.test(t)) continue;
    const e = byName.get((t.startsWith('/') ? t.slice(1) : `xl/${t}`).replace(/\/\.\//g, '/'));
    if (e) hojas.set(nombre, e);
  }
  return { hojas, stylesE };
}

/** Bloque `<tag ...>...</tag>` de styles.xml con sus elementos `<item>`. */
function bloque(xml, tag, item) {
  const m = new RegExp(`<${tag}\\b[^>]*>([\\s\\S]*?)</${tag}>|<${tag}\\b[^>]*/>`).exec(xml);
  if (!m) return { m: null, items: [] };
  const items = [...(m[1] ?? '').matchAll(new RegExp(`<${item}\\b[^>]*?(?:/>|>[\\s\\S]*?</${item}>)`, 'g'))].map((x) => x[0]);
  return { m, items };
}

/**
 * Forma comparable de un borde: estilo y color de cada lado. El color automático (sin color, auto o el
 * índice 64 del sistema) y el negro se ven igual: no cuentan como diferencia.
 */
function firma(border) {
  if (!border) return '';
  const out = [];
  for (const lado of LADOS) {
    const m = new RegExp(`<${lado}\\b([^>]*?)(?:/>|>([\\s\\S]*?)</${lado}>)`).exec(border);
    const estilo = m && /\bstyle="([^"]*)"/.exec(m[1])?.[1];
    if (!estilo || estilo === 'none') continue;
    const c = m[2] ? /<color\b([^>]*)\/?>/.exec(m[2])?.[1] ?? '' : '';
    const rgb = /\brgb="([^"]*)"/.exec(c)?.[1]?.toUpperCase();
    const theme = /\btheme="([^"]*)"/.exec(c)?.[1];
    const indexed = /\bindexed="([^"]*)"/.exec(c)?.[1];
    let color = 'auto';
    if (rgb && rgb !== 'FF000000' && rgb !== '000000') color = rgb;
    else if (theme !== undefined) color = `t${theme}${/\btint="([^"]*)"/.exec(c)?.[1] ?? ''}`;
    else if (indexed !== undefined && indexed !== '64' && indexed !== '8') color = `i${indexed}`;
    out.push(`${lado}:${estilo}:${color}`);
  }
  if (out.some((x) => x.startsWith('diagonal'))) {
    if (/\bdiagonalUp="(?:1|true)"/.test(border)) out.push('up');
    if (/\bdiagonalDown="(?:1|true)"/.test(border)) out.push('down');
  }
  return out.join(' ');
}

const getS = (attrs) => Number((/\bs="(\d+)"/.exec(attrs) || [0, 0])[1]);
const colNum = (letras) => [...letras].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);

/** Celdas combinadas de una hoja, en una cadena comparable. */
const combinadas = (xml) => [...xml.matchAll(/<mergeCell\b[^>]*\bref="([^"]+)"/g)].map((m) => m[1]).sort().join(',');

/**
 * Estilo (índice de cellXfs) que rige cada celda de una hoja: el de la celda, o si no está escrita el de su
 * fila (si la fila tiene formato propio) o el de su columna.
 */
function estilosDeHoja(xml) {
  const celdas = new Map();
  const filas = new Map();
  for (const r of xml.matchAll(/<row\b([^>]*)>/g)) {
    const n = Number(/\br="(\d+)"/.exec(r[1])?.[1]);
    if (n && /\bcustomFormat="(?:1|true)"/.test(r[1])) filas.set(n, getS(r[1]));
  }
  for (const c of xml.matchAll(/<c\b([^>]*?)(?:\/>|>)/g)) {
    const ref = /\br="([A-Z]+\d+)"/.exec(c[1])?.[1];
    if (ref) celdas.set(ref, getS(c[1]));
  }
  const cols = [...(/<cols>([\s\S]*?)<\/cols>/.exec(xml)?.[1] ?? '').matchAll(/<col\b([^>]*?)\/>/g)].map((m) => ({
    min: Number(/\bmin="(\d+)"/.exec(m[1])?.[1]),
    max: Number(/\bmax="(\d+)"/.exec(m[1])?.[1]),
    s: Number(/\bstyle="(\d+)"/.exec(m[1])?.[1] ?? 0),
  }));
  return {
    celdas,
    de(ref) {
      if (celdas.has(ref)) return celdas.get(ref);
      const m = /^([A-Z]+)(\d+)$/.exec(ref);
      const fila = filas.get(Number(m[2]));
      if (fila !== undefined) return fila;
      const c = colNum(m[1]);
      return cols.find((x) => c >= x.min && c <= x.max)?.s ?? 0;
    },
  };
}

/**
 * Libro de referencia leído: por hoja, el borde (XML y firma) que rige cada celda y sus combinadas.
 * Se guarda en memoria por ruta y fecha de modificación (el formato base se lee una vez).
 */
const cacheRef = new Map();
async function referencia(ruta) {
  const st = await fsp.stat(ruta);
  const previa = cacheRef.get(ruta);
  if (previa && previa.mtime === st.mtimeMs) return previa.datos;
  const entries = readZip(await fsp.readFile(ruta));
  const { hojas, stylesE } = partes(entries);
  const styles = inflate(stylesE).toString('utf8');
  const borders = bloque(styles, 'borders', 'border').items;
  const xfs = bloque(styles, 'cellXfs', 'xf').items;
  const bordeDeXf = xfs.map((xf) => Number(/\bborderId="(\d+)"/.exec(xf)?.[1] ?? 0));
  const datos = { borders, firmas: borders.map(firma), hojas: new Map() };
  for (const [nombre, e] of hojas) {
    const xml = inflate(e).toString('utf8');
    const est = estilosDeHoja(xml);
    datos.hojas.set(nombre, {
      combinadas: combinadas(xml),
      /** índice de borde (en `borders`) que rige la celda */
      borde: (ref) => bordeDeXf[est.de(ref)] ?? 0,
    });
  }
  cacheRef.set(ruta, { mtime: st.mtimeMs, datos });
  return datos;
}

/**
 * Pone en cada celda de `ruta` el borde que tiene en el libro `rutaReferencia`. Escritura atómica; si no hay
 * nada que corregir no reescribe el archivo.
 * @returns {Promise<{ corregidas: number, hojas: number, omitidas: string[] }>} celdas cuyo borde se
 *   devolvió, hojas revisadas y hojas omitidas porque su estructura ya no coincide con la referencia.
 */
export async function restaurarBordes(ruta, rutaReferencia) {
  const ref = await referencia(rutaReferencia);
  const entries = readZip(await fsp.readFile(ruta));
  const { hojas, stylesE } = partes(entries);
  let styles = inflate(stylesE).toString('utf8');
  const B = bloque(styles, 'borders', 'border');
  const X = bloque(styles, 'cellXfs', 'xf');
  if (!B.m || !X.m) return { corregidas: 0, hojas: 0, omitidas: [] };
  const firmas = B.items.map(firma);
  const bordeDeXf = X.items.map((xf) => Number(/\bborderId="(\d+)"/.exec(xf)?.[1] ?? 0));

  // Bordes de la referencia que se agregan a este libro (sin repetir) y estilos nuevos: el mismo estilo de la
  // celda con el borde de la referencia.
  const bordesNuevos = [];
  const idBorde = new Map(); // índice en ref.borders → índice en este libro
  const borde = (iRef) => {
    if (idBorde.has(iRef)) return idBorde.get(iRef);
    const f = ref.firmas[iRef];
    let i = firmas.indexOf(f);
    if (i < 0) {
      i = B.items.length + bordesNuevos.length;
      bordesNuevos.push(ref.borders[iRef]);
    }
    idBorde.set(iRef, i);
    return i;
  };
  const xfsNuevos = [];
  const idXf = new Map(); // `${s}:${borderId}` → índice en cellXfs
  const estilo = (s, borderId) => {
    const k = `${s}:${borderId}`;
    if (idXf.has(k)) return idXf.get(k);
    let xf = X.items[s] ?? X.items[0];
    xf = /\bborderId="/.test(xf) ? xf.replace(/\bborderId="\d+"/, `borderId="${borderId}"`) : xf.replace(/^<xf\b/, `<xf borderId="${borderId}"`);
    xf = /\bapplyBorder="/.test(xf) ? xf.replace(/\bapplyBorder="[^"]*"/, 'applyBorder="1"') : xf.replace(/^<xf\b/, '<xf applyBorder="1"');
    const i = X.items.length + xfsNuevos.length;
    xfsNuevos.push(xf);
    idXf.set(k, i);
    return i;
  };

  let corregidas = 0;
  let revisadas = 0;
  const omitidas = [];
  for (const [nombre, e] of hojas) {
    const r = ref.hojas.get(nombre);
    if (!r) continue;
    const xml = inflate(e).toString('utf8');
    if (combinadas(xml) !== r.combinadas) {
      omitidas.push(nombre);
      continue;
    }
    revisadas++;
    let cambio = false;
    const nuevo = xml.replace(/<c\b([^>]*?)(\/?>)/g, (todo, attrs, cierre) => {
      const celda = /\br="([A-Z]+\d+)"/.exec(attrs)?.[1];
      if (!celda) return todo;
      const s = getS(attrs);
      const iRef = r.borde(celda);
      if (firmas[bordeDeXf[s] ?? 0] === ref.firmas[iRef]) return todo;
      const ns = estilo(s, borde(iRef));
      cambio = true;
      corregidas++;
      return `<c${/\bs="\d+"/.test(attrs) ? attrs.replace(/\bs="\d+"/, `s="${ns}"`) : `${attrs} s="${ns}"`}${cierre}`;
    });
    if (cambio) setContent(e, Buffer.from(nuevo, 'utf8'));
  }
  if (!corregidas) return { corregidas, hojas: revisadas, omitidas };

  // styles.xml: primero cellXfs y luego borders (borders va antes en el archivo: así los índices de X.m siguen
  // valiendo al reemplazar cellXfs).
  const conItems = (m, tag, items, total) => {
    const abre = m[0].match(new RegExp(`^<${tag}\\b[^>]*?/?>`))[0].replace(/\/>$/, '>');
    const conCuenta = /\bcount="/.test(abre) ? abre.replace(/\bcount="\d+"/, `count="${total}"`) : abre.replace(`<${tag}`, `<${tag} count="${total}"`);
    const interior = m[1] ?? '';
    return `${conCuenta}${interior}${items.join('')}</${tag}>`;
  };
  if (xfsNuevos.length) {
    styles = styles.slice(0, X.m.index) + conItems(X.m, 'cellXfs', xfsNuevos, X.items.length + xfsNuevos.length) + styles.slice(X.m.index + X.m[0].length);
  }
  if (bordesNuevos.length) {
    const Bm = bloque(styles, 'borders', 'border').m;
    styles = styles.slice(0, Bm.index) + conItems(Bm, 'borders', bordesNuevos, B.items.length + bordesNuevos.length) + styles.slice(Bm.index + Bm[0].length);
  }
  setContent(stylesE, Buffer.from(styles, 'utf8'));
  const tmp = `${ruta}.${crypto.randomBytes(6).toString('hex')}.bordes`;
  await fsp.writeFile(tmp, writeZip(entries));
  await fsp.rename(tmp, ruta);
  return { corregidas, hojas: revisadas, omitidas };
}

/** Diferencias de borde entre dos libros (para pruebas y diagnóstico): hoja → celdas distintas. */
export async function diferenciasDeBordes(ruta, rutaReferencia) {
  const ref = await referencia(rutaReferencia);
  cacheRef.delete(ruta);
  const otro = await referencia(ruta);
  cacheRef.delete(ruta);
  const entries = readZip(await fsp.readFile(ruta));
  const { hojas } = partes(entries);
  const out = new Map();
  for (const [nombre, e] of hojas) {
    const r = ref.hojas.get(nombre);
    const o = otro.hojas.get(nombre);
    if (!r || !o) continue;
    const celdas = estilosDeHoja(inflate(e).toString('utf8')).celdas;
    const distintas = [];
    for (const celda of celdas.keys()) {
      const a = ref.firmas[r.borde(celda)];
      const b = otro.firmas[o.borde(celda)];
      if (a !== b) distintas.push({ celda, antes: a, ahora: b });
    }
    out.set(nombre, { combinadasIguales: r.combinadas === o.combinadas, distintas });
  }
  return out;
}
