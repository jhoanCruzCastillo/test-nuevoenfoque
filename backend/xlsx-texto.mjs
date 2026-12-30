// Texto de un Excel sin abrirlo con Collabora: una línea por fila, con sus celdas separadas por tabuladores, como el
// que saca adjuntos.mjs. Sirve para las fichas técnicas: pesan varios MB (Collabora necesita mucha memoria para
// convertirlas) y traen decenas de hojas de listas y cálculo que aquí se omiten.
import { abrirLibro, formatosDeCeldas } from './xlsx-celdas.mjs';

const MAX_CELDA = 1500;

const colNum = (letras) => [...letras].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);

/** El valor como se lee en la ficha: fechas y porcentajes con su forma, y los decimales que hacen falta. */
function mostrado(v, formato) {
  if (typeof v !== 'number') return String(v).replace(/\s+/g, ' ').trim().slice(0, MAX_CELDA);
  if (formato === 'fecha' && v > 20000 && v < 80000) {
    const f = new Date(Math.round((v - 25569) * 86400000));
    return `${String(f.getUTCDate()).padStart(2, '0')}/${String(f.getUTCMonth() + 1).padStart(2, '0')}/${f.getUTCFullYear()}`;
  }
  // En una celda con formato de %, 72.1 es 72.1 % mal tecleado (Excel mostraría 7210 %).
  if (formato === 'porcentaje') return `${Number((Math.abs(v) > 10 ? v : v * 100).toFixed(4))}%`;
  return String(Number(v.toFixed(Math.abs(v) >= 1000 ? 2 : Math.abs(v) >= 1 ? 4 : 6)));
}

const PARTIDA = /^\d{1,2}(?:\.\d{1,2}){2,}\.?$/;
/**
 * Quita los renglones de un presupuesto modelo que no se usaron («01.01.10.23 ANCLAJE DE 5/8" · und · 0»): una ficha trae
 * cientos. Dos presupuestos puestos lado a lado se miran por separado.
 */
export function sinPartidasVacias(xs) {
  const orden = [...xs].sort((a, b) => a[0] - b[0]);
  const tramos = [];
  for (const x of orden) {
    if (!tramos.length || PARTIDA.test(x[1])) tramos.push([]);
    tramos.at(-1).push(x);
  }
  return tramos.filter(([primera, ...resto]) => !PARTIDA.test(primera[1]) || resto.some(([, t]) => MONTO.test(t) && Number(t) !== 0)).flat();
}

const MONTO = /^-?\d[\d.,]*$/;
/** Columnas de periodos que nombra un encabezado: tres o más celdas numeradas seguidas («1», «2», «3» · «BIMESTRE 01», «BIMESTRE 02»…). */
function periodosDe(xs) {
  let mejor = [];
  let racha = [];
  let previo = null;
  for (const [col, t] of xs) {
    const m = /^(\D{0,20}?)\s*(\d{1,2}|20\d\d)$/.exec(t.trim());
    const p = m && { rotulo: m[1], n: +m[2] };
    racha = p && previo && p.rotulo === previo.rotulo && p.n === previo.n + 1 ? [...racha, col] : p ? [col] : [];
    previo = p || null;
    if (racha.length > mejor.length) mejor = racha;
  }
  return mejor.length >= 3 ? mejor : null;
}

/**
 * Filas → líneas con tabuladores en las que una celda vacía conserva su sitio: en un cronograma, el monto del periodo 3
 * no puede leerse como el del 1. Bajo un encabezado de periodos, el periodo sin monto lleva una raya (la IA cuenta mal
 * los tabuladores seguidos). Por cada cuadro (filas seguidas) se quitan las columnas que están vacías en todas.
 * @param {[number, [number, string][]][]} filas por orden: [fila, [[columna, texto]…]]
 */
export function enColumnas(filas) {
  const lineas = [];
  let cuadro = [];
  const enPeriodos = (xs) => !!periodos && xs.some((x) => periodos.includes(x[0])) && xs.every((x) => !periodos.includes(x[0]) || MONTO.test(x[1]));
  // Las columnas de periodos del último encabezado: valen también para lo que sigue tras unas filas en blanco, hasta que
  // otro encabezado escribe en ellas.
  let periodos = null;
  const cerrar = () => {
    const usadas = new Set(cuadro.flatMap((xs) => xs.map((x) => x[0])));
    if (periodos && cuadro.some((xs) => enPeriodos(xs))) for (const c of periodos) usadas.add(c);
    const cols = [...usadas].sort((a, b) => a - b);
    for (const xs of cuadro) {
      const de = new Map(xs);
      const nuevos = periodosDe(xs);
      if (nuevos) periodos = nuevos;
      else if (enPeriodos(xs)) for (const c of periodos) if (!de.has(c)) de.set(c, '–');
      if (!nuevos && periodos?.some((c) => de.has(c) && de.get(c) !== '–' && !MONTO.test(de.get(c)))) periodos = null;
      lineas.push(cols.map((c) => de.get(c) ?? '').join('\t').replace(/\t+$/, ''));
    }
    cuadro = [];
  };
  let previa = null;
  for (const [fila, xs] of filas) {
    if (previa !== null && fila > previa + 3) cerrar();
    cuadro.push(xs);
    previa = fila;
  }
  cerrar();
  return lineas;
}

/**
 * @param {string} ruta libro .xlsx/.xlsm
 * @param {string[]} [hojas] solo estas hojas; si no, todas las que están a la vista
 * @returns {Promise<string>}
 */
export async function textoDeLibro(ruta, hojas) {
  const libro = await abrirLibro(ruta);
  const nombres = hojas ?? libro.visibles;
  const formato = await formatosDeCeldas(ruta, nombres);
  const partes = [];
  for (const h of nombres) {
    const m = libro.hoja(h);
    if (!m) continue;
    const filas = new Map(); // fila → [[columna, texto]]
    for (const [celda, v] of m) {
      if (v === '' || v === null || m.oculta(celda)) continue;
      const [, col, fila] = /^([A-Z]+)(\d+)$/.exec(celda);
      const t = mostrado(typeof v === 'number' ? m.mostrado(celda) : v, formato(h, celda));
      if (!t) continue;
      if (!filas.has(+fila)) filas.set(+fila, []);
      filas.get(+fila).push([colNum(col), t]);
    }
    const lineas = enColumnas([...filas].map(([f, xs]) => [f, sinPartidasVacias(xs)]).filter(([, xs]) => xs.length).sort((a, b) => a[0] - b[0]));
    if (lineas.length) partes.push(`## Hoja: ${h}\n${lineas.join('\n')}`);
  }
  return partes.join('\n\n');
}
