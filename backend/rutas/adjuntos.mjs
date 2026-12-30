// Rutas de los archivos que se le pasan a la IA, colgadas de cada Excel:
//
//   GET    /api/files/:id/adjuntos            lista
//   POST   /api/files/:id/adjuntos            subir (multipart, campo "file"; ?origen=chat si viene del chat)
//   POST   /api/files/:id/adjuntos/:adj/analizar  volver a extraer sus datos para la ficha
//   POST   /api/files/:id/adjuntos/:adj/origen    en un Formato 7A, es la ficha o el perfil del que sale
//   GET    /api/files/:id/adjuntos/:adj       descargar / ver el original
//   DELETE /api/files/:id/adjuntos/:adj       quitar
import fs from 'node:fs';
import { pipeline } from 'node:stream/promises';
import Busboy from 'busboy';
import { Adjuntos, EXTENSIONES_ADJUNTOS } from '../adjuntos.mjs';
import { sendJson } from '../http.mjs';

const limpiarNombre = (n) =>
  String(n || '')
    .replace(/[\u0000-\u001f<>:"/\\|?*]+/g, '_')
    .trim()
    .slice(0, 200) || 'archivo';

/**
 * @param {{
 *   adjuntos: Adjuntos,
 *   analizar: (idExcel: string, rec: any) => void,
 *   asegurar?: (idExcel: string) => Promise<void>,   pone la ficha de origen de un 7A si todavía no está
 *   origenEntre?: (idExcel: string, lista: any[]) => object | null | undefined,   la ficha de origen (ficha-origen.mjs)
 * }} deps
 */
export function rutasAdjuntos({ adjuntos, analizar, asegurar = async () => {}, origenEntre = () => undefined }) {
  function subir(req, res, idExcel) {
    const origen = new URL(req.url, 'http://x').searchParams.get('origen') === 'chat' ? 'chat' : 'archivos';
    let bb;
    try {
      bb = Busboy({ headers: req.headers, limits: { files: 1, fileSize: adjuntos.maxMb * 1024 * 1024, fields: 2 } });
    } catch {
      return sendJson(res, 400, { error: 'Se esperaba multipart/form-data' });
    }
    let tarea = null;
    bb.on('file', (_campo, stream, info) => {
      const nombre = limpiarNombre(Buffer.from(info.filename || '', 'latin1').toString('utf8'));
      tarea = adjuntos.agregar(idExcel, nombre, stream, origen);
      tarea.catch(() => stream.resume());
    });
    bb.on('close', async () => {
      if (!tarea) return sendJson(res, 400, { error: 'No se recibió ningún archivo (campo "file")' });
      try {
        const rec = await tarea;
        console.log(`[adjuntos] ${rec.nombre} (${rec.tamano} B) -> ${idExcel}/${rec.id}`);
        sendJson(res, 201, Adjuntos.publico(rec));
      } catch (e) {
        if (!e.status) console.error('[adjuntos] subida:', e);
        sendJson(res, e.status || 500, { error: e.message });
      }
    });
    bb.on('error', (e) => !res.headersSent && sendJson(res, 400, { error: e.message }));
    req.pipe(bb);
  }

  /** @param {string[]} parts ['api', 'files', idExcel, 'adjuntos', idAdjunto?] */
  return async function manejar(req, res, parts, idExcel) {
    const metodo = req.method;
    if (parts.length === 4) {
      if (metodo === 'GET') {
        await asegurar(idExcel);
        const lista = await adjuntos.listar(idExcel);
        return sendJson(res, 200, { adjuntos: lista.map(Adjuntos.publico), origen: origenEntre(idExcel, lista), maxMb: adjuntos.maxMb, maximo: adjuntos.maxPorArchivo, extensiones: EXTENSIONES_ADJUNTOS });
      }
      if (metodo === 'POST') return subir(req, res, idExcel);
      return sendJson(res, 405, { error: 'Método no permitido' });
    }
    const a = await adjuntos.buscar(idExcel, parts[4]);
    if (!a) return sendJson(res, 404, { error: 'Archivo no encontrado' });
    if (parts[5] === 'analizar' && parts.length === 6 && metodo === 'POST') {
      // No se pudo leer su contenido: se vuelve a leer y, si sale, se analiza solo (como al subirlo).
      if (a.estado === 'error') {
        await adjuntos.releer(idExcel, a.id);
        return sendJson(res, 202, { ok: true, releyendo: true });
      }
      if (a.estado !== 'listo') return sendJson(res, 409, { error: 'El archivo todavía no está listo' });
      analizar(idExcel, a);
      return sendJson(res, 202, { ok: true });
    }
    if (parts[5] === 'origen' && parts.length === 6 && metodo === 'POST') {
      const lista = await adjuntos.listar(idExcel);
      const hoy = origenEntre(idExcel, lista);
      if (hoy === undefined) return sendJson(res, 409, { error: 'Este formato no sale de otra ficha' });
      if (hoy?.como === 'plataforma') return sendJson(res, 409, { error: 'La ficha de origen es la del proyecto elegido en la plataforma' });
      await adjuntos.cambiar(idExcel, (l) => l.forEach((x) => (x.id === a.id ? (x.rol = 'origen') : delete x.rol)));
      return sendJson(res, 200, { ok: true });
    }
    if (parts.length > 5) return sendJson(res, 404, { error: 'No encontrado' });
    if (metodo === 'DELETE') {
      if (a.ficha?.como === 'plataforma') return sendJson(res, 409, { error: 'Es la ficha de la que sale este formato: no se quita' });
      await adjuntos.quitar(idExcel, a.id);
      return sendJson(res, 200, { ok: true });
    }
    if (metodo === 'GET') {
      const cabeceras = {
        'Content-Type': Adjuntos.tipo(a.ext)?.mime ?? 'application/octet-stream',
        'Content-Length': a.tamano,
        'Content-Disposition': `inline; filename*=UTF-8''${encodeURIComponent(a.nombre)}`,
        'X-Content-Type-Options': 'nosniff',
        'Cache-Control': 'private, max-age=300',
      };
      // Abierto en otra pestaña: que un archivo subido no pueda ejecutar nada en este origen.
      // (El visor de PDF de Chrome no carga con "sandbox"; un PDF no ejecuta scripts en el origen.)
      if (a.ext !== 'pdf') cabeceras['Content-Security-Policy'] = "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; sandbox";
      res.writeHead(200, cabeceras);
      return pipeline(fs.createReadStream(adjuntos.ruta(idExcel, a)), res).catch(() => {});
    }
    return sendJson(res, 405, { error: 'Método no permitido' });
  };
}
