// Servidor único de la app: Angular (estático) + API + WOPI + proxy a Collabora.
// Mismo comando en todos lados: `node backend/server.mjs` (local, Railway y Rise).
// Valores por defecto = valores de Rise. Railway / local los sobrescriben por variable.
import http from 'node:http';
import crypto from 'node:crypto';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import { pipeline } from 'node:stream/promises';
import { promisify } from 'node:util';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import Busboy from 'busboy';
import httpProxy from 'http-proxy';
import { initSheetPassword, lockFormulas } from './xlsx-lock.mjs';
import { mostrarFilasEn } from './xlsx-filas.mjs';
import { ponerFormulasEn } from './xlsx-formulas.mjs';
import { restaurarBordes } from './xlsx-bordes.mjs';
import { readJsonBody, sendJson } from './http.mjs';
import { crearAcceso } from './acceso.mjs';
import { crearPf } from './pf.mjs';
import { crearProveedor, registrarUsoEn } from './ia.mjs';
import { Registro } from './conocimiento/registro.mjs';
import { rutasPlantillas } from './rutas/plantillas.mjs';
import { Adjuntos } from './adjuntos.mjs';
import { rutasAdjuntos } from './rutas/adjuntos.mjs';
import { rutasLlenado } from './rutas/llenado.mjs';
import { Analizador } from './llenado/analizador.mjs';
import { esquemaListo } from './llenado/tipos.mjs';
import { impactoDeCampo, textoDeImpacto } from './llenado/impacto.mjs';
import { Origenes7A, fichasCon7A, llenar7A } from './formato7a.mjs';
import { datosDeFicha, esFichaTecnica, origenDe, reconocerFicha } from './ficha-origen.mjs';
import { textoDeLibro } from './xlsx-texto.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const env = process.env;

const HOST = env.HOST || '::';
const PORT = Number(env.PORT) || 5183;
const STORAGE_DIR = path.resolve(ROOT, env.STORAGE_DIR || './storage');
const COLLABORA_URL = (env.COLLABORA_URL || 'http://127.0.0.1:9980').replace(/\/+$/, '');
const WOPI_BASE = (env.WOPI_BASE || 'http://127.0.0.1:5183').replace(/\/+$/, '');
const MAX_MB = Number(env.MAX_MB) || 50;
const TOKEN_TTL_HOURS = Number(env.TOKEN_TTL_HOURS) || 10;
// Interfaz de Collabora (ui_defaults). Tema claro, barra compacta y sin panel lateral: menos mensajes por
// clic entre servidor y navegador, que es lo que más se nota con latencia alta.
const COLLABORA_UI_DEFAULTS = env.COLLABORA_UI_DEFAULTS ?? 'UIMode=compact;SavedUIState=false;SpreadsheetSidebar=false;UITheme=light';
const FRONTEND_DIR = path.resolve(ROOT, env.FRONTEND_DIR || 'frontend/dist/frontend/browser');
const CONOCIMIENTO_DIR = path.resolve(ROOT, env.CONOCIMIENTO_DIR || 'conocimiento');

const FILES_DIR = path.join(STORAGE_DIR, 'files');
const ADJUNTOS_DIR = path.join(STORAGE_DIR, 'adjuntos');
// Copia de cada archivo tal como se subió: de ahí salen sus bordes originales (ver xlsx-bordes.mjs).
const ORIGINALES_DIR = path.join(STORAGE_DIR, 'originales');
const INDEX_PATH = path.join(STORAGE_DIR, 'index.json');
// Lo que la plataforma escribió en cada Formato 7A y su resumen (ver formato7a.mjs).
const origenes = new Origenes7A(path.join(STORAGE_DIR, 'origen7a'));
const FMT_7A = 'fmt-7a';
const SECRET_PATH = path.join(STORAGE_DIR, '.secret');

const ALLOWED_EXT = new Set(['xlsx', 'xlsm', 'xls', 'ods']);
const CONVERT_EXT = new Set(['xls', 'ods']); // se convierten a .xlsx al subir (Collabora)
const COLLABORA_PREFIXES = ['/browser/', '/cool/', '/hosting/'];

// ---------------------------------------------------------------- almacenamiento

fs.mkdirSync(FILES_DIR, { recursive: true });

function loadSecret() {
  if (env.TOKEN_SECRET) return env.TOKEN_SECRET;
  try {
    return fs.readFileSync(SECRET_PATH, 'utf8').trim();
  } catch {
    const s = crypto.randomBytes(32).toString('hex');
    fs.writeFileSync(SECRET_PATH, s, { mode: 0o600 });
    return s;
  }
}
const SECRET = loadSecret();
// Código de acceso compartido (vacío = sin código). Ver acceso.mjs.
const acceso = crearAcceso({ codigo: env.ACCESS_CODE, secreto: SECRET, dias: Number(env.ACCESS_DIAS) || 30 });
// Integración con ProyectaFácil (plantillas D1): secreto compartido con su backend. Ver pf.mjs.
const pf = crearPf({ secreto: env.PF_SECRET });
// Contraseña de protección de hojas. Vacía = aleatoria: nadie puede quitar la protección
// desde el editor (las fórmulas quedan bloqueadas siempre).
initSheetPassword(env.SHEET_PASSWORD || '');

/** @type {{files: Array<{id:string,name:string,ext:string,size:number,created:string,modified:string,version:number}>}} */
let index = { files: [] };
try {
  index = JSON.parse(fs.readFileSync(INDEX_PATH, 'utf8'));
  if (!Array.isArray(index.files)) index = { files: [] };
} catch {
  /* índice nuevo */
}

// Escrituras serializadas: una a la vez, y SIGTERM espera a que terminen.
let writeChain = Promise.resolve();
function persistIndex() {
  writeChain = writeChain
    .then(async () => {
      const tmp = INDEX_PATH + '.tmp';
      await fsp.writeFile(tmp, JSON.stringify(index, null, 2));
      await fsp.rename(tmp, INDEX_PATH);
    })
    .catch((e) => console.error('[index] error al guardar:', e));
  return writeChain;
}

const findFile = (id) => index.files.find((f) => f.id === id);
const filePath = (f) => path.join(FILES_DIR, `${f.id}.${f.ext}`);
const newId = () => crypto.randomBytes(12).toString('base64url');

// ---------------------------------------------------------------- tokens WOPI

function signToken(payload) {
  const body = Buffer.from(JSON.stringify(payload)).toString('base64url');
  const mac = crypto.createHmac('sha256', SECRET).update(body).digest('base64url');
  return `${body}.${mac}`;
}

function verifyToken(token, fileId) {
  if (typeof token !== 'string') return null;
  const [body, mac] = token.split('.');
  if (!body || !mac) return null;
  const expected = crypto.createHmac('sha256', SECRET).update(body).digest('base64url');
  const a = Buffer.from(mac);
  const b = Buffer.from(expected);
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
  try {
    const p = JSON.parse(Buffer.from(body, 'base64url').toString());
    if (p.f !== fileId || Date.now() > p.e) return null;
    return p;
  } catch {
    return null;
  }
}

