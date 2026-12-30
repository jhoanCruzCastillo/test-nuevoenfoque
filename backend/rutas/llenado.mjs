// Llenado de la ficha con los datos extraídos de los adjuntos.
//
//   GET  /api/files/:id/llenado            propuesta: campos con valor sugerido, conflictos, numerales sin datos
//   GET  /api/files/:id/llenado/avance     campos llenos / campos de ingreso (el de la revisión, con caché)
//   GET  /api/files/:id/llenado/revision   revisión del estado de la ficha: numerales sin llenar y errores
//                                          por subsanar (ver llenado/revision.mjs)
//   POST /api/files/:id/llenado/buscar     búsqueda dirigida en los archivos para un numeral que la revisión marca
//                                          (falta llenar o no cuadra): lo nuevo entra en la propuesta
//                                          y la respuesta dice qué quedó por llenar (`pendientes`, hallazgos.mjs)
//   GET  /api/files/:id/llenado/ajuste     ?hoja&celda: ajuste propuesto para un control del formato (ajuste.mjs)
//   POST /api/files/:id/llenado/ajuste-ia  { hoja, celda, mensaje }: la IA explica el control y propone cambios
//                                          con su razón (ajuste.mjs → ajusteConIA); no escribe nada
//   GET  /api/files/:id/llenado/celda      ?hoja&celda&desde: valor guardado de una celda, esperando el guardado
//                                          posterior a `desde` (para probar un ajuste en la ficha abierta)
//   GET  /api/files/:id/llenado/impacto    ?hoja&celda: qué decisiones y controles del formato mueve un campo y,
//                                          si es una lista, qué provoca cada opción (impacto.mjs)
//   …    /api/files/:id/llenado/analisis   análisis completo de la ficha, con guía de la IA (rutas/analisis.mjs)
//   POST /api/files/:id/llenado/registro   registro de un llenado hecho en el editor: el servidor espera a que
//                                          Collabora guarde, relee las celdas y anota las que no quedaron bien
//
// Los ítems traen su hoja (FICHA o un anexo); se verifican todas las hojas tocadas.
// Cada registro queda en storage/logs/llenado/<idExcel>/<fecha>.json y una línea de resumen en
// storage/logs/llenado.log (JSON por línea), para revisar errores y observaciones después.
import fsp from 'node:fs/promises';
import path from 'node:path';
import { readJsonBody, sendJson } from '../http.mjs';
import { esquemaListo } from '../llenado/tipos.mjs';
import { ajusteConIA, proponerAjuste } from '../llenado/ajuste.mjs';
import { consecuenciasDeOpciones, contextoDe, impactoDeCampo } from '../llenado/impacto.mjs';
import { bloquesDeCeldas } from '../llenado/dependencias.mjs';
import { mapaDe } from '../llenado/mapa.mjs';
import { armarPropuesta } from '../llenado/propuesta.mjs';
import { resumirBusqueda } from '../llenado/hallazgos.mjs';
import { revisarFicha } from '../llenado/revision.mjs';
import { iguales } from '../llenado/valores.mjs';
import { celdasTexto, leerHojas } from '../xlsx-celdas.mjs';
import { rutasAnalisis } from './analisis.mjs';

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
 *   origenEntre?: (idExcel: string, lista: any[]) => { id: string } | null | undefined,   ficha de origen de un 7A
 * }} deps
 */
