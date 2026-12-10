// Qué tipo de dato va en cada celda que llena el usuario cuando el formato no lo dice (sin lista ni regla
// de número). Se deduce de cómo la usan las fórmulas del formato en blanco: si una fórmula la suma, resta,
// multiplica o divide (directo o a través de celdas que solo la copian), ahí va un número; un texto daría
// #VALUE! o quedaría fuera de la suma. El formato de número de la celda solo dice si es un porcentaje o
// una fecha: por sí solo no basta (hay celdas de texto con formato de número por estilos copiados).
//
// La regla deducida se guarda en el campo (validacion con inferido: true) y la usan igual que una regla
// del formato: la IA al extraer (esquema.linea), la validación de lo extraído y de la propuesta, y la
// revisión de la ficha.
import { esquemaDe } from './esquema.mjs';
import { NoSoportada, analizar, celdasDe } from './formula.mjs';
import { abrirLibro, formatosDeCeldas } from '../xlsx-celdas.mjs';

/** Funciones cuyos argumentos se usan como números (todos, o solo los índices dados). */
const NUMERICAS = {
  SUM: null, PRODUCT: null, AVERAGE: null, SUMPRODUCT: null, MIN: null, MAX: null, MEDIAN: null,
  STDEV: null, VAR: null, SQRT: null, ABS: null, INT: null, POWER: null, MOD: null, EXP: null, LN: null,
  ROUND: [0], ROUNDUP: [0], ROUNDDOWN: [0], TRUNC: [0], CEILING: [0], FLOOR: [0],
  SUMIF: 'sumif', AVERAGEIF: 'sumif', SUMIFS: [0], AVERAGEIFS: [0],
};
/** Funciones que devuelven uno de sus argumentos (el uso de la fórmula pasa a esos argumentos). */
const PASAN = { IF: (i) => i > 0, IFERROR: () => true, IFNA: () => true, CHOOSE: (i) => i > 0 };
const MAX_RANGO = 5000;

/**
 * Celdas que el formato usa como números. `libro`: hoja → celdas con .formulas y .formula (ver xlsx-celdas).
 * Una celda sola en una cuenta (A1*2, ROUND(A1;2)) es número seguro: un texto daría #VALUE!. Un rango dentro
 * de una suma no siempre: SUM salta los textos, y hay fórmulas que suman toda una fila solo para ver si está
 * vacía (SUM(C75:L75)=0). Por eso un rango cuenta solo si no tiene ninguna celda que se sabe de texto
 * (`esTexto`: lista desplegable o formato Texto).
 * @param {(hoja: string, celda: string) => boolean} [esTexto]
 * @returns {Set<string>} "hoja!celda"
 */
