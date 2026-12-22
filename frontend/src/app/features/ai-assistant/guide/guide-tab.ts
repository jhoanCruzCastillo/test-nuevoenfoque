import { HttpClient } from '@angular/common/http';
import { ChangeDetectionStrategy, Component, computed, effect, inject, signal, untracked } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { markdown } from '../../../core/markdown';
import { Icon } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { saveAndWait } from '../collabora/cell-writer';
import { EditorBridge } from '../collabora/editor-bridge';
import { AttachmentsService } from '../files/attachments.service';
import { FillService } from '../fill/fill.service';
import { GuideService } from '../guide.service';
import { Campo, Impacto } from '../models';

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
  private readonly http = inject(HttpClient);
  private readonly attachments = inject(AttachmentsService);
  private readonly bridge = inject(EditorBridge);

  protected readonly field = this.store.field;
  /** Dato que la IA encontró en los archivos para este campo. */
  protected readonly suggestion = computed(() => {
    const f = this.field();
    return f ? (this.fill.byId().get(f.id) ?? null) : null;
  });
  /** La guía trae documentos de apoyo (en las fichas D1 no: la biblioteca no se muestra). */
  protected readonly withDocs = computed(() => !!this.guide.guide()?.documentos?.length);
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

  /** Qué decisiones y controles del formato mueve el campo (del mapa de condiciones de la ficha). */
  protected readonly impact = signal<Impacto | null>(null);
  protected readonly impactLoading = signal(false);
  private impactReq = 0;
  /** Escenarios con el de la respuesta actual primero. */
  protected readonly scenarios = computed(() => {
    const e = this.impact()?.escenarios ?? [];
    return [...e].sort((a, b) => Number(b.actual) - Number(a.actual));
  });
  protected readonly controlsAlert = computed(() => !!this.impact()?.controles.some((n) => n.avisa));
  /** Otras celdas vacías de las que también depende la cadena (sin ellas el resultado no es el final). */
  protected readonly missing = computed(() => {
    const vistos = new Map<string, { hoja: string; celda: string; nombre: string }>();
    for (const n of this.impact()?.cadena ?? [])
      for (const f of n.faltan) vistos.set(`${f.hoja}!${f.celda}`, f);
    return [...vistos.values()];
  });

  constructor() {
    // Traer el texto del instructivo del numeral al elegir un campo.
    effect(() => {
      const f = this.field();
      if (f) this.guide.loadSection(f.seccion);
    });
    effect(() => {
      const f = this.field();
      untracked(() => this.loadImpact(f));
    });
  }

  /** Vuelve a calcular lo que mueve el campo con lo último tecleado (primero se guarda la ficha). */
  protected async refreshImpact() {
    if (this.bridge.ready()) await saveAndWait(this.bridge, 15_000);
    await this.loadImpact(this.field());
  }

  private async loadImpact(f: Campo | null) {
    const req = ++this.impactReq;
    const id = this.attachments.excelId;
    this.impact.set(null);
    if (!f || !id || f.predefinido) return;
    this.impactLoading.set(true);
    try {
      const q = `hoja=${encodeURIComponent(f.hoja)}&celda=${encodeURIComponent(f.celda)}`;
      const r = await firstValueFrom(
        this.http.get<Impacto>(`/api/files/${encodeURIComponent(id)}/llenado/impacto?${q}`),
      );
      if (req === this.impactReq) this.impact.set(r);
    } catch {
      // Sin mapa de condiciones la guía sigue igual.
    } finally {
      if (req === this.impactReq) this.impactLoading.set(false);
    }
  }

  protected go(x: { hoja: string; celda: string }) {
    this.fill.goTo(x);
  }

  protected isCurrent(opcion: string) {
    const v = this.impact()?.valor;
    return v !== null && v !== undefined && String(v).trim().toLowerCase() === opcion.trim().toLowerCase();
  }

  protected show(v: string | number | boolean | null) {
    if (v === null || v === '') return 'vacía';
    if (v === '?') return 'no se puede anticipar';
    if (typeof v === 'boolean') return v ? 'VERDADERO' : 'FALSO';
    return typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : v;
  }

  /** "Anexo 2. Presup. Infraestruct." → "Anexo 2"; la hoja del campo no se repite. */
  protected sheetShort(h: string) {
    if (h === this.field()?.hoja) return '';
    return /^Anexo\s*\d+/i.exec(h)?.[0] ?? (h.length > 16 ? h.slice(0, 16) + '…' : h);
  }

  protected askAboutField() {
    this.store.ask(ASK_FIELD);
  }
}
