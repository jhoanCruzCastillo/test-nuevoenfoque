import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  afterNextRender,
  inject,
  input,
  linkedSignal,
  signal,
} from '@angular/core';
import { readStorage, writeStorage } from '../../core/storage';

const GUTTER = 6; // ancho de la frontera, en px (coincide con el CSS)
const STEP = 16; // px por flecha del teclado (×4 con Shift)

/**
 * Dos paneles lado a lado con una frontera arrastrable.
 *
 *   <app-split-pane storageKey="..." [initialSize]="400">
 *     <aside paneStart>…</aside>
 *     <main paneEnd>…</main>
 *   </app-split-pane>
 *
 * - El panel de inicio tiene ancho fijo (en px) y el de fin ocupa el resto.
 * - Se arrastra con mouse, táctil o teclado (flechas, Inicio, Fin); doble clic vuelve al ancho inicial.
 * - Con `storageKey` el ancho se recuerda en este navegador.
 * - Durante el arrastre los paneles no reciben el mouse, para que un iframe no se lo quede.
 */
@Component({
  selector: 'app-split-pane',
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './split-pane.html',
  styleUrl: './split-pane.css',
  host: {
    '[style.--start-size.px]': 'size()',
    '[class.dragging]': 'dragging()',
  },
})
export class SplitPane {
  /** Clave de localStorage para recordar el ancho. Sin ella no se guarda. */
  readonly storageKey = input<string>();
  readonly initialSize = input(400);
  readonly minSize = input(260);
  /** Ancho mínimo que se le deja siempre al panel de fin. */
  readonly minEndSize = input(360);
  readonly label = input('Cambiar el ancho de los paneles');

  protected readonly size = linkedSignal(() => this.restore() ?? this.initialSize());
  protected readonly maxSize = signal(Infinity);
  protected readonly dragging = signal(false);

  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef).nativeElement;
  private drag: { pointerId: number; startX: number; startSize: number } | null = null;

  constructor() {
    const destroyRef = inject(DestroyRef);
    // Al cambiar el tamaño de la ventana, mantener el ancho dentro de los límites.
    afterNextRender(() => {
      const ro = new ResizeObserver(() => this.refit());
      ro.observe(this.host);
      destroyRef.onDestroy(() => ro.disconnect());
    });
  }

  protected onPointerDown(e: PointerEvent) {
    if (e.button !== 0) return;
    e.preventDefault();
    // Con la captura, el movimiento llega aquí aunque el puntero pase sobre el iframe de la hoja.
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    this.drag = { pointerId: e.pointerId, startX: e.clientX, startSize: this.size() };
    this.dragging.set(true);
  }

  protected onPointerMove(e: PointerEvent) {
    if (this.drag?.pointerId !== e.pointerId) return;
    this.size.set(this.clamp(this.drag.startSize + e.clientX - this.drag.startX));
  }

  protected onPointerUp(e: PointerEvent) {
    if (this.drag?.pointerId !== e.pointerId) return;
    this.drag = null;
    this.dragging.set(false);
    this.persist();
  }

  protected onKeyDown(e: KeyboardEvent) {
    const step = e.shiftKey ? STEP * 4 : STEP;
    const next: Record<string, number> = {
      ArrowLeft: this.size() - step,
      ArrowRight: this.size() + step,
      Home: this.minSize(),
      End: this.maxSize(),
    };
    if (!(e.key in next)) return;
    e.preventDefault();
    this.size.set(this.clamp(next[e.key]!));
    this.persist();
  }

  protected reset() {
    this.size.set(this.clamp(this.initialSize()));
    this.persist();
  }

  private refit() {
    this.maxSize.set(Math.max(this.minSize(), this.host.clientWidth - GUTTER - this.minEndSize()));
    this.size.set(this.clamp(this.size()));
  }

  private clamp(v: number) {
    return Math.round(Math.min(Math.max(this.minSize(), v), this.maxSize()));
  }

  private restore(): number | null {
    const key = this.storageKey();
    const v = key ? Number(readStorage(key)) : NaN;
    return Number.isFinite(v) && v > 0 ? v : null;
  }

  private persist() {
    const key = this.storageKey();
    if (key) writeStorage(key, String(this.size()));
  }
}
