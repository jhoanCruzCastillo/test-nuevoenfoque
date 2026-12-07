// Revisión del estado de una ficha: qué numerales faltan llenar y qué errores u observaciones hay por
// subsanar. Todo en código (sin IA), sobre los valores guardados del Excel, así que es instantánea.
//
//   1. Falta llenar: numerales con campos de ingreso y ninguno lleno (salvo los opcionales).
//   2. Errores: valores que no cumplen la regla de su celda (lista, número, fecha), fórmulas con error
//      (#REF!, #DIV/0!…) que el formato en blanco no tenía, los controles del propio formato (celdas que
//      escriben "CORREGIR…", "no coincide"…) y las reglas de la plantilla.
//
// Las reglas propias de cada ficha van en plantilla.json → "revision" (el código no sabe de ninguna ficha):
//   "opcionales":    ["1.2", ...]                 numerales que pueden quedar vacíos
//   "condicionales": { "21.3": <condición>, ...}  numerales que solo se exigen si se cumple la condición
//   "reglas": [
//     { "tipo": "unaMarca", "celdas": ["K974:K979"], "min": 1, "max": 1, "texto": "…" }  una sola opción
//     { "tipo": "siEntonces", "si": <condición>, "entonces": <condición>, "texto": "…" }  coherencia
//     { "tipo": "formato", "celdas": ["G1001:G1005"], "patron": "^\\d{8}$", "texto": "…" } forma del valor
//   ]
//   <condición>: { "celda": "K70", "hoja"?: "…", "es"?: "X" | [..], "lleno"?: true|false, "mayorQue"?: n }
//                o { "o": [<condición>, …] } / { "y": [<condición>, …] }
//   Cada regla puede traer "hoja" (por defecto la principal), "numeral" y "nivel" ("error" | "aviso").
//   "alertas": ["no viable", ...]  palabras con que el formato avisa, si no están entre las de siempre (ver 2c)
import fsp from 'node:fs/promises';
import { leerHojas } from '../xlsx-celdas.mjs';
import { ocultasDe } from '../xlsx-filas.mjs';
import { mapaDe } from './mapa.mjs';
import { clave, validar } from './valores.mjs';

const ERROR_FORMULA = /^#(REF!|DIV\/0!|VALUE!|N\/A|NAME\?|NUM!|NULL!)/;
const MAX_POR_TIPO = 40;

const colNum = (letras) => [...letras].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const colLetras = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};
const partes = (celda) => {
  const m = /^([A-Z]+)(\d+)$/.exec(celda);
  return m ? { col: colNum(m[1]), fila: Number(m[2]) } : null;
};

/** "K974:K979" o "G131" → lista de celdas (un rango puede ser una columna, una fila o un bloque). */
export function expandir(celdas) {
  const out = [];
  for (const r of [].concat(celdas ?? [])) {
    const [a, b] = String(r).toUpperCase().split(':');
    const x = partes(a);
    const y = b ? partes(b) : x;
    if (!x || !y) continue;
    for (let f = Math.min(x.fila, y.fila); f <= Math.max(x.fila, y.fila); f++)
      for (let c = Math.min(x.col, y.col); c <= Math.max(x.col, y.col); c++) out.push(colLetras(c) + f);
  }
  return out;
}

/** Libros en blanco ya leídos (para saber qué trae el formato de fábrica). */
const bases = new Map();
async function leerBase(plantilla, hojas) {
  if (!plantilla.rutaBase) return new Map();
  if (!bases.has(plantilla.id)) bases.set(plantilla.id, leerHojas(plantilla.rutaBase, hojas).catch(() => new Map()));
  return bases.get(plantilla.id);
}

/**
 * @param {{ plantilla: any, esquema: import('./esquema.mjs').Esquema, ruta: string }} p
 * @returns {Promise<{ generado: string, resumen: any, faltan: any[], errores: any[], avance: any[] }>}
 */
