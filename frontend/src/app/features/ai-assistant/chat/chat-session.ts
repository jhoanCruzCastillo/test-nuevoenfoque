import { Injectable, OnDestroy, inject, signal } from '@angular/core';
import { AttachmentsService, claseDe } from '../files/attachments.service';
import { GuideService } from '../guide.service';
import { AdjuntoRef, Campo, Fuente, Mensaje } from '../models';
import { streamChat } from './chat-api';

/** Conversación con la IA de un editor abierto (vive mientras el editor esté abierto). */
@Injectable()
export class ChatSession implements OnDestroy {
  private readonly guide = inject(GuideService);
  private readonly attachments = inject(AttachmentsService);
  readonly messages = signal<Mensaje[]>([]);
  readonly thinking = signal(false);
  private abort: AbortController | null = null;
  private nextId = 1;

  ngOnDestroy() {
    this.abort?.abort();
  }

  stop() {
    this.abort?.abort();
  }

  /** Nueva conversación (con `force`, aunque la IA esté respondiendo: se corta). */
  reset(force = false) {
    if (force) this.abort?.abort();
    else if (this.thinking()) return;
    this.messages.set([]);
  }

  /**
   * Archivos enviados por el chat: quedan en la pestaña Archivos, el servidor los lee y extrae sus
   * datos para la ficha; la tarjeta de análisis muestra el avance y ofrece llenar.
   */
  async sendFiles(files: File[]) {
    if (!files.length) return;
    const refs: AdjuntoRef[] = files.map((f) => ({
      id: null,
      nombre: f.name,
      clase: claseDe(f.name),
    }));
    const msg = this.push({ rol: 'usuario', texto: '', adjuntos: refs });
    const resultados = await Promise.all(files.map((f) => this.attachments.uploadOne(f, 'chat')));
    const finales: AdjuntoRef[] = resultados.map((r, i) =>
      r.ok ? { ...refs[i]!, id: r.adjunto.id } : { ...refs[i]!, error: r.error },
    );
    this.patch(msg.id, { adjuntos: finales });
    const subidos = finales.filter((r) => r.id);
    if (subidos.length)
      this.push({ rol: 'asistente', texto: '', tipo: 'analisis', adjuntos: subidos });
  }

  async ask(texto: string, campo: Campo | null) {
    const plantilla = this.guide.templateId;
    if (!plantilla || this.thinking() || !texto.trim()) return;
    const previos = this.messages().filter((m) => !m.error && m.tipo !== 'analisis');
    const nuevo = this.push({ rol: 'usuario', texto, campo: campo?.rango });
    const respuesta = this.push({ rol: 'asistente', texto: '' });
    this.thinking.set(true);
    const abort = new AbortController();
    this.abort = abort;

    let acumulado = '';
    try {
      // Cada pregunta lleva la celda sobre la que se hizo y los archivos enviados, para que la IA sepa
      // de qué se hablaba.
      const mensajes = [...previos, nuevo].map((m) => ({ rol: m.rol, texto: paraIa(m) }));
      for await (const ev of streamChat(
        plantilla,
        {
          campo: campo?.id,
          seccion: campo?.seccion,
          hoja: campo?.hoja,
          celda: campo?.celda,
          archivo: this.attachments.excelId ?? undefined,
          mensajes,
        },
        abort.signal,
      )) {
        if (ev.tipo === 'texto') {
          acumulado += ev.texto;
          this.patch(respuesta.id, { texto: acumulado });
        } else if (ev.tipo === 'fuentes') {
          this.patch(respuesta.id, { fuentes: uniqueSources(ev.fuentes) });
        } else if (ev.tipo === 'error') {
          throw new Error(ev.error);
        }
      }
    } catch (e: any) {
      if (abort.signal.aborted) {
        this.patch(respuesta.id, { texto: acumulado + '\n\n_(respuesta detenida)_' });
      } else {
        this.patch(respuesta.id, {
          texto: `**No se pudo responder.** ${e?.message ?? e}`,
          error: true,
        });
      }
    } finally {
      this.thinking.set(false);
      this.abort = null;
    }
  }

  private push(m: Omit<Mensaje, 'id'>): Mensaje {
    const msg = { ...m, id: this.nextId++ } as Mensaje;
    this.messages.update((l) => [...l, msg]);
    return msg;
  }

  private patch(id: number, cambio: Partial<Mensaje>) {
    // Si la conversación se reinició mientras tanto, el mensaje ya no está y no pasa nada.
    this.messages.update((l) => l.map((m) => (m.id === id ? { ...m, ...cambio } : m)));
  }
}

function paraIa(m: Mensaje): string {
  if (m.rol !== 'usuario') return m.texto;
  const partes: string[] = [];
  if (m.adjuntos?.length) partes.push(`[Adjunté: ${m.adjuntos.map((a) => a.nombre).join(', ')}]`);
  if (m.campo) partes.push(`[Campo ${m.campo}]`);
  if (m.texto) partes.push(m.texto);
  return partes.join(' ');
}

function uniqueSources(fuentes: Fuente[]): Fuente[] {
  const vistos = new Set<string>();
  return fuentes.filter((x) => {
    const k = `${x.adjunto ?? ''}|${x.titulo}|${x.pagina ?? ''}|${x.cita ?? ''}`;
    return !vistos.has(k) && vistos.add(k);
  });
}
