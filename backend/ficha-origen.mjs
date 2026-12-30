// Ficha de origen de un Formato 7A: la ficha técnica o el perfil del que sale. Es uno más de los archivos de la IA
// (backend/adjuntos.mjs), con un papel especial: sus datos van primero, y en «Archivos» se muestra aparte.
//
//   - Ficha de la plataforma: ProyectaFácil dice cuál es; se guarda una copia de su Excel (rol «origen», `vinculada`).
//   - Archivo del usuario: si es el Excel de una ficha conocida, se reconoce por sus hojas y sus rótulos, sin IA; si es
//     otra cosa (el PDF de una ficha, un perfil en Word), lo dice la IA al analizarlo (ver extractor.mjs).
//
// Si la ficha tiene lector (formato7a-fichas.mjs), sus datos salen con él, exactos y sin IA. Las demás se analizan
// como cualquier archivo.
import { abrirLibro } from './xlsx-celdas.mjs';
import { componer, fichasCon7A } from './formato7a.mjs';
import { leerProyecto, norma } from './formato7a-fichas.mjs';
import { VERSION_ESQUEMA } from './llenado/esquema.mjs';

/** Plantillas de las que puede salir un proyecto: fichas técnicas (no los formatos ni las IOARR). */
export const esFichaTecnica = (id) => /^ft[egs]-/.test(id ?? '');

const PARECIDO_MINIMO = 0.8; // de cada hoja: el formato oficial de riego tiene una con 0.84
const MIN_ROTULO = 6; // letras: «X», «Sí» o «S/» están en cualquier parte

/**
 * Qué parte de los rótulos de una hoja del formato en blanco está en la misma celda del archivo (0 a 1). Las plantillas de aquí
 * pueden tener más filas que el Excel oficial, o ser de otra versión: con las filas corridas, un lector que va a celdas
 * fijas leería otra cosa sin darse cuenta.
 * @param {{ hoja: Function, nombres: string[] }} blanco libro del formato en blanco
 * @param {{ hoja: Function, nombres: string[] }} libro
 * @param {string} h hoja que se compara
 * @param {Set<string>} deIngreso "hoja!celda" que llena la persona (no son rótulos)
 */
export function parecido(blanco, libro, h, deIngreso) {
  const a = blanco.hoja(h);
  const b = libro.hoja(h);
  if (!a || !b) return 0;
  let total = 0;
  let iguales = 0;
  for (const [celda, v] of a) {
    if (typeof v !== 'string' || v.trim().length < MIN_ROTULO || a.formulas.has(celda) || deIngreso.has(`${h}!${celda}`)) continue;
    total++;
    if (norma(b.get(celda) ?? '') === norma(v)) iguales++;
  }
  return total ? iguales / total : 1; // una hoja sin rótulos no dice nada
}

/** Fecha guardada por Excel (46023) como la escribe una persona (01/01/2026): así la recibe la revisión. */
function fechaEscrita(n) {
  const f = new Date(Math.round((n - 25569) * 86400000));
  return [f.getUTCDate(), f.getUTCMonth() + 1].map((x) => String(x).padStart(2, '0')).join('/') + `/${f.getUTCFullYear()}`;
}

/**
 * ¿De qué ficha técnica conocida es este Excel, y se puede leer con su lector?
 * @param {import('./conocimiento/registro.mjs').Registro} registro
 * @returns {Promise<{ plantilla: string, nombre: string, exacta: boolean } | null>}
 */
export async function reconocerFicha(registro, ruta) {
  const id = await registro.reconocer(ruta);
  if (!esFichaTecnica(id)) return null;
  const p = registro.get(id);
  let exacta = false;
  if (fichasCon7A().includes(id) && p.rutaBase) {
    const [blanco, libro] = await Promise.all([abrirLibro(p.rutaBase), abrirLibro(ruta)]);
    const hojas = p.manifiesto.reconocer?.hojas ?? [p.manifiesto.hojaPrincipal];
    const deIngreso = new Set(p.campos.map((c) => `${c.hoja ?? p.manifiesto.hojaPrincipal}!${c.celda}`));
    exacta = hojas.every((h) => parecido(blanco, libro, h, deIngreso) >= PARECIDO_MINIMO);
  }
  return { plantilla: id, nombre: p.manifiesto.nombre, exacta };
}

/**
 * Datos del 7A que salen de una ficha con lector, como los del análisis de un archivo (<id>.datos.json).
 * `exacto`: la propuesta los toma tal cual, sin las comprobaciones que se le hacen a lo que lee la IA.
 */
