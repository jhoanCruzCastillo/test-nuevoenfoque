// Bloqueo de celdas con fórmula en .xlsx/.xlsm, sin dependencias (solo zlib de Node).
//
// Regla: toda celda con fórmula queda bloqueada y su hoja protegida.
//  - Hoja ya protegida: se bloquean sus fórmulas; el resto queda como lo dejó el autor
//    (y su contraseña se respeta). Si la protección no tiene contraseña, se le pone la del servidor.
//  - Hoja sin proteger: se bloquean las fórmulas, TODO lo demás se desbloquea (sigue siendo
//    editable, incluidas las celdas vacías) y se protege con la contraseña del servidor.
//
// El zip se reescribe entrada por entrada: las que no cambian se copian comprimidas tal cual
// (poca RAM, importante para Rise); solo se descomprimen workbook, rels, styles y hojas.
import crypto from 'node:crypto';
import fsp from 'node:fs/promises';
import zlib from 'node:zlib';

// ------------------------------------------------------------------ zip

function readZip(buf) {
  // End of central directory: buscar desde el final (comentario de hasta 64 KB).
  let eocd = -1;
  for (let i = buf.length - 22; i >= Math.max(0, buf.length - 22 - 65535); i--) {
    if (buf.readUInt32LE(i) === 0x06054b50) {
      eocd = i;
      break;
    }
  }
  if (eocd < 0) throw new Error('zip inválido (sin directorio central)');
  const count = buf.readUInt16LE(eocd + 10);
  let p = buf.readUInt32LE(eocd + 16);
  if (count === 0xffff || p === 0xffffffff) throw new Error('zip64 no soportado');
  const entries = [];
  for (let n = 0; n < count; n++) {
    if (buf.readUInt32LE(p) !== 0x02014b50) throw new Error('directorio central corrupto');
    const e = {
      versionMade: buf.readUInt16LE(p + 4),
      versionNeeded: buf.readUInt16LE(p + 6),
      flags: buf.readUInt16LE(p + 8),
      method: buf.readUInt16LE(p + 10),
      time: buf.readUInt16LE(p + 12),
      date: buf.readUInt16LE(p + 14),
      crc: buf.readUInt32LE(p + 16),
      csize: buf.readUInt32LE(p + 20),
      usize: buf.readUInt32LE(p + 24),
      extAttr: buf.readUInt32LE(p + 38),
      localOffset: buf.readUInt32LE(p + 42),
    };
    const nameLen = buf.readUInt16LE(p + 28);
    const extraLen = buf.readUInt16LE(p + 30);
    const commentLen = buf.readUInt16LE(p + 32);
    e.nameRaw = buf.subarray(p + 46, p + 46 + nameLen);
    e.name = e.nameRaw.toString('utf8');
    const lp = e.localOffset;
    if (buf.readUInt32LE(lp) !== 0x04034b50) throw new Error(`cabecera local corrupta: ${e.name}`);
    const dataStart = lp + 30 + buf.readUInt16LE(lp + 26) + buf.readUInt16LE(lp + 28);
    e.raw = buf.subarray(dataStart, dataStart + e.csize);
    entries.push(e);
    p += 46 + nameLen + extraLen + commentLen;
  }
  return entries;
}

function inflate(e) {
  if (e.method === 0) return Buffer.from(e.raw);
  if (e.method === 8) return zlib.inflateRawSync(e.raw);
  throw new Error(`método de compresión ${e.method} no soportado (${e.name})`);
}

function setContent(e, data) {
  e.raw = zlib.deflateRawSync(data, { level: 6 });
  e.method = 8;
  e.crc = zlib.crc32(data) >>> 0;
  e.csize = e.raw.length;
  e.usize = data.length;
}

