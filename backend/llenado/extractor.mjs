// Extrae de un documento los datos que sirven para llenar la ficha. Dos llamadas cortas a la IA:
//
//   1. clasificar: con el índice de numerales (≈1 000 tokens), la IA resume el documento y dice qué
//      numerales cubre;
//   2. extraer:    solo con los campos de esos numerales, la IA devuelve { celda, valor, página, cita }
//                  y, para las tablas de los anexos (ambientes, mobiliario…), filas { columna: valor }.
//                  Si son muchos campos se piden en varias llamadas de ≤120 campos (Esquema.partes): en
//                  una sola respuesta larga la IA se salta datos de las tablas grandes.
//
// Cada valor se valida en código contra la regla del campo (lista o número); lo que no pasa se descarta
// con su motivo. El resultado se guarda y no se vuelve a pedir a la IA para ese archivo.
import { VERSION_ESQUEMA } from './esquema.mjs';
import { conReintentos } from './reintentos.mjs';
import { aNumero, validar } from './valores.mjs';

/** Espera `ms` (antes si se cancela la tarea). */
const sleep = (ms, signal) =>
  new Promise((r) => {
    const t = setTimeout(r, ms);
    signal?.addEventListener('abort', () => (clearTimeout(t), r()), { once: true });
  });

const MAX_DOC = 120_000; // caracteres del documento que se envían (≈30 000 tokens)
const PARTES_A_LA_VEZ = 3; // llamadas de extracción simultáneas por documento (ver Esquema.partes)
const CLASIFICACIONES = 2; // veces que se pregunta qué numerales cubre el documento (se unen las respuestas)
const DOC_CORTO = 12_000; // caracteres: en un documento corto la repesca revisa todas las líneas sin usar
const MAX_LINEAS_REPESCA = 80;

/** Suma a `e` los datos, filas y totales de una respuesta de extracción. */
function juntar(e, r) {
  if (Array.isArray(r?.datos)) e.datos.push(...r.datos);
  if (Array.isArray(r?.filas)) e.filas.push(...r.filas);
  if (Array.isArray(r?.totales)) e.totales.push(...r.totales);
}

const NUMERO = /-?\d[\d.,]*\d|\d/g;
const normTexto = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();

/**
 * Líneas del documento cuyo contenido no aparece en ningún dato extraído (ni en su valor ni en su cita).
 * Una línea cuenta si trae una cifra que importa (con decimales, ≥ 100, o seguida de "%" o "S/"): en un
 * documento corto también las líneas de texto con datos (nombres, cargos…). Se dejan fuera los títulos
 * y las líneas que ya se usaron.
 */
export function lineasSinUsar(texto, e, corto = String(texto).length <= DOC_CORTO) {
  const numeros = new Set();
  const citas = [];
  const anotar = (v) => {
    for (const m of String(v ?? '').matchAll(NUMERO)) {
      const n = aNumero(m[0]);
      if (n === null) continue;
      // Un porcentaje puede quedar guardado como fracción (8 % → 0.08) o al revés.
      for (const x of [n, n * 100, n / 100]) numeros.add(Math.round(x * 100) / 100);
    }
  };
  for (const d of e.datos) anotar(d.v), anotar(d.cita), d.cita && citas.push(normTexto(d.cita));
  for (const f of e.filas) {
    for (const v of Object.values(f.v ?? {})) anotar(v);
    anotar(f.cita);
    if (f.cita) citas.push(normTexto(f.cita));
  }
  for (const t of e.totales ?? []) anotar(t.v), anotar(t.cita);

  const importa = (l) =>
    [...l.matchAll(NUMERO)].some((m) => {
      const n = aNumero(m[0]);
      const despues = l.slice(m.index + m[0].length, m.index + m[0].length + 3);
      return n !== null && (/[.,]\d/.test(m[0]) || Math.abs(n) >= 100 || /^\s*%/.test(despues) || /S\/\s*$/.test(l.slice(0, m.index)));
    });
  const usada = (l) => {
    const nl = normTexto(l);
    if (citas.some((c) => c.length >= 12 && (nl.includes(c.replace(/…$/, '')) || c.includes(nl)))) return true;
    const nums = [...l.matchAll(NUMERO)].map((m) => aNumero(m[0])).filter((n) => n !== null && Math.abs(n) >= 1);
    return nums.length > 0 && nums.every((n) => numeros.has(Math.round(n * 100) / 100));
  };
  const out = [];
  for (const cruda of String(texto).split(/\r?\n/)) {
    const l = cruda.replace(/\s+/g, ' ').trim();
    if (l.length < 4 || usada(l)) continue;
    const conDato = importa(l) || (corto && /[:\t]|\s{2,}/.test(cruda) && /[a-záéíóúñ]{3,}/i.test(l));
    if (conDato) out.push(l.length > 220 ? `${l.slice(0, 219)}…` : l);
    if (out.length >= MAX_LINEAS_REPESCA) break;
  }
  return out;
}

