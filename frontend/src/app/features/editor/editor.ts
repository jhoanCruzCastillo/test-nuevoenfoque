import { HttpErrorResponse } from '@angular/common/http';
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
import { prefs } from '../../core/prefs';
import { SplitPane } from '../../shared/split-pane/split-pane';
import {
  AiPanel,
  ASSISTANT_PROVIDERS,
  AssistantStore,
  EditorBridge,
  FieldMarkers,
} from '../ai-assistant';
import { simplifyCollaboraUi } from './collabora-ui';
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
  imports: [SplitPane, AiPanel, FieldMarkers],
  providers: [ASSISTANT_PROVIDERS],
  templateUrl: './editor.html',
  styleUrl: './editor.css',
})
export class Editor implements OnDestroy {
  private api = inject(ApiService);
  private assistant = inject(AssistantStore);
  private bridge = inject(EditorBridge);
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
    window.removeEventListener('message', this.onMessage);
    this.bridge.detach();
  }

  protected saveLabel() {
    return SAVE_LABELS[this.save()];
  }

  start() {
    this.error.set('');
    this.save.set('cargando');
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
      error: (err: HttpErrorResponse) => {
        this.save.set('error');
        this.error.set(err.error?.error || 'No se pudo abrir el editor.');
      },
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

  // Mensajes de Collabora (PostMessage API de WOPI).
  private handleMessage(e: MessageEvent) {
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
        }
        if (v.Status === 'Failed') this.save.set('error');
        break;
      case 'Doc_ModifiedStatus':
        this.save.set(v.Modified ? 'sin-guardar' : 'guardado');
        break;
      case 'Action_Save_Resp':
        this.save.set(v.success === false ? 'error' : 'guardado');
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
        this.close.emit();
        break;
    }
  }
}
