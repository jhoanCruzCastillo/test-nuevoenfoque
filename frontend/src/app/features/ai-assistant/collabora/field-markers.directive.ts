import { Directive, ElementRef, OnDestroy, effect, inject } from '@angular/core';
import { AssistantStore } from '../assistant.store';
import { FillService } from '../fill/fill.service';
import { GuideService } from '../guide.service';
import { Campo } from '../models';
import { drawActiveField } from './active-field-layer';
import { drawFillRun } from './fill-animation-layer';
import { SPOT_MS, SpotCell, centerOn, drawSpotlight } from './spotlight-layer';
import {
  CollaboraApp,
  MARKER_SECTION,
  addCanvasSection,
  cellAtPointer,
  collaboraApp,
  isSheetSelected,
  removeCanvasSection,
  selectedSheet,
  sheetIndex,
  toRange,
} from './collabora';

// Claves de nuestras marcas en la sección de Collabora (no chocan con las suyas).
const MARKS = {
  fill: 'nuevo-enfoque:campos:fondo',
  border: 'nuevo-enfoque:campos:borde',
  hoverFill: 'nuevo-enfoque:encima:fondo',
  hoverBorder: 'nuevo-enfoque:encima:borde',
} as const;
const ACTIVE_SECTION = 'nuevo-enfoque campo activo';
const ACTIVE_DRAWING_ORDER = 94; // cursor de celda de Collabora: 93; marcador de autorrelleno: 95
const FILL_SECTION = 'nuevo-enfoque llenado';
const FILL_DRAWING_ORDER = 96; // encima del cursor y del campo activo: el llenado manda
const WATCH_MS = 1000;
const SPOT_SECTION = 'nuevo-enfoque foco';
const SPOT_DRAWING_ORDER = 97; // encima de todo: es lo que el usuario acaba de pedir ver
/** GoToCell cambia de hoja y desplaza la vista a su manera: se centra después de que termine. */
const SPOT_SETTLE_MS = 250;
const SPOT_WAIT_MS = 4000;

/**
 * Marca en la hoja que se está viendo (la principal o un anexo) los campos que se llenan y avisa al
 * asistente del campo en que se hace clic.
 *
 *   <iframe appFieldMarkers …>
 *
 * Las marcas no son una capa encima del editor: se registran en la sección nativa "cell range marker"
 * de Collabora (que las pinta en el mismo cuadro que las celdas) y el campo activo en una sección
 * propia con degradado y brillo. Así siguen al scroll y al zoom sin retraso ni cálculos propios.
 */
@Directive({ selector: 'iframe[appFieldMarkers]' })
export class FieldMarkers implements OnDestroy {
  private readonly frame = inject<ElementRef<HTMLIFrameElement>>(ElementRef).nativeElement;
  private readonly guide = inject(GuideService);
  private readonly store = inject(AssistantStore);
  private readonly fill = inject(FillService);
  private frameReq = 0;
  private spotReq = 0;
  private spotTimer = 0;
  /** Campo resaltado, con el momento en que empezó a parpadear (lo lee la sección del canvas). */
  private spotCell: SpotCell | null = null;

  private doc: Document | null = null;
  private hover: Campo | null = null;
  private painted = ''; // estado de las marcas ya registradas en Collabora
  private readonly watch: number;

  private readonly onLoad = () => this.attach();
  private readonly onMove = (e: MouseEvent) => this.setHover(this.fieldAt(e));
  private readonly onLeave = () => this.setHover(null);
  private readonly onDown = (e: MouseEvent) => {
    if (e.button !== 0) return;
    const c = this.fieldAt(e);
    if (c) this.store.select(c);
  };

  constructor() {
    this.frame.addEventListener('load', this.onLoad);
    effect(() => {
      this.guide.guide();
      this.store.field();
      this.paint();
    });
    // Collabora pinta las marcas por su cuenta (scroll, zoom, cambio de hoja). Solo hay que volver a
    // registrarlas si el editor se recargó o se cambió de hoja.
    this.watch = window.setInterval(() => this.paint(), WATCH_MS);
    // Mientras hay un llenado, la hoja se redibuja en cada cuadro para animar los campos.
    effect(() => {
      if (this.fill.run()) this.animate();
    });
    // Clic en la celda de un dato en el panel: centrar el campo en la vista y hacerlo parpadear.
    effect(() => {
      const s = this.fill.spot();
      if (s) this.spotlight(s);
    });
  }

  /** Espera a que la hoja del campo esté a la vista, la desplaza para centrarlo y anima el resalte. */
  private spotlight(s: SpotCell) {
    clearTimeout(this.spotTimer);
    cancelAnimationFrame(this.spotReq);
    this.spotReq = 0;
    const desde = performance.now();
    let cambioDeHoja = false;
    const listo = () => {
      const app = this.app;
      if (this.fill.spot() !== s) return;
      if (!app || !isSheetSelected(app, s.hoja)) {
        cambioDeHoja = true;
        if (performance.now() - desde < SPOT_WAIT_MS) this.spotTimer = window.setTimeout(listo, 100);
        return;
      }
      // Recién abierta la hoja, Collabora todavía acomoda la vista en su cursor: se centra después.
      if (cambioDeHoja) {
        cambioDeHoja = false;
        this.spotTimer = window.setTimeout(listo, 400);
        return;
      }
      centerOn(app, s);
      // El parpadeo empieza cuando el campo ya está en su lugar.
      const arranque = performance.now();
      this.spotCell = { ...s, t: arranque };
      addCanvasSection(app, SPOT_SECTION, SPOT_DRAWING_ORDER, (ctx) => {
        const a = this.app;
        const c = this.spotCell;
        if (a && c && isSheetSelected(a, c.hoja)) drawSpotlight(ctx, a, c, performance.now());
      });
      const tick = () => {
        const a = this.app;
        if (!a || this.fill.spot() !== s || performance.now() - arranque > SPOT_MS) {
          this.spotReq = 0;
          if (this.fill.spot() !== s) return; // otro clic tomó el relevo
          this.spotCell = null;
          removeCanvasSection(a, SPOT_SECTION);
          a?.sectionContainer.requestReDraw();
          return;
        }
        a.sectionContainer.requestReDraw();
        this.spotReq = requestAnimationFrame(tick);
      };
      this.spotReq = requestAnimationFrame(tick);
    };
    this.spotTimer = window.setTimeout(listo, SPOT_SETTLE_MS);
  }

