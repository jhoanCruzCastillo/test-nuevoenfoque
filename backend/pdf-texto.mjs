// Texto e imágenes de un PDF con pdf.js (JavaScript puro, sin dependencias nativas).
//
// Texto: las líneas se arman por la posición vertical de cada trozo; cada página va con su número
// ("--- Página N ---") para que la IA pueda citarla.
//
// Imágenes: un PDF con texto puede traer datos que solo están en una imagen (una tabla escaneada, una
// partida registral, una captura de pantalla). Se sacan las imágenes que ocupan una parte apreciable de
// la página (no logos ni firmas) y se guardan como PNG para que la IA las vea junto al texto.
import fsp from 'node:fs/promises';
import zlib from 'node:zlib';
import { getDocument, OPS } from 'pdfjs-dist/legacy/build/pdf.mjs';

const abrir = async (ruta) =>
  getDocument({ data: new Uint8Array(await fsp.readFile(ruta)), useSystemFonts: false, isEvalSupported: false, verbosity: 0 }).promise;

/**
 * Sube cuando cambia cómo se arma el texto: los PDF leídos con una versión anterior se vuelven a leer
 * al analizarlos (ver adjuntos.mjs). 2: tablas con las celdas vacías en su columna. 3: tablas con bordes leídas
 * por sus líneas dibujadas (celdas de varios renglones).
 */
export const VERSION_TEXTO_PDF = 3;

/**
 * La última columna de un cuadro ancho parte sus montos en dos renglones («… | 58 200 | 142» y debajo «000», o la celda
 * entera debajo): sin unirlos, 142 000 se lee 142. Solo si el resto de la fila son montos con miles separados por espacio.
 */
export function cifrasEnteras(texto) {
  const lineas = texto.split('\n');
  const out = [];
  for (const l of lineas) {
    const previa = out.at(-1) ?? '';
    const resto = l.trim();
    if (/^\d{1,3}(?: \d{3})*$/.test(resto) && previa.includes('|')) {
      const celdas = previa.split('|').map((c) => c.trim());
      const ultima = celdas.pop();
      const conMiles = celdas.filter((c) => /^\d{1,3}(?: \d{3})+$/.test(c)).length;
      if (conMiles >= 3 && (ultima === '' ? resto.includes(' ') : /^\d{1,3}$/.test(ultima) && /^\d{3}(?: \d{3})*$/.test(resto))) {
        out[out.length - 1] = `${previa.trimEnd()} ${resto}`;
        continue;
      }
    }
    out.push(l);
  }
  return out.join('\n');
}

/** @returns {Promise<{ texto: string, paginas: number }>} */
export async function textoPdf(ruta) {
  const pdf = await abrir(ruta);
  const partes = [];
  try {
    for (let n = 1; n <= pdf.numPages; n++) {
      const pagina = await pdf.getPage(n);
      const { items } = await pagina.getTextContent();
      partes.push(`--- Página ${n} ---\n${lineasConTablas(items, await tablasDibujadas(pagina)).join('\n')}`);
      pagina.cleanup();
    }
  } finally {
    await pdf.destroy();
  }
  return { texto: cifrasEnteras(partes.join('\n\n')), paginas: pdf.numPages };
}

/**
 * Líneas de texto de una página. Cada línea es una lista de celdas (trozos de texto separados) unidas
 * con " | ". En una tabla, las filas con celdas vacías se completan para que cada valor quede en la
 * columna de su encabezado: "Medicina general | X |  |  | X" en vez de "Medicina general | X | X", que
 * no dice a qué columnas corresponden las X (cuadros de marcar, matrices de servicios, puntajes…).
 */
