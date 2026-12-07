import { ChangeDetectionStrategy, Component, Injectable, computed, inject, signal } from '@angular/core';
import { Icon } from '../../../shared/icon/icon';
import { Adjunto, FuenteDato } from '../models';
import { AttachmentsService } from './attachments.service';
import { PdfPageView } from './pdf-page-view';
import { TextView } from './text-view';

export type Vista = 'pdf' | 'imagen' | 'md' | 'txt';

/** Cómo se ve un archivo dentro de la app; null = no se ve aquí (se descarga). */
export function vistaDe(a: Pick<Adjunto, 'clase' | 'nombre'> | null | undefined): Vista | null {
  if (!a) return null;
  if (a.clase === 'pdf' || a.clase === 'imagen') return a.clase;
  const ext = a.nombre.split('.').pop()?.toLowerCase();
  return ext === 'md' ? 'md' : ext === 'txt' ? 'txt' : null;
}

/** La fuente abierta en la ventanita flotante (una por editor). */
@Injectable()
export class SourceViewerService {
  private readonly files = inject(AttachmentsService);
  readonly fuente = signal<FuenteDato | null>(null);
  readonly adjunto = computed(() => this.files.find(this.fuente()?.adjunto ?? null));
  readonly vista = computed(() => this.fuente()?.vista ?? vistaDe(this.adjunto()));

  /** ¿Esta fuente se puede ver en la ventanita? (si no, se ofrece descargarla). */
  canOpen(f: FuenteDato) {
    return !!(f.vista ?? vistaDe(this.files.find(f.adjunto)));
  }

  url(f: FuenteDato) {
    return f.url ?? this.files.url({ id: f.adjunto });
  }

  open(f: FuenteDato) {
    this.fuente.set({ ...f });
  }

  close() {
    this.fuente.set(null);
  }
}

/**
 * Ventanita flotante que muestra de dónde salió un dato: la página del PDF (o el .txt / .md) con el
 * párrafo resaltado. No tapa el resto (se puede seguir revisando), se arrastra por el título, se
 * agranda desde la esquina y solo se cierra con la X.
 */
