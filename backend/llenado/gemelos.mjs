// Cuadros gemelos: la ficha pide el mismo cuadro, con los mismos rubros, para dos sistemas (los costos de operación y
// mantenimiento del agua potable y los del saneamiento) y el documento también trae uno de cada uno. Donde el segundo
// deja una celda vacía («Herramientas | – | – | –»), la IA la llenaba con la línea del primero. Aquí se mira de qué
// cuadro del documento es la línea citada, por el título que lleva encima, y el dato va al cuadro de la ficha que le
// corresponde.
import { clave } from './valores.mjs';

const CORTAS = new Set(['para', 'con', 'sin', 'por', 'del', 'las', 'los', 'una', 'que', 'proyecto', 'costos', 'costo', 'cuadro', 'segun']);
const trozos = (t) => clave(String(t ?? '').replace(/[|\t]/g, ' ')).split(/[^a-z0-9ñ.,%/]+/).filter((x) => /[a-z0-9ñ]/.test(x));
const palabrasDe = (t) => new Set(clave(String(t ?? '')).split(/[^a-zñ]+/).filter((x) => x.length >= 4 && !CORTAS.has(x)));

/** ¿Los trozos de la cita aparecen en la línea, en orden y desde su comienzo? (la IA omite columnas al citar) */
function citaDeLinea(cita, linea) {
  if (cita[0] !== linea[0]) return false;
  let j = 0;
  for (const x of cita) {
    while (j < linea.length && linea[j] !== x) j++;
    if (j++ >= linea.length) return false;
  }
  return true;
}

/** Títulos de un numeral y de los que lo contienen (3.7.1.C, 3.7.1, 3.7), en palabras. */
function palabrasDeNumeral(esquema, seccion) {
  const partes = String(seccion).split('.');
  const out = new Set();
  for (let n = partes.length; n > 0; n--) for (const p of palabrasDe(esquema.titulos?.get?.(partes.slice(0, n).join('.')))) out.add(p);
  return out;
}

/**
 * @param {object} esquema
 * @param {object[]} datos lo que dio un archivo ({ campo, valor, cita, … })
 * @param {string|null} texto el texto del archivo
 * @returns {object[]|null} los datos corregidos, o null si no cambia nada. Un dato solo se mueve (o se quita, si su
 *   lugar ya está dicho) cuando todas las líneas que calzan con su cita son del cuadro del otro sistema y el documento
 *   trae, además, un cuadro propio del sistema donde se puso.
 */