function lineasDe(items) {
  /** @type {{ y: number, celdas: { s: string, x0: number, x1: number }[] }[]} */
  const filas = [];
  let fila = null;
  let pegar = false; // el trozo anterior terminaba en espacio: el siguiente sigue en la misma celda
  for (const it of items) {
    if (!('str' in it)) continue;
    const iy = Math.round(it.transform[5]);
    if (fila && Math.abs(iy - fila.y) > 2) fila = null;
    const x0 = it.transform[4];
    const x1 = x0 + (it.width ?? 0);
    if (it.str.trim()) {
      // La fila nace con su primer texto: los trozos en blanco (fines de línea vacíos) no cortan una tabla.
      if (!fila) {
        fila = { y: iy, celdas: [] };
        filas.push(fila);
        pegar = false;
      }
      const ultima = fila.celdas.at(-1);
      if (ultima && pegar && x0 - ultima.x1 < 1) {
        ultima.s += it.str;
        ultima.x1 = x1;
      } else fila.celdas.push({ s: it.str, x0, x1 });
      pegar = /\S$/.test(it.str) === false;
    } else pegar = false;
    if (it.hasEOL) fila = null;
  }

  const texto = (f) => f.celdas.map((c) => c.s.trim()).join(' | ');
  const out = [];
  // Bloques de filas seguidas con 2 o más celdas: posibles tablas.
  for (let i = 0; i < filas.length; ) {
    if (filas[i].celdas.length < 2) {
      out.push(texto(filas[i]));
      i++;
      continue;
    }
    let j = i + 1;
    while (j < filas.length && filas[j].celdas.length >= 2) j++;
    out.push(...alinearTabla(filas.slice(i, j), texto));
    i = j;
  }
  return out.filter(Boolean);
}

/**
 * Filas seguidas de varias celdas (una o más tablas). El encabezado vigente es la última fila con al menos
 * 3 celdas y tantas o más que el anterior (si el encabezado ocupa dos líneas, vale la más completa). Cada
 * celda de una fila más corta va a la columna cuyo tramo horizontal contiene su centro; los límites entre
 * columnas son el punto medio entre el final de un encabezado y el inicio del siguiente, así que sirve
 * igual para celdas alineadas a la izquierda que centradas.
 */
function alinearTabla(filas, texto) {
  let cab = null;
  let limites = [];
  return filas.map((f) => {
    const n = f.celdas.length;
    if (!cab || n >= cab.celdas.length) {
      if (n >= 3) {
        cab = f;
        limites = f.celdas.slice(1).map((c, k) => (f.celdas[k].x1 + c.x0) / 2);
      }
      return texto(f);
    }
    const cols = Array.from({ length: cab.celdas.length }, () => []);
    let calza = true;
    for (const c of f.celdas) {
      const centro = (c.x0 + c.x1) / 2;
      let k = 0;
      while (k < limites.length && centro >= limites[k]) k++;
      cols[k].push(c.s.trim());
      // La celda tiene que estar alineada con su encabezado: mismo borde izquierdo, mismo centro o mismo
      // borde derecho (texto a la izquierda, centrado o números a la derecha).
      const h = cab.celdas[k];
      const tol = 4;
      if (
        Math.abs(c.x0 - h.x0) > tol &&
        Math.abs(c.x1 - h.x1) > tol &&
        Math.abs(centro - (h.x0 + h.x1) / 2) > Math.max(tol, (h.x1 - h.x0) / 2)
      )
        calza = false;
    }
    // Dos celdas en una columna o celdas que no calzan con los encabezados: no es una fila de esta tabla
    // (empieza otra, con otras columnas). Se deja como estaba.
    if (!calza || cols.some((c) => c.length > 1)) {
      cab = null;
      return texto(f);
    }
    return cols.map((c) => c[0] ?? '').join(' | ');
  });
}

// --- Tablas con bordes ------------------------------------------------------------------------------

const TOL = 2; // puntos: dos líneas más juntas que esto son el mismo borde
const MAX_CELDA = 900; // letras: más que esto en una celda es un marco de página o un diseño, no una tabla

/**
 * Tablas dibujadas con bordes en la página: por cada una, sus límites de columnas (xs, de izquierda a derecha) y
 * de filas (ys, de arriba abajo) y sus bordes, para saber qué celdas están combinadas. Con ellas, una celda de
 * varios renglones es una sola celda y una vacía no corre a las demás.
 */