// ---------------------------------------------------------------- discovery de Collabora

let discovery = { at: 0, actions: new Map() };

async function getDiscovery(force = false) {
  if (!force && discovery.actions.size && Date.now() - discovery.at < 5 * 60_000) return discovery;
  const res = await fetch(`${COLLABORA_URL}/hosting/discovery`, { signal: AbortSignal.timeout(5000) });
  if (!res.ok) throw new Error(`discovery HTTP ${res.status}`);
  const xml = await res.text();
  const actions = new Map();
  for (const m of xml.matchAll(/<action\b[^>]*>/g)) {
    const tag = m[0];
    const ext = /\bext="([^"]*)"/.exec(tag)?.[1];
    const name = /\bname="([^"]*)"/.exec(tag)?.[1];
    const urlsrc = /\burlsrc="([^"]*)"/.exec(tag)?.[1];
    if (!ext || !urlsrc) continue;
    const key = `${ext}:${name}`;
    if (!actions.has(key)) {
      // Solo la ruta: el navegador entra por esta misma app (proxy), nunca directo a Collabora.
      const u = new URL(urlsrc.replace(/&amp;/g, '&'));
      actions.set(key, u.pathname + u.search);
    }
  }
  discovery = { at: Date.now(), actions };
  return discovery;
}

// ---- Espacio en disco ----
// Collabora no abre documentos (ni guarda bien) con el disco casi lleno: corta la conexión y el navegador
// muestra un mensaje de «proxy mal configurado» que confunde. Se revisa antes con la misma regla que aplica
// Collabora para avisar con un mensaje claro. Con el shim de disco (COLLABORA_DISK_SHIM=1, Rise) solo bloquea
// con 1 GB libre o menos; sin el shim, con menos de 5 GB y menos del 5 % libre.
const DISCO_DIR = env.COLLABORA_CHILD_ROOTS || STORAGE_DIR;
const GB = 2 ** 30;
const MSG_DISCO =
  'El servidor se quedó sin espacio en disco, por eso el editor no puede abrir ni guardar la ficha. No es un problema de tu ficha ni de tu conexión, y lo que ya guardaste está a salvo. Avisa al administrador de la plataforma para que libere espacio y luego pulsa «Reintentar».';

async function discoLleno() {
  try {
    const s = await fsp.statfs(DISCO_DIR);
    const libre = s.bavail * s.bsize;
    const total = s.blocks * s.bsize;
    return env.COLLABORA_DISK_SHIM === '1' ? libre <= GB : libre < 5 * GB && libre < total * 0.05;
  } catch {
    return false; // sin dato no se avisa nada (sin falsos positivos)
  }
}

async function collaboraOk() {
  try {
    await getDiscovery();
    return true;
  } catch {
    return false;
  }
}

const publicFile = (f) => ({
  id: f.id,
  name: f.name,
  size: f.size,
  created: f.created,
  modified: f.modified,
  plantilla: f.plantilla ?? null, // tipo de ficha reconocido (conocimiento/plantillas/<id>)
});

