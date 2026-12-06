import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  OnDestroy,
  afterNextRender,
  effect,
  inject,
  input,
  viewChild,
} from '@angular/core';

/**
 * Esfera de puntos que gira: indica que la IA está trabajando (leyendo archivos, pensando, buscando datos).
 *
 * Puntos repartidos parejos sobre la esfera (Fibonacci), girados y proyectados en perspectiva; los de
 * adelante son más grandes y opacos. Sin `color`, toma el color del texto del contenedor (por ejemplo
 * `color: var(--ai)`), así sirve en tema claro y oscuro. Con "reducir movimiento" se dibuja quieta.
 */
@Component({
  selector: 'app-dot-sphere',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `<canvas
    #cv
    [width]="size() * dpr"
    [height]="size() * dpr"
    [style.width.px]="size()"
    [style.height.px]="size()"
    [attr.aria-label]="label()"
    role="img"
  ></canvas>`,
  styles: [
    `
      :host {
        display: inline-block;
        line-height: 0;
        flex: none;
        vertical-align: middle;
      }
      canvas {
        display: block;
      }
    `,
  ],
})
export class DotSphere implements OnDestroy {
  /** Lado en px. */
  readonly size = input(64);
  /** Cantidad de puntos (menos en tamaños chicos). */
  readonly count = input(240);
  readonly speed = input(1);
  /** "r, g, b". Vacío: el color del texto del contenedor. */
  readonly color = input('');
  readonly label = input('La IA está trabajando');

  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly cv = viewChild.required<ElementRef<HTMLCanvasElement>>('cv');

  protected readonly dpr = Math.min(globalThis.devicePixelRatio || 1, 2);
  private pts: [number, number, number][] = [];
  private ctx: CanvasRenderingContext2D | null = null;
  private rgb = '124, 58, 237';
  private raf = 0;
  private t = 0;
  private reduced = false;

  constructor() {
    afterNextRender(() => {
      this.reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
      this.ctx = this.cv().nativeElement.getContext('2d');
      this.rgb = this.color() || colorDe(this.host.nativeElement) || this.rgb;
      this.loop();
    });
    // Rearma los puntos si cambia la cantidad; redibuja si cambia el tamaño (el canvas se limpia).
    effect(() => {
      this.build(this.count());
      this.size();
      if (this.ctx && this.reduced) queueMicrotask(() => this.draw());
    });
  }

  ngOnDestroy(): void {
    cancelAnimationFrame(this.raf);
  }

  /** Distribución de Fibonacci: puntos parejos sobre la esfera. */
  private build(n: number): void {
    const golden = Math.PI * (3 - Math.sqrt(5));
    this.pts = Array.from({ length: n }, (_, i) => {
      const y = 1 - (i / Math.max(1, n - 1)) * 2;
      const r = Math.sqrt(Math.max(0, 1 - y * y));
      const th = golden * i;
      return [Math.cos(th) * r, y, Math.sin(th) * r] as [number, number, number];
    });
  }

  private loop = (): void => {
    this.draw();
    if (!this.reduced) this.raf = requestAnimationFrame(this.loop);
  };

  private draw(): void {
    const ctx = this.ctx;
    if (!ctx) return;
    const size = this.size();
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.clearRect(0, 0, size, size);

    const cx = size / 2;
    const cy = size / 2;
    const R = size * 0.36;
    const d = R * 3.2;

    if (!this.reduced) this.t += 0.006 * this.speed();

    const ay = this.t;
    const ax = 0.32 + Math.sin(this.t * 0.6) * 0.12;
    const cY = Math.cos(ay);
    const sY = Math.sin(ay);
    const cX = Math.cos(ax);
    const sX = Math.sin(ax);
    const escala = size / 64;

    for (const [x0, y0, z0] of this.pts) {
      // rotación Y + inclinación X
      const x1 = x0 * cY + z0 * sY;
      const z1 = -x0 * sY + z0 * cY;
      const y2 = y0 * cX - z1 * sX;
      const z2 = y0 * sX + z1 * cX;

      const X = x1 * R;
      const Y = y2 * R;
      const Z = z2 * R;
      const s = d / (d - Z); // proyección en perspectiva
      const depth = (Z / R + 1) / 2; // 0 = atrás, 1 = adelante

      ctx.beginPath();
      ctx.arc(cx + X * s, cy + Y * s, (0.7 + depth * 1.15) * escala, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${this.rgb}, ${0.14 + depth * 0.76})`;
      ctx.fill();
    }
  }
}

/** "rgb(124, 58, 237)" del color de texto calculado → "124, 58, 237". */
function colorDe(el: HTMLElement): string | null {
  const m = getComputedStyle(el).color.match(/rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)/);
  return m ? `${m[1]}, ${m[2]}, ${m[3]}` : null;
}
