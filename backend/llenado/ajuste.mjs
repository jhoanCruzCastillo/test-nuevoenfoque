// Ajuste de un control del formato que no cuadra (botón "Ajustar" de la revisión). Todo en código, sin IA:
// se lee la condición del control ("K766=T766", "G289=SUM(I289:O289)", "R829-T829=0"…), se calculan sus
// dos lados con los valores guardados y se decide qué se puede proponer:
//
//   directo:  un lado es una celda de ingreso → se propone ponerle el valor del otro lado (exacto).
//   probar:   la diferencia es de céntimos (redondeo) y los dos lados son fórmulas → no hay un valor exacto
//             que calcular sin recalcular el libro; se proponen las celdas de ingreso de las que dependen,
//             con valores a probar (±0.01, ±0.02). El navegador prueba en la ficha abierta, guarda y mira si
//             el control pasa a OK; si ninguno sirve, deja el valor original.
//   ninguno:  la diferencia no es de redondeo y ningún lado es una celda de ingreso: lo decide el formulador.
//             Si la diferencia es un monto que un lado suma y el otro no (diagnostico.mjs), se explica y se
//             propone un texto para justificarlo.
//
// Con la plantilla, cada propuesta se comprueba con las fórmulas de la ficha (impacto.mjs → efectos): un
// redondeo que cuadra sin romper otro control pasa a "directo", y la IA sabe qué más mueve cada celda.
// No escribe nada: devuelve la propuesta.
import { leerHojas } from '../xlsx-celdas.mjs';
import { diagnosticarControl, explicarPendientes } from './diagnostico.mjs';
import { avisa, contextoDe, efectos } from './impacto.mjs';
import { condicion } from './revision.mjs';
import { validar } from './valores.mjs';

const MAX_REDONDEO = 0.05; // diferencia que se trata como redondeo (soles)
const MAX_CANDIDATOS = 3;
const MAX_CELDAS_RASTREO = 8000;

const colNum = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const colLetras = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};
const REF = /(?:(?:'((?:[^']|'')+)'|([A-Za-z_][\w.]*))!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?(?![\w(])/g;
const sinTextos = (f) => f.replace(/"(?:[^"]|"")*"/g, '""');

/** Celdas que lee una fórmula, con los rangos expandidos: [hoja, celda][]. */
function precedentes(f, hoja) {
  const out = [];
  for (const m of sinTextos(f).matchAll(REF)) {
    const h = m[1]?.replace(/''/g, "'") ?? m[2] ?? hoja;
    if (!m[5]) {
      out.push([h, `${m[3]}${m[4]}`]);
      continue;
    }
    const [c1, c2] = [colNum(m[3]), colNum(m[5])].sort((a, b) => a - b);
    const [f1, f2] = [Number(m[4]), Number(m[6])].sort((a, b) => a - b);
    if ((c2 - c1 + 1) * (f2 - f1 + 1) > 2000) continue; // columnas enteras y similares: no se siguen
    for (let r = f1; r <= f2; r++) for (let c = c1; c <= c2; c++) out.push([h, `${colLetras(c)}${r}`]);
  }
  return out;
}

/** Parte una condición en sus dos lados: "A=B", "A-B=0" → ["A", "B"]. null si no es una igualdad. */
function lados(cond) {
  const s = sinTextos(cond);
  let nivel = 0;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === '(') nivel++;
    else if (ch === ')') nivel--;
    else if (ch === '=' && nivel === 0 && !'<>!'.includes(s[i - 1] ?? '') && s[i + 1] !== '=') {
      let a = cond.slice(0, i).trim();
      let b = cond.slice(i + 1).trim();
      // "R829-T829=0" → R829 frente a T829.
      if (/^0+(\.0+)?$/.test(b)) {
        const resta = /^(.+?)\s*-\s*([^-+]+)$/.exec(a);
        if (resta) [a, b] = [resta[1].trim(), resta[2].trim()];
      }
      return [a, b];
    }
  }
  return null;
}

/**
 * Valor de una expresión sencilla con los valores guardados: referencias, números, SUM/SUMA de rangos,
 * ROUND/REDONDEAR y + - * / ( ). null si trae algo más (no se adivina).
 */