export function rutasLlenado({ adjuntos, analizador, plantillaDe, rutaExcel, nombreExcel, dirLogs, origenEntre = () => undefined }) {
  /**
   * La propuesta de llenado con lo que la ficha tiene guardado ahora y lo que traen los análisis: la misma
   * para la pantalla de llenado y para decir qué dejó una búsqueda (así nunca dicen cosas distintas).
   */
  async function armar(idExcel, plantilla, esquema) {
    let actuales = new Map();
    try {
      // También las hojas de cálculo donde están los totales que se cotejan con los documentos.
      actuales = await leerHojas(rutaExcel(idExcel), [...new Set([...esquema.hojas, ...esquema.controles.map((k) => k.hoja)])]);
    } catch (e) {
      console.warn('[llenado] no se pudieron leer los valores actuales:', e.message);
    }
    const mapa = await mapaDe(plantilla, esquema);
    const lista = await adjuntos.listar(idExcel);
    return armarPropuesta({
      esquema,
      adjuntos: lista,
      origen: origenEntre(idExcel, lista)?.id ?? null,
      datosDe: (id) => analizador.datos(idExcel, id),
      // El texto de cada archivo (si se pudo extraer): para saber de qué alternativa habla una línea.
      textoDe: async (a) => {
        const ruta = adjuntos.rutaLectura(idExcel, a);
        return ruta ? fsp.readFile(ruta, 'utf8') : null;
      },
      actuales,
      decisivas: mapa.prioridad,
      calculan: mapa.calculan,
    });
  }

  const manejarAnalisis = rutasAnalisis({ adjuntos, analizador, plantillaDe, rutaExcel, armar, origenEntre });

  async function propuesta(res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const esquema = await esquemaListo(plantilla);
    const p = await armar(idExcel, plantilla, esquema);
    // Celdas con formato Texto: el editor las teclea sin el apóstrofo que conserva los ceros a la izquierda
    // (en ellas Calc lo guardaría como parte del valor).
    try {
      const esTexto = await celdasTexto(rutaExcel(idExcel), esquema.hojas);
      for (const c of p.campos) if (esTexto(c.hoja, c.celda)) c.texto = true;
    } catch (e) {
      console.warn('[llenado] no se pudieron leer los formatos de celda:', e.message);
    }
    // Campos que deciden el camino de la ficha: qué provoca cada opción (se muestra al elegir).
    const decisivos = p.campos.filter((c) => c.decide);
    if (decisivos.length)
      try {
        const ctx = await contextoDe({ plantilla, esquema, ruta: rutaExcel(idExcel) });
        const r = consecuenciasDeOpciones(ctx, decisivos.map((c) => ({ hoja: c.hoja, celda: c.celda, opciones: c.opciones.map((o) => o.valor) })));
        decisivos.forEach((c, i) => c.opciones.forEach((o, j) => r[i][j] && (o.consecuencia = r[i][j])));
      } catch (e) {
        console.warn('[llenado] consecuencias de las opciones:', e.message);
      }
    return sendJson(res, 200, p);
  }

  /** Avance de la ficha (campos llenos / campos de ingreso), el mismo de la revisión; se recalcula solo si cambió el archivo. */
  const avances = new Map(); // idExcel → { mtimeMs, avance }
  async function avance(res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    try {
      const ruta = rutaExcel(idExcel);
      const { mtimeMs } = await fsp.stat(ruta);
      const previo = avances.get(idExcel);
      if (previo?.mtimeMs === mtimeMs) return sendJson(res, 200, previo.avance);
      const { resumen } = await revisarFicha({ plantilla, esquema: await esquemaListo(plantilla), ruta });
      const r = { llenos: resumen.llenos, campos: resumen.campos, porcentaje: resumen.campos ? Math.round((resumen.llenos / resumen.campos) * 100) : 0 };
      avances.set(idExcel, { mtimeMs, avance: r });
      return sendJson(res, 200, r);
    } catch (e) {
      console.warn('[avance]', e.message);
      return sendJson(res, 500, { error: 'No se pudo leer la ficha' });
    }
  }

  async function revision(res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    try {
      return sendJson(res, 200, await revisarFicha({ plantilla, esquema: await esquemaListo(plantilla), ruta: rutaExcel(idExcel) }));
    } catch (e) {
      console.warn('[revision]', e.message);
      return sendJson(res, 500, { error: 'No se pudo leer la ficha para revisarla' });
    }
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

  /**
   * Bloques de la ficha a los que pertenece un punto de la revisión: por su numeral ("16.2" → "16") o, en un
   * anexo sin numeral, por su fila (el bloque del campo o la tabla más cercana por encima).
   */
  function bloquesDe(esquema, { numeral, hoja, fila }) {
    if (numeral) {
      const b = esquema.resolverBloques(numeral);
      if (b.length) return b;
    }
    let mejor = null;
    const ver = (b, h, f) => {
      if (h !== hoja || !Number.isInteger(f) || f > fila) return;
      if (!mejor || fila - f < mejor.d) mejor = { b, d: fila - f };
    };
    for (const [b, campos] of esquema.bloques) {
      if (!esquema.tieneBloque(b)) continue;
      for (const c of campos) ver(b, c.hoja ?? esquema.hoja, c.fila);
      for (const t of esquema.tablasDe.get(b) ?? []) ver(b, t.hoja, t.filaIni);
    }
    return mejor ? [mejor.b] : [];
  }

  async function buscar(req, res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const body = await readJsonBody(req);
    const esquema = await esquemaListo(plantilla);
    const propios = bloquesDe(esquema, { numeral: String(body.numeral ?? ''), hoja: String(body.hoja ?? esquema.hoja), fila: Number(body.fila) || 0 });
    // Celdas de las que depende el punto (las que muestra "Por qué"): se busca también en sus bloques, primero
    // en los de las que están vacías. Un error suele mostrarse en un numeral y nacer en otro (o en un anexo).
    const entradas = (Array.isArray(body.entradas) ? body.entradas : [])
      .filter((e) => e && typeof e.hoja === 'string' && /^[A-Z]{1,3}\d+$/.test(String(e.celda ?? '')))
      .slice(0, 12)
      .map((e) => ({ hoja: e.hoja, celda: String(e.celda), nombre: String(e.nombre ?? '').slice(0, 120), filaRotulo: e.filaRotulo ? String(e.filaRotulo).slice(0, 80) : null, falta: e.valor === null || e.valor === undefined || e.valor === '' || !!e.falta }));
    const vacias = entradas.filter((e) => e.falta);
    // Si faltan datos, se buscan donde faltan (no donde ya hay datos) y luego en el numeral donde se ve el
    // punto; si no falta ninguno, primero el numeral y luego donde están los datos de los que depende.
    const bloques = [
      ...new Set(vacias.length ? [...bloquesDeCeldas(esquema, vacias), ...propios] : [...propios, ...bloquesDeCeldas(esquema, entradas)]),
    ].slice(0, 4);
    if (!bloques.length) return sendJson(res, 400, { error: 'No se sabe a qué parte de la ficha corresponde este punto.' });
    const titulo = body.numeral ? `numeral ${body.numeral}${body.titulo ? ` (${body.titulo})` : ''}` : String(body.titulo ?? body.hoja ?? '');
    const describir = (e) => `«${e.nombre || e.celda}»${e.filaRotulo ? ` de la fila «${e.filaRotulo}»` : ''} (${e.hoja}, celda ${e.celda})`;
    const foco =
      `la revisión de la ficha marca en el ${titulo}${body.celda ? `, celda ${body.celda}` : ''}: «${String(body.mensaje ?? 'falta llenar').slice(0, 300)}».` +
      (vacias.length
        ? ` Lo causa que faltan estos datos, de los que depende: ${vacias.slice(0, 6).map(describir).join('; ')}. Búscalos en el documento; si son de una tabla, devuelve la fila con sus datos de identificación (nombre, tipo…) para ubicarla, aunque ya se haya leído antes.`
        : entradas.length
          ? ` Depende de: ${entradas.slice(0, 6).map(describir).join('; ')}.`
          : '');
    try {
      // Lo que cuenta para el usuario no es cuántos datos extrajo la IA, sino qué quedó por llenar: se compara
      // la propuesta de antes con la de después (un dato leído puede estar ya escrito en la ficha).
      const antes = await armar(idExcel, plantilla, esquema).catch(() => null);
      const r = await analizador.buscar(idExcel, bloques, foco);
      const despues = await armar(idExcel, plantilla, esquema);
      const punto = { numeral: String(body.numeral ?? ''), hoja: String(body.hoja ?? esquema.hoja), celda: String(body.celda ?? '') };
      const { hallazgos, ...resto } = r;
      const pendientes = resumirBusqueda({ esquema, punto, entradas, antes, despues, hallazgos });
      console.log(
        `[llenado] búsqueda para ${punto.numeral || punto.hoja} ${punto.celda}: por llenar ${pendientes.punto} del punto y ${pendientes.otros} de otros lugares; ${pendientes.yaEscritos} ya estaban escritos`,
      );
      return sendJson(res, 200, { ...resto, pendientes });
    } catch (e) {
      console.warn('[llenado] búsqueda:', e.message);
      return sendJson(res, 500, { error: e.message });
    }
  }

  async function ajuste(res, idExcel, q) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const hoja = q.get('hoja');
    const celda = String(q.get('celda') ?? '').toUpperCase();
    if (!hoja || !/^[A-Z]+\d+$/.test(celda)) return sendJson(res, 400, { error: 'Falta la celda' });
    try {
      return sendJson(res, 200, await proponerAjuste({ plantilla, esquema: await esquemaListo(plantilla), ruta: rutaExcel(idExcel), hoja, celda }));
    } catch (e) {
      console.warn('[llenado] ajuste:', e.message);
      return sendJson(res, 500, { error: 'No se pudo leer la ficha' });
    }
  }

  async function impacto(res, idExcel, q) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const hoja = q.get('hoja');
    const celda = String(q.get('celda') ?? '').toUpperCase();
    if (!hoja || !/^[A-Z]+\d+$/.test(celda)) return sendJson(res, 400, { error: 'Falta la celda' });
    try {
      return sendJson(res, 200, await impactoDeCampo({ plantilla, esquema: await esquemaListo(plantilla), ruta: rutaExcel(idExcel), hoja, celda }));
    } catch (e) {
      console.warn('[llenado] impacto:', e.message);
      return sendJson(res, 500, { error: 'No se pudo leer la ficha' });
    }
  }

  async function ajusteIA(req, res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    if (!analizador.proveedor) return sendJson(res, 503, { error: 'No hay un proveedor de IA configurado' });
    const body = await readJsonBody(req);
    const celdaCtl = String(body.celda ?? '').toUpperCase();
    if (!body.hoja || !/^[A-Z]+\d+$/.test(celdaCtl)) return sendJson(res, 400, { error: 'Falta la celda' });
    // Lo que dicen los archivos para cada campo, para que la IA proponga con datos y no invente.
    const documentos = new Map();
    for (const a of await adjuntos.listar(idExcel)) {
      const d = await analizador.datos(idExcel, a.id);
      for (const x of d?.datos ?? []) {
        if (!documentos.has(x.campo)) documentos.set(x.campo, []);
        documentos.get(x.campo).push({ valor: x.valor, archivo: a.nombre, cita: x.cita });
      }
    }
    try {
      const r = await ajusteConIA({
        plantilla,
        esquema: await esquemaListo(plantilla),
        ruta: rutaExcel(idExcel),
        hoja: String(body.hoja),
        celda: celdaCtl,
        mensaje: String(body.mensaje ?? '').slice(0, 400),
        proveedor: analizador.proveedor,
        modelo: analizador.modelo,
        ficha: plantilla.manifiesto.nombre,
        documentos,
      });
      return sendJson(res, 200, r);
    } catch (e) {
      console.warn('[llenado] ajuste con IA:', e.message);
      return sendJson(res, 500, { error: 'La IA no pudo proponer un ajuste. Intenta de nuevo.' });
    }
  }

  async function celda(res, idExcel, q) {
    const ruta = rutaExcel(idExcel);
    const hoja = q.get('hoja');
    const c = String(q.get('celda') ?? '').toUpperCase();
    if (!ruta || !hoja || !/^[A-Z]+\d+$/.test(c)) return sendJson(res, 400, { error: 'Falta la celda' });
    const desde = Number(q.get('desde')) || 0;
    const guardado = !desde || (await esperarGuardado(ruta, desde, 20_000));
    const m = (await leerHojas(ruta, [hoja])).get(hoja);
    return sendJson(res, 200, { guardado, valor: m?.get(c) ?? null });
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
    const q = new URL(req.url, 'http://x').searchParams;
    if (parts.length === 4 && req.method === 'GET') return propuesta(res, idExcel);
    if (parts[4] === 'analisis') return manejarAnalisis(req, res, parts, idExcel);
    if (parts.length === 5 && parts[4] === 'buscar' && req.method === 'POST') return buscar(req, res, idExcel);
    if (parts.length === 5 && parts[4] === 'ajuste' && req.method === 'GET') return ajuste(res, idExcel, q);
    if (parts.length === 5 && parts[4] === 'celda' && req.method === 'GET') return celda(res, idExcel, q);
    if (parts.length === 5 && parts[4] === 'impacto' && req.method === 'GET') return impacto(res, idExcel, q);
    if (parts.length === 5 && parts[4] === 'ajuste-ia' && req.method === 'POST') return ajusteIA(req, res, idExcel);
    if (parts.length === 5 && parts[4] === 'revision' && req.method === 'GET') return revision(res, idExcel);
    if (parts.length === 5 && parts[4] === 'avance' && req.method === 'GET') return avance(res, idExcel);
    if (parts.length === 5 && parts[4] === 'registro' && req.method === 'POST') return registro(req, res, idExcel);
    return sendJson(res, 404, { error: 'No encontrado' });
  };
}