function writeZip(entries) {
  const parts = [];
  const central = [];
  let offset = 0;
  for (const e of entries) {
    const flags = (e.flags & ~0x0008) | 0x0800; // sin data descriptor; nombres UTF-8
    const lh = Buffer.alloc(30);
    lh.writeUInt32LE(0x04034b50, 0);
    lh.writeUInt16LE(e.versionNeeded, 4);
    lh.writeUInt16LE(flags, 6);
    lh.writeUInt16LE(e.method, 8);
    lh.writeUInt16LE(e.time, 10);
    lh.writeUInt16LE(e.date, 12);
    lh.writeUInt32LE(e.crc, 14);
    lh.writeUInt32LE(e.csize, 18);
    lh.writeUInt32LE(e.usize, 22);
    lh.writeUInt16LE(e.nameRaw.length, 26);
    lh.writeUInt16LE(0, 28);
    parts.push(lh, e.nameRaw, e.raw);

    const ch = Buffer.alloc(46);
    ch.writeUInt32LE(0x02014b50, 0);
    ch.writeUInt16LE(e.versionMade, 4);
    ch.writeUInt16LE(e.versionNeeded, 6);
    ch.writeUInt16LE(flags, 8);
    ch.writeUInt16LE(e.method, 10);
    ch.writeUInt16LE(e.time, 12);
    ch.writeUInt16LE(e.date, 14);
    ch.writeUInt32LE(e.crc, 16);
    ch.writeUInt32LE(e.csize, 20);
    ch.writeUInt32LE(e.usize, 24);
    ch.writeUInt16LE(e.nameRaw.length, 28);
    ch.writeUInt32LE(e.extAttr, 38);
    ch.writeUInt32LE(offset, 42);
    central.push(ch, e.nameRaw);
    offset += 30 + e.nameRaw.length + e.raw.length;
  }
  const cdSize = central.reduce((s, b) => s + b.length, 0);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0);
  end.writeUInt16LE(entries.length, 8);
  end.writeUInt16LE(entries.length, 10);
  end.writeUInt32LE(cdSize, 12);
  end.writeUInt32LE(offset, 16);
  return Buffer.concat([...parts, ...central, end]);
}

// ------------------------------------------------------------------ contraseña de hoja (ECMA-376, SHA-512)

let protectionAttrs = null;
export function initSheetPassword(password) {
  const pwd = password || crypto.randomBytes(24).toString('base64url');
  const salt = crypto.randomBytes(16);
  const spin = 100000;
  let h = crypto.createHash('sha512').update(salt).update(Buffer.from(pwd, 'utf16le')).digest();
  const iter = Buffer.alloc(4);
  for (let i = 0; i < spin; i++) {
    iter.writeUInt32LE(i, 0);
    h = crypto.createHash('sha512').update(h).update(iter).digest();
  }
  protectionAttrs =
    `algorithmName="SHA-512" hashValue="${h.toString('base64')}" ` +
    `saltValue="${salt.toString('base64')}" spinCount="${spin}"`;
}

// ------------------------------------------------------------------ estilos

class Styles {
  constructor(xml) {
    const m = /<cellXfs\b[^>]*>([\s\S]*?)<\/cellXfs>/.exec(xml);
    if (!m) throw new Error('styles.xml sin cellXfs');
    this.xml = xml;
    this.block = m;
    this.xfs = [...m[1].matchAll(/<xf\b[^>]*?(?:\/>|>[\s\S]*?<\/xf>)/g)].map((x) => x[0]);
    this.added = [];
    this.cache = new Map();
  }
  isLocked(i) {
    const xf = this.xfs[i] ?? this.xfs[0] ?? '';
    return !/<protection\b[^>]*\blocked="(?:0|false)"/.test(xf);
  }
  variant(i, locked) {
    i = Number.isInteger(i) && i >= 0 && i < this.xfs.length ? i : 0;
    if (this.isLocked(i) === locked) return i;
    const key = `${i}:${locked}`;
    if (this.cache.has(key)) return this.cache.get(key);
    let xf = this.xfs[i];
    const prot = `<protection locked="${locked ? 1 : 0}"${/<protection\b[^>]*\bhidden="(?:1|true)"/.test(xf) ? ' hidden="1"' : ''}/>`;
    if (/<protection\b/.test(xf)) {
      xf = xf.replace(/<protection\b[^>]*?(?:\/>|>[\s\S]*?<\/protection>)/, prot);
    } else if (xf.endsWith('/>')) {
      xf = xf.slice(0, -2) + `>${prot}</xf>`;
    } else {
      xf = xf.replace(/<\/xf>$/, `${prot}</xf>`);
    }
    xf = /\bapplyProtection="/.test(xf)
      ? xf.replace(/\bapplyProtection="[^"]*"/, 'applyProtection="1"')
      : xf.replace(/^<xf\b/, '<xf applyProtection="1"');
    const idx = this.xfs.length + this.added.length;
    this.added.push(xf);
    this.cache.set(key, idx);
    return idx;
  }
  get changed() {
    return this.added.length > 0;
  }
  toXml() {
    const all = this.xfs.length + this.added.length;
    const open = this.block[0].replace(/^<cellXfs\b[^>]*>/, (o) =>
      /\bcount="/.test(o) ? o.replace(/\bcount="\d+"/, `count="${all}"`) : o.replace('<cellXfs', `<cellXfs count="${all}"`),
    );
    const replaced = open.replace(/<\/cellXfs>$/, this.added.join('') + '</cellXfs>');
    return this.xml.slice(0, this.block.index) + replaced + this.xml.slice(this.block.index + this.block[0].length);
  }
}