const SISTEMA = [
  'Extraes datos de documentos de proyectos de inversión pública para llenar una ficha técnica en Excel.',
  'Respondes solo con un objeto JSON válido, sin texto antes ni después y sin bloques de código.',
].join('\n');

export function jsonDe(texto) {
  const i = texto.indexOf('{');
  const j = texto.lastIndexOf('}');
  if (i < 0 || j < i) throw new Error('la IA no devolvió JSON');
  const s = texto.slice(i, j + 1);
  let error;
  try {
    return JSON.parse(s);
  } catch (err) {
    error = err;
  }
  // La IA a veces copia un salto de línea o un tabulador del documento tal cual dentro de un texto
  // ("Bad control character in string literal"): se escapan y se vuelve a leer.
  const arreglado = escaparControlesEnTextos(s);
  if (arreglado !== s) {
    try {
      return JSON.parse(arreglado);
    } catch {}
  }
  // Texto de más después del JSON ("Unexpected non-whitespace character after JSON"): un segundo objeto, una
  // llave de más o un comentario. Se lee el primer objeto completo y se le juntan los que siguen.
  const r = objetosSeguidos(arreglado);
  if (r) return r;
  throw error;
}

/**
 * Objetos JSON uno tras otro en un texto ("{…} {…}", "{…}}", "{…} nota"): el primero, con las listas de los
 * siguientes juntadas si responden lo mismo (comparten alguna clave). Si el primero se cerró antes de tiempo
 * ("{"datos":[…]}, "filas":[…]}"), se vuelve a abrir. null si no hay un objeto completo.
 */
function objetosSeguidos(s) {
  const objetos = [];
  const fin = (desde) => {
    let nivel = 0;
    let enTexto = false;
    for (let k = desde; k < s.length; k++) {
      const ch = s[k];
      if (enTexto) {
        if (ch === '\\') k++;
        else if (ch === '"') enTexto = false;
        continue;
      }
      if (ch === '"') enTexto = true;
      else if (ch === '{' || ch === '[') nivel++;
      else if (ch === '}' || ch === ']') {
        nivel--;
        if (nivel === 0) return k;
      }
    }
    return -1;
  };
  let k = s.indexOf('{');
  let resto = '';
  while (k >= 0) {
    const f = fin(k);
    if (f < 0) break;
    try {
      objetos.push(JSON.parse(s.slice(k, f + 1)));
    } catch {
      break;
    }
    resto = s.slice(f + 1);
    // Cerrado antes de tiempo: sigue ', "clave": …'. Se quita la llave que sobra y se lee todo junto.
    if (objetos.length === 1 && /^\s*,\s*"/.test(resto)) {
      try {
        return JSON.parse(s.slice(k, f) + resto.slice(0, resto.lastIndexOf('}') + 1));
      } catch {}
    }
    k = s.indexOf('{', f + 1);
  }
  if (!objetos.length || objetos.some((o) => !o || typeof o !== 'object' || Array.isArray(o))) return null;
  const [primero, ...otros] = objetos;
  for (const o of otros) {
    if (!Object.keys(o).some((x) => x in primero)) continue;
    for (const [x, v] of Object.entries(o)) {
      if (Array.isArray(primero[x]) && Array.isArray(v)) primero[x].push(...v);
      else if (primero[x] === undefined) primero[x] = v;
    }
  }
  return primero;
}