function sanitizeName(name) {
  const base = path.basename(String(name || '')).replace(/[\u0000-\u001f<>:"/\\|?*]+/g, '_').trim();
  return base.slice(0, 200) || 'archivo';
}

// ---------------------------------------------------------------- bloqueo de fórmulas

// Convierte .xls/.ods a .xlsx con Collabora (mismo servicio que ya existe en todos los entornos).
async function convertToXlsx(src, dest) {
  const fd = new FormData();
  fd.append('data', await fs.openAsBlob(src), path.basename(src));
  const res = await fetch(`${COLLABORA_URL}/cool/convert-to/xlsx`, {
    method: 'POST',
    body: fd,
    signal: AbortSignal.timeout(120_000),
  });
  if (!res.ok) throw new Error(`conversión a .xlsx falló (HTTP ${res.status})`);
  await pipeline(res.body, fs.createWriteStream(dest));
}

// Trabajos que reescriben el archivo (bloqueo, bordes): uno a la vez por archivo, en orden.
const trabajosArchivo = new Map();
function enCola(f, fn) {
  const previo = trabajosArchivo.get(f.id) ?? Promise.resolve();
  const job = previo.catch(() => {}).then(fn);
  const fin = job.catch(() => {});
  trabajosArchivo.set(f.id, fin);
  fin.then(() => trabajosArchivo.get(f.id) === fin && trabajosArchivo.delete(f.id));
  return job;
}
/**
 * Antes de entregar el archivo: espera los trabajos pendientes y, si esta versión todavía no tiene sus bordes
 * originales (fichas guardadas antes de esta regla), los restaura.
 */
function sinTrabajos(f) {
  if (f.bordesVersion !== f.version) restaurarBordesDe(f);
  return trabajosArchivo.get(f.id) ?? Promise.resolve();
}

const rutaOriginal = (f) => path.join(ORIGINALES_DIR, `${f.id}.${f.ext}`);
/**
 * Libro con los bordes que debe tener la ficha: el archivo tal como se subió, o el formato base de su tipo si
 * se creó desde la plantilla (las de ProyectaFácil también). null si no hay con qué comparar (archivos
 * anteriores a esta regla).
 */
async function referenciaDeBordes(f) {
  if (f.bordesDe === 'original') return (await fsp.stat(rutaOriginal(f)).catch(() => null)) ? rutaOriginal(f) : null;
  if (f.bordesDe === 'plantilla' || f.pf) return (f.plantilla && registro?.get(f.plantilla)?.rutaBase) || null;
  return null;
}

/**
 * Collabora cambia bordes al guardar (ver xlsx-bordes.mjs): después de cada guardado cada celda vuelve a
 * tener el borde de la referencia. Solo el borde; los datos quedan como se guardaron.
 */
function restaurarBordesDe(f) {
  return enCola(f, async () => {
    const version = f.version;
    const ref = await referenciaDeBordes(f);
    if (!ref) {
      f.bordesVersion = version;
      return;
    }
    const t = Date.now();
    const r = await restaurarBordes(filePath(f), ref);
    if (r.corregidas) f.size = (await fsp.stat(filePath(f))).size;
    f.bordesVersion = version;
    await persistIndex();
    console.log(
      `[bordes] ${f.name}: ${r.corregidas ? `se devolvió el borde original a ${r.corregidas} celdas` : 'sin cambios'} (${Date.now() - t} ms)` +
        (r.omitidas.length ? `; hojas con otras celdas combinadas, sin tocar: ${r.omitidas.join(', ')}` : ''),
    );
  }).catch((e) => console.error(`[bordes] ${f.name}: no se pudieron restaurar:`, e.message));
}

// Un bloqueo a la vez por archivo.
const lockJobs = new Map();
function ensureLocked(f) {
  if (f.needsLock === false) return Promise.resolve(); // registros antiguos (undefined) = pendiente
  if (lockJobs.has(f.id)) return lockJobs.get(f.id);
  const job = (async () => {
    const t = Date.now();
    const r = await enCola(f, () => lockFormulas(filePath(f)));
    f.size = (await fsp.stat(filePath(f))).size;
    f.needsLock = false;
    await persistIndex();
    console.log(`[bloqueo] ${f.name}: ${r.formulas} fórmulas, ${r.changed ? 'actualizado' : 'sin cambios'} (${Date.now() - t} ms)`);
  })().finally(() => lockJobs.delete(f.id));
  lockJobs.set(f.id, job);
  return job;
}

/**
 * Filas que el formato oficial oculta por error y el instructivo pide llenar (plantilla.json → mostrarFilas):
 * se muestran en cada ficha antes de abrirla. Se hace una vez por ficha y por configuración.
 */
async function ensureVisibleRows(f) {
  const p = f.plantilla ? registro?.get(f.plantilla) : null;
  if (!p?.firmaVisibles || f.filasVisibles === p.firmaVisibles) return;
  const n = await mostrarFilasEn(filePath(f), p.mostrarFilas);
  if (n) f.size = (await fsp.stat(filePath(f))).size;
  f.filasVisibles = p.firmaVisibles;
  await persistIndex();
  console.log(`[filas] ${f.name}: ${n ? `se mostraron ${n} filas que el formato ocultaba` : 'ya estaban visibles'}`);
}

/**
 * Fórmulas que el formato oficial olvidó en celdas que son campos (ver xlsx-formulas.mjs): se ponen en cada
 * ficha antes de abrirla, solo donde la celda sigue vacía. Se hace una vez por ficha y por configuración.
 */
async function ensureFormulas(f) {
  const p = f.plantilla ? registro?.get(f.plantilla) : null;
  if (!p?.firmaFormulas || f.formulasPuestas === p.firmaFormulas) return;
  const escritas = await ponerFormulasEn(filePath(f), p.formulasFaltantes);
  if (escritas.length) {
    f.size = (await fsp.stat(filePath(f))).size;
    f.needsLock = true; // las fórmulas nuevas se bloquean como las demás
  }
  f.formulasPuestas = p.firmaFormulas;
  await persistIndex();
  console.log(`[formulas] ${f.name}: ${escritas.length ? `se puso la fórmula que el formato no traía en ${escritas.join(', ')}` : 'ya las tenía (o la celda tiene un dato)'}`);
}

// ---------------------------------------------------------------- API

function handleUpload(req, res) {
  let bb;
  try {
    bb = Busboy({ headers: req.headers, limits: { files: 1, fileSize: MAX_MB * 1024 * 1024, fields: 5 } });
  } catch {
    return sendJson(res, 400, { error: 'Se esperaba multipart/form-data' });
  }
  let handled = false;
  let job = null;

  bb.on('file', (_field, stream, info) => {
    const name = sanitizeName(Buffer.from(info.filename || '', 'latin1').toString('utf8'));
    const ext = path.extname(name).slice(1).toLowerCase();
    if (!ALLOWED_EXT.has(ext)) {
      stream.resume();
      handled = true;
      return sendJson(res, 415, { error: `Formato no permitido (.${ext}). Usa: ${[...ALLOWED_EXT].join(', ')}` });
    }
    const id = newId();
    const dest = path.join(FILES_DIR, `${id}.${ext}`);
    const tmp = dest + '.part';
    let truncated = false;
    stream.on('limit', () => (truncated = true));
    job = pipeline(stream, fs.createWriteStream(tmp)).then(async () => {
      if (truncated) {
        await fsp.rm(tmp, { force: true });
        throw Object.assign(new Error(`El archivo supera ${MAX_MB} MB`), { status: 413 });
      }
      let finalExt = ext;
      let finalName = name;
      let finalDest = dest;
      try {
        if (CONVERT_EXT.has(ext)) {
          finalExt = 'xlsx';
          finalName = name.replace(/\.[^.]+$/, '') + '.xlsx';
          finalDest = path.join(FILES_DIR, `${id}.xlsx`);
          await convertToXlsx(tmp, finalDest + '.part');
          await fsp.rm(tmp, { force: true });
          await fsp.rename(finalDest + '.part', finalDest);
        } else {
          await fsp.rename(tmp, finalDest);
        }
        const r = await lockFormulas(finalDest);
        console.log(`[bloqueo] ${finalName}: ${r.formulas} fórmulas bloqueadas`);
        await fsp.mkdir(ORIGINALES_DIR, { recursive: true });
        await fsp.copyFile(finalDest, path.join(ORIGINALES_DIR, `${id}.${finalExt}`));
      } catch (e) {
        await fsp.rm(tmp, { force: true });
        await fsp.rm(finalDest, { force: true });
        await fsp.rm(finalDest + '.part', { force: true });
        console.error('[upload] no se pudo procesar:', e);
        throw Object.assign(new Error(`No se pudo procesar el archivo: ${e.message}`), { status: 422 });
      }
      const { size } = await fsp.stat(finalDest);
      const now = new Date().toISOString();
      const plantilla = (await registro?.reconocer(finalDest)) ?? null;
      const rec = { id, name: finalName, ext: finalExt, size, created: now, modified: now, version: 1, needsLock: false, plantilla, bordesDe: 'original' };
      index.files.push(rec);
      await persistIndex();
      return rec;
    });
  });

  bb.on('close', async () => {
    if (handled) return;
    if (!job) return sendJson(res, 400, { error: 'No se recibió ningún archivo (campo "file")' });
    try {
      const rec = await job;
      console.log(`[upload] ${rec.name} (${rec.size} B) -> ${rec.id}`);
      sendJson(res, 201, publicFile(rec));
    } catch (e) {
      sendJson(res, e.status || 500, { error: e.message });
    }
  });
  bb.on('error', (e) => !res.headersSent && sendJson(res, 400, { error: e.message }));
  req.pipe(bb);
}

// Proyecto nuevo: copia de la ficha en blanco de una plantilla. El conocimiento, la guía y las
// instrucciones de la IA no se copian; el proyecto los usa desde la plantilla (campo `plantilla`).
//   POST /api/files  { plantilla: "fte-ebr", nombre: "IEI 310 Soritor" }  (application/json)
async function handleNuevoProyecto(req, res) {
  const body = await readJsonBody(req);
  try {
    return sendJson(res, 201, publicFile(await crearProyecto(body.plantilla, body.nombre)));
  } catch (e) {
    return sendJson(res, e.status || 500, { error: e.message });
  }
}

/** Crea el proyecto (copia en blanco del formato de la plantilla). Lanza un error con `status` si no se puede. */
async function crearProyecto(plantillaId, nombre, extra = {}) {
  const falla = (status, message) => Object.assign(new Error(message), { status });
  const p = registro?.get(plantillaId);
  if (!p) throw falla(400, 'Tipo de ficha desconocido');
  if (!p.rutaBase) throw falla(409, `La ficha ${p.info().nombreCorto} no tiene un formato base configurado`);
  const titulo = String(nombre || '').trim().slice(0, 150);
  if (!titulo) throw falla(400, 'Falta el nombre del proyecto');

  const ext = path.extname(p.rutaBase).slice(1).toLowerCase();
  const name = sanitizeName(`${p.info().nombreCorto} - ${titulo}.${ext}`);
  const id = newId();
  const dest = path.join(FILES_DIR, `${id}.${ext}`);
  try {
    await fsp.copyFile(p.rutaBase, dest + '.part');
    await lockFormulas(dest + '.part');
    await fsp.rename(dest + '.part', dest);
  } catch (e) {
    await fsp.rm(dest + '.part', { force: true });
    console.error('[proyecto] no se pudo crear:', e);
    throw falla(500, `No se pudo crear el proyecto: ${e.message}`);
  }
  const { size } = await fsp.stat(dest);
  const now = new Date().toISOString();
  const rec = { id, name, ext, size, created: now, modified: now, version: 1, needsLock: false, plantilla: p.id, bordesDe: 'plantilla', ...extra };
  index.files.push(rec);
  await persistIndex();
  console.log(`[proyecto] ${name} -> ${id} (copia de ${path.basename(p.rutaBase)})`);
  return rec;
}

async function borrarArchivo(f) {
  index.files = index.files.filter((x) => x.id !== f.id);
  await persistIndex();
  await fsp.rm(filePath(f), { force: true });
  await fsp.rm(rutaOriginal(f), { force: true });
  await adjuntos.quitarTodos(f.id);
  await origenes.quitar(f.id);
  console.log(`[delete] ${f.name} (${f.id})`);
}

// ---------------------------------------------------------------- Formato 7A generado desde una ficha

const mapa7A = async () => JSON.parse(await fsp.readFile(path.join(CONOCIMIENTO_DIR, 'plantillas', FMT_7A, 'mapa.json'), 'utf8'));

/**
 * Deja entre los archivos del 7A `f` una copia de la ficha `src` de la que sale, como «ficha de origen» (ver
 * ficha-origen.mjs). Si ya tenía la de esa misma versión, no hace nada; si es otra, la cambia.
 */
async function ponerFichaOrigen(f, src) {
  const previas = (await adjuntos.listar(f.id)).filter((a) => a.ficha?.como === 'plataforma');
  if (previas.some((a) => a.ficha.desde === src.id && a.ficha.version === src.version)) return;
  await sinTrabajos(src);
  const ficha = { tipo: 'ficha', nombre: registro.get(src.plantilla)?.manifiesto.nombre ?? src.name, plantilla: src.plantilla, como: 'plataforma', desde: src.id, version: src.version };
  await adjuntos.agregar(f.id, src.name, fs.createReadStream(filePath(src)), 'archivos', { rol: 'origen', ficha });
  for (const a of previas) await adjuntos.quitar(f.id, a.id);
}

/** Los 7A creados antes de que la ficha se guardara entre sus archivos: se agrega la primera vez que se piden. */
const conOrigenPuesto = new Set();
async function asegurarFichaOrigen(idExcel) {
  if (conOrigenPuesto.has(idExcel)) return;
  conOrigenPuesto.add(idExcel);
  const f = findFile(idExcel);
  if (f?.plantilla !== FMT_7A || (await adjuntos.listar(idExcel)).some((a) => a.rol === 'origen')) return;
  const src = findFile((await origenes.leer(idExcel))?.desde);
  if (src) await ponerFichaOrigen(f, src).catch((e) => console.warn(`[7a] ${f.name}: no se pudo guardar su ficha de origen:`, e.message));
}

/** La ficha de origen entre los archivos de un Excel, para mostrarla y usarla; undefined si ese formato no sale de otra ficha. */
function origenEntre(idExcel, lista) {
  if (!plantillaDe(idExcel)?.manifiesto.origen) return undefined;
  const a = origenDe(lista);
  if (!a) return null;
  const { tipo = 'ficha', nombre = a.nombre, como = 'persona', desde, version } = a.ficha ?? {};
  const src = como === 'plataforma' ? findFile(desde) : null;
  return { id: a.id, tipo, nombre, como, cambio: !!src && src.version !== version };
}

/**
 * Llena el 7A `f` con los datos de la ficha `src` (o lo actualiza, si ya se generó antes) y guarda el resumen.
 * Que las dos sean de la misma persona lo comprueba ProyectaFácil, el único que puede pedirlo.
 */
async function generar7A(f, src) {
  const falla = (status, message) => Object.assign(new Error(message), { status });
  if (f.plantilla !== FMT_7A) throw falla(409, 'Solo un Formato 7A se llena desde otra ficha');
  if (!fichasCon7A().includes(src.plantilla)) throw falla(422, 'Este tipo de ficha todavía no llena el Formato 7A');
  const p = registro.get(FMT_7A);
  const mapa = await mapa7A();
  await Promise.all([sinTrabajos(src), sinTrabajos(f)]); // los dos, con el último guardado completo
  return enCola(f, async () => {
    const previo = await origenes.leer(f.id);
    const version = src.version;
    const { generado, resumen } = await llenar7A({ origen: filePath(src), plantilla: src.plantilla, destino: filePath(f), mapa, campos: p.campos, antes: previo?.generado ?? {} });
    const fecha = new Date().toISOString();
    if (resumen.cambiados) {
      f.size = (await fsp.stat(filePath(f))).size;
      f.modified = fecha;
      f.version += 1;
      f.bordesVersion = f.version; // solo cambió el contenido de las celdas
      // Otra dirección para Collabora: si aún tiene en memoria la copia anterior, no la muestra ni la guarda encima.
      f.tanda = (f.tanda ?? 0) + 1;
      await persistIndex();
    }
    const datos = { desde: src.id, version, fecha, resumen };
    await origenes.guardar(f.id, { ...datos, generado });
    console.log(`[7a] ${f.name}: ${resumen.cambiados} celdas desde ${src.name}`);
    return datos;
  });
}

// ---------------------------------------------------------------- ProyectaFácil (plantillas D1), ver pf.mjs
//   GET    /api/pf/entrar?t=<token>       el iframe de ProyectaFácil: deja la cookie del archivo y abre el editor
//   POST   /api/pf/fichas {plantilla, nombre, usuario, desde?}   (X-PF-Secret) crea la ficha; un Formato 7A con
//                                         `desde` (id de la ficha técnica) nace lleno y responde con `origen`; si esa
//                                         ficha no tiene lector, nace en blanco con la ficha entre sus archivos
//   GET    /api/pf/fichas/<id>            (X-PF-Secret) datos del archivo
//   DELETE /api/pf/fichas/<id>            (X-PF-Secret) la borra con sus adjuntos
//   GET    /api/pf/formato7a              (X-PF-Secret) tipos de ficha que llenan el Formato 7A
//   GET    /api/pf/fichas/<id>/origen     (X-PF-Secret) resumen de la última generación del 7A, o null
//   POST   /api/pf/fichas/<id>/origen {desde}  (X-PF-Secret) lo actualiza desde su ficha, sin tocar lo escrito a mano
async function manejarPf(req, res, parts, url) {
  if (!pf.activo) return sendJson(res, 404, { error: 'No encontrado' });
  const method = req.method;
  if (parts[2] === 'entrar' && parts.length === 3 && method === 'GET') {
    const d = pf.entrar(req, res, url.searchParams.get('t'));
    const f = d && findFile(d.f);
    if (!f) {
      res.writeHead(d ? 404 : 401, { 'Content-Type': 'text/html; charset=utf-8' });
      return res.end(
        `<!doctype html><meta charset="utf-8"><p style="font:15px system-ui;padding:24px;color:#444">${
          d ? 'Esta ficha ya no existe.' : 'El enlace venció o no es válido. Vuelve a abrir la ficha desde ProyectaFácil.'
        }</p>`,
      );
    }
    res.writeHead(302, { Location: `/?doc=${encodeURIComponent(f.id)}&pf=1&n=${encodeURIComponent(d.n)}`, 'Cache-Control': 'no-store' });
    return res.end();
  }
  if (parts[2] !== 'fichas' && parts[2] !== 'formato7a') return sendJson(res, 404, { error: 'No encontrado' });
  if (!pf.esServidor(req)) return sendJson(res, 401, { error: 'Falta la clave de ProyectaFácil' });
  if (parts[2] === 'formato7a') return sendJson(res, 200, { fichas: fichasCon7A() });
  if (parts.length === 3 && method === 'POST') {
    const body = await readJsonBody(req);
    try {
      const src = body.desde ? findFile(String(body.desde)) : null;
      if (body.desde && !src) return sendJson(res, 404, { error: 'No se encontró la ficha del proyecto' });
      const rec = await crearProyecto(body.plantilla, body.nombre, { pf: { usuario: String(body.usuario ?? '') } });
      if (!src) return sendJson(res, 201, publicFile(rec));
      try {
        // Si la ficha no tiene lector, el 7A nace en blanco y sus datos los propone la IA, que la lee como un archivo más.
        const origen = fichasCon7A().includes(src.plantilla) ? await generar7A(rec, src) : null;
        if (rec.plantilla === FMT_7A) await ponerFichaOrigen(rec, src);
        return sendJson(res, 201, { ...publicFile(rec), origen });
      } catch (e) {
        console.error(`[7a] ${rec.name}: no se pudo llenar:`, e);
        await borrarArchivo(rec); // sin sus datos no queda a medias
        throw Object.assign(new Error(e.status ? e.message : 'no se pudieron pasar los datos de la ficha al Formato 7A'), { status: e.status });
      }
    } catch (e) {
      return sendJson(res, e.status || 500, { error: e.message });
    }
  }
  const f = parts.length === 4 || (parts.length === 5 && parts[4] === 'origen') ? findFile(parts[3]) : null;
  if (!f) return sendJson(res, 404, { error: 'Archivo no encontrado' });
  if (parts[4] === 'origen') {
    if (method === 'GET') {
      const o = await origenes.leer(f.id);
      const src = o && findFile(o.desde);
      return sendJson(res, 200, { origen: o && { fecha: o.fecha, resumen: o.resumen, cambio: !!src && src.version !== o.version } });
    }
    if (method !== 'POST') return sendJson(res, 405, { error: 'Método no permitido' });
    const src = findFile(String((await readJsonBody(req)).desde ?? ''));
    if (!src) return sendJson(res, 404, { error: 'No se encontró la ficha del proyecto' });
    try {
      const r = fichasCon7A().includes(src.plantilla) ? await generar7A(f, src) : null;
      if (f.plantilla === FMT_7A) await ponerFichaOrigen(f, src);
      return sendJson(res, 200, { origen: r && { fecha: r.fecha, resumen: r.resumen, cambio: false } });
    } catch (e) {
      if (!e.status) console.error(`[7a] ${f.name}: no se pudo actualizar:`, e);
      return sendJson(res, e.status || 500, { error: e.status ? e.message : 'No se pudo actualizar el Formato 7A' });
    }
  }
  if (method === 'GET') return sendJson(res, 200, publicFile(f));
  if (method === 'DELETE') {
    await borrarArchivo(f);
    return sendJson(res, 200, { ok: true });
  }
  return sendJson(res, 405, { error: 'Método no permitido' });
}

/**
 * Lo que puede pedir un navegador que entró desde ProyectaFácil (sin el código de acceso): solo sus archivos,
 * y la guía y el chat de sus tipos de ficha. Devuelve null si se permite, o la respuesta de rechazo.
 */
function rechazoPf(parts, method, archivos) {
  const no = (error) => ({ status: 403, body: { error } });
  if (parts[1] === 'plantillas') {
    if (parts.length === 2) return method === 'GET' ? null : no('No permitido');
    const tipos = new Set([...archivos.keys()].map((id) => findFile(id)?.plantilla).filter(Boolean));
    if (!tipos.has(decodeURIComponent(parts[2] ?? ''))) return no('No tienes acceso a este tipo de ficha.');
    // Los documentos de la biblioteca (instructivos, normas, ejemplos) no se entregan: ver conocimiento/propios.mjs.
    if (parts[3] === 'documentos') return no('Los documentos de referencia de la plataforma no se pueden abrir ni descargar.');
    return method === 'GET' || parts[3] === 'chat' ? null : no('No permitido');
  }
  if (parts[1] === 'files') {
    if (parts.length === 2) return method === 'GET' ? null : no('Desde ProyectaFácil no se suben ni crean archivos aquí.');
    if (!archivos.has(parts[2])) return no('No tienes acceso a esta ficha.');
    if (parts.length === 3 && method !== 'GET') return no('La ficha se borra o cambia desde ProyectaFácil.');
    return null;
  }
  return no('No permitido');
}

async function handleApi(req, res, url) {
  const parts = url.pathname.split('/').filter(Boolean); // ['api', ...]
  const method = req.method;

  if (parts[1] === 'health' && method === 'GET') {
    const disco = await discoLleno();
    return sendJson(res, 200, { ok: true, collabora: await collaboraOk(), discoLleno: disco, ...(disco ? { mensaje: MSG_DISCO } : {}) });
  }
  if (parts[1] === 'pf') return manejarPf(req, res, parts, url);

  // Código de acceso: /api/acceso para entrar y salir; todo lo demás de la API lo exige.
  if (parts[1] === 'acceso' && parts.length === 2) {
    if (method === 'GET') {
      const est = acceso.estado(req);
      // Quien entró desde ProyectaFácil usa la app sin código, limitado a su ficha.
      if (!est.ok && pf.archivos(req).size) return sendJson(res, 200, { ...est, ok: true, pf: true });
      return sendJson(res, 200, est);
    }
    if (method === 'POST') {
      const body = await readJsonBody(req, 4096);
      const r = acceso.entrar(req, res, body?.codigo);
      if (r.status !== 200) await new Promise((ok) => setTimeout(ok, 600)); // frena los intentos a ciegas
      return sendJson(res, r.status, r.body);
    }
    if (method === 'DELETE') {
      acceso.salir(res);
      return sendJson(res, 200, { ok: true });
    }
    return sendJson(res, 405, { error: 'Método no permitido' });
  }
  // Sin el código de acceso, un navegador que entró desde ProyectaFácil sigue limitado a sus archivos.
  const pfArchivos = acceso.permite(req, res) ? null : pf.archivos(req);
  if (pfArchivos && !pfArchivos.size) return sendJson(res, 401, { error: 'Hace falta el código de acceso.', acceso: true });
  if (pfArchivos) {
    const r = rechazoPf(parts, method, pfArchivos);
    if (r) return sendJson(res, r.status, r.body);
    // Ficha D1: el usuario solo ve y descarga sus propios archivos (conocimiento/propios.mjs).
    req.soloPropios = true;
  }

  if (parts[1] === 'plantillas') return manejarPlantillas(req, res, parts);

  if (parts[1] !== 'files') return sendJson(res, 404, { error: 'No encontrado' });

  if (parts.length === 2) {
    if (method === 'GET') {
      const list = [...index.files]
        .filter((x) => !pfArchivos || pfArchivos.has(x.id))
        .sort((a, b) => b.modified.localeCompare(a.modified))
        .map(publicFile);
      return sendJson(res, 200, { files: list, maxMb: MAX_MB });
    }
    if (method === 'POST') {
      if (/^application\/json/i.test(req.headers['content-type'] || '')) return handleNuevoProyecto(req, res);
      return handleUpload(req, res);
    }
    return sendJson(res, 405, { error: 'Método no permitido' });
  }

  const f = findFile(parts[2]);
  if (!f) return sendJson(res, 404, { error: 'Archivo no encontrado' });

  if (parts.length === 3) {
    if (method === 'GET') return sendJson(res, 200, publicFile(f));
    if (method === 'PATCH') {
      // Cambiar a mano el tipo de ficha (null = ninguno).
      const body = await readJsonBody(req);
      if (!('plantilla' in body)) return sendJson(res, 400, { error: 'Falta "plantilla"' });
      if (body.plantilla !== null && !registro?.get(body.plantilla)) return sendJson(res, 400, { error: 'Tipo de ficha desconocido' });
      f.plantilla = body.plantilla;
      await persistIndex();
      return sendJson(res, 200, publicFile(f));
    }
    if (method === 'DELETE') {
      await borrarArchivo(f);
      return sendJson(res, 200, { ok: true });
    }
    return sendJson(res, 405, { error: 'Método no permitido' });
  }

  if (parts[3] === 'adjuntos') return manejarAdjuntos(req, res, parts, f.id);
  if (parts[3] === 'llenado') return manejarLlenado(req, res, parts, f.id);

  if (parts[3] === 'download' && method === 'GET') {
    await sinTrabajos(f); // recién guardado: que salga con sus bordes originales
    res.writeHead(200, {
      'Content-Type': 'application/octet-stream',
      'Content-Length': f.size,
      'Content-Disposition': `attachment; filename*=UTF-8''${encodeURIComponent(f.name)}`,
    });
    return pipeline(fs.createReadStream(filePath(f)), res).catch(() => {});
  }

  if (parts[3] === 'session' && method === 'POST') {
    const body = await readJsonBody(req);
    const userName = String(body.userName || '').trim().slice(0, 60) || 'Invitado';
    const userId = /^[\w-]{8,40}$/.test(body.userId || '') ? body.userId : newId();
    // Origen del navegador (http://host:puerto): Collabora le envía postMessage al padre.
    const origin = /^https?:\/\/[\w.\-\[\]:]+$/.test(body.origin || '') ? body.origin : '';
    if (await discoLleno()) {
      console.warn(`[disco] sin espacio: no se abre ${f.name}`);
      return sendJson(res, 507, { error: MSG_DISCO, codigo: 'disco-lleno' });
    }
    let d;
    try {
      d = await getDiscovery();
    } catch (e) {
      return sendJson(res, 503, { error: 'Collabora no está disponible', detail: e.message });
    }
    const action = d.actions.get(`${f.ext}:edit`) || d.actions.get(`${f.ext}:view`);
    if (!action) return sendJson(res, 415, { error: `Collabora no soporta .${f.ext}` });
    const ttl = Date.now() + TOKEN_TTL_HOURS * 3600_000;
    const token = signToken({ f: f.id, u: userId, n: userName, o: origin, e: ttl });
    const wopiSrc = `${WOPI_BASE}/wopi/files/${f.id}${f.tanda ? `~${f.tanda}` : ''}`;
    const sep = action.includes('?') ? (/[?&]$/.test(action) ? '' : '&') : '?';
    return sendJson(res, 200, {
      actionUrl: `${action}${sep}WOPISrc=${encodeURIComponent(wopiSrc)}&lang=es&closebutton=1${COLLABORA_UI_DEFAULTS ? `&ui_defaults=${encodeURIComponent(COLLABORA_UI_DEFAULTS)}` : ''}`,
      accessToken: token,
      accessTokenTtl: ttl,
      userId,
      userName,
    });
  }

  return sendJson(res, 404, { error: 'No encontrado' });
}

// ---------------------------------------------------------------- WOPI (lo llama Collabora)

async function handleWopi(req, res, url) {
  const m = /^\/wopi\/files\/([\w-]+)(?:~(\d+))?(\/contents)?$/.exec(url.pathname);
  if (!m) return sendJson(res, 404, {});
  const [, id, tanda, contents] = m;
  const tok = verifyToken(url.searchParams.get('access_token'), id);
  if (!tok) return sendJson(res, 401, {});
  const f = findFile(id);
  if (!f) return sendJson(res, 404, {});

  // CheckFileInfo
  if (!contents && req.method === 'GET') {
    return sendJson(res, 200, {
      BaseFileName: f.name,
      Size: f.size,
      Version: String(f.version),
      LastModifiedTime: f.modified,
      OwnerId: 'plataforma',
      UserId: tok.u,
      UserFriendlyName: tok.n,
      UserCanWrite: true,
      UserCanNotWriteRelative: true,
      SupportsUpdate: true,
      SupportsLocks: false,
      EnableOwnerTermination: false,
      DisablePrint: false,
      HideSaveOption: false,
      ...(tok.o ? { PostMessageOrigin: tok.o } : {}),
    });
  }

  // GetFile: Collabora carga el documento (nadie lo tiene abierto). Si hubo guardados desde la
  // última vez, se vuelven a bloquear las fórmulas nuevas antes de entregarlo.
  if (contents && req.method === 'GET') {
    await sinTrabajos(f);
    try {
      await ensureVisibleRows(f);
    } catch (e) {
      console.error(`[filas] ${f.name}: no se pudieron mostrar las filas:`, e.message);
    }
    try {
      await ensureFormulas(f);
    } catch (e) {
      console.error(`[formulas] ${f.name}: no se pudieron poner las fórmulas:`, e.message);
    }
    try {
      await ensureLocked(f);
    } catch (e) {
      console.error(`[bloqueo] ${f.name}: falló, se entrega sin cambios:`, e.message);
    }
    res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'Content-Length': f.size });
    return pipeline(fs.createReadStream(filePath(f)), res).catch(() => {});
  }

  // PutFile
  if (contents && req.method === 'POST') {
    const override = req.headers['x-wopi-override'];
    if (override && override !== 'PUT') return sendJson(res, 501, {});
    const ts = req.headers['x-cool-wopi-timestamp'] || req.headers['x-lool-wopi-timestamp'];
    // Una copia abierta antes de actualizar el 7A desde su ficha tampoco puede guardarse encima.
    if ((ts && ts !== f.modified) || Number(tanda ?? 0) !== (f.tanda ?? 0)) {
      req.resume();
      return sendJson(res, 409, { COOLStatusCode: 1010 });
    }
    const dest = filePath(f);
    const tmp = `${dest}.${newId()}.part`;
    try {
      await pipeline(req, fs.createWriteStream(tmp));
      // En la cola del archivo: si se están restaurando los bordes del guardado anterior, no lo pisa.
      await enCola(f, () => fsp.rename(tmp, dest));
    } catch (e) {
      await fsp.rm(tmp, { force: true });
      console.error('[wopi] PutFile falló:', e);
      return sendJson(res, 500, {});
    }
    const { size } = await fsp.stat(dest);
    f.size = size;
    f.modified = new Date().toISOString();
    f.version += 1;
    f.needsLock = true; // fórmulas escritas en esta sesión: se bloquean en la próxima carga
    f.filasVisibles = null; // Collabora pudo guardar una copia cargada antes: se revisa en la próxima carga
    f.formulasPuestas = null; // ídem
    await persistIndex();
    console.log(`[wopi] guardado ${f.name} v${f.version} por ${tok.n}`);
    sendJson(res, 200, { LastModifiedTime: f.modified });
    restaurarBordesDe(f); // después de responder: Collabora no espera; la descarga y la próxima carga sí
    return;
  }

  return sendJson(res, 405, {});
}

