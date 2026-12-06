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

const MAX_DOC = 120_000; // caracteres del documento que se envían (≈30 000 tokens)
const PARTES_A_LA_VEZ = 3; // llamadas de extracción simultáneas por documento (ver Esquema.partes)

const SISTEMA = [
  'Extraes datos de documentos de proyectos de inversión pública para llenar una ficha técnica en Excel.',
  'Respondes solo con un objeto JSON válido, sin texto antes ni después y sin bloques de código.',
].join('\n');

function jsonDe(texto) {
  const i = texto.indexOf('{');
  const j = texto.lastIndexOf('}');
  if (i < 0 || j < i) throw new Error('la IA no devolvió JSON');
  return JSON.parse(texto.slice(i, j + 1));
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

  /** Una llamada a la IA; reintenta sola las fallas pasajeras (5xx, 429, red): ver reintentos.mjs. */
  async pedir(prompt, { documento, adjuntos }, signal) {
    const nombre = /nombre="([^"]*)"/.exec(documento)?.[1] ?? 'documento';
    const texto = await conReintentos(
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
    return jsonDe(texto);
  }

  /**
   * @param {import('./esquema.mjs').Esquema} esquema
   * @param {{ nombre: string, texto?: string|null, ruta?: string, clase?: string, mime?: string }} doc
   */
  async analizar(esquema, doc, signal) {
    const t0 = Date.now();
    const f = fuente(doc, this.proveedor.adjuntaArchivos);

    const c = await this.pedir(
      [
        `Ficha a llenar: ${this.ficha}. Estos son sus numerales (bloque. título — subnumerales):`,
        esquema.catalogo(),
        '',
        'Sobre el documento de arriba, responde con este JSON:',
        `{"resumen": "<qué es el documento y qué datos trae, máximo 2 oraciones>", "corrige": <true solo si el documento dice expresamente que corrige o reemplaza datos de otro documento (fe de erratas, adenda, versión actualizada); si no, false>, "numerales": ["<bloques para los que el documento trae datos concretos, con su id tal como aparece al inicio de cada línea del índice (ej. ${esquema.ejemplosBloques()})>"]}`,
        'Incluye un bloque si el documento trae valores para sus campos, aunque sea uno solo, o datos de los que salen directamente (ej. una tabla de detalle que se suma para un total; un oficio o constancia que dice quién es el titular, qué derecho tiene o qué se acordó). No basta con que solo mencione el tema.',
        'Revisa también las imágenes del documento, si las trae. Ante la duda, incluye el bloque: el paso siguiente descarta lo que no sirva.',
      ].join('\n'),
      f,
      signal,
    );
    const numerales = [...new Set((c.numerales ?? []).flatMap((n) => esquema.resolverBloques(n)))];
    const resumen = recortar(String(c.resumen ?? '').trim(), 400);
    // Fe de erratas, adenda: en un conflicto con otro archivo, su valor va primero (ver propuesta.mjs).
    const corrige = c.corrige === true;
    const vacio = { version: VERSION_ESQUEMA, resumen, corrige, numerales, datos: [], filas: [], descartados: [] };
    if (!numerales.length) return { ...vacio, ms: Date.now() - t0 };

    // Los campos se piden por partes (ver Esquema.partes), hasta PARTES_A_LA_VEZ llamadas a la vez; el
    // resultado se junta en el orden de las partes.
    const partes = esquema.partes(numerales);
    const res = new Array(partes.length);
    let sig = 0;
    const trabajador = async () => {
      while (sig < partes.length) {
        const i = sig++;
        res[i] = await this.extraerParte(esquema, partes[i], f, signal);
      }
    };
    await Promise.all(Array.from({ length: Math.min(PARTES_A_LA_VEZ, partes.length) }, trabajador));
    const e = { datos: [], filas: [] };
    for (const r of res) {
      if (Array.isArray(r?.datos)) e.datos.push(...r.datos);
      if (Array.isArray(r?.filas)) e.filas.push(...r.filas);
      if (Array.isArray(r?.totales)) (e.totales ??= []).push(...r.totales);
    }
    return this.revisar(esquema, numerales, e, { resumen, corrige, t0 });
  }

  /** Una llamada de extracción con los campos de una parte de los bloques. */
  async extraerParte(esquema, parte, f, signal) {
    const conTablas = parte.tablas.size > 0;
    // Totales que el formato calcula solo (no se escriben): se pide el que declara el documento para
    // compararlo con lo que suma la ficha.
    const controles = esquema.controlesDe(parte.bloques);
    const formato = conTablas
      ? '{"datos": [{"c": "<celda>", "v": <valor>, "p": <página o null>, "cita": "<texto literal, máx. 90 caracteres>", "nota": "<opcional>"}], "filas": [{"t": "<id de tabla>", "v": {"<columna>": <valor>}, "p": <página o null>, "cita": "<texto literal, máx. 90 caracteres>"}]'
      : '{"datos": [{"c": "<celda>", "v": <valor>, "p": <página o null>, "cita": "<texto literal del documento, máximo 90 caracteres>", "nota": "<opcional>"}]';
    return this.pedir(
      [
        `Ficha a llenar: ${this.ficha} (hoja principal ${esquema.hoja} y sus anexos).`,
        'Campos de los numerales que cubre el documento, uno por línea: celda | numeral | qué es | regla.',
        ...(conTablas ? ['Las TABLAS son listas de filas: cada fila es un objeto {letra de columna: valor}.'] : []),
        '',
        esquema.texto(parte.bloques, parte),
        '',
        'Reglas (para el documento de arriba):',
        '- Solo valores que el documento dice de forma explícita. No inventes ni supongas. No calcules, salvo quitar unidades o separadores, o sumar valores explícitos cuando el campo pide un total y el documento lo da desglosado (ej. aulas por edad → total del nivel); dilo en "nota".',
        '- Lee la NOTA de cada campo: aclara qué va en él cuando el rótulo de la hoja confunde.',
        '- Campos con lista: usa exactamente uno de los valores de la lista.',
        '- Campos "X / -" (marcar con X): devuelve "X" solo en la opción que corresponde; no devuelvas las que van con "-".',
        '- Campos numéricos: número JSON sin unidades ni separadores de miles (4850, 0.38).',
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
