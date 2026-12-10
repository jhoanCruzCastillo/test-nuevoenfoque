// Fórmulas que el formato oficial olvidó poner en alguna celda.
//
// Hay formatos con una fila (o columna) de fórmulas copiadas a la que le falta la fórmula en una o varias
// celdas. En la FTE EBR del MINEDU, la fila «Intangibles» del cronograma de metas físicas (16.3) tiene la
// fórmula en todos los periodos menos en el 5, el 6 y el 7 (I867, K867, L867). Esas celdas quedan vacías y
// editables, así que parecen datos que hay que llenar a mano; y aunque se llene el cronograma financiero,
// en esos periodos no aparece nada y el total del 16.3 no cuadra.
//
// Se reconocen sin saber de ninguna ficha. Una celda es un hueco de fórmula si:
//   - está vacía (sin valor ni fórmula);
//   - en su misma línea (fila o columna), la celda con fórmula de cada lado tiene la misma fórmula
//     copiada (la de una, movida, es la de la otra), con referencias que se mueven en esa dirección;
//   - en la línea vecina más cercana de la misma tabla, esa posición sí tiene su fórmula. La vecina es de
//     la misma tabla si lleva la misma fórmula copiada también de una línea a otra (la de la vecina,
//     movida a esta línea, es la de esta). Así no cuentan como huecos una columna que el formato deja
//     vacía en todas las filas (una columna angosta, una combinada), ni las filas de datos que hay entre
//     dos subtotales de una misma columna (al lado, otra columna tiene una fórmula en cada fila, pero es
//     otra fórmula).
// La fórmula que falta es la de la celda de la izquierda (o de arriba), movida hasta el hueco.
//
// La plantilla pone esas fórmulas en su ficha en blanco al cargarse, y el servidor en cada ficha antes de
// abrirla, solo donde la celda sigue vacía: lo que el usuario haya escrito no se toca. Esas celdas dejan
// de ser campos: no se piden, la IA no las llena y la revisión no las exige.
// Sin dependencias: solo zlib de Node, con el lector/escritor de zip de xlsx-lock.mjs.
import crypto from 'node:crypto';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import { libroDe, trasladar } from './xlsx-celdas.mjs';
import { hojasDe } from './xlsx-filas.mjs';
import { inflate, readZip, setContent, writeZip } from './xlsx-lock.mjs';

/** Hasta cuántas líneas se busca una vecina de la misma tabla. */
const VECINAS = 6;

const colNum = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const colLetras = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};
const posicion = (celda) => {
  const m = /^([A-Z]+)(\d+)$/.exec(celda);
  return m ? { fila: Number(m[2]), col: colNum(m[1]) } : null;
};

/**
 * Huecos de fórmula de una hoja.
 * @param {Map<string, any> & { formulas: Set<string>, formula: (c: string) => string | undefined }} m hoja leída con libroDe/abrirLibro
 * @returns {{ celda: string, fila: number, col: number, formula: string }[]} ordenados por fila y columna
 */