export async function datosDeFicha({ ruta, ficha, mapa, campos }) {
  const t0 = Date.now();
  const { valores, dondes, calculados, faltantes, avisos } = componer(leerProyecto(ficha, await abrirLibro(ruta)), mapa);
  const campoDe = new Map(campos.map((c) => [c.celda, c]));
  const calculo = new Map(calculados.map((x) => [x.celda, x.texto]));
  const datos = [];
  const proyecto = String(valores.get(mapa.nombre ?? 'C11') ?? '').replace(/\s+/g, ' ');
  for (const [celda, v] of valores) {
    const c = campoDe.get(celda);
    if (!c) continue;
    const valor = c.validacion?.tipo === 'fecha' && typeof v === 'number' ? fechaEscrita(v) : v;
    datos.push({ campo: celda, valor, cita: dondes.get(celda) ?? '', nota: calculo.get(celda) ?? null });
  }
  return {
    version: VERSION_ESQUEMA,
    exacto: true,
    corrige: false,
    resumen: proyecto ? `Ficha técnica del proyecto «${proyecto.slice(0, 220)}»` : '',
    numerales: [...new Set(datos.map((d) => campoDe.get(d.campo).seccion))],
    datos,
    filas: [],
    totales: [],
    descartados: [],
    generado: { calculados, faltantes, avisos },
    ms: Date.now() - t0,
  };
}

/** Cómo se nombra en los textos: «La ficha técnica de la que se origina» o «El perfil del que se origina». */
export const nombrarOrigen = (o) =>
  o.tipo === 'perfil'
    ? { corto: 'el perfil', sujeto: 'El perfil del que se origina', ahi: 'en el perfil' }
    : { corto: 'la ficha técnica', sujeto: 'La ficha técnica de la que se origina', ahi: 'en la ficha técnica' };

/** Lo que hay que hacer con un dato que está mal o falta en la ficha, según de dónde vino. */
const corregirAlli = (o) =>
  o.como === 'plataforma'
    ? `corrígelo ${nombrarOrigen(o).ahi} y pulsa «Actualizar» en Contexto IA → Archivos`
    : `corrígelo ${nombrarOrigen(o).ahi} y aquí`;

/**
 * Observaciones de un Formato 7A que salen de compararlo con su ficha de origen: lo que ella no trae (`faltantes`, solo
 * si la celda sigue vacía) y lo que hay que revisar al pasarlo (`avisos`).
 * @param {{ origen: any, generado?: any, hoja: string, vacias?: Map<string, string>, faltan?: any[] }} p
 */
export function observacionesDeOrigen({ origen, generado, hoja, vacias = new Map(), faltan = [] }) {
  const n = nombrarOrigen(origen);
  const conNumeral = new Set(faltan.map((f) => String(f.numeral)));
  const base = (x) => ({ clase: 'aviso', nivel: 'aviso', tipo: 'origen', numeral: String(x.numeral), hoja, celda: x.celda });
  return [
    ...(generado?.faltantes ?? [])
      .filter((x) => vacias.has(`${hoja}!${x.celda}`) && !conNumeral.has(String(x.numeral)))
      .map((x) => ({ ...base(x), id: `origen|falta|${x.celda}`, titulo: x.nombre, mensaje: porQueFalta(origen, [x]), firma: x.enFicha ?? '' })),
    ...(generado?.avisos ?? []).map((x, i) => ({ ...base(x), id: `origen|aviso|${x.celda}|${i}`, titulo: `Revisa lo que se pasó de ${n.corto}`, mensaje: x.texto, firma: x.texto })),
  ];
}

/** Por qué un dato del formato está vacío, si la ficha de origen se leyó celda por celda. */
export function porQueFalta(origen, xs) {
  if (xs.every((x) => /lo marca la persona/i.test(x.nombre))) return 'Lo marca la persona responsable de la Unidad Formuladora.';
  const n = nombrarOrigen(origen);
  const vacios = xs.filter((x) => x.enFicha);
  const de = vacios.length ? vacios : xs;
  const varios = de.length > 1;
  const nombres = de.slice(0, 2).map((x) => (/^¿/.test(x.nombre) ? x.nombre : x.nombre.charAt(0).toLowerCase() + x.nombre.slice(1)));
  const falta = `Falta${varios ? 'n' : ''}: ${nombres.join(de.length > 2 ? ', ' : ' y ')}${de.length > 2 ? ` y ${de.length - 2} más` : ''}.`.replace(/\?\.$/, '?');
  const [lo, los] = varios ? ['los', 'los'] : ['lo', 'lo'];
  if (!vacios.length) return `${falta} ${n.sujeto} no ${lo} trae: complétal${varios ? 'os' : 'o'} aquí.`;
  return `${falta} ${n.sujeto} ${los} tiene vací${varios ? 'os' : 'o'} (${vacios[0].enFicha.replace(/\s*\((?:se calcula|la demanda)[^)]*\)$/, '')}). Complétal${varios ? 'os' : 'o'} ahí${origen.como === 'plataforma' ? ' y actualiza el formato' : ' y aquí'}.`;
}

