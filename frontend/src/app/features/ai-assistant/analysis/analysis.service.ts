import { HttpClient } from '@angular/common/http';
import { Injectable, computed, effect, inject, signal, untracked } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { saveAndWait, writeCells } from '../collabora/cell-writer';
import { EditorBridge } from '../collabora/editor-bridge';
import { FillService } from '../fill/fill.service';
import { AttachmentsService } from '../files/attachments.service';
import { AnalisisFicha, PuntoAnalisis } from '../models';
import { ReviewService } from '../review/review.service';

export type AnalysisTabId = 'observaciones' | 'corregidos' | 'nuevos' | 'todos';

const SONDEO_MS = 1500;
const ESPERA_TRAS_CAMBIO_MS = 4500; // lo que tarda Collabora en guardar y el servidor en ver el cambio

/**
 * Análisis de la ficha: lo que hay que resolver, en orden y con la guía de la IA. El análisis completo
 * (con IA) corre en el servidor en segundo plano y se sigue su avance; «comprobar de nuevo» vuelve a mirar
 * la ficha sin IA y conserva las guías. Las correcciones son las de la revisión (ReviewService) y los datos
 * nuevos, los del llenado (FillService).
 */
@Injectable()
export class AnalysisService {
  private readonly http = inject(HttpClient);
  private readonly bridge = inject(EditorBridge);
  private readonly attachments = inject(AttachmentsService);
  private readonly fill = inject(FillService);
  private readonly review = inject(ReviewService);

  readonly result = signal<AnalisisFicha | null>(null);
  /** Análisis completo en curso, con su avance. */
  readonly running = signal(false);
  readonly progress = signal<{ paso: string; hechos: number; total: number } | null>(null);
  /** Qué análisis corre: el general (observaciones y guías) o el profundo (además alcance y veredicto). */
  readonly mode = signal<'rapido' | 'profundo'>('rapido');
  /** Observación de alcance cuya corrección se está escribiendo. */
  readonly applying = signal<string | null>(null);
  /** Comprobación sin IA en curso. */
  readonly checking = signal(false);
  readonly error = signal<string | null>(null);

  /** Ventana de resultados: abierta, pestaña y aviso de «quedan pendientes» al terminar. */
  readonly open = signal(false);
  readonly tab = signal<AnalysisTabId>('observaciones');
  readonly confirming = signal(false);
  /** Observación a la que llevar la lista (id). */
  readonly focus = signal<string | null>(null);

  readonly all = computed(() => this.result()?.observaciones ?? []);
  /** Lo que falta resolver, en orden (sin lo que el usuario apartó ni lo que no aplica al proyecto). */
  readonly pending = computed(() => this.all().filter((o) => !o.descartada && !o.marcada && !o.fueraDeAlcance));
  /** Lo que el usuario apartó: lo marcó como solucionado o decidió dejar la ficha como está. No se comprueba. */
  readonly handled = computed(() => this.all().filter((o) => (o.marcada || o.descartada) && !o.fueraDeAlcance));
  /** Lo que se corrigió en la ficha: estuvo en algún análisis y ya no está (comprobado). */
  readonly fixed = computed(() => this.result()?.resueltas ?? []);
  /** Lo apartado, en palabras: «3 observaciones que marcaste como solucionadas y 1 en que decidiste dejar la ficha como está». */
  readonly handledText = computed(() => {
    const h = this.handled();
    const dejadas = h.filter((o) => o.descartada).length;
    const marcadas = h.length - dejadas;
    const obs = (n: number) => (n === 1 ? '1 observación' : `${n} observaciones`);
    const partes = [
      marcadas ? `${obs(marcadas)} que marcaste como ${marcadas === 1 ? 'solucionada' : 'solucionadas'}` : '',
      dejadas ? `${marcadas ? dejadas : obs(dejadas)} en que decidiste dejar ${this.attachments.w().la} como está` : '',
    ].filter(Boolean);
    return partes.join(' y ');
  });
  /** Observación cuyo estado se está guardando. */
  readonly marking = signal<string | null>(null);
  /** Lo que no aplica al proyecto según el análisis profundo (no cuenta como pendiente). */
  readonly outOfScope = computed(() => this.all().filter((o) => !!o.fueraDeAlcance));
  readonly deep = computed(() => this.result()?.profundo ?? null);
  readonly byId = computed(() => new Map(this.all().map((o) => [o.id, o])));
  /** Datos nuevos de los archivos que todavía no se llenan. */
  readonly news = computed(() => this.fill.count('nuevos'));

  private cargado: string | null = null;
  /** Cambios de estado hechos en pantalla (para no pisarlos con una respuesta anterior del servidor). */
  private cambios = 0;
  private recarga: ReturnType<typeof setTimeout> | undefined;