async function tablasDibujadas(pagina) {
  const h = []; // horizontales: { p: y, a: x0, b: x1 }
  const v = []; // verticales:   { p: x, a: y0, b: y1 }
  const linea = (x0, y0, x1, y1) => {
    if (Math.abs(y0 - y1) <= 1 && Math.abs(x0 - x1) > TOL) h.push({ p: (y0 + y1) / 2, a: Math.min(x0, x1), b: Math.max(x0, x1) });
    else if (Math.abs(x0 - x1) <= 1 && Math.abs(y0 - y1) > TOL) v.push({ p: (x0 + x1) / 2, a: Math.min(y0, y1), b: Math.max(y0, y1) });
  };
  const ops = await pagina.getOperatorList();
  const TRAZA = new Set([OPS.stroke, OPS.closeStroke, OPS.fillStroke, OPS.eoFillStroke, OPS.closeFillStroke, OPS.closeEOFillStroke]);
  const RELLENA = new Set([OPS.fill, OPS.eoFill]);
  let ctm = [1, 0, 0, 1, 0, 0];
  const pila = [];
  const punto = (x, y) => [ctm[0] * x + ctm[2] * y + ctm[4], ctm[1] * x + ctm[3] * y + ctm[5]];
  for (let i = 0; i < ops.fnArray.length; i++) {
    const f = ops.fnArray[i];
    const a = ops.argsArray[i];
    if (f === OPS.save) pila.push(ctm);
    else if (f === OPS.restore) ctm = pila.pop() ?? ctm;
    else if (f === OPS.transform) ctm = mul(ctm, a);
    else if (f === OPS.constructPath) {
      const pinta = ops.fnArray[i + 1];
      const traza = TRAZA.has(pinta);
      if (!traza && !RELLENA.has(pinta)) continue; // recortes
      const [pasos, c] = a;
      let k = 0;
      let actual = null;
      for (const op of pasos) {
        if (op === OPS.moveTo) actual = punto(c[k++], c[k++]);
        else if (op === OPS.lineTo) {
          const sig = punto(c[k++], c[k++]);
          if (traza && actual) linea(...actual, ...sig);
          actual = sig;
        } else if (op === OPS.rectangle) {
          const [x, y, w, t] = [c[k++], c[k++], c[k++], c[k++]];
          const [x0, y0] = punto(x, y);
          const [x1, y1] = punto(x + w, y + t);
          // Word dibuja los bordes como rectángulos muy delgados rellenos; un relleno ancho es un fondo.
          if (Math.abs(y1 - y0) <= TOL) linea(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2);
          else if (Math.abs(x1 - x0) <= TOL) linea((x0 + x1) / 2, y0, (x0 + x1) / 2, y1);
          else if (traza) {
            linea(x0, y0, x1, y0);
            linea(x0, y1, x1, y1);
            linea(x0, y0, x0, y1);
            linea(x1, y0, x1, y1);
          }
          actual = [x0, y0];
        } else if (op === OPS.curveTo) k += 6;
        else if (op === OPS.curveTo2 || op === OPS.curveTo3) k += 4;
      }
    }
  }
  if (h.length + v.length > 6000) return []; // un plano, no una tabla

  // Tablas: grupos de líneas que se tocan.
  const grupo = Array.from({ length: h.length + v.length }, (_, i) => i);
  const raiz = (i) => {
    while (grupo[i] !== i) i = grupo[i] = grupo[grupo[i]];
    return i;
  };
  h.forEach((x, i) => {
    v.forEach((y, j) => {
      if (y.p >= x.a - TOL && y.p <= x.b + TOL && x.p >= y.a - TOL && x.p <= y.b + TOL) grupo[raiz(i)] = raiz(h.length + j);
    });
  });
  const grupos = new Map();
  [...h, ...v].forEach((l, i) => {
    const r = raiz(i);
    if (!grupos.has(r)) grupos.set(r, { h: [], v: [] });
    grupos.get(r)[i < h.length ? 'h' : 'v'].push(l);
  });
  const limites = (ls) => {
    const out = [];
    for (const p of ls.map((l) => l.p).sort((a, b) => a - b)) if (!out.length || p - out.at(-1) > TOL) out.push(p);
    return out;
  };
  return [...grupos.values()]
    .map((g) => ({ xs: limites(g.v), ys: limites(g.h).reverse(), h: g.h, v: g.v }))
    .filter((t) => t.xs.length >= 3 && t.ys.length >= 3);
}

