import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  OnDestroy,
  effect,
  input,
  signal,
  untracked,
  viewChild,
} from '@angular/core';
import type { PDFDocumentProxy, PDFPageProxy } from 'pdfjs-dist';
import type { TextItem } from 'pdfjs-dist/types/src/display/api';
import { Icon } from '../../../shared/icon/icon';
import { Tramo, ubicarCita } from './source-match';

type Pdfjs = typeof import('pdfjs-dist');
let pdfjsCargado: Promise<Pdfjs> | null = null;

/** pdf.js se carga solo cuando se abre un PDF (pesa ~1 MB). */
function pdfjs(): Promise<Pdfjs> {
  pdfjsCargado ??= import('pdfjs-dist').then((m) => {
    m.GlobalWorkerOptions.workerSrc = new URL('pdfjs/pdf.worker.min.mjs', document.baseURI).href;
    return m;
  });
  return pdfjsCargado;
}

interface Caja {
  x: number;
  y: number;
  w: number;
  h: number;
}

/**
 * Una página de un PDF con la cita resaltada: la línea o párrafo en amarillo suave y el texto exacto
 * subrayado. Si la página indicada no tiene la cita, la busca en las demás.
 */
@Component({
  selector: 'app-pdf-page-view',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon],
  template: `
    <div class="pager">
      <button (click)="ir(-1)" [disabled]="pagina() <= 1" title="Página anterior" aria-label="Página anterior">
        <app-icon name="chevron-left" />
      </button>
      <span>Página {{ pagina() }}@if (total()) { de {{ total() }}}</span>
      <button (click)="ir(1)" [disabled]="pagina() >= total()" title="Página siguiente" aria-label="Página siguiente">
        <app-icon name="chevron-right" />
      </button>
      @if (aviso()) {
        <span class="aviso" [title]="aviso()">{{ aviso() }}</span>
      }
    </div>
    <div class="scroll" #scroll>
      @if (error()) {
        <p class="msg">{{ error() }}</p>
      }
      <div class="pdfpage">
        <canvas #canvas></canvas>
        @for (c of lineas(); track $index) {
          <div class="linea" [style.left.px]="c.x" [style.top.px]="c.y" [style.width.px]="c.w" [style.height.px]="c.h"></div>
        }
        @for (c of marcas(); track $index) {
          <div class="marca" [style.left.px]="c.x" [style.top.px]="c.y" [style.width.px]="c.w" [style.height.px]="c.h"></div>
        }
      </div>
    </div>
  `,
  styles: `
    :host {
      display: flex;
      flex-direction: column;
      height: 100%;
      min-height: 0;
    }
    .pager {
      flex: none;
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 6px 10px;
      border-bottom: 1px solid var(--line);
      font-size: 12.5px;
      color: var(--muted);
    }
    .pager button {
      display: grid;
      place-items: center;
      width: 28px;
      height: 28px;
      border: 0;
      border-radius: 6px;
      background: transparent;
      color: var(--text);
      font-size: 16px;
      cursor: pointer;
    }
    .pager button:hover:not(:disabled) {
      background: var(--ai-soft);
    }
    .pager button:disabled {
      opacity: 0.35;
      cursor: default;
    }
    .aviso {
      margin-left: auto;
      overflow: hidden;
      max-width: 60%;
      padding: 3px 8px;
      border-radius: 6px;
      background: #fff4e5;
      color: #8a4b00;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .scroll {
      flex: 1;
      min-height: 0;
      overflow: auto;
      overflow-y: scroll;
      padding: 12px;
      background: #525659;
    }
    .pdfpage {
      position: relative;
      overflow: hidden;
      margin: 0 auto;
      width: fit-content;
      background: #fff;
      box-shadow: 0 2px 12px rgb(0 0 0 / 0.35);
    }
    canvas {
      display: block;
    }
    .linea {
      position: absolute;
      background: rgb(255 214 0 / 0.22);
      border-radius: 2px;
      pointer-events: none;
    }
    .marca {
      position: absolute;
      background: rgb(255 200 0 / 0.38);
      border-bottom: 2.5px solid #e08a00;
      mix-blend-mode: multiply;
      pointer-events: none;
    }
    .msg {
      margin: 0 0 12px;
      color: #fff;
      font-size: 13px;
    }
  `,
})
export class PdfPageView implements OnDestroy {
  readonly url = input.required<string>();
  readonly pagina0 = input<number | null>(null, { alias: 'pagina' });
  readonly cita = input<string | null>(null);

