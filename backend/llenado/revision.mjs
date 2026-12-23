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
//     { "tipo": "rango", "celdas": ["H824"], "min": 1, "max": 12, "texto": "… {valor} … {max}" }  un número
//                      dentro de lo que admite el formato (p. ej. los periodos que caben en sus columnas)
//   ]
//   <condición>: { "celda": "K70", "hoja"?: "…", "es"?: "X" | [..], "lleno"?: true|false, "mayorQue"?: n }
//                o { "o": [<condición>, …] } / { "y": [<condición>, …] }
//   Cada regla puede traer "hoja" (por defecto la principal), "numeral" y "nivel" ("error" | "aviso").
//   Una regla sobre una celda auxiliar (calculada fuera de lo que se ve) puede traer "ver": la celda de la ficha
//   donde se muestra el aviso (p. ej. el total del que sale el indicador).
//   "alertas": ["no viable", ...]  palabras con que el formato avisa, si no están entre las de siempre (ver 2c)
//   "prosa": ["CONCLUSIONES!B6:B11", ...]  celdas (o hojas) cuya fórmula redacta un párrafo con datos de la ficha:
//                      no son controles aunque su texto traiga palabras de aviso («debemos indicar que…»)
import fsp from 'node:fs/promises';
import { abrirLibro, leerHojas } from '../xlsx-celdas.mjs';
import { ocultasDe } from '../xlsx-filas.mjs';
import { camino, causasProbables, trazar } from './dependencias.mjs';
import { evaluarFormula } from './formula.mjs';
import { enProsa, esDecisiva, mapaDe, operandos, precedentes, salidasDe } from './mapa.mjs';
import { aNumero, clave, validar } from './valores.mjs';

const ERROR_FORMULA = /^#(REF!|DIV\/0!|VALUE!|N\/A|NAME\?|NUM!|NULL!)/;
const MAX_POR_TIPO = 40;
const MAX_TRAZAS = 10; // fórmulas con error a las que se les buscan sus dependencias
const MAX_CAMINO = 12;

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

/**
 * Numeral que ocupa una fila de una hoja (para decir dónde está un control o un error de fórmula, que no son
 * campos): en la hoja principal, por las filas de secciones.json; en una hoja de apoyo, por las de sus bloques
 * (anexos.json → bloques[].filaIni y filaFin, opcionales). null si la plantilla no lo dice.
 */