// ---------------------------------------------------------------- plantillas (tipos de ficha) e IA

let registro = null;
try {
  registro = Registro.cargar(CONOCIMIENTO_DIR);
} catch (e) {
  console.warn(`[plantillas] sin base de conocimiento en ${CONOCIMIENTO_DIR}: ${e.message}`);
}
let proveedor = null;
try {
  proveedor = crearProveedor(env);
  registrarUsoEn(path.join(STORAGE_DIR, 'logs', 'ia.jsonl'), env);
  console.log(`[ia] proveedor ${proveedor.nombre}${proveedor.modelo ? ` (${proveedor.modelo})` : ''}`);
} catch (e) {
  console.warn('[ia]', e.message);
}
// Archivos que el usuario le pasa a la IA, por cada Excel.
const adjuntos = new Adjuntos({
  dir: ADJUNTOS_DIR,
  collaboraUrl: COLLABORA_URL,
  maxMb: Number(env.ADJUNTOS_MAX_MB) || 50,
  maxPorArchivo: Number(env.ADJUNTOS_MAX) || 40,
});
// Extracción de datos para la ficha: cada adjunto se analiza una vez, en segundo plano.
const plantillaDe = (idExcel) => {
  const f = findFile(idExcel);
  return f?.plantilla ? (registro?.get(f.plantilla) ?? null) : null;
};
const analizador = new Analizador({
  adjuntos,
  proveedor,
  modelo: proveedor?.modeloExtraccion,
  plantillaDe,
  simultaneos: Number(env.IA_EXTRACCIONES_SIMULTANEAS) || 2,
  // Formato 7A: el Excel de una ficha técnica conocida se reconoce y, si se puede, se lee sin IA.
  fichaConocida: async (idExcel, rec) => {
    if (!['xlsx', 'xlsm'].includes(rec.ext)) return null;
    const ruta = adjuntos.ruta(idExcel, rec);
    const r = await reconocerFicha(registro, ruta);
    if (!r) return null;
    const ficha = { tipo: 'ficha', nombre: r.nombre, plantilla: r.plantilla, como: 'formato' };
    return { ficha, datos: r.exacta ? await datosDeFicha({ ruta, ficha: r.plantilla, mapa: await mapa7A(), campos: plantillaDe(idExcel).campos }) : null };
  },
});
adjuntos.textoPropio = async (idExcel, rec) => {
  if (!plantillaDe(idExcel)?.manifiesto.origen || !['xlsx', 'xlsm'].includes(rec.ext)) return null;
  const ruta = adjuntos.ruta(idExcel, rec);
  return esFichaTecnica(await registro.reconocer(ruta)) ? textoDeLibro(ruta) : null;
};
adjuntos.analisisInicial = (idExcel, rec) => analizador.estadoInicial(idExcel, rec);
adjuntos.alListo = (idExcel, rec) => analizador.encolar(idExcel, rec).catch((e) => console.error('[llenado]', e));
analizador.reanudar(index.files.map((f) => f.id)).catch((e) => console.error('[llenado] reanudar:', e));
const manejarAdjuntos = rutasAdjuntos({ adjuntos, analizar: adjuntos.alListo, asegurar: asegurarFichaOrigen, origenEntre });
const manejarLlenado = rutasLlenado({
  adjuntos,
  analizador,
  plantillaDe,
  rutaExcel: (idExcel) => {
    const f = findFile(idExcel);
    return f ? filePath(f) : null;
  },
  nombreExcel: (idExcel) => findFile(idExcel)?.name ?? idExcel,
  dirLogs: path.join(STORAGE_DIR, 'logs', 'llenado'),
  origenEntre,
});
const manejarPlantillas = rutasPlantillas({
  registro,
  proveedor,
  maxChats: Number(env.IA_MAX_SIMULTANEOS) || 3,
  adjuntosParaIa: async (idExcel) => {
    if (!findFile(idExcel)) return [];
    const origen = origenEntre(idExcel, await adjuntos.listar(idExcel));
    const lista = await adjuntos.paraIa(idExcel);
    return origen ? lista.map((a) => (a.id === origen.id ? { ...a, nombre: `${a.nombre} (${origen.tipo === 'perfil' ? 'perfil' : 'ficha técnica'} de la que sale este formato)` } : a)) : lista;
  },
  // Lo que decide y mueve el campo en la ficha abierta, para que la IA conozca sus consecuencias.
  impactoPara: async (idExcel, campo) => {
    const f = findFile(idExcel);
    const plantilla = plantillaDe(idExcel);
    if (!f || !plantilla || !campo?.hoja || !campo.celda) return '';
    const im = await impactoDeCampo({ plantilla, esquema: await esquemaListo(plantilla), ruta: filePath(f), hoja: campo.hoja, celda: campo.celda });
    return textoDeImpacto(im);
  },
});

