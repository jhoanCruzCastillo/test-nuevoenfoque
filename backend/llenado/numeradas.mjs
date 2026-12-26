// Tablas de filas numeradas («Activo 1», «Activo 2»…; «Componente 1»…): el formato no dice qué va en cada fila, el
// orden lo pone cada documento. Aquí se reconocen y se ponen de acuerdo los archivos: el mismo elemento («Emisor»)
// va en la misma fila aunque un archivo lo nombre segundo y otro tercero.
//
// El nombre de la fila es el valor de su columna de texto con más valores distintos (el activo, el componente, el
// involucrado). Las tablas numeradas sin una columna así (los montos de «Componente 3» en un cronograma)
// no se tocan: su número es el de la fila de otro cuadro. Tampoco las filas cuyo número dice cuál es («alternativa 1»,
// «Año 5»).
import { parecido } from './propuesta.mjs';
import { enRango } from './porCuadro.mjs';
import { clave, iguales } from './valores.mjs';

const NUMERADA = /^(.*[a-zñáéíóú].*?)\s+(\d{1,2})$/i;
// El número dice cuál es, no en qué orden se anotó: la alternativa 1, el año 5, el tercer grado.
const NUMERO_PROPIO = /\b(alternativa|a[ñn]o|periodo|mes|bimestre|trimestre|semestre|etapa|fase|nivel|piso|grado|ciclo|edad|zona|grupo)$/i;
const FECHA = /^\d{1,2}\/\d{1,2}\/\d{4}$/;
const conLetras = (v) => typeof v === 'string' && (v.match(/[a-záéíóúñ]/gi) ?? []).length >= 4;
const vacia = (v) => v === undefined || v === null || String(v).trim() === '' || String(v).trim() === '-';

const cache = new WeakMap(); // esquema → { tablas, deCampo }

/**
 * Tablas numeradas del esquema: campos cuyo rótulo es «texto k», con una fila de la hoja por cada k = 1, 2, 3…
 * @returns {{ tablas: object[], deCampo: Map<string, object> }} cada tabla: { seccion, rotulo, filas: [fila de la
 *   hoja de k = 1, 2…], cols: [columnas con letra o número de columna], campo: Map «col|k» → campo }
 */
export function tablasNumeradas(esquema) {
  if (cache.has(esquema)) return cache.get(esquema);
  const grupos = new Map();
  for (const c of esquema.campos) {
    const m = !c.virtual && Number.isInteger(c.fila) ? NUMERADA.exec(String(c.etiqueta ?? '').trim()) : null;
    if (!m || NUMERO_PROPIO.test(m[1])) continue;
    const k = `${c.hoja}|${c.seccion}|${m[1]}`;
    if (!grupos.has(k)) grupos.set(k, { seccion: c.seccion, rotulo: m[1], celdas: [] });
    grupos.get(k).celdas.push({ c, k: +m[2] });
  }
  const tablas = [];
  const deCampo = new Map();
  for (const g of grupos.values()) {
    const filaDe = new Map(); // k → fila de la hoja
    let buena = true;
    for (const { c, k } of g.celdas) {
      if (filaDe.has(k) && filaDe.get(k) !== c.fila) buena = false;
      filaDe.set(k, c.fila);
    }
    const n = filaDe.size;
    if (!buena || n < 2) continue;
    const filas = Array.from({ length: n }, (_, i) => filaDe.get(i + 1));
    if (filas.some((f, i) => f === undefined || (i > 0 && f <= filas[i - 1]))) continue;
    const t = { seccion: g.seccion, rotulo: g.rotulo, filas, cols: [], campo: new Map() };
    for (const { c, k } of g.celdas) {
      t.campo.set(`${c.col}|${k}`, c);
      deCampo.set(c.id, { tabla: t, col: c.col, k });
    }
    t.cols = [...new Set(g.celdas.map(({ c }) => c.col))].sort((a, b) => a - b);
    tablas.push(t);
  }
  for (const t of listasLibres(esquema, deCampo)) {
    tablas.push(t);
    for (const [k, c] of t.campo) deCampo.set(c.id, { tabla: t, col: +k.split('|')[0], k: +k.split('|')[1] });
  }
  const r = { tablas, deCampo };
  cache.set(esquema, r);
  return r;
}