/** Filas de una tabla dibujada con el texto que cae en ella, o null si no parece una tabla de datos. */
function filasDeTabla(tabla, items) {
  const { xs, ys } = tabla;
  const nc = xs.length - 1;
  const nf = ys.length - 1;
  const cubre = (ls, p, en) => ls.some((l) => Math.abs(l.p - p) <= TOL && l.a <= en && l.b >= en);
  // Cada casilla de la cuadrícula apunta a la primera de su celda (combinada si no hay borde entre ellas).
  const celda = Array.from({ length: nf }, (_, f) => Array.from({ length: nc }, (_, c) => [f, c]));
  for (let f = 0; f < nf; f++)
    for (let c = 0; c < nc; c++) {
      const y = (ys[f] + ys[f + 1]) / 2;
      const x = (xs[c] + xs[c + 1]) / 2;
      if (c && !cubre(tabla.v, xs[c], y)) celda[f][c] = celda[f][c - 1];
      else if (f && !cubre(tabla.h, ys[f], x)) celda[f][c] = celda[f - 1][c];
    }
  const textos = Array.from({ length: nf }, () => Array.from({ length: nc }, () => []));
  for (const it of items) {
    const x = it.transform[4] + (it.width ?? 0) / 2;
    const y = it.transform[5] + (it.height ?? 0) * 0.3;
    let c = 0;
    while (c < nc - 1 && x > xs[c + 1]) c++;
    let f = 0;
    while (f < nf - 1 && y < ys[f + 1]) f++;
    const [f0, c0] = celda[f][c];
    textos[f0][c0].push(it);
  }
  const unir = (its) => {
    let s = '';
    let ant = null;
    for (const it of its) {
      const pegado = ant && Math.abs(ant.transform[5] - it.transform[5]) <= 2 && it.transform[4] - (ant.transform[4] + (ant.width ?? 0)) < 1;
      s += (s && !pegado ? ' ' : '') + it.str;
      ant = it;
    }
    return s.replace(/\s+/g, ' ').trim();
  };
  const filas = textos.map((f) => f.map(unir));
  if (filas.some((f) => f.some((c) => c.length > MAX_CELDA))) return null;
  // Con una sola columna escrita es un recuadro, no una tabla.
  if (!filas.some((f) => f.filter(Boolean).length >= 2)) return null;
  return filas.filter((f) => f.some(Boolean)).map((f) => f.join(' | '));
}

/** Líneas de la página: las tablas con bordes, por sus celdas; lo demás, por la posición de cada trozo. */
function lineasConTablas(items, tablas) {
  const dentro = (t, it) => {
    const x = it.transform[4] + (it.width ?? 0) / 2;
    const y = it.transform[5] + (it.height ?? 0) * 0.3;
    return x >= t.xs[0] && x <= t.xs.at(-1) && y <= t.ys[0] && y >= t.ys.at(-1);
  };
  const de = new Map(); // trozo → tabla
  const leidas = new Map(); // tabla → filas
  // Las más chicas primero: una tabla dentro de un marco es suya, no del marco.
  const area = (t) => (t.xs.at(-1) - t.xs[0]) * (t.ys[0] - t.ys.at(-1));
  for (const t of [...tablas].sort((a, b) => area(a) - area(b))) {
    const suyos = items.filter((it) => 'str' in it && it.str.trim() && !de.has(it) && dentro(t, it));
    if (!suyos.length || suyos.some((it) => Math.abs(it.transform[1]) > 0.01)) continue; // texto girado
    const filas = filasDeTabla(t, suyos);
    if (!filas) continue;
    leidas.set(t, filas);
    for (const it of suyos) de.set(it, t);
  }
  const out = [];
  const puestas = new Set();
  let sueltos = [];
  for (const it of items) {
    const t = de.get(it);
    if (!t) {
      sueltos.push(it);
      continue;
    }
    if (puestas.has(t)) continue;
    puestas.add(t);
    out.push(...lineasDe(sueltos), ...leidas.get(t));
    sueltos = [];
  }
  out.push(...lineasDe(sueltos));
  return out;
}

// --- Imágenes -------------------------------------------------------------------------------------

const MIN_AREA = 0.05; // fracción de la página: menos es un logo, un sello o una firma
const MIN_LADO = 200; // píxeles del lado menor
const MAX_LADO = 1600; // se reduce lo que pase de esto (la IA no necesita más para leer)
const MAX_IMAGENES = 12; // por documento

const mul = (m, n) => [
  m[0] * n[0] + m[2] * n[1],
  m[1] * n[0] + m[3] * n[1],
  m[0] * n[2] + m[2] * n[3],
  m[1] * n[2] + m[3] * n[3],
  m[0] * n[4] + m[2] * n[5] + m[4],
  m[1] * n[4] + m[3] * n[5] + m[5],
];

