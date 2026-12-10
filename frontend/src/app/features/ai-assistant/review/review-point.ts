import { NgTemplateOutlet } from '@angular/common';
import { ChangeDetectionStrategy, Component, inject, input, signal } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { EditorBridge } from '../collabora/editor-bridge';
import { FillFilter, FillService } from '../fill/fill.service';
import { Ajuste, CeldaMapa, LugarRevision, Observacion } from '../models';
import { ReviewService } from './review.service';

/** Un punto de la revisión: una observación completa o solo un lugar (numeral sin llenar). */
export type PuntoRevision = LugarRevision & Partial<Pick<Observacion, 'mensaje' | 'entradas' | 'decisiones' | 'consecuencias' | 'camino'>>;

/**
 * Por qué pasa un punto de la revisión y cómo corregirlo: de qué depende («Por qué») y la corrección
 * asistida (buscar el dato en los archivos, ajustar un control, pedir una propuesta a la IA). Lo usan la
 * pestaña Revisión y el análisis de la ficha; el estado de cada corrección vive en ReviewService, así que
 * es el mismo se mire desde donde se mire.
 */
@Component({
  selector: 'app-review-point',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere, NgTemplateOutlet],
  templateUrl: './review-point.html',
  styleUrl: './review-point.css',
  // Sus elementos se acomodan como hijos directos del punto que lo contiene.
  styles: [':host { display: contents; } :host p { margin: 2px 0 0; font-size: 13px; line-height: 1.4; }'],
})
export class ReviewPoint {
  readonly punto = input.required<PuntoRevision>();
  /** Es un control del formato: se le puede calcular un ajuste y pedir una propuesta a la IA. */
  readonly ajustable = input(false);
  readonly showWhy = input(true);
  /** Qué hacer con «Ver en el llenado» (por defecto abre la pantalla de llenado). */
  readonly verLlenado = input<((ll: { filtro: FillFilter; secciones: string[] }) => void) | null>(null);

  protected readonly review = inject(ReviewService);
  private readonly fill = inject(FillService);
  private readonly bridge = inject(EditorBridge);

  /** El editor está listo para escribir (para aplicar un ajuste). */
  protected readonly ready = this.bridge.ready;

  protected openFill(ll: { filtro: FillFilter; secciones: string[] }) {
    const f = this.verLlenado();
    if (f) f(ll);
    else this.fill.openReview(ll.filtro, ll.secciones);
  }

  protected go(p: LugarRevision) {
    this.fill.goTo(p);
  }

  protected goCell(hoja: string, celda: string) {
    this.fill.goTo({ hoja, celda });
  }

  protected fixLabel(a: Ajuste) {
    return a.tipo === 'directo' ? `Aplicar ${a.celda} = ${a.valor.toLocaleString('es-PE')}` : 'Probar el ajuste';
  }

  /** "K795" en la hoja del punto; "Anexo 2 H786" en otra. */
  protected cellName(hoja: string, celda: string, de: string) {
    return hoja === de ? celda : `${this.sheetShort(hoja)} ${celda}`;
  }

  /** Último texto copiado (para mostrar "Copiado" en su botón). */
  protected readonly copied = signal<string | null>(null);

  protected async copy(texto: string) {
    try {
      await navigator.clipboard.writeText(texto);
      this.copied.set(texto);
      setTimeout(() => this.copied() === texto && this.copied.set(null), 2000);
    } catch {
      /* sin permiso para el portapapeles: el texto sigue a la vista para copiarlo a mano */
    }
  }

  /** Lugar al que lleva una celda del mapa (para el botón de ir a la celda). */
  protected place(x: CeldaMapa): LugarRevision {
    return { numeral: '', titulo: '', hoja: x.hoja, celda: x.celda, fila: x.fila, col: x.col };
  }

  /** "Anexo 2. Presup. Infraestruct." → "Anexo 2"; "FTE Sección B-F" se queda. */
  protected sheetShort(h: string) {
    return /^Anexo\s*\d+/i.exec(h)?.[0] ?? (h.length > 16 ? h.slice(0, 16) + '…' : h);
  }

  protected show(v: string | number | boolean | null) {
    if (v === null || v === '') return 'vacía';
    return typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : String(v);
  }
}