export async function revisarFicha({ plantilla, esquema, ruta }) {
  const cfg = plantilla.manifiesto.revision ?? {};
  const hojas = esquema.hojas;
  const [actuales, base, libro, mapa] = await Promise.all([leerHojas(ruta, hojas), leerBase(plantilla, hojas), fsp.readFile(ruta), mapaDe(plantilla, esquema)]);
  // Lo que la ficha no muestra no se revisa (nadie lo ve, tampoco al exportarla).
  const ocultas = ocultasDe(libro, hojas);
  const principal = esquema.hoja;

  const valor = (hoja, celda) => actuales.get(hoja ?? principal)?.get(celda);
  const enBase = (hoja, celda) => base.get(hoja ?? principal)?.get(celda);
  const formulaEnBase = (hoja, celda) => !!base.get(hoja ?? principal)?.formulas?.has(celda);
  /** ¿La celda tiene un dato puesto por el usuario? (no vacía, no "-" de casilla sin marcar, no el valor de fábrica) */
  const lleno = (hoja, celda) => {
    const v = valor(hoja, celda);
    if (v === undefined || v === null || String(v).trim() === '' || String(v).trim() === '-') return false;
    const b = enBase(hoja, celda);
    return b === undefined || clave(b) !== clave(v);
  };
  const tituloDe = (id) => esquema.titulos.get(id) ?? '';

  // ---- Campos de ingreso de todas las hojas (sin los que el formato calcula con fórmulas).
  const campos = [
    ...plantilla.campos.filter((c) => !c.predefinido).map((c) => ({ ...c, hoja: principal })),
    ...(plantilla.anexos?.hojas ?? []).flatMap((h) => h.campos.map((c) => ({ ...c, hoja: h.hoja }))),
  ].filter((c) => c.celda && !formulaEnBase(c.hoja, c.celda));
  const campoEn = new Map(campos.map((c) => [`${c.hoja}!${c.celda}`, c]));

  // ---- Condiciones (reglas y numerales condicionales).
  const cumple = (k) => {
    if (Array.isArray(k?.o)) return k.o.some(cumple);
    if (Array.isArray(k?.y)) return k.y.every(cumple);
    if (!k?.celda) return false;
    const h = k.hoja ?? principal;
    const v = valor(h, k.celda);
    if (k.es !== undefined) return [].concat(k.es).some((e) => clave(e) === clave(v ?? ''));
    if (k.lleno !== undefined) return lleno(h, k.celda) === k.lleno;
    if (k.mayorQue !== undefined) return typeof v === 'number' ? v > k.mayorQue : Number(v) > k.mayorQue;
    return lleno(h, k.celda);
  };
  const opcionales = new Set(cfg.opcionales ?? []);
  const exigido = (sec) => {
    for (let x = sec; x; x = x.includes('.') ? x.slice(0, x.lastIndexOf('.')) : null) {
      if (opcionales.has(x)) return false;
      const k = cfg.condicionales?.[x];
      if (k && !cumple(k)) return false;
    }
    return true;
  };

  // ---- 1. Falta llenar: por numeral (y por tabla de los anexos).
  const porSec = new Map();
  for (const c of campos) {
    const k = `${c.hoja}|${c.seccion}`;
    if (!porSec.has(k)) porSec.set(k, { hoja: c.hoja, seccion: c.seccion, campos: [] });
    porSec.get(k).campos.push(c);
  }
  const faltan = [];
  const avancePor = new Map(); // numeral principal (o código de anexo) → numerales exigidos y cuántos tienen datos
  const raiz = (g) => (g.hoja === principal ? g.seccion.split('.')[0] : g.seccion.split('.')[0]);
  for (const g of porSec.values()) {
    const llenos = g.campos.filter((c) => lleno(c.hoja, c.celda)).length;
    const r = raiz(g);
    const a = avancePor.get(r) ?? { id: r, hoja: g.hoja, total: 0, llenos: 0 };
    avancePor.set(r, a);
    if (!exigido(g.seccion)) continue;
    a.total++;
    if (llenos) {
      a.llenos++;
      continue;
    }
    const c = g.campos[0];
    faltan.push({ numeral: g.seccion, titulo: tituloDe(g.seccion), hoja: g.hoja, celda: c.celda, rango: c.rango, fila: c.fila, col: c.col, filaFin: c.filaFin, colFin: c.colFin, campos: g.campos.length });
  }
  for (const h of plantilla.anexos?.hojas ?? []) {
    for (const t of h.tablas ?? []) {
      if (!exigido(t.seccion ?? t.id)) continue;
      const cols = (t.columnas ?? []).map((c) => c.col);
      let hay = false;
      const ocultas = new Set(t.ocultas ?? []);
      for (let f = t.filaIni; f <= t.filaFin && !hay; f++) hay = !ocultas.has(f) && cols.some((col) => lleno(h.hoja, `${col}${f}`));
      if (hay) continue;
      const col = cols[0] ?? 'A';
      faltan.push({ numeral: t.seccion ?? t.id, titulo: t.titulo ?? tituloDe(t.id), hoja: h.hoja, celda: `${col}${t.filaIni}`, rango: `${col}${t.filaIni}`, tabla: true });
    }
  }

  // ---- 2. Errores.
  const errores = [];
  const agregar = (e) => errores.push({ nivel: 'error', ...e });

  // 2a. Valores que no cumplen la regla de su celda.
  let n = 0;
  for (const c of campos) {
    if (!c.validacion || !lleno(c.hoja, c.celda) || n >= MAX_POR_TIPO) continue;
    const v = valor(c.hoja, c.celda);
    if (c.validacion.tipo === 'fecha' && typeof v === 'number') continue; // Calc guarda la fecha como número
    if (c.validacion.tipo === 'lista' && c.validacion.valores.some((x) => clave(x) === clave(v))) continue;
    const r = validar(c, v);
    if (r.ok && c.validacion.tipo !== 'lista') continue;
    if (r.ok && clave(r.valor) === clave(v)) continue;
    n++;
    agregar({
      tipo: 'valor',
      numeral: c.seccion,
      titulo: tituloDe(c.seccion),
      hoja: c.hoja,
      celda: c.celda,
      rango: c.rango,
      fila: c.fila,
      col: c.col,
      filaFin: c.filaFin,
      colFin: c.colFin,
      valor: v,
      mensaje:
        c.validacion.tipo === 'lista'
          ? `«${v}» no es una de las opciones de la lista${c.validacion.valores.length <= 6 ? ` (${c.validacion.valores.join(' | ')})` : ''}.`
          : `«${v}» no cumple la regla de la celda: ${r.ok ? '' : r.motivo}.`,
    });
  }

  // 2b. Fórmulas con error que el formato en blanco no tenía.
  const seccionDeFila = (hoja, fila) => {
    if (hoja !== principal) return null;
    return plantilla.secciones.filter((s) => s.filaIni <= fila && fila <= s.filaFin).sort((a, b) => b.filaIni - a.filaIni)[0] ?? null;
  };
  for (const hoja of hojas) {
    const m = actuales.get(hoja);
    if (!m) continue;
    const malas = [];
    for (const celda of m.formulas ?? []) {
      const v = m.get(celda);
      if (typeof v !== 'string' || !ERROR_FORMULA.test(v)) continue;
      if (ERROR_FORMULA.test(String(enBase(hoja, celda) ?? ''))) continue; // ya venía así de fábrica
      const p = partes(celda);
      if (ocultas.get(hoja)?.oculta(p.fila, p.col)) continue;
      malas.push({ celda, v, ...p });
    }
    // Celdas seguidas de una misma columna con el mismo error: un solo aviso ("K170:K177").
    malas.sort((x, y) => x.col - y.col || x.fila - y.fila);
    const grupos = [];
    for (const x of malas) {
      const g = grupos.at(-1);
      if (g && g.col === x.col && g.v === x.v && g.filaFin + 1 === x.fila) g.filaFin = x.fila;
      else grupos.push({ ...x, filaFin: x.fila });
    }
    grupos.sort((x, y) => x.fila - y.fila || x.col - y.col);
    for (const g of grupos.slice(0, MAX_POR_TIPO)) {
      const s = seccionDeFila(hoja, g.fila);
      const n = g.filaFin - g.fila + 1;
      const rango = n > 1 ? `${g.celda}:${colLetras(g.col)}${g.filaFin}` : g.celda;
      agregar({
        tipo: 'formula',
        numeral: s?.id ?? '',
        titulo: s?.titulo ?? hoja,
        hoja,
        celda: g.celda,
        rango,
        fila: g.fila,
        col: g.col,
        filaFin: g.filaFin,
        colFin: g.col,
        valor: g.v,
        mensaje: `${n > 1 ? `${n} fórmulas dan` : 'La fórmula da'} ${g.v}: suele faltar un dato del que dependen.`,
      });
    }
  }

  // 2c. Controles del propio formato: celdas cuya fórmula escribe un aviso ("CORREGIR GG DE INFRA",
  //     "no coincide", "Eliminar 3 Aula(s)", "X" frente a "OK"…). Se reconocen solos, sin reglas escritas:
  //     el texto sale de un literal de la fórmula, suena a aviso y la ficha en blanco no lo muestra.
  for (const a of controlesDelFormato({ actuales, enBase, ocultas, hojas, alertas: cfg.alertas ?? [], mapa })) {
    const s = seccionDeFila(a.hoja, a.fila);
    const n = a.filaFin - a.fila + 1 + (a.colFin - a.col);
    // Una «X» sola no dice nada: si tiene consecuencias, el titular es la más clara de ellas.
    const titular = /^x$/i.test(a.valor)
      ? ([...a.consecuencias].sort((x, y) => (GRAVE.test(y.valor) ? 1000 : 0) + y.valor.length - ((GRAVE.test(x.valor) ? 1000 : 0) + x.valor.length))[0]?.valor ?? null)
      : a.valor;
    agregar({
      tipo: 'control',
      nivel: a.nivel,
      numeral: s?.id ?? '',
      titulo: s?.titulo ?? a.hoja,
      hoja: a.hoja,
      celda: a.celda,
      rango: a.rango,
      fila: a.fila,
      col: a.col,
      filaFin: a.filaFin,
      colFin: a.colFin,
      valor: a.valor,
      mensaje: `El formato marca ${titular ? `«${titular}»` : 'que no cuadra («X»)'}${n > 1 ? ` en ${n} celdas` : ''}${a.detalle ? `: ${a.detalle}` : ''}.`,
      consecuencias: a.consecuencias,
      decisiones: a.decisiones,
      entradas: a.entradas,
    });
  }

  // 2d. Reglas de la plantilla.
  for (const r of cfg.reglas ?? []) {
    const hoja = r.hoja ?? principal;
    const ubicar = (celda) => {
      const c = campoEn.get(`${hoja}!${celda}`);
      const p = partes(celda) ?? {};
      return { hoja, celda, rango: c?.rango ?? celda, fila: c?.fila ?? p.fila, col: c?.col ?? p.col, filaFin: c?.filaFin, colFin: c?.colFin, numeral: r.numeral ?? c?.seccion ?? seccionDeFila(hoja, p.fila)?.id ?? '' };
    };
    const item = (celda, mensaje, extra = {}) => {
      const u = ubicar(celda);
      return { tipo: 'regla', regla: r.id ?? null, nivel: r.nivel ?? 'error', ...u, titulo: tituloDe(u.numeral), mensaje, ...extra };
    };
    if (r.tipo === 'unaMarca') {
      if (r.si && !cumple(r.si)) continue;
      const celdas = expandir(r.celdas);
      // Aquí cuenta toda marca, también la que trae el formato de fábrica (una X ya puesta en una opción).
      const marcadas = celdas.filter((c) => {
        const v = valor(hoja, c);
        return v !== undefined && String(v).trim() !== '' && String(v).trim() !== '-';
      });
      const min = r.min ?? 0;
      const max = r.max ?? 1;
      if (marcadas.length > max)
        errores.push(item(marcadas[0], r.texto ?? `Hay ${marcadas.length} opciones marcadas y solo se admite ${max}.`, { celdas: marcadas }));
      else if (marcadas.length < min) errores.push(item(celdas[0], r.textoVacio ?? r.texto ?? 'Falta marcar una opción.', { celdas }));
    } else if (r.tipo === 'siEntonces') {
      const primera = (k) => (k?.celda ? k : primera((k?.o ?? k?.y ?? [])[0]));
      const destino = primera(r.entonces) ?? {};
      if (cumple(r.si) && !cumple(r.entonces)) errores.push(item(destino.celda, r.texto ?? 'Dato incoherente con otro numeral.'));
    } else if (r.tipo === 'formato') {
      const re = new RegExp(r.patron);
      for (const c of expandir(r.celdas)) {
        if (!lleno(hoja, c)) continue;
        // Lo que se ve en la ficha: un DNI guardado como número con formato "00000000" conserva su cero.
        const m = actuales.get(hoja ?? principal);
        const v = String(m?.mostrado ? m.mostrado(c) : valor(hoja, c)).trim();
        if (!re.test(v)) errores.push(item(c, `${r.texto ?? 'Formato no válido'}: «${v}».`, { valor: v }));
      }
    }
  }

  const orden = (a, b) => hojas.indexOf(a.hoja) - hojas.indexOf(b.hoja) || (a.fila ?? 0) - (b.fila ?? 0) || (a.col ?? 0) - (b.col ?? 0);
  faltan.sort(orden);
  errores.sort((a, b) => (a.nivel === b.nivel ? 0 : a.nivel === 'error' ? -1 : 1) || orden(a, b));
  const avance = [...avancePor.values()]
    .filter((a) => a.total > 0)
    .map((a) => ({ ...a, titulo: tituloDe(a.id) }))
    .sort((a, b) => hojas.indexOf(a.hoja) - hojas.indexOf(b.hoja) || a.id.localeCompare(b.id, 'es', { numeric: true }));
  return {
    decisiones: decisionesDeFicha({ mapa, actuales, ocultas, seccionDeFila }),
    generado: new Date().toISOString(),
    resumen: {
      faltan: faltan.length,
      errores: errores.filter((e) => e.nivel === 'error').length,
      avisos: errores.filter((e) => e.nivel !== 'error').length,
      campos: campos.length,
      llenos: campos.filter((c) => lleno(c.hoja, c.celda)).length,
    },
    faltan,
    errores,
    avance,
  };
}