/**
 * Cuadros de filas iguales sin número («Procesos | Tipo de factor | Activo | Tecnología», quince filas con el mismo
 * rótulo en cada columna): también es el documento quien pone el orden. Solo si las columnas ocupan las mismas filas
 * seguidas y se distinguen entre sí: dos columnas con el mismo rótulo son cuadros puestos lado a lado, y dos con la
 * misma lista de opciones son listas independientes (acciones excluyentes, independientes y complementarias).
 */
function listasLibres(esquema, yaEn) {
  const columnas = new Map(); // hoja|numeral|col|rótulo → campos
  for (const c of esquema.campos) {
    if (c.virtual || c.grupo || c.tabla || yaEn.has(c.id) || !Number.isInteger(c.fila) || !Number.isInteger(c.col)) continue;
    const k = `${c.hoja}|${c.seccion}|${c.col}|${c.etiqueta}`;
    columnas.set(k, [...(columnas.get(k) ?? []), c]);
  }
  const cuadros = new Map(); // hoja|numeral|filas → columnas
  for (const cs of columnas.values()) {
    cs.sort((a, b) => a.fila - b.fila);
    if (cs.length < 3 || cs.some((c, i) => i && c.fila !== cs[i - 1].fila + 1)) continue;
    const k = `${cs[0].hoja}|${cs[0].seccion}|${cs[0].fila}-${cs.at(-1).fila}`;
    cuadros.set(k, [...(cuadros.get(k) ?? []), cs]);
  }
  const out = [];
  for (const cols of cuadros.values()) {
    if (cols.length < 2) continue;
    const distintos = (xs) => new Set(xs).size === xs.length;
    // Si el rótulo es el mismo en todas las columnas, nombra a qué pertenecen las filas (las acciones de un medio).
    // Varias columnas seguidas con un mismo rótulo son una sola partida en subcolumnas.
    cols.sort((a, b) => a[0].col - b[0].col);
    const sinSeguidas = (xs) => xs.filter((x, i) => x !== xs[i - 1]);
    const rotulos = [cols.map(([c]) => clave(c.columna || c.etiqueta)), cols.map(([c]) => clave(c.etiqueta))].map(sinSeguidas);
    if (rotulos.some((r) => r.length < 2 || !distintos(r))) continue;
    const listas = new Map(cols.filter(([c]) => c.validacion?.tipo === 'lista' && c.validacion.valores.length > 4).map(([c]) => [clave(c.etiqueta).replace(/\s*\d+$/, ''), c.validacion.valores.join('|')])); // «Factor 1», «Factor 2»: una partida
    if (!distintos([...listas.values()])) continue;
    const t = { seccion: cols[0][0].seccion, rotulo: '', libre: true, filas: cols[0].map((c) => c.fila), cols: cols.map(([c]) => c.col).sort((a, b) => a - b), campo: new Map() };
    for (const cs of cols) cs.forEach((c, i) => t.campo.set(`${c.col}|${i + 1}`, c));
    out.push(t);
  }
  return out;
}

/** Columna que nombra las filas: la de texto con más valores distintos (a igual número, la primera), o null. */
function columnaDeNombre(tabla, filas) {
  let mejor = null;
  for (const col of tabla.cols) {
    const valores = filas.map((f) => f.valores.get(col)).filter(conLetras).map(clave);
    const distintos = new Set(valores).size;
    if (valores.length * 2 > filas.length && (!mejor || distintos > mejor.distintos)) mejor = { col, distintos };
  }
  return mejor?.col ?? null;
}

// «Caminos vecinales» y «camino vecinal».
const singular = (v) => clave(v).replace(/([a-zñ]{3,}[lrndz])es\b/g, '$1').replace(/([a-zñ]{3,}[aeiou])s\b/g, '$1');