export function seccionEnFila(plantilla, hoja, fila) {
  const partes =
    hoja === plantilla.manifiesto.hojaPrincipal
      ? plantilla.secciones
      : (plantilla.anexos?.hojas ?? []).find((h) => h.hoja === hoja)?.bloques ?? [];
  return partes.filter((s) => s.filaIni <= fila && fila <= s.filaFin).sort((a, b) => b.filaIni - a.filaIni)[0] ?? null;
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
  const [doc, base, libro, mapa] = await Promise.all([abrirLibro(ruta), leerBase(plantilla, hojas), fsp.readFile(ruta), mapaDe(plantilla, esquema)]);
  const actuales = new Map(hojas.map((h) => [h, doc.hoja(h)]).filter(([, m]) => m));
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
  /** ¿La celda muestra algo? (aunque sea el valor de fábrica del formato) */
  const conValor = (hoja, celda) => {
    const v = valor(hoja, celda);
    return !(v === undefined || v === null || String(v).trim() === '' || String(v).trim() === '-');
  };
  const tituloDe = (id) => esquema.titulos.get(id) ?? '';

  // ---- Campos de ingreso de todas las hojas (sin los que el formato calcula con fórmulas).
  // La regla viene del esquema: además de las del formato, tiene las deducidas de las fórmulas (tipos.mjs).
  const campos = [
    ...plantilla.campos
      .filter((c) => !c.predefinido)
      .map((c) => ({ ...c, hoja: principal, validacion: c.validacion ?? esquema.porId.get(c.id)?.validacion ?? null })),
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
    // Campos que no están vacíos: tienen el valor que trae el formato de fábrica (nadie los cambió).
    const deFabrica = g.campos.filter((x) => conValor(x.hoja, x.celda)).length;
    faltan.push({ numeral: g.seccion, titulo: tituloDe(g.seccion), hoja: g.hoja, celda: c.celda, rango: c.rango, fila: c.fila, col: c.col, filaFin: c.filaFin, colFin: c.colFin, campos: g.campos.length, deFabrica });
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
    if (r.ok && typeof v === 'number' && aNumero(r.valor) === v) continue; // opción «0.80» guardada como 0.8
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
          : c.validacion.inferido && c.validacion.tipo === 'numero'
            ? `«${v}» es un texto, pero aquí va un número: la ficha calcula con esta celda (suma, resta o multiplica su valor).`
            : `«${v}» no cumple la regla de la celda: ${r.ok ? '' : r.motivo}.`,
    });
  }
  // Celdas de las tablas de los anexos con regla de número: un texto ahí rompe las cuentas de la fila.
  n = 0;
  for (const t of esquema.tablas.values()) {
    const fuera = new Set(t.ocultas ?? []);
    for (const col of t.columnas ?? []) {
      if (col.validacion?.tipo !== 'numero') continue;
      for (let f = t.filaIni; f <= t.filaFin && n < MAX_POR_TIPO; f++) {
        const celda = `${col.col}${f}`;
        if (fuera.has(f) || !lleno(t.hoja, celda) || formulaEnBase(t.hoja, celda)) continue;
        const v = valor(t.hoja, celda);
        if (typeof v === 'number' || validar(col, v).ok) continue;
        n++;
        agregar({
          tipo: 'valor',
          numeral: t.seccion ?? t.id,
          titulo: t.titulo ?? tituloDe(t.id),
          hoja: t.hoja,
          celda,
          rango: celda,
          fila: f,
          col: colNum(col.col),
          valor: v,
          mensaje: `«${v}» es un texto, pero en «${col.nombre ?? col.col}» va un número: la ficha calcula la fila con él.`,
        });
      }
    }
  }

  // 2b. Fórmulas con error que el formato en blanco no tenía.
  const seccionDeFila = (hoja, fila) => seccionEnFila(plantilla, hoja, fila);
  // Las hojas que no se llenan (cálculos intermedios, resúmenes) se leen solo si hay que seguir un error.
  const leer = async (h) => doc.hoja(h);
  const tablas = [...esquema.tablas.values()];
  const errorDe = new Map(); // "hoja!celda" con error → su observación (para colgarle los controles que rompe)
  const explicadas = new Set(); // celdas vacías de filas a medias que ya explican una fórmula con error
  const porRaiz = new Map(); // "hoja!celda" donde nace un error → su punto (los demás errores que salen de ahí van debajo)
  const textoCausa = new Map(); // "hoja!celda" con un texto donde va un número → el punto que lo explica
  let trazas = 0;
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
    let nuevos = 0;
    for (const g of grupos) {
      const s = seccionDeFila(hoja, g.fila);
      const n = g.filaFin - g.fila + 1;
      const rango = n > 1 ? `${g.celda}:${colLetras(g.col)}${g.filaFin}` : g.celda;
      const origen = await origenDeError(leer, hoja, g.celda);
      // Un error que nace en otra celda ya revisada (un texto en E830 que rompe E829, y E829 rompe R829,
      // U829…): no es un punto nuevo, va debajo del primero como su consecuencia.
      const raiz = origen?.en ? `${origen.en.hoja}!${origen.en.celda}` : null;
      const previo = raiz ? porRaiz.get(raiz) : null;
      if (previo) {
        const lugar = { hoja, celda: g.celda, fila: g.fila, col: g.col, valor: g.v };
        previo.consecuencias = [...(previo.consecuencias ?? []), lugar].slice(0, 12);
        previo.arrastra = (previo.arrastra ?? 0) + n;
        for (let f = g.fila; f <= g.filaFin; f++) errorDe.set(`${hoja}!${colLetras(g.col)}${f}`, previo);
        continue;
      }
      if (nuevos++ >= MAX_POR_TIPO) continue;
      // De qué celdas que llena el usuario depende (siguiendo las fórmulas reales) y cuál es la causa probable.
      const deps = trazas++ < MAX_TRAZAS ? dependenciasDeError({ doc, mapa, tablas, esquema, origen, hoja, celda: g.celda }) : null;
      const top = deps?.causa ?? null;
      if (top?.tabla) explicadas.add(`${top.hoja}!${top.celda}`);
      let porque = textoDeOrigen(origen, hoja, g.celda, top);
      if (n > 1 && porque.startsWith(': ')) porque = `: en la primera, ${porque.slice(2)}`;
      const item = {
        // Sin dato que falte (un divisor calculado que da 0) no hay nada que corregir: queda como aviso.
        nivel: origen?.tipo === 'cero' && origen.calculado && !top?.falta ? 'aviso' : 'error',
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
        mensaje: `${n > 1 ? `${n} fórmulas dan` : 'La fórmula da'} ${g.v}${porque || ': suele faltar un dato del que dependen.'}`,
        entradas: deps?.entradas ?? [],
        camino: deps?.camino ?? [],
      };
      errores.push(item);
      if (raiz) porRaiz.set(raiz, item);
      // El texto que lo causa está en una celda que llena el usuario: este punto ya lo explica (no se repite
      // como «valor que no cumple la regla»).
      if (origen?.tipo === 'texto' && origen.fuente?.ingreso) textoCausa.set(`${origen.fuente.hoja}!${origen.fuente.celda}`, item);
      for (let f = g.fila; f <= g.filaFin; f++) errorDe.set(`${hoja}!${colLetras(g.col)}${f}`, item);
    }
  }
  for (const item of porRaiz.values())
    if (item.arrastra) item.mensaje += ` Por eso también dan error otras ${item.arrastra} fórmula(s) que la usan.`;
  // Valores con texto donde va un número que ya explica una fórmula con error: se quedan solo en ese punto.
  for (let i = errores.length - 1; i >= 0; i--) {
    const e = errores[i];
    if (e.tipo === 'valor' && textoCausa.has(`${e.hoja}!${e.celda}`)) errores.splice(i, 1);
  }

  // 2b'. Filas de tablas a medio llenar: tienen datos, pero falta uno con el que el formato calcula la fila
  //      (área × costo unitario, cantidad × precio…; sale de las fórmulas del formato, ver mapa.calculan).
  //      La fila queda en 0 y puede dejar textos o errores en las hojas que la resumen.
  n = 0;
  for (const t of esquema.tablas.values()) {
    const cols = (t.columnas ?? []).map((c) => c.col);
    const necesarias = mapa.calculan?.(t.hoja, t.filaIni, cols) ?? [];
    if (!necesarias.length) continue;
    const fuera = new Set(t.ocultas ?? []);
    const vacio = (v) => v === undefined || v === null || String(v).trim() === '';
    for (let f = t.filaIni; f <= t.filaFin && n < MAX_POR_TIPO; f++) {
      if (fuera.has(f) || ocultas.get(t.hoja)?.oculta(f, colNum(cols[0]))) continue;
      if (!cols.some((c) => lleno(t.hoja, `${c}${f}`))) continue;
      const faltan = necesarias.filter((c) => vacio(valor(t.hoja, `${c}${f}`)));
      if (!faltan.length) continue;
      // Ya la explica una fórmula con error (su causa es esta misma celda vacía): no se repite.
      if (faltan.some((c) => explicadas.has(`${t.hoja}!${c}${f}`))) continue;
      n++;
      const etq = cols.map((c) => valor(t.hoja, `${c}${f}`)).find((v) => typeof v === 'string' && v.trim().length >= 3) ?? '';
      const nombres = faltan.map((c) => t.columnas.find((x) => x.col === c)?.nombre ?? c);
      const celda = `${faltan[0]}${f}`;
      agregar({
        tipo: 'fila',
        numeral: t.seccion ?? t.id,
        titulo: t.titulo ?? tituloDe(t.id),
        hoja: t.hoja,
        celda,
        rango: celda,
        fila: f,
        col: colNum(faltan[0]),
        valor: null,
        entradas: faltan.map((c) => ({ hoja: t.hoja, celda: `${c}${f}`, fila: f, col: colNum(c), nombre: t.columnas.find((x) => x.col === c)?.nombre ?? c, filaRotulo: etq ? String(etq).slice(0, 60) : null, valor: null, falta: true })),
        mensaje: `La fila ${f - t.filaIni + 1}${etq ? ` («${String(etq).slice(0, 50)}»)` : ''} está a medio llenar: falta ${nombres.map((x) => `«${x}»`).join(', ')} (${faltan.map((c) => `${c}${f}`).join(', ')}). El formato calcula la fila con ese dato: sin él queda en 0 y puede dar errores en otras partes de la ficha. Complétala o borra la fila.`,
      });
    }
  }

  // 2c. Controles del propio formato: celdas cuya fórmula escribe un aviso ("CORREGIR GG DE INFRA",
  //     "no coincide", "Eliminar 3 Aula(s)", "X" frente a "OK"…). Se reconocen solos, sin reglas escritas:
  //     el texto sale de un literal de la fórmula, suena a aviso y la ficha en blanco no lo muestra.
  for (const a of controlesDelFormato({ actuales, enBase, ocultas, hojas, alertas: cfg.alertas ?? [], prosa: cfg.prosa ?? [], mapa })) {
    // Un control que lee (directo o por otras celdas) una fórmula con error no puede cuadrar hasta que el
    // error se corrija: va debajo de ese error, como su consecuencia.
    const causa = errorDe.size ? errorSobre(a, actuales, errorDe) : null;
    if (causa) {
      const lugar = (x) => ({ hoja: x.hoja, celda: x.celda, fila: x.fila, col: x.col, valor: x.valor });
      const todas = [...(causa.consecuencias ?? []), lugar(a), ...(a.consecuencias ?? [])];
      causa.consecuencias = [...new Map(todas.map((x) => [`${x.hoja}!${x.celda}`, x])).values()].slice(0, 12);
      continue;
    }
    const s = seccionDeFila(a.hoja, a.fila);
    const n = a.filaFin - a.fila + 1 + (a.colFin - a.col);
    // Una «X» sola no dice nada: si tiene consecuencias, el titular es la más clara de ellas.
    const titular = /^x$/i.test(a.valor)
      ? ([...a.consecuencias].sort((x, y) => (GRAVE.test(y.valor) ? 1000 : 0) + y.valor.length - ((GRAVE.test(x.valor) ? 1000 : 0) + x.valor.length))[0]?.valor ?? null)
      : a.valor;
    // El formato deja justificar algunos avisos en un recuadro de abajo («se debe describir en el siguiente
    // recuadro la justificación de dicha variación», Anexo 2 Paso 4): si está escrito, queda como aviso.
    const just = justificacionDe(campos, a);
    const justificado = just && lleno(a.hoja, just.celda);
    const nota = !just
      ? ''
      : justificado
        ? ` Está justificado en ${just.celda}: «${String(valor(a.hoja, just.celda)).replace(/\s+/g, ' ').slice(0, 90)}».`
        : ` Si la diferencia es correcta, justifícala en ${just.celda} («${String(just.etiqueta ?? '').slice(0, 70)}»); si no, corrige los datos de los que depende.`;
    agregar({
      tipo: 'control',
      nivel: justificado ? 'aviso' : a.nivel,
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
      mensaje: `El formato marca ${titular ? `«${titular}»` : 'que no cuadra («X»)'}${n > 1 ? ` en ${n} celdas` : ''}${a.detalle ? `: ${a.detalle}` : ''}.${nota}`,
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
      const u = ubicar(r.ver ?? celda);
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
    } else if (r.tipo === 'rango') {
      for (const c of expandir(r.celdas)) {
        const v = valor(hoja, c);
        if (v === undefined || String(v).trim() === '') continue;
        const n = typeof v === 'number' ? v : Number(String(v).trim().replace(',', '.'));
        if (!Number.isFinite(n)) continue; // un texto donde va un número ya lo marca la regla de la celda
        if ((r.min === undefined || n >= r.min) && (r.max === undefined || n <= r.max)) continue;
        const texto = (r.texto ?? 'El valor {valor} está fuera de lo que admite el formato ({min} a {max}).').replace(
          /\{(valor|min|max)\}/g,
          (_, k) => String(k === 'valor' ? n : (r[k] ?? '')),
        );
        errores.push(item(c, texto, { valor: n }));
      }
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
  const resultado = {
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
  // Campos de ingreso exigidos que están vacíos ('hoja!celda' → numeral): con esto se comprueba lo que la IA
  // afirma que falta (análisis profundo). No viaja en el JSON de la revisión.
  Object.defineProperty(resultado, 'vacias', {
    value: new Map(campos.filter((c) => exigido(c.seccion) && !conValor(c.hoja, c.celda)).map((c) => [`${c.hoja}!${c.celda}`, String(c.seccion)])),
    enumerable: false,
  });
  return resultado;
}

// ---- Controles del formato (ver 2c).

/** Textos que un formato escribe cuando algo no cuadra. "X" solo cuenta si la fórmula también puede dar "OK". */
const ALERTA =
  /corregir|verificar|revis|no coincide|no cuadra|error|incorrect|inconsisten|diferencia|eliminar|incrementar|excede|supera|falta|debe|no procede|no es pertinente|adjuntar|insuficiente|(?<!no )existe duplicaci/i;
const GRAVE = /corregir|error|incorrect|no coincide|no cuadra|eliminar|incrementar|excede|supera|no procede|(?<!no )existe duplicaci|^x$/i;
const JUSTIFICA = /justificaci[oó]n/i;

/**
 * Campo de justificación de un aviso del formato: un recuadro de texto libre («Justificación de…», sin lista
 * ni número; no una pregunta «¿Se sustenta…?») en su hoja, a pocas filas por debajo (o en la misma fila).
 */
function justificacionDe(campos, a) {
  let mejor = null;
  for (const c of campos) {
    const rotulo = `${c.etiqueta ?? ''} ${c.columna ?? ''}`;
    if (c.hoja !== a.hoja || !c.celda || c.validacion || rotulo.includes('¿') || !JUSTIFICA.test(rotulo)) continue;
    const d = (c.fila ?? 0) - (a.filaFin ?? a.fila);
    if (d < 0 || d > 12) continue;
    if (!mejor || d < mejor.d) mejor = { d, ...c };
  }
  return mejor;
}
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

const esError = (v) => typeof v === 'string' && ERROR_FORMULA.test(v);
const esTexto = (v) => typeof v === 'string' && v.trim() !== '' && !esError(v) && Number.isNaN(Number(v));

/**
 * De dónde nace el error de una fórmula: se sube por las celdas con error que lee hasta la primera que lo
 * produce, y ahí se mira qué operando lo causa (un texto donde va un número, un divisor vacío o en 0). Si es
 * un texto, se sigue hasta quien lo pone: una celda que llena el usuario o una fórmula del formato.
 * @param {(hoja: string) => Promise<any>} leer
 */
async function origenDeError(leer, hoja, celda) {
  let h = hoja;
  let c = celda;
  const subida = []; // de la celda revisada hasta donde nace el error
  for (let i = 0; i < 12; i++) {
    const m = await leer(h);
    const f = m?.formula?.(c);
    if (!f) return null;
    const v = m.get(c);
    subida.push({ hoja: h, celda: c, valor: v ?? null });
    let sube = null;
    for (const [rh, rc] of precedentes(f, h)) {
      if (esError((await leer(rh))?.get(rc))) {
        sube = [rh, rc];
        break;
      }
    }
    if (sube) {
      [h, c] = sube;
      continue;
    }
    const en = { hoja: h, celda: c, subida };
    if (/^#VALUE!/.test(v))
      for (const [rh, rc] of operandos(f, h, '*/+-^')) {
        const x = (await leer(rh))?.get(rc);
        if (esTexto(x)) return { tipo: 'texto', en, celda: { hoja: rh, celda: rc }, valor: x, fuente: await fuenteDeTexto(leer, rh, rc, x) };
      }
    if (/^#DIV/.test(v))
      for (const [rh, rc] of operandos(f, h, '/')) {
        const x = (await leer(rh))?.get(rc);
        if (x === undefined || x === null || x === '' || x === 0) {
          // Un divisor que calcula el formato y da 0 con todos sus datos llenos (área existente = requerida):
          // no falta nada, es un caso que la fórmula no contempla.
          const fd = x === 0 ? (await leer(rh))?.formula?.(rc) : null;
          let calculado = null;
          if (fd) {
            const ops = [];
            for (const [ph, pc] of precedentes(fd, rh).slice(0, 4)) ops.push({ hoja: ph, celda: pc, valor: (await leer(ph))?.get(pc) ?? null });
            if (ops.length && ops.every((op) => typeof op.valor === 'number')) calculado = { formula: fd.replace(/^[+=]/, '').replace(/\$/g, ''), ops };
          }
          return { tipo: 'cero', en, celda: { hoja: rh, celda: rc }, calculado };
        }
      }
    // Promedio de un rango sin ningún número.
    const prom = /^#DIV/.test(v) ? /\bAVERAGE\s*\(\s*([^(),;]+)\s*\)/i.exec(f) : null;
    if (prom) {
      let hay = false;
      for (const [rh, rc] of precedentes(prom[1], h)) hay ||= typeof (await leer(rh))?.get(rc) === 'number';
      if (!hay) return { tipo: 'promedio', en, rango: prom[1].replace(/\$/g, '') };
    }
    return { tipo: 'otro', en };
  }
  return null;
}

/** Quién pone un texto en una celda: se siguen las celdas que solo copian a otra (=Hoja!K74). */
async function fuenteDeTexto(leer, hoja, celda, texto) {
  let h = hoja;
  let c = celda;
  const pasos = []; // del operando hasta la celda que pone el texto
  for (let i = 0; i < 10; i++) {
    const m = await leer(h);
    const f = m?.formula?.(c);
    pasos.push({ hoja: h, celda: c, valor: m?.get(c) ?? null });
    if (!f) return { hoja: h, celda: c, ingreso: true, rotulo: rotuloDeFila(m, c), pasos };
    const ps = precedentes(f, h);
    if (ps.length === 1 && /^[\s+=]*[^()*\/,;<>&^]+$/.test(f) && !f.includes('"')) {
      [h, c] = ps[0];
      continue;
    }
    const escribe = salidasDe(f).some((l) => l.trim() === String(texto).trim());
    return { hoja: h, celda: c, ingreso: false, escribe, condicion: escribe ? condicion(f).replace(/\s+/g, ' ').trim().slice(0, 80) : null, rotulo: rotuloDeFila(m, c), pasos };
  }
  return null;
}

/**
 * Celdas de ingreso de las que depende una fórmula con error, siguiendo sus fórmulas reales desde donde nace
 * el error (o desde quien pone el texto que la rompe), y el camino de la causa probable hasta la celda.
 *   entradas: si hay celdas vacías, esas (y las llenas de su misma fila); si no, las más cercanas.
 *   causa:    la primera vacía, o null.
 *   camino:   de la causa (o de donde nace el error) hasta la celda revisada, con sus valores.
 */
function dependenciasDeError({ doc, mapa, tablas, esquema, origen, hoja, celda }) {
  const o = origen;
  const subida = [...(o?.en?.subida ?? [{ hoja, celda, valor: doc.hoja(hoja)?.get(celda) ?? null }])].reverse(); // de donde nace a la celda
  let desde;
  let arriba; // tramo del camino desde la celda de partida de la traza hasta la celda revisada
  if (o?.tipo === 'texto' && o.fuente) {
    const pasos = [...(o.fuente.pasos ?? [])].reverse(); // de quien pone el texto al operando
    desde = o.fuente.ingreso ? [] : [[o.fuente.hoja, o.fuente.celda]];
    arriba = o.fuente.ingreso ? [...pasos, ...subida] : [...pasos.slice(1), ...subida];
  } else if (o?.tipo === 'cero') {
    desde = [[o.celda.hoja, o.celda.celda]];
    arriba = subida;
  } else if (o?.tipo === 'promedio') {
    desde = precedentes(o.rango, o.en.hoja);
    arriba = subida;
  } else {
    desde = [[o?.en?.hoja ?? hoja, o?.en?.celda ?? celda]];
    arriba = subida.slice(1);
  }
  const ingresoTexto = o?.tipo === 'texto' && o.fuente?.ingreso;
  let causas = [];
  let abajo = [];
  if (desde.length) {
    const traza = trazar({ libro: doc, ingreso: mapa.ingreso, tablas, desde });
    causas = causasProbables(traza, { ingreso: mapa.ingreso, tablas, libro: doc });
    if (causas[0]?.falta) abajo = camino(traza, `${causas[0].hoja}!${causas[0].celda}`);
    else if (o?.tipo === 'texto' && !o.fuente?.ingreso) abajo = camino(traza, `${o.fuente.hoja}!${o.fuente.celda}`);
  } else if (ingresoTexto) {
    const k = `${o.fuente.hoja}!${o.fuente.celda}`;
    const campo = mapa.ingreso.get(k);
    causas = [{ hoja: o.fuente.hoja, celda: o.fuente.celda, valor: o.valor, falta: false, nombre: campo?.columna ?? campo?.etiqueta ?? '', filaRotulo: o.fuente.rotulo || null, tabla: campo?.tabla ?? null, rango: 0, prof: 0 }];
  }
  const causa = causas[0]?.falta ? causas[0] : null;
  const filaDeCelda = (c) => Number(/(\d+)$/.exec(c)[1]);
  let elegidas;
  if (causa) {
    const faltan = causas.filter((c) => c.falta).slice(0, 4);
    const mismaFila = causa.tabla ? causas.filter((c) => !c.falta && c.tabla === causa.tabla && c.hoja === causa.hoja && filaDeCelda(c.celda) === filaDeCelda(causa.celda)).slice(0, 3) : [];
    elegidas = [...faltan, ...mismaFila];
  } else elegidas = causas.slice(0, 5);
  const entradas = elegidas.map((c) => {
    const p = partes(c.celda);
    return { hoja: c.hoja, celda: c.celda, fila: p?.fila, col: p?.col, nombre: c.nombre, filaRotulo: c.filaRotulo, valor: c.valor ?? null, falta: c.falta };
  });
  let ruta = [...abajo, ...arriba];
  ruta = ruta.filter((x, i) => i === 0 || `${x.hoja}!${x.celda}` !== `${ruta[i - 1].hoja}!${ruta[i - 1].celda}`);
  if (ruta.length < 2) ruta = [];
  if (ruta.length > MAX_CAMINO) ruta = [...ruta.slice(0, 5), { hoja: '', celda: '…', valor: null, mas: ruta.length - 11 }, ...ruta.slice(-6)];
  const enFicha = new Set(esquema.hojas);
  const camino_ = ruta.map((x) => {
    const p = x.celda !== '…' ? partes(x.celda) : null;
    return { ...x, fila: p?.fila, col: p?.col, enFicha: enFicha.has(x.hoja) };
  });
  return { causa: causa ?? (ingresoTexto ? causas[0] : null), entradas, camino: camino_ };
}

/** Nombre de la fila de una celda: el texto más cercano a su izquierda. */
function rotuloDeFila(m, celda) {
  const p = partes(celda);
  if (!m || !p) return '';
  for (let col = p.col - 1; col >= 1; col--) {
    const v = m.get(`${colLetras(col)}${p.fila}`);
    if (esTexto(v) && v.trim().length >= 3) return v.trim().replace(/\s+/g, ' ').slice(0, 60);
  }
  return '';
}

function textoDeOrigen(o, hoja, celda, causa = null) {
  const ref = (x) => `${x.hoja === hoja ? '' : `${x.hoja}!`}${x.celda}`;
  const falta = causa?.falta ? `«${causa.nombre || causa.celda}» en ${ref(causa)}${causa.filaRotulo ? ` (fila «${causa.filaRotulo}»)` : ''}` : null;
  if (!o || o.tipo === 'otro') return falta ? `: depende de ${falta}, que está vacía. Llena ese dato.` : '';
  const nace = o.en.hoja === hoja && o.en.celda === celda ? '' : ` (el error nace en ${ref(o.en)})`;
  if (o.tipo === 'promedio') return `${nace}: promedia ${o.rango}, que todavía no tiene ningún número. Llena esos datos.`;
  if (o.tipo === 'cero' && o.calculado && !falta)
    return `${nace}: divide entre ${ref(o.celda)} (=${o.calculado.formula}), que da 0 con los datos ingresados (${o.calculado.ops.map((x) => `${ref(x)} = ${cifra(x.valor)}`).join(', ')}). No falta ningún dato: la fórmula del formato no contempla este caso. Revisa que esos datos sean los correctos.`;
  if (o.tipo === 'cero')
    return `${nace}: divide entre ${ref(o.celda)}, que está vacía o en 0${falta && ref(causa) !== ref(o.celda) ? ` porque falta ${falta}` : ''}. Llena ese dato.`;
  let t = `${nace}: ${ref(o.celda)} vale «${String(o.valor).slice(0, 30)}» y la fórmula lo usa como número.`;
  const f = o.fuente;
  if (f) {
    const fila = f.rotulo ? `, fila «${f.rotulo}»` : '';
    if (f.ingreso) t += ` Ese texto está escrito en ${ref(f)}${fila}: ahí va un número.`;
    else if (f.escribe)
      t += ` Ese texto lo pone el propio formato en ${ref(f)}${fila}${f.condicion ? `, según su condición ${f.condicion}` : ''}${falta ? `, y lo pone porque falta ${falta}: sin ese dato la fila suma 0.` : ': suele ser que un dato de esa fila falta o quedó en 0.'}`;
  }
  return t;
}

/** Fórmula con error de la que depende un control (por las celdas que lee, hasta 6 pasos), o null. */
function errorSobre(a, actuales, errorDe) {
  const vistos = new Set();
  let nivel = [[a.hoja, a.celda]];
  for (let prof = 0; nivel.length && prof < 6 && vistos.size < 6000; prof++) {
    const sig = [];
    for (const [h, c] of nivel) {
      const k = `${h}!${c}`;
      if (vistos.has(k)) continue;
      vistos.add(k);
      if (errorDe.has(k)) return errorDe.get(k);
      const f = actuales.get(h)?.formula?.(c);
      if (!f) continue;
      const ps = precedentes(f, h);
      const malos = ps.filter(([ph, pc]) => errorDe.has(`${ph}!${pc}`));
      if (malos.length && leeElError(h, c, f, actuales)) return errorDe.get(`${malos[0][0]}!${malos[0][1]}`);
      // Lee la celda con error dentro de un rango, pero el error no le llega (SUMIF de otras filas): se sigue
      // por lo demás.
      sig.push(...(malos.length ? ps.filter(([ph, pc]) => !errorDe.has(`${ph}!${pc}`)) : ps));
    }
    nivel = sig;
  }
  return null;
}

/**
 * ¿El error que lee una fórmula cambia su resultado? Sí, si ella misma da error; si no (lo tapa un IFERROR o
 * no entra en la suma), se recalcula con las celdas con error en 0: si sale lo mismo que tiene guardado, el
 * error no le afecta. Ante la duda (función que no se sabe calcular) se da por afectada.
 */
function leeElError(hoja, celda, f, actuales) {
  const v = actuales.get(hoja)?.get(celda);
  if (esError(v)) return true;
  try {
    const r = evaluarFormula(f, hoja, (h, c) => {
      const x = actuales.get(h)?.get(c);
      return esError(x) ? 0 : x;
    });
    if (typeof r === 'number' && typeof v === 'number') return Math.abs(r - v) > 0.005;
    return String(r ?? '') !== String(v ?? '');
  } catch {
    return true;
  }
}

const cifra = (v) =>
  typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : `«${String(v).slice(0, 40)}»`;

/**
 * Celdas con fórmula cuyo valor guardado es un aviso del formato. Las celdas seguidas con el mismo aviso
 * van juntas, y si un aviso solo repite otro (su condición lee la celda del otro) queda el más claro.
 * @returns {{ hoja, celda, rango, fila, col, filaFin, colFin, valor, nivel, detalle }[]}
 */
export function controlesDelFormato({ actuales, enBase, ocultas, hojas, alertas = [], prosa = [], mapa = null }) {
  const redacta = enProsa(prosa); // párrafos que arma el formato: no son avisos
  // Palabras de aviso propias de una ficha (plantilla.json → revision.alertas), además de las de siempre.
  const propias = alertas.length ? new RegExp(alertas.join('|'), 'i') : null;
  const avisos = new Map(); // "hoja!celda" → aviso
  for (const hoja of hojas) {
    const m = actuales.get(hoja);
    if (!m?.formula) continue;
    for (const celda of m.formulas) {
      const v = m.get(celda);
      const f = m.formula(celda);
      if (typeof v !== 'string' || !f || redacta(hoja, celda)) continue;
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
    // Una celda que la condición lee dos veces (IF(F282="";"";IF(F282<=F283…))) se nombra una vez.
    return [...new Set(partesTxt)].join(' · ');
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
  const out = [];
  for (const n of mapa.nodos.values()) {
    if (!esDecisiva(n) || !n.hijos.length || !visible(n)) continue;
    if (n.padres.some((p) => esDecisiva(mapa.nodos.get(p)))) continue; // no es el comienzo de la cadena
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
