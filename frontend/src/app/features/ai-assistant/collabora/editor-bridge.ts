import { Injectable, signal } from '@angular/core';

/** Mensaje de la PostMessage API de Collabora. */
export interface CollaboraMessage {
  MessageId?: string;
  Values?: any;
}

/**
 * Lo que usa el asistente del vigilante de inactividad de Collabora (`app.idleHandler`, Collabora 26.04). No es
 * API pública: si cambia, el puente lo deja de alcanzar y queda el mensaje Grab_Focus.
 */
interface IdleHandler {
  /** false: la hoja duerme y Collabora descarta los comandos. */
  _active: boolean;
  /** El servidor cerró el documento por inactividad: hay que recargarlo. */
  _documentIdle: boolean;
  _serverRecycling?: boolean;
  /** Lo que llama Collabora con cada tecla o movimiento del ratón: anota la actividad y despierta la hoja. */
  notifyActive(): void;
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
    this.touch();
    this.post({ MessageId: 'Send_UNO_Command', Values: { Command: command, Args: args } });
  }

  save() {
    this.touch();
    this.post({
      MessageId: 'Action_Save',
      Values: { DontTerminateEdit: true, DontSaveIfUnmodified: true, Notify: true },
    });
  }

  /**
   * El vigilante de inactividad de Collabora (`app.idleHandler` dentro de su iframe, del mismo origen), o null
   * si no se alcanza (otro origen u otra versión de Collabora).
   */
  private idleHandler(): IdleHandler | null {
    try {
      const h = (this.frame?.contentWindow as { app?: { idleHandler?: IdleHandler } } | null)?.app?.idleHandler;
      return h && typeof h.notifyActive === 'function' ? h : null;
    } catch {
      return null;
    }
  }

  /**
   * Cuenta como actividad del usuario en la hoja, igual que una tecla o el ratón. Collabora «duerme» la hoja
   * a los 5 min sin foco o a los 15 sin tocarla (lo normal mientras se revisa en el panel) y desde entonces
   * descarta en silencio lo que se le manda: celdas, cambios de hoja y el guardado. Así cada comando del
   * asistente la mantiene despierta.
   */
  private touch() {
    try {
      this.idleHandler()?.notifyActive();
    } catch {
      // sin acceso al iframe: ensureActive usa Grab_Focus
    }
  }

  /** false si Collabora no está aceptando comandos (hoja dormida o cerrada por inactividad); null si no se sabe. */
  isActive(): boolean | null {
    const h = this.idleHandler();
    return h ? !!h._active && !h._documentIdle : null;
  }

  /**
   * Despierta la hoja antes de escribir y espera a que Collabora vuelva a aceptar comandos. Devuelve false si
   * no lo consigue: tras una hora sin uso el servidor cierra el documento y Collabora pide pasar el ratón
   * por la hoja para recargarlo.
   */
  async ensureActive(timeoutMs = 15_000): Promise<boolean> {
    const h = this.idleHandler();
    if (!h) {
      // Lo único que ofrece la API de mensajes: reactiva la hoja (y le pasa el foco).
      this.post({ MessageId: 'Grab_Focus' });
      return true;
    }
    if (h._documentIdle || h._serverRecycling) return false;
    this.touch();
    const hasta = Date.now() + timeoutMs;
    while (!h._active) {
      if (h._documentIdle || h._serverRecycling || Date.now() >= hasta) return false;
      await new Promise((r) => setTimeout(r, 250));
    }
    return true;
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