// PNG mínimo (RGB de 8 bits) con zlib de Node.
const CRC = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});
function crc32(buf) {
  let c = 0xffffffff;
  for (const b of buf) c = CRC[(c ^ b) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function trozo(tipo, datos) {
  const largo = Buffer.alloc(4);
  largo.writeUInt32BE(datos.length);
  const td = Buffer.concat([Buffer.from(tipo, 'ascii'), datos]);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(td));
  return Buffer.concat([largo, td, crc]);
}
function png(ancho, alto, rgb) {
  const filas = Buffer.alloc((ancho * 3 + 1) * alto);
  for (let y = 0; y < alto; y++) rgb.copy(filas, y * (ancho * 3 + 1) + 1, y * ancho * 3, (y + 1) * ancho * 3);
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(ancho, 0);
  ihdr.writeUInt32BE(alto, 4);
  ihdr[8] = 8; // bits por canal
  ihdr[9] = 2; // RGB
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    trozo('IHDR', ihdr),
    trozo('IDAT', zlib.deflateSync(filas, { level: 6 })),
    trozo('IEND', Buffer.alloc(0)),
  ]);
}

/** Imagen de pdf.js ({ width, height, kind, data }) → RGB de 8 bits, reducida a MAX_LADO. */
function aRgb(img) {
  const { width: w, height: h, kind, data } = img;
  const pixel = (x, y) => {
    if (kind === 1) {
      // 1 bit por píxel, filas alineadas a byte; 1 = blanco
      const fila = (w + 7) >> 3;
      const v = (data[y * fila + (x >> 3)] >> (7 - (x & 7))) & 1 ? 255 : 0;
      return [v, v, v];
    }
    const paso = kind === 3 ? 4 : 3;
    const i = (y * w + x) * paso;
    return [data[i], data[i + 1], data[i + 2]];
  };
  const escala = Math.min(1, MAX_LADO / Math.max(w, h));
  const W = Math.max(1, Math.round(w * escala));
  const H = Math.max(1, Math.round(h * escala));
  const out = Buffer.alloc(W * H * 3);
  for (let y = 0; y < H; y++) {
    const sy = Math.min(h - 1, Math.floor(y / escala));
    for (let x = 0; x < W; x++) {
      const [r, g, b] = pixel(Math.min(w - 1, Math.floor(x / escala)), sy);
      const o = (y * W + x) * 3;
      out[o] = r;
      out[o + 1] = g;
      out[o + 2] = b;
    }
  }
  return { ancho: W, alto: H, rgb: out };
}

/**
 * Guarda como PNG las imágenes grandes del PDF (`${base}.p<pág>-<n>.png`).
 * @returns {Promise<Array<{ pagina: number, ruta: string, area: number }>>}
 */
export async function imagenesPdf(ruta, base) {
  const pdf = await abrir(ruta);
  const salida = [];
  try {
    for (let n = 1; n <= pdf.numPages && salida.length < MAX_IMAGENES; n++) {
      const pagina = await pdf.getPage(n);
      const vp = pagina.getViewport({ scale: 1 });
      const ops = await pagina.getOperatorList();
      let ctm = [1, 0, 0, 1, 0, 0];
      const pila = [];
      let k = 0;
      for (let i = 0; i < ops.fnArray.length && salida.length < MAX_IMAGENES; i++) {
        const f = ops.fnArray[i];
        const a = ops.argsArray[i];
        if (f === OPS.save) pila.push(ctm);
        else if (f === OPS.restore) ctm = pila.pop() ?? ctm;
        else if (f === OPS.transform) ctm = mul(ctm, a);
        else if (f === OPS.paintImageXObject) {
          // La imagen ocupa el cuadrado unidad transformado por la matriz actual.
          const area = Math.abs(ctm[0] * ctm[3] - ctm[1] * ctm[2]) / (vp.width * vp.height);
          if (area < MIN_AREA) continue;
          const id = a[0];
          const objs = id.startsWith('g_') ? pagina.commonObjs : pagina.objs;
          const img = await new Promise((r) => objs.get(id, r));
          if (!img?.data || Math.min(img.width, img.height) < MIN_LADO) continue;
          const { ancho, alto, rgb } = aRgb(img);
          const destino = `${base}.p${n}-${++k}.png`;
          await fsp.writeFile(destino, png(ancho, alto, rgb));
          salida.push({ pagina: n, ruta: destino, area: Math.round(area * 100) / 100 });
        }
      }
      pagina.cleanup();
    }
  } finally {
    await pdf.destroy();
  }
  return salida;
}
