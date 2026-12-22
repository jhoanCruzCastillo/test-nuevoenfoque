// Rutas de plantillas (tipos de ficha), guía de llenado y chat con IA.
//
//   GET  /api/plantillas                       tipos de ficha disponibles
//   GET  /api/plantillas/:id                   guía: hoja, numerales, campos y documentos
//   GET  /api/plantillas/:id/secciones/:sec    texto del instructivo de un numeral (Markdown)
//   GET  /api/plantillas/:id/documentos/:doc   documento de referencia (PDF original) para verlo en la app
//   GET  /api/plantillas/:id/documentos/:doc/texto/:n  su texto extraído n (si el original no es un PDF)
//   POST /api/plantillas/:id/chat              chat con IA (Server-Sent Events)
//        { mensajes: [{rol:'usuario'|'asistente', texto}], campo?, seccion?, archivo?, hoja?, celda? }
//        archivo: id del Excel abierto; la IA recibe los archivos adjuntos a ese Excel y, con hoja/celda,
//        lo que ese campo decide y mueve en la ficha (impacto.mjs).
//        eventos: {tipo:'fuentes'}, {tipo:'texto', texto}, {tipo:'fin'} | {tipo:'error'}
import fs from 'node:fs';
import path from 'node:path';
import { pipeline } from 'node:stream/promises';
import { abrirSse, readJsonBody, sendJson } from '../http.mjs';
import { instruccionesSistema } from '../ia.mjs';
import { REGLAS_SOLO_PROPIOS, archivosCitados } from '../conocimiento/propios.mjs';

/**
 * @param {{
 *   registro: import('../conocimiento/registro.mjs').Registro | null,
 *   proveedor: any,
 *   maxChats: number,
 *   adjuntosParaIa: (idExcel: string) => Promise<Array<{ nombre: string, clase: string, mime: string, ruta: string }>>,
 *   impactoPara?: (idExcel: string, campo: { hoja: string, celda: string }) => Promise<string>,
 * }} deps
 */
