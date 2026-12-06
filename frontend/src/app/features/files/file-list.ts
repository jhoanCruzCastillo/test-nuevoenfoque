import { HttpErrorResponse, HttpEventType } from '@angular/common/http';
import { Component, inject, output, signal } from '@angular/core';
import { ApiService, FileItem } from './api.service';

interface UploadState {
  name: string;
  progress: number;
  error?: string;
}

@Component({
  selector: 'app-file-list',
  template: `
    <section
      class="drop"
      [class.over]="dragOver()"
      (dragover)="$event.preventDefault(); dragOver.set(true)"
      (dragleave)="dragOver.set(false)"
      (drop)="onDrop($event)"
    >
      <div class="drop-icon" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.6">
          <path d="M12 16V4m0 0-4 4m4-4 4 4" stroke-linecap="round" stroke-linejoin="round" />
          <path d="M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3" stroke-linecap="round" />
        </svg>
      </div>
      <p class="drop-title">Arrastra aquí tus archivos Excel</p>
      <p class="drop-sub">.xlsx, .xlsm, .xls u .ods · hasta {{ maxMb() }} MB</p>
      <label class="btn primary">
        Elegir archivo
        <input type="file" hidden multiple accept=".xlsx,.xlsm,.xls,.ods" (change)="onPick($event)" />
      </label>
    </section>

    @for (u of uploads(); track u.name) {
      <div class="upload" [class.err]="u.error">
        <span class="upload-name">{{ u.name }}</span>
        @if (u.error) {
          <span class="upload-msg">{{ u.error }}</span>
          <button class="link" (click)="dismiss(u)">Cerrar</button>
        } @else {
          <span class="bar"><span [style.width.%]="u.progress"></span></span>
          <span class="upload-msg">{{ u.progress }}%</span>
        }
      </div>
    }

    <div class="list-head">
      <h2>Archivos</h2>
      <span class="count">{{ files().length }}</span>
    </div>

    @if (loadError()) {
      <p class="empty err">{{ loadError() }}</p>
    } @else if (!loaded()) {
      <p class="empty">Cargando…</p>
    } @else if (!files().length) {
      <p class="empty">Todavía no hay archivos. Sube el primero.</p>
    } @else {
      <ul class="files">
        @for (f of files(); track f.id) {
          <li>
            <button class="file-main" (click)="open.emit(f)" [title]="'Abrir ' + f.name">
              <span class="file-icon" aria-hidden="true">XLS</span>
              <span class="file-text">
                <span class="file-name">{{ f.name }}</span>
                <span class="file-meta">{{ size(f.size) }} · modificado {{ when(f.modified) }}</span>
              </span>
            </button>
            <div class="file-actions">
              <button class="btn primary sm" (click)="open.emit(f)">Abrir</button>
              <a class="btn sm" [href]="api.downloadUrl(f.id)">Descargar</a>
              @if (confirming() === f.id) {
                <button class="btn danger sm" (click)="remove(f)">Confirmar</button>
                <button class="btn sm" (click)="confirming.set(null)">No</button>
              } @else {
                <button class="btn ghost sm" (click)="confirming.set(f.id)" title="Eliminar">Eliminar</button>
              }
            </div>
          </li>
        }
      </ul>
    }
  `,
})
export class FilesView {
  protected api = inject(ApiService);
  readonly open = output<FileItem>();

  protected files = signal<FileItem[]>([]);
  protected maxMb = signal(50);
  protected loaded = signal(false);
  protected loadError = signal('');
  protected uploads = signal<UploadState[]>([]);
  protected dragOver = signal(false);
  protected confirming = signal<string | null>(null);

  constructor() {
    this.refresh();
  }

  refresh() {
    this.api.list().subscribe({
      next: (r) => {
        this.files.set(r.files);
        this.maxMb.set(r.maxMb);
        this.loaded.set(true);
        this.loadError.set('');
      },
      error: () => this.loadError.set('No se pudo cargar la lista. ¿Está corriendo el servidor?'),
    });
  }

  onDrop(e: DragEvent) {
    e.preventDefault();
    this.dragOver.set(false);
    this.uploadAll(e.dataTransfer?.files);
  }

  onPick(e: Event) {
    const input = e.target as HTMLInputElement;
    this.uploadAll(input.files);
    input.value = '';
  }

  private uploadAll(list: FileList | null | undefined) {
    for (const file of Array.from(list ?? [])) this.uploadOne(file);
  }

  private uploadOne(file: File) {
    const state: UploadState = { name: file.name, progress: 0 };
    const patch = (p: Partial<UploadState>) => {
      Object.assign(state, p);
      this.uploads.update((l) => [...l]);
    };
    this.uploads.update((l) => [...l.filter((u) => u.name !== file.name), state]);

    if (file.size > this.maxMb() * 1024 * 1024) {
      patch({ error: `Supera el límite de ${this.maxMb()} MB` });
      return;
    }
    this.api.upload(file).subscribe({
      next: (ev) => {
        if (ev.type === HttpEventType.UploadProgress && ev.total) {
          patch({ progress: Math.round((100 * ev.loaded) / ev.total) });
        } else if (ev.type === HttpEventType.Response) {
          this.uploads.update((l) => l.filter((u) => u !== state));
          this.refresh();
        }
      },
      error: (err: HttpErrorResponse) => patch({ error: err.error?.error || 'Error al subir' }),
    });
  }

  dismiss(u: UploadState) {
    this.uploads.update((l) => l.filter((x) => x !== u));
  }

  remove(f: FileItem) {
    this.confirming.set(null);
    this.api.remove(f.id).subscribe(() => this.refresh());
  }

  size(b: number) {
    if (b < 1024) return `${b} B`;
    if (b < 1024 * 1024) return `${(b / 1024).toFixed(0)} KB`;
    return `${(b / 1024 / 1024).toFixed(1)} MB`;
  }

  when(iso: string) {
    const d = new Date(iso);
    return d.toLocaleString('es-PE', { dateStyle: 'medium', timeStyle: 'short' });
  }
}