export function huecosDeFormula(m) {
  const en = new Map(); // "fila:col" → fórmula
  for (const celda of m.formulas ?? []) {
    const f = m.formula(celda);
    const p = posicion(celda);
    if (f && p) en.set(`${p.fila}:${p.col}`, f);
  }
  const huecos = new Map();
  // Las dos direcciones: a lo largo de una fila (la línea es la fila, la posición la columna) y de una columna.
  for (const eje of ['fila', 'columna']) {
    const enLinea = (linea, pos) => en.get(eje === 'fila' ? `${linea}:${pos}` : `${pos}:${linea}`);
    const mover = (f, n) => (eje === 'fila' ? trasladar(f, 0, n) : trasladar(f, n, 0));
    const cruzar = (f, n) => (eje === 'fila' ? trasladar(f, n, 0) : trasladar(f, 0, n)); // a otra línea
    const celdaDe = (linea, pos) => (eje === 'fila' ? `${colLetras(pos)}${linea}` : `${colLetras(linea)}${pos}`);
    const lineas = new Map(); // línea → posiciones con fórmula
    for (const k of en.keys()) {
      const [fila, col] = k.split(':').map(Number);
      const [linea, pos] = eje === 'fila' ? [fila, col] : [col, fila];
      if (!lineas.has(linea)) lineas.set(linea, []);
      lineas.get(linea).push(pos);
    }
    for (const [linea, posiciones] of lineas) {
      posiciones.sort((a, b) => a - b);
      for (let i = 0; i + 1 < posiciones.length; i++) {
        const a = posiciones[i];
        const b = posiciones[i + 1];
        if (b - a < 2) continue;
        const fa = enLinea(linea, a);
        // La misma fórmula copiada de a hasta b, con referencias que se mueven en esta dirección.
        if (mover(fa, 1) === fa || mover(fa, b - a) !== enLinea(linea, b)) continue;
        // La línea vecina más cercana de la misma tabla (con la misma fórmula, copiada de una línea a otra y
        // a lo largo de la línea entre a y b) dice qué posiciones la llevan.
        let vecina = null;
        for (let d = 1; d <= VECINAS && !vecina; d++) {
          for (const l2 of [linea - d, linea + d]) {
            const ga = enLinea(l2, a);
            if (ga && cruzar(ga, linea - l2) === fa && mover(ga, b - a) === enLinea(l2, b)) {
              vecina = { linea: l2, ga };
              break;
            }
          }
        }
        if (!vecina) continue;
        for (let q = a + 1; q < b; q++) {
          const celda = celdaDe(linea, q);
          if (m.has(celda) || huecos.has(celda)) continue; // tiene valor (o ya se encontró)
          if (enLinea(vecina.linea, q) !== mover(vecina.ga, q - a)) continue; // en la vecina tampoco va fórmula
          huecos.set(celda, { celda, ...posicion(celda), formula: mover(fa, q - a) });
        }
      }
    }
  }
  return [...huecos.values()].sort((x, y) => x.fila - y.fila || x.col - y.col);
}

/**
 * Huecos de fórmula de varias hojas de un libro.
 * @param {Buffer} buf libro .xlsx/.xlsm
 * @param {string[]} hojas nombres de las hojas
 * @returns {Map<string, ReturnType<typeof huecosDeFormula>>} hoja → huecos (solo las que tienen alguno)
 */
export function formulasFaltantes(buf, hojas) {
  const libro = libroDe(buf);
  const out = new Map();
  for (const hoja of hojas) {
    const m = libro.hoja(hoja);
    const h = m ? huecosDeFormula(m) : [];
    if (h.length) out.set(hoja, h);
  }
  return out;
}

const escaparXml = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/**
 * Escribe fórmulas en celdas vacías del libro. Una celda que ya tiene un valor o una fórmula no se toca.
 * La fórmula nueva va sin resultado guardado: Calc la calcula al abrir el libro (probado con Collabora).
 * @param {Buffer} buf libro .xlsx/.xlsm
 * @param {{ hoja: string, celda: string, formula: string }[]} pedidos fórmulas sin el "="
 * @returns {{ buf: Buffer | null, celdas: string[] }} el libro nuevo (null si no cambió) y las celdas escritas ("Hoja!I867")
 */
