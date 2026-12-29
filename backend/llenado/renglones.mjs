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
export const numeroSiEs = (x) => (typeof x === 'number' ? x : /^-?[\d.,\s]+$/.test(String(x).trim()) ? aNumero(x) ?? x : x);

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
  const enFila = new Map(); // «hoja|numeral|línea» → filas que ya tienen un dato que cita solo esa línea
  for (const [k, filas] of cuadros)
    for (const [f, xs] of filas) for (const x of xs) if (x.en.length === 1) enFila.set(`${k}|${x.en[0]}`, (enFila.get(`${k}|${x.en[0]}`) ?? new Set()).add(f));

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
      // Tampoco uno que ya está en otra fila del mismo cuadro: los activos de infraestructura y, tras filas vacías, los equipos.
      if ([...(enFila.get(`${k}|${f + delta}`) ?? [])].some((x) => x !== f)) return false;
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

// Palabras con que se reconoce el rótulo de una fila, sin las que no distinguen.
const VACIAS = new Set(['del', 'los', 'las', 'una', 'para', 'por', 'con', 'que', 'frente', 'medida', 'presenta', 'anexo', 'otros', 'otras', 'etc']);
const deRotulo = (t) => new Set(clave(t).split(/[^a-z0-9ñ]+/).filter((w) => w.length >= 3 && !VACIAS.has(w)).map((w) => (w.length > 4 ? w.replace(/(?<=[lrndz])es$|s$/, '') : w)));
/** Parecido de dos rótulos (0 a 1) y qué parte del rótulo del documento está en el de la ficha. */
function parecido(ficha, documento) {
  const comunes = [...documento].filter((w) => ficha.has(w)).length;
  return { j: comunes / (ficha.size + documento.size - comunes || 1), dentro: comunes / (documento.size || 1) };
}
/** El de mayor parecido, si le gana con claridad al segundo. null si no. */
function mejorDe(xs) {
  const o = xs.filter((x) => x.dentro >= 0.75).sort((a, b) => b.j - a.j);
  return o.length && (o.length === 1 || o[0].j - o[1].j >= 0.1) ? o[0] : null;
}

/**
 * Filas de un cuadro con rótulos fijos que el análisis se saltó («D. Informe técnico… | Sí» cuando ya sacó A, B y C).
 * Las filas que sí leyó dicen qué cuadro del documento es y qué celda del renglón va en cada columna. La fila que falta
 * se reconoce por su rótulo o porque el mismo rótulo ya se leyó en la hoja gemela (los costos de la alternativa 1 y
 * los de la 2). El rótulo solo vale si también acierta todas las filas ya leídas y no hay otro parecido.
 * @returns {object[]} datos nuevos
 */