export function rutasPlantillas({ registro, proveedor, maxChats, adjuntosParaIa, impactoPara = async () => '' }) {
  let chatsActivos = 0;
  const ia = proveedor ? { proveedor: proveedor.nombre, modelo: proveedor.modelo } : null;

  async function chat(req, res, plantilla) {
    // Ficha D1: solo se citan los archivos del usuario (conocimiento/propios.mjs).
    const soloPropios = req.soloPropios === true;
    if (!proveedor) return sendJson(res, 503, { error: 'No hay proveedor de IA configurado' });
    const body = await readJsonBody(req, 256 * 1024);
    const mensajes = Array.isArray(body.mensajes)
      ? body.mensajes
          .filter((m) => m && (m.rol === 'usuario' || m.rol === 'asistente') && typeof m.texto === 'string' && m.texto.trim())
          .slice(-20)
          .map((m) => ({ rol: m.rol, texto: m.texto.slice(0, 8000) }))
      : [];
    if (!mensajes.length || mensajes.at(-1).rol !== 'usuario') return sendJson(res, 400, { error: 'Falta el mensaje del usuario' });
    if (chatsActivos >= maxChats) return sendJson(res, 429, { error: 'Hay demasiadas consultas en curso, intenta en un momento' });

    const ctx = plantilla.contextoChat({
      campoId: typeof body.campo === 'string' ? body.campo : null,
      seccionId: typeof body.seccion === 'string' ? body.seccion : null,
      pregunta: mensajes.at(-1).texto,
      soloPropios,
    });
    const base = plantilla.instruccionesIa();
    const sistema = instruccionesSistema(soloPropios ? { ...base, reglas: [...base.reglas, REGLAS_SOLO_PROPIOS] } : base);
    const adjuntos = typeof body.archivo === 'string' ? await adjuntosParaIa(body.archivo) : [];
    // Consecuencias del campo en la ficha abierta (decisiones y controles que mueve).
    if (typeof body.archivo === 'string' && typeof body.hoja === 'string' && typeof body.celda === 'string' && /^[A-Z]+\d+$/.test(body.celda)) {
      try {
        const t = await impactoPara(body.archivo, { hoja: body.hoja, celda: body.celda });
        if (t) ctx.texto += `\n\n## Consecuencias de este campo en la ficha abierta\n${t}`;
      } catch (e) {
        console.warn('[ia] impacto del campo:', e.message);
      }
    }

    const sse = abrirSse(res);
    const corte = new AbortController();
    res.on('close', () => corte.abort());
    chatsActivos++;
    const t0 = Date.now();
    try {
      if (!soloPropios) sse.enviar({ tipo: 'fuentes', fuentes: ctx.fuentes });
      let respuesta = '';
      for await (const trozo of proveedor.responder({ sistema, contexto: ctx.texto, mensajes, adjuntos, signal: corte.signal })) {
        respuesta += trozo;
        sse.enviar({ tipo: 'texto', texto: trozo });
      }
      // Las fuentes de una ficha D1 son los archivos del usuario que la respuesta nombra.
      if (soloPropios && !corte.signal.aborted) sse.enviar({ tipo: 'fuentes', fuentes: archivosCitados(respuesta, adjuntos) });
      if (!corte.signal.aborted) sse.enviar({ tipo: 'fin', ms: Date.now() - t0 });
    } catch (e) {
      console.error(`[ia] ${plantilla.id}:`, e.message);
      if (!corte.signal.aborted) sse.enviar({ tipo: 'error', error: e.message || 'Error de la IA' });
    } finally {
      chatsActivos--;
      sse.cerrar();
    }
  }

  /** Un documento de la biblioteca que usa esta ficha (solo los del catálogo, nunca una ruta libre). */
  function documento(req, res, plantilla, parts) {
    if (req.soloPropios) return sendJson(res, 403, { error: 'Los documentos de referencia de la plataforma no se pueden abrir ni descargar.' });
    const doc = decodeURIComponent(parts[4]);
    const parte = parts[5] === 'texto' ? Number(parts[6] ?? 0) : 0;
    if (!plantilla.idsDocumentos.has(doc) || !Number.isInteger(parte) || parte < 0) return sendJson(res, 404, { error: 'Documento no encontrado' });
    const vista = registro.biblioteca.vista(doc, parte);
    if (!vista || (vista === 'txt') !== (parts[5] === 'texto')) return sendJson(res, 404, { error: 'Documento no disponible' });
    const ruta = registro.biblioteca.rutaVista(doc, parte);
    let tamano;
    try {
      tamano = fs.statSync(ruta).size;
    } catch {
      return sendJson(res, 404, { error: 'Documento no disponible' });
    }
    const nombre = path.basename(ruta);
    const cabeceras = {
      'Content-Type': vista === 'pdf' ? 'application/pdf' : 'text/plain; charset=utf-8',
      'Content-Length': tamano,
      'Content-Disposition': `inline; filename*=UTF-8''${encodeURIComponent(nombre)}`,
      'X-Content-Type-Options': 'nosniff',
      'Cache-Control': 'private, max-age=3600',
    };
    if (vista !== 'pdf') cabeceras['Content-Security-Policy'] = "default-src 'none'; sandbox";
    res.writeHead(200, cabeceras);
    return pipeline(fs.createReadStream(ruta), res).catch(() => {});
  }

  /** @param {string[]} parts ruta partida: ['api', 'plantillas', id?, ...] */
  return async function manejar(req, res, parts) {
    if (!registro) return sendJson(res, 503, { error: 'Base de conocimiento no disponible' });
    const metodo = req.method;
    if (parts.length === 2) {
      if (metodo !== 'GET') return sendJson(res, 405, { error: 'Método no permitido' });
      return sendJson(res, 200, { plantillas: registro.lista(), ia });
    }
    const plantilla = registro.get(decodeURIComponent(parts[2]));
    if (!plantilla) return sendJson(res, 404, { error: 'Tipo de ficha no encontrado' });

    if (parts.length === 3 && metodo === 'GET') {
      const guia = plantilla.guia();
      // Ficha D1: la guía va sin la lista de documentos de la biblioteca.
      return sendJson(res, 200, req.soloPropios ? { ...guia, documentos: [], pendientes: [], ia } : { ...guia, ia });
    }
    if (parts[3] === 'secciones' && parts[4] && metodo === 'GET') {
      const id = decodeURIComponent(parts[4]);
      const markdown = plantilla.textoSeccion(id);
      if (markdown === null) return sendJson(res, 404, { error: 'Numeral no encontrado' });
      return sendJson(res, 200, { id, markdown });
    }
    if (parts[3] === 'documentos' && parts[4] && metodo === 'GET') return documento(req, res, plantilla, parts);
    if (parts[3] === 'chat' && parts.length === 4) {
      if (metodo !== 'POST') return sendJson(res, 405, { error: 'Método no permitido' });
      return chat(req, res, plantilla);
    }
    return sendJson(res, 404, { error: 'No encontrado' });
  };
}