export function celdasNumericas(libro, esTexto = () => false) {
  const numericas = new Set();
  const pasa = new Map(); // "hoja!celda" con fórmula → celdas cuyo valor devuelve tal cual (=A1, IF(…;A1;B1))
  const marcar = (clave, uso, desde) => {
    if (uso === 'numero') numericas.add(clave);
    else if (uso === 'pasa') pasa.set(desde, [...(pasa.get(desde) ?? []), clave]);
  };
  const recorrer = (n, hoja, uso, desde) => {
    if (!n) return;
    if (n.k === 'ref') return marcar(`${n.hoja ?? hoja}!${n.celda.replace(/\$/g, '')}`, uso, desde);
    if (n.k === 'rango') {
      if (uso !== 'numero') return; // un rango que se devuelve tal cual (o se busca) no dice nada
      const h = n.hoja ?? hoja;
      const celdas = /^\$?[A-Z]+\$?\d+$/.test(n.a) && /^\$?[A-Z]+\$?\d+$/.test(n.b) ? celdasDe(n.a.replace(/\$/g, ''), n.b.replace(/\$/g, '')) : [];
      if (celdas.length > MAX_RANGO || celdas.some((c) => esTexto(h, c))) return;
      for (const c of celdas) numericas.add(`${h}!${c}`);
      return;
    }
    if (n.k === 'neg') return recorrer(n.e, hoja, 'numero', desde);
    if (n.k === 'bin') {
      const hijos = ['+', '-', '*', '/', '^'].includes(n.op) ? 'numero' : 'otro';
      recorrer(n.izq, hoja, hijos, desde);
      recorrer(n.der, hoja, hijos, desde);
      return;
    }
    if (n.k === 'fn') {
      const fn = String(n.fn).toUpperCase();
      const num = NUMERICAS[fn];
      n.args.forEach((a, i) => {
        let u = 'otro';
        if (num === null) u = 'numero';
        else if (num === 'sumif') u = i === (n.args.length > 2 ? 2 : 0) ? 'numero' : 'otro';
        else if (Array.isArray(num)) u = num.includes(i) ? 'numero' : 'otro';
        else if (PASAN[fn]?.(i)) u = uso;
        recorrer(a, hoja, u, desde);
      });
    }
  };
  for (const [hoja, m] of libro) {
    for (const celda of m.formulas ?? []) {
      const f = m.formula?.(celda);
      if (!f) continue;
      let arbol;
      try {
        arbol = analizar(f);
      } catch (e) {
        if (e instanceof NoSoportada) continue;
        throw e;
      }
      recorrer(arbol, hoja, 'pasa', `${hoja}!${celda}`);
    }
  }
  // Una celda que solo copia a otra (=Anexo!H82) y se usa como número hace número a la que copia.
  const pendientes = [...numericas];
  while (pendientes.length) {
    for (const c of pasa.get(pendientes.pop()) ?? []) {
      if (numericas.has(c)) continue;
      numericas.add(c);
      pendientes.push(c);
    }
  }
  return numericas;
}

/** Regla deducida para una celda que el formato usa como número (o null si no se deduce nada). */
function reglaDeducida(numericas, formato, hoja, celda) {
  if (!numericas.has(`${hoja}!${celda}`)) return null;
  const f = formato(hoja, celda);
  if (f === 'fecha') return { tipo: 'fecha', detalle: 'Fecha dd/mm/aaaa', inferido: true };
  if (f === 'texto') return null; // formato Texto a propósito: se respeta
  return {
    tipo: 'numero',
    detalle: f === 'porcentaje' ? 'Número (porcentaje; la ficha calcula con él, nunca un texto)' : 'Número (la ficha calcula con él: nunca un texto)',
    inferido: true,
    ...(f === 'porcentaje' ? { porcentaje: true } : {}),
  };
}

const cache = new Map();
/**
 * Pone la regla deducida en los campos y columnas de tabla sin regla del formato (una vez por plantilla).
 * @returns {Promise<{ campos: number, columnas: number }>}
 */
export function tiposDe(plantilla, esquema) {
  if (!cache.has(plantilla.id)) {
    const p = (async () => {
      if (!plantilla.rutaBase) return { campos: 0, columnas: 0 };
      const doc = await abrirLibro(plantilla.rutaBase);
      // Todas las hojas: una celda de la ficha puede copiarse en una hoja de cálculos que es la que suma.
      const libro = new Map(doc.nombres.map((h) => [h, doc.hoja(h)]).filter(([, m]) => m?.formulas?.size));
      const formato = await formatosDeCeldas(plantilla.rutaBase, esquema.hojas);
      // Celdas que se sabe que llevan texto: las de lista desplegable y las de formato Texto.
      const listas = new Set();
      for (const c of esquema.campos) if (c.celda && c.validacion?.tipo === 'lista') listas.add(`${c.hoja ?? esquema.hoja}!${c.celda}`);
      for (const t of esquema.tablas.values())
        for (const col of t.columnas ?? [])
          if (col.validacion?.tipo === 'lista') for (let f = t.filaIni; f <= t.filaFin; f++) listas.add(`${t.hoja}!${col.col}${f}`);
      const numericas = celdasNumericas(libro, (h, c) => listas.has(`${h}!${c}`) || formato(h, c) === 'texto');
      let campos = 0;
      let columnas = 0;
      for (const c of esquema.campos) {
        if (c.virtual || !c.celda || c.validacion) continue;
        const r = reglaDeducida(numericas, formato, c.hoja ?? esquema.hoja, c.celda);
        if (r) (c.validacion = r), campos++;
      }
      for (const t of esquema.tablas.values())
        for (const col of t.columnas ?? []) {
          if (col.validacion) continue;
          // La columna es numérica si el formato calcula con ella en alguna de sus filas.
          let r = null;
          for (let f = t.filaIni; f <= t.filaFin && !r; f++) r = reglaDeducida(numericas, formato, t.hoja, `${col.col}${f}`);
          if (r) (col.validacion = r), columnas++;
        }
      return { campos, columnas, sumas: sumasDeFila(libro, esquema) };
    })();
    cache.set(
      plantilla.id,
      p.catch((e) => {
        console.warn(`[tipos] ${plantilla.id}: ${e.message}`);
        return { campos: 0, columnas: 0 };
      }),
    );
  }
  return cache.get(plantilla.id);
}

