// Análisis de la ficha: todo lo que hay que resolver, en el orden en que conviene resolverlo, y cómo.
//
// Junta lo que ya calculan otras piezas (no repite su lógica):
//   - la revisión (revision.mjs): numerales sin llenar, errores, avisos y controles del formato;
//   - la propuesta de llenado (propuesta.mjs): datos de los archivos que la ficha tiene distintos y totales
//     que no cuadran con los documentos;
//   - el estado de los archivos (los que no se pudieron leer o analizar por completo).
// A eso le suma:
//   - el orden: primero aquello de lo que dependen otras observaciones (ordenar);
//   - si los archivos traen datos para cada punto, según la propuesta de llenado, que es lo que el usuario
//     puede llenar (nunca "la IA leyó N datos": ver hallazgos.mjs);
//   - con la IA, una guía paso a paso por observación (guiar), hecha con el instructivo y los documentos de
//     la biblioteca de la ficha (plantilla.contextoChat, lo mismo que usa el chat), las instrucciones de
//     sistema de la plataforma y de la ficha, lo que la ficha tiene escrito y lo que dicen los archivos.
//
// La IA aquí explica y guía; no propone valores por su cuenta. Los valores que se ofrecen al usuario salen
// de la propuesta de llenado (con su archivo y su cita), del ajuste calculado con las fórmulas (ajuste.mjs)
// o de «Proponer con IA» de la revisión, que se comprueba con las fórmulas. Si un dato no está, se dice.
//
// No depende del tipo de ficha: usa los numerales, tablas y celdas del esquema.
import { instruccionesSistema } from '../ia.mjs';
import { jsonDe } from './extractor.mjs';
import { nombrarOrigen, observacionesDeOrigen, porQueFalta } from '../ficha-origen.mjs';
import { delPunto } from './hallazgos.mjs';

/** Clases de observación a las que la IA les escribe una guía (las demás se explican solas). */
const CON_GUIA = new Set(['falta', 'error', 'aviso', 'cuadre']);
const MAX_DISTINTOS = 60;
const MAX_POR_LLAMADA = 6; // observaciones por llamada a la IA
const MAX_PASOS = 8;

