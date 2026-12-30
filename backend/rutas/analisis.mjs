// Análisis de la ficha (pestaña «Análisis»): ver llenado/analisis.mjs.
//
//   GET  /api/files/:id/llenado/analisis            estado de ahora: observaciones en orden, con la guía del
//                                                   último análisis; sin IA, es rápido (se usa para «comprobar
//                                                   de nuevo» después de corregir algo)
//   POST /api/files/:id/llenado/analisis            { rehacer?, modo? } inicia el análisis en segundo plano; el
//                                                   avance se lee con GET (estado: 'analizando', progreso).
//                                                   modo 'rapido' (por defecto): ajustes calculados + guías de
//                                                   la IA. 'profundo': además el alcance del proyecto y el
//                                                   veredicto de la IA (ver llenado/profundo.mjs)
//   POST /api/files/:id/llenado/analisis/descartar  { id, firma, quitar? } el usuario decide dejar la ficha
//                                                   como está en un dato que sus archivos dicen distinto
//   POST /api/files/:id/llenado/analisis/marcar     { id, firma, quitar? } estado de una observación: el usuario
//                                                   la marca como solucionada (o la devuelve a pendiente). Sale
//                                                   de las pendientes y pasa a «Corregidos»; la plataforma no lo
//                                                   comprueba, y así se le dice
//
// Lo que cuesta (guías de la IA, ajustes) se guarda en storage/adjuntos/<idExcel>/analisis.json, por id de
// observación y con su firma: si la observación cambia, el ajuste guardado ya no se usa y la guía se marca
// como anterior.
import fsp from 'node:fs/promises';
import path from 'node:path';
import { readJsonBody, sendJson } from '../http.mjs';
import { guiar, llevaGuia, observacionesDe, ordenar } from '../llenado/analisis.mjs';
import { sinBiblioteca } from '../conocimiento/propios.mjs';
import { proponerAjuste } from '../llenado/ajuste.mjs';
import { revisarFicha } from '../llenado/revision.mjs';
import { esquemaListo } from '../llenado/tipos.mjs';
import { configProfundo, determinarAlcance, efectosDelAlcance, firmaDe, hallazgosComoObs, veredicto } from '../llenado/profundo.mjs';
import { leerHojas } from '../xlsx-celdas.mjs';
import { coincidencia, reglasDeOrigen, textoDeOrigen } from '../ficha-origen.mjs';

const MAX_AJUSTES = 20; // controles a los que se les calcula el ajuste en el análisis completo
const MAX_CORREGIDAS = 200; // historial de observaciones que se corrigieron en la ficha
const MAX_APARTADOS = 30; // hallazgos de la IA que el usuario marcó solucionados (para que no se repitan)

/**
 * @param {{
 *   adjuntos: import('../adjuntos.mjs').Adjuntos,
 *   analizador: import('../llenado/analizador.mjs').Analizador,
 *   plantillaDe: (idExcel: string) => any,
 *   rutaExcel: (idExcel: string) => string | null,
 *   armar: (idExcel: string, plantilla: any, esquema: any) => Promise<any>,   la propuesta de llenado
 *   origenEntre?: (idExcel: string, lista: any[]) => any,   la ficha de la que sale un Formato 7A (undefined en los demás)
 * }} deps
 */
