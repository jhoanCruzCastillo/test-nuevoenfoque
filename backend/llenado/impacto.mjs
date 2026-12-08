// Consecuencias de los datos de una ficha: qué decisiones y controles del formato mueve un campo, qué
// escribiría el formato con cada opción y qué arregla o rompe un cambio. Sale del mapa de condiciones
// (mapa.mjs) y de las fórmulas del propio Excel (formula.mjs), sin reglas escritas para ninguna ficha.
// Lo usan la guía campo por campo, el panel de llenado y la IA (extracción, chat y propuestas).
//
//   impactoEn:  cadena de decisiones que mueve un campo (con lo que habilitan), controles que mueve y, si
//               es una lista, las opciones agrupadas por lo que provocan.
//   efectos:    qué controles arregla o rompe un conjunto de cambios, y qué decisiones cambian.
//   consecuenciasDePlantilla: una línea por campo decisivo, calculada en la ficha en blanco, para la IA.
import fsp from 'node:fs/promises';
import { leerHojas } from '../xlsx-celdas.mjs';
import { ocultasDe } from '../xlsx-filas.mjs';
import { evaluarFormula, NoSoportada } from './formula.mjs';
import { ALERTA, esDecisiva, mapaDe, precedentes } from './mapa.mjs';
import { clave } from './valores.mjs';

const MAX_OPCIONES = 40;
const MAX_PROFUNDIDAD = 12; // celdas calculadas entre el campo y lo que se anticipa
const MAX_CADENA = 12;
const MAX_CONTROLES = 10;

const separar = (k) => {
  const i = k.lastIndexOf('!');
  return [k.slice(0, i), k.slice(i + 1)];
};
const vacia = (v) => v === undefined || v === null || String(v).trim() === '';
/** ¿El valor es un aviso del formato? («NO PROCEDE…», «CORREGIR…», «X» de un control). */
export const avisa = (v) => typeof v === 'string' && (ALERTA.test(v) || /^x$/i.test(v.trim()));

/**
 * Lo que hace falta para anticipar consecuencias en una ficha: su mapa, sus valores guardados y lo que
 * no muestra.
 * @param {{ plantilla: any, esquema: import('./esquema.mjs').Esquema, ruta: string }} p
 */
export async function contextoDe({ plantilla, esquema, ruta }) {
  const [mapa, actuales, libro] = await Promise.all([mapaDe(plantilla, esquema), leerHojas(ruta, esquema.hojas), fsp.readFile(ruta)]);
  return armarContexto(mapa, actuales, ocultasDe(libro, esquema.hojas), esquema);
}

function armarContexto(mapa, actuales, ocultas, esquema) {
  return {
    mapa,
    esquema,
    guardado: (h, c) => actuales.get(h)?.get(c),
    formula: (h, c) => actuales.get(h)?.formula?.(c),
    visible: (n) => !ocultas.get(n.hoja)?.oculta(n.fila, n.col),
  };
}

/**
 * Valor de cada objetivo en cada escenario (un Map "hoja!celda" → valor por escenario): las fórmulas que
 * dependen de las celdas cambiadas se recalculan; las demás conservan su valor guardado.
 * @returns {{ resultados: any[][], fallas: number }}  '?' donde la fórmula no se pudo calcular
 */
export function simular(ctx, escenarios, objetivos) {
  const cambiadas = new Set(escenarios.flatMap((m) => [...m.keys()]));
  const dependeMemo = new Map();
  const depende = (k, prof = 0) => {
    if (cambiadas.has(k)) return true;
    if (dependeMemo.has(k)) return dependeMemo.get(k);
    if (prof > MAX_PROFUNDIDAD) return false;
    dependeMemo.set(k, false); // ciclos: mientras se calcula, no depende
    const [h, c] = separar(k);
    const f = ctx.formula(h, c);
    const r = !!f && precedentes(f, h).some(([h2, c2]) => depende(`${h2}!${c2}`, prof + 1));
    dependeMemo.set(k, r);
    return r;
  };

  let fallas = 0;
  const resultados = escenarios.map((cambios) => {
    const memo = new Map();
    const enCurso = new Set();
    const valor = (h, c) => {
      const k = `${h}!${c}`;
      if (cambios.has(k)) return cambios.get(k);
      if (memo.has(k)) return memo.get(k);
      const f = ctx.formula(h, c);
      if (!f || !depende(k)) return ctx.guardado(h, c);
      if (enCurso.has(k)) throw new NoSoportada('referencia circular');
      enCurso.add(k);
      try {
        const v = evaluarFormula(f, h, valor);
        memo.set(k, v);
        return v;
      } finally {
        enCurso.delete(k);
      }
    };
    return objetivos.map((n) => {
      try {
        const v = valor(n.hoja, n.celda);
        return v === undefined ? null : v;
      } catch (e) {
        if (!(e instanceof NoSoportada)) throw e;
        fallas++;
        return '?';
      }
    });
  });
  return { resultados, fallas };
}

