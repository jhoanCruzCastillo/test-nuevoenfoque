import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import {
  Component,
  ElementRef,
  OnDestroy,
  effect,
  inject,
  input,
  output,
  signal,
  viewChild,
} from '@angular/core';
import { ApiService, EditSession, FileItem } from '../../core/api.service';
import { copyText } from '../../core/clipboard';
import { avisarPf, embebido, mensajePf } from '../../core/embed';
import { prefs } from '../../core/prefs';
import { SplitPane } from '../../shared/split-pane/split-pane';
import {
  AiPanel,
  ASSISTANT_PROVIDERS,
  AssistantStore,
  EditorBridge,
  FieldMarkers,
} from '../ai-assistant';
import { guardadoOk, saveAndWait } from '../ai-assistant/collabora/cell-writer';
import { simplifyCollaboraUi } from './collabora-ui';
import { D1Marco } from './d1-marco';
import { Viewer, initials, toViewer, viewerColor, viewerTitle } from './viewers';

type SaveState = 'cargando' | 'guardado' | 'sin-guardar' | 'guardando' | 'error';

const SAVE_LABELS: Record<SaveState, string> = {
  cargando: 'Cargando…',
  guardado: 'Guardado',
  'sin-guardar': 'Cambios sin guardar',
  guardando: 'Guardando…',
  error: 'Error',
};

/**
 * Pantalla de edición: a la izquierda el asistente con IA y a la derecha Collabora (en un iframe),
 * separados por una frontera que se puede arrastrar.
 */
@Component({
  selector: 'app-editor',
  imports: [SplitPane, AiPanel, FieldMarkers, D1Marco],
  providers: [ASSISTANT_PROVIDERS],
  templateUrl: './editor.html',
  styleUrl: './editor.css',
})
export class Editor implements OnDestroy {
  private api = inject(ApiService);
  private assistant = inject(AssistantStore);
  private bridge = inject(EditorBridge);
  private http = inject(HttpClient);
  protected readonly embebido = embebido;
  private avanceTimer: ReturnType<typeof setInterval> | undefined;
  /** Revisa cada minuto si al servidor le queda disco (sin él, Collabora no abre ni guarda la ficha). */
  private discoTimer: ReturnType<typeof setInterval> | undefined;
  /** Aviso sobre la hoja abierta: el disco del servidor se llenó y los cambios podrían no guardarse. */
  protected discoAviso = signal('');
  private avanceEspera: ReturnType<typeof setTimeout> | undefined;
  readonly file = input.required<FileItem>();
  readonly userName = input.required<string>();
  readonly close = output<void>();

  private form = viewChild.required<ElementRef<HTMLFormElement>>('form');
  private frame = viewChild.required<ElementRef<HTMLIFrameElement>>('frame');

  protected session = signal<EditSession | null>(null);
  protected save = signal<SaveState>('cargando');
  protected error = signal('');
  protected viewers = signal<Viewer[]>([]);
  protected copied = signal(false);
  // Barra superior oculta por ahora: Collabora tiene su propio botón de cerrar y su estado de guardado.
  protected readonly showBar = false;

  protected readonly initials = initials;
  protected readonly viewerColor = viewerColor;
  protected readonly viewerTitle = viewerTitle;

  private onMessage = (e: MessageEvent) => this.handleMessage(e);

  constructor() {
    window.addEventListener('message', this.onMessage);
    effect(() => {
      this.file();
      this.start();
    });
    // El asistente carga la guía del tipo de ficha que el servidor reconoció y los archivos adjuntos.
    effect(() => {
      const f = this.file();
      this.assistant.useDocument({ id: f.id, plantilla: f.plantilla ?? null });
    });
  }

  ngOnDestroy() {
    clearInterval(this.avanceTimer);
    clearInterval(this.discoTimer);
    clearTimeout(this.avanceEspera);
    window.removeEventListener('message', this.onMessage);
    this.bridge.detach();
  }

  protected saveLabel() {
    return SAVE_LABELS[this.save()];
  }

  start() {
    this.error.set('');
    this.discoAviso.set('');
    this.save.set('cargando');
    clearInterval(this.discoTimer);
    this.discoTimer = setInterval(() => this.revisarDisco(), 60_000);
    this.viewers.set([]);
    this.bridge.detach();
    this.api.session(this.file().id, this.userName(), prefs.userId).subscribe({
      next: (s) => {
        prefs.userId = s.userId;
        this.session.set(s);
        // Collabora muestra un recorrido de bienvenida (en parte en inglés) la primera vez en cada navegador, y
        // ui_defaults no lo apaga. Su página se sirve desde este mismo dominio (proxy), así que comparte el
        // almacenamiento local: se marca como visto antes de abrirla.
        try {
          for (const t of ['spreadsheet', 'text', 'presentation', 'drawing']) localStorage.setItem(`${t}.onboardingTourSeen`, 'true');
        } catch {
          /* sin almacenamiento local: se verá el recorrido */
        }
        // Esperar a que los inputs ocultos tengan el token antes de enviar el form al iframe.
        queueMicrotask(() => {
          const f = this.form().nativeElement;
          f.action = s.actionUrl;
          (f.elements.namedItem('access_token') as HTMLInputElement).value = s.accessToken;
          (f.elements.namedItem('access_token_ttl') as HTMLInputElement).value = String(
            s.accessTokenTtl,
          );
          f.submit();
        });
      },
      error: (err: HttpErrorResponse) => this.fallo(err.error?.error || 'No se pudo abrir el editor.'),
    });
  }

  protected async copyLink() {
    if (await copyText(window.location.href)) {
      this.copied.set(true);
      setTimeout(() => this.copied.set(false), 2000);
    }
  }