/** Escapa los caracteres de control (U+0000–U+001F) que están dentro de los textos de un JSON. */
function escaparControlesEnTextos(s) {
  let out = '';
  let enTexto = false;
  for (let k = 0; k < s.length; k++) {
    const ch = s[k];
    if (enTexto && ch === '\\') {
      out += ch + (s[k + 1] ?? '');
      k++;
      continue;
    }
    if (ch === '"') enTexto = !enTexto;
    const cod = ch.charCodeAt(0);
    if (enTexto && cod < 0x20) {
      out += ch === '\n' ? '\\n' : ch === '\r' ? '\\r' : ch === '\t' ? '\\t' : `\\u${cod.toString(16).padStart(4, '0')}`;
      continue;
    }
    out += ch;
  }
  return out;
}

/** Corta en el último espacio antes del límite y marca el corte, para no dejar palabras a medias. */
function recortar(t, max) {
  if (t.length <= max) return t;
  const corte = t.lastIndexOf(' ', max - 1);
  return `${t.slice(0, corte > max * 0.6 ? corte : max - 1).replace(/[\s,;:.]+$/, '')}…`;
}

/**
 * Cuando una sección tiene más filas que el documento (5 filas para 3 establecimientos), la IA a veces
 * repite la última para llenar las que sobran. Una fila de 3 o más celdas con los mismos valores, columna
 * por columna, que otra fila anterior de la misma hoja y sección se descarta: dos filas iguales no dan
 * información nueva y una de ellas sobra en la ficha.
 */
function sinFilasRepetidas(esquema, datos, descartados) {
  /** @type {Map<string, { fila: number, celdas: object[] }>} */
  const filas = new Map();
  for (const d of datos) {
    const c = esquema.porId.get(d.campo);
    if (!c || !Number.isInteger(c.fila)) continue;
    // Filas que el formato distingue con su rótulo ("Consultorio CRED", "Sala de inmunizaciones") pueden
    // llevar los mismos datos (un ambiente compartido): solo se comparan filas de igual rótulo, como las
    // filas en blanco de una lista de establecimientos.
    const k = `${c.hoja ?? ''}|${c.seccion ?? ''}|${c.fila}|${c.fila_texto ?? ''}`;
    if (!filas.has(k)) filas.set(k, { grupo: `${c.hoja ?? ''}|${c.seccion ?? ''}|${c.fila_texto ?? ''}`, fila: c.fila, celdas: [] });
    filas.get(k).celdas.push({ d, col: c.col, id: typeof d.valor === 'string' && c.validacion?.tipo !== 'lista' && d.valor.trim().length >= 3 });
  }
  const vistas = new Set();
  const fuera = new Set();
  for (const f of [...filas.values()].sort((a, b) => a.fila - b.fila)) {
    // Solo filas con un identificador escrito (código, nombre): en una matriz de marcas ("X", "Sí") dos
    // filas pueden ser iguales sin que una sobre, porque lo que las distingue es el rótulo del formato.
    if (f.celdas.length < 3 || !f.celdas.some((x) => x.id)) continue;
    const firma = `${f.grupo}#${f.celdas
      .sort((a, b) => a.col - b.col)
      .map((x) => `${x.col}=${String(x.d.valor).trim().toLowerCase()}`)
      .join('|')}`;
    if (!vistas.has(firma)) vistas.add(firma);
    else for (const x of f.celdas) fuera.add(x.d);
  }
  if (!fuera.size) return;
  for (let i = datos.length - 1; i >= 0; i--)
    if (fuera.has(datos[i])) {
      descartados.push({ campo: datos[i].campo, valor: datos[i].valor, motivo: 'fila repetida de otra fila' });
      datos.splice(i, 1);
    }
}

/**
 * Cómo se le pasa el documento a la IA: su texto, o el archivo adjunto (imágenes, PDF escaneados). Va como
 * `documento`, al inicio y idéntico en las dos llamadas, para que la segunda lo lea de la caché (más barato).
 * Claude Code (sin adjuntos directos) recibe la ruta y lo abre con su herramienta Read.
 */
