// Llenado de la ficha con los datos extraídos de los adjuntos.
//
//   GET  /api/files/:id/llenado            propuesta: campos con valor sugerido, conflictos, numerales sin datos
//   POST /api/files/:id/llenado/registro   registro de un llenado hecho en el editor: el servidor espera a que
//                                          Collabora guarde, relee las celdas y anota las que no quedaron bien
//
// Los ítems traen su hoja (FICHA o un anexo); se verifican todas las hojas tocadas.
// Cada registro queda en storage/logs/llenado/<idExcel>/<fecha>.json y una línea de resumen en
// storage/logs/llenado.log (JSON por línea), para revisar errores y observaciones después.
import fsp from 'node:fs/promises';
import path from 'node:path';
import { readJsonBody, sendJson } from '../http.mjs';
import { esquemaDe } from '../llenado/esquema.mjs';
import { armarPropuesta } from '../llenado/propuesta.mjs';
import { iguales } from '../llenado/valores.mjs';
import { celdasTexto, leerHojas } from '../xlsx-celdas.mjs';

const ESPERA_GUARDADO_MS = 30_000; // lo que se espera a que llegue el guardado de Collabora (PutFile)
const MAX_ITEMS = 2000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * @param {{
 *   adjuntos: import('../adjuntos.mjs').Adjuntos,
 *   analizador: import('../llenado/analizador.mjs').Analizador,
 *   plantillaDe: (idExcel: string) => any,
 *   rutaExcel: (idExcel: string) => string | null,
 *   nombreExcel: (idExcel: string) => string,
 *   dirLogs: string,
 * }} deps
 */