/** ¿Dos nombres de fila son el mismo elemento? 2 si son iguales, 1 si uno dice lo mismo con más palabras, 0 si no. */
function mismoNombre(a, b) {
  if (!conLetras(a) || !conLetras(b)) return 0;
  if (clave(a) === clave(b)) return 2;
  return parecido([clave(a)], [clave(b)]) > 0 || parecido([singular(a)], [singular(b)]) > 0 ? 1 : 0;
}

/** Cuántas celdas de las columnas comunes dicen lo mismo. */
const coincidencias = (a, b) => [...a.valores].filter(([col, v]) => b.valores.has(col) && iguales(v, b.valores.get(col))).length;

/**
 * Pone en la misma fila el mismo elemento de las tablas numeradas que llenan varios archivos. Manda el orden de lo
 * que ya tiene la ficha; si está vacía, el del archivo con más datos en esa tabla, que además se escribe sin filas
 * saltadas (la IA empezó la lista en la fila 2, o siguió la lista en la 13 al partirse la tabla en dos llamadas).
 * Lo que otro archivo da con un nombre que no está en ese orden queda en su fila si está libre, o pasa al final.
 *
 * @param {object} esquema
 * @param {Map<string, object[]>} porArchivo archivo → datos ({ campo, valor, … })
 * @param {Map<string, Map<string, any>>} actuales hoja → celda → valor de la ficha
 * @returns {Map<string, object[]>} solo los archivos que cambian, con sus datos en la fila que les toca; en `.avisos`,
 *   los elementos que no se propusieron por ser una mención de paso ({ archivo, seccion, nombre, lista })
 */