// ---- Controles del formato (ver 2c).

/** Textos que un formato escribe cuando algo no cuadra. "X" solo cuenta si la fórmula también puede dar "OK". */
const ALERTA =
  /corregir|verificar|revis|no coincide|no cuadra|error|incorrect|inconsisten|diferencia|eliminar|incrementar|excede|supera|falta|debe|no procede|no es pertinente|adjuntar|insuficiente|(?<!no )existe duplicaci/i;
const GRAVE = /corregir|error|incorrect|no coincide|no cuadra|eliminar|incrementar|excede|supera|no procede|(?<!no )existe duplicaci|^x$/i;
const REF = /(?:(?:'((?:[^']|'')+)'|([A-Za-z_][\w.]*))!)?\$?([A-Z]{1,3})\$?(\d+)(?![\w(])/g;

/** Literales de texto de una fórmula ("…" con "" como comilla escapada). */
const literales = (f) => [...f.matchAll(/"((?:[^"]|"")*)"/g)].map((m) => m[1].replace(/""/g, '"'));

/** Primer argumento del primer SI/IF de la fórmula (la condición que decide el aviso), o la fórmula entera. */
export function condicion(f) {
  const i = f.search(/\bIF\s*\(/i);
  if (i < 0) return f;
  let nivel = 0;
  let enTexto = false;
  const ini = f.indexOf('(', i) + 1;
  for (let k = ini; k < f.length; k++) {
    const ch = f[k];
    if (ch === '"') enTexto = !enTexto;
    if (enTexto) continue;
    if (ch === '(') nivel++;
    else if (ch === ')') nivel--;
    else if ((ch === ',' || ch === ';') && nivel === 0) return f.slice(ini, k);
  }
  return f.slice(ini);
}

/** Celdas que lee una condición (sin las de los rangos, que serían demasiadas): [{ hoja, celda }]. */
export function refsDe(texto, hojaPropia) {
  const sinTextos = texto.replace(/"(?:[^"]|"")*"/g, '""');
  const out = [];
  for (const m of sinTextos.matchAll(REF)) {
    const antes = sinTextos[m.index - 1];
    const despues = sinTextos[m.index + m[0].length];
    if (antes === ':' || despues === ':') continue;
    out.push({ hoja: m[1]?.replace(/''/g, "'") ?? m[2] ?? hojaPropia, celda: `${m[3]}${m[4]}` });
  }
  return out;
}

