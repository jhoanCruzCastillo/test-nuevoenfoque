import { ChangeDetectionStrategy, Component, ElementRef, computed, effect, inject, input, untracked } from '@angular/core';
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
  host: { '[attr.role]': "embedded() ? null : 'dialog'", '[attr.aria-label]': "embedded() ? null : 'Llenar la ficha con tus archivos'", '[class.embedded]': 'embedded()' },
})
export class FillReview {
  /**
   * Incrustada en otra pantalla (el análisis de la ficha): solo la lista y el botón de llenar, sin su
   * encabezado ni sus pestañas; el filtro lo pone quien la incrusta y la lista se desplaza con esa pantalla.
   */
  readonly embedded = input(false);
  protected readonly fill = inject(FillService);
  protected readonly files = inject(AttachmentsService);

  protected readonly filters: { id: FillFilter; label: string }[] = [
    { id: 'todos', label: 'Todos' },
    { id: 'nuevos', label: 'Nuevos' },
    { id: 'conflictos', label: 'Conflictos' },
    { id: 'reemplazos', label: 'Reemplazan datos' },
    { id: 'analisis', label: 'Análisis' },
  ];

  protected readonly counts = computed(() => ({
    todos: this.fill.count('todos'),
    nuevos: this.fill.count('nuevos'),
    conflictos: this.fill.count('conflictos'),
    reemplazos: this.fill.count('reemplazos'),
    analisis: this.fill.count('analisis'),
  }));

  private readonly host: ElementRef<HTMLElement> = inject(ElementRef);

  constructor() {
    // Si se abrió para ver un numeral o una tabla (desde la revisión), la lista va a ese grupo y lo resalta.
    // Se espera a que el grupo exista: la propuesta puede estar recargándose.
    effect(() => {
      const f = this.fill.focus();
      const grupos = this.fill.groups();
      if (!f || !(this.fill.open() || this.embedded())) return;
      const sec = f.secciones.find((s) => grupos.some((g) => g.seccion === s));
      if (!sec) return;
      untracked(() => this.fill.focus.set(null));
      // El DOM de la lista se pinta después de este efecto.
      setTimeout(() => {
        const el = [...this.host.nativeElement.querySelectorAll<HTMLElement>('[data-seccion]')].find((x) => x.dataset['seccion'] === sec);
        if (!el) return;
        el.scrollIntoView({ block: 'start', behavior: 'smooth' });
        el.classList.add('spot');
        setTimeout(() => el.classList.remove('spot'), 2400);
      }, 60);
    });
  }

  /** Color de la pestaña Análisis: rojo si algo no cuadra, verde si todo cuadra, gris si falta llenar. */
  protected readonly checksState = computed(() => {
    const k = this.fill.proposal()?.cuadres ?? [];
    if (!k.length) return null;
    if (k.some((x) => x.estado === 'distinto')) return 'distinto';
    return k.every((x) => x.estado === 'ok') ? 'ok' : 'pendiente';
  });

  /**
   * Incrustada solo se llena lo que está a la vista: los datos marcados de la lista que se muestra (fuera de
   * ella puede haber reemplazos marcados que aquí no se ven).
   */
  private readonly visibleOn = computed(() =>
    this.fill
      .groups()
      .flatMap((g) => g.campos)
      .filter((c) => !c.virtual && this.fill.isOn(c.id))
      .map((c) => c.id),
  );
  protected readonly toFill = computed(() => (this.embedded() ? this.visibleOn().length : this.fill.selectedCount()));

  protected applyFill() {
    return this.embedded() ? this.fill.apply(this.visibleOn()) : this.fill.apply();
  }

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