  private post(msg: object) {
    this.frame().nativeElement.contentWindow?.postMessage(
      JSON.stringify(msg),
      window.location.origin,
    );
  }

  // ---- Dentro de ProyectaFácil (plantillas D1)

  /** Porcentaje de llenado (el de la revisión) para la cabecera de ProyectaFácil. Se pide tras cada guardado. */
  private avisarAvance(demora = 1500) {
    if (!embebido) return;
    clearTimeout(this.avanceEspera);
    this.avanceEspera = setTimeout(() => {
      const id = this.file().id;
      this.http.get<{ llenos: number; campos: number; porcentaje: number }>(`/api/files/${encodeURIComponent(id)}/llenado/avance`).subscribe({
        next: (a) => this.file().id === id && avisarPf({ tipo: 'progreso', ...a }),
        error: () => {},
      });
    }, demora);
  }

  /** Descarga la ficha como está: primero guarda lo que Collabora tenga sin guardar. */
  private async descargar() {
    avisarPf({ tipo: 'descarga', estado: 'preparando' });
    try {
      if (this.bridge.ready()) await saveAndWait(this.bridge, 20_000);
      const a = document.createElement('a');
      a.href = `/api/files/${encodeURIComponent(this.file().id)}/download?t=${Date.now()}`;
      a.rel = 'noopener';
      document.body.appendChild(a);
      a.click();
      a.remove();
      avisarPf({ tipo: 'descarga', estado: 'lista' });
    } catch {
      avisarPf({ tipo: 'descarga', estado: 'error' });
    }
  }

  /** Guarda lo que Collabora tenga sin guardar y avisa a ProyectaFácil. Una hoja dormida ya se guardó al dormirse. */
  private async guardar() {
    const ok = !this.bridge.ready() || (await saveAndWait(this.bridge, 20_000)) || this.bridge.isActive() === false;
    avisarPf({ tipo: 'guardado', ok });
  }

  // Mensajes de Collabora (PostMessage API de WOPI) y, dentro de ProyectaFácil, de su página.
  private handleMessage(e: MessageEvent) {
    const pf = mensajePf(e);
    if (pf) {
      if (pf.tipo === 'descargar') void this.descargar();
      if (pf.tipo === 'guardar') void this.guardar();
      return;
    }
    if (e.origin !== window.location.origin) return;
    if (e.source !== this.frame().nativeElement.contentWindow) return;
    let msg: { MessageId?: string; Values?: any };
    try {
      msg = typeof e.data === 'string' ? JSON.parse(e.data) : e.data;
    } catch {
      return;
    }
    this.bridge.receive(msg);
    const v = msg.Values ?? {};
    switch (msg.MessageId) {
      case 'App_LoadingStatus':
        if (v.Status === 'Frame_Ready') this.post({ MessageId: 'Host_PostmessageReady' });
        if (v.Status === 'Document_Loaded') {
          this.save.set('guardado');
          this.post({ MessageId: 'Get_Views' });
          // Solo datos: sin menú, barra de formato ni barra de estado (más alto para la ficha).
          simplifyCollaboraUi(this.frame().nativeElement, (m) => this.post(m));
          // El asistente ya puede escribir en la ficha.
          this.bridge.attach(this.frame().nativeElement);
          if (embebido) {
            avisarPf({ tipo: 'listo' });
            this.avisarAvance(0);
            clearInterval(this.avanceTimer);
            // Respaldo por si un guardado no avisa (el servidor solo recalcula si el archivo cambió).
            this.avanceTimer = setInterval(() => this.avisarAvance(0), 60_000);
          }
        }
        if (v.Status === 'Failed') {
          this.save.set('error');
          this.revisarDisco();
        }
        break;
      case 'Doc_ModifiedStatus':
        this.save.set(v.Modified ? 'sin-guardar' : 'guardado');
        if (!v.Modified) this.avisarAvance();
        break;
      case 'Action_Save_Resp':
        this.save.set(guardadoOk(v) ? 'guardado' : 'error');
        if (guardadoOk(v)) this.avisarAvance();
        break;
      case 'Get_Views_Resp':
        if (Array.isArray(v)) this.viewers.set(v.map(toViewer));
        break;
      case 'View_Added':
        this.viewers.update((l) => [
          ...l.filter((x) => x.ViewId !== String(v.ViewId)),
          toViewer(v),
        ]);
        break;
      case 'View_Removed':
        this.viewers.update((l) => l.filter((x) => x.ViewId !== String(v.ViewId)));
        break;
      case 'UI_Close':
        if (!embebido) this.close.emit();
        break;
    }
  }

  /** No se pudo abrir la ficha: se muestra aquí y, dentro de ProyectaFácil, también allá (tapa el editor al cargar). */
  private fallo(mensaje: string) {
    this.save.set('error');
    this.error.set(mensaje);
    avisarPf({ tipo: 'error', mensaje });
  }

  /**
   * Disco del servidor lleno: antes de abrir la ficha es un error con «Reintentar» (Collabora mostraría un
   * mensaje de proxy que confunde); con la ficha abierta, un aviso (los cambios podrían no guardarse).
   */
  private revisarDisco() {
    this.api.health().subscribe({
      next: (h) => {
        if (!h.discoLleno) {
          this.discoAviso.set('');
          return;
        }
        if (this.bridge.ready())
          this.discoAviso.set(
            'El servidor se quedó sin espacio en disco y tus próximos cambios podrían no guardarse. No es un problema de tu ficha ni de tu conexión, y lo que ya se guardó está a salvo. Avisa al administrador de la plataforma.',
          );
        else this.fallo(h.mensaje || 'El servidor se quedó sin espacio en disco. Avisa al administrador de la plataforma.');
      },
      error: () => {},
    });
  }
}
