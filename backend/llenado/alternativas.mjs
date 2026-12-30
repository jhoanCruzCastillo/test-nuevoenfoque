// Alternativas de solución: a qué alternativa pertenece un campo, de qué alternativa habla una línea del
// documento y si los documentos dicen que hay una sola. Sirve para cualquier ficha: se lee de los títulos de
// los numerales y de los rótulos («… · alternativa 2», «METAS FISICAS (Alternativa 2)»), no de celdas fijas.

import { aNumero, clave } from './valores.mjs';

// «alternativa 2», «alternativa N° 2», «alt. 2», «segunda alternativa» (no «alternativas», ni «Básica
// Alternativa 275»: el número es de una sola cifra).
const ALT = /\balternativa\s*(?:n[°º.]?\s*)?(\d)(?!\d)|\balt\.?\s*(\d)(?!\d)|\b(segunda|tercera)\s+alternativa\b/;
const COMUN = /\b(ambas|las\s+dos|dos|todas\s+las)\s+alternativas\b|\biguales?\s+para\s+(?:las\s+)?(?:dos|ambas|todas)\b/;
const numero = (m) => (m ? Number(m[1] ?? m[2] ?? (m[3] === 'segunda' ? 2 : 3)) : null);

// «(solo si no hay alternativa 2)», «sin alternativa 2», «no se plantea una segunda alternativa»: el texto nombra la
// alternativa para decir que NO la hay. No es un campo ni una línea de esa alternativa (el sustento de por qué hay
// una sola alternativa se perdía justo cuando los archivos decían que había una sola).
const NO_HAY_ALT =
  /\b(?:no\s+(?:hay|existe|se\s+(?:plantea|propone|considera|formula|tiene)|tiene|cuenta\s+con)|sin|en\s+ausencia\s+de|a\s+falta\s+de)\s+(?:una\s+|la\s+|otra\s+)?(?:alternativa\s*(?:n[°º.]?\s*)?\d(?!\d)|alt\.?\s*\d(?!\d)|(?:segunda|tercera)\s+alternativa)/g;
/** El texto (ya pasado por `clave`) sin las alternativas que nombra solo para decir que no las hay. */
export const sinAlternativaNegada = (k) => String(k ?? '').replace(NO_HAY_ALT, ' ');

/** Primera alternativa que nombra un texto (2 en «Metas de la alternativa 2 (el resto igual a la alternativa 1)»). */
export const alternativaDeTexto = (t) => numero(ALT.exec(sinAlternativaNegada(clave(t ?? ''))));

const gemelos = new WeakMap(); // esquema → títulos de numeral que tienen un gemelo «(Alternativa N)»
function titulosConGemelo(esquema) {
  if (!gemelos.has(esquema)) {
    const set = new Set();
    for (const t of esquema.titulos?.values?.() ?? []) {
      const m = /^(.*?)\s*\(\s*alternativa\s*\d\s*\)?\s*$/.exec(clave(t ?? ''));
      if (m && m[1]) set.add(m[1].trim());
    }
    gemelos.set(esquema, set);
  }
  return gemelos.get(esquema);
}

/**
 * Alternativa de un campo: la que nombran su columna, su fila, su rótulo o el título de su numeral
 * («Tasa social de descuento · alternativa 2» → 2); 1 si su numeral tiene un gemelo de otra alternativa
 * («METAS FISICAS» frente a «METAS FISICAS (Alternativa 2)»); null si es común a todas.
 */
export function alternativaDe(esquema, campo) {
  if (!campo) return null;
  for (const t of [campo.columna, campo.fila_texto, campo.etiqueta, esquema.titulos?.get(campo.seccion)]) {
    const n = alternativaDeTexto(t);
    if (n) return n;
  }
  const titulo = clave(esquema.titulos?.get(campo.seccion) ?? '');
  return titulo && titulosConGemelo(esquema).has(titulo) ? 1 : null;
}