const vacio = (v) => v === null || v === undefined || v === '';
const largo = (v) => typeof v === 'string' && v.trim().length > 40;
const corto = (s, n) => {
  const t = String(s ?? '').replace(/\s+/g, ' ').trim();
  return t.length > n ? `${t.slice(0, n - 1)}…` : t;
};
const mostrar = (v) => (vacio(v) ? 'vacía' : typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : `«${corto(v, 80)}»`);
const palabras = (s) => new Set(String(s ?? '').toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').match(/[\p{L}\p{N}]{3,}/gu) ?? []);
/** Dos textos que no dicen lo mismo con otra redacción: comparten menos de la mitad de sus palabras. */
const otroTexto = (a, b) => {
  const [x, y] = [palabras(a), palabras(b)];
  const comunes = [...x].filter((p) => y.has(p)).length;
  return comunes < Math.max(x.size, y.size) / 2;
};
/** Dos textos largos se muestran desde donde empiezan a diferir. */
const desdeLaDiferencia = (a, b) => {
  if (!largo(a) || !largo(b)) return [a, b];
  const [x, y] = [a, b].map((t) => t.replace(/\s+/g, ' ').trim());
  let i = 0;
  while (i < x.length && x[i] === y[i]) i++;
  i = x.lastIndexOf(' ', i) + 1;
  return i > 40 ? [`…${x.slice(i)}`, `…${y.slice(i)}`] : [x, y];
};
const soles = (n) => (typeof n === 'number' ? `S/ ${n.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : '—');
const partesCelda = (celda) => {
  const m = /^([A-Z]+)(\d+)/.exec(String(celda ?? ''));
  return m ? { col: [...m[1]].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0), fila: Number(m[2]) } : { col: 0, fila: 0 };
};

/** Por qué un archivo no aporta sus datos al análisis (null si está bien). Igual que el panel de Archivos. */
function problemaDeArchivo(a) {
  if (a.estado === 'error') return { tipo: 'lectura', texto: `No se pudo leer su contenido${a.error ? ` (${corto(a.error, 120)})` : ''}: sus datos no entran en el análisis.` };
  if (a.estado !== 'listo') return null;
  if (!a.analisis) return { tipo: 'sin-analizar', texto: 'Todavía no se analizó: sus datos no entran en el análisis.' };
  if (a.analisis.estado === 'error') return { tipo: 'error', texto: `Falló su análisis${a.analisis.error ? ` (${corto(a.analisis.error, 120)})` : ''}: sus datos no entran en el análisis.` };
  if (a.analisis.estado === 'listo' && a.analisis.incompletos?.length)
    return { tipo: 'incompleto', texto: `Se analizó a medias: faltó leer ${a.analisis.incompletos.length === 1 ? 'el numeral' : 'los numerales'} ${a.analisis.incompletos.join(', ')}.` };
  return null;
}

/**
 * Las observaciones de la ficha ahora mismo, sin IA y sin orden: una por cada cosa que hay que resolver.
 * Cada una trae `id` (estable mientras el punto exista), `firma` (cambia si cambia lo que dice) y, si es un
 * punto de la revisión, sus mismos campos (para usar con ella las correcciones de la revisión).
 * `origen`: solo en un Formato 7A, la ficha o el perfil del que sale (con `generado`, si se leyó celda por celda),
 * o null si todavía no se sabe cuál es.
 * @param {{ esquema: import('./esquema.mjs').Esquema, revision: any, propuesta: any, adjuntos?: any[], origen?: any }} p
 */
export function observacionesDe({ esquema, revision, propuesta, adjuntos = [], origen = undefined }) {
  const obs = [];
  // En un 7A «la ficha» es la de origen: lo que se analiza es «el formato».
  const Este = origen === undefined ? 'La ficha' : 'El formato';
  const ids = new Set();
  const agregar = (o) => {
    let id = o.id;
    for (let n = 2; ids.has(id); n++) id = `${o.id}#${n}`;
    ids.add(id);
    obs.push({ ...o, id });
  };

  for (const a of adjuntos) {
    const p = problemaDeArchivo(a);
    if (p) agregar({ id: `archivo|${a.id}`, clase: 'archivo', numeral: '', titulo: a.nombre, hoja: '', celda: '', archivo: a.id, mensaje: p.texto, firma: p.tipo });
  }
  if (origen === null)
    agregar({
      id: 'origen|sin',
      clase: 'aviso',
      nivel: 'aviso',
      tipo: 'origen',
      numeral: '11',
      titulo: 'Falta la ficha de origen',
      hoja: esquema.hoja,
      celda: [...esquema.porId.values()].find((c) => /^11(\.|$)/.test(String(c.seccion)))?.celda ?? '',
      mensaje: 'No sabemos de qué ficha técnica o perfil sale este formato. Súbela en Archivos para comprobar que digan lo mismo.',
      firma: 'sin',
    });
  for (const e of revision.errores ?? [])
    agregar({ ...e, id: `${e.nivel}|${e.hoja}!${e.celda}|${e.numeral}|${e.tipo}${e.regla ? `|${e.regla}` : ''}`, clase: e.nivel === 'error' ? 'error' : 'aviso', firma: e.mensaje });
  for (const f of revision.faltan ?? []) {
    // «Vacío» solo si lo está: un campo con el valor que trae el formato no está vacío, está sin confirmar.
    const fab = f.tabla ? 0 : (f.deFabrica ?? 0);
    const todos = fab > 0 && fab === f.campos;
    const enOrigen = (origen?.generado?.faltantes ?? []).filter((x) => String(x.numeral) === String(f.numeral) && (!revision.vacias || revision.vacias.has(`${esquema.hoja}!${x.celda}`)));
    agregar({
      ...f,
      id: `falta|${f.hoja}!${f.celda}|${f.numeral}`,
      clase: 'falta',
      mensaje: enOrigen.length
        ? porQueFalta(origen, enOrigen)
        : f.tabla
        ? 'La tabla está vacía.'
        : todos
          ? `${f.campos === 1 ? 'Su campo tiene el valor' : `Sus ${f.campos} campos tienen los valores`} que trae el formato y nadie ${f.campos === 1 ? 'lo' : 'los'} cambió. Confirma que ${f.campos === 1 ? 'vale' : 'valen'} para tu proyecto: si es así, marca esta observación como solucionada; si no, corríge${f.campos === 1 ? 'lo' : 'los'} en ${origen === undefined ? 'la ficha' : 'el formato'}.`
          : fab
            ? `De sus ${f.campos} campos, ${fab === 1 ? '1 tiene el valor' : `${fab} tienen el valor`} que trae el formato y ${f.campos - fab === 1 ? 'el otro está vacío' : `los otros ${f.campos - fab} están vacíos`}: nadie llenó este numeral.`
            : f.campos === 1
              ? 'Su campo está vacío.'
              : `Sus ${f.campos} campos están vacíos.`,
      // Por confirmar (todo con valores de fábrica): no es un dato que falte.
      porConfirmar: todos,
      firma: todos ? `fabrica|${fab}` : fab ? `falta|${fab}` : 'falta',
    });
  }
  if (origen) for (const o of observacionesDeOrigen({ origen, generado: origen.generado, hoja: esquema.hoja, vacias: revision.vacias, faltan: revision.faltan })) agregar(o);
  for (const k of propuesta.cuadres ?? []) {
    if (k.estado !== 'distinto') continue;
    const dif = (k.ficha ?? 0) - k.documento;
    agregar({
      id: `cuadre|${k.id}`,
      clase: 'cuadre',
      numeral: String(k.bloque ?? ''),
      titulo: k.nombre,
      hoja: k.hoja,
      celda: k.celda,
      mensaje: `Tu documento dice ${soles(k.documento)} y ${origen === undefined ? 'la ficha' : 'el formato'} da ${soles(k.ficha)}: ${dif < 0 ? 'faltan' : 'sobran'} ${soles(Math.abs(dif))}.`,
      cuadre: k.id,
      fuente: k.opciones?.[0]?.fuentes?.[0] ?? null,
      firma: `${k.documento}|${k.ficha}`,
    });
  }
  // Datos que la ficha tiene con un valor y los archivos con otro. Un texto largo redactado de otra forma no
  // contradice a la ficha (es redacción): no es una observación.
  // Salvo en un Formato 7A frente a su ficha de origen, que se copia: con lector, cualquier diferencia; leída por la
  // IA, si es otro texto (el nombre de otro proyecto).
  const contradice = (c) => {
    const o = c.opciones[0];
    if (!largo(c.actual) && !largo(o?.valor)) return true;
    return !!origen && !!o?.fuentes?.some((f) => f.origen) && (!!origen.generado || otroTexto(c.actual, o.valor));
  };
  const distintos = (propuesta.campos ?? []).filter((c) => c.estado === 'distinto' && !c.virtual && contradice(c));
  for (const c of distintos.slice(0, MAX_DISTINTOS)) {
    const o = c.opciones[0];
    const f = o?.fuentes?.find((x) => x.origen) ?? o?.fuentes?.[0];
    const [suyo, escrito] = desdeLaDiferencia(o?.valor, c.actual);
    agregar({
      id: `distinto|${c.id}`,
      clase: 'distinto',
      numeral: c.seccion,
      titulo: c.nombre,
      hoja: c.hoja,
      celda: c.celda,
      rango: c.rango,
      fila: c.fila,
      col: c.col,
      filaFin: c.filaFin,
      colFin: c.colFin,
      mensaje:
        (f?.origen && origen
          ? `${nombrarOrigen(origen).sujeto} dice ${mostrar(suyo)} y el formato dice ${mostrar(escrito)}`
          : `${Este} dice ${mostrar(c.actual)} y ${f?.nombre ? `«${corto(f.nombre, 60)}»` : 'tu archivo'} dice ${mostrar(o?.valor)}`) +
        (c.conflicto ? ' (tus archivos tampoco coinciden entre sí)' : '') +
        '.',
      campo: c.id,
      firma: `${c.actual}|${c.opciones.map((x) => x.valor).join('¦')}`,
    });
  }

  // ¿Los archivos traen datos para el punto? Lo dice la propuesta de llenado (lo que se puede llenar).
  const reales = (propuesta.campos ?? []).filter((c) => !c.virtual);
  for (const o of obs) {
    if (o.clase !== 'falta' && o.clase !== 'error' && o.clase !== 'aviso') continue;
    // Sin llenar: lo del numeral. Error o aviso: solo su celda y las celdas de las que depende (otro dato
    // del mismo numeral no lo arregla).
    const es = o.clase === 'falta' ? delPunto(esquema, o) : delPunto(esquema, { hoja: o.hoja, celda: o.celda }, o.entradas ?? []);
    const suyos = reales.filter(es);
    o.enArchivos = {
      datos: suyos.length,
      nuevos: suyos.filter((c) => c.estado === 'nuevo').length,
      distintos: suyos.filter((c) => c.estado === 'distinto').length,
      secciones: [...new Set(suyos.map((c) => c.seccion))],
    };
  }
  return obs;
}

