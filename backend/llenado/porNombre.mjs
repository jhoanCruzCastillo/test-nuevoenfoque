// Cuadros sin columna de nombre: sus filas son las de otro cuadro («Rendimiento · cultivo 3» es el cultivo de la fila 3
// de la cédula; «Meta física 5», la 5.ª acción de la alternativa). Cada documento lista los cultivos o las acciones en
// su propio orden y la IA llena la fila según ese orden. Aquí, con el nombre que trae la línea citada, el dato va a la
// fila de ese nombre. La plantilla dice en `llenado.filasDe` qué cuadros son y dónde están los nombres:
//   [{ "juegos": [{ "nombres": "BAL!A101:A111", "cuadros": ["VNP!C18:C28", "VNP!C30:C40"] }] }]
// Los nombres pueden ser celdas con fórmula (se calculan con lo que se propone). Varios juegos en un mismo elemento son
// cuadros hermanos: una acción de «Intangibles» puesta en la tabla «Infraestructura» pasa a la suya. `cada`: filas que
// ocupa un elemento del cuadro (por defecto 1). `dentroDe` (en un juego): { celdas, filas }, la otra mitad del nombre,
// que el cuadro escribe una vez por bloque («Sismos», y debajo sus activos): la fila es la de los dos juntos. `paso`
// (en un juego): los nombres están cada tantas filas, no seguidos. `secundarias`: palabras del nombre que los documentos suelen omitir (la
// naturaleza de la acción, «Construcción»): solo deciden entre dos nombres por lo demás iguales.
import { cuadrosPorPeriodos } from './agrupar.mjs';
import { alternativasDeLineas } from './alternativas.mjs';
import { simular } from './impacto.mjs';
import { clave, validar } from './valores.mjs';

const VACIAS = new Set(['del', 'los', 'las', 'con', 'para', 'por', 'una', 'que', 'incluye', 'referente']);
const raiz = (p) => (p.length > 4 ? p.replace(/(?<=[lrndzj])es$|s$/, '') : p);
const palabras = (t) => clave(t).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((p) => p.length >= 3 && !VACIAS.has(p) && !/^\d+$/.test(p)).map(raiz);

const columna = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const letras = (n) => (n > 0 ? letras(Math.floor((n - 1) / 26)) + String.fromCharCode(65 + ((n - 1) % 26)) : '');

/** «S11!I524:P532» → { cod, c1, f1, c2, f2 } */
function rango(t) {
  const m = /^(?:([^!]+)!)?([A-Z]+)(\d+):([A-Z]+)(\d+)$/.exec(t);
  return { cod: m[1] ?? '', c1: columna(m[2]), f1: +m[3], c2: columna(m[4]), f2: +m[5] };
}

/**
 * Fila (0, 1…) del elemento que nombra un texto; null si no nombra ninguno o no se sabe cuál. Dos elementos con el
 * mismo nombre (dos siembras de papa) dan varias filas.
 * @param {string} texto
 * @param {(string|null)[]} nombres
 * @param {string[]} [secundarias]
 * @param {boolean} [entero] solo vale el nombre completo
 * @returns {number[]|null}
 */