export function ponerFormulas(buf, pedidos) {
  if (!pedidos?.length) return { buf: null, celdas: [] };
  const entries = readZip(buf);
  const hojas = hojasDe(
    entries,
    pedidos.map((p) => p.hoja),
  );
  const escritas = [];
  for (const [nombre, { entry }] of hojas) {
    let xml = inflate(entry).toString('utf8');
    let cambio = false;
    for (const p of pedidos.filter((x) => x.hoja === nombre)) {
      const pos = posicion(p.celda);
      if (!pos) continue;
      const nueva = (attrs) => `<c${attrs.replace(/\s+t="[^"]*"/, '')} t="str"><f>${escaparXml(p.formula)}</f><v></v></c>`;
      const celdaRe = new RegExp(`<c\\b((?=[^>]*\\br="${p.celda}")[^>]*?)(?:\\/>|>([\\s\\S]*?)<\\/c>)`);
      const m = celdaRe.exec(xml);
      if (m) {
        const cuerpo = m[2] ?? '';
        // Con fórmula, o con un valor escrito: no se toca.
        if (/<f\b/.test(cuerpo) || /<v>[^<]+<\/v>/.test(cuerpo) || /<is>/.test(cuerpo)) continue;
        xml = xml.slice(0, m.index) + nueva(m[1]) + xml.slice(m.index + m[0].length);
      } else {
        // La celda no está en el XML: va dentro de su fila, en orden de columna (si la fila no existe, se omite).
        const filaRe = new RegExp(`<row\\b(?=[^>]*\\br="${pos.fila}")[^>]*?(?:\\/>|>([\\s\\S]*?)<\\/row>)`);
        const f = filaRe.exec(xml);
        if (!f || f[0].endsWith('/>')) continue;
        const inicio = f.index + f[0].indexOf('>') + 1;
        let antes = inicio;
        for (const c of (f[1] ?? '').matchAll(/<c\b[^>]*\br="([A-Z]+)\d+"[^>]*?(?:\/>|>[\s\S]*?<\/c>)/g)) {
          if (colNum(c[1]) > pos.col) break;
          antes = inicio + c.index + c[0].length;
        }
        xml = xml.slice(0, antes) + nueva(` r="${p.celda}"`) + xml.slice(antes);
      }
      cambio = true;
      escritas.push(`${nombre}!${p.celda}`);
    }
    if (cambio) setContent(entry, Buffer.from(xml, 'utf8'));
  }
  if (!escritas.length) return { buf: null, celdas: [] };
  // Excel no calcula al abrir una fórmula sin resultado guardado salvo que el libro se lo pida.
  const wb = entries.find((e) => e.name === 'xl/workbook.xml');
  if (wb) {
    let x = inflate(wb).toString('utf8');
    if (/<calcPr\b/.test(x)) {
      x = x.replace(/<calcPr\b([^>]*?)(\/?)>/, (todo, attrs, cierre) =>
        /\bfullCalcOnLoad=/.test(attrs) ? todo.replace(/fullCalcOnLoad="[^"]*"/, 'fullCalcOnLoad="1"') : `<calcPr${attrs} fullCalcOnLoad="1"${cierre}>`,
      );
    } else x = x.replace(/<\/workbook>/, '<calcPr fullCalcOnLoad="1"/></workbook>');
    setContent(wb, Buffer.from(x, 'utf8'));
  }
  return { buf: writeZip(entries), celdas: escritas };
}

/** `ponerFormulas` sobre un archivo en disco (escritura atómica). Devuelve las celdas escritas. */
export async function ponerFormulasEn(filePath, pedidos) {
  if (!pedidos?.length) return [];
  const r = ponerFormulas(await fsp.readFile(filePath), pedidos);
  if (!r.buf) return [];
  const tmp = `${filePath}.${crypto.randomBytes(6).toString('hex')}.formulas`;
  await fsp.writeFile(tmp, r.buf);
  await fsp.rename(tmp, filePath);
  return r.celdas;
}

/** Igual que `ponerFormulasEn`, síncrono (para preparar la ficha en blanco al cargar las plantillas). */
export function ponerFormulasEnSync(filePath, pedidos) {
  if (!pedidos?.length) return [];
  const r = ponerFormulas(fs.readFileSync(filePath), pedidos);
  if (!r.buf) return [];
  const tmp = `${filePath}.${crypto.randomBytes(6).toString('hex')}.formulas`;
  fs.writeFileSync(tmp, r.buf);
  fs.renameSync(tmp, filePath);
  return r.celdas;
}