export function fuente(doc, adjuntaArchivos) {
  if (doc.texto != null) {
    const t = doc.texto.length > MAX_DOC ? doc.texto.slice(0, MAX_DOC) + '\n[… documento recortado …]' : doc.texto;
    // PDF con texto que además trae imágenes grandes (tabla escaneada, partida, captura): van adjuntas,
    // porque su contenido no está en el texto.
    const imgs = doc.imagenes ?? [];
    if (!imgs.length) return { documento: `<documento nombre="${doc.nombre}">\n${t}\n</documento>`, adjuntos: [] };
    const lista = imgs.map((im, i) => `imagen ${i + 1}: página ${im.pagina}${adjuntaArchivos ? '' : ` (ábrela con Read: ${im.ruta})`}`).join('; ');
    const aviso =
      `\n[El documento también trae ${imgs.length} imagen(es), ${adjuntaArchivos ? 'adjuntas a este mensaje en este orden' : 'aparte'}: ${lista}. ` +
      'Léelas: pueden traer datos que no están en el texto (tablas, partidas, cuadros). Cita la página de la imagen.]';
    return {
      documento: `<documento nombre="${doc.nombre}">\n${t}\n${aviso}\n</documento>`,
      adjuntos: imgs.map((im) => ({ nombre: `${doc.nombre} (página ${im.pagina})`, clase: 'imagen', mime: im.mime, ruta: im.ruta })),
    };
  }
  const aviso = adjuntaArchivos ? 'Va adjunto a este mensaje (imagen o PDF escaneado).' : `Ábrelo con la herramienta Read: ${doc.ruta}`;
  return {
    documento: `<documento nombre="${doc.nombre}">${aviso}</documento>`,
    adjuntos: [{ nombre: doc.nombre, clase: doc.clase, mime: doc.mime, ruta: doc.ruta }],
  };
}

export class Extractor {
  /**
   * @param {{ proveedor: any, modelo?: string, ficha: string }} opciones
   *   ficha: nombre del tipo de ficha (va en las instrucciones)
   */
  constructor({ proveedor, modelo, ficha }) {
    this.proveedor = proveedor;
    this.modelo = modelo;
    this.ficha = ficha;
  }