export function filasNombradas(texto, nombres, secundarias = [], entero = false) {
  const dichas = new Set(palabras(texto));
  if (!dichas.size) return null;
  const menores = new Set(secundarias.flatMap(palabras));
  const cs = nombres
    .map((n, k) => {
      const todas = [...new Set(palabras(n))];
      return { k, ps: todas.filter((p) => !menores.has(p)), mas: todas.filter((p) => menores.has(p)) };
    })
    .filter((c) => c.ps.length)
    .map((c) => ({ ...c, si: c.ps.filter((p) => dichas.has(p)).length }))
    .filter((c) => c.si && c.si / c.ps.length >= (entero ? 1 : 0.6));
  if (!cs.length) return null;
  // Gana el que dice más; a igual número, el que se nombra más completo («Canal de conducción» frente a «Canal de
  // conducción - Obras de arte»).
  cs.sort((a, b) => b.si - a.si || b.si / b.ps.length - a.si / a.ps.length);
  const [mejor] = cs;
  const igual = (c) => c.ps.length === mejor.ps.length && c.ps.every((p) => mejor.ps.includes(p));
  const suyas = new Set(mejor.ps);
  // Otro nombrado entero con palabras propias: la cita habla de varios.
  if (cs.some((c) => !igual(c) && ((c.si === c.ps.length && c.ps.some((p) => !suyas.has(p))) || (c.si === mejor.si && c.si / c.ps.length === mejor.si / mejor.ps.length)))) return null;
  const iguales = cs.filter(igual);
  const dicha = iguales.filter((c) => c.mas.length && c.mas.every((p) => dichas.has(p)));
  return (dicha.length ? dicha : iguales).map((c) => c.k).sort((a, b) => a - b);
}

/** Código de hoja («S11») → nombre de la hoja. */
const hojasDe = (esquema) => new Map([...esquema.porId.values()].filter((c) => !c.virtual).map((c) => [String(c.id).includes('!') ? String(c.id).split('!')[0] : '', c.hoja]));

/** Lector de los textos de una columna («S5!X104:X121») como quedarían en la ficha con lo que se propone. */
function lectorDeNombres(esquema, porArchivo, actuales, hojaDe) {
  // Lo que quedaría en la ficha: lo escrito y, donde no hay nada, lo que más archivos dicen; si empatan, lo que dice el
  // que llena más de ese cuadro (la planilla de peligros, y no la memoria que nombra uno de paso).
  const votos = new Map();
  for (const datos of porArchivo.values()) {
    const enCuadro = new Map();
    for (const d of datos) {
      const c = esquema.porId.get(d.campo);
      if (c) enCuadro.set(`${c.hoja}|${c.seccion}`, (enCuadro.get(`${c.hoja}|${c.seccion}`) ?? 0) + 1);
    }
    for (const d of datos) {
      const c = esquema.porId.get(d.campo);
      if (!c || c.virtual) continue;
      const k = `${c.hoja}!${c.celda}`;
      const escrito = actuales.get(c.hoja)?.get(c.celda);
      if (escrito !== undefined && escrito !== null && String(escrito).trim() !== '') continue;
      if (!votos.has(k)) votos.set(k, new Map());
      const m = votos.get(k);
      m.set(d.valor, (m.get(d.valor) ?? 0) + 1 + enCuadro.get(`${c.hoja}|${c.seccion}`) / 1e6);
    }
  }
  const cambios = new Map([...votos].map(([k, m]) => [k, [...m].sort((a, b) => b[1] - a[1])[0][0]]));
  const ctx = { guardado: (h, c) => actuales.get(h)?.get(c), formula: (h, c) => actuales.get(h)?.formula?.(c) };
  return (t) => {
    const r = rango(t);
    const celdas = Array.from({ length: r.f2 - r.f1 + 1 }, (_, i) => ({ hoja: hojaDe.get(r.cod), celda: `${letras(r.c1)}${r.f1 + i}` }));
    return simular(ctx, [cambios], celdas).resultados[0].map((v) => (typeof v === 'string' && v !== '?' && v.trim() ? v : null));
  };
}

/**
 * Obras repetidas en un cuadro que no es el suyo. El presupuesto tiene un cuadro aparte para las medidas de reducción
 * del riesgo y la IA vuelve a poner ahí el muro que ya es una acción de la alternativa: su costo se contaría dos veces.
 * La plantilla dice en `llenado.sinRepetir` qué cuadros son, dónde están los nombres de las acciones y qué palabra de
 * la cita dice que sí es de ese cuadro:
 *   [{ "cuadros": ["S11!B31:M36"], "nombres": ["S5!X104:X121"], "salvo": "riesgo|mitigaci" }]
 * @returns {Map<string, object[]>} solo los archivos que cambian
 */