@Component({
  selector: 'app-source-viewer',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, PdfPageView, TextView],
  template: `
    @if (sv.fuente(); as f) {
      <section
        class="win"
        role="dialog"
        [attr.aria-label]="'Fuente: ' + f.nombre"
        [style.left.px]="pos().x"
        [style.top.px]="pos().y"
      >
        <header class="head" (pointerdown)="arrastrar($event)">
          <span class="ico" [attr.data-v]="sv.vista()"><app-icon [name]="sv.vista() === 'imagen' ? 'image' : 'file-text'" /></span>
          <div class="titles">
            <h2 [title]="f.nombre">{{ f.nombre }}</h2>
            <p>
              @if (f.pagina) {
                Pág. {{ f.pagina }} ·
              }
              @if (f.cita) {
                «{{ f.cita }}»
              } @else {
                Sin cita
              }
            </p>
          </div>
          <a class="wbtn" [href]="sv.url(f)" [attr.download]="f.nombre" title="Descargar archivo" aria-label="Descargar archivo">
            <app-icon name="download" />
          </a>
          <button class="wbtn" (click)="sv.close()" title="Cerrar" aria-label="Cerrar">
            <app-icon name="close" />
          </button>
        </header>
        <div class="body">
          @switch (sv.vista()) {
            @case ('pdf') {
              <app-pdf-page-view [url]="sv.url(f)" [pagina]="f.pagina" [cita]="f.cita || null" />
            }
            @case ('imagen') {
              <div class="img"><img [src]="sv.url(f)" [alt]="f.nombre" /></div>
            }
            @case ('md') {
              <app-text-view [url]="sv.url(f)" [md]="true" [cita]="f.cita || null" />
            }
            @case ('txt') {
              <app-text-view [url]="sv.url(f)" [cita]="f.cita || null" />
            }
            @default {
              <p class="msg">Este archivo ya no está en la lista.</p>
            }
          }
        </div>
        @if (f.nota) {
          <p class="nota">{{ f.nota }}</p>
        }
      </section>
    }
  `,
  styles: `
    .win {
      position: fixed;
      z-index: 1100;
      display: flex;
      flex-direction: column;
      width: min(640px, calc(100vw - 32px));
      height: min(78vh, calc(100vh - 32px));
      min-width: 320px;
      min-height: 260px;
      max-width: calc(100vw - 16px);
      max-height: calc(100vh - 16px);
      overflow: hidden;
      resize: both;
      border: 1px solid var(--line);
      border-radius: 12px;
      background: var(--surface);
      box-shadow: 0 18px 50px rgb(0 0 0 / 0.32);
      animation: entra 0.16s ease-out;
    }
    .head {
      flex: none;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 8px 8px 12px;
      border-bottom: 1px solid var(--line);
      cursor: move;
      user-select: none;
      touch-action: none;
    }
    .ico {
      display: grid;
      place-items: center;
      width: 30px;
      height: 30px;
      flex: none;
      border-radius: 8px;
      background: var(--ai-soft);
      color: #1d63c9;
      font-size: 16px;
    }
    .ico[data-v='pdf'] {
      background: #fdecec;
      color: #c62828;
    }
    .titles {
      flex: 1;
      min-width: 0;
    }
    .titles h2,
    .titles p {
      margin: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .titles h2 {
      font-size: 13.5px;
      font-weight: 650;
    }
    .titles p {
      margin-top: 1px;
      font-size: 11.5px;
      color: var(--muted);
    }
    .wbtn {
      display: grid;
      place-items: center;
      width: 32px;
      height: 32px;
      flex: none;
      border: 0;
      border-radius: 8px;
      background: transparent;
      color: var(--muted);
      font-size: 17px;
      cursor: pointer;
    }
    .wbtn:hover {
      background: var(--ai-soft);
      color: var(--ai-strong);
    }
    .body {
      flex: 1;
      min-height: 0;
    }
    .img {
      display: grid;
      place-items: center;
      height: 100%;
      background: #2b2738;
    }
    .img img {
      max-width: calc(100% - 16px);
      max-height: calc(100% - 16px);
      object-fit: contain;
    }
    .msg {
      margin: 16px;
      color: var(--muted);
      font-size: 13px;
    }
    .nota {
      flex: none;
      margin: 0;
      padding: 8px 12px;
      border-top: 1px solid var(--line);
      font-size: 12px;
      color: var(--muted);
    }
    @keyframes entra {
      from {
        opacity: 0;
        transform: translateY(6px);
      }
    }
  `,
})
export class SourceViewer {
  protected readonly sv = inject(SourceViewerService);
  /** Posición de la ventanita: por defecto a la izquierda del panel de IA (sobre la hoja). */
  protected readonly pos = signal({ x: Math.max(16, window.innerWidth - 640 - 460), y: 64 });

  protected arrastrar(e: PointerEvent) {
    if ((e.target as HTMLElement).closest(".wbtn") || e.button !== 0) return;
    const head = e.currentTarget as HTMLElement;
    const win = head.parentElement!;
    const dx = e.clientX - win.offsetLeft;
    const dy = e.clientY - win.offsetTop;
    head.setPointerCapture(e.pointerId);
    const mover = (ev: PointerEvent) => {
      const x = Math.min(Math.max(0, ev.clientX - dx), window.innerWidth - 120);
      const y = Math.min(Math.max(0, ev.clientY - dy), window.innerHeight - 48);
      this.pos.set({ x, y });
    };
    const soltar = () => {
      head.removeEventListener('pointermove', mover);
      head.removeEventListener('pointerup', soltar);
      head.removeEventListener('pointercancel', soltar);
    };
    head.addEventListener('pointermove', mover);
    head.addEventListener('pointerup', soltar);
    head.addEventListener('pointercancel', soltar);
    e.preventDefault();
  }
}
