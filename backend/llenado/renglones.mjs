// Cuadros del documento leídos a medias. La IA reconoce el renglón pero a veces no copia todas sus celdas, pone una
// lista en una fila que no es la primera, o no sabe a qué celda va una fe de erratas. Con el texto del documento eso
// se completa en código: sin otra llamada a la IA y solo cuando el propio análisis ya dijo qué fila y qué columna son.
import { aNumero, clave, iguales, validar } from './valores.mjs';

// Fila numerada de la ficha («Componente 3»), no «Alternativa 2» ni «Año 5», donde el número dice cuál es.
const NUMERADA = /^(?!.*\b(?:alternativa|a[ñn]o|periodo|mes|bimestre|trimestre|semestre|etapa|fase|nivel|piso|grado|ciclo|edad|zona|grupo)\s+\d+$).*[a-zñáéíóú].*\s\d{1,2}$/i;
const RAYA = /^[\s–—\-_.]*$/;
const letras = (t) => (String(t ?? '').match(/[a-záéíóúñ]/gi) ?? []).length;
const plano = (t) => ` ${clave(String(t ?? '').replace(/[|;\t]+/g, ' '))} `;
const celdasDe = (l) => {
  const sep = l.includes('\t') ? '\t' : l.includes('|') ? '|' : l.includes(';') ? ';' : null;
  return sep ? l.split(sep).map((x) => x.trim()) : [];
};

/** Posiciones del renglón cuya celda dice el valor. */
const posiciones = (celdas, valor) => celdas.flatMap((x, i) => (x && !RAYA.test(x) && iguales(numeroSiEs(x), numeroSiEs(valor)) ? [i] : []));
const numeroSiEs = (x) => (typeof x === 'number' ? x : /^-?[\d.,\s]+$/.test(String(x).trim()) ? aNumero(x) ?? x : x);

/**
 * Celdas que faltan de un renglón de un cuadro. Si al menos dos filas seguidas de la ficha salen de renglones seguidos
 * del documento (misma distancia entre fila y línea) se sabe qué línea es cada fila y qué celda de la línea es cada
 * columna; lo que un renglón trae escrito y el análisis no copió («Colector secundario | ml | 8400 | 205.4», sin el
 * costo) se toma de ahí. No se completa una raya, una celda vacía, una columna que no calza en todas las filas leídas
 * ni un campo que el análisis descartó.
 * @param {object} esquema
 * @param {object[]} datos lo que dio un archivo
 * @param {string|null} texto su texto
 * @param {object[]} descartados lo que el análisis del archivo descartó ({ campo })
 * @returns {object[]} datos nuevos
 */