  /**
   * Una llamada a la IA; reintenta sola las fallas pasajeras (5xx, 429, red): ver reintentos.mjs. Si la
   * respuesta no se puede leer como JSON ni arreglándola, se pide una vez más (la IA no responde siempre igual).
   */
  async pedir(prompt, { documento, adjuntos }, signal) {
    const nombre = /nombre="([^"]*)"/.exec(documento)?.[1] ?? 'documento';
    const llamar = () =>
      conReintentos(
        () =>
          this.proveedor.completar({
            sistema: SISTEMA,
            contexto: '',
            mensajes: [{ rol: 'usuario', texto: prompt }],
            documento,
            adjuntos,
            modelo: this.modelo,
            segundoPlano: true, // corre en la cola, nadie espera la respuesta: OpenAI usa el nivel flex (mitad de precio)
            signal,
          }),
        nombre,
      );
    try {
      return jsonDe(await llamar());
    } catch (e) {
      if (signal?.aborted || !(e instanceof SyntaxError || /no devolvió JSON/.test(e.message))) throw e;
      console.warn(`[llenado] ${nombre}: respuesta de la IA ilegible (${String(e.message).slice(0, 120)}); se pide de nuevo`);
      return jsonDe(await llamar());
    }
  }

  /**
   * @param {import('./esquema.mjs').Esquema} esquema
   * @param {{ nombre: string, texto?: string|null, ruta?: string, clase?: string, mime?: string }} doc
   */
  async analizar(esquema, doc, signal) {
    const t0 = Date.now();
    const f = fuente(doc, this.proveedor.adjuntaArchivos);

    // 1. Qué numerales cubre el documento. La IA no responde siempre igual: con el mismo documento a veces
    //    ve un numeral y a veces no. Se pregunta dos veces a la vez (el documento va en caché, la
    //    respuesta es corta) y se unen los numerales; basta con que una de las dos responda.
    const prompt = this.promptClasificar(esquema);
    const intentos = await Promise.allSettled(Array.from({ length: CLASIFICACIONES }, () => this.pedir(prompt, f, signal)));
    const buenas = intentos.filter((x) => x.status === 'fulfilled').map((x) => x.value);
    if (!buenas.length) throw intentos[0].reason;
    const numerales = [...new Set(buenas.flatMap((c) => (c.numerales ?? []).flatMap((n) => esquema.resolverBloques(n))))];
    const resumen = recortar(String(buenas.find((c) => c.resumen)?.resumen ?? '').trim(), 400);
    // Fe de erratas, adenda: en un conflicto con otro archivo, su valor va primero (ver propuesta.mjs).
    const corrige = buenas.some((c) => c.corrige === true);

    // 2. Extracción de esos numerales.
    const e = { datos: [], filas: [], totales: [] };
    const incompletos = [];
    let falla = null;
    if (numerales.length) {
      const r1 = await this.extraerBloques(esquema, numerales, f, signal);
      // Si no salió ninguna parte, es un error del análisis entero.
      if (r1.falla && r1.incompletos.length >= numerales.length) throw r1.falla;
      juntar(e, r1);
      incompletos.push(...r1.incompletos);
      falla = r1.falla;
    }

    // 3. Repesca: líneas del documento cuyo contenido no se usó en ningún dato. La IA dice a qué numerales
    //    van; si son numerales que no se revisaron, se extraen. Así un numeral que la clasificación pasó
    //    por alto no se pierde en silencio, sea cual sea el documento.
    const recuperados = await this.repescar(esquema, doc, f, numerales, e, signal).catch((err) => {
      if (signal?.aborted) throw err;
      console.warn(`[llenado] ${doc.nombre}: repesca omitida (${err.message})`);
      return [];
    });
    if (recuperados.length) {
      const r2 = await this.extraerBloques(esquema, recuperados, f, signal);
      juntar(e, r2);
      incompletos.push(...r2.incompletos);
      falla ??= r2.falla;
      numerales.push(...recuperados);
    }

    if (!numerales.length) return { version: VERSION_ESQUEMA, resumen, corrige, numerales, datos: [], filas: [], descartados: [], ms: Date.now() - t0 };
    const r = this.revisar(esquema, numerales, e, { resumen, corrige, t0 });
    if (recuperados.length) r.recuperados = recuperados;
    if (incompletos.length) Object.assign(r, { incompletos: [...new Set(incompletos)], errorParcial: falla.message.slice(0, 300) });
    return r;
  }

  promptClasificar(esquema) {
    return [
      `Ficha a llenar: ${this.ficha}. Estos son sus numerales (bloque. título — subnumerales):`,
      esquema.catalogo(),
      '',
      'Sobre el documento de arriba, responde con este JSON:',
      `{"resumen": "<qué es el documento y qué datos trae, máximo 2 oraciones>", "corrige": <true solo si el documento dice expresamente que corrige o reemplaza datos de otro documento (fe de erratas, adenda, versión actualizada); si no, false>, "numerales": ["<bloques para los que el documento trae datos concretos, con su id tal como aparece al inicio de cada línea del índice (ej. ${esquema.ejemplosBloques()})>"]}`,
      'Incluye un bloque si el documento trae valores para sus campos, aunque sea uno solo, o datos de los que salen directamente (ej. una tabla de detalle que se suma para un total; un oficio o constancia que dice quién es el titular, qué derecho tiene o qué se acordó). No basta con que solo mencione el tema.',
      'Revisa también las imágenes del documento, si las trae. Ante la duda, incluye el bloque: el paso siguiente descarta lo que no sirva.',
    ].join('\n');
  }

  /**
   * Extrae los campos de unos bloques. Se piden por partes (ver Esquema.partes), hasta PARTES_A_LA_VEZ
   * llamadas a la vez; el resultado se junta en el orden de las partes. Si una parte falla (aun con sus
   * reintentos), se guarda lo que sí salió y sus bloques van en `incompletos`, para volver a analizar.
   */
  async extraerBloques(esquema, bloques, f, signal, foco = '') {
    const partes = esquema.partes(bloques);
    const res = new Array(partes.length);
    const fallidas = [];
    let falla = null;
    let sig = 0;
    const trabajador = async () => {
      while (sig < partes.length) {
        const i = sig++;
        try {
          res[i] = await this.extraerParte(esquema, partes[i], f, signal, foco);
        } catch (err) {
          if (signal?.aborted) throw err;
          falla ??= err;
          fallidas.push(i);
        }
      }
    };
    await Promise.all(Array.from({ length: Math.min(PARTES_A_LA_VEZ, partes.length) }, trabajador));
    // Segunda vuelta para las partes que fallaron aun con sus reintentos: ya sin las demás llamadas en
    // paralelo y un rato después (una caída del proveedor suele durar poco).
    if (fallidas.length && !signal?.aborted) {
      const nombre = /nombre="([^"]*)"/.exec(f.documento ?? '')?.[1] ?? 'documento';
      console.warn(`[llenado] ${nombre}: ${fallidas.length} parte(s) fallaron (${falla?.message?.slice(0, 120)}); segunda vuelta en 20 s`);
      await sleep(20_000, signal);
      for (const i of [...fallidas]) {
        try {
          res[i] = await this.extraerParte(esquema, partes[i], f, signal, foco);
          fallidas.splice(fallidas.indexOf(i), 1);
        } catch (err) {
          if (signal?.aborted) throw err;
          falla = err;
        }
      }
    }
    const incompletos = fallidas.flatMap((i) => partes[i].bloques);
    if (!incompletos.length) falla = null;
    const e = { datos: [], filas: [], totales: [] };
    for (const r of res) juntar(e, r);
    return { ...e, incompletos, falla };
  }

  /**
   * Busca en el texto del documento las líneas que no se usaron (ver lineasSinUsar) y le pregunta a la IA a
   * qué numerales van. Devuelve solo los numerales que aún no se revisaron. Solo para documentos con texto:
   * en una imagen o un escaneado no hay líneas que comparar.
   */
  async repescar(esquema, doc, f, revisados, e, signal) {
    if (doc.texto == null) return [];
    const lineas = lineasSinUsar(doc.texto, e);
    if (!lineas.length) return [];
    const c = await this.pedir(
      [
        `Ficha a llenar: ${this.ficha}. Estos son sus numerales (bloque. título — subnumerales):`,
        esquema.catalogo(),
        '',
        `Ya se extrajeron datos del documento de arriba para los numerales: ${revisados.join(', ') || 'ninguno'}.`,
        'Estas líneas del documento NO se usaron en ningún dato:',
        ...lineas.map((l) => `- ${l}`),
        '',
        '¿Alguna trae un valor concreto para un campo de la ficha (un monto, un porcentaje, una cantidad, un nombre, una fecha…) que corresponda a un numeral distinto de los ya extraídos? Piensa también en los anexos de costos y presupuesto.',
        'Responde con este JSON: {"numerales": ["<id del bloque tal como aparece al inicio de cada línea del índice>"]}. Lista vacía si ninguna línea sirve para la ficha (títulos, texto general, datos que ya están).',
      ].join('\n'),
      f,
      signal,
    );
    const ya = new Set(revisados);
    return [...new Set((c.numerales ?? []).flatMap((n) => esquema.resolverBloques(n)))].filter((b) => !ya.has(b));
  }

  /**
   * Búsqueda dirigida (botón "Buscar en mis archivos" de la revisión): vuelve a leer el documento solo
   * para unos bloques, con el motivo de la búsqueda (`foco`: lo que la revisión marca). Devuelve lo
   * extraído y validado de esos bloques, sin tocar el análisis guardado (eso lo hace quien llama).
   */
  async buscarBloques(esquema, doc, bloques, foco, signal) {
    const t0 = Date.now();
    const f = fuente(doc, this.proveedor.adjuntaArchivos);
    const x = await this.extraerBloques(esquema, bloques, f, signal, foco);
    if (x.falla && x.incompletos.length >= bloques.length) throw x.falla;
    return this.revisar(esquema, bloques, x, { resumen: '', t0 });
  }

  /** Una llamada de extracción con los campos de una parte de los bloques. */
  async extraerParte(esquema, parte, f, signal, foco = '') {
    const conTablas = parte.tablas.size > 0;
    // Totales que el formato calcula solo (no se escriben): se pide el que declara el documento para
    // compararlo con lo que suma la ficha.
    const controles = esquema.controlesDe(parte.bloques);
    const campos = esquema.texto(parte.bloques, parte);
    const formato = conTablas
      ? '{"datos": [{"c": "<celda>", "v": <valor>, "p": <página o null>, "cita": "<texto literal, máx. 90 caracteres>", "nota": "<opcional>"}], "filas": [{"t": "<id de tabla>", "v": {"<columna>": <valor>}, "p": <página o null>, "cita": "<texto literal, máx. 90 caracteres>"}]'
      : '{"datos": [{"c": "<celda>", "v": <valor>, "p": <página o null>, "cita": "<texto literal del documento, máximo 90 caracteres>", "nota": "<opcional>"}]';
    return this.pedir(
      [
        `Ficha a llenar: ${this.ficha} (hoja principal ${esquema.hoja} y sus anexos).`,
        'Campos de los numerales que cubre el documento, uno por línea: celda | numeral | qué es | regla.',
        ...(conTablas ? ['Las TABLAS son listas de filas: cada fila es un objeto {letra de columna: valor}.'] : []),
        '',
        campos,
        '',
        ...(foco
          ? [
              `MOTIVO DE ESTA BÚSQUEDA: ${foco}`,
              'Busca con cuidado en todo el documento (texto, tablas e imágenes) los datos que sirven para completar o corregir eso.',
              '',
            ]
          : []),
        'Reglas (para el documento de arriba):',
        '- Solo valores que el documento dice de forma explícita. No inventes ni supongas. No calcules, salvo quitar unidades o separadores, o sumar valores explícitos cuando el campo pide un total y el documento lo da desglosado (ej. aulas por edad → total del nivel); dilo en "nota".',
        '- Lee la NOTA de cada campo: aclara qué va en él cuando el rótulo de la hoja confunde.',
        '- Campos con lista: usa exactamente uno de los valores de la lista.',
        ...(campos.includes('DECIDE el camino')
          ? ['- Campos que dicen "DECIDE el camino de la ficha": su opción cambia el resto del formato (tipo de inversión, si procede…). Elígela solo si el documento la respalda con claridad y di en "nota" en qué te basas; si el documento no lo dice, omite el campo. No elijas una opción para que la ficha "proceda".']
          : []),
        '- Campos "X / -" (marcar con X): devuelve "X" solo en la opción que corresponde; no devuelvas las que van con "-".',
        '- Campos numéricos: número JSON sin unidades ni separadores de miles (4850, 0.38). En un campo de número va solo un número, nunca el rótulo de su fila ni un nombre (en la fila «Obras civiles definitivas» va el monto, no un texto).',
        '- Columnas por periodo (Periodo 1, 2…, Año 1, 2…, meses o trimestres): pon un monto en un periodo solo si el documento lo asigna a ese periodo. No pongas un total en un periodo ni lo repartas tú; si el documento no trae el cronograma por periodos, omite esas celdas.',
        '- Tablas con filas numeradas (Terreno 01, Predio 01, ítem 1, 2…): llénalas en orden con lo que trae el documento.',
        '- Si el documento indica qué valor usar cuando hay dos (ej. "para la FTE se usa…"), usa ese y explícalo en "nota".',
        '- Omite los campos para los que el documento no trae el dato.',
        ...(conTablas
          ? [
              '- TABLAS: una fila por elemento que el documento detalla (cada ambiente, cada artículo…), solo con las columnas que trae; no inventes filas para completar.',
              '- Si el documento da un total (ej. "8 aulas") sin detallarlas una por una, no lo partas en filas.',
            ]
          : []),
        ...(controles.length
          ? [
              '',
              'TOTALES (no son celdas: la ficha los calcula sola). Si el documento declara alguno de estos totales con su monto, devuélvelo en "totales" tal como lo dice el documento (no lo calcules ni lo sumes tú):',
              ...controles.map((k) => `  ${k.id} = ${k.nombre}`),
            ]
          : []),
        '',
        'Responde con este JSON:',
        controles.length
          ? `${formato}, "totales": [{"id": "<id del total>", "v": <número>, "p": <página o null>, "cita": "<texto literal, máx. 90 caracteres>"}]}`
          : `${formato}}`,
      ].join('\n'),
      f,
      signal,
    );
  }

  /** Valida lo que devolvió la IA contra los campos pedidos y arma el resultado que se guarda. */
  revisar(esquema, numerales, e, { resumen, corrige = false, t0 }) {
    const datos = [];
    const descartados = [];
    const vistos = new Set();
    // Celdas de los bloques pedidos. Si la IA escribe una celda de anexo sin el prefijo de hoja ("N12" por
    // "I!N12"), se completa cuando solo un anexo pedido tiene esa celda.
    const pedidos = new Set(numerales.flatMap((b) => (esquema.bloques.get(b) ?? []).map((c) => c.id)));
    const prefijos = [...new Set([...pedidos].filter((id) => id.includes('!')).map((id) => id.split('!')[0]))];
    const campoDe = (c) => {
      const id = String(c ?? '').trim().toUpperCase();
      const directo = esquema.porId.get(id);
      if ((directo && pedidos.has(directo.id)) || id.includes('!')) return directo;
      const conPrefijo = prefijos.map((p) => `${p}!${id}`).filter((x) => pedidos.has(x));
      return conPrefijo.length === 1 ? esquema.porId.get(conPrefijo[0]) : directo;
    };
    for (const d of Array.isArray(e.datos) ? e.datos : []) {
      const campo = campoDe(d?.c);
      if (!campo) {
        descartados.push({ campo: d?.c ?? null, valor: d?.v ?? null, motivo: 'celda desconocida' });
        continue;
      }
      if (vistos.has(campo.id)) continue;
      const r = validar(campo, d.v, d.cita);
      if (!r.ok) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: r.motivo });
        continue;
      }
      vistos.add(campo.id);
      datos.push({
        campo: campo.id,
        valor: r.valor,
        pagina: Number.isInteger(d.p) ? d.p : null,
        cita: String(d.cita ?? '').slice(0, 160),
        ...(d.nota ? { nota: String(d.nota).slice(0, 300) } : {}),
      });
    }

    // Filas de tablas: cada valor se valida contra la regla de su columna; la fila se queda si tiene
    // al menos un valor válido en sus columnas clave (sin clave no se puede ubicar ni comparar).
    const filas = [];
    for (const f of Array.isArray(e.filas) ? e.filas : []) {
      const tabla = esquema.tablas.get(String(f?.t ?? ''));
      if (!tabla || !f.v || typeof f.v !== 'object') {
        descartados.push({ campo: f?.t ?? null, valor: f?.v ?? null, motivo: 'tabla desconocida' });
        continue;
      }
      const valores = {};
      for (const col of tabla.columnas) {
        const crudo = f.v[col.col] ?? f.v[col.col.toLowerCase()];
        if (crudo === undefined || crudo === null || String(crudo).trim() === '') continue;
        const r = validar(col, crudo, f.cita);
        if (r.ok) valores[col.col] = r.valor;
        else descartados.push({ campo: `${tabla.id}.${col.col}`, valor: crudo, motivo: r.motivo });
      }
      if (!tabla.clave.some((k) => k in valores)) continue;
      filas.push({
        tabla: tabla.id,
        valores,
        pagina: Number.isInteger(f.p) ? f.p : null,
        cita: String(f.cita ?? '').slice(0, 160),
      });
    }
    sinFilasRepetidas(esquema, datos, descartados);

    // Totales declarados por el documento (ver Esquema.controles): un número por control, el primero.
    const totales = [];
    for (const t of Array.isArray(e.totales) ? e.totales : []) {
      const k = esquema.controles.find((x) => x.id === String(t?.id ?? '').trim());
      const n = aNumero(t?.v);
      if (!k || n === null || totales.some((x) => x.control === k.id)) continue;
      totales.push({ control: k.id, valor: n, pagina: Number.isInteger(t.p) ? t.p : null, cita: String(t.cita ?? '').slice(0, 160) });
    }
    return { version: VERSION_ESQUEMA, resumen, corrige, numerales, datos, filas, totales, descartados, ms: Date.now() - t0 };
  }
}