// Archivos subidos antes de que existieran las plantillas: reconocerlos una vez, en segundo plano.
async function reconocerPendientes() {
  if (!registro) return;
  let cambios = 0;
  for (const f of index.files.filter((x) => !('plantilla' in x))) {
    f.plantilla = await registro.reconocer(filePath(f));
    cambios++;
    console.log(`[plantillas] ${f.name}: ${f.plantilla ?? 'sin tipo de ficha reconocido'}`);
  }
  if (cambios) await persistIndex();
}
reconocerPendientes().catch((e) => console.error('[plantillas] reconocimiento:', e));

// ---------------------------------------------------------------- estáticos (Angular)

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.ico': 'image/x-icon',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.txt': 'text/plain; charset=utf-8',
};

// Estáticos de texto comprimidos con gzip si el navegador lo acepta (el JS del editor baja de ~600 KB a ~150 KB).
// Se comprimen la primera vez y se guardan en memoria mientras el archivo no cambie (un build nuevo los renueva).
const COMPRIMIBLES = new Set(['.html', '.js', '.mjs', '.css', '.json', '.svg', '.txt', '.map']);
const gzipAsync = promisify(zlib.gzip);
const comprimidos = new Map(); // ruta -> { clave, datos }

async function comprimido(target, st) {
  const clave = `${st.mtimeMs}:${st.size}`;
  const previo = comprimidos.get(target);
  if (previo?.clave === clave) return previo.datos;
  const datos = await gzipAsync(await fsp.readFile(target), { level: 9 });
  comprimidos.set(target, { clave, datos });
  return datos;
}

