// Archivos que el usuario le pasa a la IA (PDF, imágenes, Excel, Word, texto…), por cada Excel abierto.
//
//   storage/adjuntos/<idExcel>/index.json     lista de adjuntos
//   storage/adjuntos/<idExcel>/<id>.<ext>     archivo original
//   storage/adjuntos/<idExcel>/<id>.txt       texto extraído (PDF, Word, Excel, presentaciones), si se pudo
//   storage/adjuntos/<idExcel>/<id>.pdf       copia en PDF de una presentación (la que se lee)
//   storage/adjuntos/<idExcel>/<id>.p<N>-<k>.png imágenes grandes de un PDF con texto (página N)
//   storage/adjuntos/<idExcel>/<id>.datos.json datos para la ficha que la IA extrajo del archivo
//
// Imágenes y texto plano no se convierten: la IA los lee tal cual. Los PDF se pasan a texto con pdf.js
// (si son escaneados y no tienen texto, la IA los abre como imagen; si tienen texto, sus imágenes grandes
// —tablas escaneadas, partidas, capturas— se guardan aparte como PNG y la IA las ve junto al texto). Word y
// Excel se pasan a texto con Collabora (el mismo servicio del editor), y de los Word se sacan también sus
// imágenes grandes (un cuadro pegado como captura); las presentaciones, Collabora las pasa a PDF y se leen
// como un PDF (cada página es una diapositiva). Cuando un archivo queda listo se avisa a
// `alListo` (el análisis para llenar la ficha).
import crypto from 'node:crypto';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import { pipeline } from 'node:stream/promises';
import { VERSION_TEXTO_PDF, imagenesPdf, textoPdf } from './pdf-texto.mjs';