export function accionesSinRepetir(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  if (!esquema.sinRepetir?.length) return cambian;
  const hojaDe = hojasDe(esquema);
  const celdasDe = lectorDeNombres(esquema, porArchivo, actuales, hojaDe);
  for (const { cuadros, nombres, salvo, secundarias = [] } of esquema.sinRepetir) {
    const rs = cuadros.map(rango);
    const todos = [...new Set(nombres.flatMap(celdasDe).filter(Boolean))];
    if (!todos.length) continue;
    const suya = salvo ? new RegExp(salvo) : null;
    for (const [id, original] of porArchivo) {
      const datos = cambian.get(id) ?? original;
      const quedan = datos.filter((d) => {
        const c = esquema.porId.get(d.campo);
        if (!c || c.virtual || !rs.some((r) => c.hoja === hojaDe.get(r.cod) && c.col >= r.c1 && c.col <= r.c2 && c.fila >= r.f1 && c.fila <= r.f2)) return true;
        return suya?.test(clave(d.cita ?? '')) || !filasNombradas(d.cita ?? '', todos, secundarias)?.length;
      });
      if (quedan.length < datos.length) cambian.set(id, quedan);
    }
  }
  return cambian;
}

/**
 * @param {import('./esquema.mjs').Esquema} esquema
 * @param {Map<string, object[]>} porArchivo archivo → datos ({ campo, valor, cita })
 * @param {Map<string, Map<string, any>>} actuales hoja → celda → valor de la ficha (con `.formula`)
 * @returns {Map<string, object[]>} solo los archivos que cambian
 */