async function serveStatic(req, res, url) {
  if (req.method !== 'GET' && req.method !== 'HEAD') return sendJson(res, 405, {});
  let rel = decodeURIComponent(url.pathname);
  let target = path.resolve(FRONTEND_DIR, '.' + rel);
  if (!target.startsWith(FRONTEND_DIR)) return sendJson(res, 403, {});
  let st = await fsp.stat(target).catch(() => null);
  if (!st || st.isDirectory()) {
    target = path.join(FRONTEND_DIR, 'index.html');
    st = await fsp.stat(target).catch(() => null);
    if (!st) {
      res.writeHead(503, { 'Content-Type': 'text/plain; charset=utf-8' });
      return res.end('Frontend sin compilar. Ejecuta: npm run build');
    }
  }
  const ext = path.extname(target);
  const hashed = /-[A-Z0-9]{8,}\.(js|css)$/.test(target);
  if (COMPRIMIBLES.has(ext) && st.size >= 1024 && /\bgzip\b/i.test(String(req.headers['accept-encoding'] ?? ''))) {
    const datos = await comprimido(target, st).catch(() => null);
    if (datos) {
      res.writeHead(200, {
        'Content-Type': MIME[ext] || 'application/octet-stream',
        'Content-Encoding': 'gzip',
        'Content-Length': datos.length,
        Vary: 'Accept-Encoding',
        'Cache-Control': hashed ? 'public, max-age=31536000, immutable' : 'no-cache',
      });
      return res.end(req.method === 'HEAD' ? undefined : datos);
    }
  }
  res.writeHead(200, {
    'Content-Type': MIME[ext] || 'application/octet-stream',
    'Content-Length': st.size,
    'Cache-Control': hashed ? 'public, max-age=31536000, immutable' : 'no-cache',
  });
  if (req.method === 'HEAD') return res.end();
  return pipeline(fs.createReadStream(target), res).catch(() => {});
}

