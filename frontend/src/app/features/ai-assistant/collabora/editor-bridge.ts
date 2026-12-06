import { Injectable, signal } from '@angular/core';

/** Mensaje de la PostMessage API de Collabora. */
export interface CollaboraMessage {
  MessageId?: string;
  Values?: any;
}

/**
 * Canal hacia el Collabora del editor (PostMessage API de WOPI). El editor lo conecta cuando el
 * documento termina de cargar; el asistente lo usa para escribir celdas, moverse y guardar.
 */
@Injectable()
export class EditorBridge {
  private frame: HTMLIFrameElement | null = null;
  private readonly listeners = new Set<(m: CollaboraMessage) => void>();
  readonly ready = signal(false);

  attach(frame: HTMLIFrameElement) {
    this.frame = frame;
    this.ready.set(true);
  }

  detach() {
    this.frame = null;
    this.ready.set(false);
  }

  get iframe(): HTMLIFrameElement | null {
    return this.frame;
  }

  /** El editor reenvía aquí cada mensaje que llega de Collabora. */
  receive(m: CollaboraMessage) {
    for (const fn of this.listeners) fn(m);
  }

  /** Escucha los mensajes de Collabora; devuelve la función para dejar de escuchar. */
  listen(fn: (m: CollaboraMessage) => void): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  post(msg: object) {
    this.frame?.contentWindow?.postMessage(JSON.stringify(msg), window.location.origin);
  }

  uno(command: string, args: Record<string, { type: string; value: unknown }> = {}) {
    this.post({ MessageId: 'Send_UNO_Command', Values: { Command: command, Args: args } });
  }

  save() {
    this.post({
      MessageId: 'Action_Save',
      Values: { DontTerminateEdit: true, DontSaveIfUnmodified: true, Notify: true },
    });
  }

  /** Idioma de la interfaz de Collabora: define el separador decimal al escribir números. */
  locale(): string {
    try {
      return this.frame?.contentDocument?.documentElement.lang || 'es';
    } catch {
      return 'es';
    }
  }

  /**
   * Texto del diálogo o aviso que Collabora tenga abierto (p. ej. "celda protegida"), o null.
   * Collabora los dibuja dentro de su iframe y no los avisa por PostMessage.
   */
  openDialogText(): string | null {
    try {
      const d = this.frame?.contentDocument;
      const el = d?.querySelector<HTMLElement>(
        '.jsdialog-window:not(.hidden), .ui-dialog:not([style*="display: none"]), #infobar, .snackbar-container',
      );
      if (!el || !el.offsetParent) return null;
      const t = el.innerText.replace(/\s+/g, ' ').trim();
      return t || null;
    } catch {
      return null;
    }
  }
}