// «Iguales para las dos alternativas», «es igual a la alternativa 1», «los mismos que en la alternativa 1».
const IGUAL_A_LA_1 = /\b(?:igual(?:es)?|mism[oa]s?)\s+(?:a|que|de)\s+(?:en\s+)?(?:(?:la|las|los|el|lo)\s+)?(?:de\s+)?(?:la\s+)?alternativa\s*(?:n[°º.]?\s*)?1(?!\d)/;

/** ¿El texto dice que algo es igual en las dos alternativas, o igual al de la alternativa 1? */
export const dicenIgualParaLasDos = (t) => {
  const k = clave(t ?? '');
  return COMUN.test(k) || IGUAL_A_LA_1.test(k);
};

const gemelosDeCampo = new WeakMap(); // esquema → «fila|columna» → campos con esa fila y columna
/**
 * Gemelo de la alternativa 1 de un campo de la alternativa 2: el único campo de otro numeral con la misma fila y
 * columna en el formato que no es de la alternativa 2 (ALT2!N27 «Fase de Ejecución · Deterioro del suelo ·
 * Marcar» → N486). null si no hay uno solo.
 */
export function gemeloDeAlternativa(esquema, campo) {
  if (!campo?.fila_texto) return null;
  if (!gemelosDeCampo.has(esquema)) {
    const m = new Map();
    for (const c of esquema.campos ?? []) {
      if (!c.fila_texto) continue;
      const k = `${clave(c.fila_texto)}|${clave(c.columna ?? '')}`;
      if (!m.has(k)) m.set(k, []);
      m.get(k).push(c);
    }
    gemelosDeCampo.set(esquema, m);
  }
  const otros = (gemelosDeCampo.get(esquema).get(`${clave(campo.fila_texto)}|${clave(campo.columna ?? '')}`) ?? [])
    .filter((c) => c.id !== campo.id && c.seccion !== campo.seccion && alternativaDe(esquema, c) !== 2);
  return otros.length === 1 ? otros[0] : null;
}

const UNA_SOLA =
  /\b(alternativa\s+unica|unica\s+alternativa|no\s+hay\s+(?:una\s+)?(?:segunda\s+alternativa|alternativa\s*2|otra\s+alternativa)|no\s+se\s+plantea(?:n)?\s+(?:una\s+)?(?:segunda|otra|otras)\s+alternativas?|solo\s+(?:se\s+plantea\s+)?una\s+alternativa|sin\s+alternativa\s*2)\b/;

// Las fichas traen la instrucción de su formato («De evidenciarse solo una alternativa…, el formulador deberá sustentar»,
// «en caso que sólo se proponga una única alternativa…, será necesario»): no dice cuántas tiene este proyecto.
const INSTRUCCION = /\b(?:de\s+(?:evidenciarse|existir|haber|proponerse|plantearse)|en\s+(?:el\s+)?caso\s+(?:de\s+)?que|cuando\s+(?:solo\s+)?(?:exista|haya|se\s+(?:proponga|plantee))|si\s+(?:solo\s+)?(?:existe|hay|se\s+(?:propone|plantea))|(?:formulador|uf|unidad\s+formuladora)\s+debera)\b/;

/**
 * ¿Algún documento dice que el proyecto tiene una sola alternativa («Alternativa única», «No hay
 * alternativa 2», «No se plantea una segunda alternativa»)? Devuelve { nombre, cita } del primero, o null.
 * @param {{ nombre: string, texto: string | null }[]} textos
 */
export function dicenUnaSola(textos) {
  for (const { nombre, texto } of textos) {
    if (!texto) continue;
    for (const linea of String(texto).split(/\r?\n/)) {
      const t = clave(linea);
      // «Alternativa única (especificar) | Alternativa 2 | Alternativa 3» es el encabezado del cuadro.
      if (UNA_SOLA.test(t) && !INSTRUCCION.test(t) && !nombraOtra(t)) return { nombre, cita: linea.replace(/\s+/g, ' ').trim().slice(0, 120) };
    }
  }
  return null;
}

