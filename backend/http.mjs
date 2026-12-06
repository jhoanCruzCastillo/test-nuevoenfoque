// Utilidades HTTP compartidas por las rutas.

export function sendJson(res, status, data, extra = {}) {
  const body = JSON.stringify(data);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(body),
    'Cache-Control': 'no-store',
    ...extra,
  });
  res.end(body);
}

export async function readJsonBody(req, limit = 64 * 1024) {
  let size = 0;
  const chunks = [];
  for await (const c of req) {
    size += c.length;
    if (size > limit) throw Object.assign(new Error('cuerpo demasiado grande'), { status: 413 });
    chunks.push(c);
  }
  if (!size) return {};
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    throw Object.assign(new Error('JSON inválido'), { status: 400 });
  }
}

/** Abre una respuesta Server-Sent Events. Devuelve `enviar(obj)` y `cerrar()`. */
export function abrirSse(res, { latidoMs = 15000 } = {}) {
  res.writeHead(200, {
    'Content-Type': 'text/event-stream; charset=utf-8',
    'Cache-Control': 'no-store',
    Connection: 'keep-alive',
    'X-Accel-Buffering': 'no',
  });
  const latido = setInterval(() => res.write(': latido\n\n'), latidoMs);
  return {
    enviar: (o) => res.write(`data: ${JSON.stringify(o)}\n\n`),
    cerrar: () => {
      clearInterval(latido);
      res.end();
    },
  };
}