const cifra = (v) =>
  typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : `«${String(v).slice(0, 40)}»`;

/**
 * Celdas con fórmula cuyo valor guardado es un aviso del formato. Las celdas seguidas con el mismo aviso
 * van juntas, y si un aviso solo repite otro (su condición lee la celda del otro) queda el más claro.
 * @returns {{ hoja, celda, rango, fila, col, filaFin, colFin, valor, nivel, detalle }[]}
 */
export function controlesDelFormato({ actuales, enBase, ocultas, hojas, alertas = [], mapa = null }) {
  // Palabras de aviso propias de una ficha (plantilla.json → revision.alertas), además de las de siempre.
  const propias = alertas.length ? new RegExp(alertas.join('|'), 'i') : null;
  const avisos = new Map(); // "hoja!celda" → aviso
  for (const hoja of hojas) {
    const m = actuales.get(hoja);
    if (!m?.formula) continue;
    for (const celda of m.formulas) {
      const v = m.get(celda);
      const f = m.formula(celda);
      if (typeof v !== 'string' || !f) continue;
      const texto = v.trim();
      if (!texto) continue;
      const lits = literales(f);
      // El aviso es (o empieza por) un literal de la fórmula: "Eliminar "&L581&" Aula(s)" da "Eliminar 3 Aula(s)".
      if (!lits.some((l) => l.trim() && texto.toLowerCase().startsWith(l.trim().toLowerCase()))) continue;
      const esX = /^x$/i.test(texto) && lits.some((l) => /^ok$/i.test(l.trim()));
      if (!esX && !ALERTA.test(texto) && !propias?.test(texto)) continue;
      // Lo que ya marca la ficha en blanco no lo causaron los datos.
      if (String(enBase(hoja, celda) ?? '').trim() === texto) continue;
      const p = partes(celda);
      if (!p || ocultas.get(hoja)?.oculta(p.fila, p.col)) continue;
      avisos.set(`${hoja}!${celda}`, { hoja, celda, ...p, valor: texto, nivel: GRAVE.test(texto) ? 'error' : 'aviso', refs: refsDe(condicion(f), hoja) });
    }
  }

  // Detalle: los valores que compara la condición. Si lee otro aviso, se sigue hasta los números.
  const valorDe = (r) => actuales.get(r.hoja)?.get(r.celda);
  const detalle = (a, vistos = new Set()) => {
    if (vistos.has(a)) return '';
    vistos.add(a);
    const partesTxt = [];
    for (const r of a.refs.slice(0, 4)) {
      const otro = avisos.get(`${r.hoja}!${r.celda}`);
      if (otro) {
        const d = detalle(otro, vistos);
        if (d) return d;
        continue;
      }
      const v = valorDe(r);
      if (v === undefined || v === '') continue;
      partesTxt.push(`${r.hoja === a.hoja ? '' : `${r.hoja}!`}${r.celda} = ${cifra(v)}`);
    }
    return partesTxt.join(' · ');
  };

  const fuera = new Set();
  if (mapa?.nodos.size) {
    // Árbol de consecuencias (ver mapa.mjs): un aviso con otro aviso activo encima en la cadena es su
    // consecuencia y va debajo de la causa, que es el aviso activo más arriba.
    for (const a of avisos.values()) a.detalle = detalle(a);
    for (const [k, a] of avisos) {
      const activos = [...mapa.ancestros(k)].filter((x) => avisos.has(x));
      if (!activos.length) continue;
      const raiz = activos.find((x) => ![...mapa.ancestros(x)].some((y) => avisos.has(y))) ?? activos[0];
      fuera.add(a);
      (avisos.get(raiz).consecuencias ??= []).push(a);
    }
    for (const a of avisos.values()) if (!fuera.has(a)) Object.assign(a, causasDe(a, { mapa, actuales }));
  } else
    // Sin mapa: un aviso que solo repite a otro se quita (queda el de texto más claro).
    dedupe(avisos, fuera, detalle);

  return agrupar(avisos, fuera, hojas, detalle);
}