export function completarPorRotulo(esquema, datos, texto, descartados = []) {
  if (!texto || !datos?.length) return [];
  const lineas = String(texto).split(/\r?\n/).map((l) => ({ l, p: plano(l), celdas: celdasDe(l) }));
  const cuadroDe = []; // línea → cuadro del documento: renglones seguidos con las mismas celdas
  lineas.forEach((x, i) => {
    if (x.celdas.length < 2 || letras(x.celdas[0]) < 3) return;
    cuadroDe[i] = i && cuadroDe[i - 1] !== undefined && lineas[i - 1].celdas.length === x.celdas.length ? cuadroDe[i - 1] : i;
  });
  const memo = new Map();
  const lineasDe = (cita) => {
    const k = plano(cita).replace(/…|\.\.\./g, ' ').trim();
    if (letras(k) < 4) return [];
    if (!memo.has(k)) memo.set(k, lineas.flatMap((x, i) => (cuadroDe[i] !== undefined && x.p.includes(` ${k} `) ? [i] : [])));
    return memo.get(k);
  };
  const hay = new Set(datos.map((d) => d.campo));
  const no = new Set(descartados.map((d) => String(d?.campo ?? '')));
  const deFicha = new Map(); // hoja|numeral → fila → col → campo
  for (const c of esquema.campos) {
    if (c.virtual || !Number.isInteger(c.fila) || !Number.isInteger(c.col)) continue;
    const k = `${c.hoja}|${c.seccion}`;
    if (!deFicha.has(k)) deFicha.set(k, new Map());
    if (!deFicha.get(k).has(c.fila)) deFicha.get(k).set(c.fila, new Map());
    deFicha.get(k).get(c.fila).set(c.col, c);
  }
  const porCuadro = new Map(); // hoja|numeral → [{ c, d, en }]
  for (const d of datos) {
    const c = esquema.porId.get(d.campo);
    if (!c || c.virtual || !Number.isInteger(c.fila) || !Number.isInteger(c.col)) continue;
    const k = `${c.hoja}|${c.seccion}`;
    if (!porCuadro.has(k)) porCuadro.set(k, []);
    porCuadro.get(k).push({ c, d, en: lineasDe(d.cita) });
  }

  const leidos = []; // { k, t, filaDe: fila → línea, fija: col → posición }
  for (const [k, xs] of porCuadro) {
    const cuadros = new Set(xs.filter((x) => x.en.length === 1).map((x) => cuadroDe[x.en[0]]));
    for (const t of cuadros) {
      const filaDe = new Map();
      let choca = false;
      const suyos = [];
      for (const x of xs) {
        const en = x.en.filter((i) => cuadroDe[i] === t);
        if (en.length !== 1) continue;
        if (filaDe.has(x.c.fila) && filaDe.get(x.c.fila) !== en[0]) choca = true;
        filaDe.set(x.c.fila, en[0]);
        suyos.push({ ...x, i: en[0] });
      }
      if (choca || filaDe.size < 2 || new Set(filaDe.values()).size !== filaDe.size) continue;
      const deCol = new Map();
      const malas = new Set();
      for (const { c, d, i } of suyos) {
        const pos = lineas[i].celdas.flatMap((x, p) => {
          if (!p || !x || RAYA.test(x)) return [];
          if (iguales(numeroSiEs(x), numeroSiEs(d.valor))) return [p];
          const v = c.validacion ? validar(c, x, lineas[i].l) : null;
          return v?.ok && iguales(v.valor, d.valor) ? [p] : [];
        });
        const quedan = deCol.has(c.col) ? deCol.get(c.col).filter((p) => pos.includes(p)) : pos;
        if (!quedan.length) malas.add(c.col);
        deCol.set(c.col, quedan);
      }
      const fija = new Map([...deCol].filter(([col, p]) => p.length === 1 && !malas.has(col)).map(([col, p]) => [col, p[0]]));
      for (const [col, p] of [...fija]) if ([...fija].some(([o, q]) => o !== col && q === p)) fija.delete(col);
      if (fija.size) leidos.push({ k, t, filaDe, fija });
    }
  }

  const nuevos = [];
  for (const x of leidos) {
    const filas = deFicha.get(x.k);
    const usadas = new Set(x.filaDe.values());
    const renglones = lineas.flatMap((_, i) => (cuadroDe[i] === x.t ? [i] : []));
    const rotuloDe = (f) => deRotulo([...filas.get(f).values()][0].etiqueta ?? '');
    const conColumna = [...filas.keys()].filter((f) => [...x.fija.keys()].some((col) => filas.get(f).has(col)));
    const comparar = (f, i) => parecido(rotuloDe(f), deRotulo(lineas[i].celdas[0]));
    const renglonDe = (f) => mejorDe(renglones.map((i) => ({ i, ...comparar(f, i) })))?.i;
    const filaDe = (i) => mejorDe(conColumna.map((f) => ({ f, ...comparar(f, i) })))?.f;
    const fiable = [...x.filaDe].every(([f, i]) => !conColumna.includes(f) || (renglonDe(f) === i && filaDe(i) === f));
    const nuevas = new Map();
    for (const f of conColumna) {
      if (x.filaDe.has(f) || [...filas.get(f).values()].some((c) => hay.has(c.id) || no.has(c.id) || no.has(c.celda))) continue;
      if (fiable) {
        const i = renglonDe(f);
        if (i !== undefined && !usadas.has(i) && filaDe(i) === f) {
          nuevas.set(f, i);
          continue;
        }
      }
      // La hoja gemela: las mismas filas y rótulos, y al menos dos leídas en las dos con el mismo primer texto.
      const primero = (i) => clave(lineas[i].celdas[0]);
      for (const g of leidos) {
        if (g === x || g.t === x.t || g.k.split('|')[0] === x.k.split('|')[0] || !g.filaDe.has(f)) continue;
        const otra = deFicha.get(g.k);
        const mismas = [...x.filaDe.keys()].filter((r) => g.filaDe.has(r));
        if (mismas.length < 2 || mismas.some((r) => primero(g.filaDe.get(r)) !== primero(x.filaDe.get(r)))) continue;
        if (clave([...otra.get(f).values()][0].etiqueta ?? '') !== clave([...filas.get(f).values()][0].etiqueta ?? '')) continue;
        const en = renglones.filter((i) => primero(i) === primero(g.filaDe.get(f)) && !usadas.has(i));
        if (en.length === 1) nuevas.set(f, en[0]);
      }
    }
    for (const [f, i] of nuevas) {
      if ([...nuevas].some(([o, j]) => o !== f && j === i)) continue;
      const { celdas, l } = lineas[i];
      for (const [col, p] of x.fija) {
        const c = filas.get(f).get(col);
        if (!c || !celdas[p] || RAYA.test(celdas[p])) continue;
        // El primer renglón del cuadro con una sola palabra es su encabezado («Organización | Nombre»), no un dato.
        if (cuadroDe[i - 1] !== x.t && /^\p{L}+$/u.test(celdas[p].trim())) continue;
        const ok = validar(c, celdas[p], l);
        if (!ok.ok) continue;
        hay.add(c.id);
        nuevos.push({ campo: c.id, valor: ok.valor ?? numeroSiEs(celdas[p]), pagina: null, cita: celdas.filter(Boolean).join(' | ').slice(0, 300), nota: 'Tomado del mismo cuadro del documento, del renglón con este rótulo.' });
      }
    }
  }
  return nuevos;
}

