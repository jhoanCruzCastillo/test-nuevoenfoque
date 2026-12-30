import { NgTemplateOutlet } from '@angular/common';
import { ChangeDetectionStrategy, Component, ElementRef, computed, effect, inject, untracked } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { EditorBridge } from '../collabora/editor-bridge';
import { FillReview } from '../fill/fill-review';
import { FillFilter, FillService } from '../fill/fill.service';
import { SourceLink } from '../fill/source-link';
import { AttachmentsService } from '../files/attachments.service';
import { SourceViewerService } from '../files/source-viewer';
import { GuideService } from '../guide.service';
import { Fuente, PuntoAnalisis } from '../models';
import { ReviewPoint } from '../review/review-point';
import { AnalysisService, AnalysisTabId } from './analysis.service';

const CLASES: Record<PuntoAnalisis['clase'], string> = {
  archivo: 'Archivo sin analizar',
  falta: 'Falta llenar',
  error: 'Por corregir',
  aviso: 'Por revisar',
  cuadre: 'No cuadra con tu documento',
  distinto: 'No concuerda con tu archivo',
  alcance: 'No concuerda con tu proyecto',
  hallazgo: 'Hallazgo de la IA',
};

/**
 * Resultados del análisis de la ficha, sobre el panel del asistente (la hoja queda a la vista para ir a cada
 * celda y corregir). Pestañas: Observaciones (lo que hay que resolver, en orden, con su guía, sus correcciones
 * y su estado), Corregidos (lo que el usuario marcó como solucionado y lo que se corrigió en la ficha), Nuevos
 * (datos de los archivos listos para llenar: la misma lista del llenado) y Todos.
 * «Terminar» avisa, con la lista, si quedan observaciones sin resolver.
 */
@Component({
  selector: 'app-analysis-review',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere, ReviewPoint, FillReview, SourceLink, NgTemplateOutlet],
  templateUrl: './analysis-review.html',
  styleUrl: './analysis-review.css',
  host: { role: 'dialog', 'aria-label': 'Resultados del análisis' },
})
export class AnalysisReview {
  protected readonly analysis = inject(AnalysisService);
  protected readonly fill = inject(FillService);
  protected readonly files = inject(AttachmentsService);
  private readonly store = inject(AssistantStore);
  private readonly guide = inject(GuideService);
  private readonly viewer = inject(SourceViewerService);
  private readonly bridge = inject(EditorBridge);
  private readonly host: ElementRef<HTMLElement> = inject(ElementRef);

  protected readonly ready = this.bridge.ready;

  protected readonly tabs: { id: AnalysisTabId; label: string }[] = [
    { id: 'observaciones', label: 'Observaciones' },
    { id: 'corregidos', label: 'Corregidos' },
    { id: 'nuevos', label: 'Nuevos' },
    { id: 'todos', label: 'Todos' },
  ];

  protected readonly counts = computed(() => {
    const o = this.analysis.pending().length;
    const n = this.analysis.news();
    const c = this.analysis.handled().length + this.analysis.fixed().length;
    return { observaciones: o, corregidos: c, nuevos: n, todos: o + n };
  });

  /** La lista de observaciones: solo lo pendiente. Lo apartado y lo corregido van en «Corregidos». */
  protected readonly listed = this.analysis.pending;
  /** ¿Se ve esta parte en la pestaña de ahora? («Todos» las muestra todas). */
  protected sees(parte: AnalysisTabId) {
    const t = this.analysis.tab();
    return t === parte || t === 'todos';
  }
  /** De lo apartado: cuántas marcó como solucionadas y en cuántas decidió dejar la ficha como está. */
  protected readonly aside = computed(() => {
    const h = this.analysis.handled();
    const dejadas = h.filter((o) => o.descartada).length;
    return { marcadas: h.length - dejadas, dejadas, total: h.length };
  });
  /** La primera sin resolver: por ahí se empieza (su guía viene abierta). */
  protected readonly firstId = computed(() => this.analysis.pending()[0]?.id ?? null);

  constructor() {
    // «Nuevos» es la lista del llenado con su filtro de datos nuevos.
    effect(() => {
      const tab = this.analysis.tab();
      const encima = this.fill.open();
      if ((tab === 'nuevos' || tab === 'todos') && !encima) untracked(() => this.fill.filter.set('nuevos'));
    });
    // Ir a una observación de la lista (desde «conviene resolver antes» o desde el aviso al terminar).
    effect(() => {
      const id = this.analysis.focus();
      if (!id) return;
      untracked(() => {
        if (this.analysis.tab() === 'nuevos' || this.analysis.tab() === 'corregidos') this.analysis.tab.set('observaciones');
        this.analysis.focus.set(null);
      });
      setTimeout(() => {
        const el = [...this.host.nativeElement.querySelectorAll<HTMLElement>('[data-id]')].find((x) => x.dataset['id'] === id);
        if (!el) return;
        el.scrollIntoView({ block: 'start', behavior: 'smooth' });
        el.classList.add('spot');
        setTimeout(() => el.classList.remove('spot'), 2400);
      }, 60);
    });
  }

