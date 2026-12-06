import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService, FileItem } from './core/api.service';
import { Editor } from './features/editor/editor';
import { FilesView } from './features/files/file-list';
import { prefs } from './core/prefs';

@Component({
  selector: 'app-root',
  imports: [FilesView, Editor, FormsModule],
  template: `
    @if (current(); as f) {
      @if (userName()) {
        <app-editor [file]="f" [userName]="userName()" (close)="closeFile()" />
      }
    }

    @if (!current() || !userName()) {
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
  `,
})
export class App {
  private api = inject(ApiService);

  protected userName = signal(prefs.userName);
  protected editingName = signal(false);
  protected nameDraft = prefs.userName;
  protected current = signal<FileItem | null>(null);
  protected collaboraOk = signal<boolean | null>(null);

  constructor() {
    this.api.health().subscribe({
      next: (h) => this.collaboraOk.set(h.collabora),
      error: () => this.collaboraOk.set(false),
    });

    // Enlace compartible: ?doc=<id> abre el documento directamente (coedición en tiempo real).
    const id = new URLSearchParams(window.location.search).get('doc');
    if (id) {
      this.api.get(id).subscribe({
        next: (f) => this.current.set(f),
        error: () => this.setUrl(null),
      });
    }
    window.addEventListener('popstate', () => {
      const docId = new URLSearchParams(window.location.search).get('doc');
      if (!docId) this.current.set(null);
      else if (docId !== this.current()?.id)
        this.api.get(docId).subscribe((f) => this.current.set(f));
    });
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
