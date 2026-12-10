import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService, FileItem } from './core/api.service';
import { Editor } from './features/editor/editor';
import { FilesView } from './features/files/file-list';
import { prefs } from './core/prefs';
import { accessGranted, accessRequired } from './core/access';
import { avisarPf, embebido, nombreEmbebido } from './core/embed';

@Component({
  selector: 'app-root',
  imports: [FilesView, Editor, FormsModule],
  template: `
    @if (granted() === false && embebido) {
      <div class="page">
        <p class="hint embed-msg" role="alert">Tu sesión en el editor venció. Vuelve a abrir la ficha desde ProyectaFácil.</p>
      </div>
    } @else if (granted() === false) {
      <div class="page">
        <header class="top">
          <div class="brand">
            <span class="logo" aria-hidden="true">NE</span>
            <div>
              <p class="brand-name">Nuevo Enfoque</p>
              <p class="brand-sub">Hojas de cálculo compartidas</p>
            </div>
          </div>
        </header>
        <form class="name-card" (ngSubmit)="enter()">
          <label for="code">Código de acceso</label>
          <div class="row">
            <input
              id="code"
              name="code"
              type="password"
              [(ngModel)]="codeDraft"
              maxlength="200"
              placeholder="Escribe el código"
              autocomplete="current-password"
              required
            />
            <button class="btn primary" type="submit" [disabled]="!codeDraft.trim() || entering()">
              {{ entering() ? 'Comprobando…' : 'Entrar' }}
            </button>
          </div>
          @if (codeError(); as err) {
            <p class="hint err" role="alert">{{ err }}</p>
          } @else {
            <p class="hint">Esta versión de prueba es solo para invitados. Pídele el código a quien te invitó.</p>
          }
        </form>
      </div>
    } @else if (granted()) {
    @if (current(); as f) {
      @if (userName()) {
        <app-editor [file]="f" [userName]="userName()" (close)="closeFile()" />
      }
    }

    @if ((!current() || !userName()) && embebido) {
      <div class="page"><p class="hint embed-msg">Abriendo la ficha…</p></div>
    } @else if (!current() || !userName()) {
      <div class="page">
        <header class="top">
          <div class="brand">
            <span class="logo" aria-hidden="true">NE</span>
            <div>
              <p class="brand-name">Nuevo Enfoque</p>
              <p class="brand-sub">Hojas de cálculo compartidas</p>
            </div>
          </div>
          <div class="top-right">
            @if (userName() && !editingName()) {
              <span class="me"
                >Editas como <strong>{{ userName() }}</strong></span
              >
              <button class="link" (click)="editingName.set(true)">Cambiar</button>
            }
            @if (required()) {
              <button class="link" (click)="leave()" title="Cerrar el acceso en este navegador">Salir</button>
            }
            <span class="status" [class.ok]="collaboraOk()" [class.bad]="collaboraOk() === false">
              {{
                collaboraOk() === null
                  ? 'Comprobando editor…'
                  : collaboraOk()
                    ? 'Editor disponible'
                    : 'Editor no disponible'
              }}
            </span>
          </div>
        </header>

        @if (!userName() || editingName()) {
          <form class="name-card" (ngSubmit)="saveName()">
            <label for="name">¿Con qué nombre te verán los demás mientras editas?</label>
            <div class="row">
              <input
                id="name"
                name="name"
                [(ngModel)]="nameDraft"
                maxlength="60"
                placeholder="Tu nombre"
                autocomplete="name"
                required
              />
              <button class="btn primary" type="submit" [disabled]="!nameDraft.trim()">
                Continuar
              </button>
            </div>
            @if (current()) {
              <p class="hint">
                Después de esto se abre <strong>{{ current()!.name }}</strong>.
              </p>
            }
          </form>
        }

        @if (userName()) {
          <app-file-list (open)="openFile($event)" />
        }
      </div>
    }
    }
  `,
})
export class App {
  private api = inject(ApiService);

  // Dentro de ProyectaFácil el nombre viene de su sesión: no se pregunta.
  protected userName = signal(embebido ? nombreEmbebido || prefs.userName || 'Usuario' : prefs.userName);
  protected readonly embebido = embebido;
  protected editingName = signal(false);
  protected nameDraft = prefs.userName;
  protected current = signal<FileItem | null>(null);
  protected collaboraOk = signal<boolean | null>(null);

  // Código de acceso (si el servidor lo pide).
  protected granted = accessGranted;
  protected required = accessRequired;
  protected codeDraft = '';
  protected codeError = signal<string | null>(null);
  protected entering = signal(false);

  constructor() {
    this.api.access().subscribe({
      next: (a) => {
        accessRequired.set(a.requerido);
        accessGranted.set(a.ok);
        if (a.ok) this.start();
        else avisarPf({ tipo: 'sesion-vencida' });
      },
      // Servidor sin código de acceso (versión anterior): se entra como siempre.
      error: () => {
        accessGranted.set(true);
        this.start();
      },
    });
    window.addEventListener('popstate', () => {
      const docId = new URLSearchParams(window.location.search).get('doc');
      if (!docId) this.current.set(null);
      else if (docId !== this.current()?.id)
        this.api.get(docId).subscribe({
          next: (f) => this.current.set(f),
          error: () => this.current.set(null), // ya no existe, o falta el código (lo muestra la pantalla de acceso)
        });
    });
  }

  /** Lo que se carga al entrar: estado del editor y el documento del enlace compartido. */
  private start() {
    this.api.health().subscribe({
      next: (h) => this.collaboraOk.set(h.collabora),
      error: () => this.collaboraOk.set(false),
    });

    // Enlace compartible: ?doc=<id> abre el documento directamente (coedición en tiempo real).
    const id = new URLSearchParams(window.location.search).get('doc');
    if (id && id !== this.current()?.id) {
      this.api.get(id).subscribe({
        next: (f) => this.current.set(f),
        error: () => this.setUrl(null),
      });
    }
  }

  protected enter() {
    const codigo = this.codeDraft.trim();
    if (!codigo || this.entering()) return;
    this.entering.set(true);
    this.codeError.set(null);
    this.api.enter(codigo).subscribe({
      next: () => {
        this.entering.set(false);
        this.codeDraft = '';
        accessRequired.set(true);
        accessGranted.set(true);
        this.start();
      },
      error: (e) => {
        this.entering.set(false);
        const q = e?.error?.quedan;
        this.codeError.set(
          e?.status === 401 || e?.status === 429
            ? `${e.error?.error ?? 'El código no es correcto.'}${typeof q === 'number' && q > 0 && q <= 3 ? ` Te ${q === 1 ? 'queda 1 intento' : `quedan ${q} intentos`}; después habrá que esperar 15 min.` : ''}`
            : 'No se pudo comprobar el código. Revisa tu conexión y vuelve a intentarlo.',
        );
      },
    });
  }

  protected leave() {
    const out = () => {
      this.current.set(null);
      this.setUrl(null);
      accessGranted.set(false);
    };
    this.api.leave().subscribe({ next: out, error: out });
  }

  saveName() {
    const n = this.nameDraft.trim().slice(0, 60);
    if (!n) return;
    prefs.userName = n;
    this.userName.set(n);
    this.editingName.set(false);
  }

  openFile(f: FileItem) {
    this.current.set(f);
    this.setUrl(f.id);
  }

  closeFile() {
    this.current.set(null);
    this.setUrl(null);
  }

  private setUrl(id: string | null) {
    const url = id ? `?doc=${encodeURIComponent(id)}` : window.location.pathname;
    if (window.location.search !== (id ? url : '')) history.pushState(null, '', url);
  }
}