  constructor() {
    // Con la ventana abierta, lo que el usuario corrige (aplica un ajuste, llena datos) cambia la lista:
    // se vuelve a comprobar sola cuando el cambio ya está guardado.
    let revision = this.review.current();
    let llenados = this.fill.applied().size;
    effect(() => {
      const r = this.review.current();
      const n = this.fill.applied().size;
      const cambio = r !== revision || n !== llenados;
      revision = r;
      llenados = n;
      if (!cambio || !untracked(() => this.open()) || untracked(() => this.running())) return;
      clearTimeout(this.recarga);
      this.recarga = setTimeout(() => void this.refresh(false), ESPERA_TRAS_CAMBIO_MS);
    });
    // Una búsqueda en los archivos trae datos nuevos sin tocar la ficha: la propuesta ya se recargó
    // (ReviewService.search), falta comprobar las observaciones («tus archivos traen N datos para esto»).
    let busquedas = this.review.searches();
    effect(() => {
      const n = this.review.searches();
      if (n === busquedas) return;
      busquedas = n;
      if (!untracked(() => this.open()) || untracked(() => this.running())) return;
      clearTimeout(this.recarga);
      void this.refresh(false, false);
    });
  }

  /** Al abrir otro Excel, el análisis anterior ya no vale. */
  reset() {
    clearTimeout(this.recarga);
    this.cargado = null;
    this.result.set(null);
    this.error.set(null);
    this.running.set(false);
    this.progress.set(null);
    this.open.set(false);
    this.confirming.set(false);
    this.tab.set('observaciones');
  }

  private url(id: string, sufijo = '') {
    return `/api/files/${encodeURIComponent(id)}/llenado/analisis${sufijo}`;
  }

  /** Primera vez que se mira la pestaña: trae el último análisis (o sigue el que esté en curso). */
  async ensureLoaded() {
    const id = this.attachments.excelId;
    if (!id || this.cargado === id || this.running() || this.checking()) return;
    this.cargado = id;
    await this.refresh(false);
  }

  /**
   * Vuelve a mirar la ficha (sin IA): qué observaciones siguen, cuáles se resolvieron. `propuesta`: recargar
   * también los datos de los archivos (no hace falta si quien llama acaba de hacerlo).
   */
  async refresh(guardar = true, propuesta = true) {
    const id = this.attachments.excelId;
    if (!id || this.running() || this.checking()) return;
    this.checking.set(true);
    this.error.set(null);
    try {
      // Lo que se acaba de teclear todavía no está en el archivo: primero se guarda.
      if (guardar && this.bridge.ready()) await saveAndWait(this.bridge, 15_000);
      const [r] = await Promise.all([firstValueFrom(this.http.get<AnalisisFicha>(this.url(id))), propuesta ? this.fill.load() : null]);
      if (this.attachments.excelId !== id) return;
      if (r.estado === 'analizando') {
        this.checking.set(false);
        if (r.modo) this.mode.set(r.modo);
        return void this.follow(id, false);
      }
      this.set(r);
    } catch (e: any) {
      this.error.set(e?.error?.error ?? `No se pudo comprobar ${this.attachments.w().la}. Intenta de nuevo.`);
    } finally {
      this.checking.set(false);
    }
  }

  /**
   * Análisis completo: revisa todo y pide a la IA la guía de cada observación; el profundo, además, el alcance
   * del proyecto y el veredicto. Al terminar abre los resultados.
   */
  async run(modo: 'rapido' | 'profundo' = 'rapido', rehacer = false) {
    const id = this.attachments.excelId;
    if (!id || this.running()) return;
    this.mode.set(modo);
    this.running.set(true);
    this.progress.set({ paso: `Guardando ${this.attachments.w().la}`, hechos: 0, total: 0 });
    this.error.set(null);
    try {
      if (this.bridge.ready()) await saveAndWait(this.bridge, 15_000);
      const r = await firstValueFrom(this.http.post<AnalisisFicha>(this.url(id), { rehacer, modo }));
      this.progress.set(r.progreso ?? null);
    } catch (e: any) {
      this.running.set(false);
      this.progress.set(null);
      this.error.set(e?.error?.error ?? 'No se pudo iniciar el análisis. Intenta de nuevo.');
      return;
    }
    await this.follow(id, true);
  }

  /** Sigue el avance del análisis en curso hasta que termine. */
  private async follow(id: string, abrir: boolean) {
    this.running.set(true);
    try {
      for (;;) {
        await new Promise((r) => setTimeout(r, SONDEO_MS));
        if (this.attachments.excelId !== id) return;
        const r = await firstValueFrom(this.http.get<AnalisisFicha>(this.url(id)));
        if (r.estado === 'analizando') {
          this.progress.set(r.progreso ?? null);
          if (r.modo) this.mode.set(r.modo);
          continue;
        }
        await Promise.all([this.fill.load(), this.attachments.refresh()]);
        if (this.attachments.excelId !== id) return;
        this.set(r);
        if (r.error) this.error.set(r.error);
        else if (abrir) this.show();
        return;
      }
    } catch (e: any) {
      this.error.set(e?.error?.error ?? 'Se perdió la conexión con el análisis. Pulsa «Analizar» para ver cómo quedó.');
    } finally {
      this.running.set(false);
      this.progress.set(null);
    }
  }

