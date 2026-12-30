import { ChangeDetectionStrategy, Component, ElementRef, OnDestroy, computed, inject, signal } from '@angular/core';
import { avisarPf, mensajePf } from '../../core/embed';
import { Icon } from '../../shared/icon/icon';
import { AssistantStore } from '../ai-assistant';

type Modo = 'cerrado' | 'flotante' | 'lateral';
interface Caja {
  x: number;
  y: number;
  w: number;
  h: number;
}

const CLAVE_CAJA = 'ne.d1.ventana';
const CLAVE_LATERAL = 'ne.d1.lateral';
const CLAVE_MODO = 'ne.d1.modo';
const MIN_W = 340;
const MIN_H = 320;
const MARGEN = 8;

function leer<T>(clave: string, defecto: T): T {
  try {
    const v = localStorage.getItem(clave);
    return v ? (JSON.parse(v) as T) : defecto;
  } catch {
    return defecto;
  }
}
function guardar(clave: string, v: unknown) {
  try {
    localStorage.setItem(clave, JSON.stringify(v));
  } catch {
    /* sin almacenamiento: no se recuerda */
  }
}

/**
 * Marco del editor dentro de ProyectaFácil (plantillas D1): la hoja ocupa todo y el asistente («Contexto IA»)
 * es una ventana que ProyectaFácil abre y cierra con su botón. La ventana se arrastra por su barra, se agranda
 * por la esquina y se puede pegar al lado izquierdo (como en la app sola) o volver a flotar.
 *
 * El iframe de Collabora nunca cambia de lugar en el DOM (moverlo lo recargaría): los tres modos son solo CSS
 * sobre los mismos elementos, y el panel del asistente tampoco se destruye al cerrarlo.
 */