const DICE = /^\s*[-•*]?\s*(?:donde\s+)?dice\s*:?\s*(.+)$/i;
const DEBE = /^\s*[-•*]?\s*debe\s+decir\s*:?\s*(.+)$/i;
// En una sola línea: «la dotación dice 60 l/hab/día; debe decir 90 l/hab/día».
const DICE_DEBE = /^(.*?)\bdicen?\s*:?\s*(.+?)[;,.]?\s+(?:y\s+)?deben?\s+decir\s*:?\s*(.+)$/i;
// Sin «dice»: «la longitud de los muros es de 150 ml, no de 140 ml» (los dos con cifra).
const VERBO = '(?:es|son|cuestan?|miden?|tienen?|asciende|suman?|atendi[oó]|atienden?|fue|fueron|recibi[oó])(?:\\s+(?:de|a))?';
const ES_Y_NO = new RegExp(`^(.*?)\\b${VERBO}\\s+([^,;]*\\d[^,;]*?)[,;]?\\s+(?:y\\s+)?no\\s+(?:de\\s+|a\\s+)?([^,;]*\\d[^,;]*?)\\.?\\s*$`, 'i');
// «la temperatura de marzo no es 18.6 °C sino 18.9 °C».
const NO_SINO = new RegExp(`^(.*?)\\bno\\s+${VERBO}\\s+([^;]*\\d[^;]*?),?\\s+sino\\s+(?:de\\s+|a\\s+)?([^,;]*\\d[^,;]*?)\\.?\\s*$`, 'i');
// Lo mismo, y la frase sigue: «… no es S/ 238 600 sino S/ 246 100, y ese es también su monto en el mes 6».
const NO_SINO_COLA = new RegExp(`^(.*?)\\bno\\s+${VERBO}\\s+([^;]*\\d[^;]*?),?\\s+sino\\s+(?:de\\s+|a\\s+)?([^,;]*\\d[^,;]*?)[,;]\\s+(\\D.*)$`, 'i');
// Dos correcciones en una línea: «El costo del muro no es 299 000 sino 312 000; por eso su monto en el mes 7 no es…». Cada una
// va por su lado, y la que dice «su» habla de lo mismo que la primera.
const VARIAS = new RegExp(`\\bno\\s+${VERBO}\\s[^;]*?\\d[^;]*?\\ssino\\s`, 'gi');
const unaPorLinea = (l) => {
  if ((l.match(VARIAS) ?? []).length < 2) return [l];
  const partes = l.split(/;\s+|(?<=\d)\.\s+(?=[A-ZÁÉÍÓÚÑ])/);
  const de = (NO_SINO.exec(partes[0]) ?? NO_SINO_COLA.exec(partes[0]))?.[1]?.trim();
  return partes.map((p, i) => (i && de && /\bsus?\b/i.test(p) ? `${de}, ${p}` : p));
};
// «Se consignó por error S/ 3 460 200 para la rehabilitación: el costo correcto es de S/ 3 640 200».
const NUM = '(?:\\d{1,3}(?:[ \u00a0]\\d{3})+(?:[.,]\\d+)?|\\d[\\d.,]*\\d|\\d)';
const POR_ERROR = new RegExp(`^(.*?\\bpor\\s+error\\b)([^\\d.;]{0,60}${NUM})((?:[^.]|\\.(?=\\d))*?\\b(?:correct[oa]s?|deben?\\s+(?:ser|decir)|sino)\\b)([^.\\d]{0,60}${NUM})`, 'i');
/** Los renglones de un PDF que parten una frase («… el costo correcto / es de S/ 3 640 200. El total…»), juntos y con una oración en cada uno. */
const frasesEnteras = (lineas) => {
  const out = [];
  let partida = false;
  const cerrar = () => partida && out.push(...out.pop().split(/(?<=[\wáéíóúñ%)»])\.\s+(?=[A-ZÁÉÍÓÚÑ«])/));
  for (const l of lineas) {
    const antes = out.at(-1);
    const sigue = antes !== undefined && antes.length >= 70 && !/[|\t]|[.:;]\s*$/.test(antes) && /^(?:[a-záéíóúñ\d«(]|S\/)/.test(l) && !/[|\t]/.test(l);
    if (sigue) out.push(`${out.pop().trimEnd()} ${l.trim()}`);
    else {
      cerrar();
      out.push(l);
    }
    partida = sigue;
  }
  cerrar();
  return out;
};
const PERIODO = /\b(a[ñn]o|mes|bimestre|trimestre|cuatrimestre|semestre|periodo)\s+(\d{1,2})\b/i;
// «… es Alta, no Media»: una opción por otra, sin cifras.
const OPCION_Y_NO = /^(.*?)\b(?:es|son)\s+«?([A-Za-zÁÉÍÓÚÑáéíóúñ][^,;.\d«»]{1,40}?)»?,?\s+(?:y\s+)?no\s+«?([^,;.\d«»]{2,40}?)»?\.?$/i;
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
  const lineas = frasesEnteras(String(texto ?? '').split(/\r?\n/)).flatMap(unaPorLinea);
  const ya = new Set((propios ?? []).map((d) => d.campo));
  const nuevos = [];
  lineas.forEach((l, i) => {
    const dice = DICE.exec(l);
    const j = dice ? [i + 1, i + 2, i + 3].find((n) => DEBE.test(lineas[n] ?? '')) : undefined;
    const alReves = j === undefined ? ES_Y_NO.exec(l) : null;
    const junto = j === undefined ? (DICE_DEBE.exec(l) ?? NO_SINO.exec(l) ?? (alReves && [l, alReves[1], alReves[3], alReves[2]]) ?? NO_SINO_COLA.exec(l)) : null;
    const error = j === undefined && !junto ? POR_ERROR.exec(l) : null;
    if (j === undefined && !junto && !error) return;
    // En una línea, lo que sigue a la corrección («, que corresponde a…») no es parte del valor.
    const [errado, debe] = error ? [error[2], error[4]] : junto ? [junto[2].split(/[,;]\s/)[0], junto[3].split(/[,;]\s|\.\s|\.$/)[0]] : [dice[1], DEBE.exec(lineas[j])[1]];
    const [a, b] = [cifras(errado), cifras(debe)];
    if (a.length !== b.length) return;
    const cambian = a.flatMap((x, n) => (x !== b[n] ? [n] : []));
    if (cambian.length !== 1) return;
    const [mal, bien] = [a[cambian[0]], b[cambian[0]]];
    const tema = palabras(alReves || error ? l : junto ? junto[1] : `${lineas.slice(Math.max(0, i - 2), i).filter((x) => !DEBE.test(x)).join(' ')} ${dice[1]}`);
    const campos = new Map();
    for (const d of ajenos) {
      if (typeof numeroSiEs(d.valor) !== 'number' || numeroSiEs(d.valor) !== mal) continue;
      const c = esquema.porId.get(d.campo);
      const comunes = [...palabras(`${d.cita ?? ''} ${c?.etiqueta ?? ''} ${c?.columna ?? ''}`)].filter((w) => tema.has(w)).length;
      if (c && comunes >= 2) campos.set(c.id, { c, cita: String(d.cita ?? '') });
    }
    // Varios con ese valor: el de la línea que trae la otra cifra de la errata («en 2021 atendió a 31, no a 30»).
    const otras = alReves ? cifras(junto[1]).filter((x) => x >= 100) : [];
    if (campos.size > 1 && otras.length)
      for (const [id, x] of [...campos]) if (!otras.every((n) => x.cita.replace(/\D/g, '').includes(String(n).replace(/\D/g, '')))) campos.delete(id);
    // …o el del periodo que nombra («en la programación financiera, el mes 6 de las aulas no es…»).
    const per = junto && PERIODO.exec(junto[1]);
    if (campos.size > 1 && per) for (const [id, x] of [...campos]) if (clave(x.c.columna ?? '') !== clave(`${per[1]} ${per[2]}`)) campos.delete(id);
    // «El costo de… no es 238 600 sino 246 100, y ese es también su monto en el mes 6»: el del costo y el de ese periodo.
    const columna = (x) => clave(x.c.columna ?? '');
    const cola = junto?.[4] && /\b(?:tambi[eé]n|mism[oa]|igual)\b/i.test(junto[4]) ? PERIODO.exec(junto[4]) : null;
    if (campos.size > 1 && !per && /\bcostos?\b/i.test(junto?.[1] ?? '')) {
      const deCosto = [...campos.values()].filter((x) => /\bcosto/.test(columna(x)));
      const otro = cola ? [...campos.values()].filter((x) => columna(x) === clave(`${cola[1]} ${cola[2]}`)) : [];
      if (deCosto.length === 1 && otro.length <= 1) for (const [id, x] of [...campos]) if (x !== deCosto[0] && x !== otro[0]) campos.delete(id);
      if (deCosto.length === 1 && otro.length === 1) return void [deCosto[0], otro[0]].forEach((x) => corregir(x.c));
    }
    if (campos.size !== 1) return;
    const [{ c }] = campos.values();
    corregir(c);
    function corregir(c) {
      if (ya.has(c.id)) return;
      const ok = validar(c, bien, debe);
      if (ok.ok) nuevos.push({ campo: c.id, valor: ok.valor ?? bien, pagina: null, cita: `DEBE DECIR: ${debe.trim()}`.slice(0, 300), nota: `Corrige el valor ${mal} de otro archivo.`, corrige: mal });
    }
  });
  // «La probabilidad de la baja asistencia es Alta, no Media»: una opción de una lista por otra.
  for (const frase of lineas.flatMap((l) => l.split(/(?<=\.)\s+/))) {
    const m = OPCION_Y_NO.exec(frase.trim());
    if (!m) continue;
    const [tema, bien, mal] = [palabras(m[1]), m[2].trim(), m[3].trim()];
    const campos = new Map();
    for (const d of ajenos) {
      const c = esquema.porId.get(d.campo);
      const lista = c?.validacion?.tipo === 'lista' ? c.validacion.valores ?? [] : [];
      if (clave(String(d.valor ?? '')) !== clave(mal) || !lista.some((x) => clave(x) === clave(bien))) continue;
      const comunes = [...palabras(`${d.cita ?? ''} ${c.etiqueta ?? ''} ${c.columna ?? ''}`)].filter((w) => tema.has(w)).length;
      if (comunes >= 2) campos.set(c.id, { c, comunes });
    }
    const max = Math.max(0, ...[...campos.values()].map((x) => x.comunes));
    const mejores = [...campos.values()].filter((x) => x.comunes === max);
    if (mejores.length !== 1 || ya.has(mejores[0].c.id)) continue;
    const ok = validar(mejores[0].c, bien, frase);
    if (ok.ok) nuevos.push({ campo: mejores[0].c.id, valor: ok.valor ?? bien, pagina: null, cita: frase.trim().slice(0, 300), nota: `Corrige el valor «${mal}» de otro archivo.` });
  }
  return nuevos;
}