const plano = (s) => clave(String(s ?? '').replace(/[|;\t]/g, ' ')).replace(/\s+/g, ' ').trim();
const TITULO = /^\s*(?:\d+(?:\.\d+)*[.)]?|[ivxlc]+[.)])\s+\S/i;

/** ¿Nombra la alternativa 2 o 3, sin negarla? */
const nombraOtra = (t) => [...sinAlternativaNegada(t).matchAll(new RegExp(ALT.source, 'g'))].some((m) => numero(m) > 1);

/** ¿El texto nombra dos alternativas distintas («Actividad | Alternativa 1 | Alternativa 2»)? */
const nombraDos = (t) => {
  const nums = [...sinAlternativaNegada(clave(t ?? '')).matchAll(new RegExp(ALT.source, 'g'))].map(numero);
  return new Set(nums).size > 1;
};

/**
 * Alternativa de la que habla la línea del documento que contiene la cita: la primera que nombra esa línea o,
 * si no nombra ninguna, el título más cercano encima («8. Alternativa 2»). 'comun' si ese título dice que es
 * de todas («7. Impactos ambientales (iguales para las dos alternativas)»); null si no se sabe.
 */
export function alternativaDeLinea(texto, cita) {
  const todas = alternativasDeLineas(texto, cita).map((x) => x.alt);
  if (!todas.length) return null;
  if (todas.includes('comun')) return 'comun';
  // La misma línea está en las dos alternativas («Plan de mantenimiento … 46 000» en los costos de la 1 y en los
  // de la 2): es de las dos.
  const nums = [...new Set(todas.filter((x) => typeof x === 'number'))];
  if (nums.length > 1) return null;
  return todas[0] ?? nums[0] ?? null;
}

