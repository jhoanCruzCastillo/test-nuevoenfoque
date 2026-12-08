import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { AttachmentsService } from '../files/attachments.service';
import { CampoPropuesto, OpcionDato } from '../models';
import { FillFilter, FillResult, FillService } from './fill.service';
import { SourceLink } from './source-link';

/**
 * Revisión antes de llenar: los datos que la IA encontró en los archivos, por numeral, con su fuente.
 * El usuario marca qué entra, resuelve los conflictos y con un clic se escriben en la ficha.
 */
@Component({
  selector: 'app-fill-review',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, SourceLink, DotSphere],
  templateUrl: './fill-review.html',
  styleUrl: './fill-review.css',
  host: { role: 'dialog', 'aria-label': 'Llenar la ficha con tus archivos' },
})
export class FillReview {
  protected readonly fill = inject(FillService);
  protected readonly files = inject(AttachmentsService);

  protected readonly filters: { id: FillFilter; label: string }[] = [
    { id: 'todos', label: 'Todos' },
    { id: 'nuevos', label: 'Nuevos' },
    { id: 'conflictos', label: 'Conflictos' },
    { id: 'reemplazos', label: 'Reemplazan datos' },
    { id: 'analisis', label: 'Análisis' },
  ];

  protected readonly counts = computed(() => {
    const p = this.fill.pending();
    return {
      todos: p.length,
      nuevos: p.filter((c) => c.estado === 'nuevo').length,
      conflictos: p.filter((c) => c.conflicto).length,
      reemplazos: p.filter((c) => c.estado === 'distinto').length,
      analisis: this.fill.proposal()?.cuadres?.length ?? 0,
    };
  });

  /** Color de la pestaña Análisis: rojo si algo no cuadra, verde si todo cuadra, gris si falta llenar. */
  protected readonly checksState = computed(() => {
    const k = this.fill.proposal()?.cuadres ?? [];
    if (!k.length) return null;
    if (k.some((x) => x.estado === 'distinto')) return 'distinto';
    return k.every((x) => x.estado === 'ok') ? 'ok' : 'pendiente';
  });

  protected readonly percent = computed(() => {
    const p = this.fill.progress();
    return p ? Math.round((100 * p.hechos) / p.total) : 0;
  });

  protected value(v: string | number) {
    return typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 6 }) : v;
  }

  protected hasIssues(r: FillResult) {
    return r.estado === 'error' || r.problemas.length > 0 || r.observaciones.length > 0 || r.cancelado;
  }

  protected abs(n: number) {
    return Math.abs(n);
  }

  /** ¿La opción viene de un archivo que corrige a otros (fe de erratas)? */
  protected readonly leadsTitle =
    'Lo que escribirá el formato con esta respuesta, calculado con sus fórmulas y los demás datos propuestos. En rojo si la ficha termina en un aviso (no procede, no es pertinente…).';

  protected corrects(o: OpcionDato) {
    return o.fuentes.some((f) => f.corrige);
  }

  protected goToCell(hoja: string, celda: string) {
    this.fill.goTo({ hoja, celda });
  }

  protected chosen(c: CampoPropuesto) {
    return this.fill.choice()[c.id] ?? null;
  }
}