export function rutasAnalisis({ adjuntos, analizador, plantillaDe, rutaExcel, armar, origenEntre = () => undefined }) {
  /** La ficha de origen de un 7A con lo que dejó su lectura (faltantes, avisos); null = sin identificar; undefined = no aplica. */
  async function origenDeExcel(idExcel, lista) {
    const o = origenEntre(idExcel, lista);
    if (!o) return o;
    const a = lista.find((x) => x.id === o.id);
    const d = await analizador.datos(idExcel, o.id).catch(() => null);
    return { ...o, archivo: a.nombre, datos: a.analisis?.campos ?? 0, generado: d?.generado ?? null };
  }

  /** Análisis en curso por Excel: { progreso, error? } */
  const trabajos = new Map();
  const archivo = (idExcel) => path.join(adjuntos.carpeta(idExcel), 'analisis.json');

  async function leerGuardado(idExcel) {
    try {
      const j = JSON.parse(await fsp.readFile(archivo(idExcel), 'utf8'));
      return {
        generado: j.generado ?? null,
        guias: j.guias ?? {},
        descartadas: j.descartadas ?? {},
        marcadas: j.marcadas ?? {},
        vistas: j.vistas ?? [],
        corregidas: j.corregidas ?? [],
        fallas: j.fallas ?? [],
        profundo: j.profundo ?? null,
      };
    } catch {
      return { generado: null, guias: {}, descartadas: {}, marcadas: {}, vistas: [], corregidas: [], fallas: [], profundo: null };
    }
  }
  async function guardar(idExcel, datos) {
    await fsp.mkdir(adjuntos.carpeta(idExcel), { recursive: true });
    const tmp = `${archivo(idExcel)}.tmp`;
    await fsp.writeFile(tmp, JSON.stringify(datos));
    await fsp.rename(tmp, archivo(idExcel));
  }

  /**
   * Observaciones de ahora, en orden (sin IA). Con el alcance del último análisis profundo: las marcas de la
   * ficha que lo contradicen son observaciones, y lo que no aplica al proyecto queda marcado `fueraDeAlcance`.
   * `hallazgos`: los del último veredicto, que también son observaciones (van al final).
   */
  async function observar(idExcel, plantilla, esquema, alcance = null, hallazgos = null) {
    const [revision, propuesta, lista] = await Promise.all([
      revisarFicha({ plantilla, esquema, ruta: rutaExcel(idExcel) }),
      armar(idExcel, plantilla, esquema),
      adjuntos.listar(idExcel),
    ]);
    const origen = await origenDeExcel(idExcel, lista);
    let obs = observacionesDe({ esquema, revision, propuesta, adjuntos: lista, origen });
    const config = configProfundo(plantilla);
    let fuera = new Map();
    let actuales = null;
    if (config?.alcance && alcance?.length) {
      actuales = await leerHojas(rutaExcel(idExcel), esquema.hojas);
      const ef = efectosDelAlcance({ plantilla, config, alcance, actuales, obs });
      obs = [...ef.nuevas, ...obs];
      fuera = ef.fuera;
    }
    obs = ordenar([...obs, ...hallazgosComoObs(hallazgos, { esquema, archivos: lista })], esquema);
    for (const o of obs) if (fuera.has(o.id)) o.fueraDeAlcance = fuera.get(o.id);
    return { obs, revision, propuesta, archivos: lista.length, lista, fuera, actuales, origen };
  }

  /** Lo que ve el usuario: las observaciones de ahora con lo guardado del último análisis completo. */
  function componer({ obs, revision, propuesta, archivos, lista, origen }, g) {
    const ids = new Set(obs.map((o) => o.id));
    const pf = g.profundo;
    const observaciones = obs.map(({ firma, ...o }) => {
      const x = g.guias[o.id];
      const igual = x?.firma === firma;
      const na = pf?.veredicto?.noAplican?.[o.id];
      return {
        ...o,
        firma,
        guia: x?.guia ?? null,
        // La observación cambió desde el análisis: la guía sigue orientando, pero es de antes.
        guiaAnterior: !!x?.guia && !igual,
        ajuste: igual ? (x.ajuste ?? null) : null,
        descartada: g.descartadas[o.id] === firma,
        // El usuario la marcó como solucionada (vale mientras la observación diga lo mismo).
        marcada: g.marcadas[o.id] === firma,
        fueraDeAlcance: o.fueraDeAlcance ?? null,
        // Sugerencia del veredicto: la IA cree que no aplica al proyecto (decide el usuario).
        noAplica: na && na.firma === firma ? { motivo: na.motivo, fuente: na.fuente } : null,
      };
    });
    const pendientes = observaciones.filter((o) => !o.descartada && !o.marcada && !o.fueraDeAlcance);
    // Las que estuvieron en algún análisis y ya no están: se corrigieron en la ficha (comprobado).
    const resueltas = [];
    const yaVistas = new Set();
    for (const v of [...g.vistas, ...g.corregidas]) {
      if (ids.has(v.id) || yaVistas.has(v.id)) continue;
      yaVistas.add(v.id);
      resueltas.push(v);
    }
    return {
      estado: g.generado ? 'listo' : 'nunca',
      generado: g.generado,
      revisado: new Date().toISOString(),
      ia: !!analizador.proveedor,
      // Solo en un Formato 7A: de qué ficha sale y cuánto coincide con ella.
      ...(origen ? { origen: { tipo: origen.tipo, nombre: origen.nombre, ...coincidencia(origen, propuesta) } } : {}),
      observaciones,
      resueltas,
      resumen: {
        pendientes: pendientes.length,
        descartadas: observaciones.filter((o) => o.descartada).length,
        marcadas: observaciones.filter((o) => o.marcada && !o.descartada && !o.fueraDeAlcance).length,
        fueraDeAlcance: observaciones.filter((o) => o.fueraDeAlcance).length,
        sinGuia: pendientes.filter((o) => llevaGuia(o.clase) && (!o.guia || o.guiaAnterior)).length,
        nuevos: propuesta.resumen?.nuevos ?? 0,
        archivos,
        campos: revision.resumen?.campos ?? 0,
        llenos: revision.resumen?.llenos ?? 0,
      },
      profundo: pf
        ? {
            generado: pf.generado,
            alcance: pf.alcance ?? [],
            veredicto: pf.veredicto
              ? {
                  ...pf.veredicto,
                  noAplican: undefined,
                  // «Lista» dejando de lado lo que el usuario apartó: se dice así.
                  titulo: pf.veredicto.estado === 'lista' && pf.veredicto.apartadas ? (origen === undefined ? 'Según lo que marcaste, la ficha estaría lista' : 'Según lo que marcaste, el formato estaría listo') : pf.veredicto.titulo,
                }
              : null,
            // La ficha cambió desde el veredicto (otras observaciones pendientes) o cambiaron los archivos.
            vigente: pf.firma === firmaDe(pendientes),
            error: pf.error ?? null,
            archivosCambiaron: (pf.archivos ?? []).join(',') !== (lista ?? []).filter((a) => a.estado === 'listo').map((a) => a.id).sort().join(','),
          }
        : null,
    };
  }

  async function estado(res, idExcel, soloPropios = false) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const t = trabajos.get(idExcel);
    if (t && !t.error) return sendJson(res, 200, { estado: 'analizando', progreso: t.progreso, modo: t.modo });
    try {
      const esquema = await esquemaListo(plantilla);
      const g = await leerGuardado(idExcel);
      const r = componer(await observar(idExcel, plantilla, esquema, g.profundo?.alcance, g.profundo?.veredicto?.hallazgos), g);
      if (t?.error) {
        r.error = t.error;
        trabajos.delete(idExcel);
      }
      // Ficha D1: sin los documentos de la biblioteca que acompañan a las guías (conocimiento/propios.mjs).
      return sendJson(res, 200, soloPropios ? sinBiblioteca(r) : r);
    } catch (e) {
      console.warn('[analisis]', e.message);
      return sendJson(res, 500, { error: 'No se pudo leer la ficha para analizarla' });
    }
  }

  async function completo(idExcel, plantilla, { rehacer, profundo }) {
    const t = trabajos.get(idExcel);
    const avance = (paso, hechos = 0, total = 0) => (t.progreso = { paso, hechos, total });
    const t0 = Date.now();
    // En un Formato 7A «la ficha» es la de origen.
    const este = plantilla.manifiesto.origen ? 'tu formato' : 'tu ficha';
    avance(plantilla.manifiesto.origen ? 'Comparando el formato con la ficha de la que se origina' : 'Revisando la ficha y tus archivos');
    const esquema = await esquemaListo(plantilla);
    const g = await leerGuardado(idExcel);
    const config = configProfundo(plantilla);
    // Profundo, primero el alcance: lo que no aplica al proyecto no necesita guía.
    let alcance = g.profundo?.alcance ?? null;
    let fallaProfundo = null;
    let archivosAlcance = g.profundo?.archivos ?? [];
    if (profundo && config?.alcance && analizador.proveedor) {
      avance('La IA está viendo qué interviene tu proyecto según tus archivos');
      try {
        const actuales = await leerHojas(rutaExcel(idExcel), esquema.hojas);
        const r = await determinarAlcance({ plantilla, config, actuales, adjuntos, analizador, idExcel, proveedor: analizador.proveedor });
        alcance = r.alcance;
        archivosAlcance = r.archivos;
      } catch (e) {
        console.warn(`[analisis] ${idExcel}: alcance: ${e.message}`);
        fallaProfundo = 'No se pudo revisar el alcance del proyecto con tus archivos.';
      }
    }
    // Los hallazgos del veredicto anterior siguen siendo observaciones hasta que haya un veredicto nuevo.
    const hallazgosPrevios = hallazgosComoObs(g.profundo?.veredicto?.hallazgos);
    const haraVeredicto = profundo && !!analizador.proveedor;
    const ahora = await observar(idExcel, plantilla, esquema, alcance, haraVeredicto ? null : g.profundo?.veredicto?.hallazgos);
    const guias = {};
    // Lo guardado que sigue valiendo (misma observación, mismo texto) no se vuelve a calcular.
    const vale = (o) => !rehacer && g.guias[o.id]?.firma === o.firma;
    for (const o of ahora.obs) if (vale(o)) guias[o.id] = g.guias[o.id];

    // Ajuste de cada control que no cuadra, calculado con las fórmulas de la ficha (sin IA).
    const controles = ahora.obs.filter((o) => o.tipo === 'control' && !guias[o.id]?.ajuste).slice(0, MAX_AJUSTES);
    const ajustes = new Map();
    for (const [i, o] of controles.entries()) {
      avance('Calculando qué haría cuadrar cada control', i, controles.length);
      try {
        ajustes.set(o.id, await proponerAjuste({ plantilla, esquema, ruta: rutaExcel(idExcel), hoja: o.hoja, celda: o.celda }));
      } catch (e) {
        console.warn(`[analisis] ajuste de ${o.hoja}!${o.celda}: ${e.message}`);
      }
    }

    // Guías de la IA para lo que no tiene una vigente.
    const porGuiar = ahora.obs.filter((o) => llevaGuia(o.clase) && !guias[o.id]?.guia && !o.fueraDeAlcance);
    let hechas = { guias: new Map(), fallas: [], llamadas: 0 };
    if (analizador.proveedor && porGuiar.length) {
      avance('La IA está preparando la guía de cada observación', 0, porGuiar.length);
      // Lo que dicen los archivos para cada campo (igual que «Proponer con IA»), para que la IA no invente.
      const documentos = new Map();
      for (const a of await adjuntos.listar(idExcel)) {
        const d = await analizador.datos(idExcel, a.id);
        for (const x of d?.datos ?? []) {
          if (!documentos.has(x.campo)) documentos.set(x.campo, []);
          documentos.get(x.campo).push({ valor: x.valor, archivo: a.nombre, cita: x.cita });
        }
      }
      const actuales = await leerHojas(rutaExcel(idExcel), esquema.hojas);
      hechas = await guiar({
        plantilla,
        esquema,
        observaciones: porGuiar,
        actuales,
        documentos,
        proveedor: analizador.proveedor,
        reglas: ahora.origen === undefined ? '' : reglasDeOrigen(ahora.origen),
        alAvanzar: (h, n) => avance('La IA está preparando la guía de cada observación', h, n),
      });
    }
    for (const o of ahora.obs) {
      const guia = hechas.guias.get(o.id) ?? guias[o.id]?.guia ?? null;
      const ajuste = ajustes.get(o.id) ?? guias[o.id]?.ajuste ?? null;
      if (guia || ajuste) guias[o.id] = { firma: o.firma, guia, ajuste };
    }
    // Las decisiones del usuario se conservan mientras la observación diga lo mismo.
    const descartadas = Object.fromEntries(ahora.obs.filter((o) => g.descartadas[o.id] === o.firma).map((o) => [o.id, o.firma]));
    const marcadas = Object.fromEntries(ahora.obs.filter((o) => g.marcadas[o.id] === o.firma).map((o) => [o.id, o.firma]));
    // Lo que se corrigió en la ficha desde algún análisis (ya no está entre las observaciones): se acumula.
    const idsAhora = new Set(ahora.obs.map((o) => o.id));
    const fecha = new Date().toISOString();
    const corregidas = [];
    const yaCorregidas = new Set();
    for (const v of [...g.vistas.map((x) => ({ ...x, fecha })), ...g.corregidas]) {
      if (idsAhora.has(v.id) || yaCorregidas.has(v.id) || corregidas.length >= MAX_CORREGIDAS) continue;
      yaCorregidas.add(v.id);
      corregidas.push(v);
    }

    // Profundo: el veredicto, con lo que sigue pendiente (y su guía).
    let pf = g.profundo ?? null;
    if (profundo && analizador.proveedor) {
      avance(`La IA está preparando el veredicto de ${este}`);
      const apartada = (o) => descartadas[o.id] === o.firma || marcadas[o.id] === o.firma;
      const pendientes = ahora.obs
        .filter((o) => !o.fueraDeAlcance && !apartada(o))
        .map((o) => ({ ...o, guia: guias[o.id]?.guia ?? null }));
      // Lo que el usuario apartó: observaciones de ahora y hallazgos de veredictos anteriores que marcó
      // como solucionados (para que la IA no los repita).
      const hallazgosApartados = [
        ...hallazgosPrevios.filter((h) => g.marcadas[h.id] === h.firma).map((h) => ({ numeral: h.numeral, titulo: h.titulo, mensaje: h.mensaje })),
        ...(g.profundo?.apartados ?? []),
      ].slice(0, MAX_APARTADOS);
      const apartadas = [...ahora.obs.filter((o) => !o.fueraDeAlcance && apartada(o)), ...hallazgosApartados];
      const actuales = ahora.actuales ?? (await leerHojas(rutaExcel(idExcel), esquema.hojas));
      let v = null;
      try {
        v = await veredicto({
        plantilla,
        esquema,
        config,
        alcance: alcance ?? [],
        pendientes,
        apartadas,
        fuera: ahora.fuera,
        revision: ahora.revision,
        actuales,
        archivos: ahora.lista,
        proveedor: analizador.proveedor,
        adjuntos,
        analizador,
        idExcel,
        reglas: ahora.origen === undefined ? '' : reglasDeOrigen(ahora.origen),
        deOrigen: ahora.origen ? textoDeOrigen(ahora.origen, ahora.propuesta) : '',
        });
      } catch (e) {
        console.warn(`[analisis] ${idExcel}: veredicto: ${e.message}`);
        fallaProfundo = 'No se pudo preparar el veredicto. Intenta el análisis profundo de nuevo.';
      }
      if (v) {
        // Los hallazgos nuevos son observaciones pendientes desde ya (salvo uno idéntico que siga marcado).
        const nuevos = hallazgosComoObs(v.hallazgos);
        for (const h of nuevos) if (g.marcadas[h.id] === h.firma) marcadas[h.id] = h.firma;
        pf = {
          generado: new Date().toISOString(),
          alcance: alcance ?? [],
          archivos: archivosAlcance,
          veredicto: v,
          firma: firmaDe([...pendientes, ...nuevos.filter((h) => marcadas[h.id] !== h.firma)]),
          apartados: hallazgosApartados,
          error: fallaProfundo,
        };
      } else {
        // Sin veredicto nuevo siguen valiendo los hallazgos del anterior y sus marcas.
        for (const h of hallazgosPrevios) if (g.marcadas[h.id] === h.firma) marcadas[h.id] = h.firma;
        pf = { ...(pf ?? {}), alcance: alcance ?? [], archivos: archivosAlcance, error: fallaProfundo };
      }
      if (v) console.log(`[analisis] ${idExcel}: veredicto «${v.estado}», ${Object.keys(v.noAplican).length} sugeridas como no aplica, ${v.hallazgos.length} hallazgos, ${ahora.fuera.size} fuera del alcance`);
    } else if (pf && alcance !== pf.alcance) pf = { ...pf, alcance };
    await guardar(idExcel, {
      version: 1,
      generado: new Date().toISOString(),
      guias,
      descartadas,
      marcadas,
      // Un hallazgo de la IA que deja de salir no está «comprobado»: no entra al historial de corregidas.
      vistas: ahora.obs.filter((o) => o.clase !== 'hallazgo').map((o) => ({ id: o.id, clase: o.clase, numeral: o.numeral, titulo: o.titulo, mensaje: o.mensaje })),
      corregidas,
      fallas: hechas.fallas,
      profundo: pf,
    });
    console.log(
      `[analisis] ${idExcel}: ${ahora.obs.length} observaciones, ${hechas.guias.size} guías nuevas en ${hechas.llamadas} llamadas` +
        (hechas.fallas.length ? `, ${hechas.fallas.length} sin guía` : '') +
        `, ${ajustes.size} ajustes · ${((Date.now() - t0) / 1000).toFixed(1)} s`,
    );
  }

  async function iniciar(req, res, idExcel) {
    const plantilla = plantillaDe(idExcel);
    if (!plantilla) return sendJson(res, 409, { error: 'No se reconoció el tipo de ficha de este Excel' });
    const body = await readJsonBody(req);
    const previo = trabajos.get(idExcel);
    if (previo && !previo.error) return sendJson(res, 200, { estado: 'analizando', progreso: previo.progreso, modo: previo.modo });
    const modo = body.modo === 'profundo' ? 'profundo' : 'rapido';
    const t = { progreso: { paso: 'Empezando', hechos: 0, total: 0 }, modo };
    trabajos.set(idExcel, t);
    completo(idExcel, plantilla, { rehacer: !!body.rehacer, profundo: modo === 'profundo' })
      .then(() => trabajos.delete(idExcel))
      .catch((e) => {
        console.warn('[analisis]', e.message);
        t.error = 'No se pudo terminar el análisis. Intenta de nuevo.';
      });
    return sendJson(res, 202, { estado: 'analizando', progreso: t.progreso, modo });
  }

  async function descartar(req, res, idExcel) {
    const body = await readJsonBody(req);
    const id = String(body.id ?? '');
    if (!id) return sendJson(res, 400, { error: 'Falta la observación' });
    const g = await leerGuardado(idExcel);
    if (body.quitar) delete g.descartadas[id];
    else g.descartadas[id] = String(body.firma ?? '');
    await guardar(idExcel, { version: 1, ...g });
    return sendJson(res, 200, { ok: true });
  }

  /** Estado de una observación: el usuario la marca como solucionada, o la devuelve a pendiente. */
  async function marcar(req, res, idExcel) {
    const body = await readJsonBody(req);
    const id = String(body.id ?? '');
    if (!id) return sendJson(res, 400, { error: 'Falta la observación' });
    if (trabajos.has(idExcel) && !trabajos.get(idExcel).error) return sendJson(res, 409, { error: 'Espera a que termine el análisis en curso.' });
    const g = await leerGuardado(idExcel);
    if (body.quitar) delete g.marcadas[id];
    else g.marcadas[id] = String(body.firma ?? '');
    await guardar(idExcel, { version: 1, ...g });
    return sendJson(res, 200, { ok: true });
  }

  /** @param {string[]} parts ['api', 'files', id, 'llenado', 'analisis', …] */
  return async function manejar(req, res, parts, idExcel) {
    if (parts.length === 5 && req.method === 'GET') return estado(res, idExcel, req.soloPropios === true);
    if (parts.length === 5 && req.method === 'POST') return iniciar(req, res, idExcel);
    if (parts.length === 6 && parts[5] === 'descartar' && req.method === 'POST') return descartar(req, res, idExcel);
    if (parts.length === 6 && parts[5] === 'marcar' && req.method === 'POST') return marcar(req, res, idExcel);
    return sendJson(res, 404, { error: 'No encontrado' });
  };
}