/** Lo que la IA debe saber de la ficha de origen al analizar un Formato 7A (se suma a sus instrucciones). */
export function reglasDeOrigen(origen) {
  if (!origen)
    return [
      '- El documento que se analiza es el Formato 7A: llámalo «el formato», nunca «la ficha».',
      '- Todavía no se sabe de qué ficha técnica o perfil se origina: si hace falta, pide que se suba en Contexto IA → Archivos.',
    ].join('\n');
  const n = nombrarOrigen(origen);
  return [
    `- El documento que se analiza es el Formato 7A: llámalo «el formato», nunca «la ficha». Se origina de ${n.corto} «${origen.nombre}»: cuando hables de ese documento di «${n.corto}».`,
    `- El formato debe decir lo mismo que ${n.corto}. Si un dato está mal o falta en ${n.corto}, la indicación es: ${corregirAlli(origen)}. Si ${n.corto} no pide ese dato, se completa solo en el formato.`,
    '- Sé breve: resumen de una oración y de 2 a 4 pasos por observación, con palabras de todos los días.',
  ].join('\n');
}

/** Cuánto coincide el formato con su ficha: { datos, iguales, distintos, porLlenar }. */
export function coincidencia(origen, propuesta) {
  const suyos = (propuesta?.campos ?? []).filter((c) => !c.virtual && c.opciones.some((o) => o.fuentes.some((f) => f.adjunto === origen.id)));
  const distintos = suyos.filter((c) => c.estado === 'distinto').length;
  const porLlenar = suyos.length - distintos;
  return { datos: origen.datos ?? 0, iguales: Math.max(0, (origen.datos ?? 0) - suyos.length), distintos, porLlenar };
}

/** La ficha de origen y cómo quedó el formato frente a ella, para el análisis profundo. */
export function textoDeOrigen(origen, propuesta) {
  const n = nombrarOrigen(origen);
  const c = coincidencia(origen, propuesta);
  const g = origen.generado ?? {};
  const valor = (v) => (v === null || v === undefined || v === '' ? 'vacío' : String(v).replace(/\s+/g, ' ').slice(0, 160));
  const distintos = (propuesta?.campos ?? [])
    .filter((x) => x.estado === 'distinto')
    .flatMap((x) => x.opciones.filter((o) => o.fuentes.some((f) => f.adjunto === origen.id)).slice(0, 1).map((o) => `- ${x.celda} | ${x.seccion} | ${x.nombre} | el formato dice: ${valor(x.actual)} | ${n.corto} dice: ${valor(o.valor)}`))
    .slice(0, 40);
  const lista = (titulo, xs) => (xs?.length ? `${titulo}\n${xs.slice(0, 30).join('\n')}` : '');
  return [
    `## ${n.sujeto} el formato: ${origen.nombre} (${origen.archivo})`,
    `De ${n.corto} salen ${c.datos} datos: ${c.iguales} están iguales en el formato, ${c.distintos} dicen otra cosa y ${c.porLlenar} faltan pasar.`,
    lista('Dicen otra cosa:', distintos),
    lista(`Lo que ${n.corto} no trae:`, g.faltantes?.map((x) => `- ${x.numeral} ${x.nombre}${x.enFicha ? ` (vacío en ${x.enFicha})` : ''}`)),
    lista('Lo que se calculó o ajustó al pasarlo:', [...(g.calculados ?? []), ...(g.avisos ?? [])].map((x) => `- ${x.numeral}: ${x.texto}`)),
  ]
    .filter(Boolean)
    .join('\n');
}

/**
 * Cuál de los archivos es la ficha de origen: la que dijo la plataforma o eligió la persona; si no, la mejor de las que
 * se reconocieron (el Excel de una ficha conocida antes que lo que cree la IA, y entre iguales la que trajo más datos).
 * @param {Array<{ id: string, rol?: string, ficha?: any, analisis?: any }>} lista
 */
export function origenDe(lista) {
  const fijada = lista.find((a) => a.rol === 'origen');
  if (fijada) return fijada;
  const peso = (a) => [a.ficha.como === 'formato' ? 1 : 0, a.analisis?.campos ?? 0];
  return (
    lista
      .filter((a) => a.ficha)
      .sort((a, b) => {
        const [x, y] = [peso(a), peso(b)];
        return y[0] - x[0] || y[1] - x[1];
      })[0] ?? null
  );
}