const lugar = (ctx, n) => ({
  hoja: n.hoja,
  celda: n.celda,
  fila: n.fila,
  col: n.col,
  rotulo: ctx.mapa.rotulo(n.hoja, n.celda),
  valor: ctx.guardado(n.hoja, n.celda) ?? null,
});

/**
 * Qué mueve el campo de `hoja!celda`.
 *   cadena:     decisiones que dependen del campo y todo lo que cuelga de ellas, con su valor actual y las
 *               otras celdas de ingreso vacías de las que también dependen.
 *   controles:  controles del formato que el campo mueve (los «OK» / «X», «CORREGIR…»), con su estado.
 *   escenarios: para un campo de lista con decisiones, las opciones agrupadas por lo que provocan.
 * @param {string[] | null} opciones  valores a probar (por defecto los de la lista del campo)
 */
export function impactoEn(ctx, hoja, celda, opciones = null) {
  const { mapa, esquema } = ctx;
  const key = `${hoja}!${celda}`;
  const alcance = mapa.alcance(key);
  const nodos = [...alcance.keys()].map((k) => mapa.nodos.get(k)).filter(Boolean);
  const orden = (a, b) => alcance.get(a.key) - alcance.get(b.key) || esquema.hojas.indexOf(a.hoja) - esquema.hojas.indexOf(b.hoja) || a.fila - b.fila || a.col - b.col;

  const enCadena = new Set();
  for (const n of nodos.filter(esDecisiva)) {
    const pila = [n.key];
    while (pila.length) {
      const k = pila.pop();
      if (enCadena.has(k) || !alcance.has(k)) continue;
      enCadena.add(k);
      pila.push(...(mapa.nodos.get(k)?.hijos ?? []));
    }
  }
  // Lo que la ficha no muestra no se enseña (sí cuenta para calcular lo demás).
  const cadenaNodos = nodos.filter((n) => enCadena.has(n.key) && ctx.visible(n)).sort(orden).slice(0, MAX_CADENA);
  const cadena = cadenaNodos.map((n) => ({
    ...lugar(ctx, n),
    nivel: alcance.get(n.key),
    avisa: avisa(ctx.guardado(n.hoja, n.celda)),
    faltan: n.entradas
      .filter((e) => e !== key && vacia(ctx.guardado(...separar(e))))
      .slice(0, 4)
      .map((e) => {
        const [h, c] = separar(e);
        return { hoja: h, celda: c, nombre: mapa.ingreso.get(e)?.etiqueta ?? '' };
      }),
  }));
  const controles = nodos
    .filter((n) => !enCadena.has(n.key) && ctx.visible(n))
    .sort(orden)
    .slice(0, MAX_CONTROLES)
    .map((n) => ({ ...lugar(ctx, n), avisa: avisa(ctx.guardado(n.hoja, n.celda)) }));

  const campo = mapa.ingreso.get(key);
  const ops = (opciones ?? (campo?.validacion?.tipo === 'lista' ? campo.validacion.valores : [])).slice(0, MAX_OPCIONES);
  const actual = ctx.guardado(hoja, celda);
  let escenarios = null;
  let nota = null;
  if (cadena.length && ops.length) {
    const r = simular(ctx, ops.map((o) => new Map([[key, o]])), cadenaNodos);
    const grupos = new Map();
    for (const [i, op] of ops.entries()) {
      const res = r.resultados[i];
      const k = JSON.stringify(res);
      if (!grupos.has(k)) grupos.set(k, { opciones: [], actual: false, resultados: res, avisan: res.map(avisa) });
      const g = grupos.get(k);
      g.opciones.push(op);
      if (!vacia(actual) && clave(op) === clave(actual)) g.actual = true;
    }
    escenarios = [...grupos.values()];
    // Con el valor que ya tiene, la simulación debe dar lo mismo que calculó la ficha: si no, se avisa.
    const iActual = ops.findIndex((o) => !vacia(actual) && clave(o) === clave(actual));
    if (r.fallas) nota = 'Algunas fórmulas usan funciones que la guía no sabe calcular: esos resultados salen como «?».';
    else if (iActual >= 0 && cadenaNodos.some((n, j) => r.resultados[iActual][j] !== null && clave(r.resultados[iActual][j]) !== clave(ctx.guardado(n.hoja, n.celda) ?? '')))
      nota = 'Lo anticipado no coincide del todo con lo que muestra la ficha ahora (puede faltar guardar): tómalo como referencia.';
  }
  return { hoja, celda, valor: actual ?? null, decide: cadena.length > 0, cadena, controles, escenarios, nota };
}