/** Cada línea del documento que contiene la cita, con su alternativa: [{ linea, alt }] (alt: 1, 2…, 'comun' o null). */
export function alternativasDeLineas(texto, cita) {
  const c = plano(cita).replace(/…$/, '').trim();
  if (!texto || c.length < 10) return [];
  const lineas = String(texto).split(/\r?\n/);
  const celdas = (l) => /[\t|]/.test(l ?? '');
  const de = (i) => {
    const propia = alternativaDeTexto(lineas[i]);
    if (propia) return propia;
    if (COMUN.test(clave(lineas[i]))) return 'comun';
    for (let j = i - 1; j >= Math.max(0, i - 40); j--) {
      const l = lineas[j].trim();
      // Otra hoja del libro: lo que dicen las de antes no vale para esta.
      if (/^##\s/.test(l)) return COMUN.test(clave(l)) ? 'comun' : alternativaDeTexto(l);
      // Título numerado («8. Alternativa 2») o un subtítulo sin número que nombra una alternativa («Metas físicas de
      // la alternativa 2»): corto, sin celdas y sin punto final (no es una oración del texto).
      const subtitulo = l.length <= 80 && !/[\t|]/.test(l) && !/[.;:,]$/.test(l) && (alternativaDeTexto(l) || COMUN.test(clave(l)));
      // Una fila de cuadro («4<tab>Adquisición<tab>…») no es un título aunque empiece por un número.
      // Un título numerado puede ser largo («4. Costos de inversión … – Alternativa 1: módulos con riego …»).
      if (!l || l.length > 200 || l.includes('\t') || !(TITULO.test(l) || subtitulo)) continue;
      // El rótulo de un cuadro («Actividades de la alternativa 2») no es el título de una oración que viene después de él.
      if (!TITULO.test(l) && !celdas(lineas[i]) && celdas(lineas.slice(j + 1, i).find((x) => x.trim()))) continue;
      if (COMUN.test(clave(l))) return 'comun';
      return alternativaDeTexto(l);
    }
    return null;
  };
  return lineas.flatMap((l, i) => (plano(l).includes(c) ? [{ linea: l, alt: de(i) }] : []));
}

/**
 * Filas idénticas en los cuadros de las dos alternativas («Plan de contingencia | | 100 %» en el cronograma de la 1 y en
 * el de la 2): la IA a veces da la fila una sola vez y la otra alternativa queda sin ella. Se copia a su par vacío. La
 * plantilla dice en `llenado.gemelas` qué cuadros son: [{ "de": "S11!J818:Q862", "a": "S11!J872:Q916" }] (el de la
 * alternativa 1 y el de la 2, del mismo tamaño). El valor tiene que estar en una fila que el documento trae igual, celda
 * por celda, bajo las dos.
 * @param {Map<string, object[]>} porArchivo archivo → datos
 * @param {Map<string, string|null>} textos archivo → texto
 * @returns {Map<string, object[]>} solo los archivos que cambian
 */
export function filasEnLasDos(esquema, porArchivo, textos) {
  const cambian = new Map();
  if (!esquema.gemelas?.length) return cambian;
  const columna = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
  const letras = (n) => (n > 0 ? letras(Math.floor((n - 1) / 26)) + String.fromCharCode(65 + ((n - 1) % 26)) : '');
  const rango = (t) => {
    const m = /^(?:([^!]+!))?([A-Z]+)(\d+):([A-Z]+)(\d+)$/.exec(t);
    return { cod: m[1] ?? '', c1: columna(m[2]), f1: +m[3], c2: columna(m[4]), f2: +m[5] };
  };
  const pares = new Map(); // campo → su par en la otra alternativa
  const columnaDe = new Map(); // campo → cuadro, alternativa y columna
  for (const [n, { de, a }] of esquema.gemelas.entries()) {
    const [x, y] = [rango(de), rango(a)];
    for (let f = x.f1; f <= x.f2; f++)
      for (let c = x.c1; c <= x.c2; c++) {
        const [p, q] = [`${x.cod}${letras(c)}${f}`, `${y.cod}${letras(c - x.c1 + y.c1)}${f - x.f1 + y.f1}`];
        if (esquema.porId.has(p) && esquema.porId.has(q)) {
          pares.set(p, q).set(q, p);
          columnaDe.set(p, `${n}|1|${c - x.c1}`).set(q, `${n}|2|${c - x.c1}`);
        }
      }
  }
  const estaEn = (linea, valor) => {
    if (typeof valor === 'number') {
      const ns = (linea.match(/\d[\d.,\s]*\d|\d/g) ?? []).flatMap((t) => [aNumero(t.trim()), ...t.split(/\s+/).map(aNumero)]);
      return ns.some((n) => n !== null && (Math.abs(n - valor) < 1e-6 || Math.abs(n - valor * 100) < 1e-6));
    }
    return String(valor ?? '').trim().length >= 3 && plano(linea).includes(plano(valor));
  };
  for (const [id, datos] of porArchivo) {
    const texto = textos.get(id);
    if (!texto) continue;
    const llenos = new Set(datos.map((d) => d.campo));
    const mas = [];
    const lineas = new Map(datos.filter((d) => pares.has(d.campo) && d.cita).map((d) => [d, alternativasDeLineas(texto, d.cita).filter((x) => /[\t|]/.test(x.linea))]));
    // La misma línea ya está en esa columna de la otra alternativa, en otra fila: ahí la acción tiene otro número.
    const puestas = new Set([...lineas].flatMap(([d, ls]) => ls.map((x) => `${columnaDe.get(d.campo)}|${plano(x.linea)}`)));
    for (const [d, ls] of lineas) {
      const par = pares.get(d.campo);
      if (llenos.has(par)) continue;
      const suyas = ls.filter((x) => estaEn(x.linea, d.valor));
      if (suyas.some((x) => puestas.has(`${columnaDe.get(par)}|${plano(x.linea)}`))) continue;
      const de = (n) => new Set(suyas.filter((x) => x.alt === n).map((x) => plano(x.linea)));
      const [una, dos] = [de(1), de(2)];
      if (![...una].some((l) => dos.has(l))) continue;
      llenos.add(par);
      mas.push({ ...d, campo: par, nota: 'La misma fila está en el cuadro de cada alternativa.' });
    }
    if (mas.length) cambian.set(id, [...datos, ...mas]);
  }
  return cambian;
}

/**
 * ¿La línea citada da el mismo dato para las dos alternativas? Porque las nombra («… 11 años en la alternativa 1 y de
 * 11 años en la alternativa 2») o porque su cuadro tiene una columna por alternativa («Actividad | Alternativa 1 |
 * Alternativa 2»), o porque lo dice la frase que sigue a su cuadro («Los impactos de la alternativa 2 son los
 * mismos que los de la alternativa 1»). Tienen que decirlo todas las líneas del documento que contienen la cita.
 */
function daLasDos(texto, cita) {
  const c = plano(cita).replace(/…$/, '').trim();
  if (c.length < 10) return false;
  const lineas = String(texto).split(/\r?\n/);
  const celdas = (l) => /[\t|]/.test(l);
  const de = (i) => {
    if (nombraDos(lineas[i])) return !dicenIgualParaLasDos(lineas[i]);
    for (let j = i - 1; j >= Math.max(0, i - 40) && celdas(lineas[i]) && celdas(lineas[j]); j--) if (nombraDos(lineas[j])) return true;
    if (!celdas(lineas[i])) return false;
    let j = i + 1;
    while (j < lineas.length && (celdas(lineas[j]) || !lineas[j].trim())) j++;
    const tras = `${lineas[j] ?? ''} ${lineas[j + 1] ?? ''}`.split(/\.(?:\s|$)/)[0];
    return j - i <= 40 && nombraDos(tras) && /\b(?:l[oa]s mism[oa]s|iguales|identic[oa]s)\b/.test(clave(tras)) && !/\b(?:excepto|salvo|menos|resto|demas)\b/.test(clave(tras));
  };
  const suyas = lineas.flatMap((l, i) => (plano(l).includes(c) ? [i] : []));
  return suyas.length > 0 && suyas.every(de);
}

/**
 * Una misma línea del documento (misma cita y mismo valor) llenó un campo de la alternativa 1 y su par de la
 * alternativa 2: la IA no supo de cuál es. Se queda el de la alternativa que nombra la línea o su título
 * («Metas de infraestructura de la alternativa 2 (…): … Plan de contingencia: 420 m2» → solo la alternativa 2);
 * si la línea es de todas, si el documento la trae en las dos (una vez bajo cada alternativa) o si no se sabe,
 * se quedan los dos. Devuelve los índices de `datos` que no se proponen.
 */
export function mismaLineaEnDosAlternativas(esquema, datos, texto) {
  const fuera = new Set();
  const avisos = [];
  if (!texto) return { fuera, avisos };
  const grupos = new Map();
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    const alt = c && alternativaDe(esquema, c);
    if (!alt || !d.cita) return;
    const k = `${plano(d.cita)}|${clave(String(d.valor ?? ''))}`;
    if (!grupos.has(k)) grupos.set(k, []);
    grupos.get(k).push({ i, alt, c });
  });
  // La IA lo puso en la alternativa 1 pero ella misma anota «trimestre 4 de la alternativa 2», y la línea es de la 2.
  // Solo una fila de cuadro (montos y metas): un texto de la 1 sí puede valer para la 2 («mismos impactos que la 1»).
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    const alt = c && alternativaDe(esquema, c);
    if (alt !== 1 || typeof d.valor !== 'number' || !d.cita || !d.nota || nombraDos(d.nota)) return;
    const dicha = /\b(?:igual|iguales|mism[oa]s?|tambien|comun|ambas)\b/.test(clave(d.nota)) ? null : alternativaDeTexto(d.nota);
    if (dicha && dicha !== alt && alternativaDeLinea(texto, d.cita) === dicha) fuera.add(i);
  });
  for (const g of grupos.values()) {
    if (new Set(g.map((x) => x.alt)).size < 2) continue;
    if (daLasDos(texto, datos[g[0].i].cita)) continue;
    const n = alternativaDeLinea(texto, datos[g[0].i].cita);
    if (typeof n !== 'number' || !g.some((x) => x.alt === n)) continue;
    const salen = g.filter((x) => x.alt !== n);
    for (const x of salen) fuera.add(x.i);
    avisos.push(
      `${salen.map((x) => x.c.id).join(', ')}: no se propone ${clave(String(datos[g[0].i].valor ?? ''))} — la línea «${String(datos[g[0].i].cita).slice(0, 70)}» es de la alternativa ${n} (se propone en ${g.filter((x) => x.alt === n).map((x) => x.c.id).join(', ')}).`,
    );
  }
  return { fuera, avisos };
}

