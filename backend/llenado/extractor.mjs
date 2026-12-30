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
import { soloAcciones } from './acciones.mjs';
import { alternativaDe } from './alternativas.mjs';
import { VERSION_ESQUEMA } from './esquema.mjs';
import { montosAgrupados } from './agrupar.mjs';
import { conReintentos } from './reintentos.mjs';
import { filasCorridas, tablaOrdinal } from './propuesta.mjs';
import { aNumero, ceroPorRaya, citaNombraCodigo, clave, codigoSinCita, comoEnDocumento, lineaQueNombra, negativoPorAusencia, notaDudosa, opcionDelTexto, respuestaDeLaCita, respuestaDeLaNota, socialSinRespaldo, validar } from './valores.mjs';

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
/**
 * Valor de la columna del cuadro del documento que lleva el mismo código que la columna del campo («I4 = …»).
 * La IA cuenta mal las columnas de un cuadro ancho: en «Odontología General | 4 992 | 2 | 1 560 | 0.8 | …»
 * tomó la I2 (12) por la I4 (2). Solo si el campo tiene un código corto (letras y número), la fila citada se
 * encuentra una sola vez en el texto y su encabezado trae ese código una sola vez. El encabezado se alinea
 * por la derecha con la fila: puede venir partido en varias líneas («Servicio | Oferta» / «sin PI» / «H1 | …»).
 * @returns {{ valor: number, codigo: string } | null}
 */
export function valorDeColumna(texto, campo, cita, opciones = {}) {
  const codigo = /^([A-Z]{1,3}\d{1,2})\s*=/.exec(String(campo?.columna ?? ''))?.[1];
  if (!codigo) return valorDePeriodo(texto, campo, cita, opciones);
  if (!texto || !cita) return null;
  const celdas = (l) => String(l).split(/\||\t/).map((x) => clave(x.trim()).replace(/\s+/g, ' '));
  const sinEspacios = (x) => x.replace(/\s/g, '');
  const pedazo = celdas(cita).slice(0, 3).filter((x) => x && !x.endsWith('…'));
  if (pedazo.length < 2 || pedazo[0].length < 3) return null;
  const lineas = String(texto).split('\n');
  const candidatas = [];
  lineas.forEach((l, i) => {
    if (!/\||\t/.test(l)) return;
    const c = celdas(l);
    if (c.length >= 4 && pedazo.every((x, k) => sinEspacios(c[k] ?? '') === sinEspacios(x))) candidatas.push(i);
  });
  if (candidatas.length !== 1) return null;
  const i = candidatas[0];
  const fila = celdasDeLinea(lineas[i]);
  for (let j = i - 1; j >= Math.max(0, i - 40); j--) {
    const enc = celdasDeLinea(lineas[j]);
    const k = enc.indexOf(codigo);
    if (k < 0) continue;
    if (enc.filter((x) => x === codigo).length !== 1 || enc.length > fila.length) return null;
    const n = numeroDeCelda(fila[k + fila.length - enc.length]);
    return n === null ? null : { valor: n, codigo };
  }
  return null;
}

const celdasDeLinea = (l) => String(l ?? '').split(/\||\t/).map((x) => x.trim());

/**
 * Cuadro del documento con los tipos en COLUMNAS («Acción | Costo | | Insumo no transable | Insumo transable |
 * Mano de obra calificada …») cuando la ficha los tiene en FILAS («Acción 7 · Mano de obra calificada»). En una
 * fila con celdas vacías la IA cuenta mal las columnas («Capacidad de articulación | 152000 | | 50% | | 50%»: el
 * segundo 50 % es de mano de obra calificada y lo puso en combustibles). Devuelve la línea citada (si está una
 * sola vez en el texto) partida en celdas y el encabezado de su cuadro: la línea con tabulaciones más cercana
 * encima, en el mismo cuadro (sin una línea en blanco en medio), que tiene al menos tres textos y ninguna cifra.
 * @returns {{ linea: number, fila: string[], encabezado: string[] } | null}
 */
export function filaConEncabezado(texto, cita) {
  // Las celdas vacías no cuentan: la IA las salta en la cita («Capacidad de articulación | 152000 | 50% | 50%»).
  const plana = (x) => clave(String(x ?? '').replace(/…$/, '').replace(/[|\t]/g, ' ')).replace(/\s+/g, ' ').trim();
  const c = plana(cita);
  if (!texto || c.length < 8 || !/[a-zñ]{3}/.test(c)) return null;
  const lineas = String(texto).split('\n');
  const candidatas = [];
  lineas.forEach((l, i) => {
    if (l.includes('\t') && plana(l).includes(c)) candidatas.push(i);
  });
  // La misma fila en dos cuadros iguales (una por alternativa, con los mismos números): da lo mismo cuál.
  if (!candidatas.length || candidatas.some((k) => lineas[k] !== lineas[candidatas[0]])) return null;
  const encabezadoDe = (i) => {
    for (let j = i - 1; j >= Math.max(0, i - 30) && lineas[j].trim(); j--) {
      if (!lineas[j].includes('\t')) continue;
      const enc = celdasDeLinea(lineas[j]);
      const textos = enc.filter((x) => /[a-zñ]{3}/i.test(x));
      if (textos.length >= 3 && !enc.some((x) => numeroDeCelda(x.replace(/%$/, '')) !== null)) return enc;
    }
    return null;
  };
  const encs = candidatas.map(encabezadoDe);
  // Con varias, los encabezados deben decir lo mismo después de su primera celda («Alternativa 1: acción» / «… 2»).
  if (!encs[0] || encs.some((e) => !e || e.slice(1).join('\t') !== encs[0].slice(1).join('\t'))) return null;
  return { linea: candidatas[0], fila: celdasDeLinea(lineas[candidatas[0]]), encabezado: encs[0] };
}

