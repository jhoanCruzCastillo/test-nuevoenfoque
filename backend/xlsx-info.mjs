// Datos de un libro .xlsx/.xlsm sin abrirlo entero: solo se descomprime xl/workbook.xml.
import fsp from 'node:fs/promises';
import { inflate, readZip } from './xlsx-lock.mjs';

const ENTIDADES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const desescapar = (s) =>
  s.replace(/&(#x[\da-f]+|#\d+|\w+);/gi, (m, e) =>
    e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : Number(e.slice(1))) : (ENTIDADES[e] ?? m),
  );

/** Nombres de las hojas, en orden. */
export async function sheetNames(filePath) {
  const entries = readZip(await fsp.readFile(filePath));
  const wb = entries.find((e) => e.name === 'xl/workbook.xml');
  if (!wb) throw new Error('no parece un libro de Excel (.xlsx)');
  const xml = inflate(wb).toString('utf8');
  return [...xml.matchAll(/<sheet\b[^>]*\bname="([^"]*)"/g)].map((m) => desescapar(m[1]));
}
