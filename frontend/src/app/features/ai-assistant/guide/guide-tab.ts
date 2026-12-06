import { ChangeDetectionStrategy, Component, computed, effect, inject } from '@angular/core';
import { markdown } from '../../../core/markdown';
import { Icon } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { FillService } from '../fill/fill.service';
import { GuideService } from '../guide.service';

const ASK_FIELD =
  '¿Cómo debo llenar este campo? Indica qué valor va, de dónde saco el dato y en qué norma se basa.';

/** Pestaña "Guía": valores permitidos, texto literal del instructivo y documentos de apoyo del campo. */
@Component({
  selector: 'app-guide-tab',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon],
  templateUrl: './guide-tab.html',
  styleUrl: './guide-tab.css',
})
export class GuideTab {
  protected readonly store = inject(AssistantStore);
  protected readonly guide = inject(GuideService);
  protected readonly fill = inject(FillService);

  protected readonly field = this.store.field;
  /** Dato que la IA encontró en los archivos para este campo. */
  protected readonly suggestion = computed(() => {
    const f = this.field();
    return f ? (this.fill.byId().get(f.id) ?? null) : null;
  });
  protected readonly documents = computed(() => {
    const f = this.field();
    return f ? this.guide.documentsFor(f) : [];
  });
  protected readonly allowedValues = computed(() => {
    const v = this.field()?.validacion?.valores ?? [];
    return markdown(
      ['| Valor |', '|:--|', ...v.map((x) => `| ${x.replace(/\|/g, '\\|')} |`)].join('\n'),
    );
  });
  protected readonly instructions = computed(() => {
    const f = this.field();
    const t = f ? this.guide.sectionText(f.seccion) : undefined;
    if (t === undefined) return null;
    return markdown(
      t.replace(/^##[^\n]*\n/, '') || '_El instructivo no tiene texto propio para este numeral._',
    );
  });

  constructor() {
    // Traer el texto del instructivo del numeral al elegir un campo.
    effect(() => {
      const f = this.field();
      if (f) this.guide.loadSection(f.seccion);
    });
  }

  protected askAboutField() {
    this.store.ask(ASK_FIELD);
  }
}
