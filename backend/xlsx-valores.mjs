// Escribe valores en celdas de una hoja de un .xlsx sin abrir el libro entero (la usa formato7a.mjs).
//
// Solo cambia el contenido: la celda conserva su estilo. Si un texto no cabe, su fila crece (nunca se achica). A las fórmulas del libro se les quita el resultado
// guardado, que era el de antes de escribir; Calc y Excel lo calculan al abrir.
// Sin dependencias: el lector/escritor de zip es el de xlsx-lock.mjs.
import { hojasDe } from './xlsx-filas.mjs';
import { inflate, readZip, setContent, writeZip } from './xlsx-lock.mjs';

const escaparXml = (s) =>
  s
    // Los caracteres de control no son XML válido: un texto pegado puede traerlos.
    // eslint-disable-next-line no-control-regex
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g, '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

const PUNTOS_POR_LINEA = 18; // el alto de una fila de una línea en los formatos, con algo de margen
const ALTO_MAXIMO = 409; // el de Excel
const columna = (letras) => [...letras].reduce((n, l) => n * 26 + l.charCodeAt(0) - 64, 0);

/** Líneas que ocupa un texto en un ancho dado (en caracteres), partiendo por palabras como las hojas de cálculo. */
function lineas(texto, ancho) {
  let total = 0;
  for (const parrafo of String(texto).split(/\r?\n/)) {
    let usado = 0;
    total += 1;
    for (const palabra of parrafo.split(/\s+/)) {
      if (usado && usado + 1 + palabra.length > ancho) {
        total += 1;
        usado = 0;
      }
      total += Math.max(0, Math.ceil(palabra.length / ancho) - 1);
      usado += (usado ? 1 : 0) + palabra.length;
    }
  }
  return total;
}

/** Sube el alto de las filas donde no caben los textos escritos (solo en celdas que ajustan el texto). */
function ajustarAltos(xml, estilos, valores) {
  const xfs = [...(/<cellXfs\b[^>]*>([\s\S]*?)<\/cellXfs>/.exec(estilos)?.[1] ?? '').matchAll(/<xf\b[^>]*?(?:\/>|>[\s\S]*?<\/xf>)/g)].map((m) => /wrapText="(?:1|true)"/.test(m[0]));
  const anchos = [...xml.matchAll(/<col\b[^>]*>/g)].map(([c]) => ['min', 'max', 'width'].map((a) => Number(new RegExp(`\\b${a}="([^"]+)"`).exec(c)?.[1])));
  const ancho = (n) => anchos.find(([a, b]) => n >= a && n <= b)?.[2] ?? 11;
  const porDefecto = Number(/defaultRowHeight="([^"]+)"/.exec(xml)?.[1] ?? 15);
  const altos = new Map([...xml.matchAll(/<row\b[^>]*>/g)].map(([r]) => [Number(/\br="(\d+)"/.exec(r)[1]), Number(/\bht="([^"]+)"/.exec(r)?.[1] ?? porDefecto)]));
  const uniones = new Map([...xml.matchAll(/<mergeCell\b[^>]*ref="(([A-Z]+)(\d+)):([A-Z]+)(\d+)"/g)].map((m) => [m[1], [columna(m[4]), Number(m[5])]]));
  const nuevos = new Map();
  for (const [, attrs] of xml.matchAll(/<c\b([^>]*?)\/?>/g)) {
    const [, ref, letras, f] = /\br="(([A-Z]+)(\d+))"/.exec(attrs) ?? [];
    const v = valores.get(ref);
    if (typeof v !== 'string' || !v || !xfs[Number(/\bs="(\d+)"/.exec(attrs)?.[1] ?? 0)]) continue;
    const [c1, f1] = [columna(letras), Number(f)];
    const [c2, f2] = uniones.get(ref) ?? [c1, f1];
    let w = 0;
    let h = 0;
    for (let c = c1; c <= c2; c++) w += ancho(c);
    for (let r = f1; r <= f2; r++) h += nuevos.get(r) ?? altos.get(r) ?? porDefecto;
    const falta = lineas(v, Math.max(1, w * 0.87)) * PUNTOS_POR_LINEA + 2 - h;
    if (falta > 0) nuevos.set(f2, Math.min(ALTO_MAXIMO, Math.ceil((nuevos.get(f2) ?? altos.get(f2) ?? porDefecto) + falta)));
  }
  return xml.replace(/<row\b([^>]*?)(\/?)>/g, (todo, a, fin) => {
    const alto = nuevos.get(Number(/\br="(\d+)"/.exec(a)[1]));
    return alto ? `<row${a.replace(/\s+(?:ht|customHeight)="[^"]*"/g, '')} ht="${alto}" customHeight="1"${fin}>` : todo;
  });
}

/**
 * @param {Buffer} buf libro .xlsx
 * @param {string} hoja nombre de la hoja
 * @param {Map<string, string|number|null>} valores celda ("C11") → valor; null la deja vacía
 * @returns {Buffer} el libro nuevo. Lanza un error si falta la hoja o alguna celda, o si la celda tiene fórmula.
 */
export function ponerValores(buf, hoja, valores) {
  const entries = readZip(buf);
  const parte = hojasDe(entries, [hoja]).get(hoja);
  if (!parte) throw new Error(`el libro no tiene la hoja "${hoja}"`);
  const faltan = new Set(valores.keys());
  const xml = inflate(parte.entry)
    .toString('utf8')
    .replace(/<c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g, (todo, attrs, cuerpo = '') => {
      const ref = /\br="([A-Z]+\d+)"/.exec(attrs)?.[1];
      const base = attrs.replace(/\s+t="[^"]*"/, '');
      if (/<f\b/.test(cuerpo)) {
        if (valores.has(ref)) throw new Error(`la celda ${ref} tiene una fórmula`);
        const f = /<f\b[^>]*?(?:\/>|>[\s\S]*?<\/f>)/.exec(cuerpo)[0];
        return `<c${base} t="str">${f}<v></v></c>`;
      }
      if (!valores.has(ref)) return todo;
      faltan.delete(ref);
      const v = valores.get(ref);
      if (v === null || v === undefined || v === '') return `<c${base}/>`;
      if (typeof v === 'number') {
        if (!Number.isFinite(v)) throw new Error(`el valor de ${ref} no es un número válido`);
        return `<c${base}><v>${v}</v></c>`;
      }
      return `<c${base} t="inlineStr"><is><t xml:space="preserve">${escaparXml(String(v))}</t></is></c>`;
    });
  if (faltan.size) throw new Error(`la hoja no tiene las celdas ${[...faltan].slice(0, 5).join(', ')}`);
  const estilos = entries.find((e) => e.name === 'xl/styles.xml');
  setContent(parte.entry, Buffer.from(ajustarAltos(xml, estilos ? inflate(estilos).toString('utf8') : '', valores), 'utf8'));
  const wb = entries.find((e) => e.name === 'xl/workbook.xml');
  let x = inflate(wb).toString('utf8');
  if (/<calcPr\b/.test(x)) x = x.replace(/<calcPr\b([^>]*?)(\/?)>/, (_t, a, c) => `<calcPr${a.replace(/\s*fullCalcOnLoad="[^"]*"/, '')} fullCalcOnLoad="1"${c}>`);
  else x = x.replace(/<\/workbook>/, '<calcPr fullCalcOnLoad="1"/></workbook>');
  setContent(wb, Buffer.from(x, 'utf8'));
  return writeZip(entries);
}