  protected kind(o: { clase: PuntoAnalisis['clase']; porConfirmar?: boolean }) {
    return o.porConfirmar ? 'Por confirmar' : CLASES[o.clase];
  }

  /** «1 observación» / «3 observaciones». */
  protected obs(n: number) {
    return n === 1 ? '1 observación' : `${n} observaciones`;
  }

  /** Observaciones sin resolver que conviene resolver antes que esta. */
  protected prior(o: PuntoAnalisis) {
    const m = this.analysis.byId();
    return o.antes.map((id) => m.get(id)).filter((x): x is PuntoAnalisis => !!x && !x.descartada && !x.marcada && !x.fueraDeAlcance);
  }

  /** ¿La observación usa las correcciones de la revisión? */
  protected fromReview(o: PuntoAnalisis) {
    return o.clase === 'falta' || o.clase === 'error' || o.clase === 'aviso';
  }

  protected needsGuide(o: PuntoAnalisis) {
    return o.clase !== 'archivo' && o.clase !== 'distinto' && o.clase !== 'alcance' && o.clase !== 'hallazgo';
  }
  /** Observaciones que dejan de pedirse al corregir esta marca de alcance. */
  protected scopeEffects(o: PuntoAnalisis) {
    return this.analysis.outOfScope().filter((x) => x.fueraDeAlcance?.por === o.id);
  }

  /** El dato propuesto de un «no concuerda» (undefined si ya se escribió o la propuesta aún carga). */
  protected field(o: PuntoAnalisis) {
    return o.campo ? this.fill.byId().get(o.campo) : undefined;
  }

  protected go(o: PuntoAnalisis) {
    if (o.hoja && o.celda) this.fill.goTo(o);
  }

  /** Datos de los archivos para un punto: los nuevos se ven aquí mismo; si hay que comparar, en el llenado. */
  protected readonly seeFill = (ll: { filtro: FillFilter; secciones: string[] }) => {
    if (ll.filtro !== 'nuevos') return this.fill.openReview(ll.filtro, ll.secciones);
    this.analysis.tab.set('nuevos');
    this.fill.focus.set(ll.secciones.length ? { secciones: ll.secciones, t: performance.now() } : null);
  };

  protected seeData(o: PuntoAnalisis) {
    const e = o.enArchivos;
    if (e) this.seeFill({ filtro: !e.distintos ? 'nuevos' : !e.nuevos ? 'reemplazos' : 'todos', secciones: e.secciones });
  }

  /** Escribe en la ficha el valor del archivo (Ctrl+Z lo deshace). */
  protected useFile(o: PuntoAnalisis) {
    const c = this.field(o);
    if (c) void this.fill.applyOne(c, 0);
  }

  protected compare(o: PuntoAnalisis) {
    this.fill.openReview('reemplazos', [o.numeral]);
  }

  protected retry(o: PuntoAnalisis) {
    const a = this.files.items().find((x) => x.id === o.archivo);
    if (a) this.files.reanalyze(a);
  }

  protected retrying(o: PuntoAnalisis) {
    const a = this.files.items().find((x) => x.id === o.archivo);
    return !!a && (a.estado === 'procesando' || a.analisis?.estado === 'en-cola' || a.analisis?.estado === 'analizando');
  }

  /** Lleva la duda al chat, con el campo elegido si la celda es de la guía. Los resultados quedan para volver. */
  protected ask(o: PuntoAnalisis) {
    const campo = o.celda ? this.guide.fieldAt(o.hoja, o.celda) : null;
    if (campo) this.store.select(campo);
    else this.store.clear();
    this.go(o);
    this.analysis.open.set(false);
    const donde = o.numeral ? `el numeral ${o.numeral} (${o.titulo})` : o.titulo;
    this.store.ask(`El análisis ${this.files.w().de} marca en ${donde}${o.celda ? `, celda ${o.celda}` : ''}: «${o.mensaje}» ¿Cómo lo resuelvo paso a paso?`);
  }

  protected openSource(x: Fuente) {
    if (!x.url || !x.vista) return;
    this.viewer.open({
      adjunto: '',
      nombre: x.detalle ? `${x.titulo} · ${x.detalle}` : x.titulo,
      pagina: x.pagina ?? null,
      cita: x.cita ?? '',
      nota: x.norma || null,
      url: x.url,
      vista: x.vista,
    });
  }

  /** Va a una observación desde el aviso de «quedan pendientes». */
  protected resume(o: PuntoAnalisis) {
    this.analysis.confirming.set(false);
    this.analysis.focus.set(o.id);
  }

  protected show(v: string | number | null | undefined) {
    if (v === null || v === undefined || v === '') return 'vacía';
    return typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 6 }) : v;
  }
}