export function alinearNumeradas(esquema, porArchivo, actuales = new Map()) {
  const { tablas, deCampo } = tablasNumeradas(esquema);
  const destino = new Map(); // dato → campo nuevo (null: se quita)
  const avisos = []; // elementos que un archivo nombra de paso y la lista completa de otro no trae
  const lugares = new Map(); // tabla → archivo → k → { k, valores: Map col → valor, datos }
  for (const [id, datos] of porArchivo)
    for (const d of datos) {
      const l = deCampo.get(d.campo);
      if (!l) continue;
      if (!lugares.has(l.tabla)) lugares.set(l.tabla, new Map());
      const deTabla = lugares.get(l.tabla);
      if (!deTabla.has(id)) deTabla.set(id, new Map());
      const filas = deTabla.get(id);
      if (!filas.has(l.k)) filas.set(l.k, { k: l.k, valores: new Map(), datos: [] });
      const f = filas.get(l.k);
      if (!f.valores.has(l.col)) f.valores.set(l.col, d.valor);
      f.datos.push({ d, col: l.col });
    }
  // Filas (números de fila) de las tablas sin nombre de un archivo: si tienen los mismos huecos que una con nombre,
  // los huecos son del documento (el cronograma del componente 3 va con el componente 3).
  const huecosDe = (id, propia) =>
    new Set([...lugares].filter(([t, m]) => t !== propia && m.has(id) && columnaDeNombre(t, [...m.get(id).values()]) === null).map(([, m]) => [...m.get(id).keys()].sort((a, b) => a - b).join(',')));

  for (const t of tablas) {
    const deTabla = lugares.get(t);
    if (!deTabla) continue;
    const listas = [...deTabla].map(([id, filas]) => ({ id, filas: [...filas.values()].sort((a, b) => a.k - b.k) }));
    for (const l of listas) l.filas = columnaDeNombre(t, l.filas) !== null ? sinElementosRepetidos(t, l.filas) : t.libre ? l.filas : sinLineasRepetidas(l.filas);
    const peso = (l) => l.filas.reduce((s, f) => s + f.valores.size, 0);
    // En una lista sin números manda el archivo que trae el cuadro con más columnas (el suyo), no el que nombra más
    // elementos en otro cuadro (las metas).
    const columnasDe = (l) => (t.libre ? new Set(l.filas.flatMap((f) => [...f.valores.keys()])).size : 0);

    // Si la plantilla dice que manda el archivo con las cifras del cuadro (los costos), también pone el orden: una memoria
    // que describe la obra por partes («los topes», «los estribos») da más filas, pero no son los activos.
    const conCuadro = (l) =>
      +(esquema.conCifras ?? []).some(
        ({ cifras, min = 1, manda }) => manda && l.filas.filter((f) => f.datos.some(({ d }) => !vacia(d.valor) && enRango(d.campo, esquema.porId.get(d.campo), cifras))).length >= min
      );

    // El orden que manda: las filas ya escritas en la ficha o las del archivo con más datos.
    const escritas = t.filas.map((_, i) => {
      const valores = new Map();
      for (const col of t.cols) {
        const c = t.campo.get(`${col}|${i + 1}`);
        const v = c ? actuales.get(c.hoja)?.get(c.celda) : undefined;
        if (!vacia(v) && !(c.ejemplo && iguales(v, c.ejemplo))) valores.set(col, v);
      }
      return { k: i + 1, valores, datos: [] };
    }).filter((f) => f.valores.size);
    let orden = escritas;
    let colNombre = escritas.length ? columnaDeNombre(t, escritas) : null;
    // El archivo que da la lista completa. Con la ficha ya llena manda lo escrito, pero lo que otro archivo nombra de
    // paso se mide igual contra esa lista: si no, al volver a llenar se proponían los elementos que antes se descartaron.
    const lista = [...listas]
      .sort((a, b) => conCuadro(b) - conCuadro(a) || columnasDe(b) - columnasDe(a) || peso(b) - peso(a))
      .find((l) => columnaDeNombre(t, l.filas) !== null);
    const completa = lista && { id: lista.id, filas: lista.filas.length, columnas: columnasDe(lista), peso: peso(lista) };
    let guia = null;
    if (colNombre === null) {
      if (!lista) continue;
      guia = lista;
      colNombre = columnaDeNombre(t, guia.filas);
      orden = guia.filas.map((f) => ({ ...f }));
      const ks = orden.map((f) => f.k);
      const todasConNombre = orden.every((f) => conLetras(f.valores.get(colNombre)));
      if (todasConNombre && ks.some((k, i) => k !== i + 1) && !huecosDe(guia.id, t).has(ks.join(',')))
        orden.forEach((f, i) => (f.k = i + 1));
      guia.filas.forEach((f, i) => mover(t, f, orden[i].k));
    }

    const ocupadas = new Set(orden.map((f) => f.k));
    const alFinal = new Map(); // nombre → fila que ya se le dio a un elemento que el orden no trae
    for (const l of listas) {
      if (l === guia) continue;
      const usadas = new Set();
      const sueltas = [];
      for (const f of l.filas) {
        const nombre = f.valores.get(colNombre);
        if (!conLetras(nombre)) {
          // Sin nombre no se sabe de qué elemento habla: se queda donde está. En una lista sin números que otro archivo
          // da completa, una fila de más sin nombre no es un elemento nuevo.
          if (t.libre && completa && l.id !== completa.id && completa.filas >= 3 && (l.filas.length < completa.filas || columnasDe(l) < completa.columnas) && !ocupadas.has(f.k)) {
            for (const { d } of f.datos) destino.set(d, null);
            const texto = [...f.valores.values()].find(conLetras);
            if (texto) avisos.push({ archivo: l.id, seccion: t.seccion, nombre: String(texto).trim(), lista: completa.id });
          }
          continue;
        }
        const mismas = orden.map((o) => ({ o, m: mismoNombre(nombre, o.valores.get(colNombre)) })).filter((x) => x.m > 0);
        const tope = Math.max(0, ...mismas.map((x) => x.m));
        const libres = mismas.filter((x) => x.m === tope && !usadas.has(x.o));
        if (!mismas.length) {
          // La lista con nombres distintos en esa columna («Equipamiento del pozo P-3» en la tecnología) pero el mismo
          // activo en la misma fila: es la misma fila.
          // No si las demás columnas la contradicen: dos escuelas con el mismo «Cocina» no son la misma.
          const otra = (o) => {
            const comunes = [...f.valores].filter(([col, v]) => col !== colNombre && !vacia(v) && !vacia(o.valores.get(col)));
            const iguala = comunes.filter(([col, v]) => iguales(v, o.valores.get(col))).length;
            return comunes.length - iguala >= 2 && comunes.length - iguala > iguala;
          };
          const ahi = t.libre ? null : orden.find((o) => o.k === f.k && !usadas.has(o) && !otra(o));
          if (ahi && [...f.valores].some(([col, v]) => conLetras(v) && ahi.valores.has(col) && clave(v) === clave(ahi.valores.get(col)))) {
            usadas.add(ahi);
            continue;
          }
          // Un nombre suelto («emisor roto»), sin más datos, no abre una fila en un cuadro que otro archivo da completo.
          // En una lista sin números, si el archivo que manda la da completa (tres filas o más) tampoco la abre uno que
          // nombra menos elementos: se avisa para que la persona lo agregue si corresponde.
          const dePaso = t.libre && completa && l.id !== completa.id && completa.filas >= 3 && (l.filas.length < completa.filas || peso(l) * 2 <= completa.peso);
          if (!dePaso && (f.valores.size > 1 || orden.every((o) => o.valores.size < 3))) sueltas.push(f);
          else {
            for (const { d } of f.datos) destino.set(d, null);
            if (dePaso) avisos.push({ archivo: l.id, seccion: t.seccion, nombre: String(nombre).trim(), lista: completa.id });
          }
          continue;
        }
        if (!libres.length) {
          // El archivo nombra el elemento más veces que el orden: la fila de más repite a otra suya.
          for (const { d } of f.datos) destino.set(d, null);
          continue;
        }
        libres.sort((a, b) => coincidencias(f, b.o) - coincidencias(f, a.o) || (b.o.k === f.k) - (a.o.k === f.k) || a.o.k - b.o.k);
        usadas.add(libres[0].o);
        mover(t, f, libres[0].o.k);
      }
      for (const f of sueltas) {
        const nombre = clave(f.valores.get(colNombre));
        let k = alFinal.get(nombre);
        if (k === undefined) {
          k = ocupadas.has(f.k) ? Math.max(0, ...ocupadas) + 1 : f.k;
          alFinal.set(nombre, k);
          ocupadas.add(k);
        }
        if (k > t.filas.length) for (const { d } of f.datos) destino.set(d, null);
        else mover(t, f, k);
      }
    }
  }
  if (!destino.size) return new Map();
  const cambiados = new Map();
  for (const [id, datos] of porArchivo) {
    if (!datos.some((d) => destino.has(d))) continue;
    cambiados.set(id, datos.flatMap((d) => (!destino.has(d) ? [d] : destino.get(d) === null ? [] : [{ ...d, campo: destino.get(d) }])));
  }
  cambiados.avisos = avisos;
  return cambiados;

  /**
   * El mismo elemento dos veces en la lista de un archivo (la tabla se pidió en dos llamadas y la segunda empezó de
   * nuevo): si nada de una fila contradice a la otra y una no trae columnas que la otra no tenga, son una sola.
   */
  function sinElementosRepetidos(t, filas) {
    const col = columnaDeNombre(t, filas);
    const quedan = [];
    for (const f of filas) {
      const igual = quedan.find((g) => {
        if (mismoNombre(f.valores.get(col), g.valores.get(col)) !== 2) return false;
        const [menos, mas] = f.valores.size <= g.valores.size ? [f, g] : [g, f];
        return menos.valores.size >= 2 && [...menos.valores].every(([c, v]) => mas.valores.has(c) && iguales(v, mas.valores.get(c)));
      });
      if (!igual) {
        quedan.push(f);
        continue;
      }
      for (const x of f.datos)
        if (igual.valores.has(x.col)) destino.set(x.d, null);
        else {
          igual.valores.set(x.col, x.d.valor);
          igual.datos.push(x);
          destino.set(x.d, t.campo.get(`${x.col}|${igual.k}`)?.id ?? null);
        }
    }
    return quedan;
  }

  /**
   * En una tabla sin nombres (un cronograma), la misma línea del documento con el mismo valor en la misma columna de
   * dos filas: la segunda llamada empezó de nuevo por el primer elemento. Se queda la primera. Las fechas no, si todas
   * las filas citan la misma línea («Intangibles 05/04/2027 24/09/2027»): es una sola fecha para todos. Dos filas seguidas
   * de un cuadro con más elementos tampoco: el documento trae dos renglones iguales (dos captaciones, una cada una).
   */
  function sinLineasRepetidas(filas) {
    const conFecha = filas.flatMap((f) => f.datos.filter(({ d }) => FECHA.test(String(d.valor))));
    const unaSola = new Set(conFecha.map(({ d }) => clave(d.cita ?? ''))).size === 1;
    const vistas = new Map(); // clave → la fila donde salió
    const lineasDe = (f) => new Set(f.datos.map(({ d }) => clave(d.cita ?? '')));
    const distintas = new Set(filas.flatMap((f) => [...lineasDe(f)])).size;
    for (const f of filas) {
      f.datos = f.datos.filter(({ d, col }) => {
        if (unaSola && FECHA.test(String(d.valor))) return true;
        const cita = clave(d.cita ?? '');
        if (!/[a-zñ]{4}/.test(cita) || (cita.match(/\d[\d.,]*/g) ?? []).length < 2) return true;
        const k = `${col}|${clave(d.valor)}|${cita}`;
        if (!vistas.has(k)) return !!vistas.set(k, f.k);
        if (vistas.get(k) === f.k - 1 && distintas > 2) return true;
        destino.set(d, null);
        if (f.valores.get(col) === d.valor) f.valores.delete(col);
        return false;
      });
    }
    return filas.filter((f) => f.datos.length);
  }

  function mover(t, f, k) {
    if (k === f.k) return;
    for (const { d, col } of f.datos) destino.set(d, t.campo.get(`${col}|${k}`)?.id ?? null);
  }
}