/** Atajo: lee la ficha y calcula el impacto de un campo (ruta GET /llenado/impacto). */
export async function impactoDeCampo({ plantilla, esquema, ruta, hoja, celda }) {
  return impactoEn(await contextoDe({ plantilla, esquema, ruta }), hoja, celda);
}

const corto = (v, n = 90) => {
  const s = String(v ?? '');
  return s.length > n ? `${s.slice(0, n - 1)}…` : s;
};
const nombreNodo = (n) => `${n.celda}${n.rotulo ? ` «${corto(n.rotulo, 60)}»` : ''}`;

/** El impacto en texto, para la IA (chat sobre un campo). '' si el campo no mueve nada. */
export function textoDeImpacto(im) {
  const out = [];
  if (im.escenarios?.length) {
    out.push('Este campo decide el camino de la ficha. Según la opción, el formato escribe (calculado con las fórmulas y los demás datos actuales):');
    for (const g of im.escenarios) {
      const quien = g.opciones.length === 1 ? `Con «${corto(g.opciones[0], 120)}»` : `Con cualquiera de: ${g.opciones.map((o) => `«${corto(o, 70)}»`).join(', ')}`;
      out.push(`- ${quien}${g.actual ? ' (es la respuesta actual)' : ''} → ${im.cadena.map((n, j) => `${nombreNodo(n)} = ${corto(g.resultados[j])}`).join('; ')}${g.avisan.includes(true) ? ' [termina en un aviso]' : ''}`);
    }
  } else if (im.cadena.length) {
    out.push('De este campo dependen estas decisiones del formato (valor actual):');
    for (const n of im.cadena) out.push(`- ${nombreNodo(n)} = ${corto(n.valor)}`);
  }
  const faltan = [...new Map(im.cadena.flatMap((n) => n.faltan).map((f) => [`${f.hoja}!${f.celda}`, f])).values()];
  if (faltan.length) out.push(`El resultado final también depende de celdas aún vacías: ${faltan.map((f) => `${f.celda}${f.nombre ? ` (${corto(f.nombre, 60)})` : ''}`).join(', ')}.`);
  if (im.controles.length) {
    out.push('Controles del formato que mueve este campo (estado actual):');
    for (const n of im.controles) out.push(`- ${n.hoja}!${nombreNodo(n)} = ${corto(n.valor, 60)}${n.avisa ? ' (no cuadra)' : ''}`);
  }
  return out.join('\n');
}

/**
 * Qué provoca un conjunto de cambios ("hoja!celda" → valor) en los controles y decisiones que mueven:
 *   arregla:  controles que avisan ahora y dejan de avisar.
 *   rompe:    controles que no avisan ahora y pasan a avisar.
 *   cambia:   decisiones que cambian de valor.
 *   dudoso:   no se pudo calcular algo (fórmulas que no se saben evaluar): no afirmar nada.
 * El «antes» también se calcula (con los valores actuales de las celdas cambiadas), para comparar con las
 * mismas fórmulas; si no coincide con lo guardado, ese nodo no cuenta.
 */
export function efectos(ctx, cambios) {
  const { mapa } = ctx;
  const claves = new Set();
  for (const k of cambios.keys()) for (const n of mapa.alcance(k).keys()) claves.add(n);
  const objetivos = [...claves].map((k) => mapa.nodos.get(k)).filter((n) => n && ctx.visible(n));
  if (!objetivos.length) return { arregla: [], rompe: [], cambia: [], dudoso: false };
  const antes = new Map([...cambios.keys()].map((k) => [k, ctx.guardado(...separar(k))]));
  const r = simular(ctx, [antes, cambios], objetivos);
  const out = { arregla: [], rompe: [], cambia: [], dudoso: r.fallas > 0 };
  objetivos.forEach((n, j) => {
    const [a, d] = [r.resultados[0][j], r.resultados[1][j]];
    if (a === '?' || d === '?') return;
    if (clave(a ?? '') !== clave(ctx.guardado(n.hoja, n.celda) ?? '')) return; // el cálculo no reproduce la ficha
    if (clave(a ?? '') === clave(d ?? '')) return;
    const x = { ...lugar(ctx, n), antes: a, despues: d };
    if (avisa(a) && !avisa(d)) out.arregla.push(x);
    else if (!avisa(a) && avisa(d)) out.rompe.push(x);
    else if (esDecisiva(n)) out.cambia.push(x);
  });
  return out;
}