export function completarRenglones(esquema, datos, texto, descartados = []) {
  if (!texto || !datos?.length) return [];
  const lineas = String(texto).split(/\r?\n/).map((l) => ({ l, p: plano(l), celdas: celdasDe(l) }));
  const hay = new Set(datos.map((d) => d.campo));
  const no = new Set(descartados.map((d) => String(d?.campo ?? '')));
  const cuadros = new Map(); // hoja|numeral → fila → [{ c, d, en: líneas de su cita }]
  const memo = new Map();
  const lineasDe = (cita) => {
    const k = plano(cita).replace(/…|\.\.\./g, ' ').trim();
    if (letras(k) < 4 && (k.match(/\d+/g) ?? []).length < 3) return [];
    if (!memo.has(k)) memo.set(k, lineas.flatMap((x, i) => (x.celdas.length >= 3 && x.p.includes(` ${k} `) ? [i] : [])));
    return memo.get(k);
  };
  for (const d of datos) {
    const c = esquema.porId.get(d.campo);
    if (!c || c.virtual || !Number.isInteger(c.fila) || !Number.isInteger(c.col)) continue;
    const k = `${c.hoja}|${c.seccion}`;
    if (!cuadros.has(k)) cuadros.set(k, new Map());
    const filas = cuadros.get(k);
    filas.set(c.fila, [...(filas.get(c.fila) ?? []), { c, d, en: lineasDe(d.cita) }]);
  }
  const campoEn = new Map(); // hoja|numeral|fila|col → campo
  for (const c of esquema.campos) if (!c.virtual && Number.isInteger(c.fila)) campoEn.set(`${c.hoja}|${c.seccion}|${c.fila}|${c.col}`, c);

  const enCuadro = new Map(); // línea → cuadros (hoja|numeral) con un dato que cita solo esa línea
  for (const [k, filas] of cuadros)
    for (const xs of filas.values()) for (const x of xs) if (x.en.length === 1) enCuadro.set(x.en[0], (enCuadro.get(x.en[0]) ?? new Set()).add(k));

  const nuevos = [];
  const vistos = []; // un tramo por cuadro reconocido: { k, filas, delta, suyas, min, max, deCol, malas }
  for (const [k, filas] of cuadros) {
    const ancla = new Map(); // fila → línea, si todas sus citas que son una sola línea coinciden
    for (const [f, xs] of filas) {
      const unicas = new Set(xs.filter((x) => x.en.length === 1).map((x) => x.en[0]));
      if (unicas.size === 1) ancla.set(f, [...unicas][0]);
    }
    const tramos = new Map(); // línea − fila → filas ancladas
    for (const [f, i] of ancla) tramos.set(i - f, [...(tramos.get(i - f) ?? []), f]);
    for (const [delta, ancladas] of tramos) {
      if (ancladas.length < 2) continue;
      const [min, max] = [Math.min(...ancladas), Math.max(...ancladas)];
      // Las filas del tramo: las ancladas y las vecinas cuya cita también está en la línea que les toca.
      const suyas = [...filas.keys()].filter((f) => f >= min - 1 && f <= max + 1 && (ancla.get(f) === f + delta || (!ancla.has(f) && filas.get(f).some((x) => x.en.includes(f + delta)))));
      const deCol = new Map(); // columna → posiciones posibles de la celda en la línea
      const malas = new Set();
      for (const f of suyas)
        for (const { c, d } of filas.get(f)) {
          const pos = posiciones(lineas[f + delta].celdas, d.valor);
          if (!pos.length) {
            // Un texto puede estar dicho de otra forma (la opción de una lista); un número tiene que estar.
            if (typeof numeroSiEs(d.valor) === 'number') malas.add(c.col);
            continue;
          }
          const antes = deCol.get(c.col);
          const quedan = antes ? antes.filter((p) => pos.includes(p)) : pos;
          if (!quedan.length) malas.add(c.col);
          deCol.set(c.col, quedan);
        }
      vistos.push({ k, filas, delta, suyas, deCol, malas });
    }
  }
  // Una columna que en un cuadro cabe en dos celdas («1 | 468000 | 468000»: costo unitario o costo total) se decide con
  // la misma columna de los otros cuadros de la hoja que salen de renglones con las mismas celdas.
  const nCeldas = (t) => lineas[t.suyas[0] + t.delta].celdas.length;
  const rotuloDe = (t, col) => {
    for (const f of t.suyas) {
      const c = campoEn.get(`${t.k}|${f}|${col}`);
      if (c) return `${c.hoja}|${c.col}|${c.columna ?? ''}`;
    }
    return null;
  };
  for (const t of vistos)
    for (const [col, p] of t.deCol) {
      if (p.length < 2 || t.malas.has(col)) continue;
      let quedan = p;
      for (const o of vistos)
        if (o !== t && !o.malas.has(col) && o.deCol.get(col)?.length && nCeldas(o) === nCeldas(t) && rotuloDe(o, col) === rotuloDe(t, col)) quedan = quedan.filter((x) => o.deCol.get(col).includes(x));
      if (quedan.length) t.deCol.set(col, quedan);
    }

  for (const t of vistos) {
    const { k, filas, delta, deCol, malas } = t;
    const fija = new Map([...deCol].filter(([col, p]) => p.length === 1 && !malas.has(col)).map(([col, p]) => [col, p[0]]));
    // Dos columnas de la ficha no salen de la misma celda del renglón.
    for (const [col, p] of [...fija]) if ([...fija].some(([o, q]) => o !== col && q === p)) fija.delete(col);
    // Columnas en el mismo orden que las celdas; si no, no se entiende el cuadro.
    const orden = [...fija].sort((a, b) => a[0] - b[0]).map(([, p]) => p);
    if (orden.some((p, i) => i && p < orden[i - 1])) continue;
    const suyas = [...t.suyas];
    // Filas numeradas («Componente 1», «Componente 2»…): el renglón de al lado que el análisis se saltó entero es la fila
    // de al lado, si todas sus celdas caben en su columna (el encabezado o un subtotal no caben). Un renglón que el
    // análisis ya puso en otro cuadro de la hoja no se saltó: es de ese cuadro (el otro centro poblado, el otro sistema).
    const cabe = (f) => {
      const celdas = lineas[f + delta]?.celdas ?? [];
      const hoja = k.slice(0, k.lastIndexOf('|') + 1);
      if ([...(enCuadro.get(f + delta) ?? [])].some((o) => o !== k && o.startsWith(hoja))) return false;
      if (filas.has(f) || celdas.length !== nCeldas(t) || fija.size < 3) return false;
      return [...fija].every(([col, p]) => {
        const c = campoEn.get(`${k}|${f}|${col}`);
        return c && NUMERADA.test(String(c.etiqueta ?? '').trim()) && celdas[p] && !RAYA.test(celdas[p]) && !/^\s*(sub)?total/i.test(celdas[p]) && validar(c, celdas[p], lineas[f + delta].l).ok;
      });
    };
    for (let f = Math.min(...t.suyas) - 1; cabe(f); f--) suyas.push(f);
    for (let f = Math.max(...t.suyas) + 1; cabe(f); f++) suyas.push(f);
    for (const f of suyas)
      for (const [col, p] of fija) {
        const c = campoEn.get(`${k}|${f}|${col}`);
        const { l, celdas } = lineas[f + delta];
        const v = celdas[p];
        if (!c || hay.has(c.id) || no.has(c.id) || no.has(c.celda) || !v || RAYA.test(v)) continue;
        const ok = validar(c, v, l);
        if (!ok.ok) continue;
        hay.add(c.id);
        nuevos.push({ campo: c.id, valor: ok.valor ?? numeroSiEs(v), pagina: filas.get(f)?.find((x) => x.d.pagina)?.d.pagina ?? null, cita: celdas.filter(Boolean).join(' | ').slice(0, 300), nota: 'Tomado del mismo renglón del cuadro del documento.' });
      }
  }
  return nuevos;
}