export function separarGemelos(esquema, datos, texto) {
  if (!texto || !datos?.length) return null;
  const kGemelo = (c) => `${c.hoja}|${c.etiqueta}|${c.columna}`;
  const familias = new Map(); // «hoja|rótulo|columna» → campos, uno por numeral
  for (const c of esquema.campos) if (c.columna && !c.virtual) familias.set(kGemelo(c), [...(familias.get(kGemelo(c)) ?? []), c]);
  const lineas = String(texto).split('\n').map((l) => ({ l, cuadro: /[|\t]/.test(l), t: trozos(l) }));

  /** El numeral, de entre los gemelos, cuyo nombre lleva el título de encima de la línea; null si no se sabe. */
  const propias = new Map();
  const numeralDeLinea = (i, secciones) => {
    const k = secciones.join('|');
    if (!propias.has(k)) {
      const todas = secciones.map((s) => palabrasDeNumeral(esquema, s));
      propias.set(k, todas.map((set, n) => new Set([...set].filter((p) => todas.every((o, m) => m === n || !o.has(p))))));
    }
    const suyas = propias.get(k);
    for (let j = i - 1; j >= Math.max(0, i - 80); j--) {
      const { l, cuadro } = lineas[j];
      if (cuadro || !l.trim() || l.length > 120) continue;
      const de = palabrasDe(l);
      const cuales = secciones.filter((_, n) => [...suyas[n]].some((p) => de.has(p)));
      if (cuales.length) return cuales.length === 1 ? cuales[0] : null;
    }
    return null;
  };

  const dichos = new Set(datos.map((d) => d.campo));
  let cambia = false;
  const out = [];
  for (const d of datos) {
    const c = esquema.porId.get(d.campo);
    const gemelos = c ? familias.get(kGemelo(c)) : null;
    const cita = trozos(d.cita);
    const sirve = gemelos?.length > 1 && cita.length >= 4 && /[a-zñ]{4}/.test(clave(d.cita)) && cita.filter((x) => /^\d/.test(x)).length >= 2;
    if (!sirve) {
      out.push(d);
      continue;
    }
    const secciones = [...new Set(gemelos.map((g) => g.seccion))];
    const rotulo = cita.slice(0, cita.findIndex((x) => /^\d/.test(x)));
    let propio = false; // ¿el documento trae este rubro en un cuadro del sistema donde se puso el dato?
    const de = new Set();
    lineas.forEach((x, i) => {
      if (!x.cuadro || x.t[0] !== rotulo[0]) return;
      const calza = citaDeLinea(cita, x.t);
      if (!calza && (propio || !citaDeLinea(rotulo.slice(0, -1).length ? rotulo.slice(0, -1) : rotulo, x.t))) return;
      const s = numeralDeLinea(i, secciones);
      if (calza) de.add(s);
      if (s === c.seccion) propio = true;
    });
    const [suyo] = de;
    const destino = de.size === 1 && suyo && suyo !== c.seccion && propio ? gemelos.filter((g) => g.seccion === suyo) : [];
    if (destino.length !== 1) {
      out.push(d);
      continue;
    }
    cambia = true;
    if (dichos.has(destino[0].id)) continue;
    dichos.add(destino[0].id);
    out.push({ ...d, campo: destino[0].id });
  }
  return cambia ? out : null;
}

/**
 * Casillas marcadas de más: de una lista de opciones con casilla («Por contrata», «Asociación público privada»), la IA
 * marca la que dice el documento y, con la misma frase, también otra. Sobra la marca cuya cita no trae ninguna de las
 * palabras propias de su opción y sí las de otra opción de la lista que el mismo archivo también marca.
 * @returns {object[]|null} los datos sin esas marcas, o null si no sobra ninguna
 */
export function sinMarcasDeMas(esquema, datos) {
  const listas = new Map(); // «numeral|comienzo del rótulo» → opciones
  const deLista = (c) => {
    const i = String(c?.etiqueta ?? '').indexOf(':');
    const unica = c?.validacion?.tipo === 'lista' && c.validacion.valores?.length === 1;
    return unica && i > 0 && !c.columna ? `${c.hoja}|${c.seccion}|${c.col}|${c.etiqueta.slice(0, i)}` : null;
  };
  for (const c of esquema.campos) {
    const k = deLista(c);
    if (k) listas.set(k, [...(listas.get(k) ?? []), { id: c.id, palabras: palabrasDe(c.etiqueta.slice(c.etiqueta.indexOf(':') + 1).replace(/\bmarcar\b.*$/i, '')) }]);
  }
  const marcas = new Map((datos ?? []).map((d) => [d.campo, d]));
  const sobran = new Set();
  for (const ops of listas.values()) {
    const puestas = ops.filter((o) => marcas.has(o.id));
    if (puestas.length < 2) continue;
    const propias = new Map(ops.map((o) => [o.id, [...o.palabras].filter((p) => ops.every((x) => x === o || !x.palabras.has(p)))]));
    for (const o of puestas) {
      const cita = palabrasDe(marcas.get(o.id).cita);
      const nombra = (x) => propias.get(x.id).some((p) => cita.has(p));
      if (propias.get(o.id).length && !nombra(o) && puestas.some((x) => x !== o && nombra(x))) sobran.add(o.id);
    }
  }
  return sobran.size ? datos.filter((d) => !sobran.has(d.campo)) : null;
}
