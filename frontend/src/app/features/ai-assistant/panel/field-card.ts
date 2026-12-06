import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { Icon } from '../../../shared/icon/icon';
import { fieldKind, fieldName } from '../field-info';
import { Campo, Seccion } from '../models';

/** Tarjeta del campo elegido en la hoja: rango, numeral, tipo de dato y nombre. */
@Component({
  selector: 'app-field-card',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon],
  template: `
    <div class="top">
      <app-icon name="cell" class="ico" />
      <span class="label">Celda seleccionada</span>
      <span class="chip mono">{{ field().rango }}</span>
      <button
        class="x"
        (click)="dismiss.emit()"
        title="Quitar selección"
        aria-label="Quitar selección"
      >
        <app-icon name="close" />
      </button>
    </div>
    <strong class="name">{{ name() }}</strong>
    <div class="meta">
      <span class="sec"
        >Numeral {{ field().seccion }}
        @if (section(); as s) {
          · {{ s.titulo }}
        }
      </span>
      <span class="kind" [attr.data-kind]="kind()">{{ kind() }}</span>
    </div>
  `,
  styleUrl: './field-card.css',
})
export class FieldCard {
  readonly field = input.required<Campo>();
  readonly section = input<Seccion | null>(null);
  readonly dismiss = output<void>();

  protected readonly name = computed(() => fieldName(this.field()));
  protected readonly kind = computed(() => fieldKind(this.field()));
}