  private animate() {
    if (this.frameReq) return;
    const tick = () => {
      this.frameReq = 0;
      const run = this.fill.run();
      const app = this.app;
      if (!run || !app) {
        app?.sectionContainer.requestReDraw();
        return;
      }
      addCanvasSection(app, FILL_SECTION, FILL_DRAWING_ORDER, (ctx) => this.drawFill(ctx));
      app.sectionContainer.requestReDraw();
      if (run.alive()) this.frameReq = requestAnimationFrame(tick);
    };
    this.frameReq = requestAnimationFrame(tick);
  }

  private drawFill(ctx: CanvasRenderingContext2D) {
    const run = this.fill.run();
    const app = this.app;
    const dl = app?.map?._docLayer;
    const hoja = dl?._partNames?.[dl._selectedPart];
    if (run && app && hoja) drawFillRun(ctx, app, run, hoja);
  }

  ngOnDestroy() {
    clearInterval(this.watch);
    cancelAnimationFrame(this.frameReq);
    cancelAnimationFrame(this.spotReq);
    clearTimeout(this.spotTimer);
    this.frame.removeEventListener('load', this.onLoad);
    this.clear();
    this.detach();
  }

  private get app(): CollaboraApp | null {
    return collaboraApp(this.frame);
  }

  private setHover(c: Campo | null) {
    if (c === this.hover) return;
    this.hover = c;
    this.paint();
  }

  private fieldAt(e: MouseEvent): Campo | null {
    const app = this.app;
    const hoja = app && this.guide.guide() ? selectedSheet(app) : null;
    if (!hoja) return null;
    const cell = cellAtPointer(app, e);
    return cell ? (this.guide.cells().get(`${hoja}|${cell.col},${cell.row}`) ?? null) : null;
  }

  /**
   * Con fillOpacity Collabora dibuja solo el relleno y sin él solo el borde: por eso cada estado
   * usa dos claves.
   */
  private paint() {
    const g = this.guide.guide();
    const app = this.app;
    const sec = app?.sectionContainer.getSectionWithName(MARKER_SECTION);
    if (!g || !sec?.setMarkers) {
      this.painted = '';
      return;
    }
    // Se marcan los campos de la hoja que se está viendo (la principal o un anexo).
    const hoja = selectedSheet(app);
    const part = hoja ? sheetIndex(app, hoja) : -1;
    if (part < 0) return;
    const active = this.store.field();
    const hover = this.hover && this.hover !== active && this.hover.hoja === hoja ? this.hover : null;
    const state = `${part}|${active?.id}|${hover?.id}`;
    // Si Collabora recreó la sección (recarga del documento), las marcas ya no están.
    if (state === this.painted && sec.sectionProperties.markers.has(MARKS.border)) return;
    this.painted = state;

    const all = (this.guide.marks().get(hoja!) ?? []).map(toRange);
    sec.setMarkers(MARKS.fill, all, part, { color: 'rgb(124, 58, 237)', fillOpacity: 0.07 });
    sec.setMarkers(MARKS.border, all, part, { color: 'rgba(124, 58, 237, 0.5)' });
    if (hover) {
      sec.setMarkers(MARKS.hoverFill, [toRange(hover)], part, {
        color: 'rgb(124, 58, 237)',
        fillOpacity: 0.08,
      });
      sec.setMarkers(MARKS.hoverBorder, [toRange(hover)], part, { color: 'rgb(124, 58, 237)' });
    } else {
      sec.clearMarkers(MARKS.hoverFill);
      sec.clearMarkers(MARKS.hoverBorder);
    }
    addCanvasSection(app, ACTIVE_SECTION, ACTIVE_DRAWING_ORDER, (ctx) => this.drawActive(ctx));
    app.sectionContainer.requestReDraw();
  }

  private drawActive(ctx: CanvasRenderingContext2D) {
    const c = this.store.field();
    const app = this.app;
    if (c && app && isSheetSelected(app, c.hoja)) drawActiveField(ctx, app, c);
  }

  private clear() {
    const app = this.app;
    const sec = app?.sectionContainer.getSectionWithName(MARKER_SECTION);
    for (const k of Object.values(MARKS)) sec?.clearMarkers?.(k);
    removeCanvasSection(app, ACTIVE_SECTION);
    removeCanvasSection(app, FILL_SECTION);
    removeCanvasSection(app, SPOT_SECTION);
    this.painted = '';
  }

  private attach() {
    this.detach();
    try {
      const d = this.frame.contentDocument;
      if (!d) return;
      d.addEventListener('mousemove', this.onMove, true);
      d.addEventListener('mouseleave', this.onLeave, true);
      d.addEventListener('mousedown', this.onDown, true);
      this.doc = d;
    } catch {
      /* iframe de otro origen: sin asistente */
    }
  }

  private detach() {
    this.doc?.removeEventListener('mousemove', this.onMove, true);
    this.doc?.removeEventListener('mouseleave', this.onLeave, true);
    this.doc?.removeEventListener('mousedown', this.onDown, true);
    this.doc = null;
  }
}