  protected readonly pagina = signal(1);
  protected readonly total = signal(0);
  protected readonly aviso = signal('');
  protected readonly error = signal('');
  protected readonly lineas = signal<Caja[]>([]);
  protected readonly marcas = signal<Caja[]>([]);

  private readonly scroll = viewChild.required<ElementRef<HTMLElement>>('scroll');
  private readonly canvas = viewChild.required<ElementRef<HTMLCanvasElement>>('canvas');
  private doc: PDFDocumentProxy | null = null;
  private urlCargada = '';
  private turno = 0;
  /** Página y rango de la cita encontrados (para volver a dibujar al cambiar el tamaño). */
  private encontrada: { pagina: number; tramos: Tramo[] } | null = null;
  private resize?: ResizeObserver;
  private resizeTimer = 0;
  private ancho = 0;

  constructor() {
    effect(() => {
      const url = this.url();
      const pagina = this.pagina0();
      const cita = this.cita();
      untracked(() => void this.abrir(url, pagina, cita));
    });
  }

  ngOnDestroy() {
    this.turno++;
    this.resize?.disconnect();
    clearTimeout(this.resizeTimer);
    void this.doc?.destroy();
  }

  protected ir(delta: number) {
    const p = this.pagina() + delta;
    if (p < 1 || p > this.total()) return;
    this.pagina.set(p);
    void this.dibujar(++this.turno);
  }

  private async abrir(url: string, pagina: number | null, cita: string | null) {
    const turno = ++this.turno;
    this.error.set('');
    this.aviso.set('');
    this.encontrada = null;
    try {
      if (url !== this.urlCargada || !this.doc) {
        const lib = await pdfjs();
        void this.doc?.destroy();
        this.doc = null;
        const doc = await lib.getDocument({ url }).promise;
        if (turno !== this.turno) return void doc.destroy();
        this.doc = doc;
        this.urlCargada = url;
        this.total.set(doc.numPages);
      }
      const doc = this.doc!;
      const pedida = pagina && pagina >= 1 && pagina <= doc.numPages ? pagina : 1;
      if (cita) {
        // Primero la página que indicó la IA; si no está ahí, las demás en orden.
        const orden = [pedida, ...Array.from({ length: doc.numPages }, (_, i) => i + 1).filter((p) => p !== pedida)];
        for (const p of orden) {
          const r = ubicarCita(textoDe(await textos(await doc.getPage(p))).texto, cita);
          if (turno !== this.turno) return;
          if (r) {
            this.encontrada = { pagina: p, tramos: r.tramos };
            if (p !== pedida && pagina) this.aviso.set(`El dato está en la página ${p} (la IA indicó la ${pagina}).`);
            else if (!r.exacta) this.aviso.set('Coincidencia aproximada con la cita.');
            break;
          }
        }
        if (!this.encontrada) {
          this.aviso.set(`No se ubicó el texto en el PDF (¿escaneado?): «${cita}»`);
        }
      }
      this.pagina.set(this.encontrada?.pagina ?? pedida);
      this.vigilarTamano();
      await this.dibujar(turno, true);
    } catch {
      if (turno === this.turno) this.error.set('No se pudo abrir el PDF.');
    }
  }