/** "A1.2 Tipo de Inversión" → "Tipo de Inversión" (el numeral ya se ve en la celda). */
const sinNumeral = (s) => s.replace(/^[A-Z]{0,3}\d+(?:\.\d+)*\.?\s+/, '').replace(/:$/, '');

/**
 * Lo que provoca cada opción de los campos decisivos de una propuesta de llenado. Cada opción se prueba
 * con los demás campos decisivos en su primera opción (lo que se llenaría junto), no con la ficha vacía.
 * @param {{ hoja: string, celda: string, opciones: any[] }[]} campos
 * @returns {{ texto: string, avisa: boolean }[][]}  por campo, por opción (null si no mueve nada)
 */
export function consecuenciasDeOpciones(ctx, campos) {
  const base = new Map(campos.filter((c) => c.opciones.length).map((c) => [`${c.hoja}!${c.celda}`, c.opciones[0]]));
  return campos.map((c) => {
    const im = impactoEn(ctx, c.hoja, c.celda, []);
    const objetivos = im.cadena.slice(0, 3);
    if (!objetivos.length) return c.opciones.map(() => null);
    const key = `${c.hoja}!${c.celda}`;
    const r = simular(ctx, c.opciones.map((o) => new Map([...base, [key, o]])), objetivos);
    return r.resultados.map((res) => ({
      texto: objetivos.map((n, j) => `${corto(sinNumeral(n.rotulo || n.celda), 40)}: ${res[j] === '?' ? '?' : corto(res[j] ?? 'vacía', 70)}`).join(' · '),
      avisa: res.some(avisa),
    }));
  });
}

// ---- Consecuencias para la IA, calculadas en la ficha en blanco (una vez por plantilla).

const porPlantilla = new Map();

/**
 * Campo decisivo → una línea con lo que provoca cada grupo de opciones, para que la IA sepa qué decide al
 * extraer. Solo cuentan las decisiones que el campo mueve por sí solo (en la ficha en blanco las que
 * dependen de otros campos vacíos darían siempre lo mismo).
 * @returns {Promise<Map<string, string>>}  id del campo → texto
 */
export function consecuenciasDePlantilla(plantilla, esquema) {
  if (!porPlantilla.has(plantilla.id)) {
    const p = (async () => {
      const out = new Map();
      if (!plantilla.rutaBase) return out;
      const mapa = await mapaDe(plantilla, esquema);
      if (!mapa.prioridad.size) return out;
      const [actuales, libro] = await Promise.all([leerHojas(plantilla.rutaBase, esquema.hojas), fsp.readFile(plantilla.rutaBase)]);
      const ctx = armarContexto(mapa, actuales, ocultasDe(libro, esquema.hojas), esquema);
      for (const key of mapa.prioridad.keys()) {
        const campo = mapa.ingreso.get(key);
        if (!campo?.id || campo.validacion?.tipo !== 'lista') continue;
        const [h, c] = separar(key);
        const im = impactoEn(ctx, h, c);
        if (!im.escenarios || im.escenarios.length < 2) continue;
        // Decisiones cuyo valor cambia entre grupos de opciones.
        const cols = im.cadena.map((_, j) => j).filter((j) => new Set(im.escenarios.map((g) => clave(g.resultados[j] ?? ''))).size > 1);
        if (!cols.length) continue;
        // El grupo más grande va como «las demás opciones» para no repetir textos largos.
        const grupos = [...im.escenarios].sort((a, b) => a.opciones.length - b.opciones.length);
        const partes = grupos.map((g, i) => {
          const quien = i === grupos.length - 1 && grupos.length > 1 ? 'con las demás opciones' : `con ${g.opciones.map((o) => `«${corto(o, 70)}»`).join(', ')}`;
          const res = cols.map((j) => `${corto(im.cadena[j].rotulo || im.cadena[j].celda, 50)} = ${corto(g.resultados[j], 70)}`).join('; ');
          return `${quien} → ${res}${cols.some((j) => g.avisan[j]) ? ' (la ficha NO PROCEDE / avisa)' : ''}`;
        });
        out.set(campo.id, `DECIDE el camino de la ficha: ${partes.join(' | ')}.`);
      }
      return out;
    })().catch((e) => {
      console.warn(`[impacto] ${plantilla.id}: ${e.message}`);
      return new Map();
    });
    porPlantilla.set(plantilla.id, p);
  }
  return porPlantilla.get(plantilla.id);
}