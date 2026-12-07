import { NgTemplateOutlet } from '@angular/common';
import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { EditorBridge } from '../collabora/editor-bridge';
import { AssistantStore } from '../assistant.store';
import { FillService } from '../fill/fill.service';
import { GuideService } from '../guide.service';
import { Ajuste, CeldaMapa, LugarRevision, Observacion } from '../models';
import { ReviewService } from './review.service';

/**
 * Pestaña "Revisión": el estado de la ficha. Qué errores hay que corregir, qué conviene revisar, qué
 * no cuadra con los documentos y qué numerales faltan llenar. Cada punto lleva a su celda.
 */
@Component({
  selector: 'app-review-tab',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere, NgTemplateOutlet],
  templateUrl: './review-tab.html',
  styleUrl: './review-tab.css',
})
export class ReviewTab {
  protected readonly review = inject(ReviewService);
  protected readonly fill = inject(FillService);
  private readonly store = inject(AssistantStore);
  private readonly guide = inject(GuideService);
  private readonly bridge = inject(EditorBridge);

  /** El editor está listo para escribir (para aplicar un ajuste). */
  protected readonly ready = this.bridge.ready;

  /** Totales que no cuadran con los documentos (del último análisis de los archivos). */
  protected readonly mismatches = this.fill.mismatches;

  protected readonly mainSheet = computed(() => this.guide.guide()?.hoja ?? '');

  protected readonly clean = computed(() => {
    const r = this.review.current();
    return !!r && !r.errores.length && !r.faltan.length && !this.mismatches().length;
  });

  protected readonly when = computed(() => {
    const r = this.review.current();
    return r ? new Date(r.generado).toLocaleTimeString('es-PE', { hour: '2-digit', minute: '2-digit' }) : '';
  });

  protected go(p: LugarRevision) {
    this.fill.goTo(p);
  }

  /** ¿Hay un campo de la guía en esa celda? (para preguntarle a la IA sobre él). */
  protected canAsk(o: LugarRevision) {
    return o.hoja === this.guide.guide()?.hoja && !!this.guide.field(o.celda);
  }

  protected ask(o: Observacion) {
    const campo = this.guide.field(o.celda);
    if (!campo) return;
    this.store.select(campo);
    this.fill.goTo(o);
    this.store.ask(`La revisión de la ficha dice: «${o.mensaje}» ¿Qué debo poner o corregir aquí?`);
  }

  protected fixLabel(a: Ajuste) {
    return a.tipo === 'directo' ? `Aplicar ${a.celda} = ${a.valor.toLocaleString('es-PE')}` : 'Probar el ajuste';
  }

  /** Lugar al que lleva una celda del mapa (para el botón de ir a la celda). */
  protected place(x: CeldaMapa): LugarRevision {
    return { numeral: '', titulo: '', hoja: x.hoja, celda: x.celda, fila: x.fila, col: x.col };
  }

  /** "Anexo 2. Presup. Infraestruct." → "Anexo 2"; "FTE Sección B-F" se queda. */
  protected sheetShort(h: string) {
    return /^Anexo\s*\d+/i.exec(h)?.[0] ?? (h.length > 16 ? h.slice(0, 16) + '…' : h);
  }

  protected show(v: string | number | null) {
    if (v === null || v === '') return 'vacía';
    return typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : v;
  }

  protected money(n: number | null) {
    return n === null ? '—' : 'S/ ' + n.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  protected pct(a: { total: number; llenos: number }) {
    return a.total ? Math.round((a.llenos / a.total) * 100) : 100;
  }
}