// ------------------------------------------------------------------ hojas

const getS = (attrs) => Number((/\bs="(\d+)"/.exec(attrs) || [0, 0])[1]);
const setS = (attrs, s) => (/\bs="\d+"/.test(attrs) ? attrs.replace(/\bs="\d+"/, `s="${s}"`) : `${attrs} s="${s}"`);

const BOOLEANO = /<f\b[^>]*>\s*(?:TRUE|FALSE)\(\)\s*<\/f>/;

function processSheet(xml, styles) {
  const protMatch = /<sheetProtection\b[^>]*\/?>/.exec(xml);
  const isProtected = !!protMatch && /\bsheet="(?:1|true)"/.test(protMatch[0]);
  let formulas = 0;
  let changed = false;

  // Celdas
  xml = xml.replace(/<c\b([^>]*?)(\/>|>([\s\S]*?)<\/c>)/g, (whole, attrs, _tail, inner) => {
    // Collabora guarda un VERDADERO/FALSO suelto (p. ej. la celda enlazada a una casilla de verificación) como
    // =TRUE() / =FALSE(): es un valor, no una fórmula del formato, y tiene que seguir siendo editable.
    const hasF = inner !== undefined && /<f[\s>/]/.test(inner) && !BOOLEANO.test(inner);
    if (hasF) formulas++;
    if (isProtected && !hasF) return whole; // hoja protegida: el autor decide lo editable
    const s = getS(attrs); // sin atributo s = estilo 0
    if (styles.isLocked(s) === hasF) return whole; // fórmula ya bloqueada / dato ya editable
    const ns = styles.variant(s, hasF);
    changed = true;
    return `<c${setS(attrs, ns)}${_tail}`;
  });

  if (isProtected) {
    // Protección sin contraseña: se le pone la del servidor (si no, se podría quitar desde el editor).
    if (!/\b(?:hashValue|password)="/.test(protMatch[0])) {
      xml = xml.replace(protMatch[0], protMatch[0].replace('<sheetProtection', `<sheetProtection ${protectionAttrs}`));
      changed = true;
    }
    return { xml, changed, formulas };
  }

  if (!formulas) return { xml, changed: false, formulas };

  // Hoja sin proteger: filas y columnas con estilo propio -> desbloqueadas.
  xml = xml.replace(/<row\b([^>]*)>/g, (whole, attrs) => {
    if (!/\bs="\d+"/.test(attrs)) return whole;
    return `<row${setS(attrs, styles.variant(getS(attrs), false))}>`;
  });

  // Columnas: desbloquear las que tienen estilo y cubrir los huecos (celdas vacías = estilo 0).
  const unlocked0 = styles.variant(0, false);
  const defW = (/<sheetFormatPr\b[^>]*\bdefaultColWidth="([\d.]+)"/.exec(xml) || [0, '9.140625'])[1];
  const colsMatch = /<cols>([\s\S]*?)<\/cols>/.exec(xml);
  const cols = colsMatch
    ? [...colsMatch[1].matchAll(/<col\b([^>]*?)\/>/g)].map((m) => ({
        min: Number(/\bmin="(\d+)"/.exec(m[1])[1]),
        max: Number(/\bmax="(\d+)"/.exec(m[1])[1]),
        attrs: m[1],
      }))
    : [];
  cols.sort((a, b) => a.min - b.min);
  const out = [];
  let next = 1;
  for (const c of cols) {
    if (c.min > next) out.push(`<col min="${next}" max="${c.min - 1}" width="${defW}" style="${unlocked0}"/>`);
    const st = Number((/\bstyle="(\d+)"/.exec(c.attrs) || [0, 0])[1]);
    const nst = styles.variant(st, false);
    const attrs = /\bstyle="/.test(c.attrs) ? c.attrs.replace(/\bstyle="\d+"/, `style="${nst}"`) : `${c.attrs} style="${nst}"`;
    out.push(`<col${attrs}/>`);
    next = Math.max(next, c.max + 1);
  }
  if (next <= 16384) out.push(`<col min="${next}" max="16384" width="${defW}" style="${unlocked0}"/>`);
  const colsXml = `<cols>${out.join('')}</cols>`;
  xml = colsMatch ? xml.replace(colsMatch[0], colsXml) : xml.replace(/<sheetData\b/, `${colsXml}<sheetData`);

  // Proteger la hoja (orden del esquema: justo después de sheetData / sheetCalcPr).
  const prot = `<sheetProtection ${protectionAttrs} sheet="1" objects="1" scenarios="1" formatCells="0" formatColumns="0" formatRows="0"/>`;
  if (protMatch) xml = xml.replace(protMatch[0], prot);
  else if (/<sheetCalcPr\b[^>]*\/>/.test(xml)) xml = xml.replace(/(<sheetCalcPr\b[^>]*\/>)/, `$1${prot}`);
  else xml = xml.replace(/(<\/sheetData>|<sheetData\/>)/, `$1${prot}`);
  return { xml, changed: true, formulas };
}