/**
 * Ordena las observaciones para resolverlas de arriba abajo: una va después de aquellas de las que depende
 * (un control que no cuadra porque falta un dato va después de «falta llenar» ese dato). Entre las que no
 * dependen unas de otras: primero los archivos, luego el orden de la ficha (hoja, fila, columna).
 * Pone en cada una `paso` (1…n) y `antes` (ids de las que conviene resolver primero).
 */
export function ordenar(obs, esquema) {
  const hojaIdx = new Map(esquema.hojas.map((h, i) => [h, i]));
  const pos = (o) => {
    const p = partesCelda(o.celda);
    // Primero los archivos; al final los hallazgos de la IA (no los comprueba la herramienta).
    return [o.clase === 'archivo' ? 0 : o.clase === 'hallazgo' ? 2 : 1, hojaIdx.get(o.hoja) ?? 99, o.fila ?? p.fila, o.col ?? p.col];
  };
  const menor = (a, b) => {
    const x = pos(a);
    const y = pos(b);
    for (let i = 0; i < x.length; i++) if (x[i] !== y[i]) return x[i] - y[i];
    return 0;
  };
  // Celda de ingreso → campo, para saber a qué numeral o tabla pertenece una celda de la que depende un punto.
  const campoEn = new Map();
  for (const c of esquema.porId.values()) if (c.celda) campoEn.set(`${c.hoja ?? esquema.hoja}!${c.celda}`, { ...c, hoja: c.hoja ?? esquema.hoja });
  const bloquesDe = (n) => {
    try {
      return esquema.resolverBloques(n);
    } catch {
      return [];
    }
  };

  const antes = new Map(obs.map((o) => [o.id, new Set()]));
  for (const b of obs) {
    const celdas = [...(b.entradas ?? []), ...(b.decisiones ?? [])].map((e) => `${e.hoja}!${e.celda}`);
    for (const a of obs) {
      if (a === b || a.clase === 'archivo' || b.clase === 'archivo' || a.clase === 'hallazgo' || b.clase === 'hallazgo') continue;
      let depende = false;
      if (a.clase === 'falta') {
        const es = delPunto(esquema, a);
        depende = celdas.some((k) => campoEn.has(k) && es(campoEn.get(k)));
        // Un total que no cuadra con el documento se vuelve a comparar cuando su numeral esté lleno.
        if (!depende && b.clase === 'cuadre') depende = bloquesDe(a.numeral).some((x) => String(x) === String(b.numeral));
      } else if (a.clase !== 'cuadre') depende = celdas.includes(`${a.hoja}!${a.celda}`);
      if (depende) antes.get(b.id).add(a.id);
    }
  }

  // Orden topológico; entre las que ya se pueden resolver, la primera según la ficha. Si hay un ciclo
  // (dos puntos que dependen uno del otro), se corta por el orden de la ficha.
  const quedan = [...obs].sort(menor);
  const hechos = new Set();
  const orden = [];
  while (quedan.length) {
    let i = quedan.findIndex((o) => [...antes.get(o.id)].every((x) => hechos.has(x)));
    if (i < 0) i = 0;
    const [o] = quedan.splice(i, 1);
    hechos.add(o.id);
    orden.push(o);
  }
  orden.forEach((o, i) => {
    o.paso = i + 1;
    o.antes = orden.filter((x) => antes.get(o.id).has(x.id) && x.paso < i + 1).map((x) => x.id);
  });
  return orden;
}