export function rutasLlenado({ adjuntos, analizador, plantillaDe, rutaExcel, nombreExcel, dirLogs }) {
  async function propuesta(res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const esquema = esquemaDe(plantilla);
    let actuales = new Map();
    try {
      actuales = await leerHojas(rutaExcel(idExcel), esquema.hojas);
    } catch (e) {
      console.warn('[llenado] no se pudieron leer los valores actuales:', e.message);
    }
    const p = await armarPropuesta({
      esquema,
      adjuntos: await adjuntos.listar(idExcel),
      datosDe: (id) => analizador.datos(idExcel, id),
      actuales,
    });
    // Celdas con formato Texto: el editor las teclea sin el apóstrofo que conserva los ceros a la izquierda
    // (en ellas Calc lo guardaría como parte del valor).
    try {
      const esTexto = await celdasTexto(rutaExcel(idExcel), esquema.hojas);
      for (const c of p.campos) if (esTexto(c.hoja, c.celda)) c.texto = true;
    } catch (e) {
      console.warn('[llenado] no se pudieron leer los formatos de celda:', e.message);
    }
    return sendJson(res, 200, p);
  }

  /** Espera a que el .xlsx se haya guardado después de `desde` (ms). Devuelve false si no llegó. */
  async function esperarGuardado(ruta, desde, espera = ESPERA_GUARDADO_MS) {
    const fin = Date.now() + espera;
    for (;;) {
      const st = await fsp.stat(ruta).catch(() => null);
      if (st && st.mtimeMs >= desde) return true;
      if (Date.now() > fin) return false;
      await sleep(500);
    }
  }

  async function registro(req, res, idExcel) {
    const body = await readJsonBody(req, 2 * 1024 * 1024);
    const items = Array.isArray(body.items) ? body.items.slice(0, MAX_ITEMS) : [];
    const inicio = Number(body.inicio) || Date.now();
    // El guardado que cuenta es el que se pidió al terminar de escribir: Collabora puede guardar a mitad
    // del llenado (autoguardado) con comandos aún en cola, y esa versión no tiene todas las celdas.
    const desde = Number(body.guardadoDesde) || Number(body.fin) || inicio;
    if (!items.length) return sendJson(res, 400, { error: 'Registro vacío' });
    const hojaPorDefecto = typeof body.hoja === 'string' ? body.hoja : null;
    for (const it of items) it.hoja ??= hojaPorDefecto;
    const hojas = [...new Set(items.map((it) => it.hoja).filter(Boolean))];

    const ruta = rutaExcel(idExcel);
    // Si el navegador recibió la confirmación de Collabora el archivo ya está guardado; si no, se espera
    // a ver el cambio en disco (comparando con el reloj del navegador, que en local es el mismo).
    const guardado = !!ruta && (body.guardado === true || (await esperarGuardado(ruta, desde)));
    let actuales = null;
    let errorLectura = null;
    const leer = async () => {
      try {
        actuales = await leerHojas(ruta, hojas);
        errorLectura = null;
      } catch (e) {
        errorLectura = e.message;
      }
    };
    // Comprobación celda por celda contra lo que quedó guardado en el archivo.
    const revisar = () =>
      items.map((it) => {
        const hoja = actuales?.get(it.hoja);
        const actual = hoja?.get(it.celda);
        const estado = !hoja ? 'sin-verificar' : actual === undefined ? 'vacia' : iguales(it.valor, actual) ? 'ok' : 'distinto';
        return { ...it, actual: actual ?? null, estado };
      });
    await leer();
    let revisados = revisar();
    // Si algo no cuadra, puede ser un guardado que llegó un poco después: se espera uno más y se relee.
    let reintento = false;
    if (ruta && revisados.some((r) => r.estado === 'vacia' || r.estado === 'distinto')) {
      const st = await fsp.stat(ruta).catch(() => null);
      if (await esperarGuardado(ruta, (st?.mtimeMs ?? Date.now()) + 1, 6_000)) {
        reintento = true;
        await leer();
        revisados = revisar();
      }
    }
    const cuenta = (e) => revisados.filter((x) => x.estado === e).length;
    const resumen = {
      escritos: revisados.length,
      ok: cuenta('ok'),
      distintos: cuenta('distinto'),
      vacias: cuenta('vacia'),
      sinVerificar: cuenta('sin-verificar'),
    };
    const observaciones = [];
    if (!guardado) observaciones.push('Collabora no guardó el archivo a tiempo: se verificó contra la versión anterior.');
    if (errorLectura) observaciones.push(`No se pudo leer el Excel: ${errorLectura}`);
    const eventos = Array.isArray(body.eventos) ? body.eventos.slice(0, 500) : [];
    for (const ev of eventos) if (ev?.nivel === 'error') observaciones.push(`Collabora: ${ev.texto}`);

    const fecha = new Date(inicio);
    const reg = {
      excel: { id: idExcel, nombre: nombreExcel(idExcel) },
      hojas,
      inicio: fecha.toISOString(),
      guardadoDesde: new Date(desde).toISOString(),
      reintento,
      fin: new Date(Number(body.fin) || Date.now()).toISOString(),
      duracionMs: (Number(body.fin) || Date.now()) - inicio,
      cancelado: !!body.cancelado,
      guardado,
      resumen,
      observaciones,
      items: revisados,
      eventos,
      navegador: typeof body.navegador === 'string' ? body.navegador.slice(0, 300) : null,
    };

    const dir = path.join(dirLogs, idExcel);
    await fsp.mkdir(dir, { recursive: true });
    const archivo = path.join(dir, `${fecha.toISOString().replace(/[:.]/g, '-')}.json`);
    await fsp.writeFile(archivo, JSON.stringify(reg, null, 2));
    const linea = { t: reg.inicio, excel: idExcel, hojas, ms: reg.duracionMs, guardado, ...resumen, archivo: path.basename(archivo) };
    await fsp.appendFile(path.join(path.dirname(dirLogs), 'llenado.log'), JSON.stringify(linea) + '\n');

    console.log(
      `[llenado] ${reg.excel.nombre}: ${resumen.escritos} escritos en ${(reg.duracionMs / 1000).toFixed(1)} s · ` +
        `${resumen.ok} ok · ${resumen.distintos} distintos · ${resumen.vacias} vacías` +
        (resumen.sinVerificar ? ` · ${resumen.sinVerificar} sin verificar` : '') +
        (guardado ? '' : ' · SIN GUARDAR'),
    );
    for (const x of revisados.filter((r) => r.estado === 'distinto' || r.estado === 'vacia')) {
      console.log(`[llenado]   ${x.hoja}!${x.celda} ${x.estado}: se escribió ${JSON.stringify(x.texto ?? x.valor)}, quedó ${JSON.stringify(x.actual)}`);
    }

    return sendJson(res, 200, {
      // Ruta desde la carpeta del proyecto (dirLogs = <proyecto>/storage/logs/llenado).
      archivo: path.relative(path.resolve(dirLogs, '../../..'), archivo).replace(/\\/g, '/'),
      guardado,
      resumen,
      observaciones,
      problemas: revisados
        .filter((r) => r.estado === 'distinto' || r.estado === 'vacia')
        .map(({ id, hoja, celda, nombre, valor, texto, actual, estado }) => ({ id, hoja, celda, nombre, valor, texto, actual, estado })),
    });
  }

  return async function manejar(req, res, parts, idExcel) {
    if (parts.length === 4 && req.method === 'GET') return propuesta(res, idExcel);
    if (parts.length === 5 && parts[4] === 'registro' && req.method === 'POST') return registro(req, res, idExcel);
    return sendJson(res, 404, { error: 'No encontrado' });
  };
}