// ------------------------------------------------------------------ API

/**
 * Bloquea las fórmulas de un .xlsx/.xlsm en disco (escritura atómica).
 * @returns {Promise<{changed:boolean, sheets:number, formulas:number}>}
 */
export async function lockFormulas(filePath) {
  if (!protectionAttrs) initSheetPassword();
  const buf = await fsp.readFile(filePath);
  const entries = readZip(buf);
  const byName = new Map(entries.map((e) => [e.name, e]));

  const wbEntry = byName.get('xl/workbook.xml');
  const relsEntry = byName.get('xl/_rels/workbook.xml.rels');
  const stylesEntry = byName.get('xl/styles.xml');
  if (!wbEntry || !relsEntry || !stylesEntry) throw new Error('no parece un libro de Excel (.xlsx)');

  const rels = inflate(relsEntry).toString('utf8');
  const targets = new Map(
    [...rels.matchAll(/<Relationship\b[^>]*>/g)].map((m) => [
      /\bId="([^"]+)"/.exec(m[0])?.[1],
      /\bTarget="([^"]+)"/.exec(m[0])?.[1],
    ]),
  );
  const wb = inflate(wbEntry).toString('utf8');
  const sheetPaths = [...wb.matchAll(/<sheet\b[^>]*>/g)]
    .map((m) => targets.get(/\br:id="([^"]+)"/.exec(m[0])?.[1]))
    .filter((t) => t && /worksheets\//.test(t))
    .map((t) => (t.startsWith('/') ? t.slice(1) : `xl/${t}`).replace(/\/\.\//g, '/'));

  const styles = new Styles(inflate(stylesEntry).toString('utf8'));
  let changed = false;
  let formulas = 0;
  for (const p of sheetPaths) {
    const e = byName.get(p);
    if (!e) continue;
    const data = inflate(e);
    // Atajo sin pasar a string: hoja protegida y sin fórmulas -> nada que hacer.
    const hasF = data.indexOf('<f>') >= 0 || data.indexOf('<f ') >= 0;
    const protIdx = data.indexOf('<sheetProtection');
    if (!hasF && protIdx >= 0) continue;
    if (!hasF && protIdx < 0) continue;
    const r = processSheet(data.toString('utf8'), styles);
    formulas += r.formulas;
    if (r.changed) {
      setContent(e, Buffer.from(r.xml, 'utf8'));
      changed = true;
    }
  }
  if (styles.changed) {
    setContent(stylesEntry, Buffer.from(styles.toXml(), 'utf8'));
    changed = true;
  }
  if (changed) {
    const tmp = `${filePath}.${crypto.randomBytes(6).toString('hex')}.lock`;
    await fsp.writeFile(tmp, writeZip(entries));
    await fsp.rename(tmp, filePath);
  }
  return { changed, sheets: sheetPaths.length, formulas };
}

// Lectura y escritura de zip reutilizadas por xlsx-info.mjs y xlsx-filas.mjs.
export { readZip, inflate, setContent, writeZip };