/**
 * Par de la alternativa 1 de un campo de la alternativa 2 (o 3): su gemelo de otro numeral (gemeloDeAlternativa)
 * o, en la misma fila, la columna que dice lo mismo con «alternativa 1» («ALTERNATIVA 2 · Clasificación de
 * Acciones» → «ALTERNATIVA 1 · Clasificación de Acciones»). null si no hay uno solo.
 */
export function parDeLaAlternativa1(esquema, campo) {
  const gemelo = gemeloDeAlternativa(esquema, campo);
  if (gemelo) return gemelo;
  const col = clave(campo?.columna ?? '');
  const buscada = col.replace(/\balternativa\s*(?:n[°º.]?\s*)?[23](?!\d)/g, 'alternativa 1');
  if (!col || buscada === col) return null;
  const otros = (esquema.campos ?? []).filter((x) => x.hoja === campo.hoja && x.fila === campo.fila && x.id !== campo.id && clave(x.columna ?? '') === buscada);
  return otros.length === 1 ? otros[0] : null;
}

const raicesDe = (t) => new Set(clave(String(t ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4).map((w) => w.slice(0, 5)));
const palabrasDe = (t) => new Set(clave(String(t ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 2));

/**
 * Un texto de la alternativa 2 (o 3) que repite el de su par de la alternativa 1 con alguna palabra cambiada
 * («…dos bloques de dos niveles en concreto armado, sistema no convencional» frente a «…, sistema convencional»)
 * y que no dice nada de su propia cita («estructura metálica liviana con paneles termoacústicos»): la IA copió la
 * alternativa 1 y la retocó, y lo que la alternativa 2 tiene de distinto no está en el valor. No se propone (queda
 * como faltante). Una copia exacta no se toca («mismas acciones» la respalda), ni un texto que dice su cita.
 * Devuelve los índices de `datos` que no se proponen.
 */
export function retoqueDeLaAlternativa1(esquema, datos) {
  const fuera = new Set();
  const porCampo = new Map();
  datos.forEach((d, i) => {
    if (d?.campo) porCampo.set(d.campo, [...(porCampo.get(d.campo) ?? []), i]);
  });
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    if (!c || c.validacion || typeof d.valor !== 'string' || d.valor.length < 30 || (alternativaDe(esquema, c) ?? 1) < 2) return;
    const propias = raicesDe(d.cita);
    const enValor = raicesDe(d.valor);
    if (propias.size < 3 || [...propias].filter((w) => enValor.has(w)).length * 3 >= propias.size) return;
    const par = parDeLaAlternativa1(esquema, c);
    const mias = palabrasDe(d.valor);
    for (const j of (par && porCampo.get(par.id)) ?? []) {
      const o = datos[j];
      if (typeof o.valor !== 'string' || clave(o.valor) === clave(d.valor) || plano(o.cita ?? '') === plano(d.cita ?? '')) continue;
      const suyas = palabrasDe(o.valor);
      const comunes = [...mias].filter((w) => suyas.has(w)).length;
      if (comunes / (mias.size + suyas.size - comunes) >= 0.7) {
        fuera.add(i);
        break;
      }
    }
  });
  return fuera;
}