function evaluar(expr, hoja, valor) {
  let s = expr.trim().replace(/^\+/, '');
  const num = (h, c) => {
    const v = valor(h, c);
    return typeof v === 'number' ? v : v === undefined || v === '' ? 0 : NaN;
  };
  s = s.replace(/\b(?:SUM|SUMA)\s*\(([^()]*)\)/gi, (_, args) => {
    let t = 0;
    for (const [h, c] of precedentes(args, hoja)) t += num(h, c);
    return `(${t})`;
  });
  s = s.replace(REF, (m, h1, h2, c, f, c2) => (c2 ? 'NaN' : `(${num(h1?.replace(/''/g, "'") ?? h2 ?? hoja, `${c}${f}`)})`));
  s = s.replace(/\b(?:ROUND|REDONDEAR)\s*\(/gi, 'R(');
  if (!/^[\d.eE+\-*/(),\sR]*$/.test(s) || /NaN/.test(s)) return null;
  try {
    const r = new Function('R', `"use strict"; return (${s});`)((x, n) => Math.round(x * 10 ** n) / 10 ** n);
    return typeof r === 'number' && Number.isFinite(r) ? r : null;
  } catch {
    return null;
  }
}

/**
 * La igualdad que decide un control. Se sigue la cadena de avisos: "IF(FICHA!U766="OK",…)" lleva a U766,
 * cuya condición es "K766=T766". → { hoja, celda, izq, der } o null.
 */
function comparacion(formula, hoja, celda) {
  let h = hoja;
  let c = celda;
  for (let paso = 0; paso < 5; paso++) {
    const f = formula(h, c);
    if (!f) return null;
    const l = lados(condicion(f));
    if (!l) return null;
    const literal = l.find((x) => /^".*"$/.test(x));
    const otro = l.find((x) => x !== literal);
    if (!(literal && otro)) return { hoja: h, celda: c, izq: l[0], der: l[1] };
    const m = [...sinTextos(otro).matchAll(REF)];
    if (m.length !== 1 || m[0][5]) return null;
    h = m[0][1]?.replace(/''/g, "'") ?? m[0][2] ?? h;
    c = `${m[0][3]}${m[0][4]}`;
  }
  return null;
}

/** Lo que provoca un cambio, en pocas palabras: "U766 «Total…» y R746 pasan a OK". */
function resumenEfecto(e) {
  const nombres = (xs) => xs.map((x) => `${x.celda}${x.rotulo ? ` «${x.rotulo.slice(0, 50)}»` : ''}`).join(', ');
  const out = [];
  if (e.arregla.length) out.push(`deja de avisar ${nombres(e.arregla)}`);
  if (e.rompe.length) out.push(`OJO: empieza a avisar ${nombres(e.rompe)}`);
  if (e.cambia.length) out.push(`cambia ${e.cambia.map((x) => `${x.celda} a «${String(x.despues).slice(0, 60)}»`).join(', ')}`);
  return out.join('; ');
}

/** Efecto de un cambio para la pantalla: celdas que arregla y que rompe, y si no se pudo comprobar. */
const efectoPublico = (e) => ({
  arregla: e.arregla.map((x) => ({ hoja: x.hoja, celda: x.celda, rotulo: x.rotulo })),
  rompe: e.rompe.map((x) => ({ hoja: x.hoja, celda: x.celda, rotulo: x.rotulo })),
  cambia: e.cambia.map((x) => ({ hoja: x.hoja, celda: x.celda, rotulo: x.rotulo, despues: x.despues })),
  dudoso: e.dudoso,
});

/**
 * @param {{ plantilla?: any, esquema: import('./esquema.mjs').Esquema, ruta: string, hoja: string, celda: string }} p
 *   hoja/celda: la celda del control (la que muestra el aviso). Con la plantilla, cada propuesta se comprueba
 *   con las fórmulas de la ficha (impacto.mjs): qué controles arregla y cuáles rompería.
 */
export async function proponerAjuste({ plantilla = null, esquema, ruta, hoja, celda }) {
  const actuales = await leerHojas(ruta, esquema.hojas);
  const ctx = plantilla ? await contextoDe({ plantilla, esquema, ruta }) : null;
  const valor = (h, c) => actuales.get(h)?.get(c);
  const formula = (h, c) => actuales.get(h)?.formula?.(c);
  const alerta = valor(hoja, celda);
  // Celdas de ingreso de la ficha (las que el usuario llena), con su nombre.
  const ingreso = new Map([...esquema.porId.values()].filter((c) => c.celda).map((c) => [`${c.hoja ?? esquema.hoja}!${c.celda}`, c]));

  const par = comparacion(formula, hoja, celda);
  if (!par) return { tipo: 'ninguno', motivo: 'No se pudo leer qué compara este control del formato.' };

  const a = evaluar(par.izq, par.hoja, valor);
  const b = evaluar(par.der, par.hoja, valor);
  const desc = (lado) => lado.replace(/\$/g, '');
  if (a === null || b === null)
    return { tipo: 'ninguno', motivo: `El control compara ${desc(par.izq)} con ${desc(par.der)}; revisa los datos de los que dependen.` };
  const dif = Math.round((a - b) * 100) / 100;
  if (Math.abs(a - b) < 1e-9) return { tipo: 'ninguno', motivo: 'Con los valores guardados el control ya cuadra: guarda la ficha y vuelve a revisar.' };

  // directo: un lado es una sola celda de ingreso (sin fórmula).
  for (const [lado, otroValor] of [
    [par.izq, b],
    [par.der, a],
  ]) {
    const m = /^\+?\$?([A-Z]{1,3})\$?(\d+)$/.exec(lado.trim());
    if (!m) continue;
    const celdaLado = `${m[1]}${m[2]}`;
    const k = `${par.hoja}!${celdaLado}`;
    if (formula(par.hoja, celdaLado) || !ingreso.has(k)) continue;
    const campo = ingreso.get(k);
    const nuevo = Math.round(otroValor * 100) / 100;
    const e = ctx ? efectos(ctx, new Map([[k, nuevo]])) : null;
    const efecto = e && !e.dudoso ? resumenEfecto(e) : '';
    return {
      tipo: 'directo',
      hoja: par.hoja,
      celda: celdaLado,
      nombre: campo.etiqueta ?? campo.nombre ?? '',
      actual: valor(par.hoja, celdaLado) ?? null,
      valor: nuevo,
      motivo: `${celdaLado} (${valor(par.hoja, celdaLado) ?? 'vacía'}) debe ser igual a ${desc(lado === par.izq ? par.der : par.izq)} = ${nuevo}.${efecto ? ` Con ese valor: ${efecto}.` : ''}`,
      ...(e ? { efecto: efectoPublico(e) } : {}),
    };
  }

  // probar: diferencia de céntimos entre dos fórmulas → celdas de ingreso de las que dependen.
  if (Math.abs(dif) <= MAX_REDONDEO) {
    const hallados = new Map(); // "hoja!celda" → { profundidad, lados }
    // Recorrido por niveles (lo más cercano primero), por separado para cada lado de la comparación.
    for (const [lado, expr] of [
      ['izq', par.izq],
      ['der', par.der],
    ]) {
      const vistos = new Set();
      let nivel = precedentes(expr, par.hoja);
      for (let prof = 1; nivel.length && prof <= 20 && vistos.size < MAX_CELDAS_RASTREO; prof++) {
        const siguiente = [];
        for (const [hh, cc] of nivel) {
          const k = `${hh}!${cc}`;
          if (vistos.has(k)) continue;
          vistos.add(k);
          const f = formula(hh, cc);
          if (f) {
            siguiente.push(...precedentes(f, hh));
            continue;
          }
          const v = valor(hh, cc);
          // Montos de ingreso (no tasas ni cantidades pequeñas): son los que admiten un ajuste de céntimos. Una
          // celda de ajuste del formato («Corrección por redondeo», que una fórmula suma) va primero, aunque
          // esté vacía: es la que el formato pide llenar con la diferencia.
          const deAjuste = ingreso.get(k)?.ajuste && (v === undefined || v === null || v === '' || typeof v === 'number');
          if (deAjuste || (ingreso.has(k) && typeof v === 'number' && Math.abs(v) >= 100)) {
            const x = hallados.get(k) ?? { hoja: hh, celda: cc, actual: typeof v === 'number' ? v : 0, profundidad: deAjuste ? 0 : prof, lados: new Set() };
            x.profundidad = Math.min(x.profundidad, deAjuste ? 0 : prof);
            x.lados.add(lado);
            hallados.set(k, x);
          }
        }
        nivel = siguiente;
      }
    }
    // Primero las más cercanas al control (las que el control usa más directamente) y, a igual distancia,
    // las que solo mueven un lado de la comparación.
    const candidatos = [...hallados.values()]
      .sort((x, y) => x.profundidad - y.profundidad || x.lados.size - y.lados.size)
      .slice(0, MAX_CANDIDATOS)
      .map((x) => {
        const campo = ingreso.get(`${x.hoja}!${x.celda}`);
        const r = (n) => Math.round(n * 100) / 100;
        return {
          hoja: x.hoja,
          celda: x.celda,
          nombre: campo?.etiqueta ?? campo?.nombre ?? '',
          actual: x.actual,
          pruebas: [r(x.actual - 0.01), r(x.actual + 0.01), r(x.actual - 0.02), r(x.actual + 0.02)],
        };
      });
    // Con las fórmulas de la ficha se busca la prueba que hace cuadrar el control sin romper otro: si la
    // hay, se propone tal cual (ya no hace falta probar en la ficha abierta).
    if (ctx)
      for (const c of candidatos)
        for (const v of c.pruebas) {
          const e = efectos(ctx, new Map([[`${c.hoja}!${c.celda}`, v]]));
          if (e.dudoso || e.rompe.length || !e.arregla.some((x) => x.hoja === hoja && x.celda === celda)) continue;
          return {
            tipo: 'directo',
            hoja: c.hoja,
            celda: c.celda,
            nombre: c.nombre,
            actual: c.actual,
            valor: v,
            motivo: `${desc(par.izq)} y ${desc(par.der)} difieren en ${Math.abs(dif).toFixed(2)} por redondeo. Comprobado con las fórmulas de la ficha: con ${c.celda} = ${v.toLocaleString('es-PE')} ${resumenEfecto(e)}, sin romper otro control.`,
            efecto: efectoPublico(e),
          };
        }
    // Una corrección por redondeo puede mover otro total que lee al primero (el de contingencias lee el de
    // infraestructura): se busca la otra celda de ajuste que lo vuelve a cuadrar, comprobado con las fórmulas.
    // Se propone la primera y se dice cuál sigue; al aplicarla, la revisión propone la segunda por sí sola.
    if (ctx) {
      const deAjuste = [...ingreso.entries()].filter(([, c]) => c.ajuste);
      const arreglaEste = (e) => e.arregla.some((x) => x.hoja === hoja && x.celda === celda);
      for (const c of candidatos.filter((x) => ingreso.get(`${x.hoja}!${x.celda}`)?.ajuste))
        for (const v of c.pruebas) {
          const k1 = `${c.hoja}!${c.celda}`;
          const e = efectos(ctx, new Map([[k1, v]]));
          if (e.dudoso || !e.rompe.length || !arreglaEste(e)) continue;
          let segundo = null;
          for (const [k2, c2] of deAjuste) {
            if (k2 === k1 || segundo) continue;
            const h2 = c2.hoja ?? esquema.hoja;
            const actual2 = valor(h2, c2.celda);
            const base = typeof actual2 === 'number' ? actual2 : 0;
            for (const d of [0.01, -0.01, 0.02, -0.02]) {
              const v2 = Math.round((base + d) * 100) / 100;
              const e2 = efectos(ctx, new Map([[k1, v], [k2, v2]]));
              if (!e2.dudoso && !e2.rompe.length && arreglaEste(e2)) {
                segundo = { hoja: h2, celda: c2.celda, nombre: c2.etiqueta ?? '', valor: v2, efecto: e2 };
                break;
              }
            }
          }
          if (!segundo) continue;
          const n = (x) => x.toLocaleString('es-PE');
          return {
            tipo: 'directo',
            hoja: c.hoja,
            celda: c.celda,
            nombre: c.nombre,
            actual: c.actual,
            valor: v,
            motivo: `${desc(par.izq)} y ${desc(par.der)} difieren en ${Math.abs(dif).toFixed(2)} por redondeo. Con ${c.celda} = ${n(v)} deja de avisar ${celda}, pero ${e.rompe.length > 1 ? `${e.rompe.map((x) => x.celda).join(', ')} pasan` : `${e.rompe[0].celda} pasa`} a avisar por un céntimo: después pon ${segundo.celda} = ${n(segundo.valor)} («${segundo.nombre}»). Comprobado con las fórmulas de la ficha: con los dos, ${resumenEfecto(segundo.efecto)}, sin romper otro control.`,
            efecto: efectoPublico(e),
            luego: [{ hoja: segundo.hoja, celda: segundo.celda, nombre: segundo.nombre, valor: segundo.valor }],
          };
        }
    }
    if (candidatos.length)
      return {
        tipo: 'probar',
        control: { hoja, celda, alerta: alerta ?? null },
        diferencia: dif,
        candidatos,
        motivo: `${desc(par.izq)} = ${a.toLocaleString('es-PE')} y ${desc(par.der)} = ${b.toLocaleString('es-PE')}: difieren en ${Math.abs(dif).toFixed(2)} por redondeo.`,
      };
  }
  if (Math.abs(dif) <= MAX_REDONDEO)
    return {
      tipo: 'ninguno',
      motivo: `${desc(par.izq)} = ${a.toLocaleString('es-PE')} y ${desc(par.der)} = ${b.toLocaleString('es-PE')}: difieren en ${Math.abs(dif).toFixed(2)} por redondeo, pero no hay un monto de ingreso del que dependan para ajustarlo; ajusta en un céntimo uno de los montos que suman.`,
    };
  const constante = (x) => /^-?[\d.]+$/.test(x.trim());
  // Ningún dato lo arregla: se busca qué monto explica la diferencia (un lado lo suma y el otro no).
  // Si no, qué celdas vacías faltan para que cuadre.
  if (ctx) {
    const d = constante(par.der) ? null : diagnosticarControl({ ctx, comparar: (h, c) => comparacion(formula, h, c), par, hoja, celda, a, b });
    if (d) return { tipo: 'ninguno', ...d };
    const p = explicarPendientes({ ctx, par, a, b, constante: constante(par.der) });
    if (p) return { tipo: 'ninguno', ...p };
  }
  return {
    tipo: 'ninguno',
    motivo: constante(par.der)
      ? `${desc(par.izq)} = ${a.toLocaleString('es-PE')} y debería ser ${b.toLocaleString('es-PE')}: revisa los datos de los que depende.`
      : `${desc(par.izq)} = ${a.toLocaleString('es-PE')} y ${desc(par.der)} = ${b.toLocaleString('es-PE')} (diferencia ${Math.abs(dif).toLocaleString('es-PE')}): no es un redondeo, revisa los datos de los que dependen.`,
  };
}

// ---------------------------------------------------------------- propuesta con IA

const SISTEMA_IA = [
  'Eres un formulador experto de fichas técnicas de proyectos de inversión pública del Perú (Invierte.pe).',
  'Ayudas a corregir un control de la ficha que no cuadra. Respondes solo con un objeto JSON válido, sin texto antes ni después.',
].join('\n');
const MAX_NODOS = 90;
const MAX_INGRESO = 60;

const fmt = (v) => (typeof v === 'number' ? Math.round(v * 100) / 100 : v === undefined || v === '' ? 'vacía' : `«${String(v).slice(0, 80)}»`);

/**
 * Propuesta de la IA para un control que no cuadra: explica por qué y propone cambios en celdas de ingreso,
 * con su razón. Se le da el camino de fórmulas desde el control hasta las celdas que llena el usuario, con
 * sus valores y rótulos, y lo que dicen los documentos para esas celdas. Cada cambio se valida contra la
 * regla de su celda; los que no son celdas de ingreso se descartan. Con la plantilla, la IA sabe qué otros
 * controles mueve cada celda y cada propuesta se comprueba con las fórmulas (qué arregla y qué rompería).
 * No escribe nada.
 * @param {{ plantilla?, esquema, ruta, hoja, celda, mensaje?: string, proveedor, modelo?, ficha: string,
 *   documentos?: Map<string, { valor, archivo, cita }[]> }} p   documentos: id de campo → valores de los archivos
 */
export async function ajusteConIA({ plantilla = null, esquema, ruta, hoja, celda, mensaje = '', proveedor, modelo, ficha, documentos = new Map() }) {
  const actuales = await leerHojas(ruta, esquema.hojas);
  const ctx = plantilla ? await contextoDe({ plantilla, esquema, ruta }) : null;
  /** Otros controles y decisiones que mueve una celda de ingreso, con su estado (para que la IA no rompa otros). */
  const mueve = (k) => {
    if (!ctx) return '';
    const otros = [...ctx.mapa.alcance(k).keys()]
      .filter((x) => x !== `${hoja}!${celda}`)
      .map((x) => ctx.mapa.nodos.get(x))
      .filter((n) => n && ctx.visible(n))
      .slice(0, 4)
      .map((n) => {
        const v = ctx.guardado(n.hoja, n.celda);
        return `${n.hoja === hoja ? '' : `${n.hoja}!`}${n.celda} (${avisa(v) ? 'no cuadra' : 'ok'})`;
      });
    return otros.length ? ` | también mueve: ${otros.join(', ')}` : '';
  };
  const valor = (h, c) => actuales.get(h)?.get(c);
  const formula = (h, c) => actuales.get(h)?.formula?.(c);
  const ingreso = new Map([...esquema.porId.values()].filter((c) => c.celda).map((c) => [`${c.hoja ?? esquema.hoja}!${c.celda}`, c]));
  // Rótulo de una celda calculada: el texto más cercano a su izquierda en la misma fila.
  const rotulo = (h, c) => {
    const m = /^([A-Z]+)(\d+)$/.exec(c);
    if (!m) return '';
    for (let col = colNum(m[1]) - 1; col >= 1; col--) {
      const v = valor(h, `${colLetras(col)}${m[2]}`);
      if (typeof v === 'string' && v.trim().length >= 3 && !/^[-xX✓]$/.test(v.trim())) return v.trim().slice(0, 90);
    }
    return '';
  };

  const par = comparacion(formula, hoja, celda);
  const raices = par ? [...precedentes(par.izq, par.hoja), ...precedentes(par.der, par.hoja)] : precedentes(formula(hoja, celda) ?? '', hoja);
  const nodos = [];
  const ingresos = [];
  const vistos = new Set();
  let nivel = raices.map(([h, c]) => [h, c, 1]);
  while (nivel.length && vistos.size < 6000) {
    const sig = [];
    for (const [h, c, prof] of nivel) {
      const k = `${h}!${c}`;
      if (vistos.has(k)) continue;
      vistos.add(k);
      const f = formula(h, c);
      const v = valor(h, c);
      if (f) {
        if (prof <= 4 && nodos.length < MAX_NODOS && v !== undefined && v !== 0 && v !== '')
          nodos.push(`${k} = ${fmt(v)} | =${f.slice(0, 160)}${rotulo(h, c) ? ` | ${rotulo(h, c)}` : ''}`);
        if (prof < 16) for (const [h2, c2] of precedentes(f, h)) sig.push([h2, c2, prof + 1]);
      } else if (ingreso.has(k) && ingresos.length < MAX_INGRESO) {
        const campo = ingreso.get(k);
        const docs = (documentos.get(campo.id) ?? []).slice(0, 3).map((d) => `${fmt(d.valor)} en ${d.archivo}${d.cita ? ` («${String(d.cita).slice(0, 80)}»)` : ''}`);
        ingresos.push({ campo, linea: `${campo.id} | ${campo.etiqueta ?? ''}${campo.fila_texto ? ` (fila: ${campo.fila_texto})` : ''} | actual: ${fmt(v)}${docs.length ? ` | documentos: ${docs.join('; ')}` : ''}${mueve(k)}` });
      }
    }
    nivel = sig;
  }
  if (!ingresos.length) return { explicacion: 'Este control no depende de celdas que se llenen a mano: no hay nada que proponer.', propuestas: [] };

  const prompt = [
    `Ficha: ${ficha}. El formato marca «${valor(hoja, celda) ?? ''}» en ${hoja}!${celda}${mensaje ? ` (${mensaje})` : ''}.`,
    `Fórmula del control: =${formula(hoja, celda) ?? '—'}`,
    par ? `Compara ${par.hoja}!${par.izq} (= ${fmt(evaluar(par.izq, par.hoja, valor) ?? undefined)}) con ${par.der} (= ${fmt(evaluar(par.der, par.hoja, valor) ?? undefined)}).` : '',
    '',
    'Celdas calculadas de las que depende (celda = valor | fórmula | rótulo de la fila):',
    ...nodos,
    '',
    'Celdas de ingreso (las que llena el usuario) de las que depende: id | qué es | valor actual | lo que dicen los documentos | otros controles que también mueve:',
    ...ingresos.map((x) => x.linea),
    '',
    'Explica por qué no cuadra y qué hay que cambiar para que cuadre. Propón cambios SOLO en celdas de ingreso de la lista, con el id tal cual.',
    ...(ctx ? ['Una celda que "también mueve" otros controles en "ok" puede descuadrarlos: prefiere cambios que no rompan lo que hoy cuadra y, si no hay otra opción, dilo en la explicación. Cada propuesta se comprobará con las fórmulas de la ficha.'] : []),
    'Usa los valores de los documentos cuando existan. No inventes montos: si el valor correcto no se puede saber con lo que hay, no lo propongas y dilo en la explicación (qué tendría que revisar o completar el formulador).',
    'Responde con este JSON: {"explicacion": "<2 a 5 oraciones claras, para el formulador>", "propuestas": [{"celda": "<id de la lista>", "valor": <número o texto>, "razon": "<por qué este valor, 1-2 oraciones>"}]}',
  ]
    .filter((x) => x !== '')
    .join('\n');

  const texto = await proveedor.completar({ sistema: SISTEMA_IA, contexto: '', mensajes: [{ rol: 'usuario', texto: prompt }], modelo });
  const i = texto.indexOf('{');
  const j = texto.lastIndexOf('}');
  if (i < 0 || j < i) throw new Error('la IA no devolvió una propuesta');
  const r = JSON.parse(texto.slice(i, j + 1).replace(/[\u0000-\u001f]+/g, ' '));
  const permitidos = new Map(ingresos.map((x) => [x.campo.id.toUpperCase(), x.campo]));
  const propuestas = [];
  for (const p of Array.isArray(r.propuestas) ? r.propuestas : []) {
    const campo = permitidos.get(String(p?.celda ?? '').trim().toUpperCase());
    if (!campo) continue;
    const v = validar(campo, p.valor);
    if (!v.ok) continue;
    const h = campo.hoja ?? esquema.hoja;
    const prop = { hoja: h, celda: campo.celda, nombre: campo.etiqueta ?? '', actual: valor(h, campo.celda) ?? null, valor: v.valor, razon: String(p.razon ?? '').slice(0, 400) };
    // Comprobación con las fórmulas de la ficha: qué arregla y qué rompería este cambio solo.
    if (ctx) prop.efecto = efectoPublico(efectos(ctx, new Map([[`${h}!${campo.celda}`, v.valor]])));
    propuestas.push(prop);
  }
  // Y todos juntos (lo que hace "Aplicar todo").
  const conjunto = ctx && propuestas.length > 1 ? efectoPublico(efectos(ctx, new Map(propuestas.map((p) => [`${p.hoja}!${p.celda}`, p.valor])))) : null;
  return { explicacion: String(r.explicacion ?? '').slice(0, 1500), propuestas, ...(conjunto ? { conjunto } : {}) };
}