@Component({
  selector: 'app-d1-marco',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon],
  host: { '[attr.data-modo]': 'modo()' },
  template: `
    <section
      class="ventana"
      role="dialog"
      aria-label="Contexto IA"
      [attr.aria-hidden]="modo() === 'cerrado'"
      [style.left.px]="modo() === 'flotante' ? caja().x : null"
      [style.top.px]="modo() === 'flotante' ? caja().y : null"
      [style.width.px]="modo() === 'flotante' ? caja().w : modo() === 'lateral' ? lateral() : null"
      [style.height.px]="modo() === 'flotante' ? caja().h : null"
    >
      <header class="barra" (pointerdown)="mover($event)">
        <span class="logo"><app-icon name="sparkle" [filled]="true" /></span>
        <div class="titulos">
          <strong>Contexto IA</strong>
          @if (store.template(); as t) {
            <small [title]="t.nombre">{{ t.nombreCorto }} · guía, chat y análisis</small>
          }
        </div>
        @if (modo() === 'flotante') {
          <button type="button" class="icono" title="Pasar al lado izquierdo" aria-label="Pasar al lado izquierdo" (click)="poner('lateral')">
            <app-icon name="panel-left" />
          </button>
        } @else {
          <button type="button" class="icono" title="Volver a ventana flotante" aria-label="Volver a ventana flotante" (click)="poner('flotante')">
            <app-icon name="window" />
          </button>
        }
        <button type="button" class="icono" title="Cerrar" aria-label="Cerrar Contexto IA" (click)="poner('cerrado')">
          <app-icon name="close" />
        </button>
      </header>
      <div class="cuerpo"><ng-content select="[asistente]" /></div>
      <span class="esquina" title="Cambiar el tamaño" (pointerdown)="agrandar($event)"></span>
    </section>
    <div class="borde" role="separator" aria-orientation="vertical" title="Cambiar el ancho" (pointerdown)="ensanchar($event)"></div>
    <div class="hoja"><ng-content select="[hoja]" /></div>
    @if (arrastrando()) {
      <div class="velo"></div>
    }
  `,
  styles: `
    :host {
      position: relative;
      display: flex;
      flex: 1;
      min-height: 0;
      overflow: hidden;
    }
    .hoja {
      position: relative;
      display: flex;
      flex: 1;
      min-width: 0;
    }
    .ventana {
      display: flex;
      flex-direction: column;
      min-height: 0;
      background: var(--surface);
    }
    :host([data-modo='cerrado']) .ventana,
    :host(:not([data-modo='lateral'])) .borde {
      display: none;
    }
    :host([data-modo='flotante']) .ventana {
      position: absolute;
      z-index: 20;
      border: 1px solid var(--line);
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 18px 48px rgb(15 23 42 / 0.28), 0 2px 8px rgb(15 23 42 / 0.12);
    }
    :host([data-modo='lateral']) .ventana {
      flex: none;
    }
    .barra {
      flex: none;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 8px 8px 12px;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(90deg, rgb(124 58 237 / 0.09), rgb(168 85 247 / 0.05));
      user-select: none;
    }
    :host([data-modo='flotante']) .barra {
      cursor: move;
    }
    .logo {
      flex: none;
      width: 28px;
      height: 28px;
      border-radius: 8px;
      display: grid;
      place-items: center;
      background: linear-gradient(135deg, var(--ai) 0%, #a855f7 100%);
      color: #fff;
      font-size: 15px;
    }
    .titulos {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      line-height: 1.2;
    }
    .titulos strong {
      font-size: 14px;
    }
    .titulos small {
      overflow: hidden;
      color: var(--muted);
      font-size: 11.5px;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .icono {
      flex: none;
      width: 30px;
      height: 30px;
      border: 0;
      border-radius: 8px;
      display: grid;
      place-items: center;
      background: transparent;
      color: var(--muted);
      font-size: 17px;
      cursor: pointer;
    }
    .icono:hover {
      background: rgb(124 58 237 / 0.12);
      color: var(--ai);
    }
    .cuerpo {
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
    }
    .cuerpo > ::ng-deep * {
      flex: 1;
      min-height: 0;
    }
    .esquina {
      display: none;
      position: absolute;
      right: 0;
      bottom: 0;
      width: 18px;
      height: 18px;
      cursor: nwse-resize;
      background: linear-gradient(135deg, transparent 50%, rgb(124 58 237 / 0.35) 50% 58%, transparent 58% 70%, rgb(124 58 237 / 0.35) 70% 78%, transparent 78%);
      z-index: 30;
    }
    :host([data-modo='flotante']) .esquina {
      display: block;
    }
    .borde {
      flex: none;
      width: 6px;
      cursor: col-resize;
      background: var(--line);
    }
    .borde:hover {
      background: var(--ai);
    }
    .velo {
      position: absolute;
      inset: 0;
      z-index: 15;
      cursor: inherit;
    }
  `,
})
export class D1Marco implements OnDestroy {
  protected readonly store = inject(AssistantStore);
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef).nativeElement;

  readonly modo = signal<Modo>('cerrado');
  protected readonly caja = signal<Caja>(leer<Caja>(CLAVE_CAJA, { x: -1, y: 16, w: 440, h: 640 }));
  protected readonly lateral = signal<number>(leer<number>(CLAVE_LATERAL, 420));
  protected readonly arrastrando = signal(false);
  /** Modo en que se abre: el último que eligió el usuario (flotante la primera vez). */
  private abierto: Exclude<Modo, 'cerrado'> = leer<Modo>(CLAVE_MODO, 'flotante') === 'lateral' ? 'lateral' : 'flotante';
  readonly visible = computed(() => this.modo() !== 'cerrado');

  private onMensaje = (e: MessageEvent) => {
    const m = mensajePf(e);
    if (m?.tipo !== 'contexto') return;
    if (m.accion === 'abrir') {
      if (m.pestana === 'archivos') this.store.tab.set('archivos');
      this.poner(this.abierto);
    }
    else if (m.accion === 'cerrar') this.poner('cerrado');
    else this.poner(this.modo() === 'cerrado' ? this.abierto : 'cerrado');
  };
  private onResize = () => this.modo() === 'flotante' && this.caja.set(this.ajustar(this.caja()));

  constructor() {
    window.addEventListener('message', this.onMensaje);
    window.addEventListener('resize', this.onResize);
  }

  ngOnDestroy() {
    window.removeEventListener('message', this.onMensaje);
    window.removeEventListener('resize', this.onResize);
  }

  poner(modo: Modo) {
    if (modo !== 'cerrado') {
      this.abierto = modo;
      guardar(CLAVE_MODO, modo);
      if (modo === 'flotante') this.caja.set(this.ajustar(this.caja()));
      if (modo === 'lateral') this.lateral.set(this.anchoLateral(this.lateral()));
    }
    this.modo.set(modo);
    avisarPf({ tipo: 'contexto', abierto: modo !== 'cerrado', modo });
  }

  /** La caja dentro del área visible (la primera vez, arriba a la derecha). */
  private ajustar(c: Caja): Caja {
    const W = this.host.clientWidth || window.innerWidth;
    const H = this.host.clientHeight || window.innerHeight;
    const w = Math.max(MIN_W, Math.min(c.w, W - 2 * MARGEN));
    const h = Math.max(MIN_H, Math.min(c.h, H - 2 * MARGEN));
    const x = c.x < 0 ? W - w - 24 : Math.min(Math.max(MARGEN, c.x), Math.max(MARGEN, W - w - MARGEN));
    const y = Math.min(Math.max(MARGEN, c.y), Math.max(MARGEN, H - h - MARGEN));
    return { x, y, w, h };
  }

  private anchoLateral(w: number) {
    const W = this.host.clientWidth || window.innerWidth;
    return Math.round(Math.max(300, Math.min(w, W - 360)));
  }

  /**
   * Arrastre con el puntero capturado y un velo sobre la hoja: sin el velo, al pasar sobre el iframe de
   * Collabora el navegador le entrega a él los movimientos y la ventana se "suelta".
   */
  private arrastre(e: PointerEvent, paso: (dx: number, dy: number) => void, fin: () => void) {
    if (e.button !== 0) return;
    e.preventDefault();
    const el = e.currentTarget as HTMLElement;
    el.setPointerCapture?.(e.pointerId);
    const x0 = e.clientX;
    const y0 = e.clientY;
    this.arrastrando.set(true);
    const mover = (m: PointerEvent) => paso(m.clientX - x0, m.clientY - y0);
    const soltar = () => {
      el.removeEventListener('pointermove', mover);
      el.removeEventListener('pointerup', soltar);
      el.removeEventListener('pointercancel', soltar);
      this.arrastrando.set(false);
      fin();
    };
    el.addEventListener('pointermove', mover);
    el.addEventListener('pointerup', soltar);
    el.addEventListener('pointercancel', soltar);
  }

  protected mover(e: PointerEvent) {
    if (this.modo() !== 'flotante' || (e.target as HTMLElement).closest('button')) return;
    const c0 = this.caja();
    this.arrastre(
      e,
      (dx, dy) => this.caja.set(this.ajustar({ ...c0, x: c0.x + dx, y: c0.y + dy })),
      () => guardar(CLAVE_CAJA, this.caja()),
    );
  }

  protected agrandar(e: PointerEvent) {
    const c0 = this.caja();
    this.arrastre(
      e,
      (dx, dy) => {
        const W = this.host.clientWidth;
        const H = this.host.clientHeight;
        this.caja.set({ ...c0, w: Math.max(MIN_W, Math.min(c0.w + dx, W - c0.x - MARGEN)), h: Math.max(MIN_H, Math.min(c0.h + dy, H - c0.y - MARGEN)) });
      },
      () => guardar(CLAVE_CAJA, this.caja()),
    );
  }

  protected ensanchar(e: PointerEvent) {
    const w0 = this.lateral();
    this.arrastre(
      e,
      (dx) => this.lateral.set(this.anchoLateral(w0 + dx)),
      () => guardar(CLAVE_LATERAL, this.lateral()),
    );
  }
}