const palabras = (v) => clave(String(v ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').trim();

/**
 * Un cronograma de filas numeradas sin nombres («Componente 3», periodo 2) sigue el orden de su cuadro con nombres:
 * el de la misma hoja, rótulo y número de filas cuyo numeral solo cambia en el penúltimo tramo (3.6.3.B va con
 * 3.6.1.B). Si la línea citada nombra un elemento de otra fila, el dato pasa a la fila de ese elemento, aunque sea de
 * otro de los cuadros hermanos («Colector secundario» puesto como componente 11 del agua potable va en la fila 1 del
 * alcantarillado). Si esa fila ya tiene datos, sobra: la lista se siguió escribiendo en el cuadro equivocado.
 * Los parámetros y lo que devuelve son los de alinearNumeradas, que va antes.
 */
export function seguirNombres(esquema, porArchivo, actuales = new Map()) {
  const { tablas: todas, deCampo } = tablasNumeradas(esquema);
  const tablas = todas.filter((t) => !t.libre);
  const tramos = (t) => /^(.*\.)\d+\.([a-z]|\d+)$/i.exec(String(t.seccion));
  const hojaDe = (t) => t.campo.values().next().value.hoja;
  // «Agua potable · Activo» y «Alcantarillado · Activo» son cuadros hermanos: el sistema no cuenta. Con número
  // («Centro poblado 2 · Sistema», «UP de agua 1 · Activo») cada uno es de un lugar y no se mezclan.
  const comun = (r) => (/\d/.test(r.split(' · ').slice(0, -1).join()) ? r : r.split(' · ').pop());
  const familia = (t) => `${hojaDe(t)}|${comun(t.rotulo)}|${tramos(t)[1]}`;
  const textos = new Map(); // tabla → k → textos que dicen qué elemento es (el nombre primero)
  const leidas = new Map(); // tabla → sus filas con datos
  for (const t of tablas.filter(tramos)) {
    const filas = t.filas.map((_, i) => {
      const valores = new Map();
      for (const col of t.cols) {
        const c = t.campo.get(`${col}|${i + 1}`);
        const escrito = c ? actuales.get(c.hoja)?.get(c.celda) : undefined;
        if (conLetras(escrito)) valores.set(col, escrito);
      }
      return { k: i + 1, valores };
    });
    for (const datos of porArchivo.values())
      for (const d of datos) {
        const l = deCampo.get(d.campo);
        if (l?.tabla === t && conLetras(d.valor) && !filas[l.k - 1].valores.has(l.col)) filas[l.k - 1].valores.set(l.col, d.valor);
      }
    leidas.set(t, filas.filter((f) => f.valores.size));
  }
  for (const [t, llenas] of leidas) {
    // Con una sola fila («Construcción | Unidad Básica de Saneamiento (UBS)») no se ve qué columna es el nombre: es la
    // misma que en el cuadro hermano que tiene más filas.
    const hermana = llenas.length === 1 ? [...leidas].filter(([o, fs]) => familia(o) === familia(t) && fs.length > 1 && o.cols.join() === t.cols.join()).sort((a, b) => b[1].length - a[1].length)[0] : null;
    const col = hermana ? columnaDeNombre(...hermana) : columnaDeNombre(t, llenas);
    if (col !== null)
      textos.set(t, llenas.filter((f) => conLetras(f.valores.get(col))).map((f) => ({ k: f.k, nombre: palabras(f.valores.get(col)), otros: [...f.valores].filter(([c]) => c !== col).map(([, v]) => palabras(v)) })));
  }
  const conNombreDe = new Map(); // cronograma → su cuadro con nombres
  for (const t of tablas) {
    if (textos.has(t) || !tramos(t)) continue;
    const suyos = [...textos.keys()].filter((s) => familia(s) === familia(t) && tramos(s)[2] === tramos(t)[2] && s.filas.length === t.filas.length);
    // Varios cuadros con los mismos nombres (técnico y de costos): vale el primero.
    if (suyos.length) conNombreDe.set(t, suyos[0]);
  }
  // El cronograma de un sistema copiado también en el de otro que no tiene componentes («Tratamiento de aguas
  // residuales», sin ningún componente en su cuadro de costos): si todo lo que el archivo da ahí es igual, celda por
  // celda, a lo que da en el hermano que sí los tiene, es la copia.
  const sinCuadro = (t) => tablas.filter((s) => s !== t && tramos(s) && familia(s) === familia(t) && tramos(s)[2] === tramos(t)[2] && s.filas.length === t.filas.length);
  const copiados = new Map(); // archivo → datos que sobran
  for (const [id, datos] of porArchivo) {
    const de = new Map();
    for (const d of datos) {
      const l = deCampo.get(d.campo);
      if (l && !l.tabla.libre && !textos.has(l.tabla) && tramos(l.tabla)) de.set(l.tabla, [...(de.get(l.tabla) ?? []), { d, col: l.col, k: l.k }]);
    }
    for (const [t, xs] of de) {
      if (conNombreDe.has(t) || xs.length < 4 || !sinCuadro(t).length) continue;
      const hermano = [...de].find(([o, ys]) => {
        if (o === t || !conNombreDe.has(o) || familia(o) !== familia(t) || o.seccion.replace(/[^.]+$/, '') !== t.seccion.replace(/[^.]+$/, '')) return false;
        const suyo = new Map(ys.map((y) => [`${y.col}|${y.k}`, y.d.valor]));
        return xs.every((x) => suyo.has(`${x.col}|${x.k}`) && iguales(x.d.valor, suyo.get(`${x.col}|${x.k}`)));
      })?.[0];
      if (!hermano) continue;
      const salen = new Set(xs.map((x) => x.d));
      // Lo demás que dio para ese numeral (las fechas de inicio y término) sale si en el hermano dice lo mismo.
      const salto = t.filas[0] - hermano.filas[0];
      const valorEn = new Map(datos.map((d) => [esquema.porId.get(d.campo), d.valor]).filter(([c]) => c?.seccion === hermano.seccion).map(([c, v]) => [`${c.col}|${c.fila}`, v]));
      for (const d of datos) {
        const c = esquema.porId.get(d.campo);
        if (c?.seccion === t.seccion && c.hoja === hojaDe(t) && valorEn.has(`${c.col}|${c.fila - salto}`) && iguales(d.valor, valorEn.get(`${c.col}|${c.fila - salto}`))) salen.add(d);
      }
      copiados.set(id, new Set([...(copiados.get(id) ?? []), ...salen]));
    }
  }
  if (copiados.size) porArchivo = new Map([...porArchivo].map(([id, datos]) => [id, copiados.has(id) ? datos.filter((d) => !copiados.get(id).has(d)) : datos]));
  const cambiados = new Map([...copiados.keys()].map((id) => [id, porArchivo.get(id)]));
  for (const [id, datos] of porArchivo) {
    const va = new Map(); // dato → campo que le toca
    for (const d of datos) {
      const l = deCampo.get(d.campo);
      const suyo = l && conNombreDe.get(l.tabla);
      if (!suyo) continue;
      const linea = palabras(String(d.cita ?? '').split(/[\s|–-]\d|\.\.\.|…/)[0]);
      if ((linea.match(/[a-zñ]/g) ?? []).length < 8) continue;
      // Los cronogramas hermanos: los del mismo numeral salvo la letra final.
      const hermanos = [...conNombreDe].filter(([t]) => familia(t) === familia(l.tabla) && t.seccion.replace(/[^.]+$/, '') === l.tabla.seccion.replace(/[^.]+$/, ''));
      // El nombre más largo con que empieza la línea; si está en el cuadro donde se puso, no sale de él; y entre dos
      // del mismo nombre («Reservorio»), el que coincide en más textos («reforzamiento»).
      const mejores = (lista, puntos) => {
        const tope = Math.max(0, ...lista.map(puntos));
        return lista.filter((x) => puntos(x) === tope);
      };
      let lugares = hermanos.flatMap(([t, s]) => textos.get(s).filter((f) => `${linea} `.startsWith(`${f.nombre} `)).map((f) => ({ t, ...f })));
      lugares = mejores(lugares, (x) => x.nombre.length);
      if (lugares.some((x) => x.t === l.tabla)) lugares = lugares.filter((x) => x.t === l.tabla);
      lugares = mejores(lugares, (x) => x.otros.filter((o) => `${linea.slice(x.nombre.length)} `.includes(` ${o} `)).length);
      // El nombre está dos veces en otro cuadro («Captación subterránea») y ninguna en este: aquí sobra seguro.
      if (lugares.length > 1 && lugares.every((x) => x.t !== l.tabla)) va.set(d, null);
      if (lugares.length !== 1 || (lugares[0].t === l.tabla && lugares[0].k === l.k)) continue; // ya está, o no se sabe cuál
      const [a] = lugares;
      const c = a.t.campo.get(`${l.col}|${a.k}`);
      if (c) va.set(d, c.id);
    }
    if (!va.size) continue;
    const filaDe = (campo) => `${deCampo.get(campo)?.tabla.seccion}|${deCampo.get(campo)?.k}`;
    const llenas = new Set(datos.filter((d) => !va.has(d)).map((d) => filaDe(d.campo)));
    const puestos = new Set();
    cambiados.set(id, datos.flatMap((d) => {
      if (!va.has(d)) return [d];
      const campo = va.get(d);
      if (!campo) return [];
      if (llenas.has(filaDe(campo)) || puestos.has(campo)) return [];
      puestos.add(campo);
      return [{ ...d, campo }];
    }));
  }
  return cambiados;
}