  private async dibujar(turno: number, llevarALaVista = false) {
    const doc = this.doc;
    if (!doc) return;
    const page = await doc.getPage(this.pagina());
    if (turno !== this.turno) return;
    const contenedor = this.scroll().nativeElement;
    const base = page.getViewport({ scale: 1 });
    const ancho = Math.max(320, contenedor.clientWidth - 24);
    this.ancho = contenedor.clientWidth;
    const viewport = page.getViewport({ scale: ancho / base.width });
    const ratio = window.devicePixelRatio || 1;
    const canvas = this.canvas().nativeElement;
    canvas.width = Math.floor(viewport.width * ratio);
    canvas.height = Math.floor(viewport.height * ratio);
    canvas.style.width = `${Math.floor(viewport.width)}px`;
    canvas.style.height = `${Math.floor(viewport.height)}px`;
    await page.render({
      canvasContext: canvas.getContext('2d')!,
      viewport,
      transform: ratio !== 1 ? [ratio, 0, 0, ratio, 0, 0] : undefined,
    }).promise;
    if (turno !== this.turno) return;

    const f = this.encontrada;
    if (!f || f.pagina !== this.pagina()) {
      this.lineas.set([]);
      this.marcas.set([]);
      return;
    }
    const lib = await pdfjs();
    const items = await textos(page);
    const { inicios } = textoDe(items);
    const caja = (it: TextItem): Caja => {
      const tx = lib.Util.transform(viewport.transform, it.transform);
      const h = Math.hypot(tx[2], tx[3]);
      return { x: tx[4], y: tx[5] - h, w: it.width * viewport.scale, h: h * 1.15 };
    };
    const tocadas = items.map(
      (it, i) =>
        !!it.str.trim() &&
        f.tramos.some((t) => inicios[i]! < t.fin && inicios[i]! + it.str.length > t.inicio),
    );
    const marcas = items.filter((_, i) => tocadas[i]).map(caja);
    // "Párrafo": banda suave detrás de las líneas del dato, limitada a su columna (en tablas, la
    // celda; en texto corrido, el ancho del párrafo).
    const lineas: Caja[] = [];
    if (marcas.length) {
      const x0 = Math.min(...marcas.map((m) => m.x));
      const x1 = Math.max(...marcas.map((m) => m.x + m.w));
      const filas = new Map<number, Caja[]>();
      for (const m of marcas) {
        const k = Math.round(m.y / 3);
        filas.set(k, [...(filas.get(k) ?? []), m]);
      }
      for (const cs of filas.values()) {
        lineas.push({
          x: x0 - 4,
          y: Math.min(...cs.map((c) => c.y)) - 1,
          w: x1 - x0 + 8,
          h: Math.max(...cs.map((c) => c.h)) + 2,
        });
      }
    }
    this.lineas.set(lineas);
    this.marcas.set(marcas);
    if (llevarALaVista && marcas.length) {
      const y = Math.min(...marcas.map((m) => m.y));
      contenedor.scrollTo({ top: Math.max(0, y - contenedor.clientHeight / 3) });
    }
  }

  /** Al cambiar el tamaño de la ventanita, volver a dibujar la página al nuevo ancho. */
  private vigilarTamano() {
    if (this.resize) return;
    this.resize = new ResizeObserver(() => {
      clearTimeout(this.resizeTimer);
      this.resizeTimer = window.setTimeout(() => {
        if (Math.abs(this.scroll().nativeElement.clientWidth - this.ancho) > 8) void this.dibujar(++this.turno);
      }, 150);
    });
    this.resize.observe(this.scroll().nativeElement);
  }
}

async function textos(page: PDFPageProxy): Promise<TextItem[]> {
  const c = await page.getTextContent();
  return c.items.filter((i): i is TextItem => 'str' in i);
}

/** Texto de la página (los trozos separados por espacios) y dónde empieza cada trozo. */
function textoDe(items: TextItem[]) {
  let texto = '';
  const inicios: number[] = [];
  for (const it of items) {
    inicios.push(texto.length);
    texto += it.str + ' ';
  }
  return { texto, inicios };
}
