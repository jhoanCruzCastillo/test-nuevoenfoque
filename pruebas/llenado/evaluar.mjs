// Prueba de punta a punta del llenado con IA: sube los archivos de un caso a una ficha nueva, espera el análisis
// y compara lo que propone la herramienta con lo esperado del caso (esperado.json, junto a los archivos).
//
//   node pruebas/llenado/evaluar.mjs pruebas/fte-salud/caso-chulucanas            ficha nueva, sube y evalúa
//   node pruebas/llenado/evaluar.mjs <caso> --proyecto <id>                        evalúa una ficha que ya existe
//   node pruebas/llenado/evaluar.mjs <caso> --proyecto <id> --reanalizar 03,07     vuelve a analizar esos archivos
//   node pruebas/llenado/evaluar.mjs <caso> --proyecto <id> --final                lo escrito en la ficha + revisión
//   node pruebas/llenado/evaluar.mjs <caso> --copiar-de <id>                       ficha nueva con los archivos ya
//                                                                                   analizados de otra (sin IA)
//
// Opciones: --base http://127.0.0.1:5183 · --todo (vuelve a analizar todos) · --detalle (lista también lo que
// la herramienta propone y el caso no verifica) · --sin-espera. El código de acceso sale de ACCESS_CODE (.env).
// El informe completo queda en storage/logs/pruebas/<caso>-<fecha>.json. Gasta IA solo al subir o reanalizar.
//
// esperado.json:
//   { "plantilla": "fte-ebr",
//     "celdas":     { "<id del campo>": <valor> },        id como en la propuesta: "H100", "A2!F25", "G!E12";
//                                                         valor exacto, "*" (cualquiera), {"~": "contiene"} o lista
//     "conflictos": { "<id>": [<valor>, <valor>] },        deben salir como conflicto, con esas opciones
//     "vacias":     ["<id>", …],                           no deben proponerse (el caso no trae el dato)
//     "prohibidos": { "<id>": <valor o lista> },           ese valor está mal (una deducción sin respaldo)
//     "tablas":     { "<id de tabla>": [{ "<col>": <valor> }, …] },   filas en cualquier orden
//     "controles":  { "<id del control>": <total del documento> },
//     "final":      { "<id>": <valor> } }                  celdas con fórmula: se miran con --final
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { clave, iguales } from '../../backend/llenado/valores.mjs';
import { abrirLibro } from '../../backend/xlsx-celdas.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const args = process.argv.slice(2);
const opt = (n) => {
  const i = args.indexOf(`--${n}`);
  return i < 0 ? undefined : args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true;
};
const caso = args.find((a) => !a.startsWith('--') && fs.existsSync(path.join(a, 'esperado.json')));
if (!caso) {
  console.error('Uso: node pruebas/llenado/evaluar.mjs <carpeta del caso con esperado.json> [--proyecto id] [--reanalizar 03,07] [--todo] [--final] [--detalle]');
  process.exit(2);
}
const esperado = JSON.parse(fs.readFileSync(path.join(caso, 'esperado.json'), 'utf8'));
const nombreCaso = path.basename(path.resolve(caso));
const BASE = opt('base') ?? 'http://127.0.0.1:5183';

