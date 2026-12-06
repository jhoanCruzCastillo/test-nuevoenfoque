import { HttpErrorResponse } from '@angular/common/http';
import { Component, ElementRef, OnDestroy, effect, inject, input, output, signal, viewChild } from '@angular/core';
import { AiAssist } from './ai-assist';
import { ApiService, EditSession, FileItem } from './api.service';
import { prefs } from './prefs';

type SaveState = 'cargando' | 'guardado' | 'sin-guardar' | 'guardando' | 'error';

interface Viewer {
  ViewId: string;
  UserName: string;
  Color: number;
  ReadOnly: boolean;
}

// Collabora manda ViewId/ReadOnly/Color como texto o número según el mensaje: normalizar.
function toViewer(v: any): Viewer {
  return {
    ViewId: String(v?.ViewId ?? ''),
    UserName: String(v?.UserName ?? '?'),
    Color: Number(v?.Color ?? -1),
    ReadOnly: v?.ReadOnly === true || v?.ReadOnly === 'true' || v?.ReadOnly === '1' || v?.ReadOnly === 1,
  };
}

@Component({
  selector: 'app-editor',
  template: `
    <!-- Barra superior oculta por ahora: el editor tiene su propio botón de cerrar y su estado de guardado. -->
    @if (mostrarBarra) {
    <header class="ed-bar">
      <button class="btn ghost sm" (click)="close.emit()" title="Volver a la lista">← Archivos</button>
      <h1 class="ed-title" [title]="file().name">{{ file().name }}</h1>
      <div class="ed-right">
        <ul class="viewers" aria-label="Personas editando">
          @for (v of viewers(); track v.ViewId) {
            <li [style.background]="color(v)" [title]="v.UserName + (v.ReadOnly ? ' (solo lectura)' : '')">
              {{ initials(v.UserName) }}
            </li>
          }
        </ul>
        <span class="chip" [attr.data-state]="save()">{{ saveLabel() }}</span>
        <button class="btn sm" (click)="copyLink()">{{ copied() ? 'Enlace copiado' : 'Compartir enlace' }}</button>
      </div>
    </header>
    }

    @if (error()) {
      <div class="ed-error">
        <p>{{ error() }}</p>
        <button class="btn primary sm" (click)="start()">Reintentar</button>
      </div>
    }

    <form #form method="post" target="collabora-frame" class="hidden-form">
      <input type="hidden" name="access_token" [value]="session()?.accessToken ?? ''" />
      <input type="hidden" name="access_token_ttl" [value]="session()?.accessTokenTtl ?? 0" />
    </form>
    <div class="ed-stage">
      <iframe #frame name="collabora-frame" class="ed-frame" title="Editor de hoja de cálculo" allow="clipboard-read; clipboard-write"></iframe>
      <app-ai-assist [frame]="frame" />
      @if (viewers().length) {
        <ul class="ed-people" aria-label="Personas editando">
          @for (v of viewers(); track v.ViewId) {
            <li [style.background]="color(v)" [title]="v.UserName + (v.ReadOnly ? ' (solo lectura)' : '')">
              {{ initials(v.UserName) }}
            </li>
          }
        </ul>
      }
    </div>
  `,
  imports: [AiAssist],
})
export class Editor implements OnDestroy {
  private api = inject(ApiService);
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
  protected readonly mostrarBarra = false;

  private onMessage = (e: MessageEvent) => this.handleMessage(e);

  constructor() {
    window.addEventListener('message', this.onMessage);
    effect(() => {
      this.file();
      this.start();
    });
  }

  ngOnDestroy() {
    window.removeEventListener('message', this.onMessage);
  }

  start() {
    this.error.set('');
    this.save.set('cargando');
    this.viewers.set([]);
    this.api.session(this.file().id, this.userName(), prefs.userId).subscribe({
      next: (s) => {
        prefs.userId = s.userId;
        this.session.set(s);
        // Esperar a que los inputs ocultos tengan el token antes de enviar el form al iframe.
        queueMicrotask(() => {
          const f = this.form().nativeElement;
          f.action = s.actionUrl;
          (f.elements.namedItem('access_token') as HTMLInputElement).value = s.accessToken;
          (f.elements.namedItem('access_token_ttl') as HTMLInputElement).value = String(s.accessTokenTtl);
          f.submit();
        });
      },
      error: (err: HttpErrorResponse) => {
        this.save.set('error');
        this.error.set(err.error?.error || 'No se pudo abrir el editor.');
      },
    });
  }

  private post(msg: object) {
    this.frame().nativeElement.contentWindow?.postMessage(JSON.stringify(msg), window.location.origin);
  }

  private handleMessage(e: MessageEvent) {
    if (e.origin !== window.location.origin) return;
    if (e.source !== this.frame().nativeElement.contentWindow) return;
    let msg: { MessageId?: string; Values?: any };
    try {
      msg = typeof e.data === 'string' ? JSON.parse(e.data) : e.data;
    } catch {
      return;
    }
    const v = msg.Values ?? {};
    switch (msg.MessageId) {
      case 'App_LoadingStatus':
        if (v.Status === 'Frame_Ready') {
          this.post({ MessageId: 'Host_PostmessageReady' });
        }
        if (v.Status === 'Document_Loaded') {
          this.save.set('guardado');
          this.post({ MessageId: 'Get_Views' });
          // Ocultar la fila de arriba (nombre del archivo y menú Archivo/Editar/Ver…) para ganar espacio.
          // Se vuelve a mostrar con { MessageId: 'Show_Menubar' }.
          this.post({ MessageId: 'Hide_Menubar' });
        }
        if (v.Status === 'Failed') {
          this.save.set('error');
        }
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
        this.viewers.update((l) => [...l.filter((x) => x.ViewId !== String(v.ViewId)), toViewer(v)]);
        break;
      case 'View_Removed':
        this.viewers.update((l) => l.filter((x) => x.ViewId !== String(v.ViewId)));
        break;
      case 'UI_Close':
        this.close.emit();
        break;
    }
  }

  protected saveLabel() {
    return {
      cargando: 'Cargando…',
      guardado: 'Guardado',
      'sin-guardar': 'Cambios sin guardar',
      guardando: 'Guardando…',
      error: 'Error',
    }[this.save()];
  }

  protected initials(name: string) {
    return (
      name
        .split(/\s+/)
        .filter(Boolean)
        .slice(0, 2)
        .map((p) => p[0]!.toUpperCase())
        .join('') || '?'
    );
  }

  protected color(v: Viewer) {
    if (Number.isFinite(v.Color) && v.Color >= 0) {
      return '#' + v.Color.toString(16).padStart(6, '0');
    }
    return 'var(--accent)';
  }

  // navigator.clipboard solo existe en contexto seguro (HTTPS). Rise va por HTTP: alternativa con execCommand.
  protected copyLink() {
    const url = window.location.href;
    const done = () => {
      this.copied.set(true);
      setTimeout(() => this.copied.set(false), 2000);
    };
    if (window.isSecureContext && navigator.clipboard) {
      navigator.clipboard.writeText(url).then(done, () => this.fallbackCopy(url, done));
    } else {
      this.fallbackCopy(url, done);
    }
  }

  private fallbackCopy(text: string, done: () => void) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
      done();
    } catch {
      /* sin portapapeles: el enlace está en la barra de direcciones */
    }
    ta.remove();
  }
}