/** Columna del encabezado que es el rótulo del campo (la última parte de su etiqueta), si es una sola. */
export function columnaDeRotulo(encabezado, campo) {
  // Sin signos: el formato marca rótulos con asteriscos («Mano de obra no calificada***»).
  const solo = (x) => clave(String(x ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').trim();
  const rotulo = solo(String(campo?.etiqueta ?? '').split(' · ').pop());
  if ((rotulo.match(/[a-zñ]/g) ?? []).length < 4) return -1;
  const ks = encabezado.flatMap((x, k) => (solo(x) === rotulo ? [k] : []));
  return ks.length === 1 ? ks[0] : -1;
}
/** «29 952» → 29952; «1,248.50» → 1248.5; lo que no es un número → null. */
function numeroDeCelda(x) {
  const v = String(x ?? '').replace(/\s/g, '').replace(/,(?=\d{3}(?!\d))/g, '');
  const n = Number(v);
  return /^-?\d/.test(v) && Number.isFinite(n) ? n : null;
}
const UNIDADES = { periodo: 'periodo', periodos: 'periodo', ano: 'ano', anos: 'ano', mes: 'mes', meses: 'mes', trimestre: 'trimestre', trimestres: 'trimestre', semestre: 'semestre', semestres: 'semestre', bimestre: 'bimestre', bimestres: 'bimestre', cuatrimestre: 'cuatrimestre', cuatrimestres: 'cuatrimestre' };
const unidadDe = (t) => {
  const m = /\b(periodos?|anos?|mes|meses|trimestres?|semestres?|bimestres?|cuatrimestres?)\b/.exec(clave(t));
  return m ? UNIDADES[m[1]] : null;
};

/**
 * Monto de un cronograma cuyo tipo de periodo elige la ficha (valorDePeriodo no los toca), cuando la cita de la
 * IA nombra el periodo («Capacidad humana: Semestre 2 418 000») y es el mismo número de periodo del campo. Se
 * relee en el documento la fila con ese rótulo, en la columna del encabezado que dice esa misma unidad y número
 * («Semestre 2»). La IA se saltó el guion del semestre 1 («- | 261 250 | 418 000 | 365 750») y corrió cada monto
 * un periodo. Devuelve `{ valor }` (número) o `{ vacia: true }` si esa celda es un guion o está vacía; null si no
 * se puede ubicar sin dudas (rótulo en varios cuadros con montos distintos y ninguno de la alternativa del campo).
 * @returns {{ valor?: number, vacia?: boolean, columna: string } | null}
 */
export function montoDePeriodoCitado(texto, campo, cita) {
  const col = clave(String(campo?.columna ?? ''));
  const k = /(?:^|· )periodo (\d{1,2})$/.exec(col)?.[1];
  const m = /^(.*?[a-zñ].*?):\s*(periodo|ano|mes|trimestre|semestre|bimestre)s?\s+(\d{1,2})\s+-?\d/.exec(clave(cita));
  if (!texto || !k || !m || m[3] !== k) return null;
  const [rotulo, unidad] = [m[1].trim(), UNIDADES[m[2]] ?? m[2]];
  if ((rotulo.match(/[a-zñ]/g) ?? []).length < 3) return null;
  const alternativa = /alternativa (\d)/.exec(col)?.[1];
  const lineas = String(texto).split('\n');
  const esPeriodo = (x) => {
    const p = /^(periodo|ano|mes|trimestre|semestre|bimestre)s?\s+(\d{1,2})$/.exec(clave(x));
    return p ? { unidad: UNIDADES[p[1]] ?? p[1], n: p[2] } : null;
  };
  const candidatas = [];
  lineas.forEach((l, i) => {
    const fila = celdasDeLinea(l);
    if (fila.length < 3 || clave(fila[0]) !== rotulo) return;
    for (let j = i - 1; j >= Math.max(0, i - 40); j--) {
      const enc = celdasDeLinea(lineas[j]);
      const ps = enc.map(esPeriodo);
      if (ps.filter(Boolean).length < 2) continue;
      // El primer encabezado de periodos encima de la fila: si no cuenta en la misma unidad, no se toca.
      const idx = ps.findIndex((p) => p && p.unidad === unidad && p.n === k);
      if (idx < 0 || ps.filter((p) => p && p.unidad === unidad && p.n === k).length !== 1 || enc.length !== fila.length) return;
      const celda = String(fila[idx] ?? '').trim();
      const titulo = clave(lineas.slice(Math.max(0, j - 4), j).join(' '));
      const vacia = !celda || /^[-–—]+$/.test(celda);
      const valor = vacia ? null : numeroDeCelda(celda);
      if (!vacia && valor === null) return;
      candidatas.push({ valor, vacia, titulo, columna: enc[idx] });
      return;
    }
  });
  if (!candidatas.length) return null;
  const mismo = (a, b) => a.vacia === b.vacia && a.valor === b.valor;
  let elegida = candidatas.every((c) => mismo(c, candidatas[0])) ? candidatas[0] : null;
  if (!elegida && alternativa) {
    const suyas = candidatas.filter((c) => c.titulo.includes(`alternativa ${alternativa}`));
    if (suyas.length && suyas.every((c) => mismo(c, suyas[0]))) elegida = suyas[0];
  }
  if (!elegida) return null;
  return elegida.vacia ? { vacia: true, columna: elegida.columna } : { valor: elegida.valor, columna: elegida.columna };
}

/**
 * Columna de un periodo («Periodo 3», «Año 3») en un cuadro por años o periodos. El número sale de la línea del
 * documento con el mismo rótulo de fila («Demanda 2do Grado»), en la columna del encabezado con ese número
 * («Grado / Año | 0 | 1 | 2 | 3 …»). La IA dio «111 111 112 112…» por «110 110 111 111 112…»: saltó el año 0 y el
 * 1, y cada periodo quedó con el valor del siguiente.
 *
 * Solo se corrige si la cita de la IA no es esa línea tal cual (la leyó mal) o si el encabezado usa la misma
 * unidad que el formato («Año 3» ⇄ «Año»). Nunca si el encabezado cuenta otra unidad (meses contra periodos de
 * un cronograma en trimestres), ni en los montos de un cronograma cuyo tipo de periodo elige la ficha
 * (`opciones.variable`). Si dos cuadros tienen el mismo rótulo de fila (primaria y secundaria) y dan números
 * distintos, se toma el que el título del cuadro relaciona con el numeral del campo (`opciones.distintivas`:
 * palabras de su título que no tienen los numerales hermanos, como «secundaria»); si no, no se toca.
 */
export function valorDePeriodo(texto, campo, cita, { variable = false, distintivas = [] } = {}) {
  const col = String(campo?.columna ?? '').split(' · ').pop().trim();
  // «Periodo 3», «Año 3» o un número solo («13»: la edad en un cuadro de población por edades).
  const p = /^(?:(periodo|ano|mes|trimestre|semestre|bimestre)s?\s+)?(\d{1,2})$/.exec(clave(col));
  if (!p || variable || !texto || !cita) return null;
  const [unidad, k] = [p[1] ? UNIDADES[p[1]] : null, p[2]];
  const conSeparador = /\||\t/.test(cita);
  // «Demanda 2do Grado: 111 (año 1)»: el rótulo va antes de los dos puntos, y el «(año 1)» es de la IA.
  const sinPeriodo = String(cita).replace(/\s*\((?:periodo|a[ñn]o|mes|trimestre|semestre)s?\s*\d{1,2}\)\s*$/i, '');
  const antesDeDosPuntos = /^(.*?[a-záéíóúñ].*?):\s*-?\d/i.exec(sinPeriodo)?.[1];
  const rotulo = (conSeparador ? celdasDeLinea(cita)[0] : (antesDeDosPuntos ?? sinPeriodo.replace(/(\s+-?\d[\d.,]*)+\s*…?\s*$/, ''))).trim();
  // La cita copia un tramo de la línea, celda por celda («Puesto de Salud Huagal | Vinculado | 20 | 21 …», sin
  // el código de la primera celda): esa es la línea, aunque no empiece por su rótulo.
  const deCita = conSeparador ? celdasDeLinea(cita).map((x) => clave(x.replace(/…$/, ''))).filter(Boolean) : [];
  const tramo = (fila) => {
    const a = fila.map(clave);
    if (deCita.length < 3) return false;
    for (let s = 0; s + deCita.length <= a.length; s++)
      if (deCita.every((x, j) => a[s + j] === x || (j === deCita.length - 1 && a[s + j].startsWith(x)))) return true;
    return false;
  };
  // Las primeras celdas de la cita, hasta la primera cifra después de un texto («00004495 | Puesto de Salud
  // Huagal | Vinculado»): reconocen la línea aunque la IA haya copiado mal sus números (se saltó un «19» y el
  // tramo ya no está en el documento).
  const crudas = conSeparador ? celdasDeLinea(cita).map((x) => clave(x.replace(/…$/, ''))) : [];
  const finCabeza = crudas.findIndex((x, i) => i > 0 && numeroDeCelda(x) !== null && crudas.slice(0, i).some((y) => /[a-zñ]{3}/.test(y)));
  const cabeza = finCabeza > 0 ? crudas.slice(0, finCabeza) : [];
  const conCabeza = cabeza.length >= 2 && cabeza.every(Boolean) && cabeza.some((y) => (y.match(/[a-zñ]/g) ?? []).length >= 3);
  const conEsaCabeza = (fila) => {
    if (!conCabeza) return false;
    const a = fila.map(clave);
    for (let s = 0; s + cabeza.length <= a.length; s++) if (cabeza.every((x, j) => a[s + j] === x)) return true;
    return false;
  };
  const conRotulo = (clave(rotulo).match(/[a-zñ]/g) ?? []).length >= 3;
  if (!conRotulo && deCita.length < 3) return null;
  const resto = conSeparador ? celdasDeLinea(cita).slice(1) : String(cita).slice(rotulo.length).trim().split(/\s+/);
  const leidos = resto.map(numeroDeCelda).filter((n) => n !== null);
  const lineas = String(texto).split('\n');
  const numeroDeEncabezado = (x) => {
    const m = /^(?:(periodos?|anos?|mes|meses|trimestres?|semestres?|bimestres?|cuatrimestres?)\s*)?(\d{1,2})$/.exec(clave(x));
    return m ? { n: +m[2], unidad: m[1] ? UNIDADES[m[1]] : null } : null;
  };
  const encabezadoDe = (i) => {
    for (let j = i - 1; j >= Math.max(0, i - 40); j--) {
      const enc = celdasDeLinea(lineas[j]);
      if (enc.length < 4) continue;
      const nums = enc.map(numeroDeEncabezado);
      const conNumero = nums.map((x, idx) => (x ? idx : -1)).filter((idx) => idx >= 0);
      // Un encabezado de periodos: sus números son consecutivos (0 1 2 … 10), no una fila de datos.
      if (conNumero.length < 3 || conNumero.some((idx, m) => m > 0 && nums[idx].n !== nums[conNumero[m - 1]].n + 1)) continue;
      const kIdx = conNumero.find((idx) => nums[idx].n === +k);
      if (kIdx === undefined) return null;
      const suya = nums[kIdx].unidad ?? unidadDe(enc.filter((_, idx) => !nums[idx]).join(' '));
      return { j, enc, kIdx, unidad: suya };
    }
    return null;
  };
  const candidatas = [];
  lineas.forEach((l, i) => {
    const fila = celdasDeLinea(l);
    const enTramo = tramo(fila);
    if (fila.length < 4 || !((conRotulo && clave(fila[0]) === clave(rotulo)) || enTramo || conEsaCabeza(fila))) return;
    const e = encabezadoDe(i);
    if (!e || e.enc.length > fila.length) return;
    const valor = numeroDeCelda(fila[e.kIdx + fila.length - e.enc.length]);
    if (valor === null) return;
    const numeros = fila.slice(1).map(numeroDeCelda).filter((n) => n !== null);
    const literal = enTramo || (leidos.length >= 3 && numeros.some((_, a) => leidos.every((n, b) => numeros[a + b] === n)));
    const titulo = clave(lineas.slice(Math.max(0, e.j - 3), e.j).join(' '));
    candidatas.push({ valor, literal, unidad: e.unidad, titulo });
  });
  if (!candidatas.length) return null;
  let elegida = candidatas.every((c) => c.valor === candidatas[0].valor) ? candidatas[0] : null;
  if (!elegida) {
    const nombran = candidatas.filter((c) => distintivas.some((w) => new RegExp(`\\b${w}\\b`).test(c.titulo)));
    if (nombran.length !== 1) return null;
    elegida = nombran[0];
  }
  const compatible = !elegida.unidad || elegida.unidad === unidad || (unidad === 'periodo' && elegida.unidad === 'ano');
  if (!compatible || (elegida.literal && elegida.unidad !== unidad)) return null;
  return { valor: elegida.valor, codigo: col };
}

/**
 * Línea de un cuadro por periodos que cita la IA, reconocida por su rótulo (lo que va antes de la primera cifra:
 * «Reservorio (reforzamiento) und 1 1», «Reservorio (reforzamiento) ... 1»), con sus montos por periodo según el
 * encabezado de encima («Trimestre 1 | Trimestre 2 | …»). null si no hay una sola línea así.
 * @returns {{ unidad: string, montos: { k: number, n: number }[], linea: string } | null}
 */
export function lineaDePeriodos(texto, cita) {
  const plana = (x) => clave(String(x ?? '').replace(/[|\t]/g, ' ')).replace(/\s+/g, ' ').trim();
  const rotulo = plana(cita).split(/\s(?=[-–—]?\d)|\s*(?:\.\.\.|…)/)[0].trim();
  if (!texto || (rotulo.match(/[a-zñ]/g) ?? []).length < 8) return null;
  const lineas = String(texto).split('\n');
  const halladas = [];
  lineas.forEach((l, i) => {
    if (!/[|\t]/.test(l) || !`${plana(l)} `.startsWith(`${rotulo} `)) return;
    const fila = celdasDeLinea(l);
    for (let j = i - 1; j >= Math.max(0, i - 40) && lineas[j].trim(); j--) {
      const periodos = celdasDeLinea(lineas[j]).map((x) => {
        const m = /^([a-zñ]+)\s+(\d{1,2})$/.exec(clave(x));
        return m && UNIDADES[m[1]] ? { unidad: UNIDADES[m[1]], n: +m[2] } : null;
      });
      const nums = periodos.filter(Boolean);
      if (nums.length < 3) continue;
      if (fila.length > periodos.length || nums.some((p, x) => p.unidad !== nums[0].unidad || (x > 0 && p.n !== nums[x - 1].n + 1))) return;
      const montos = periodos.flatMap((p, x) => {
        const n = p ? numeroDeCelda(fila[x]) : null;
        return n === null ? [] : [{ k: p.n, n }];
      });
      halladas.push({ unidad: nums[0].unidad, montos, linea: l });
      return;
    }
  });
  return halladas.length && halladas.every((h) => h.linea === halladas[0].linea && h.unidad === halladas[0].unidad) ? halladas[0] : null;
}

/**
 * Fila de un cuadro por periodos que la IA leyó mal por sus celdas vacías («Conexiones de alcantarillado | und | 1420 |
 * | | 400 | 620 | 400»): puso 400, 620 y 400 en los periodos 4, 5 y 6 cuando en el documento están bajo «Trimestre 3»,
 * «4» y «5», o dejó uno sin poner. Los montos van al periodo de su encabezado (lineaDePeriodos).
 *
 * El encabezado puede contar otra unidad que la ficha (el documento en meses y la ficha en trimestres: la IA
 * convierte). Por eso solo se corrige si la unidad del encabezado es la que el mismo documento da para la ficha (el
 * dato de una lista de unidades de periodo: «Trimestre») y los montos puestos están en esa línea; sin ese dato, solo
 * si están los mismos montos, son dos o más y todos se corrieron lo mismo.
 * Cambia `datos`; devuelve los campos corregidos.
 */
export function periodosCorridos(esquema, datos, texto) {
  if (!texto) return [];
  const partes = (c) => /^(.*?)(?:^|· )\s*(?:periodo|trimestre|bimestre|semestre|mes|a[ñn]o)\s+(\d{1,2})$/i.exec(String(c?.columna ?? ''));
  const deFila = (c, m) => `${c.hoja}|${c.seccion}|${c.fila}|${m[1]}`;
  const filas = new Map(); // fila de la ficha (y grupo de columnas) → montos por periodo
  for (const d of datos) {
    const c = esquema.porId.get(d.campo);
    const m = partes(c);
    if (!m || typeof d.valor !== 'number' || !Number.isInteger(c.fila)) continue;
    if (!filas.has(deFila(c, m))) filas.set(deFila(c, m), []);
    filas.get(deFila(c, m)).push({ d, k: +m[2] });
  }
  if (!filas.size) return [];
  const unidades = new Set(); // unidades de periodo que el documento da para una lista de la ficha
  for (const d of datos) {
    const v = esquema.porId.get(d.campo)?.validacion;
    if (v?.tipo === 'lista' && v.valores.length >= 2 && v.valores.every((x) => UNIDADES[clave(x)])) unidades.add(UNIDADES[clave(d.valor)]);
  }
  const cambios = [];
  for (const [clv, lista] of filas) {
    lista.sort((a, b) => a.k - b.k);
    const lineas = lista.map((x) => lineaDePeriodos(texto, x.d.cita));
    if (lineas.some((l) => !l || l.linea !== lineas[0].linea)) continue;
    const { unidad, montos } = lineas[0];
    const igual = (a, b) => Math.abs(a - b) < 1e-9;
    if (lista.length === montos.length && montos.every((r, j) => r.k === lista[j].k && igual(r.n, lista[j].d.valor))) continue;
    if (unidades.has(unidad)) {
      const quedan = montos.map((r) => r.n);
      const suyos = lista.every((x) => {
        const j = quedan.findIndex((n) => igual(n, x.d.valor));
        return j >= 0 && quedan.splice(j, 1).length;
      });
      if (!suyos) continue;
    } else {
      const corrido = montos.map((r, j) => r.k - (lista[j]?.k ?? NaN));
      if (lista.length !== montos.length || montos.some((r, j) => !igual(r.n, lista[j].d.valor)) || montos.length < 2 || corrido.some((x) => x !== corrido[0])) continue;
    }
    const destinos = montos.map((r) =>
      esquema.campos.find((c) => {
        const m = partes(c);
        return m && +m[2] === r.k && deFila(c, m) === clv;
      }),
    );
    if (destinos.some((c, j) => !c || !validar(c, montos[j].n).ok)) continue;
    const nuevos = montos.map((r, j) => {
      const mismo = lista.find((x) => x.k === r.k && igual(x.d.valor, r.n));
      if (mismo) return mismo.d;
      const otro = lista.find((x) => igual(x.d.valor, r.n)) ?? lista[0];
      cambios.push(destinos[j].id);
      return conCrudo({ ...otro.d, campo: destinos[j].id, valor: r.n, nota: `(periodo ${r.k} de esa línea del cuadro)` }, { ...otro.d.crudo, c: destinos[j].id, v: r.n });
    });
    const viejos = new Set(lista.map((x) => x.d));
    const en = datos.indexOf(lista[0].d);
    const resto = datos.filter((d) => !viejos.has(d));
    resto.splice(Math.min(en, resto.length), 0, ...nuevos);
    datos.splice(0, datos.length, ...resto);
  }
  return cambios;
}

/**
 * La IA dio la misma celda dos veces con valores distintos: va primero el de la línea que llena el resto de su fila
 * («Mano de obra no calificada | personal | 3 | 1 250 | 6»), no el de una frase suelta («las diarreas en menores de
 * 5 años bajan 30 %»). Devuelve los datos en el orden en que se revisan.
 */
export function repetidosPorSuFila(esquema, datos) {
  const lista = Array.isArray(datos) ? datos : [];
  const porCampo = new Map();
  const deFila = new Map(); // hoja|fila|cita → celdas distintas
  const lugar = (d) => esquema.porId.get(String(d?.c ?? '').trim().toUpperCase());
  const kFila = (c, d) => `${c.hoja}|${c.fila}|${clave(d.cita ?? '')}`;
  for (const d of lista) {
    const c = lugar(d);
    if (!c || !Number.isInteger(c.fila)) continue;
    porCampo.set(c.id, [...(porCampo.get(c.id) ?? []), d]);
    if (clave(d.cita ?? '').length >= 10) deFila.set(kFila(c, d), (deFila.get(kFila(c, d)) ?? new Set()).add(c.id));
  }
  const antes = new Set();
  for (const [id, ds] of porCampo) {
    if (new Set(ds.map((d) => clave(d.v))).size < 2) continue;
    const c = esquema.porId.get(id);
    const peso = (d) => deFila.get(kFila(c, d))?.size ?? 0;
    const mejor = ds.reduce((a, b) => (peso(b) > peso(a) ? b : a));
    if (mejor !== ds[0] && peso(mejor) >= 3 && peso(ds[0]) <= 1) antes.add(mejor);
  }
  return antes.size ? [...antes, ...lista.filter((d) => !antes.has(d))] : lista;
}

/**
 * Celdas que la IA escribió sin el prefijo de su hoja («G77» entre «PSOC!G76» y «PSOC!G78»): cada una con el campo del
 * anexo del que venía hablando la respuesta, que es el del dato con prefijo más cercano (el de antes; si no tiene esa
 * celda, el de después) entre los que la tienen pedida.
 * @returns {Map<object, string>} dato → id del campo con su prefijo
 */
export function hojasPorContexto(datos, pedidos, estricto = false) {
  const lista = Array.isArray(datos) ? datos : [];
  const prefijo = (d) => /([A-Z0-9]+)![A-Z]+\d+$/.exec(String(d?.c ?? '').trim().toUpperCase())?.[1] ?? null;
  const recorrer = (xs, out, ya = null) => {
    let p = null;
    for (const d of xs) {
      const suyo = prefijo(d);
      if (suyo) p = suyo;
      const id = `${p}!${String(d?.c ?? '').trim().toUpperCase()}`;
      if (!suyo && p && !ya?.has(d) && pedidos.has(id)) out.set(d, id);
    }
    return out;
  };
  if (!estricto) {
    const out = new Map();
    recorrer(lista, out, out);
    recorrer([...lista].reverse(), out, out);
    return out;
  }
  // Estricto: el anexo de antes y el de después tienen que ser el mismo (o haber solo uno de los dos).
  const antes = recorrer(lista, new Map());
  const despues = recorrer([...lista].reverse(), new Map());
  const out = new Map();
  for (const d of lista) {
    const [a, b] = [antes.get(d), despues.get(d)];
    if ((a ?? b) && (!a || !b || a === b)) out.set(d, a ?? b);
  }
  return out;
}

/**
 * ¿La línea que cita un dato sin prefijo («G23» = 128) es la que ya llenó dos o más celdas de su fila en el anexo
 * («COST!D23», «COST!F23»), y esa celda del anexo no la da nadie más? Entonces es de esa fila y no de la hoja principal.
 */
export function deSuFila(datos, dato, campo) {
  const cita = String(dato?.cita ?? '').trim();
  if (!cita || !Array.isArray(datos)) return false;
  const idDe = (d) => String(d?.c ?? '').trim().toUpperCase();
  const fila = new RegExp(`^${campo.id.split('!')[0]}![A-Z]+${campo.fila}$`);
  return !datos.some((d) => idDe(d) === campo.id) && datos.filter((d) => d !== dato && fila.test(idDe(d)) && String(d?.cita ?? '').trim() === cita).length >= 2;
}

/**
 * Respuesta de una parte con sus celdas sin prefijo («I11») ya con el de su hoja, cuando un solo campo de esa parte la
 * tiene. Hay que hacerlo antes de juntar las partes: entre los datos de otras, la hoja que tiene cerca es otra (la
 * población «INVO!I11» quedaba como un costo ambiental, «AMBI!I11»). Una celda que también está en la hoja principal no
 * se toca: puede ser de ella.
 */
export function conHojaDeSuParte(r, ids, esquema = null) {
  if (!Array.isArray(r?.datos) || !ids?.size) return r;
  const con = new Map(); // celda → ids de la parte que la tienen
  for (const id of ids) {
    const celda = String(id).split('!').pop();
    con.set(celda, [...(con.get(celda) ?? []), id]);
  }
  return {
    ...r,
    datos: r.datos.map((d) => {
      const c = String(d?.c ?? '').trim().toUpperCase();
      const suyos = c.includes('!') || esquema?.porId.has(c) ? [] : con.get(c) ?? [];
      return suyos.length === 1 && suyos[0] !== c ? { ...d, c: suyos[0] } : d;
    }),
  };
}

/** ¿El campo es un monto de un cronograma cuyo tipo de periodo (meses, trimestres) elige la ficha? */
function enMontosDePeriodos(esquema, campo) {
  const col = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
  return (esquema.periodos ?? []).some((p) =>
    (p.montos ?? []).some((r) => {
      const [a, b = a] = String(r).split(':');
      const [pa, pb] = [/^([A-Z]+)(\d+)$/.exec(a), /^([A-Z]+)(\d+)$/.exec(b)];
      // Mismo prefijo de hoja que la celda del tipo de periodo («ALT2!I118» → campos «ALT2!L124»).
      const prefijo = (id) => (String(id).includes('!') ? String(id).split('!')[0] : '');
      return !!pa && !!pb && prefijo(p.tipo) === prefijo(campo.id) && campo.fila >= +pa[2] && campo.fila <= +pb[2] && campo.col >= col(pa[1]) && campo.col <= col(pb[1]);
    }),
  );
}

/** Palabras del título de un numeral que no tienen sus hermanos (14.2.3 «… secundaria» frente a 14.2.2 «… primaria»). */
export function palabrasDistintivas(titulos, seccion) {
  const padre = String(seccion ?? '').replace(/\.[^.]+$/, '');
  if (!titulos || padre === seccion) return [];
  const palabras = (t) => new Set(clave(t).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4));
  const mias = palabras(titulos.get(seccion));
  const hermanas = [...titulos.keys()].filter((s) => s !== seccion && s.startsWith(`${padre}.`) && !s.slice(padre.length + 1).includes('.'));
  if (!hermanas.length) return [];
  const otras = new Set(hermanas.flatMap((s) => [...palabras(titulos.get(s))]));
  return [...mias].filter((w) => !otras.has(w));
}

/** Cuántos datos trae una respuesta de extracción. */
const cuenta = (r) => (r?.datos?.length ?? 0) + (r?.filas?.length ?? 0) + (r?.totales?.length ?? 0);

const RELEER =
  'según su índice el documento podría traer datos de estos campos, pero la primera lectura no encontró ninguno. Léelo otra vez completo, página por página (texto, tablas, sellos y anotaciones), y extrae los que estén escritos; si de verdad no están, responde la lista vacía.';

function juntar(e, r) {
  if (Array.isArray(r?.datos)) e.datos.push(...r.datos);
  if (Array.isArray(r?.filas)) e.filas.push(...r.filas);
  if (Array.isArray(r?.totales)) e.totales.push(...r.totales);
}

const NUMERO = /-?\d[\d.,]*\d|\d/g;
// «1 310 + 1 300»: los miles también van con espacio.
const SUMA = /(?:-?\d{1,3}(?: \d{3})+(?:[.,]\d+)?|-?\d[\d.,]*)(?:\s*\+\s*(?:-?\d{1,3}(?: \d{3})+(?:[.,]\d+)?|-?\d[\d.,]*))+/g;

/**
 * La suma que la IA dice haber hecho ("28 + 29 + 25 + 28 + 27 + 26"), con su resultado calculado aquí: la IA
 * se equivoca al sumar (dio 198 por 163). Se toma la expresión con más sumandos; null si no hay ninguna.
 */
export function sumaDeclarada(texto) {
  let mejor = null;
  for (const m of String(texto ?? '').matchAll(SUMA)) {
    const nums = m[0].split('+').map((x) => aNumero(x.trim()));
    if (nums.length < 2 || nums.some((n) => n === null)) continue;
    if (!mejor || nums.length > mejor.sumandos) mejor = { sumandos: nums.length, total: nums.reduce((a, b) => a + b, 0), texto: m[0].trim() };
  }
  return mejor;
}

/**
 * Si la IA sumó valores del documento (lo dice en la nota) y el resultado no cuadra con sus sumandos, vale la
 * suma hecha aquí. No toca porcentajes ni cifras en otra escala (8 % + 10 % = 0.18).
 */
export function corregirSuma(valor, nota) {
  if (typeof valor !== 'number' || !/sum|total/i.test(String(nota ?? '')) || /%/.test(String(nota))) return null;
  const s = sumaDeclarada(nota);
  if (!s) return null;
  const total = Math.round(s.total * 1e6) / 1e6;
  const cerca = (a, b) => Math.abs(a - b) <= 0.005 + Math.abs(b) * 1e-9;
  // «Mes 6: 22. Suma de periodos: 25 + 40 + 40 + 22 = 127»: la suma ya está bien hecha y es una comprobación; el valor es un sumando
  // («40 + 18 + 42 = 100» de un cuadro en %, con el valor en 0.4).
  const dicho = String(nota).split(s.texto)[1]?.match(/^\s*=\s*(-?\d{1,3}(?: \d{3})+(?:[.,]\d+)?|-?\d[\d.,]*)/)?.[1];
  if (dicho && cerca(aNumero(dicho.replace(/[.,]$/, '')) ?? NaN, total) && s.texto.split('+').some((x) => cerca(aNumero(x.trim()) ?? NaN, valor) || cerca((aNumero(x.trim()) ?? NaN) / 100, valor))) return null;
  if (cerca(total, valor) || cerca(total / 100, valor) || cerca(total * 100, valor)) return null;
  return { valor: total, nota: `${String(nota).trim()} [suma revisada: ${s.texto} = ${total}; la IA había puesto ${valor}]` };
}
const normTexto = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
// Para comparar una cita con una línea: sin separadores de celda (la IA cita "1 | Pabellón A | 1" lo que en
// la hoja es "1<tab>Pabellón A<tab>1"; un CSV usa ";").
const plano = (s) => normTexto(String(s ?? '').replace(/[|;\t]/g, ' '));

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
  // Los sumandos que la IA escribió en la nota ("suma: 28 + 29 + 25") también se usaron.
  for (const d of e.datos) anotar(d.v), anotar(d.cita), anotar(d.nota), d.cita && citas.push(plano(d.cita));
  for (const f of e.filas) {
    for (const v of Object.values(f.v ?? {})) anotar(v);
    anotar(f.cita);
    if (f.cita) citas.push(plano(f.cita));
  }
  for (const t of e.totales ?? []) anotar(t.v), anotar(t.cita);

  // «46 000» o «9 846 300» (miles separados por espacio) también es una cifra que importa.
  const importa = (l) =>
    /(?<![\d.,])\d{1,3}(?:[ \u00a0]\d{3})+(?![\d.,]?\d)/.test(l) ||
    [...l.matchAll(NUMERO)].some((m) => {
      const n = aNumero(m[0]);
      const despues = l.slice(m.index + m[0].length, m.index + m[0].length + 3);
      return n !== null && (/[.,]\d/.test(m[0]) || Math.abs(n) >= 100 || /^\s*%/.test(despues) || /S\/\s*$/.test(l.slice(0, m.index)));
    });
  // Una línea se da por usada si sus números propios ya están en algún dato. No cuentan los conteos chicos
  // (0, 1, 2…) ni los que se repiten en muchas líneas (el «NTS 113» de cada fila de una tabla): una fila
  // hecha solo de esos ("… | NTS 113 | 1 | 0 | 0 | 1 | Ambiente improvisado") cuenta solo si una cita la nombra.
  const lineas = String(texto).split(/\r?\n/);
  const enLineas = new Map(); // número → en cuántas líneas aparece
  for (const l of lineas)
    for (const n of new Set([...l.matchAll(NUMERO)].map((m) => aNumero(m[0])).filter((x) => x !== null)))
      enLineas.set(n, (enLineas.get(n) ?? 0) + 1);
  const propio = (n) => (Math.abs(n) >= 10 || !Number.isInteger(n)) && (enLineas.get(n) ?? 0) < 3;
  // Además, en una fila de tabla su rótulo (la primera celda con texto) tiene que estar en alguna cita: dos
  // filas con los mismos números (dos servicios con la misma oferta) no son la misma fila.
  // Una cita que es (parte de) una línea del documento es de esa línea: no da por usada otra línea con el mismo
  // rótulo y números («Plan de mantenimiento … 46 000» de la alternativa 2 dentro de la cita de la línea de la
  // alternativa 1 «Plan de mantenimiento … 46 000 38 235»).
  const planas = lineas.map((x) => plano(x.replace(/\s+/g, ' ').trim()));
  const lineasDeCita = new Map(citas.map((c) => [c, planas.flatMap((x, i) => (c.length >= 12 && x.includes(c.replace(/…$/, '')) ? [i] : []))]));
  const deOtra = (c, i) => (lineasDeCita.get(c)?.length ?? 0) > 0 && !lineasDeCita.get(c).includes(i);
  const usada = (l, cruda, i) => {
    const nl = plano(l);
    if (citas.some((c) => c.length >= 12 && (nl.includes(c.replace(/…$/, '')) || (!deOtra(c, i) && c.includes(nl))))) return true;
    const celdas = cruda.split(/\t|\s\|\s|;/).map((x) => x.trim()).filter(Boolean);
    const rotulo = celdas.length > 1 ? celdas.find((x) => (x.match(/[a-záéíóúñ]/gi) ?? []).length >= 4) : null;
    if (rotulo && !citas.some((c) => !deOtra(c, i) && c.includes(plano(rotulo)))) return false;
    const nums = [...l.matchAll(NUMERO)].map((m) => aNumero(m[0])).filter((n) => n !== null && propio(n));
    return nums.length > 0 && nums.every((n) => numeros.has(Math.round(n * 100) / 100));
  };
  const out = [];
  for (const [i, cruda] of lineas.entries()) {
    const l = cruda.replace(/\s+/g, ' ').trim();
    if (l.length < 4 || usada(l, cruda, i)) continue;
    const conDato = importa(l) || (corto && /[:\t]|\s{2,}/.test(cruda) && /[a-záéíóúñ]{3,}/i.test(l));
    if (conDato) out.push(l.length > 220 ? `${l.slice(0, 219)}…` : l);
    if (out.length >= MAX_LINEAS_REPESCA) break;
  }
  return out;
}