function envDe(clave) {
  if (process.env[clave]) return process.env[clave];
  const env = path.join(ROOT, '.env');
  if (!fs.existsSync(env)) return '';
  const m = new RegExp(`^${clave}=(.*)$`, 'm').exec(fs.readFileSync(env, 'utf8'));
  return m ? m[1].trim().replace(/^["']|["']$/g, '') : '';
}
const STORAGE = path.resolve(ROOT, envDe('STORAGE_DIR') || 'storage');

// ---------------------------------------------------------------- API
let cookie = '';
async function api(ruta, { metodo = 'GET', json, form } = {}) {
  const r = await fetch(BASE + ruta, {
    method: metodo,
    headers: { ...(cookie ? { cookie } : {}), ...(json ? { 'content-type': 'application/json' } : {}) },
    body: json ? JSON.stringify(json) : form,
  });
  const galleta = r.headers.get('set-cookie');
  if (galleta) cookie = galleta.split(';')[0];
  const cuerpo = await r.text();
  if (!r.ok) throw new Error(`${metodo} ${ruta}: ${r.status} ${cuerpo.slice(0, 200)}`);
  return cuerpo ? JSON.parse(cuerpo) : null;
}
async function entrar() {
  const codigo = envDe('ACCESS_CODE');
  if (codigo) await api('/api/acceso', { metodo: 'POST', json: { codigo } });
}
const dormir = (ms) => new Promise((r) => setTimeout(r, ms));

/** Gasto de IA anotado por el servidor desde `desde` (storage/logs/ia.jsonl). Cuenta todo lo que se usó. */
function gastoDesde(desde) {
  const archivo = path.join(STORAGE, 'logs/ia.jsonl');
  if (!fs.existsSync(archivo)) return { usd: 0, llamadas: 0 };
  let usd = 0;
  let llamadas = 0;
  for (const l of fs.readFileSync(archivo, 'utf8').split('\n')) {
    if (!l) continue;
    const d = JSON.parse(l);
    if (d.t >= desde) (usd += d.usd), llamadas++;
  }
  return { usd, llamadas };
}

const ARCHIVOS_DEL_CASO = (f) => !/^(LEEME|esperado)/i.test(f) && !f.startsWith('.') && fs.statSync(path.join(caso, f)).isFile();

async function crearYSubir(plantilla) {
  const nombre = `PRUEBA ${nombreCaso} ${new Date().toISOString().slice(0, 16).replace('T', ' ')}`;
  const f = await api('/api/files', { metodo: 'POST', json: { plantilla, nombre } });
  const id = f.id ?? f.file?.id;
  console.log(`Ficha nueva «${nombre}» (${id})`);
  for (const archivo of fs.readdirSync(caso).filter(ARCHIVOS_DEL_CASO).sort()) {
    const form = new FormData();
    form.append('file', await fs.openAsBlob(path.join(caso, archivo)), archivo);
    await api(`/api/files/${id}/adjuntos`, { metodo: 'POST', form });
    console.log(`  subido ${archivo}`);
  }
  return id;
}

/**
 * Ficha nueva con los archivos YA ANALIZADOS de otra ficha (copia la carpeta de adjuntos, sin IA): sirve para
 * probar cambios de la propuesta o de la revisión sin volver a gastar en el análisis.
 */
async function crearCopiando(plantilla, desde) {
  const nombre = `PRUEBA ${nombreCaso} (copia de ${desde}) ${new Date().toISOString().slice(0, 16).replace('T', ' ')}`;
  const f = await api('/api/files', { metodo: 'POST', json: { plantilla, nombre } });
  const id = f.id ?? f.file?.id;
  const origen = path.join(STORAGE, 'adjuntos', desde);
  if (!fs.existsSync(path.join(origen, 'index.json'))) throw new Error(`la ficha ${desde} no tiene archivos`);
  fs.cpSync(origen, path.join(STORAGE, 'adjuntos', id), { recursive: true });
  console.log(`Ficha nueva «${nombre}» (${id}) con los archivos analizados de ${desde}`);
  return id;
}

async function adjuntosDe(id) {
  return (await api(`/api/files/${id}/adjuntos`)).adjuntos;
}

/** Espera a que todos los archivos estén leídos y analizados (o con error). */
async function esperarAnalisis(id, maxMin = 40) {
  const fin = Date.now() + maxMin * 60_000;
  let ultimo = '';
  while (Date.now() < fin) {
    const lista = await adjuntosDe(id);
    const pendientes = lista.filter(
      (a) => !['listo', 'error'].includes(a.estado) || (a.estado === 'listo' && !['listo', 'error', 'sin-plantilla'].includes(a.analisis?.estado)),
    );
    const linea = `${lista.length - pendientes.length}/${lista.length} archivos analizados`;
    if (linea !== ultimo) console.log(`  ${linea}`), (ultimo = linea);
    if (!pendientes.length) return lista;
    await dormir(5000);
  }
  throw new Error('el análisis no terminó a tiempo');
}

// ---------------------------------------------------------------- comparación
const corto = (v, n = 70) => {
  const s = typeof v === 'string' ? v.replace(/\s+/g, ' ') : (JSON.stringify(v) ?? String(v)); // undefined: «undefined»
  return s.length > n ? `${s.slice(0, n - 1)}…` : s;
};
const fuenteDe = (o) => {
  const f = o?.fuentes?.[0];
  return f ? `${f.nombre?.slice(0, 28)}${f.pagina ? ` p${f.pagina}` : ''}: «${corto(f.cita ?? '', 60)}»` : '';
};
/** Valor esperado: exacto (con la comparación de la app), "*" (cualquiera no vacío), {"~": texto} o lista de opciones. */
const lleno = (a) => a !== undefined && a !== null && String(a).trim() !== '';
const igual = (a, b) => {
  if (Array.isArray(b)) return b.some((x) => igual(a, x));
  if (b === '*') return lleno(a);
  if (b && typeof b === 'object' && '~' in b) return lleno(a) && clave(a).includes(clave(b['~']));
  return lleno(a) && iguales(a, b);
};

function compararTablas(esp, campos) {
  // Filas propuestas: { tabla → filaTabla → { col → valor } }
  const propuestas = new Map();
  for (const c of campos) {
    if (!c.tabla) continue;
    const col = c.celda.replace(/\d+$/, '');
    if (!propuestas.has(c.tabla)) propuestas.set(c.tabla, new Map());
    const filas = propuestas.get(c.tabla);
    if (!filas.has(c.filaTabla)) filas.set(c.filaTabla, {});
    filas.get(c.filaTabla)[col] = c.opciones[0]?.valor;
  }
  const out = [];
  for (const [tabla, filasEsp] of Object.entries(esp ?? {})) {
    const filas = [...(propuestas.get(tabla) ?? new Map()).entries()];
    const usadas = new Set();
    for (const fe of filasEsp) {
      let mejor = null;
      for (const [n, fp] of filas) {
        if (usadas.has(n)) continue;
        const bien = Object.entries(fe).filter(([k, v]) => fp[k] !== undefined && igual(fp[k], v)).length;
        if (!mejor || bien > mejor.bien) mejor = { n, fp, bien };
      }
      const total = Object.keys(fe).length;
      if (!mejor || mejor.bien === 0) {
        out.push({ tabla, estado: 'FALTA', esperado: fe });
        continue;
      }
      usadas.add(mejor.n);
      const mal = Object.entries(fe)
        .filter(([k, v]) => !(mejor.fp[k] !== undefined && igual(mejor.fp[k], v)))
        .map(([k, v]) => ({ col: k, esperado: v, propuesto: mejor.fp[k] ?? null }));
      out.push({ tabla, estado: mal.length ? 'PARCIAL' : 'OK', fila: mejor.n, bien: mejor.bien, total, mal, esperado: fe });
    }
    for (const [n, fp] of filas) if (!usadas.has(n)) out.push({ tabla, estado: 'DE MÁS', fila: n, propuesto: fp });
  }
  return out;
}

async function valoresDeFicha(id, plantilla) {
  const dir = path.join(STORAGE, 'files');
  const archivo = fs.readdirSync(dir).find((n) => n.startsWith(`${id}.`));
  if (!archivo) throw new Error(`no está el Excel de la ficha ${id}`);
  const ruta = path.join(dir, archivo);
  const libro = await abrirLibro(ruta);
  // El formato en blanco: lo que trae una celda antes de llenar (un 0 de ejemplo, p. ej.).
  const base = plantilla.rutaBase ? await abrirLibro(plantilla.rutaBase) : null;
  const hojaDe = new Map(plantilla.camposGuia.map((c) => [c.id, c.hoja]));
  const prefijos = new Map(plantilla.anexos.hojas.map((h) => [h.codigo, h.hoja]));
  const ubicar = (cid, de = libro) => {
    const [pre, celda] = cid.includes('!') ? cid.split('!') : [null, cid];
    const hoja = hojaDe.get(cid) ?? (pre ? prefijos.get(pre) : plantilla.manifiesto.hojaPrincipal);
    return [de?.hoja(hoja), celda];
  };
  const valor = (cid) => {
    const [m, celda] = ubicar(cid);
    return m ? m.get(celda) : undefined;
  };
  // Una celda con fórmula la calcula el formato (un subtotal en 0, p. ej.): no es algo que se haya llenado.
  valor.esFormula = (cid) => {
    const [m, celda] = ubicar(cid);
    return !!m?.formula?.(celda);
  };
  valor.enBlanco = (cid) => {
    const [m, celda] = ubicar(cid, base);
    return m ? m.get(celda) : undefined;
  };
  return valor;
}

function evaluarPropuesta(prop, valorActual) {
  const porId = new Map(prop.campos.map((c) => [c.id, c]));
  const r = { ok: [], ya: [], conflictoBien: [], conflictoMal: [], mal: [], falta: [], falsos: [], sinVerificar: [] };
  const verificados = new Set();
  for (const [id, v] of Object.entries(esperado.celdas ?? {})) {
    verificados.add(id);
    const c = porId.get(id);
    const conflictoEsperado = esperado.conflictos?.[id];
    if (c) {
      const primero = c.opciones[0]?.valor;
      const item = { id, nombre: c.nombre, esperado: v, propuesto: primero, fuente: fuenteDe(c.opciones[0]), opciones: c.opciones.map((o) => o.valor) };
      if (igual(primero, v)) r.ok.push(item);
      else if (c.opciones.some((o) => igual(o.valor, v))) (conflictoEsperado ? r.conflictoBien : r.conflictoMal).push(item);
      else r.mal.push(item);
    } else {
      const actual = valorActual(id);
      if (actual !== undefined && igual(actual, v)) r.ya.push({ id, esperado: v });
      else r.falta.push({ id, esperado: v, actual: actual ?? null });
    }
  }
  for (const [id, opciones] of Object.entries(esperado.conflictos ?? {})) {
    verificados.add(id);
    if (id in (esperado.celdas ?? {})) continue;
    const c = porId.get(id);
    const item = { id, nombre: c?.nombre, esperado: opciones, opciones: c?.opciones.map((o) => o.valor) ?? [] };
    // Las fechas del cronograma siguen a un dato maestro: el conflicto (el escenario) se elige ahí.
    const marcado = c && (c.conflicto || (c.sigue && porId.get(c.sigue)?.conflicto));
    if (marcado && opciones.every((x) => c.opciones.some((o) => igual(o.valor, x)))) r.conflictoBien.push(item);
    else r.conflictoMal.push(item);
  }
  for (const [id, malos] of Object.entries(esperado.prohibidos ?? {})) {
    verificados.add(id);
    const c = porId.get(id);
    if (c && igual(c.opciones[0]?.valor, malos)) r.falsos.push({ id, nombre: c.nombre, propuesto: c.opciones[0]?.valor, fuente: fuenteDe(c.opciones[0]) });
  }
  for (const id of esperado.vacias ?? []) {
    verificados.add(id);
    const c = porId.get(id);
    // «-» en una casilla X / - es «no marcado»: equivale a dejarla vacía.
    if (c && !(c.opciones.length === 1 && String(c.opciones[0].valor).trim() === '-'))
      r.falsos.push({ id, nombre: c.nombre, propuesto: c.opciones[0]?.valor, fuente: fuenteDe(c.opciones[0]) });
  }
  const tablas = new Set(Object.keys(esperado.tablas ?? {}));
  for (const c of prop.campos) {
    if (verificados.has(c.id) || (c.tabla && tablas.has(c.tabla)) || c.virtual) continue;
    r.sinVerificar.push({ id: c.id, nombre: c.nombre, propuesto: c.opciones[0]?.valor, fuente: fuenteDe(c.opciones[0]), conflicto: c.conflicto });
  }
  r.tablas = compararTablas(esperado.tablas, prop.campos);
  r.controles = (prop.cuadres ?? []).map((k) => ({
    id: k.id,
    estado: k.estado,
    documento: k.documento,
    ficha: k.ficha,
    esperado: esperado.controles?.[k.id],
    bienLeido: esperado.controles?.[k.id] === undefined ? null : igual(k.documento, esperado.controles[k.id]),
  }));
  return r;
}

function imprimir(r, prop, gasto, detalle) {
  const n = Object.keys(esperado.celdas ?? {}).length;
  const bien = r.ok.length + r.ya.length;
  const filasT = r.tablas.filter((t) => t.estado !== 'DE MÁS');
  console.log(`\nPropuesta: ${prop.resumen.propuestos} campos (${prop.resumen.nuevos} nuevos, ${prop.resumen.distintos} distintos, ${prop.resumen.conflictos} con conflicto)`);
  console.log(
    `Celdas esperadas: ${n} · bien ${bien} (${n ? Math.round((100 * bien) / n) : 0} %; ${r.ya.length} ya estaban) · conflicto bien marcado ${r.conflictoBien.length} · ` +
      `MAL ${r.mal.length} · conflicto con la opción mala primero ${r.conflictoMal.length} · FALTAN ${r.falta.length} · FALSOS ${r.falsos.length}`,
  );
  if (filasT.length)
    console.log(
      `Filas de tablas: ${filasT.filter((t) => t.estado === 'OK').length}/${filasT.length} completas · parciales ${filasT.filter((t) => t.estado === 'PARCIAL').length} · ` +
        `faltan ${filasT.filter((t) => t.estado === 'FALTA').length} · de más ${r.tablas.filter((t) => t.estado === 'DE MÁS').length}`,
    );
  for (const k of r.controles)
    console.log(`Control ${k.id}: ${k.estado} (documento ${k.documento ?? '—'}, ficha ${k.ficha ?? '—'})${k.bienLeido === false ? ` · ESPERADO ${k.esperado}` : ''}`);
  console.log(`Sin verificar (propuestos que el caso no anota): ${r.sinVerificar.length}`);
  if (gasto) console.log(`Gasto de IA desde el inicio: US$ ${gasto.usd.toFixed(4)} en ${gasto.llamadas} llamadas`);
  const lista = (titulo, items, f) => {
    if (!items.length) return;
    console.log(`\n-- ${titulo} (${items.length})`);
    for (const x of items) console.log(`  ${f(x)}`);
  };
  lista('MAL', r.mal, (x) => `${x.id.padEnd(9)} ${corto(x.nombre, 55)} · esperado ${corto(x.esperado, 40)} · propuesto ${corto(x.propuesto, 40)} · ${x.fuente}`);
  lista('CONFLICTO CON LA OPCIÓN MALA PRIMERO', r.conflictoMal, (x) => `${x.id.padEnd(9)} ${corto(x.nombre, 55)} · esperado ${corto(x.esperado, 40)} · opciones ${corto(x.opciones, 60)}`);
  lista('FALTAN', r.falta, (x) => `${x.id.padEnd(9)} esperado ${corto(x.esperado, 50)}${x.actual !== null ? ` · en la ficha ${corto(x.actual, 30)}` : ''}`);
  lista('FALSOS (el caso no trae el dato)', r.falsos, (x) => `${x.id.padEnd(9)} ${corto(x.nombre, 55)} · propuesto ${corto(x.propuesto, 40)} · ${x.fuente}`);
  lista(
    'TABLAS',
    r.tablas.filter((t) => t.estado !== 'OK'),
    (t) =>
      t.estado === 'FALTA'
        ? `${t.tabla} FALTA ${corto(t.esperado, 90)}`
        : t.estado === 'DE MÁS'
          ? `${t.tabla} DE MÁS fila ${t.fila}: ${corto(t.propuesto, 90)}`
          : `${t.tabla} fila ${t.fila} PARCIAL ${t.bien}/${t.total}: ${t.mal.map((m) => `${m.col} esperado ${corto(m.esperado, 25)} propuesto ${corto(m.propuesto, 25)}`).join('; ')}`,
  );
  if (detalle) lista('SIN VERIFICAR', r.sinVerificar, (x) => `${x.id.padEnd(9)} ${corto(x.nombre, 60)} = ${corto(x.propuesto, 50)}${x.conflicto ? ' [conflicto]' : ''} · ${x.fuente}`);
}

/** Después de llenar: lo que quedó escrito en la ficha (también las fórmulas, con "final") y la revisión. */
async function evaluarFinal(id, valorActual) {
  const r = { bien: [], mal: [] };
  for (const [cid, v] of Object.entries({ ...(esperado.celdas ?? {}), ...(esperado.final ?? {}) })) {
    const actual = valorActual(cid);
    (actual !== undefined && igual(actual, v) ? r.bien : r.mal).push({ id: cid, esperado: v, actual: actual ?? null });
  }
  for (const cid of esperado.vacias ?? []) {
    const actual = valorActual(cid);
    // «-» en una casilla X / - es «no marcado», una fórmula la calcula el formato y lo que ya traía el formato en
    // blanco (un 0 de ejemplo) no lo escribió el llenado: las tres cuentan como vacías.
    if (actual === undefined || String(actual).trim() === '' || String(actual).trim() === '-' || valorActual.esFormula(cid)) continue;
    const enBlanco = valorActual.enBlanco(cid);
    if (enBlanco !== undefined && enBlanco !== null && igual(actual, enBlanco)) continue;
    r.mal.push({ id: cid, esperado: '(vacía)', actual });
  }
  const rev = await api(`/api/files/${id}/llenado/revision`);
  console.log(`\nFicha: ${r.bien.length} celdas bien, ${r.mal.length} distintas de lo esperado`);
  for (const x of r.mal) console.log(`  ${x.id.padEnd(9)} esperado ${corto(x.esperado, 45)} · en la ficha ${corto(x.actual, 45)}`);
  console.log(`\nRevisión: ${rev.resumen.llenos}/${rev.resumen.campos} campos llenos · faltan ${rev.resumen.faltan} numerales · errores ${rev.resumen.errores} · avisos ${rev.resumen.avisos}`);
  for (const f of rev.faltan) console.log(`  falta  ${f.numeral} ${corto(f.titulo, 60)} (${f.celda})`);
  for (const e of rev.errores) console.log(`  ${e.nivel.padEnd(6)} ${e.numeral ?? ''} ${e.celda ?? ''}: ${corto(e.mensaje, 150)}`);
  return { ...r, revision: { resumen: rev.resumen, faltan: rev.faltan, errores: rev.errores } };
}

// ---------------------------------------------------------------- principal
const t0 = new Date().toISOString();
await entrar();
const log = console.log;
console.log = () => {};
const registro = Registro.cargar(path.join(ROOT, 'conocimiento'));
console.log = log;
const plantilla = registro.get(esperado.plantilla);
if (!plantilla) throw new Error(`plantilla desconocida: ${esperado.plantilla}`);

let id = opt('proyecto');
if (id === true || opt('copiar-de') === true) throw new Error('falta el id después de --proyecto / --copiar-de');
if (opt('copiar-de')) id = await crearCopiando(plantilla.id, opt('copiar-de'));
else if (!id) id = await crearYSubir(plantilla.id);
else console.log(`Ficha ${id}`);

const reanalizar = opt('reanalizar');
if (reanalizar || opt('todo')) {
  const lista = await adjuntosDe(id);
  const quiere = reanalizar === true || !reanalizar ? null : String(reanalizar).split(',').map((s) => s.trim());
  for (const a of lista) {
    if (quiere && !quiere.some((q) => a.nombre.startsWith(q) || a.id === q)) continue;
    await api(`/api/files/${id}/adjuntos/${a.id}/analizar`, { metodo: 'POST' });
    console.log(`  reanalizando ${a.nombre}`);
  }
  await dormir(3000);
}
if (!opt('sin-espera')) {
  const lista = await esperarAnalisis(id);
  for (const a of lista.filter((x) => x.estado === 'error' || x.analisis?.estado === 'error'))
    console.log(`  ERROR en ${a.nombre}: ${a.error ?? a.analisis?.error ?? ''}`);
}

const valorActual = await valoresDeFicha(id, plantilla);
const informe = { caso: nombreCaso, proyecto: id, fecha: t0 };
if (opt('final')) {
  informe.final = await evaluarFinal(id, valorActual);
} else {
  const prop = await api(`/api/files/${id}/llenado`);
  const r = evaluarPropuesta(prop, valorActual);
  const gasto = gastoDesde(t0);
  imprimir(r, prop, reanalizar || opt('todo') || !opt('proyecto') ? gasto : null, !!opt('detalle'));
  Object.assign(informe, { resumen: prop.resumen, avisos: prop.avisos, sinDatos: prop.sinDatos, gasto, ...r });
}
const dir = path.join(STORAGE, 'logs/pruebas');
fs.mkdirSync(dir, { recursive: true });
const salida = path.join(dir, `${nombreCaso}-${t0.replace(/[:.]/g, '-')}.json`);
fs.writeFileSync(salida, JSON.stringify(informe, null, 1));
console.log(`\nInforme: ${path.relative(ROOT, salida)} · proyecto ${id}`);