export function filasPorNombre(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  if (!esquema.filasDe?.length) return cambian;
  const hojaDe = hojasDe(esquema);
  const celdasDe = lectorDeNombres(esquema, porArchivo, actuales, hojaDe);
  const nombresDe = ({ nombres, dentroDe, paso = 1 }) => {
    const suyos = celdasDe(nombres).filter((_, k) => k % paso === 0);
    if (!dentroDe) return suyos;
    const bloques = celdasDe(dentroDe.celdas);
    return suyos.map((n, k) => (n && bloques[k - (k % dentroDe.filas)] ? `${bloques[k - (k % dentroDe.filas)]} · ${n}` : null));
  };

  for (const { juegos, cada = 1, secundarias = [] } of esquema.filasDe) {
    const listas = juegos.map((j) => nombresDe(j));
    const entero = juegos.some((j) => j.dentroDe);
    const todos = listas.flat();
    if (todos.filter(Boolean).length < 2) continue;
    const base = listas.map((_, n) => listas.slice(0, n).reduce((s, l) => s + l.length, 0)); // fila de cada juego en `todos`
    for (let q = 0; q < juegos[0].cuadros.length; q++) {
      const rs = juegos.map((j) => rango(j.cuadros[q]));
      const puesto = (c) => {
        const n = rs.findIndex((r) => c.hoja === hojaDe.get(r.cod) && c.col >= r.c1 && c.col <= r.c2 && c.fila >= r.f1 && c.fila <= r.f2);
        return n < 0 ? null : { k: base[n] + Math.floor((c.fila - rs[n].f1) / cada), dentro: (c.fila - rs[n].f1) % cada, col: c.col - rs[n].c1 };
      };
      const campoEn = (k, dentro, col) => {
        const n = base.findLastIndex((b) => k >= b);
        return esquema.porId.get(`${rs[n].cod ? `${rs[n].cod}!` : ''}${letras(rs[n].c1 + col)}${rs[n].f1 + (k - base[n]) * cada + dentro}`) ?? null;
      };
      for (const [id, original] of porArchivo) {
        const datos = cambian.get(id) ?? original;
        const filas = new Map(); // fila → { k, datos, van: filas que nombran sus citas }
        for (const d of datos) {
          const c = esquema.porId.get(d.campo);
          const p = c && !c.virtual ? puesto(c) : null;
          if (!p) continue;
          if (!filas.has(p.k)) filas.set(p.k, { k: p.k, datos: [], van: new Set() });
          const f = filas.get(p.k);
          f.datos.push({ d, p });
          const van = filasNombradas(d.cita, todos, secundarias, entero);
          if (van) f.van.add(van.join());
        }
        const sabidas = [...filas.values()].filter((f) => f.van.size === 1).sort((a, b) => a.k - b.k);
        const destino = new Map(); // fila → fila que le toca
        const parte = new Set(); // filas cuyo lugar ya tiene otra parte de lo mismo
        for (const v of new Set(sabidas.map((f) => [...f.van][0]))) {
          const candidatas = v.split(',').map(Number);
          const suyas = sabidas.filter((f) => [...f.van][0] === v);
          const fuera = suyas.filter((f) => !candidatas.includes(f.k));
          const libres = candidatas.filter((k) => !suyas.some((f) => f.k === k));
          // Sin fila libre: ya estaba dicho. Si la suya es una sola, puede tener allí solo una parte (los factores de
          // corrección) y aquí el resto (los porcentajes): pasa lo que allí falta.
          fuera.forEach((f, i) => {
            const k = libres[i] ?? (candidatas.length === 1 ? candidatas[0] : null);
            if (k !== null && !libres.includes(k)) parte.add(f.k);
            destino.set(f.k, k);
          });
        }
        // Una fila que en la ficha no tiene nombre no existe: lo que hay en ella y nombra a otros está de más.
        for (const f of filas.values()) if (!destino.has(f.k) && !todos[f.k] && f.van.size > 1) destino.set(f.k, null);
        if (!destino.size) continue;
        const va = new Map();
        for (const [k, k2] of destino) {
          // La fila que le toca la ocupa otra que no se sabe de quién es: no se toca nada.
          if (k2 !== null && filas.has(k2) && !destino.has(k2) && !parte.has(k)) continue;
          const llenas = new Set(parte.has(k) ? filas.get(k2).datos.map(({ d }) => d.campo) : []);
          for (const { d, p } of filas.get(k).datos) {
            const id2 = k2 === null ? null : (campoEn(k2, p.dentro, p.col)?.id ?? null);
            va.set(d, llenas.has(id2) ? null : id2);
          }
        }
        if (va.size) cambian.set(id, datos.flatMap((d) => (!va.has(d) ? [d] : va.get(d) ? [{ ...d, campo: va.get(d) }] : [])));
      }
    }
  }
  return cambian;
}

/**
 * Filas de un cronograma que la IA se saltó («Dique de protección | | 30 % | 50 % | 20 %»): se leen del cuadro del
 * documento por el nombre de la acción. Solo se completa una fila que ningún archivo da y que está vacía en la ficha, y
 * solo si las demás del mismo cuadro que sí se dieron dicen lo mismo que él. La plantilla dice en `llenado.cronogramasDe`:
 *   [{ "alternativa": 1, "nombres": ["S11!V21:V29", "S11!V36:V48"], "montos": ["S11!I524:P532", "S11!I541:P553"],
 *      "avance": ["S11!J818:Q826", "S11!J835:Q847"] }]   (cada rango de nombres, con su rango de montos y el de avance)
 * El cuadro de avance es el de porcentajes que suman 100 %. Su alternativa la dicen las filas que no están en la otra.
 * @param {Map<string, string|null>} textos archivo → texto
 */