const NUMERADO = /^\W{0,2}(\d{1,2})\s*[).°ª-]/;

/**
 * Una lista del documento («(1) Implementación de…, (2) …») puesta en una columna de filas iguales de la ficha, pero
 * empezando más abajo (la IA siguió contando desde la lista de la columna de al lado): va desde la primera fila.
 * Solo si los números de las citas son 1, 2, 3… en el orden de las filas.
 * @returns {Map<object, string>} dato → campo que le toca
 */
export function listasDesdeArriba(esquema, datos) {
  const columnas = new Map(); // hoja|numeral|col|rótulo → campos en orden de fila
  for (const c of esquema.campos) {
    if (c.virtual || !Number.isInteger(c.fila)) continue;
    const k = `${c.hoja}|${c.seccion}|${c.col}|${c.etiqueta}`;
    columnas.set(k, [...(columnas.get(k) ?? []), c]);
  }
  const va = new Map();
  const porColumna = new Map();
  for (const d of datos ?? []) {
    const c = esquema.porId.get(d.campo);
    const k = c && `${c.hoja}|${c.seccion}|${c.col}|${c.etiqueta}`;
    if (k && (columnas.get(k)?.length ?? 0) >= 3) porColumna.set(k, [...(porColumna.get(k) ?? []), { c, d, n: Number(NUMERADO.exec(String(d.cita ?? '').trim())?.[1] ?? 0) }]);
  }
  for (const [k, xs] of porColumna) {
    const campos = columnas.get(k).sort((a, b) => a.fila - b.fila);
    xs.sort((a, b) => a.c.fila - b.c.fila);
    if (xs.length < 2 || xs.length > campos.length || xs[0].c === campos[0] || xs.some((x, i) => x.n !== i + 1)) continue;
    xs.forEach((x, i) => va.set(x.d, campos[i].id));
  }
  return va;
}