const REGLAS_ANALISIS = [
  '',
  'TAREA DE AHORA: análisis de la ficha. La plataforma ya revisó la ficha y encontró observaciones; tú explicas al formulador cómo resolver cada una, paso a paso.',
  '- Cada paso es una acción concreta y va en el orden en que hay que hacerla: qué celda o tabla, qué va ahí y de dónde sale el dato (qué documento, anexo, sistema oficial o norma).',
  '- Usa solo lo que se te entrega: el instructivo, los fragmentos de documentos de referencia, el estado actual de la ficha y lo que dicen los archivos del usuario.',
  '- NO propongas un valor salvo que esté en «Lo que dicen los archivos del usuario» o se calcule con datos que ya están en la ficha; cuando lo hagas, di de qué archivo o de qué celdas sale. Si el dato no está en lo que se te entrega, dilo con claridad («este dato no está en tus archivos») e indica dónde se consigue. Nunca inventes valores, montos, porcentajes, códigos ni normas.',
  '- Si un campo tiene lista desplegable, nombra exactamente sus valores permitidos.',
  '- Si la observación es un control del formato que no cuadra, explica qué compara el control y qué celdas de ingreso hay que revisar; no des un monto que no puedas justificar con los datos entregados.',
  '- Escribe para alguien que llena la ficha por primera vez: frases cortas, sin jerga, sin Markdown.',
  `- Entre 2 y ${MAX_PASOS} pasos por observación.`,
  'En esta tarea respondes solo con un objeto JSON válido, sin texto antes ni después:',
  '{"observaciones":[{"id":"<id tal cual>","resumen":"<1 o 2 oraciones: qué pasa y qué hay que hacer>","pasos":["<paso 1>","<paso 2>"],"fuente":"<dónde se consigue el dato si no está en la ficha ni en los archivos; vacío si no aplica>"}]}',
].join('\n');