// ---------------------------------------------------------------- proxy a Collabora

const proxy = httpProxy.createProxyServer({ target: COLLABORA_URL, ws: true, xfwd: true, changeOrigin: false });
proxy.on('error', (err, _req, res) => {
  console.error('[proxy]', err.code || err.message);
  if (res && 'writeHead' in res && !res.headersSent) {
    res.writeHead(502, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Collabora no responde');
  } else if (res && typeof res.destroy === 'function') {
    res.destroy();
  }
});
const isCollaboraPath = (p) => COLLABORA_PREFIXES.some((x) => p.startsWith(x));

// ---------------------------------------------------------------- servidor

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  try {
    if (url.pathname.startsWith('/api/')) return await handleApi(req, res, url);
    if (url.pathname.startsWith('/wopi/')) return await handleWopi(req, res, url);
    if (isCollaboraPath(url.pathname)) return proxy.web(req, res);
    return await serveStatic(req, res, url);
  } catch (e) {
    console.error('[error]', req.method, url.pathname, e);
    if (!res.headersSent) sendJson(res, e.status || 500, { error: e.status ? e.message : 'Error interno' });
    else res.destroy();
  }
});

server.on('upgrade', (req, socket, head) => {
  const p = new URL(req.url, 'http://x').pathname;
  if (isCollaboraPath(p)) return proxy.ws(req, socket, head);
  socket.destroy();
});

server.requestTimeout = 0; // subidas grandes y WebSocket largos
server.listen(PORT, HOST, () => {
  console.log(`[app] escuchando en ${HOST}:${PORT}`);
  console.log(`[app] STORAGE_DIR=${STORAGE_DIR}  COLLABORA_URL=${COLLABORA_URL}  WOPI_BASE=${WOPI_BASE}`);
  console.log(`[app] código de acceso: ${acceso.requerido ? 'activo' : 'desactivado (ACCESS_CODE vacío)'}`);
});

// SIGTERM (redeploy en Railway / `arrancar.sh --stop` en Rise): terminar escrituras y salir.
let stopping = false;
async function shutdown(sig) {
  if (stopping) return;
  stopping = true;
  console.log(`[app] ${sig} recibido, cerrando...`);
  server.close();
  server.closeIdleConnections?.();
  setTimeout(() => process.exit(0), 8000).unref();
  await writeChain;
  console.log('[app] escrituras pendientes terminadas');
  process.exit(0);
}
process.on('SIGTERM', () => shutdown('SIGTERM'));
process.on('SIGINT', () => shutdown('SIGINT'));