const DICE = /^\s*[-•*]?\s*(?:donde\s+)?dice\s*:?\s*(.+)$/i;
const DEBE = /^\s*[-•*]?\s*debe\s+decir\s*:?\s*(.+)$/i;
// En una sola línea: «la dotación dice 60 l/hab/día; debe decir 90 l/hab/día».
const DICE_DEBE = /^(.*?)\bdicen?\s*:?\s*(.+?)[;,.]?\s+(?:y\s+)?deben?\s+decir\s*:?\s*(.+)$/i;
// Sin «dice»: «la longitud de los muros es de 150 ml, no de 140 ml» (los dos con cifra).
const VERBO = '(?:es|son|cuestan?|miden?|tienen?|asciende|suman?)(?:\\s+(?:de|a))?';
const ES_Y_NO = new RegExp(`^(.*?)\\b${VERBO}\\s+([^,;]*\\d[^,;]*?)[,;]?\\s+(?:y\\s+)?no\\s+(?:de\\s+|a\\s+)?([^,;]*\\d[^,;]*?)\\.?\\s*$`, 'i');
// «la temperatura de marzo no es 18.6 °C sino 18.9 °C».
const NO_SINO = new RegExp(`^(.*?)\\bno\\s+${VERBO}\\s+([^;]*\\d[^;]*?),?\\s+sino\\s+(?:de\\s+|a\\s+)?([^,;]*\\d[^,;]*?)\\.?\\s*$`, 'i');
const cifras = (t) => (String(t).match(/\d{1,3}(?:[  ]\d{3})+(?:[.,]\d+)?|\d[\d.,]*\d|\d/g) ?? []).map((x) => aNumero(x)).filter((x) => x !== null);
const palabras = (t) => new Set(clave(t).split(/[^a-zñ]+/).filter((w) => w.length >= 4 && !/^(dice|debe|decir|archivo|hoja|fila|valor|dato|cuadro|costo|total)$/.test(w)).map((w) => w.replace(/(?<=[lrndz])es$|s$/, '').slice(0, 7)));

/**
 * Fe de erratas «DICE: … 5 600 / DEBE DECIR: … 6 500» cuyo dato la IA no supo ubicar: el valor errado está en un solo
 * campo de los otros archivos, en una línea que comparte al menos dos palabras con la errata, así que la corrección es
 * de ese campo.
 * @param {object} esquema
 * @param {string|null} texto el texto del archivo que corrige
 * @param {object[]} propios los datos que ya dio ese archivo
 * @param {object[]} ajenos los datos de los demás
 * @returns {object[]} datos nuevos del archivo que corrige
 */
export function erratasSinUbicar(esquema, texto, propios, ajenos) {
  const lineas = String(texto ?? '').split(/\r?\n/);
  const ya = new Set((propios ?? []).map((d) => d.campo));
  const nuevos = [];
  lineas.forEach((l, i) => {
    const dice = DICE.exec(l);
    const j = dice ? [i + 1, i + 2, i + 3].find((n) => DEBE.test(lineas[n] ?? '')) : undefined;
    const alReves = j === undefined ? ES_Y_NO.exec(l) : null;
    const junto = j === undefined ? (DICE_DEBE.exec(l) ?? NO_SINO.exec(l) ?? (alReves && [l, alReves[1], alReves[3], alReves[2]])) : null;
    if (j === undefined && !junto) return;
    // En una línea, lo que sigue a la corrección («, que corresponde a…») no es parte del valor.
    const [errado, debe] = junto ? [junto[2].split(/[,;]\s/)[0], junto[3].split(/[,;]\s|\.\s|\.$/)[0]] : [dice[1], DEBE.exec(lineas[j])[1]];
    const [a, b] = [cifras(errado), cifras(debe)];
    if (a.length !== b.length) return;
    const cambian = a.flatMap((x, n) => (x !== b[n] ? [n] : []));
    if (cambian.length !== 1) return;
    const [mal, bien] = [a[cambian[0]], b[cambian[0]]];
    const tema = palabras(junto ? junto[1] : `${lineas.slice(Math.max(0, i - 2), i).filter((x) => !DEBE.test(x)).join(' ')} ${dice[1]}`);
    const campos = new Map();
    for (const d of ajenos) {
      if (typeof numeroSiEs(d.valor) !== 'number' || numeroSiEs(d.valor) !== mal) continue;
      const c = esquema.porId.get(d.campo);
      const comunes = [...palabras(`${d.cita ?? ''} ${c?.etiqueta ?? ''} ${c?.columna ?? ''}`)].filter((w) => tema.has(w)).length;
      if (c && comunes >= 2) campos.set(c.id, c);
    }
    if (campos.size !== 1) return;
    const [c] = campos.values();
    if (ya.has(c.id)) return;
    const ok = validar(c, bien, debe);
    if (ok.ok) nuevos.push({ campo: c.id, valor: ok.valor ?? bien, pagina: null, cita: `DEBE DECIR: ${debe.trim()}`.slice(0, 300), nota: `Corrige el valor ${mal} de otro archivo.` });
  });
  return nuevos;
}
