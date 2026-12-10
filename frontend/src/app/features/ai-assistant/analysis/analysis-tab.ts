import { ChangeDetectionStrategy, Component, computed, effect, inject, untracked } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { AttachmentsService } from '../files/attachments.service';
import { AnalysisService } from './analysis.service';

/**
 * Pestaña «Análisis»: lanza el análisis completo de la ficha (la ficha, tus archivos, el instructivo y los
 * documentos de la plataforma, con la IA) y resume cómo quedó. El detalle se resuelve en la ventana de
 * resultados (analysis-review).
 */
@Component({
  selector: 'app-analysis-tab',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere],
  templateUrl: './analysis-tab.html',
  styleUrl: './analysis-tab.css',
})
export class AnalysisTab {
  protected readonly analysis = inject(AnalysisService);
  protected readonly files = inject(AttachmentsService);

  private readonly store = inject(AssistantStore);

  constructor() {
    // Al abrir la pestaña, y al cambiar de Excel con ella abierta, se trae el último análisis.
    effect(() => {
      if (this.store.template() && !this.analysis.result()) untracked(() => void this.analysis.ensureLoaded());
    });
  }

  protected readonly percent = computed(() => {
    const p = this.analysis.progress();
    return p?.total ? Math.round((100 * p.hechos) / p.total) : null;
  });

  /** Cuántas observaciones hay de cada clase, para el resumen. */
  protected readonly counts = computed(() => {
    const p = this.analysis.pending();
    const n = (...clases: string[]) => p.filter((o) => clases.includes(o.clase)).length;
    return { corregir: n('error'), revisar: n('aviso'), faltan: n('falta'), noCuadra: n('cuadre', 'distinto'), archivos: n('archivo') };
  });

  protected when(iso: string | null) {
    if (!iso) return '';
    const d = new Date(iso);
    const hoy = new Date().toDateString() === d.toDateString();
    const hora = d.toLocaleTimeString('es-PE', { hour: '2-digit', minute: '2-digit', hour12: false });
    return hoy ? `hoy a las ${hora}` : `el ${d.toLocaleDateString('es-PE', { day: 'numeric', month: 'short' })} a las ${hora}`;
  }
}