/** Numeral del instructivo que corresponde a una observación (ella misma, un padre, o el de su tabla). */
function seccionDe(plantilla, esquema, o) {
  const candidatos = [];
  let k = String(o.numeral ?? '');
  const tabla = esquema.tablas.get(k);
  while (k) {
    candidatos.push(k);
    const i = k.lastIndexOf('.');
    if (i < 0) break;
    k = k.slice(0, i);
  }
  if (tabla?.seccion) candidatos.push(String(tabla.seccion), String(tabla.seccion).split('.')[0]);
  return candidatos.find((x) => plantilla.seccionPorId.has(x)) ?? null;
}

/**
 * Contexto de un grupo de observaciones del mismo numeral: instructivo y documentos (plantilla.contextoChat),
 * lo que la ficha tiene en ese numeral, lo que dicen los archivos y las observaciones.
 */
function contextoDe({ plantilla, esquema, seccion, lote, actuales, documentos }) {
  const consulta = [...new Set(lote.flatMap((o) => [o.titulo, corto(o.mensaje, 160)]))].join(' ');
  const base = plantilla.contextoChat({ campoId: null, seccionId: seccion, pregunta: consulta });
  const valor = (h, c) => actuales.get(h)?.get(c);
  const campos = [...esquema.porId.values()].filter((c) => c.celda && !c.virtual).map((c) => ({ ...c, hoja: c.hoja ?? esquema.hoja }));

  // Campos del numeral de cada observación y celdas de las que dependen.
  const elegidos = new Map();
  for (const o of lote) {
    const es = o.clase === 'falta' ? delPunto(esquema, o) : delPunto(esquema, { hoja: o.hoja, celda: o.celda, numeral: o.clase === 'cuadre' ? '' : o.numeral }, o.entradas ?? []);
    for (const c of campos) if (elegidos.size < 70 && es(c)) elegidos.set(c.id, c);
  }
  const lineas = [...elegidos.values()].map((c) => `${esquema.linea(c)} | ahora: ${mostrar(valor(c.hoja, c.celda))}`);
  const dicen = [];
  for (const c of elegidos.values())
    for (const d of (documentos.get(c.id) ?? []).slice(0, 3))
      if (dicen.length < 45) dicen.push(`${c.id} | ${mostrar(d.valor)} | ${d.archivo}${d.cita ? ` | «${corto(d.cita, 140)}»` : ''}`);

  const describir = (o) => {
    const dep = (o.entradas ?? [])
      .slice(0, 8)
      .map((e) => `${e.hoja === o.hoja ? '' : `${e.hoja}!`}${e.celda} ${corto(e.nombre, 70)}${e.filaRotulo ? ` (fila «${corto(e.filaRotulo, 50)}»)` : ''} = ${mostrar(e.valor)}`);
    const tipo = { falta: 'falta llenar', error: 'hay que corregir', aviso: 'hay que revisar', cuadre: 'no cuadra con el documento del usuario' }[o.clase];
    return (
      `- id: ${o.id}\n  tipo: ${tipo}\n  lugar: ${o.numeral ? `numeral ${o.numeral} ` : ''}${corto(o.titulo, 120)} (${o.hoja}, celda ${o.rango ?? o.celda})\n  dice: ${corto(o.mensaje, 400)}` +
      (dep.length ? `\n  depende de: ${dep.join('; ')}` : '') +
      (o.enArchivos ? `\n  datos de los archivos listos para llenar aquí: ${o.enArchivos.datos}` : '')
    );
  };

  const texto = [
    base.texto,
    lineas.length ? `## Estado actual de la ficha (celda | numeral | qué es | regla | valor de ahora)\n${lineas.join('\n')}` : '',
    `## Lo que dicen los archivos del usuario (celda | valor | archivo | cita)\n${dicen.length ? dicen.join('\n') : 'Ningún archivo analizado trae datos para estas celdas.'}`,
    `## Observaciones por resolver\n${lote.map(describir).join('\n')}`,
  ]
    .filter(Boolean)
    .join('\n\n');
  return { texto, fuentes: base.fuentes };
}