/**
 * La errata sin ubicar va en el campo del dato que corrige. Si al ordenar las filas por su nombre ese dato pasó a otra, la
 * errata lo sigue (su archivo no nombra ninguna fila y nadie la movió).
 * @param {Map<string, object[]>} porArchivo
 * @param {{ archivo: string, campo: string, valor: any, cita: string }[]} corregidos
 */
export function erratasConSuDato(porArchivo, corregidos) {
  const cambian = new Map();
  const col = (id) => id.replace(/\d+$/, '');
  const van = new Map(); // archivo → campo → campo nuevo
  for (const { archivo, campo, valor, cita } of corregidos) {
    const ahora = [...porArchivo].filter(([id]) => id !== archivo).flatMap(([, ds]) => ds.filter((d) => d.valor === valor && d.cita === cita && col(d.campo) === col(campo)));
    if (!ahora.length || ahora.some((d) => d.campo === campo) || new Set(ahora.map((d) => d.campo)).size > 1) continue;
    if (!van.has(archivo)) van.set(archivo, new Map());
    van.get(archivo).set(campo, ahora[0].campo);
  }
  for (const [archivo, m] of van) cambian.set(archivo, porArchivo.get(archivo).map((d) => (d.corrige !== undefined && m.has(d.campo) ? { ...d, campo: m.get(d.campo) } : d)));
  return cambian;
}