/**
 * Valores del documento que son una opción de la lista de un campo vacío, en una fila de la ficha que quedó sin
 * ningún dato, de un numeral que sí dio datos: «Afirmado», «Celular del ES» y «Ambulancia ES» en la línea del
 * ES de referencia, que se citó para el tiempo y la distancia, mientras la vía de acceso y el medio de
 * comunicación quedaron vacíos. Esa línea ya se usó (no sale en lineasSinUsar), pero no del todo. Devuelve los
 * numerales a completar y esas líneas, con las opciones que traen. Las opciones cortas o de marcar (Sí, No, X)
 * no cuentan: salen en cualquier línea.
 */
export function opcionesSinUsar(esquema, texto, numerales, validos) {
  const llenos = new Set(validos.datos.map((d) => d.campo));
  const filaDe = (c) => `${c.hoja}|${c.fila}`;
  const filasConDatos = new Set(validos.datos.map((d) => esquema.porId.get(d.campo)).filter(Boolean).map(filaDe));
  const usados = new Set(validos.datos.map((d) => clave(String(d.valor ?? ''))));
  const conDatos = new Set(validos.datos.map((d) => esquema.bloqueDe(d.campo)).filter(Boolean));
  // opción → { numeral → filas }: la fila es null si quedó sin ningún dato (vale que el numeral cite la línea);
  // en una fila con datos, la línea tiene que estar citada por un dato de esa misma fila («Celular del ES |
  // Ambulancia ES» en la modalidad de traslado, con el medio de comunicación vacío al lado).
  const dondeVa = new Map();
  for (const b of numerales) {
    if (!conDatos.has(b)) continue;
    for (const c of esquema.bloques.get(b) ?? []) {
      if (c.validacion?.tipo !== 'lista' || llenos.has(c.id)) continue;
      const fila = filasConDatos.has(filaDe(c)) ? filaDe(c) : null;
      for (const v of c.validacion.valores) {
        const k = clave(v);
        if ((k.match(/[a-zñ]/g) ?? []).length < 4 || /^(si|no)$/.test(k) || usados.has(k)) continue;
        if (!dondeVa.has(k)) dondeVa.set(k, new Map());
        if (!dondeVa.get(k).has(b)) dondeVa.get(k).set(b, new Set());
        dondeVa.get(k).get(b).add(fila);
      }
    }
  }
  const bloques = new Set();
  const lineas = [];
  if (!dondeVa.size) return { bloques: [], lineas };
  // Solo cuenta para el numeral cuyos datos citan esa línea: la línea del ES de referencia actual no llena la
  // vía de acceso de las referencias proyectadas (otro cuadro, otro numeral).
  const citas = validos.datos
    .filter((d) => String(d.cita ?? '').length >= 12 && esquema.porId.has(d.campo))
    .map((d) => ({ cita: plano(d.cita).replace(/…$/, ''), bloque: esquema.bloqueDe(d.campo), fila: filaDe(esquema.porId.get(d.campo)) }));
  for (const cruda of String(texto).split(/\r?\n/)) {
    const celdas = celdasDeLinea(cruda);
    if (celdas.length < 3) continue;
    const opciones = [...new Set(celdas.filter((x) => dondeVa.has(clave(x))))];
    if (!opciones.length) continue;
    const nl = plano(cruda);
    const quienes = citas.filter((x) => nl.includes(x.cita));
    const suyos = new Set();
    for (const x of opciones)
      for (const [b, filas] of dondeVa.get(clave(x)))
        if (quienes.some((q) => q.bloque === b && (filas.has(null) || filas.has(q.fila)))) suyos.add(b);
    if (!suyos.size) continue;
    for (const b of suyos) bloques.add(b);
    const l = cruda.replace(/\s+/g, ' ').trim();
    lineas.push(`${opciones.map((x) => `«${x}»`).join(', ')}: ${l.length > 200 ? `${l.slice(0, 199)}…` : l}`);
    if (lineas.length >= 20) break;
  }
  return { bloques: [...bloques], lineas };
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
    // Donde el rótulo está en la etiqueta («Supervisión de la obra», «Supervisión del componente social») vale igual;
    // sin sus números, porque «Activo 1» y «Activo 2» son filas en blanco de una misma lista.
    const rotulo = c.fila_texto || (c.columna ? String(c.etiqueta ?? '').replace(/\d+/g, '') : '');
    const k = `${c.hoja ?? ''}|${c.seccion ?? ''}|${c.fila}|${rotulo}`;
    // El plan de la alternativa 2 puede tener las mismas fechas que el de la 1: no es una fila repetida.
    if (!filas.has(k)) filas.set(k, { grupo: `${c.hoja ?? ''}|${c.seccion ?? ''}|${rotulo}|${alternativaDe(esquema, c) ?? ''}`, fila: c.fila, celdas: [] });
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
  if (!fuera.size) return [];
  const quitados = [];
  for (let i = datos.length - 1; i >= 0; i--)
    if (fuera.has(datos[i])) {
      descartados.push({ campo: datos[i].campo, valor: datos[i].valor, motivo: 'fila repetida de otra fila' });
      quitados.push(datos[i]);
      datos.splice(i, 1);
    }
  return quitados;
}