/** Sin mapa de condiciones: quita los avisos que repiten a otro (por sus referencias o por lo que comparan). */
function dedupe(avisos, fuera, detalle) {
  for (const a of avisos.values())
    for (const r of a.refs) {
      const b = avisos.get(`${r.hoja}!${r.celda}`);
      if (!b || b === a) continue;
      fuera.add(b.valor.length > a.valor.length ? a : b);
    }

  // Dos avisos que comparan las mismas celdas (en hojas distintas) dicen lo mismo: queda el más claro.
  const porDetalle = new Map();
  for (const a of [...avisos.values()].filter((x) => !fuera.has(x))) {
    a.detalle = detalle(a);
    if (!a.detalle || !a.refs.some((r) => avisos.has(`${r.hoja}!${r.celda}`))) continue;
    const b = porDetalle.get(a.detalle);
    if (!b) porDetalle.set(a.detalle, a);
    else {
      // Primero el de más gravedad ("CORREGIR…" antes que "Ingresar diferencia"), luego el más largo.
      const peso = (x) => (x.nivel === 'error' ? 1000 : 0) + x.valor.length;
      const [queda, sale] = peso(a) > peso(b) ? [a, b] : [b, a];
      fuera.add(sale);
      porDetalle.set(a.detalle, queda);
    }
  }
}

