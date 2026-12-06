// Rutas de plantillas (tipos de ficha), guía de llenado y chat con IA.
//
//   GET  /api/plantillas                       tipos de ficha disponibles
//   GET  /api/plantillas/:id                   guía: hoja, numerales, campos y documentos
//   GET  /api/plantillas/:id/secciones/:sec    texto del instructivo de un numeral (Markdown)
//   POST /api/plantillas/:id/chat              chat con IA (Server-Sent Events)
//        { mensajes: [{rol:'usuario'|'asistente', texto}], campo?, seccion?, archivo? }
//        archivo: id del Excel abierto; la IA recibe los archivos adjuntos a ese Excel.
//        eventos: {tipo:'fuentes'}, {tipo:'texto', texto}, {tipo:'fin'} | {tipo:'error'}
import { abrirSse, readJsonBody, sendJson } from '../http.mjs';
import { instruccionesSistema } from '../ia.mjs';

/**
 * @param {{
 *   registro: import('../conocimiento/registro.mjs').Registro | null,
 *   proveedor: any,
 *   maxChats: number,
 *   adjuntosParaIa: (idExcel: string) => Promise<Array<{ nombre: string, clase: string, mime: string, ruta: string }>>,
 * }} deps
 */
export function rutasPlantillas({ registro, proveedor, maxChats, adjuntosParaIa }) {
  let chatsActivos = 0;
  const ia = proveedor ? { proveedor: proveedor.nombre, modelo: proveedor.modelo } : null;

  async function chat(req, res, plantilla) {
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
    });
    const sistema = instruccionesSistema(plantilla.instruccionesIa());
    const adjuntos = typeof body.archivo === 'string' ? await adjuntosParaIa(body.archivo) : [];

    const sse = abrirSse(res);
    const corte = new AbortController();
    res.on('close', () => corte.abort());
    chatsActivos++;
    const t0 = Date.now();
    try {
      sse.enviar({ tipo: 'fuentes', fuentes: ctx.fuentes });
      for await (const trozo of proveedor.responder({ sistema, contexto: ctx.texto, mensajes, adjuntos, signal: corte.signal })) {
        sse.enviar({ tipo: 'texto', texto: trozo });
      }
      if (!corte.signal.aborted) sse.enviar({ tipo: 'fin', ms: Date.now() - t0 });
    } catch (e) {
      console.error(`[ia] ${plantilla.id}:`, e.message);
      if (!corte.signal.aborted) sse.enviar({ tipo: 'error', error: e.message || 'Error de la IA' });
    } finally {
      chatsActivos--;
      sse.cerrar();
    }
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

    if (parts.length === 3 && metodo === 'GET') return sendJson(res, 200, { ...plantilla.guia(), ia });
    if (parts[3] === 'secciones' && parts[4] && metodo === 'GET') {
      const id = decodeURIComponent(parts[4]);
      const markdown = plantilla.textoSeccion(id);
      if (markdown === null) return sendJson(res, 404, { error: 'Numeral no encontrado' });
      return sendJson(res, 200, { id, markdown });
    }
    if (parts[3] === 'chat' && parts.length === 4) {
      if (metodo !== 'POST') return sendJson(res, 405, { error: 'Método no permitido' });
      return chat(req, res, plantilla);
    }
    return sendJson(res, 404, { error: 'No encontrado' });
  };
}
