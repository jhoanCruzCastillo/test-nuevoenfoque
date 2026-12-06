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
 * al analizarlos (ver adjuntos.mjs). 2: tablas con las celdas vacías en su columna.
 */
export const VERSION_TEXTO_PDF = 2;

/** @returns {Promise<{ texto: string, paginas: number }>} */
export async function textoPdf(ruta) {
  const pdf = await abrir(ruta);
  const partes = [];
  try {
    for (let n = 1; n <= pdf.numPages; n++) {
      const pagina = await pdf.getPage(n);
      const { items } = await pagina.getTextContent();
      partes.push(`--- Página ${n} ---\n${lineasDe(items).join('\n')}`);
      pagina.cleanup();
    }
  } finally {
    await pdf.destroy();
  }
  return { texto: partes.join('\n\n'), paginas: pdf.numPages };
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