/**
 * Lo que hay encima de un aviso en la cadena: las decisiones de las que depende (con su valor actual, de
 * arriba hacia abajo) y las celdas de ingreso que lo mueven.
 */
function causasDe(a, { mapa, actuales }) {
  const valor = (k) => {
    const i = k.lastIndexOf('!');
    return actuales.get(k.slice(0, i))?.get(k.slice(i + 1));
  };
  const parte = (k) => {
    const i = k.lastIndexOf('!');
    return { hoja: k.slice(0, i), celda: k.slice(i + 1) };
  };
  // Recorrido hacia arriba por niveles, para ordenar las decisiones de la más lejana a la más cercana.
  const orden = [];
  const vistos = new Set([`${a.hoja}!${a.celda}`]);
  let nivel = [...(mapa.nodos.get(`${a.hoja}!${a.celda}`)?.padres ?? [])];
  while (nivel.length) {
    const sig = [];
    for (const k of nivel) {
      if (vistos.has(k)) continue;
      vistos.add(k);
      orden.push(k);
      sig.push(...(mapa.nodos.get(k)?.padres ?? []));
    }
    nivel = sig;
  }
  const decisiones = orden
    .reverse()
    .filter((k) => mapa.nodos.get(k)?.tipo === 'decision')
    .slice(-6)
    .map((k) => ({ ...parte(k), valor: valor(k) ?? null }));
  const claves = new Set();
  for (const k of [`${a.hoja}!${a.celda}`, ...orden]) for (const e of mapa.nodos.get(k)?.entradas ?? []) claves.add(e);
  const entradas = [...claves].slice(0, 5).map((k) => ({ ...parte(k), nombre: mapa.ingreso.get(k)?.etiqueta ?? '', valor: valor(k) ?? null }));
  return { decisiones, entradas };
}