/**
 * Cómo se le pasa el documento a la IA: su texto, o el archivo adjunto (imágenes, PDF escaneados). Va como
 * `documento`, al inicio y idéntico en las dos llamadas, para que la segunda lo lea de la caché (más barato).
 * Claude Code (sin adjuntos directos) recibe la ruta y lo abre con su herramienta Read.
 */
export function fuente(doc, adjuntaArchivos) {
  if (doc.texto != null) {
    const max = doc.maximo ?? MAX_DOC;
    const t = doc.texto.length > max ? doc.texto.slice(0, max) + '\n[… documento recortado …]' : doc.texto;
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

/**
 * ¿El documento es la ficha técnica o el perfil del que sale el formato? Lo dice la IA al clasificar, con el título que
 * leyó: si el documento tiene texto, el título tiene que estar ahí.
 */
export function documentoDeOrigen(respuestas, texto) {
  const plano = (s) => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const doc = texto == null ? null : plano(texto);
  for (const { origen } of respuestas) {
    const tipo = /perfil/i.test(origen?.tipo ?? '') ? 'perfil' : /ficha/i.test(origen?.tipo ?? '') ? 'ficha' : null;
    const titulo = String(origen?.titulo ?? '').trim();
    if (tipo && titulo && (doc === null || doc.includes(plano(titulo)))) return { tipo, nombre: recortar(titulo, 160) };
  }
  return null;
}

export class Extractor {
  /**
   * @param {{ proveedor: any, modelo?: string, ficha: string, conOrigen?: boolean }} opciones
   *   ficha: nombre del tipo de ficha (va en las instrucciones)
   *   conOrigen: el formato sale de una ficha técnica o un perfil (Formato 7A): dice también si el documento es ese
   */
  constructor({ proveedor, modelo, ficha, conOrigen = false }) {
    this.conOrigen = conOrigen;
    this.proveedor = proveedor;
    this.ajustes = proveedor?.ajustes ?? {}; // lo propio de un proveedor (ver AJUSTES_CLAUDE en ia.mjs); OpenAI no tiene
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
            ...(this.ajustes.esfuerzo ? { esfuerzo: this.ajustes.esfuerzo } : {}),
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
    const numerales = [...new Set(buenas.flatMap((c) => (c.numerales ?? []).flatMap((n) => esquema.resolverBloques(n, true))))];
    const resumen = recortar(String(buenas.find((c) => c.resumen)?.resumen ?? '').trim(), 400);
    // Fe de erratas, adenda: en un conflicto con otro archivo, su valor va primero (ver propuesta.mjs).
    const corrige = buenas.some((c) => c.corrige === true);
    const deOrigen = this.conOrigen ? documentoDeOrigen(buenas, doc.texto) : null;

    // 2. Extracción de esos numerales.
    const e = { datos: [], filas: [], totales: [] };
    const incompletos = [];
    let falla = null;
    if (numerales.length) {
      const r1 = await this.extraerBloques(esquema, numerales, f, signal, '', this.partesDe(esquema, numerales), doc.texto == null);
      // Si no salió ninguna parte, es un error del análisis entero.
      if (r1.falla && r1.incompletos.length >= numerales.length) throw r1.falla;
      juntar(e, r1);
      incompletos.push(...r1.incompletos);
      falla = r1.falla;
      // Claude a veces se salta un numeral que él mismo dijo que el documento trae (las conclusiones, los anexos) o
      // escribe el numeral en vez de la celda. Los que quedaron sin ningún dato válido se piden una vez más, solos.
      if (this.ajustes.releerVacias) {
        const con = new Set(this.revisar(esquema, numerales, e, { resumen: '', t0 }).datos.map((d) => esquema.bloqueDe(d.campo)));
        const vacios = numerales.filter((b) => !con.has(b) && !incompletos.includes(b) && !esquema.tablasDe.get(b)?.length);
        if (vacios.length) {
          // Sin los totales de control: si el documento los trae, a veces responde solo eso.
          const partes = this.partesDe(esquema, vacios).map((p) => ({ ...p, sinControles: true }));
          const otra = await this.extraerBloques(esquema, vacios, f, signal, `${RELEER} En "c" va el código de la celda tal como está en la lista de campos, nunca el número del numeral.`, partes);
          juntar(e, otra);
        }
      }
    }

    // 3. Repesca: líneas del documento cuyo contenido no se usó en ningún dato. La IA dice a qué numerales
    //    van; si son numerales que no se revisaron, se extraen. Así un numeral que la clasificación pasó
    //    por alto no se pierde en silencio, sea cual sea el documento.
    const pesca = await this.repescar(esquema, doc, f, numerales, e, signal, corrige).catch((err) => {
      if (signal?.aborted) throw err;
      console.warn(`[llenado] ${doc.nombre}: repesca omitida (${err.message})`);
      return { bloques: [], parciales: [], lineas: [] };
    });
    const recuperados = pesca.bloques;
    if (recuperados.length) {
      const foco = `estas líneas del documento todavía no se usaron en ningún dato; revisa si traen datos de estos campos:\n${pesca.lineas.map((l) => `- ${l}`).join('\n')}`;
      const r2 = await this.extraerBloques(esquema, recuperados, f, signal, foco);
      juntar(e, r2);
      incompletos.push(...r2.incompletos);
      falla ??= r2.falla;
      for (const b of recuperados) if (!numerales.includes(b)) numerales.push(b);
    }
    this.correrFilasRepetidas(esquema, numerales, e, t0);
    // Valores rechazados por ser el rótulo de su fila o de su columna: la IA leyó mal la columna (puso
    // "Consultorio" donde va cuántos consultorios). Sus bloques también se completan, diciéndole qué se rechazó.
    const rechazos = numerales.length
      ? this.revisar(esquema, numerales, e, { resumen: '', t0 }).descartados.filter((d) => /rótulo/.test(d.motivo ?? ''))
      : [];
    // Escaneados e imágenes: no hay líneas que repescar, pero la IA lee el cuadro y se salta la frase de abajo
    // («El local NO fue afectado por el Fenómeno El Niño» debajo del cuadro de peligros de una foto). Los
    // numerales que ya dieron datos se completan una vez: solo sus campos vacíos.
    const deImagen =
      doc.texto == null && numerales.length
        ? [...new Set(this.revisar(esquema, numerales, e, { resumen: '', t0 }).datos.map((d) => esquema.bloqueDe(d.campo)).filter(Boolean))]
        : [];
    // Líneas ya citadas que traen la opción de un campo que quedó vacío (ver opcionesSinUsar).
    const sueltas =
      doc.texto != null && numerales.length
        ? opcionesSinUsar(esquema, doc.texto, numerales, this.revisar(esquema, numerales, e, { resumen: '', t0 }))
        : { bloques: [], lineas: [] };
    const completados = [...new Set([...(pesca.parciales ?? []), ...rechazos.map((d) => esquema.bloqueDe(d.campo)).filter(Boolean), ...deImagen, ...sueltas.bloques])];
    if (completados.length) {
      const r3 = await this.completarBloques(esquema, completados, f, signal, pesca.lineas, e, rechazos, doc.texto == null, sueltas.lineas).catch((err) => {
        if (signal?.aborted) throw err;
        console.warn(`[llenado] ${doc.nombre}: completar omitido (${err.message})`);
        return null;
      });
      if (r3) {
        juntar(e, r3);
        incompletos.push(...r3.incompletos);
        falla ??= r3.falla;
      }
    }

    if (!numerales.length) return { version: VERSION_ESQUEMA, resumen, corrige, numerales, datos: [], filas: [], descartados: [], ms: Date.now() - t0, ...(deOrigen ? { ficha: deOrigen } : {}) };
    const r = this.revisar(esquema, numerales, e, { resumen, corrige, t0, texto: doc.texto ?? null });
    if (deOrigen) r.ficha = deOrigen;
    if (recuperados.length) r.recuperados = recuperados;
    if (completados.length) r.completados = completados;
    if (incompletos.length) Object.assign(r, { incompletos: [...new Set(incompletos)], errorParcial: falla.message.slice(0, 300) });
    return r;
  }

  /** Partes en que se piden unos bloques (ver Esquema.partes); un proveedor puede pedirlas más pequeñas. */
  partesDe(esquema, bloques) {
    return this.ajustes.camposPorParte ? esquema.partes(bloques, undefined, this.ajustes.camposPorParte) : esquema.partes(bloques);
  }

  promptClasificar(esquema) {
    return [
      `Ficha a llenar: ${this.ficha}. Estos son sus numerales (bloque. título — subnumerales):`,
      esquema.catalogo(),
      '',
      'Sobre el documento de arriba, responde con este JSON:',
      `{"resumen": "<qué es el documento y qué datos trae, máximo 2 oraciones>", "corrige": <true solo si el documento dice expresamente que corrige o reemplaza datos de otro documento (fe de erratas, adenda, versión actualizada); si no, false>, ${this.conOrigen ? '"origen": {"tipo": "ficha técnica" | "perfil" | null, "titulo": "<título del documento, copiado tal cual>"}, ' : ''}"numerales": ["<bloques para los que el documento trae datos concretos, con su id tal como aparece al inicio de cada línea del índice (ej. ${esquema.ejemplosBloques()})>"]}`,
      'Incluye un bloque si el documento trae valores para sus campos, aunque sea uno solo, o datos de los que salen directamente (ej. una tabla de detalle que se suma para un total; un oficio o constancia que dice quién es el titular, qué derecho tiene o qué se acordó). No basta con que solo mencione el tema.',
      'Revisa también las imágenes del documento, si las trae. Ante la duda, incluye el bloque: el paso siguiente descarta lo que no sirva.',
      ...(this.conOrigen
        ? ['"origen": este formato resume la ficha técnica o el estudio de preinversión a nivel de perfil del proyecto. Pon el tipo solo si el documento de arriba ES esa ficha o ese perfil (identifica, formula y evalúa el proyecto entero). Un anexo, un presupuesto, un padrón, una resolución, un informe o un oficio que solo habla del proyecto lleva null.']
        : []),
    ].join('\n');
  }

  /**
   * Extrae los campos de unos bloques. Se piden por partes (ver Esquema.partes), hasta PARTES_A_LA_VEZ
   * llamadas a la vez; el resultado se junta en el orden de las partes. Si una parte falla (aun con sus
   * reintentos), se guarda lo que sí salió y sus bloques van en `incompletos`, para volver a analizar.
   */
  async extraerBloques(esquema, bloques, f, signal, foco = '', partes = this.partesDe(esquema, bloques), releerVacias = false) {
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
    // Escaneados e imágenes: la IA a veces devuelve vacía una parte de un numeral que el documento sí trae (la
    // partida escaneada dio 23 datos en un análisis y 2 en otro). No hay texto para repescar líneas, así que la
    // parte vacía se pide una vez más.
    if (releerVacias && !signal?.aborted) {
      const vacias = res.map((r, i) => (r && !fallidas.includes(i) && !cuenta(r) ? i : -1)).filter((i) => i >= 0);
      await Promise.all(
        vacias.map(async (i) => {
          try {
            res[i] = await this.extraerParte(esquema, partes[i], f, signal, foco || RELEER);
          } catch (err) {
            if (signal?.aborted) throw err;
          }
        }),
      );
    }
    const incompletos = fallidas.flatMap((i) => partes[i].bloques);
    if (!incompletos.length) falla = null;
    const e = { datos: [], filas: [], totales: [] };
    res.forEach((r, i) => juntar(e, conHojaDeSuParte(r, partes[i].ids, esquema)));
    return { ...e, incompletos, falla };
  }

  /**
   * Busca en el texto del documento las líneas que no se usaron (ver lineasSinUsar) y le pregunta a la IA a
   * qué numerales van. Devuelve los numerales que aún no se revisaron y los revisados que no dieron ningún
   * dato (la IA pudo saltárselos: p. ej. la hoja de evaluación de un Excel con muchas tablas), con esas
   * líneas. Solo para documentos con texto: en una imagen o un escaneado no hay líneas que comparar.
   */
  async repescar(esquema, doc, f, revisados, e, signal, corrige = false) {
    const nada = { bloques: [], lineas: [] };
    if (doc.texto == null) return nada;
    // Un archivo que corrige a otros (fe de erratas) es corto, y un mismo valor corregido puede ir en más de un
    // numeral (el área del terreno en el diagnóstico y en el saneamiento): van todas sus líneas con cifras,
    // aunque ya se hayan usado en otro numeral.
    const lineas = corrige ? lineasSinUsar(doc.texto, { datos: [], filas: [], totales: [] }) : lineasSinUsar(doc.texto, e);
    if (!lineas.length) return nada;
    const validos = this.revisar(esquema, revisados, e, { resumen: '', t0: Date.now() });
    const conDatos = new Set([...validos.datos.map((d) => d.campo), ...validos.filas.map((x) => x.tabla)].map((id) => esquema.bloqueDe(id)).filter(Boolean));
    const c = await this.pedir(
      [
        `Ficha a llenar: ${this.ficha}. Estos son sus numerales (bloque. título — subnumerales):`,
        esquema.catalogo(),
        '',
        `Ya se extrajeron datos del documento de arriba para los numerales: ${[...conDatos].join(', ') || 'ninguno'}.`,
        ...(corrige
          ? ['El documento corrige datos de otros archivos (fe de erratas). Sus líneas con cifras:', ...lineas.map((l) => `- ${l}`), '', '¿En qué numerales de la ficha va cada valor que corrige? Un mismo valor puede ir en varios numerales (el área del terreno, por ejemplo, en el diagnóstico del terreno y en el saneamiento): lístalos todos, también los que ya tienen datos.']
          : [
              'Estas líneas del documento NO se usaron en ningún dato:',
              ...lineas.map((l) => `- ${l}`),
              '',
              '¿Alguna trae un valor concreto para un campo de la ficha (un monto, un porcentaje, una cantidad, un nombre, una fecha…) que no esté entre los datos ya extraídos? Di a qué numerales van. Piensa también en los anexos de costos, presupuesto y evaluación.',
            ]),
        'Una fila de una tabla cuenta aunque su numeral ya tenga datos: si la línea no se usó, esa fila quedó sin sacar (el numeral quedó a medias) y hay que listarlo.',
        'Responde con este JSON: {"numerales": ["<id del bloque tal como aparece al inicio de cada línea del índice>"]}. Lista vacía si ninguna línea sirve para la ficha (títulos, texto general, datos que ya están).',
      ].join('\n'),
      f,
      signal,
    );
    // Se vuelven a extraer los que no se revisaron y los revisados sin ningún dato. Los que ya dieron datos se
    // completan: solo sus campos vacíos (una tabla ancha de la que la IA sacó algunas filas y no otras).
    const todos = [...new Set((c.numerales ?? []).flatMap((n) => esquema.resolverBloques(n)))];
    const bloques = todos.filter((b) => !conDatos.has(b));
    const parciales = todos.filter((b) => conDatos.has(b));
    return bloques.length || parciales.length ? { bloques, parciales, lineas } : nada;
  }

  /**
   * Segunda vuelta sobre bloques que ya dieron datos: se piden solo sus campos vacíos, con las líneas del
   * documento que no se usaron y lo que ya se sacó de cada fila (para que un elemento no quede en dos filas).
   * Lo que devuelve la IA para un campo ya lleno se descarta: lo de la primera vuelta no cambia.
   */
  async completarBloques(esquema, bloques, f, signal, lineas, e, rechazos = [], imagen = false, conOpciones = []) {
    const vacio = { datos: [], filas: [], totales: [], incompletos: [], falla: null };
    const validos = this.revisar(esquema, bloques, e, { resumen: '', t0: Date.now() });
    const llenos = new Set(validos.datos.map((d) => d.campo));
    const partes = this.partesDe(esquema, bloques)
      .map((p) => ({ ...p, ids: new Set([...p.ids].filter((id) => !llenos.has(id))), tablas: new Set(), sinControles: true }))
      .filter((p) => p.ids.size);
    if (!partes.length) return vacio;
    const porFila = new Map();
    for (const d of validos.datos) {
      const c = esquema.porId.get(d.campo);
      if (!c) continue;
      const k = `${c.hoja}|${c.fila}`;
      if (!porFila.has(k)) porFila.set(k, []);
      porFila.get(k).push(`${c.id}=${recortar(String(d.valor), 40)}`);
    }
    const ya = [...porFila.values()].slice(0, 60).map((v) => `- ${v.slice(0, 4).join(', ')}${v.length > 4 ? ', …' : ''}`);
    const foco = [
      'completar los campos que quedaron vacíos. Del documento ya se sacaron estos datos (uno por fila de la ficha; no los repitas, sirven para saber qué elemento ya está en qué fila):',
      ...ya,
      ...(lineas.length ? ['Estas líneas del documento todavía no se usaron en ningún dato:', ...lineas.map((l) => `- ${l}`)] : []),
      ...(conOpciones.length
        ? [
            'Estas líneas ya se usaron, pero traen valores (entre «») que son opciones de la lista de campos que quedaron vacíos; ponlos en el campo que les toca (la misma fila o columna del elemento de la línea):',
            ...conOpciones.map((l) => `- ${l}`),
          ]
        : []),
      ...(imagen
        ? ['El documento es una imagen o un escaneado: léelo otra vez completo, también el texto fuera de los cuadros (frases debajo o encima de las tablas, notas al pie, sellos y anotaciones). Solo lo que esté escrito; si un campo no está, no lo pongas.']
        : []),
      ...(rechazos.length
        ? [
            'Estos valores se rechazaron porque son el rótulo de la fila o de la columna, no el dato (la ficha ya trae ese rótulo); en esas celdas va lo que el documento da para ellas (la cantidad, el nombre, el texto):',
            ...rechazos.slice(0, 30).map((d) => `- ${d.campo}: «${recortar(String(d.valor ?? ''), 40)}»`),
          ]
        : []),
      'Llena los campos de abajo que el documento responde. Un elemento que ya está en una fila no va en otra; una fila que quedó a medias se completa con la misma línea del documento.',
    ].join('\n');
    const r = await this.extraerBloques(esquema, bloques, f, signal, foco, partes);
    const pedidos = new Set(partes.flatMap((p) => [...p.ids]));
    const prefijos = [...new Set([...pedidos].filter((id) => id.includes('!')).map((id) => id.split('!')[0]))];
    const idDe = (c) => {
      const x = String(c ?? '').trim().toUpperCase();
      if (pedidos.has(x)) return x;
      const con = prefijos.map((p) => `${p}!${x}`).filter((id) => pedidos.has(id));
      return con.length === 1 ? con[0] : null;
    };
    // Un mismo texto en dos columnas de una fila es una copia: la IA lo repite para no dejar vacía la columna de
    // al lado (la medida de mitigación del cuadro de peligros también en «Características»). Se queda el de
    // la primera lectura; de esta vuelta no entra.
    const textoLibre = (v) => (typeof v === 'string' && v.trim().length >= 12 && /[a-zñ]{4}/i.test(v) ? clave(v) : null);
    const enFila = new Map(); // hoja|fila → textos ya puestos en esa fila
    const anotar = (c, t) => {
      const k = `${c.hoja}|${c.fila}`;
      if (!enFila.has(k)) enFila.set(k, new Set());
      enFila.get(k).add(t);
    };
    for (const d of validos.datos) {
      const c = esquema.porId.get(d.campo);
      const t = textoLibre(d.valor);
      if (c && t && !c.validacion) anotar(c, t);
    }
    const datos = (r.datos ?? []).filter((d) => {
      const id = idDe(d.c);
      if (!id) return false;
      const c = esquema.porId.get(id);
      const t = textoLibre(d.v);
      if (!c || !t || c.validacion) return true;
      if (enFila.get(`${c.hoja}|${c.fila}`)?.has(t)) return false;
      anotar(c, t);
      return true;
    });
    return { ...r, datos, filas: [], totales: [] };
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
    const controles = parte.sinControles ? [] : esquema.controlesDe(parte.bloques);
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
        ...(parte.partido ?? []).map(
          (x) =>
            `PARTE DE UN NUMERAL LARGO: el numeral ${x.bloque} se pide en varias llamadas. En esta van: ${x.aqui}. En otras van: ${x.otras.join('; ')}. Si un dato del documento va en una celda que no está aquí, omítelo: no lo pongas en otra que se le parezca (cada dato va en un solo lugar).`,
        ),
        ...(parte.cortadas ?? []).map(
          (x) =>
            `CUADRO PARTIDO ${x.seccion} (filas «${x.rotulo} 1» a «${x.rotulo} ${x.total}»): aquí van solo las filas ${x.de} a ${x.a}. La fila k es para el elemento k de la lista del documento, contando desde el primero.${x.de > 1 ? ` Los elementos 1 a ${x.de - 1} van en otra llamada: no los pongas aquí. Si el documento tiene ${x.de - 1} elementos o menos, deja estas filas vacías.` : ` Los elementos del ${x.a + 1} en adelante van en otra llamada.`}`,
        ),
        ...(parte.partido?.length || parte.cortadas?.length ? [''] : []),
        ...(foco
          ? [
              `MOTIVO DE ESTA BÚSQUEDA: ${foco}`,
              'Busca con cuidado en todo el documento (texto, tablas e imágenes) los datos que sirven para completar o corregir eso.',
              '',
            ]
          : []),
        'Reglas (para el documento de arriba):',
        '- Solo valores que el documento dice de forma explícita. No inventes ni supongas. No calcules, salvo quitar unidades o separadores, o sumar valores explícitos cuando el campo pide un total y el documento lo da desglosado (ej. aulas por edad → total del nivel); dilo en "nota" con la suma completa (ej. "suma: 28 + 29 + 25"). Si el valor no está explícito o tendrías que deducirlo, omite el campo: no lo pongas con una nota que lo explique.',
        '- Lee la NOTA de cada campo: aclara qué va en él cuando el rótulo de la hoja confunde.',
        '- Toma el valor de la fila (o columna) del documento que mide lo mismo que el campo, aunque otra tenga un nombre más parecido: fíjate en la unidad (aulas, secciones, estudiantes, m², S/, %). Ej.: en «Oferta optimizada de aulas» va el número de aulas («aulas optimizadas»), no la oferta en estudiantes.',
        '- Distingue la situación actual de la situación con proyecto: lo que hoy existe (diagnóstico, oferta actual, activos existentes, cómo está el local) no se llena con lo que el proyecto construirá o comprará (programa arquitectónico, metas, presupuesto), ni al revés.',
        '- Un campo de total (total existente, número total de…) va con el total que el documento da para ese concepto; no pongas una parte (los que se demuelen, los nuevos) como si fuera el total. Y al revés: el campo de una etapa, un rubro o un componente va con el valor de esa parte, no con un total que la incluye (si el documento solo da el total de la fase, deja la etapa vacía).',
        '- Preguntas de Sí/No o de una condición: respóndelas solo si el documento responde esa misma pregunta. No las deduzcas de otro dato (ej. que un predio no esté inscrito no dice si tiene disponibilidad física).',
        '- Listas de elementos (involucrados, localidades, compromisos, profesionales…): pon solo los que el documento presenta como parte de esa lista; quien firma o envía el documento no es un elemento más.',
        '- Un dato o una evaluación que el documento da para un elemento (un ambiente, una UPSS, un bloque, un nivel, un servicio) va solo en ese elemento; no lo copies a otros elementos de la ficha si el documento no dice que también vale para ellos.',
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
        ...(this.ajustes.reglas ?? []).map((r) => `- ${r}`),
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
  revisar(esquema, numerales, e, { resumen, corrige = false, t0, texto = null }) {
    const datos = [];
    const descartados = [];
    const vistos = new Set();
    const porEncabezado = []; // campos leídos de un cuadro con los tipos en columnas (filaConEncabezado)
    // Celdas de los bloques pedidos. Si la IA escribe una celda de anexo sin el prefijo de hoja ("N12" por
    // "I!N12"), se completa cuando solo un anexo pedido tiene esa celda.
    const pedidos = new Set(numerales.flatMap((b) => (esquema.bloques.get(b) ?? []).map((c) => c.id)));
    const prefijos = [...new Set([...pedidos].filter((id) => id.includes('!')).map((id) => id.split('!')[0]))];
    // Si la tienen varios, es la del anexo del que viene hablando la respuesta (hojasPorContexto).
    const hojaDe = hojasPorContexto(e.datos, pedidos);
    // Una celda sin prefijo que no es de ningún bloque pedido ni de la hoja principal («F61» entre «SOST!C61» y
    // «SOST!I61», cuando la IA añade datos de un anexo que no se le pidió): es del anexo del que viene hablando, si
    // el dato con prefijo de antes y el de después nombran el mismo.
    const hojaLibre = hojasPorContexto(e.datos, { has: (id) => esquema.porId.has(id) }, true);
    const campoDe = (c, dato) => {
      const id = String(c ?? '').trim().toUpperCase().replace(/^.*\s(?=[A-Z0-9]+!)/, '');
      const directo = esquema.porId.get(id);
      const delContexto = esquema.porId.get(hojaDe.get(dato));
      if (directo && pedidos.has(directo.id)) {
        // «I33» está también en la hoja principal: es la del anexo si los datos de antes y de después son de él y el
        // valor no cabe en la principal, o si sale de la misma línea que los de su fila en el anexo.
        if (!delContexto || id.includes('!') || !validar(delContexto, dato?.v, dato?.cita).ok) return directo;
        return !validar(directo, dato?.v, dato?.cita).ok || deSuFila(e.datos, dato, delContexto) ? delContexto : directo;
      }
      if (id.includes('!')) return directo;
      const conPrefijo = prefijos.map((p) => `${p}!${id}`).filter((x) => pedidos.has(x));
      return conPrefijo.length === 1 ? esquema.porId.get(conPrefijo[0]) : delContexto ?? directo ?? esquema.porId.get(hojaLibre.get(dato));
    };
    for (let d of repetidosPorSuFila(esquema, e.datos)) {
      const crudo = d;
      const campo = campoDe(d?.c, d);
      if (!campo) {
        descartados.push({ campo: d?.c ?? null, valor: d?.v ?? null, motivo: 'celda desconocida' });
        continue;
      }
      if (vistos.has(campo.id)) continue;
      if (esquema.persona.has(campo.id)) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: 'no lo llena la IA: lo decide la persona responsable o queda vacío al formular' });
        continue;
      }
      if (texto && (typeof d.v === 'string' || typeof d.cita === 'string')) d = { ...d, v: comoEnDocumento(d.v, texto), cita: comoEnDocumento(d.cita, texto) };
      // Las revisiones intermedias (sin texto ni resumen) no tienen con qué mirarlo: solo la final.
      if ((texto || resumen) && socialSinRespaldo(campo, { texto, resumen, cita: d.cita, nota: d.nota })) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: 'el campo es a precios sociales y el documento no habla de precios sociales' });
        continue;
      }
      // Número leído de un cuadro ancho o por periodos: se toma el de la columna que lleva el código o el número
      // de periodo del campo (valorDeColumna, valorDePeriodo).
      const col = texto && /^\s*-?[\d\s.,]+\s*$/.test(String(d.v ?? ''))
        ? valorDeColumna(texto, campo, d.cita, { variable: enMontosDePeriodos(esquema, campo), distintivas: palabrasDistintivas(esquema.titulos, campo.seccion) })
        : null;
      const leido = col && aNumero(d.v) !== col.valor ? col : null;
      if (leido) d = { ...d, v: leido.valor, nota: `${d.nota ? `${d.nota} ` : ''}(columna ${leido.codigo} del cuadro; la lectura decía ${d.v})` };
      // Monto de un cronograma con el periodo nombrado en la cita: se relee la celda de ese periodo (montoDePeriodoCitado).
      if (!leido && texto && /^\s*-?[\d\s.,]+\s*$/.test(String(d.v ?? '')) && enMontosDePeriodos(esquema, campo)) {
        const mp = montoDePeriodoCitado(texto, campo, d.cita);
        if (mp?.vacia) {
          descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: `la columna «${mp.columna}» de esa fila del cuadro no tiene monto` });
          continue;
        }
        if (mp && aNumero(d.v) !== mp.valor) d = { ...d, v: mp.valor, nota: `${d.nota ? `${d.nota} ` : ''}(columna «${mp.columna}» del cuadro; la lectura decía ${d.v})` };
      }
      // Cuadro con los tipos en columnas (filaConEncabezado): el número va en la columna que nombra el rótulo del
      // campo; si esa celda está vacía en la fila, el documento no da ese dato. Después se completan con la misma
      // fila los campos hermanos (mismo bloque de la etiqueta, misma columna de la ficha) que la IA no puso.
      if (texto && /^\s*-?[\d\s.,]+\s*%?\s*$/.test(String(d.v ?? '')) && campo.validacion?.tipo === 'numero') {
        const fc = filaConEncabezado(texto, d.cita);
        const k = fc ? columnaDeRotulo(fc.encabezado, campo) : -1;
        if (k >= 0) {
          const celda = fc.fila[k] ?? '';
          if (!celda) {
            descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: `la columna «${fc.encabezado[k]}» del cuadro está vacía en esa fila` });
            // la fila sí está ubicada: sus otros tipos se completan igual
            if (campo.validacion?.porcentaje) porEncabezado.push({ campo, fc, cita: d.cita, pagina: d.p });
            continue;
          }
          const n = numeroDeCelda(celda.replace(/\s*%$/, ''));
          const leidoN = aNumero(String(d.v).replace(/\s*%$/, ''));
          const mismo = n !== null && leidoN !== null && (Math.abs(n - leidoN) < 1e-9 || (/%$/.test(celda) && Math.abs(n / 100 - leidoN) < 1e-9));
          if (n !== null && !mismo) d = { ...d, v: celda, nota: `${d.nota ? `${d.nota} ` : ''}(columna «${fc.encabezado[k]}» del cuadro; la lectura decía ${d.v})` };
          if (campo.validacion?.porcentaje) porEncabezado.push({ campo, fc, cita: d.cita, pagina: d.p });
        }
      }
      // Opción de la lista copiada a medias porque el documento parte la línea: se completa con el texto.
      const entera = opcionDelTexto(campo, d.v, texto);
      if (entera) d = { ...d, v: entera };
      const r = validar(campo, d.v, d.cita);
      if (!r.ok) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: r.motivo });
        continue;
      }
      const explicada = respuestaDeLaNota(campo, r.valor, d.nota);
      if (explicada !== null) r.valor = explicada;
      const dicha = respuestaDeLaCita(campo, r.valor, d.cita, d.nota);
      if (dicha !== null) r.valor = dicha;
      if (campo.validacion?.tipo === 'catalogo' && !citaNombraCodigo(campo, r.valor, d.cita)) {
        // La IA citó el encabezado del cuadro: la cita es la línea que nombra el lugar; si ninguna lo nombra, no es un dato.
        const suya = lineaQueNombra(campo, r.valor, texto);
        if (suya) d = { ...d, cita: suya };
        else if (texto) {
          descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: 'el documento no nombra ese lugar' });
          continue;
        } else if (!/^\d+$/.test(String(d.v ?? '').trim())) d = { ...d, cita: `${d.cita ?? ''} (${d.v})`.trim() };
      }
      if ((texto || resumen) && codigoSinCita(d.v, d.cita, texto) && !citaNombraCodigo(campo, d.v, d.cita)) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: 'el código no está en su cita' });
        continue;
      }
      if (notaDudosa(d.nota, campo) || negativoPorAusencia(r.valor, d.nota)) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: `no está explícito en el documento (nota: ${String(d.nota).slice(0, 120)})` });
        continue;
      }
      if (ceroPorRaya(r.valor, d.cita)) {
        descartados.push({ campo: campo.id, valor: d.v ?? null, motivo: 'el documento trae una raya en esa celda del cuadro, no un cero' });
        continue;
      }
      vistos.add(campo.id);
      const suma = corregirSuma(r.valor, d.nota);
      const nota = suma ? suma.nota : d.nota;
      datos.push(
        conCrudo(
          {
            campo: campo.id,
            valor: suma ? suma.valor : r.valor,
            pagina: Number.isInteger(d.p) ? d.p : null,
            cita: String(d.cita ?? '').slice(0, 160),
            ...(nota ? { nota: String(nota).slice(0, 400) } : {}),
          },
          crudo,
        ),
      );
    }

    // Hermanos de un campo leído de un cuadro con los tipos en columnas: los demás tipos de la misma fila.
    for (const { campo, fc, cita, pagina } of porEncabezado) {
      const bloque = String(campo.etiqueta ?? '').split(' · ').slice(0, -1).join(' · ');
      if (!bloque) continue;
      for (const h of esquema.campos) {
        if (vistos.has(h.id) || !pedidos.has(h.id) || h.hoja !== campo.hoja || h.columna !== campo.columna) continue;
        if (String(h.etiqueta ?? '').split(' · ').slice(0, -1).join(' · ') !== bloque) continue;
        const k = columnaDeRotulo(fc.encabezado, h);
        const celda = k >= 0 ? fc.fila[k] ?? '' : '';
        if (!celda) continue;
        const r = validar(h, celda, cita);
        if (!r.ok) continue;
        vistos.add(h.id);
        datos.push({ campo: h.id, valor: r.valor, pagina: Number.isInteger(pagina) ? pagina : null, cita: String(cita ?? '').slice(0, 160), nota: `(columna «${fc.encabezado[k]}» de la misma fila del cuadro)` });
      }
    }

    // En esas filas, una columna que depende solo del tipo de la fila (el factor de corrección de «Mano de obra no
    // calificada» es el mismo en todas las acciones): si la IA lo dio en otra fila del mismo tipo y esta fila tiene
    // su porcentaje, se repite aquí. Solo con un valor único para ese tipo en lo leído.
    if (porEncabezado.length) {
      const ultima = (x) => String(x?.etiqueta ?? '').split(' · ').pop();
      const bloques = new Set(porEncabezado.map(({ campo }) => `${campo.hoja}|${String(campo.etiqueta ?? '').split(' · ').slice(0, -1).join(' · ')}`));
      const porTipo = new Map(); // columna|rótulo → valores dados
      for (const x of datos) {
        const c = esquema.porId.get(x.campo);
        if (!c || c.validacion?.porcentaje) continue;
        const k = `${c.hoja}|${c.columna}|${ultima(c)}`;
        porTipo.set(k, [...(porTipo.get(k) ?? []), x]);
      }
      for (const x of [...datos]) {
        const c = esquema.porId.get(x.campo);
        if (!c?.validacion?.porcentaje || !bloques.has(`${c.hoja}|${String(c.etiqueta ?? '').split(' · ').slice(0, -1).join(' · ')}`)) continue;
        for (const g of esquema.campos) {
          if (g.hoja !== c.hoja || g.fila !== c.fila || g.id === c.id || vistos.has(g.id) || !pedidos.has(g.id)) continue;
          const dados = porTipo.get(`${g.hoja}|${g.columna}|${ultima(g)}`) ?? [];
          if (!dados.length || new Set(dados.map((y) => String(y.valor))).size !== 1) continue;
          const r = validar(g, dados[0].valor, dados[0].cita);
          if (!r.ok) continue;
          vistos.add(g.id);
          datos.push({ campo: g.id, valor: r.valor, pagina: dados[0].pagina ?? null, cita: dados[0].cita, nota: `(el mismo valor que ${dados[0].campo}: depende solo del tipo de la fila)` });
        }
      }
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
        const crudo = comoEnDocumento(f.v[col.col] ?? f.v[col.col.toLowerCase()], texto);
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
    periodosCorridos(esquema, datos, texto);
    montosAgrupados(esquema, datos, texto, descartados);
    const repetidas = sinFilasRepetidas(esquema, datos, descartados);
    // La IA repitió una fila de una tabla sin rótulos y corrió las de abajo una fila (el ES 4 en la fila 5 y el 5
    // fuera de la tabla). Quitada la repetida, las de abajo suben: así la última queda libre para lo que faltó.
    const corridas = [];
    const tablas = new Set(repetidas.map((d) => tablaOrdinal(esquema, d.campo)).filter(Boolean));
    if (tablas.size)
      for (const [i, id] of filasCorridas(esquema, datos).destino)
        if (tablas.has(tablaOrdinal(esquema, id))) {
          corridas.push([datos[i].crudo, id]);
          datos[i] = conCrudo({ ...datos[i], campo: id }, datos[i].crudo);
        }

    soloAcciones(esquema.acciones, datos, descartados);

    // Totales declarados por el documento (ver Esquema.controles): un número por control, el primero.
    const totales = [];
    for (const t of Array.isArray(e.totales) ? e.totales : []) {
      const k = esquema.controles.find((x) => x.id === String(t?.id ?? '').trim());
      const n = aNumero(t?.v);
      if (!k || n === null || totales.some((x) => x.control === k.id)) continue;
      totales.push({ control: k.id, valor: n, pagina: Number.isInteger(t.p) ? t.p : null, cita: String(t.cita ?? '').slice(0, 160) });
    }
    descartados.push(...(e.descartadosPrevios ?? []));
    const res = { version: VERSION_ESQUEMA, resumen, corrige, numerales, datos, filas, totales, descartados, ms: Date.now() - t0 };
    // Para corregir la extracción antes de completarla (ver correrFilasRepetidas); no se guarda.
    return Object.defineProperty(res, 'filasRepetidas', { value: { fuera: new Set(repetidas.map((d) => d.crudo)), corridas } });
  }

  /**
   * Aplica a lo extraído (`e`) lo que la revisión corrige de las filas: quita las filas repetidas y sube las
   * de abajo. Antes de completar, para que la vuelta que completa vea libre la última fila de la tabla y la
   * llene con la línea del documento que no se usó (no la fila que la IA dejó vacía al repetir).
   */
  correrFilasRepetidas(esquema, numerales, e, t0) {
    if (!numerales.length) return;
    const r = this.revisar(esquema, numerales, e, { resumen: '', t0 });
    const { fuera, corridas } = r.filasRepetidas;
    if (!corridas.length) return;
    const a = new Map(corridas);
    e.descartadosPrevios = [...(e.descartadosPrevios ?? []), ...r.descartados.filter((d) => d.motivo === 'fila repetida de otra fila')];
    e.datos = e.datos.filter((d) => !fuera.has(d)).map((d) => (a.has(d) ? { ...d, c: a.get(d) } : d));
  }
}

/** Guarda en el dato, sin que se escriba en el análisis, el dato tal como lo dio la IA. */
function conCrudo(dato, crudo) {
  return Object.defineProperty(dato, 'crudo', { value: crudo });
}
