// Fichas D1 (quien entra desde ProyectaFácil): el usuario solo ve y descarga SUS archivos.
//
// La biblioteca de la plataforma (instructivos, normas, guías del MEF y de los sectores, ejemplos) se sigue usando
// para responder y para armar las guías, pero no se muestra ni se entrega: no se lista en la guía, no se abre ni se
// descarga, y la IA no la cita como fuente. Las únicas fuentes que se citan son los archivos que subió el usuario.
//
// El servidor marca esas peticiones con `req.soloPropios` (server.mjs) y aquí está lo que cambia con esa marca.

/** Reglas que se suman a las instrucciones del chat. */
export const REGLAS_SOLO_PROPIOS = [
  'Fuentes: las únicas fuentes que puedes citar son los archivos que subió el usuario. Cuando un dato salga de uno de ellos, nómbralo con su nombre de archivo exacto.',
  'El instructivo, las normas y los demás documentos de referencia de la plataforma son material interno: úsalos para explicar qué pide la ficha, con tus palabras, pero no los listes como fuentes, no des su nombre de archivo y no ofrezcas abrirlos, enviarlos ni descargarlos. Si te los piden, di que la plataforma no los entrega y que puedes explicar lo que piden.',
].join('\n- ');

const normal = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9.]+/g, ' ')
    .trim();

/**
 * Archivos del usuario que la respuesta nombra (por su nombre completo o sin la extensión).
 * @param {string} texto respuesta de la IA
 * @param {Array<{ id: string, nombre: string }>} archivos los que se le dieron a la IA
 * @returns {Array<{ adjunto: string, titulo: string, norma: string }>} en el orden en que aparecen en la respuesta
 */
export function archivosCitados(texto, archivos, max = 8) {
  const t = ` ${normal(texto)} `;
  const vistos = new Set();
  const citados = [];
  for (const a of archivos ?? []) {
    if (!a?.id || !a.nombre || vistos.has(a.id)) continue;
    const n = normal(a.nombre);
    const base = n.replace(/\.[a-z0-9]{2,5}$/, '').trim();
    let pos = n ? t.indexOf(n) : -1;
    if (pos < 0 && base.length >= 8) pos = t.indexOf(base);
    if (pos < 0) continue;
    vistos.add(a.id);
    citados.push({ pos, adjunto: a.id, titulo: a.nombre, norma: '' });
  }
  return citados
    .sort((x, y) => x.pos - y.pos)
    .slice(0, max)
    .map(({ pos, ...f }) => f);
}

/** El análisis de la ficha sin los documentos de la biblioteca que acompañan a las guías y al veredicto. */
export function sinBiblioteca(analisis) {
  if (!analisis || typeof analisis !== 'object') return analisis;
  const r = { ...analisis };
  if (Array.isArray(r.observaciones)) r.observaciones = r.observaciones.map((o) => (o?.guia?.fuentes?.length ? { ...o, guia: { ...o.guia, fuentes: [] } } : o));
  if (r.profundo?.veredicto?.fuentes?.length) r.profundo = { ...r.profundo, veredicto: { ...r.profundo.veredicto, fuentes: [] } };
  return r;
}