  private set(r: AnalisisFicha) {
    this.result.set(r);
    // El ajuste que el análisis ya calculó para cada control se ve en el punto, como si se hubiera pedido.
    for (const o of r.observaciones) if (o.ajuste && !this.review.fix(o, 'ajustar')) this.review.setAdjust(o, o.ajuste);
  }

  /** Abre los resultados en la pestaña que tenga algo. */
  show(tab?: AnalysisTabId) {
    // Sin pendientes pero con observaciones apartadas, «Observaciones» dice cómo quedó la ficha según lo marcado.
    this.tab.set(tab ?? (this.pending().length || this.handled().length || !this.news() ? 'observaciones' : 'nuevos'));
    this.confirming.set(false);
    this.open.set(true);
  }

  /** «Terminar»: si queda algo por resolver, primero se pregunta (con la lista). */
  finish() {
    if (this.pending().length) this.confirming.set(true);
    else this.close();
  }

  close() {
    this.confirming.set(false);
    this.open.set(false);
  }

  /**
   * Escribe en la ficha la corrección de una observación de alcance (quitar o poner la marca), la guarda y
   * vuelve a comprobar: lo que dependía de esa marca se resuelve solo. Ctrl+Z lo deshace.
   */
  async applyScope(o: PuntoAnalisis) {
    const a = o.accion;
    if (!a || this.applying() || !this.bridge.ready()) return;
    this.applying.set(o.id);
    this.error.set(null);
    try {
      await writeCells(this.bridge, [{ hoja: a.hoja, celda: a.celda, valor: a.valor, texto: true }]);
      await saveAndWait(this.bridge, 20_000);
      await this.refresh(false);
    } catch (e: any) {
      this.error.set(e?.message ?? `No se pudo escribir en ${this.attachments.w().la}.`);
    } finally {
      this.applying.set(null);
    }
  }

  /**
   * Estado de una observación: el usuario la marca como solucionada (sale de las pendientes y pasa a
   * «Corregidos») o, con `quitar`, la devuelve a pendiente. La herramienta no lo comprueba.
   */
  async mark(o: PuntoAnalisis, quitar = false) {
    const id = this.attachments.excelId;
    if (!id || this.marking()) return;
    this.marking.set(o.id);
    this.error.set(null);
    try {
      await firstValueFrom(this.http.post(this.url(id, '/marcar'), { id: o.id, firma: o.firma, quitar }));
      this.apart(o.id, { marcada: !quitar });
      // Con veredicto del análisis profundo: se vuelve a leer para saber si sigue al día con lo marcado.
      if (this.deep()?.veredicto) void this.settle(id);
    } catch (e: any) {
      this.error.set(e?.error?.error ?? 'No se pudo guardar el estado de la observación.');
    } finally {
      this.marking.set(null);
    }
  }

  /**
   * Pinta de inmediato el cambio de estado de una observación. El veredicto de la IA queda como «de antes de
   * tus cambios» hasta que el servidor diga si sigue al día (settle).
   */
  private apart(id: string, cambio: Partial<Pick<PuntoAnalisis, 'marcada' | 'descartada'>>) {
    this.cambios++;
    this.result.update((r) =>
      r
        ? {
            ...r,
            observaciones: r.observaciones.map((x) => (x.id === id ? { ...x, ...cambio } : x)),
            profundo: r.profundo?.veredicto ? { ...r.profundo, vigente: false } : r.profundo,
          }
        : r,
    );
  }

  /** Trae el estado del servidor sin avisos en pantalla (después de un cambio que ya se pintó). */
  private async settle(id: string) {
    const n = this.cambios;
    try {
      const r = await firstValueFrom(this.http.get<AnalisisFicha>(this.url(id)));
      // Si mientras tanto hubo otro cambio de estado, esta respuesta es de antes: vale la del último.
      if (n === this.cambios && this.attachments.excelId === id && r.estado !== 'analizando' && !this.running() && !this.marking()) this.set(r);
    } catch {
      // Lo pintado vale; la próxima comprobación lo pone al día.
    }
  }

  /** Devuelve a pendientes una observación apartada (marcada como solucionada o «la ficha está bien»). */
  async reopen(o: PuntoAnalisis) {
    if (o.descartada) await this.dismiss(o, true);
    if (o.marcada) await this.mark(o, true);
  }

  /** El usuario decide dejar la ficha como está en un dato que sus archivos dicen distinto (o lo deshace). */
  async dismiss(o: PuntoAnalisis, quitar = false) {
    const id = this.attachments.excelId;
    if (!id) return;
    try {
      await firstValueFrom(this.http.post(this.url(id, '/descartar'), { id: o.id, firma: o.firma, quitar }));
      this.apart(o.id, { descartada: !quitar });
      if (this.deep()?.veredicto) void this.settle(id);
    } catch (e: any) {
      this.error.set(e?.error?.error ?? 'No se pudo guardar tu decisión.');
    }
  }
}
