import { checkAccess } from '../../../core/access';
import { assistantApi } from '../assistant-api';
import { Fuente, Mensaje } from '../models';

export type ChatEvent =
  | { tipo: 'texto'; texto: string }
  | { tipo: 'fuentes'; fuentes: Fuente[] }
  | { tipo: 'error'; error: string };

export interface ChatRequest {
  campo?: string;
  seccion?: string;
  archivo?: string; // id del Excel abierto: la IA recibe sus archivos adjuntos
  /** Hoja y celda del campo: con el Excel abierto, la IA recibe lo que ese campo decide y mueve. */
  hoja?: string;
  celda?: string;
  mensajes: Pick<Mensaje, 'rol' | 'texto'>[];
}

/** POST /api/plantillas/:id/chat: lee la respuesta en streaming (Server-Sent Events) evento por evento. */
export async function* streamChat(
  plantilla: string,
  req: ChatRequest,
  signal: AbortSignal,
): AsyncGenerator<ChatEvent> {
  const r = checkAccess(
    await fetch(assistantApi.chat(plantilla), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req),
      signal,
    }),
  );
  if (!r.ok || !r.body) {
    const j = await r.json().catch(() => ({}));
    throw new Error(j.error || `Error ${r.status}`);
  }
  const lector = r.body.pipeThrough(new TextDecoderStream()).getReader();
  let buf = '';
  while (true) {
    const { value, done } = await lector.read();
    if (done) return;
    buf += value;
    let i;
    while ((i = buf.indexOf('\n\n')) >= 0) {
      const bloque = buf.slice(0, i);
      buf = buf.slice(i + 2);
      const linea = bloque.split('\n').find((l) => l.startsWith('data: '));
      if (linea) yield JSON.parse(linea.slice(6)) as ChatEvent;
    }
  }
}
