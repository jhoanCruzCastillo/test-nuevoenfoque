// Qué deja una búsqueda dirigida, dicho en términos de la propuesta de llenado (que es lo que el usuario
// ve y puede llenar). "La IA extrajo N datos" no sirve para decidir nada: un dato extraído puede estar ya
// escrito en la ficha, ser de otro numeral del mismo bloque o no cumplir la regla de su celda. Aquí se
// compara la propuesta de antes con la de después de buscar y se cuenta lo que de verdad queda por llenar.
//
// No depende del tipo de ficha: usa las secciones y tablas del esquema y las celdas del punto.

/** Un campo propuesto con sus valores: cambia si la búsqueda trae el campo o un valor nuevo para él. */
const firma = (c) => `${c.id}|${c.opciones.map((o) => String(o.valor)).join('¦')}`;

/**
 * ¿El campo propuesto es del punto de la revisión? Lo es si está en una de sus celdas (la del punto o las
 * de las que depende), en su numeral (o un subnumeral), o en una tabla de ese numeral.
 * @param {import('./esquema.mjs').Esquema} esquema
 * @param {{ numeral?: string, hoja?: string, celda?: string }} punto
 * @param {Array<{ hoja: string, celda: string }>} entradas
 */
export function delPunto(esquema, punto, entradas = []) {
  const celdas = new Set(entradas.map((e) => `${e.hoja}!${e.celda}`));
  if (punto.hoja && punto.celda) celdas.add(`${punto.hoja}!${punto.celda}`);
  const num = String(punto.numeral ?? '').trim();
  const enNumeral = (s) => !!num && !!s && (s === num || String(s).startsWith(`${num}.`));
  return (c) => {
    if (celdas.has(`${c.hoja}!${c.celda}`)) return true;
    if (enNumeral(c.seccion)) return true;
    const t = c.tabla ? esquema.tablas.get(c.tabla) : null;
    return !!t && (enNumeral(t.seccion) || enNumeral(t.id));
  };
}

/**
 * @param {{
 *   esquema: import('./esquema.mjs').Esquema,
 *   punto: { numeral?: string, hoja?: string, celda?: string },
 *   entradas?: Array<{ hoja: string, celda: string }>,
 *   antes: { campos: any[] } | null,      propuesta antes de buscar
 *   despues: { campos: any[] },           propuesta después de buscar
 *   hallazgos?: { campos?: string[] },    ids de los campos que la búsqueda sumó a los análisis
 * }} p
 * @returns {{
 *   punto: number,        datos por llenar del punto (los traiga esta búsqueda o estuvieran ya propuestos)
 *   otros: number,        datos por llenar que trajo esta búsqueda para otros lugares de la ficha
 *   nuevos: number,       de todos ellos, los que van a una celda vacía
 *   distintos: number,    … y los que reemplazarían un valor ya escrito
 *   secciones: string[],  grupos de la pantalla de llenado donde están (primero los del punto)
 *   yaEscritos: number,   campos que la búsqueda leyó y la ficha ya tiene con ese valor
 * }}
 */
export function resumirBusqueda({ esquema, punto, entradas = [], antes, despues, hallazgos = {} }) {
  const habia = new Set((antes?.campos ?? []).map(firma));
  const es = delPunto(esquema, punto, entradas);
  const reales = despues.campos.filter((c) => !c.virtual);
  const propios = reales.filter(es);
  const traidos = reales.filter((c) => !es(c) && !habia.has(firma(c)));
  const todos = [...propios, ...traidos];
  const pendientes = new Set(despues.campos.map((c) => c.id));
  return {
    punto: propios.length,
    otros: traidos.length,
    nuevos: todos.filter((c) => c.estado === 'nuevo').length,
    distintos: todos.filter((c) => c.estado === 'distinto').length,
    secciones: [...new Set(todos.map((c) => c.seccion))],
    yaEscritos: (hallazgos.campos ?? []).filter((id) => esquema.porId.has(id) && !pendientes.has(id)).length,
  };
}