/**
 * Guías de la IA para las observaciones que la necesitan: una llamada por numeral (hasta MAX_POR_LLAMADA
 * observaciones cada una), varias a la vez. Devuelve Map id → { resumen, pasos, fuente, fuentes }.
 * Las que fallan no están en el mapa (se dice en `fallas`): el resto del análisis vale igual.
 * @param {{ plantilla, esquema, observaciones: any[], actuales: Map, documentos: Map, proveedor, modelo?,
 *   reglas?: string, simultaneas?: number, alAvanzar?: (hechas: number, total: number) => void, signal?: AbortSignal }} p
 */
export async function guiar({ plantilla, esquema, observaciones, actuales, documentos, proveedor, modelo, simultaneas = 3, alAvanzar = () => {}, signal, reglas = '' }) {
  const porSeccion = new Map();
  for (const o of observaciones) {
    if (!CON_GUIA.has(o.clase)) continue;
    const s = seccionDe(plantilla, esquema, o) ?? `·${o.hoja}`;
    if (!porSeccion.has(s)) porSeccion.set(s, []);
    porSeccion.get(s).push(o);
  }
  const lotes = [];
  for (const [s, lista] of porSeccion) for (let i = 0; i < lista.length; i += MAX_POR_LLAMADA) lotes.push({ seccion: s.startsWith('·') ? null : s, lote: lista.slice(i, i + MAX_POR_LLAMADA) });

  const sistema = instruccionesSistema(plantilla.instruccionesIa()) + '\n' + REGLAS_ANALISIS + (reglas ? `\n${reglas}` : '');
  const guias = new Map();
  const fallas = [];
  let hechas = 0;
  const total = lotes.reduce((n, l) => n + l.lote.length, 0);
  alAvanzar(0, total);

  async function uno({ seccion, lote }) {
    try {
      const ctx = contextoDe({ plantilla, esquema, seccion, lote, actuales, documentos });
      const texto = await proveedor.completar({
        sistema,
        contexto: ctx.texto,
        mensajes: [{ rol: 'usuario', texto: `Explica cómo resolver ${lote.length === 1 ? 'la observación' : `las ${lote.length} observaciones`} de «Observaciones por resolver». Responde con el JSON pedido, con los mismos id.` }],
        modelo,
        signal,
      });
      const r = jsonDe(texto);
      const porId = new Map((Array.isArray(r.observaciones) ? r.observaciones : []).map((x) => [String(x?.id ?? ''), x]));
      for (const o of lote) {
        const x = porId.get(o.id) ?? (lote.length === 1 ? [...porId.values()][0] : null);
        const pasos = (Array.isArray(x?.pasos) ? x.pasos : [])
          .filter((p) => typeof p === 'string' && p.trim())
          .slice(0, MAX_PASOS)
          .map((p) => corto(p.replace(/^\s*(paso\s*)?\d+[.):-]\s*/i, ''), 500));
        if (!pasos.length) {
          fallas.push(o.id);
          continue;
        }
        guias.set(o.id, { resumen: corto(x.resumen, 400), pasos, fuente: corto(x.fuente, 300), fuentes: ctx.fuentes.slice(0, 4) });
      }
    } catch (e) {
      if (signal?.aborted) throw e;
      console.warn(`[analisis] guía de ${seccion ?? 'un anexo'}: ${e.message}`);
      fallas.push(...lote.map((o) => o.id));
    } finally {
      hechas += lote.length;
      alAvanzar(hechas, total);
    }
  }

  const cola = [...lotes];
  await Promise.all(
    Array.from({ length: Math.min(simultaneas, cola.length) }, async () => {
      for (let l = cola.shift(); l; l = cola.shift()) await uno(l);
    }),
  );
  return { guias, fallas, llamadas: lotes.length };
}

/** ¿La clase de observación lleva guía de la IA? */
export const llevaGuia = (clase) => CON_GUIA.has(clase);
