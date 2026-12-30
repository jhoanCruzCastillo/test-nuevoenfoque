import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { FillService } from '../fill/fill.service';
import { AttachmentsService, analysisProblem } from '../files/attachments.service';
import { GuideService } from '../guide.service';
import { Adjunto, CeldaMapa, LugarRevision, Observacion } from '../models';
import { ReviewPoint } from './review-point';
import { ReviewService } from './review.service';

/**
 * Pestaña "Revisión": el estado de la ficha. Qué errores hay que corregir, qué conviene revisar, qué
 * no cuadra con los documentos y qué numerales faltan llenar. Cada punto lleva a su celda.
 */
@Component({
  selector: 'app-review-tab',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere, ReviewPoint],
  templateUrl: './review-tab.html',
  // review-point.css: las decisiones de la ficha usan sus .chip-cell.
  styleUrls: ['./review-tab.css', './review-point.css'],
})
export class ReviewTab {
  protected readonly review = inject(ReviewService);
  protected readonly fill = inject(FillService);
  private readonly store = inject(AssistantStore);
  private readonly guide = inject(GuideService);

  /** Totales que no cuadran con los documentos (del último análisis de los archivos). */
  protected readonly mismatches = this.fill.mismatches;

  protected readonly mainSheet = computed(() => this.guide.guide()?.hoja ?? '');

  // ---- Tus archivos: cómo quedó su análisis y qué traen que la ficha todavía no tiene.
  protected readonly files = inject(AttachmentsService);
  /** Archivos que no se pudieron leer o analizar por completo, con el motivo (todos se pueden reintentar). */
  protected readonly fileProblems = computed(() =>
    this.files
      .items()
      .map((a) => ({ a, p: analysisProblem(a) }))
      .filter((x): x is { a: Adjunto; p: NonNullable<ReturnType<typeof analysisProblem>> } => x.p !== null)
      .map(({ a, p }) => ({
        a,
        motivo:
          p === 'lectura'
            ? `No se pudo leer su contenido${a.error ? ` (${a.error.replace(/^No se pudo leer el contenido:\s*/, '').replace(/\.$/, '')})` : ''}. ` +
              'Si vuelve a fallar, puede estar dañado o protegido con contraseña: ábrelo en tu computadora, guárdalo de nuevo (o expórtalo a PDF) y súbelo otra vez.'
            : p === 'error'
              ? `Falló el análisis${a.analisis?.error ? ` (${a.analisis.error.slice(0, 120)})` : ''}: sus datos no están en la revisión.`
              : p === 'incompleto'
                ? `Se analizó a medias: faltó leer ${a.analisis!.incompletos!.length === 1 ? 'el numeral' : 'los numerales'} ${a.analisis!.incompletos!.join(', ')}.`
                : 'Todavía no se analizó.',
      })),
  );
  /**
   * Datos de los archivos que la ficha no tiene (nuevos) o tiene con otro valor (distintos: números, opciones,
   * fechas, textos cortos). Un texto largo (descripción, comentario) redactado de otra forma no es un dato que
   * contradiga a la ficha: se cuenta aparte, como redacción.
   */
  protected readonly fromFiles = computed(() => {
    const p = this.fill.pending().filter((c) => !c.virtual);
    const largo = (v: unknown) => typeof v === 'string' && v.trim().length > 40;
    const redaccion = (c: (typeof p)[number]) => c.estado === 'distinto' && (largo(c.actual) || largo(c.opciones[0]?.valor));
    const datos = p.filter((c) => !redaccion(c));
    return {
      nuevos: datos.filter((c) => c.estado === 'nuevo').length,
      distintos: datos.filter((c) => c.estado === 'distinto').length,
      conflictos: datos.filter((c) => c.conflicto).length,
      redaccion: p.filter(redaccion).length,
    };
  });
  protected readonly filesOk = computed(
    () =>
      !this.files.analyzing() &&
      !this.fileProblems().length &&
      !this.fromFiles().nuevos &&
      !this.fromFiles().distintos &&
      !this.fill.outdated().length,
  );

  protected retryAll() {
    for (const x of this.fileProblems()) this.files.reanalyze(x.a);
  }

  protected readonly clean = computed(() => {
    const r = this.review.current();
    return !!r && !r.errores.length && !r.faltan.length && !this.mismatches().length && this.filesOk();
  });

  protected readonly when = computed(() => {
    const r = this.review.current();
    // 24 horas: «02:20 a. m.» terminaba en punto y la frase quedaba con dos.
    return r ? new Date(r.generado).toLocaleTimeString('es-PE', { hour: '2-digit', minute: '2-digit', hour12: false }) : '';
  });

  protected go(p: LugarRevision) {
    this.fill.goTo(p);
  }

  /** ¿Hay un campo de la guía en esa celda? (para preguntarle a la IA sobre él). */
  protected canAsk(o: LugarRevision) {
    return !!this.guide.fieldAt(o.hoja, o.celda);
  }

  protected ask(o: Observacion) {
    const campo = this.guide.fieldAt(o.hoja, o.celda);
    if (!campo) return;
    this.store.select(campo);
    this.fill.goTo(o);
    this.store.ask(`La revisión ${this.files.w().de} dice: «${o.mensaje}» ¿Qué debo poner o corregir aquí?`);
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
