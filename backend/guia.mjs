// Base de conocimiento para llenar la Ficha Técnica Estándar (FTE) EBR del MINEDU.
//
// Lee lo que genera conocimiento/herramientas/construir_base.py:
//   conocimiento/ficha-ebr/secciones.json   numerales de la ficha y filas que ocupan en la hoja FICHA
//   conocimiento/ficha-ebr/campos.json      cada campo: celda, etiqueta, sección, valores permitidos
//   conocimiento/ficha-ebr/instructivo/*.md texto literal del instructivo por numeral
//   conocimiento/catalogo.json              documentos normativos y su texto extraído (conocimiento/texto)
//
// Además arma un buscador simple (BM25) sobre el texto de los documentos, para darle a la IA los
// fragmentos de normas relevantes a cada pregunta. Todo en memoria: ~5 MB de texto.
import fs from 'node:fs';
import path from 'node:path';

let base = null;

function leerJson(p) {
  return JSON.parse(fs.readFileSync(p, 'utf8'));
}

const normalizar = (s) =>
  s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9ñ.]+/g, ' ');

const VACIAS = new Set(
  'de la el los las y o a en del al por para con que se un una su sus es lo como mas no si ser son este esta estos estas cual ' +
  'entre sobre segun cada debe deben puede otros otro the and of ficha campo'.split(' '),
);

function tokens(s) {
  return normalizar(s)
    .split(/\s+/)
    .map((t) => t.replace(/^\.+|\.+$/g, ''))
    .filter((t) => t.length > 1 && !VACIAS.has(t));
}

// Fragmentos de ~1400 caracteres cortados en límites de párrafo.
function fragmentar(texto, max = 1400) {
  const parrafos = texto
    .replace(/\r/g, '')
    .split(/\n\s*\n/)
    .map((p) => p.replace(/[ \t]{2,}/g, ' ').trim())
    .filter(Boolean);
  const out = [];
  let actual = '';
  for (const p of parrafos) {
    if (actual && actual.length + p.length > max) {
      out.push(actual);
      actual = '';
    }
    actual += (actual ? '\n' : '') + p;
    while (actual.length > max * 1.6) {
      out.push(actual.slice(0, max));
      actual = actual.slice(max);
    }
  }
  if (actual) out.push(actual);
  return out;
}

function construirIndice(dir, documentos) {
  const frags = [];
  for (const d of documentos) {
    const archivos = d.textos ?? (d.texto ? [d.texto] : []);
    for (const rel of archivos) {
      let txt;
      try {
        txt = fs.readFileSync(path.join(dir, rel), 'utf8');
      } catch {
        continue;
      }
      for (const t of fragmentar(txt)) {
        const tk = tokens(t);
        if (tk.length < 15) continue;
        const tf = new Map();
        for (const x of tk) tf.set(x, (tf.get(x) || 0) + 1);
        frags.push({ doc: d.id, texto: t, tf, largo: tk.length });
      }
    }
  }
  const df = new Map();
  for (const f of frags) for (const t of f.tf.keys()) df.set(t, (df.get(t) || 0) + 1);
  const prom = frags.reduce((a, f) => a + f.largo, 0) / Math.max(1, frags.length);
  return { frags, df, prom };
}

export function cargarGuia(dir) {
  const ficha = path.join(dir, 'ficha-ebr');
  const catalogo = leerJson(path.join(dir, 'catalogo.json'));
  const secciones = leerJson(path.join(ficha, 'secciones.json'));
  const campos = leerJson(path.join(ficha, 'campos.json'));
  const textos = new Map();
  for (const s of secciones) {
    try {
      textos.set(s.id, fs.readFileSync(path.join(ficha, s.archivo), 'utf8'));
    } catch {
      textos.set(s.id, '');
    }
  }
  const t0 = Date.now();
  const indice = construirIndice(dir, catalogo.documentos);
  base = { dir, catalogo, secciones, campos, textos, indice };
  console.log(
    `[guia] ${secciones.length} numerales, ${campos.length} campos, ${catalogo.documentos.length} documentos, ` +
      `${indice.frags.length} fragmentos indexados en ${Date.now() - t0} ms`,
  );
  return base;
}

export const guiaCargada = () => base !== null;

/** Lo que necesita el navegador para marcar campos y mostrar la guía. */
export function resumenGuia() {
  const docs = base.catalogo.documentos.map(({ id, titulo, emisor, norma, url, uso, secciones }) => ({
    id,
    titulo,
    emisor,
    norma,
    url: url ?? null,
    uso,
    secciones,
  }));
  return {
    hoja: 'FICHA',
    secciones: base.secciones.map(({ id, titulo, padre, filaIni, filaFin }) => ({ id, titulo, padre, filaIni, filaFin })),
    campos: base.campos,
    documentos: docs,
    pendientes: base.catalogo.pendientes ?? [],
  };
}