/**
 * La corrección de una errata puesta también en otro campo: «el número de hogares es 28 140 y no 27 550» va en el campo que
 * tenía 27 550, no además en «Total de la población afectada», que en los otros archivos dice 96 420.
 * Tampoco va en el campo que eligió la IA si `ubicadas` (erratasSinUbicar) ya la puso donde estaba el valor errado: el
 * indicador «sin riego» que la fe de erratas corrige es el segundo del cuadro, no el primero.
 * Y lo mismo si la errata es de otra forma («se consignó por error…»): el costo corregido de la rehabilitación, que ya está
 * en su fila, no va también en la de la ampliación, que en los otros archivos tiene otro costo.
 * Devuelve los datos del archivo que corrige que no se proponen.
 */
export function erratasDeMas(propios, ajenos, ubicadas = []) {
  const fuera = new Set();
  const deOtros = new Map();
  for (const d of ajenos ?? []) deOtros.set(d.campo, [...(deOtros.get(d.campo) ?? []), numeroSiEs(d.valor)]);
  const grupos = new Map();
  for (const d of propios ?? []) if (d.cita) grupos.set(d.cita, [...(grupos.get(d.cita) ?? []), d]);
  for (const [cita, ds] of grupos) {
    const m = ES_Y_NO.exec(cita);
    if (!m) continue;
    const buenos = cifras(m[2]);
    const malos = cifras(m[3]).filter((n) => !buenos.includes(n));
    const corrige = (d) => (deOtros.get(d.campo) ?? []).some((v) => malos.includes(v));
    if (malos.length !== 1 || !(ds.some(corrige) || ubicadas.some((x) => x.corrige === malos[0]))) continue;
    for (const d of ds) if (deOtros.has(d.campo) && !corrige(d)) fuera.add(d);
  }
  for (const u of ubicadas)
    for (const d of propios ?? []) {
      const suyos = deOtros.get(d.campo);
      if (typeof u.corrige === 'number' && d.campo !== u.campo && numeroSiEs(d.valor) === u.valor && suyos?.length && !suyos.some((v) => v === u.corrige || v === u.valor)) fuera.add(d);
    }
  return fuera;
}