/** Celdas seguidas (en columna o en fila) con el mismo aviso: uno solo. Devuelve la lista final. */
function agrupar(avisos, fuera, hojas, detalle) {
  const lista = [...avisos.values()].filter((a) => !fuera.has(a)).sort((x, y) => hojas.indexOf(x.hoja) - hojas.indexOf(y.hoja) || x.fila - y.fila || x.col - y.col);
  const grupos = [];
  for (const a of lista) {
    const g = grupos.find(
      (x) =>
        x.hoja === a.hoja &&
        x.valor.replace(/\d+/g, '#') === a.valor.replace(/\d+/g, '#') &&
        ((x.col === a.col && x.colFin === a.col && x.filaFin + 1 === a.fila) || (x.fila === a.fila && x.filaFin === a.fila && x.colFin + 1 === a.col)),
    );
    if (g) {
      g.filaFin = Math.max(g.filaFin, a.fila);
      g.colFin = Math.max(g.colFin, a.col);
    } else grupos.push({ ...a, filaFin: a.fila, colFin: a.col, consecuencias: [...(a.consecuencias ?? [])] });
    if (g && a.consecuencias) g.consecuencias.push(...a.consecuencias);
  }
  const lugar = (x) => ({ hoja: x.hoja, celda: x.celda, fila: x.fila, col: x.col, valor: x.valor });
  return grupos.slice(0, MAX_POR_TIPO).map((g) => ({
    hoja: g.hoja,
    celda: g.celda,
    rango: g.filaFin > g.fila || g.colFin > g.col ? `${g.celda}:${colLetras(g.colFin)}${g.filaFin}` : g.celda,
    fila: g.fila,
    col: g.col,
    filaFin: g.filaFin,
    colFin: g.colFin,
    valor: g.valor,
    nivel: g.nivel,
    detalle: g.detalle ?? detalle(g),
    consecuencias: [...new Map(g.consecuencias.map((x) => [`${x.hoja}!${x.celda}`, lugar(x)])).values()].slice(0, 12),
    decisiones: g.decisiones ?? [],
    entradas: g.entradas ?? [],
  }));
}