/** Texto del instructivo de un numeral; si el numeral solo es un título, junta el de sus hijos. */
export function textoSeccion(id) {
  const propio = base.textos.get(id);
  if (propio === undefined) return null;
  const cuerpo = propio.replace(/^##.*\n/, '').trim();
  if (cuerpo.length > 60) return propio;
  const hijos = base.secciones.filter((s) => s.padre === id).map((s) => base.textos.get(s.id) || '');
  return [propio, ...hijos].join('\n\n');
}

/** Documentos del catálogo que aplican a un numeral (por el numeral o cualquiera de sus padres). */
export function documentosDe(id) {
  const cadena = [];
  for (let x = id; x; x = x.includes('.') ? x.slice(0, x.lastIndexOf('.')) : null) cadena.push(x);
  return base.catalogo.documentos.filter((d) => d.secciones?.some((s) => s === '*' || cadena.includes(s)));
}

/** Fragmentos de documentos más relevantes para una consulta (BM25). */
export function buscar(consulta, { k = 5, docs = null } = {}) {
  const { frags, df, prom } = base.indice;
  const q = [...new Set(tokens(consulta))];
  if (!q.length) return [];
  const N = frags.length;
  const k1 = 1.4;
  const b = 0.7;
  const res = [];
  for (const f of frags) {
    let s = 0;
    for (const t of q) {
      const tf = f.tf.get(t);
      if (!tf) continue;
      const idf = Math.log(1 + (N - df.get(t) + 0.5) / (df.get(t) + 0.5));
      s += (idf * tf * (k1 + 1)) / (tf + k1 * (1 - b + (b * f.largo) / prom));
    }
    if (s > 0) {
      if (docs && docs.has(f.doc)) s *= 1.35; // preferir los documentos propios del numeral
      res.push({ s, f });
    }
  }
  res.sort((a, b2) => b2.s - a.s);
  // Máximo 2 fragmentos por documento para variar las fuentes.
  const porDoc = new Map();
  const out = [];
  for (const { s, f } of res) {
    const n = porDoc.get(f.doc) || 0;
    if (n >= 2) continue;
    porDoc.set(f.doc, n + 1);
    const d = base.catalogo.documentos.find((x) => x.id === f.doc);
    out.push({ doc: f.doc, titulo: d?.titulo ?? f.doc, norma: d?.norma ?? '', puntaje: +s.toFixed(2), texto: f.texto });
    if (out.length >= k) break;
  }
  return out;
}

function describirCampo(c) {
  const lineas = [`- Celda: ${c.rango} (hoja FICHA), numeral ${c.seccion}`];
  if (c.etiqueta) lineas.push(`- Etiqueta en la fila: ${c.etiqueta}`);
  if (c.columna) lineas.push(`- Encabezado de la columna: ${c.columna}`);
  if (c.predefinido) lineas.push(`- Valor predefinido en el formato: ${c.ejemplo}`);
  if (c.validacion?.tipo === 'lista') lineas.push(`- Valores permitidos (lista desplegable): ${c.validacion.valores.join(' | ')}`);
  if (c.validacion?.tipo === 'numero') lineas.push(`- Regla de validación: ${c.validacion.detalle}`);
  if (c.validacion?.ayuda) lineas.push(`- Mensaje de ayuda del formato: ${c.validacion.ayuda}`);
  return lineas.join('\n');
}

/**
 * Contexto para la IA: el campo donde está el usuario, el texto literal del instructivo de ese
 * numeral y fragmentos de normas relevantes a la pregunta.
 */
export function contextoChat({ campoId, seccionId, pregunta }) {
  const campo = campoId ? base.campos.find((c) => c.id === campoId) : null;
  const sec = campo?.seccion ?? seccionId ?? null;
  const partes = [];
  if (campo) partes.push(`## Campo seleccionado\n${describirCampo(campo)}`);
  if (sec) {
    const s = base.secciones.find((x) => x.id === sec);
    const txt = textoSeccion(sec) ?? '';
    partes.push(`## Instructivo, numeral ${sec}${s ? ` (${s.titulo})` : ''}\n${txt.slice(0, 14000)}`);
    if (s?.padre) {
      const padre = textoSeccion(s.padre);
      if (padre && padre.length < 4000) partes.push(`## Instructivo, numeral ${s.padre} (contexto)\n${padre}`);
    }
  }
  const docsSec = sec ? new Set(documentosDe(sec).map((d) => d.id)) : null;
  const consulta = [pregunta, campo?.etiqueta, campo?.columna, sec && base.secciones.find((x) => x.id === sec)?.titulo]
    .filter(Boolean)
    .join(' ');
  const frags = buscar(consulta, { k: 5, docs: docsSec });
  if (frags.length) {
    partes.push(
      '## Fragmentos de documentos de referencia\n' +
        frags.map((f) => `### ${f.titulo} — ${f.norma}\n${f.texto}`).join('\n\n'),
    );
  }
  const lista = base.catalogo.documentos.map((d) => `- ${d.titulo} (${d.norma})`).join('\n');
  partes.push(`## Documentos disponibles en la plataforma\n${lista}`);
  return { texto: partes.join('\n\n'), fuentes: frags.map(({ doc, titulo, norma }) => ({ doc, titulo, norma })) };
}