export function completarCronogramas(esquema, porArchivo, textos, actuales = new Map()) {
  const cambian = new Map();
  if (!esquema.cronogramasDe?.length) return cambian;
  const hojaDe = hojasDe(esquema);
  const celdasDe = lectorDeNombres(esquema, porArchivo, actuales, hojaDe);
  const lados = esquema.cronogramasDe.map((x) => ({ ...x, filas: x.nombres.flatMap((t, n) => celdasDe(t).map((nombre, i) => ({ nombre, n, i }))) }));
  const hay = lados.filter((x) => x.filas.some((f) => f.nombre));
  const dados = new Set([...porArchivo.values()].flat().map((d) => d.campo));
  const escrita = (id) => {
    const c = esquema.porId.get(id);
    const v = c && actuales.get(c.hoja)?.get(c.celda);
    return v !== undefined && v !== null && String(v).trim() !== '';
  };
  for (const [id, datos] of porArchivo) {
    const texto = textos.get(id);
    if (!texto) continue;
    const mas = [];
    // Dos cuadros seguidos con el mismo encabezado llegan juntos: si hay filas de las dos alternativas, cada una con las suyas.
    const esHoja = /^## (?:Sheet|Hoja) \d+/m.test(texto);
    const partes = cuadrosPorPeriodos(texto).flatMap((cuadro) => {
      const todas = esHoja ? [...cuadro.filas, ...cuadro.cortas] : cuadro.filas;
      const de = todas.map((f) => alternativasDeLineas(texto, f.linea)).map((ls) => (ls.length === 1 && typeof ls[0].alt === 'number' ? ls[0].alt : null));
      const alts = [...new Set(de.filter(Boolean))];
      if (!alts.length) return hay.length === 1 ? [{ cuadro, lado: hay[0], suyas: todas }] : [];
      return alts.map((a) => ({ cuadro, lado: hay.find((x) => x.alternativa === a), suyas: alts.length === 1 ? todas : todas.filter((_, i) => de[i] === a) }));
    });
    for (const { cuadro, lado, suyas } of partes) {
      if (!lado) continue;
      const suma = (f) => f.montos.reduce((a, x) => a + (x ?? 0), 0);
      const llenas = suyas.filter((f) => suma(f) > 0);
      const cien = llenas.length > 0 && [1, 100].find((t) => llenas.every((f) => Math.abs(suma(f) - t) < t * 1e-3));
      const rangos = (cien ? lado.avance : lado.montos).map(rango);
      if (cuadro.ultimo > rangos[0].c2 - rangos[0].c1 + 1) continue;
      const nombres = lado.filas.map((f) => f.nombre);
      const filas = new Map(); // fila de la ficha → sus campos y valores, o null si dos líneas la nombran
      for (const f of llenas) {
        const k = filasNombradas(f.linea, nombres, lado.secundarias ?? []);
        if (k?.length !== 1) continue;
        const { n, i } = lado.filas[k[0]];
        const r = rangos[n];
        const campos = Array.from({ length: r.c2 - r.c1 + 1 }, (_, j) => `${r.cod}!${letras(r.c1 + j)}${r.f1 + i}`);
        const valores = campos.map((_, j) => (f.montos[j] ? Math.round((f.montos[j] / (cien || 1)) * 1e6) / 1e6 : null));
        filas.set(k[0], filas.has(k[0]) ? null : { linea: f.linea, campos, valores });
      }
      const buenas = [...filas.values()].filter(Boolean);
      const suyos = new Map(datos.map((d) => [d.campo, d.valor]));
      const dichas = buenas.filter((f) => f.campos.some((c) => suyos.has(c)));
      if (!dichas.length || dichas.some((f) => f.campos.some((c, j) => suyos.has(c) && Math.abs(Number(suyos.get(c)) - (f.valores[j] ?? 0)) > 0.01))) continue;
      for (const f of buenas) {
        if (f.campos.some((c) => dados.has(c) || escrita(c))) continue;
        f.campos.forEach((campo, j) => {
          if (f.valores[j] === null || !validar(esquema.porId.get(campo) ?? {}, f.valores[j]).ok) return;
          dados.add(campo);
          mas.push({ campo, valor: f.valores[j], pagina: null, cita: f.linea.trim().slice(0, 300), nota: `Periodo ${j + 1} de esa línea del cuadro.` });
        });
      }
    }
    if (mas.length) cambian.set(id, [...datos, ...mas]);
  }
  return cambian;
}