// ---- Decisiones de la ficha (ver mapa.mjs).

/**
 * Cadenas de decisiones del formato con su valor actual: cada una empieza en una decisión que no depende de
 * otra (I6 «PROYECTO DE INVERSIÓN» / «IOARR», según C6) y sigue por las que dependen de ella hasta lo que
 * habilitan. Los controles «OK» / «X» no son decisiones: van en "Por corregir".
 */
function decisionesDeFicha({ mapa, actuales, ocultas, seccionDeFila }) {
  if (!mapa?.nodos.size) return [];
  const valor = (n) => actuales.get(n.hoja)?.get(n.celda) ?? null;
  const visible = (n) => !ocultas.get(n.hoja)?.oculta(n.fila, n.col);
  const esDecision = (n) => n?.tipo === 'decision' && n.salidas.length >= 2 && !n.salidas.some((x) => /^ok$/i.test(x));
  const out = [];
  for (const n of mapa.nodos.values()) {
    if (!esDecision(n) || !n.hijos.length || !visible(n)) continue;
    if (n.padres.some((p) => esDecision(mapa.nodos.get(p)))) continue; // no es el comienzo de la cadena
    const cadena = [];
    const vistos = new Set([n.key]);
    let nivel = n.hijos.map((k) => [k, 1]);
    while (nivel.length && cadena.length < 20) {
      const sig = [];
      for (const [k, prof] of nivel) {
        if (vistos.has(k)) continue;
        vistos.add(k);
        const h = mapa.nodos.get(k);
        if (!h || !visible(h)) continue;
        cadena.push({ hoja: h.hoja, celda: h.celda, fila: h.fila, col: h.col, valor: valor(h), nivel: prof, avisa: h.avisa && ALERTA.test(String(valor(h) ?? '')) });
        sig.push(...h.hijos.map((x) => [x, prof + 1]));
      }
      nivel = sig;
    }
    const s = seccionDeFila(n.hoja, n.fila);
    out.push({
      hoja: n.hoja,
      celda: n.celda,
      fila: n.fila,
      col: n.col,
      numeral: s?.id ?? '',
      titulo: s?.titulo ?? n.hoja,
      valor: valor(n),
      opciones: n.salidas,
      avisa: ALERTA.test(String(valor(n) ?? '')),
      entradas: n.entradas.slice(0, 4).map((k) => {
        const i = k.lastIndexOf('!');
        const [hoja, celda] = [k.slice(0, i), k.slice(i + 1)];
        return { hoja, celda, nombre: mapa.ingreso.get(k)?.etiqueta ?? '', valor: actuales.get(hoja)?.get(celda) ?? null };
      }),
      cadena,
    });
  }
  return out.sort((a, b) => a.hoja.localeCompare(b.hoja) || a.fila - b.fila);
}