// Extensión → { tipo de contenido, cómo lo lee la IA }.
//   directo: la IA lo lee tal cual (PDF, imágenes, texto plano)
//   texto:   se convierte a texto (pdf: con pdf.js; el resto con Collabora, en el formato indicado)
//   aPdf:    Collabora lo pasa primero a PDF y se lee como un PDF (texto por página e imágenes grandes).
//            Para las presentaciones: Collabora no las exporta a texto (responde 500) y en el PDF quedan
//            las tablas en columnas y las imágenes de cada diapositiva (un cronograma, una foto, un plano).
//   imagenes: el texto sale del documento y, además, sus imágenes grandes se sacan de una copia en PDF
//            (que luego se borra). Para Word: un cuadro pegado como captura no está en el texto.
const TIPOS = {
  pdf: { mime: 'application/pdf', lectura: 'texto', salida: 'pdf', clase: 'pdf' },
  png: { mime: 'image/png', lectura: 'directo', clase: 'imagen' },
  jpg: { mime: 'image/jpeg', lectura: 'directo', clase: 'imagen' },
  jpeg: { mime: 'image/jpeg', lectura: 'directo', clase: 'imagen' },
  gif: { mime: 'image/gif', lectura: 'directo', clase: 'imagen' },
  webp: { mime: 'image/webp', lectura: 'directo', clase: 'imagen' },
  txt: { mime: 'text/plain; charset=utf-8', lectura: 'directo', clase: 'texto' },
  md: { mime: 'text/markdown; charset=utf-8', lectura: 'directo', clase: 'texto' },
  csv: { mime: 'text/csv; charset=utf-8', lectura: 'directo', clase: 'hoja' },
  json: { mime: 'application/json', lectura: 'directo', clase: 'texto' },
  xlsx: { mime: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', lectura: 'texto', salida: 'html', clase: 'hoja' },
  xlsm: { mime: 'application/vnd.ms-excel.sheet.macroEnabled.12', lectura: 'texto', salida: 'html', clase: 'hoja' },
  xls: { mime: 'application/vnd.ms-excel', lectura: 'texto', salida: 'html', clase: 'hoja' },
  ods: { mime: 'application/vnd.oasis.opendocument.spreadsheet', lectura: 'texto', salida: 'html', clase: 'hoja' },
  docx: { mime: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', lectura: 'texto', salida: 'txt', clase: 'documento', imagenes: true },
  doc: { mime: 'application/msword', lectura: 'texto', salida: 'txt', clase: 'documento', imagenes: true },
  odt: { mime: 'application/vnd.oasis.opendocument.text', lectura: 'texto', salida: 'txt', clase: 'documento', imagenes: true },
  rtf: { mime: 'application/rtf', lectura: 'texto', salida: 'txt', clase: 'documento', imagenes: true },
  pptx: { mime: 'application/vnd.openxmlformats-officedocument.presentationml.presentation', lectura: 'texto', salida: 'pdf', aPdf: true, clase: 'documento' },
  ppt: { mime: 'application/vnd.ms-powerpoint', lectura: 'texto', salida: 'pdf', aPdf: true, clase: 'documento' },
  odp: { mime: 'application/vnd.oasis.opendocument.presentation', lectura: 'texto', salida: 'pdf', aPdf: true, clase: 'documento' },
};

export const EXTENSIONES_ADJUNTOS = Object.keys(TIPOS);

// Una ficha técnica completa pasa de lo que se le manda a la IA de un documento cualquiera (la de limpieza pública,
// 240 000 caracteres), y de ella salen casi todos los datos de un Formato 7A.
const MAX_FICHA = 260_000;

const nuevoId = () => crypto.randomBytes(9).toString('base64url');

/**
 * rename con reintentos: en Windows falla con EPERM/EBUSY/EACCES si otro proceso (antivirus, indexador
 * o una lectura en curso) tiene el destino abierto un instante. Pasa al subir muchos archivos a la vez.
 */
async function renombrar(de, a, intentos = 8) {
  for (let i = 0; ; i++) {
    try {
      return await fsp.rename(de, a);
    } catch (e) {
      if (i >= intentos || !['EPERM', 'EBUSY', 'EACCES'].includes(e.code)) throw e;
      await new Promise((r) => setTimeout(r, 25 * 2 ** Math.min(i, 5)));
    }
  }
}

/**
 * Versión del armado de texto de las hojas de cálculo. 2: una línea por fila (antes cada celda quedaba en su
 * propia línea, porque el HTML de Collabora trae saltos entre celdas, y la IA perdía qué valor iba con qué
 * fila en las tablas anchas: población por edades, oferta por servicio). Las leídas antes se releen.
 */
export const VERSION_TEXTO_HOJA = 2;

/**
 * Tabla HTML de Collabora → texto con tabuladores: una línea por fila (las celdas de una fila separadas por
 * tabuladores; una celda combinada deja los tabuladores de las columnas que ocupa) y cada hoja con su título.
 */
export function htmlATexto(html) {
  const sinMarcas = (t) =>
    t
      .replace(/<[^>]+>/g, '')
      .replace(/&nbsp;/g, ' ')
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&quot;/g, '"')
      .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
      .replace(/&amp;/g, '&');
  const celda = (atributos, contenido) => {
    const texto = sinMarcas(contenido.replace(/<br\s*\/?>|<\/p>/gi, ' ')).replace(/\s+/g, ' ').trim().replace(/\t/g, ' ');
    const span = Number(/\bcolspan\s*=\s*"?(\d+)/i.exec(atributos)?.[1] ?? 1);
    return texto + '\t'.repeat(Math.max(1, Math.min(span, 50)));
  };
  return (
    html
      .replace(/<(script|style)[\s\S]*?<\/\1>/gi, '')
      // Los saltos y sangrías del código HTML no son del contenido: si se quedan, parten cada fila en líneas.
      .replace(/\s+/g, ' ')
      .replace(/<(td|th)\b([^>]*)>([\s\S]*?)<\/\1>/gi, (_, _t, atr, cont) => celda(atr, cont))
      .replace(/<h\d[^>]*>/gi, '\n## ')
      .replace(/<\/(tr|p|div|h\d|table)>|<br\s*\/?>/gi, '\n')
      .replace(/<[^>]+>/g, '')
      .split('\n')
      .map((l) => sinMarcas(l).replace(/ *\t */g, '\t').replace(/[ \t]+$/, '').replace(/^ +/, ''))
      .join('\n')
      .replace(/\n{3,}/g, '\n\n')
      .trim()
  );
}

export class Adjuntos {
  /**
   * @param {{ dir: string, collaboraUrl: string, maxMb: number, maxPorArchivo: number }} opciones
   */
  constructor({ dir, collaboraUrl, maxMb, maxPorArchivo }) {
    /** @type {((idExcel: string, rec: any) => void) | null} se llama cuando un archivo queda listo */
    this.alListo = null;
    /**
     * @type {((idExcel: string) => any) | null} estado del análisis con que queda un archivo al estar listo
     * (p. ej. «en cola»). Va en la misma escritura que el «listo»: así la lista nunca muestra un archivo
     * leído pero sin análisis, que la pantalla tomaría por uno que falló.
     */
    this.analisisInicial = null;
    /**
     * @type {((idExcel: string, rec: any) => Promise<string | null>) | null} texto de un Excel que se sabe leer sin
     * Collabora (la ficha técnica de un Formato 7A); null = convertirlo como los demás
     */
    this.textoPropio = null;
    this.dir = dir;
    this.collaboraUrl = collaboraUrl;
    this.maxMb = maxMb;
    this.maxPorArchivo = maxPorArchivo;
    this.colas = new Map(); // idExcel -> cadena de escrituras del índice
  }

  carpeta(idExcel) {
    return path.join(this.dir, idExcel);
  }

  static tipo(ext) {
    return TIPOS[ext] ?? null;
  }

  async listar(idExcel) {
    try {
      return JSON.parse(await fsp.readFile(path.join(this.carpeta(idExcel), 'index.json'), 'utf8'));
    } catch {
      return [];
    }
  }

  async buscar(idExcel, id) {
    return (await this.listar(idExcel)).find((a) => a.id === id) ?? null;
  }

  ruta(idExcel, a) {
    return path.join(this.carpeta(idExcel), `${a.id}.${a.ext}`);
  }

  /** El PDF que se lee: el propio archivo o, si se convirtió (presentaciones), la copia en PDF. */
  rutaPdf(idExcel, a) {
    return a.pdf ? path.join(this.carpeta(idExcel), a.pdf) : a.ext === 'pdf' ? this.ruta(idExcel, a) : null;
  }

  /** Lo que la IA abre si lee el archivo tal cual (lectura "directo"): la copia en PDF si la hay. */
  rutaDirecta(idExcel, a) {
    return a.pdf ? path.join(this.carpeta(idExcel), a.pdf) : this.ruta(idExcel, a);
  }

  /** Collabora pasa el archivo a PDF; queda junto al original como <id>.pdf. */
  async convertirAPdf(idExcel, rec) {
    const fd = new FormData();
    fd.append('data', await fs.openAsBlob(this.ruta(idExcel, rec)), `${rec.id}.${rec.ext}`);
    const res = await fetch(`${this.collaboraUrl}/cool/convert-to/pdf`, { method: 'POST', body: fd, signal: AbortSignal.timeout(180_000) });
    if (!res.ok) throw new Error(`Collabora respondió ${res.status} al pasarlo a PDF`);
    const archivo = `${rec.id}.pdf`;
    const destino = path.join(this.carpeta(idExcel), archivo);
    await fsp.writeFile(destino + '.part', Buffer.from(await res.arrayBuffer()));
    await renombrar(destino + '.part', destino);
    return archivo;
  }

  rutaTexto(idExcel, a) {
    return a.texto ? path.join(this.carpeta(idExcel), `${a.id}.txt`) : null;
  }

  /** Dónde está el texto de un adjunto: el que se extrajo o, si el archivo ya es texto (txt, csv), él mismo. */
  rutaLectura(idExcel, a) {
    return this.rutaTexto(idExcel, a) ?? (a.clase === 'texto' || a.ext === 'csv' ? this.ruta(idExcel, a) : null);
  }

  /** Datos públicos de un adjunto. */
  static publico(a) {
    const { id, nombre, ext, tamano, creado, clase, lectura, estado, error, origen, analisis, ficha } = a;
    return { id, nombre, ext, tamano, creado, clase, lectura, estado, error: error ?? null, origen: origen ?? 'archivos', analisis: analisis ?? null, ...(ficha ? { ficha } : {}) };
  }

  /** Modifica el índice de un Excel, una escritura a la vez. */
  async cambiar(idExcel, fn) {
    const previa = this.colas.get(idExcel) ?? Promise.resolve();
    const tarea = previa.then(async () => {
      const lista = await this.listar(idExcel);
      const resultado = await fn(lista);
      await fsp.mkdir(this.carpeta(idExcel), { recursive: true });
      const p = path.join(this.carpeta(idExcel), 'index.json');
      await fsp.writeFile(p + '.tmp', JSON.stringify(lista, null, 1));
      await renombrar(p + '.tmp', p);
      return resultado;
    });
    this.colas.set(idExcel, tarea.catch(() => {}));
    return tarea;
  }

  /**
   * Guarda un archivo que llega en streaming. Devuelve el registro, o lanza un error con `status`.
   * La extracción de texto sigue en segundo plano (estado "procesando" → "listo" | "error").
   */
  async agregar(idExcel, nombre, stream, origen = 'archivos', extra = {}) {
    let truncado = false;
    stream.on('limit', () => (truncado = true)); // busboy: superó el tamaño máximo
    const ext = path.extname(nombre).slice(1).toLowerCase();
    const tipo = TIPOS[ext];
    if (!tipo) {
      stream.resume();
      throw Object.assign(new Error(`Formato no admitido (.${ext}). Admitidos: ${EXTENSIONES_ADJUNTOS.join(', ')}`), { status: 415 });
    }
    if (!extra.rol && (await this.listar(idExcel)).length >= this.maxPorArchivo) {
      stream.resume();
      throw Object.assign(new Error(`Máximo ${this.maxPorArchivo} archivos por ficha`), { status: 409 });
    }
    const id = nuevoId();
    await fsp.mkdir(this.carpeta(idExcel), { recursive: true });
    const destino = path.join(this.carpeta(idExcel), `${id}.${ext}`);
    await pipeline(stream, fs.createWriteStream(destino + '.part'));
    if (truncado) {
      await fsp.rm(destino + '.part', { force: true });
      throw Object.assign(new Error(`El archivo supera ${this.maxMb} MB`), { status: 413 });
    }
    await fsp.rename(destino + '.part', destino);
    const { size } = await fsp.stat(destino);
    const rec = {
      id,
      nombre,
      ext,
      tamano: size,
      creado: new Date().toISOString(),
      clase: tipo.clase,
      lectura: tipo.lectura,
      estado: tipo.lectura === 'texto' ? 'procesando' : 'listo',
      texto: false,
      origen: origen === 'chat' ? 'chat' : 'archivos', // por dónde se subió
      ...extra, // la ficha de origen de un Formato 7A (ver ficha-origen.mjs)
    };
    if (rec.estado === 'listo') this.conAnalisis(idExcel, rec);
    await this.cambiar(idExcel, (lista) => lista.push(rec));
    if (tipo.lectura === 'texto') this.extraer(idExcel, rec, tipo).catch(() => {});
    else this.alListo?.(idExcel, rec);
    return rec;
  }

  /**
   * Vuelve a leer un archivo cuya lectura falló (estado "error"): se extrae el texto de nuevo y, si sale, se
   * analiza como uno recién subido. Devuelve false si el archivo no está en error.
   */
  async releer(idExcel, id) {
    const a = await this.cambiar(idExcel, (lista) => {
      const x = lista.find((r) => r.id === id);
      if (!x || x.estado !== 'error') return null;
      Object.assign(x, { estado: 'procesando', error: null });
      return x;
    });
    if (!a) return false;
    const tipo = Adjuntos.tipo(a.ext);
    if (tipo?.lectura === 'texto') this.extraer(idExcel, a, tipo).catch(() => {});
    else {
      const listo = await this.cambiar(idExcel, (lista) => {
        const x = lista.find((r) => r.id === id);
        if (x) this.conAnalisis(idExcel, Object.assign(x, { estado: 'listo' }));
        return x;
      });
      if (listo) this.alListo?.(idExcel, listo);
    }
    return true;
  }

  async extraer(idExcel, rec, tipo, intento = 1) {
    const t0 = Date.now();
    let cambio;
    try {
      if (tipo.salida === 'pdf') {
        const pdf = tipo.aPdf ? await this.convertirAPdf(idExcel, rec) : null;
        const leido = pdf ? { ...rec, pdf } : rec;
        const { texto: crudo, paginas } = await textoPdf(this.rutaPdf(idExcel, leido));
        // En una presentación cada página del PDF es una diapositiva: se avisa, y la IA cita ese número.
        const texto = pdf ? `[Presentación pasada a PDF: cada página es una diapositiva.]\n\n${crudo}` : crudo;
        // Menos de ~80 letras por página: PDF escaneado (o diapositivas que son solo imágenes). La IA lo abre
        // como imagen (una presentación, en su copia en PDF).
        if (crudo.replace(/--- Página \d+ ---|\s/g, '').length < 80 * paginas) {
          cambio = { estado: 'listo', lectura: 'directo', texto: false, ...(pdf ? { pdf } : {}) };
          console.log(`[adjuntos] ${rec.nombre}: ${pdf ? 'presentación casi sin texto' : 'PDF sin texto (escaneado)'}, la IA lo leerá como imagen`);
        } else {
          await fsp.writeFile(path.join(this.carpeta(idExcel), `${rec.id}.txt`), texto);
          const imagenes = await this.imagenes(idExcel, leido);
          cambio = { estado: 'listo', texto: true, imagenes, versionTexto: VERSION_TEXTO_PDF, ...(pdf ? { pdf } : {}) };
          console.log(
            `[adjuntos] ${rec.nombre}: ${pdf ? `pasado a PDF, ${paginas} diapositivas` : `${paginas} páginas`}, ${texto.length} caracteres de texto` +
              `${imagenes.length ? `, ${imagenes.length} imágenes (págs. ${[...new Set(imagenes.map((i) => i.pagina))].join(', ')})` : ''} (${Date.now() - t0} ms)`,
          );
        }
      } else {
        const texto = await this.textoDeHoja(idExcel, rec, tipo);
        if (!texto) throw new Error('el archivo no tiene texto');
        await fsp.writeFile(path.join(this.carpeta(idExcel), `${rec.id}.txt`), texto);
        const imagenes = tipo.imagenes ? await this.imagenesDeDocumento(idExcel, rec) : null;
        cambio = { estado: 'listo', texto: true, ...(imagenes ? { imagenes } : {}), ...(tipo.salida === 'html' ? { versionTexto: VERSION_TEXTO_HOJA } : {}) };
        console.log(
          `[adjuntos] ${rec.nombre}: ${texto.length} caracteres de texto` +
            `${imagenes?.length ? `, ${imagenes.length} imágenes (págs. ${[...new Set(imagenes.map((i) => i.pagina))].join(', ')})` : ''} (${Date.now() - t0} ms)`,
        );
      }
    } catch (e) {
      // Una falla del conversor suele ser pasajera (Collabora ocupado o reiniciándose): se intenta otra vez.
      if (intento < 2) {
        console.warn(`[adjuntos] ${rec.nombre}: ${e.message}; se vuelve a leer en 5 s`);
        await new Promise((r) => setTimeout(r, 5000));
        return this.extraer(idExcel, rec, tipo, intento + 1);
      }
      cambio = { estado: 'error', error: `No se pudo leer el contenido: ${e.message}` };
      console.warn(`[adjuntos] ${rec.nombre}:`, e.message);
    }
    const a = await this.cambiar(idExcel, (lista) => {
      const a = lista.find((x) => x.id === rec.id);
      if (a) Object.assign(a, cambio);
      if (a?.estado === 'listo') this.conAnalisis(idExcel, a);
      return a;
    });
    if (a?.estado === 'listo') this.alListo?.(idExcel, a);
  }

  /** Le pone a un archivo recién leído el estado inicial de su análisis (ver `analisisInicial`). */
  conAnalisis(idExcel, rec) {
    const analisis = this.analisisInicial?.(idExcel, rec);
    if (analisis) rec.analisis = analisis;
    return rec;
  }

  /** Texto de un archivo que Collabora convierte (hoja de cálculo → HTML → texto; Word → texto). */
  async textoDeHoja(idExcel, rec, tipo) {
    const propio = await this.textoPropio?.(idExcel, rec);
    if (propio) return propio;
    const fd = new FormData();
    fd.append('data', await fs.openAsBlob(this.ruta(idExcel, rec)), `${rec.id}.${rec.ext}`);
    const res = await fetch(`${this.collaboraUrl}/cool/convert-to/${tipo.salida}`, {
      method: 'POST',
      body: fd,
      signal: AbortSignal.timeout(180_000),
    });
    if (!res.ok) throw new Error(`Collabora respondió ${res.status}`);
    const crudo = await res.text();
    return tipo.salida === 'html' ? htmlATexto(crudo) : crudo.trim();
  }

  /** Imágenes grandes de un PDF con texto, guardadas como PNG: [{ pagina, archivo }]. Si falla, ninguna. */
  async imagenes(idExcel, rec) {
    try {
      const lista = await imagenesPdf(this.rutaPdf(idExcel, rec), path.join(this.carpeta(idExcel), rec.id));
      return lista.map((i) => ({ pagina: i.pagina, archivo: path.basename(i.ruta) }));
    } catch (e) {
      console.warn(`[adjuntos] ${rec.nombre}: no se pudieron sacar las imágenes:`, e.message);
      return [];
    }
  }

  /**
   * Imágenes grandes de un documento de texto (Word, ODT): Collabora lo pasa a PDF y de ahí se sacan, como
   * las de un PDF; la copia en PDF se borra. Si falla, ninguna (el texto ya está).
   */
  async imagenesDeDocumento(idExcel, rec) {
    let pdf = null;
    try {
      pdf = await this.convertirAPdf(idExcel, rec);
      return await this.imagenes(idExcel, { ...rec, pdf });
    } catch (e) {
      console.warn(`[adjuntos] ${rec.nombre}: no se pudieron sacar las imágenes:`, e.message);
      return [];
    } finally {
      if (pdf) await fsp.rm(path.join(this.carpeta(idExcel), pdf), { force: true });
    }
  }

  /** Actualiza campos de un adjunto (ej. el estado de su análisis). Devuelve el registro o null. */
  async actualizar(idExcel, id, cambio) {
    return this.cambiar(idExcel, (lista) => {
      const a = lista.find((x) => x.id === id);
      if (a) Object.assign(a, typeof cambio === 'function' ? cambio(a) : cambio);
      return a ?? null;
    });
  }

  rutaDatos(idExcel, id) {
    return path.join(this.carpeta(idExcel), `${id}.datos.json`);
  }

  /** Contenido para analizar: el texto (si lo hay) o la ruta del archivo para que la IA lo abra. */
  async contenido(idExcel, a) {
    const tipo = TIPOS[a.ext];
    const base = a.pdf
      ? { nombre: a.nombre, clase: a.clase, mime: 'application/pdf', ruta: this.rutaDirecta(idExcel, a) }
      : { nombre: a.nombre, clase: a.clase, mime: tipo?.mime, ruta: this.ruta(idExcel, a) };
    const esPdf = a.ext === 'pdf' || !!a.pdf;
    if (a.texto) {
      // PDF (o Word) subido antes de que se sacaran las imágenes: se sacan ahora (una sola vez).
      if ((esPdf || tipo?.imagenes) && !Array.isArray(a.imagenes)) {
        const imagenes = esPdf ? await this.imagenes(idExcel, a) : await this.imagenesDeDocumento(idExcel, a);
        await this.actualizar(idExcel, a.id, { imagenes });
        a = { ...a, imagenes };
      }
      // PDF leído con una versión anterior del armado de texto (p. ej. tablas sin columnas): se relee.
      if (esPdf && (a.versionTexto ?? 1) < VERSION_TEXTO_PDF) {
        try {
          const { texto: crudo } = await textoPdf(this.rutaPdf(idExcel, a));
          const texto = a.pdf ? `[Presentación pasada a PDF: cada página es una diapositiva.]\n\n${crudo}` : crudo;
          await fsp.writeFile(this.rutaTexto(idExcel, a), texto);
          await this.actualizar(idExcel, a.id, { versionTexto: VERSION_TEXTO_PDF });
        } catch (e) {
          console.warn(`[adjuntos] ${a.nombre}: no se pudo releer el texto:`, e.message);
        }
      }
      // Hoja de cálculo leída con el armado anterior (una celda por línea): se vuelve a pasar a texto.
      if (tipo?.salida === 'html' && (a.versionTexto ?? 1) < VERSION_TEXTO_HOJA) {
        try {
          await fsp.writeFile(this.rutaTexto(idExcel, a), await this.textoDeHoja(idExcel, a, tipo));
          await this.actualizar(idExcel, a.id, { versionTexto: VERSION_TEXTO_HOJA });
        } catch (e) {
          console.warn(`[adjuntos] ${a.nombre}: no se pudo releer el texto:`, e.message);
        }
      }
      const imagenes = (a.imagenes ?? []).map((i) => ({ pagina: i.pagina, ruta: path.join(this.carpeta(idExcel), i.archivo), mime: 'image/png' }));
      return { ...base, texto: await fsp.readFile(this.rutaTexto(idExcel, a), 'utf8'), imagenes, ...(a.ficha?.plantilla ? { maximo: MAX_FICHA } : {}) };
    }
    if (a.clase === 'texto' || a.ext === 'csv') return { ...base, texto: await fsp.readFile(base.ruta, 'utf8') };
    return { ...base, texto: null };
  }

  async quitar(idExcel, id) {
    const a = await this.cambiar(idExcel, (lista) => {
      const i = lista.findIndex((x) => x.id === id);
      return i >= 0 ? lista.splice(i, 1)[0] : null;
    });
    if (!a) return false;
    await fsp.rm(this.ruta(idExcel, a), { force: true });
    if (a.pdf) await fsp.rm(path.join(this.carpeta(idExcel), a.pdf), { force: true });
    await fsp.rm(path.join(this.carpeta(idExcel), `${a.id}.txt`), { force: true });
    await fsp.rm(this.rutaDatos(idExcel, a.id), { force: true });
    for (const i of a.imagenes ?? []) await fsp.rm(path.join(this.carpeta(idExcel), i.archivo), { force: true });
    return true;
  }

  /** Borra todos los adjuntos de un Excel (cuando se elimina el Excel). */
  async quitarTodos(idExcel) {
    await fsp.rm(this.carpeta(idExcel), { recursive: true, force: true });
  }

  /**
   * Adjuntos que la IA puede leer: nombre, tipo y la ruta del archivo que debe abrir
   * (el original para PDF/imágenes/texto, el texto extraído para Word/Excel).
   */
  async paraIa(idExcel) {
    const lista = await this.listar(idExcel);
    return lista
      .filter((a) => a.estado === 'listo')
      .flatMap((a) => [
        {
          id: a.id,
          nombre: a.nombre,
          clase: a.clase,
          mime: a.pdf && a.lectura !== 'texto' ? 'application/pdf' : (TIPOS[a.ext]?.mime ?? 'application/octet-stream'),
          ruta: a.lectura === 'texto' ? this.rutaTexto(idExcel, a) : this.rutaDirecta(idExcel, a),
          original: this.ruta(idExcel, a),
        },
        // Las imágenes de un PDF con texto van aparte, para que la IA también las vea.
        ...(a.imagenes ?? []).map((i) => ({
          nombre: `${a.nombre} (imagen de la página ${i.pagina})`,
          clase: 'imagen',
          mime: 'image/png',
          ruta: path.join(this.carpeta(idExcel), i.archivo),
          original: this.ruta(idExcel, a),
        })),
      ])
      .filter((a) => a.ruta);
  }
}