/** Esquema de la plantilla con las reglas deducidas ya puestas. */
export async function esquemaListo(plantilla) {
  const esquema = esquemaDe(plantilla);
  const t = await tiposDe(plantilla, esquema);
  esquema.sumasDeFila ??= t.sumas ?? [];
  return esquema;
}

const REF_SUMA = String.raw`\$?([A-Z]{1,3})\$?(\d+)`;
const TOTAL_PRIMERO = new RegExp(String.raw`^\s*[+=]?\s*IF\(\s*${REF_SUMA}\s*=\s*SUM\(\s*${REF_SUMA}\s*:\s*${REF_SUMA}\s*\)\s*[,;]`, 'i');
const SUMA_PRIMERO = new RegExp(String.raw`^\s*[+=]?\s*IF\(\s*SUM\(\s*${REF_SUMA}\s*:\s*${REF_SUMA}\s*\)\s*=\s*${REF_SUMA}\s*[,;]`, 'i');
const numCol = (letras) => [...letras].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const letrasCol = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};

/**
 * Filas con total y desglose: el formato controla que el total sea la suma de las partes de la misma fila
 * (8.2.4: IF(G303=SUM(I303:O303),"","Verificar (no coincide con el total)")). Solo cuenta si el total y al
 * menos dos partes son campos que llena el usuario.
 * @returns {{ hoja: string, total: string, partes: string[] }[]}  ids de campo
 */
export function sumasDeFila(libro, esquema) {
  const campoDe = new Map();
  for (const c of esquema.campos) if (c.celda && !c.virtual) campoDe.set(`${c.hoja ?? esquema.hoja}!${c.celda}`, c);
  const out = [];
  const vistas = new Set();
  for (const [hoja, m] of libro) {
    for (const celda of m.formulas ?? []) {
      const f = m.formula(celda);
      let total, ini, fin;
      let x = TOTAL_PRIMERO.exec(f);
      if (x) [total, ini, fin] = [[x[1], +x[2]], [x[3], +x[4]], [x[5], +x[6]]];
      else if ((x = SUMA_PRIMERO.exec(f))) [ini, fin, total] = [[x[1], +x[2]], [x[3], +x[4]], [x[5], +x[6]]];
      else continue;
      if (total[1] !== ini[1] || ini[1] !== fin[1]) continue;
      const t = campoDe.get(`${hoja}!${total[0]}${total[1]}`);
      if (!t) continue;
      const partes = [];
      for (let col = numCol(ini[0]); col <= numCol(fin[0]); col++) {
        const c = campoDe.get(`${hoja}!${letrasCol(col)}${ini[1]}`);
        if (c && c.id !== t.id) partes.push(c.id);
      }
      const k = `${t.id}|${partes.join(',')}`;
      if (partes.length >= 2 && !vistas.has(k)) {
        vistas.add(k);
        out.push({ hoja, total: t.id, partes });
      }
    }
  }
  return out;
}
