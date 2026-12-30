import { HttpClient } from '@angular/common/http';
import { Injectable, computed, effect, inject, signal, untracked } from '@angular/core';
import { goToCell, saveAndWait, writeCells } from '../collabora/cell-writer';
import { SpotCell } from '../collabora/spotlight-layer';
import { CollaboraMessage, EditorBridge } from '../collabora/editor-bridge';
import { AttachmentsService } from '../files/attachments.service';
import { GuideService } from '../guide.service';
import { CampoPropuesto, CeldaGeo, Propuesta } from '../models';
import { FillRun } from './fill-run';

/** Grupo de la pantalla de revisión: un numeral (o una tabla de un anexo) con sus campos. */
export interface FillGroup {
  seccion: string;
  titulo: string;
  /** Hoja del grupo si no es la principal (para mostrarla en la revisión). */
  hoja: string | null;
  campos: CampoPropuesto[];
}

export type FillFilter = 'todos' | 'nuevos' | 'conflictos' | 'reemplazos' | 'analisis';

/** Una celda escrita, como queda en el registro del llenado. */
interface LogItem {
  id: string;
  hoja: string;
  celda: string;
  seccion: string;
  nombre: string;
  valor: string | number;
  /** Lo que se tecleó en la celda (números con el separador del idioma, ' delante de los códigos). */
  texto?: string;
  /** ms desde el inicio del llenado en que se envió la celda. */
  t?: number;
}

interface LogEvent {
  t: number;
  nivel: 'info' | 'aviso' | 'error';
  texto: string;
}

/** Resultado de un llenado: lo que el servidor comprobó en el archivo guardado. */
export interface FillResult {
  estado: 'verificando' | 'listo' | 'error';
  escritos: number;
  total: number;
  segundos: number;
  cancelado: boolean;
  resumen?: { escritos: number; ok: number; distintos: number; vacias: number; sinVerificar: number };
  observaciones: string[];
  problemas: {
    id: string;
    hoja: string;
    celda: string;
    nombre: string;
    valor: string | number;
    texto?: string;
    actual: string | number | null;
    estado: 'distinto' | 'vacia';
  }[];
  archivo?: string;
}

type ServerResult = Pick<FillResult, 'resumen' | 'observaciones' | 'problemas' | 'archivo'>;

/** Mensajes de Collabora que no aportan al registro (llegan a cada rato). */
const RUIDO = new Set([
  'Doc_ModifiedStatus',
  'Get_Views_Resp',
  'View_Added',
  'View_Removed',
  'App_LoadingStatus',
]);

const RECARGA_TRAS_GUARDAR_MS = 4000; // lo que tarda Collabora en guardar y el servidor en ver el cambio

/**
 * Llenado de la ficha con los datos que la IA extrajo de los adjuntos: carga la propuesta del
 * servidor, guarda qué campos y qué opción eligió el usuario, y los escribe en Collabora.
 * La IA nunca escribe sola: todo pasa por la revisión del usuario, salvo en un Formato 7A recién creado desde archivos
 * (AttachmentsService.autoFill), donde lo que no tiene dudas se escribe una vez al terminar de leerlos.
 */
@Injectable()
export class FillService {
  private readonly http = inject(HttpClient);
  private readonly attachments = inject(AttachmentsService);
  private readonly guide = inject(GuideService);
  private readonly bridge = inject(EditorBridge);

  readonly proposal = signal<Propuesta | null>(null);
  readonly loading = signal(false);
  readonly error = signal('');
  readonly open = signal(false);
  readonly filter = signal<FillFilter>('todos');
  /** Campo → opción elegida (índice) o null si no se llena. */
  readonly choice = signal<Record<string, number | null>>({});
  readonly progress = signal<{ hechos: number; total: number } | null>(null);
  /** Llenado en curso, para la animación sobre la hoja (null si no hay nada que dibujar). */
  readonly run = signal<FillRun | null>(null);
  /** Resultado del último llenado (se verifica en el servidor después de guardar). */
  readonly lastResult = signal<FillResult | null>(null);
  private stopRequested = false;
  /** Campos escritos en esta sesión (se ocultan aunque el servidor aún no vea el guardado). */
  readonly applied = signal<ReadonlySet<string>>(new Set());

  readonly pending = computed(() => {
    const campos = this.proposal()?.campos ?? [];
    const hecho = this.applied();
    // Un dato de control (cronograma) se muestra mientras quede alguna celda que lo siga.
    return campos.filter(
      (c) =>
        !hecho.has(c.id) && (!c.virtual || campos.some((d) => d.sigue === c.id && !hecho.has(d.id))),
    );
  });
  readonly byId = computed(() => new Map(this.pending().map((c) => [c.id, c])));
  readonly conflicts = computed(() => this.pending().filter((c) => c.conflicto).length);
  readonly selectedCount = computed(
    () => this.pending().filter((c) => !c.virtual && this.isOn(c.id)).length,
  );
  readonly groups = computed<FillGroup[]>(() => {
    const f = this.filter();
    const p = this.proposal();
    const visibles = this.pending().filter(
      (c) =>
        f === 'todos' ||
        (f === 'nuevos' && c.estado === 'nuevo') ||
        (f === 'conflictos' && c.conflicto) ||
        (f === 'reemplazos' && c.estado === 'distinto'),
    );
    const grupos = new Map<string, FillGroup>();
    for (const c of visibles) {
      if (!grupos.has(c.seccion)) {
        const titulo = p?.titulos?.[c.seccion] ?? this.guide.section(c.seccion)?.titulo ?? '';
        const hoja = p && c.hoja !== p.hoja ? c.hoja : null;
        grupos.set(c.seccion, { seccion: c.seccion, titulo, hoja, campos: [] });
      }
      grupos.get(c.seccion)!.campos.push(c);
    }
    return [...grupos.values()];
  });

  private excel: string | null = null;
  private recarga = 0;

  constructor() {
    // Cada vez que termina el análisis de un archivo, la propuesta cambia.
    effect(() => {
      const clave = this.attachments.analysisKey();
      const id = this.attachments.excelId;
      untracked(() => {
        if (id !== this.excel) this.reset(id);
        if (clave) this.scheduleLoad(300);
        else this.proposal.set(null);
      });
    });
    // El último archivo en terminar puede no traer datos (y entonces la propuesta no cambia): se vuelve a mirar.
    effect(() => {
      if (this.attachments.autoFill() && !this.attachments.busy() && this.attachments.items().length) {
        untracked(() => this.scheduleLoad(300));
      }
    });
  }

  private reset(id: string | null) {
    this.excel = id;
    this.proposal.set(null);
    this.choice.set({});
    this.applied.set(new Set());
    this.open.set(false);
    this.lastResult.set(null);
    this.autoDone.set(null);
  }

  /** Grupos (numerales o tablas) a los que llevar la vista al abrirla: se muestra el primero que exista. */
  readonly focus = signal<{ secciones: string[]; t: number } | null>(null);

  /** Cuántos datos hay en una pestaña de la revisión. */
  count(f: FillFilter) {
    if (f === 'analisis') return this.proposal()?.cuadres?.length ?? 0;
    const p = this.pending();
    if (f === 'nuevos') return p.filter((c) => c.estado === 'nuevo').length;
    if (f === 'conflictos') return p.filter((c) => c.conflicto).length;
    if (f === 'reemplazos') return p.filter((c) => c.estado === 'distinto').length;
    return p.length;
  }

  /**
   * Abre la revisión; sin pestaña, va a los conflictos si los hay. `secciones`: grupos a los que llevar la
   * vista (p. ej. los del punto que se acaba de buscar). Nunca deja al usuario en una pestaña vacía si hay
   * datos en otra: con la propuesta ya al día, pasa a «Todos».
   */
  openReview(tab?: FillFilter, secciones?: string[]) {
    const pedida = tab ?? (this.conflicts() ? 'conflictos' : 'todos');
    this.filter.set(pedida);
    this.focus.set(secciones?.length ? { secciones, t: performance.now() } : null);
    this.open.set(true);
    clearTimeout(this.recarga);
    void this.load().then(() => {
      if (this.open() && this.filter() === pedida && !this.count(pedida) && this.pending().length) this.filter.set('todos');
    });
  }

  scheduleLoad(ms: number) {
    clearTimeout(this.recarga);
    this.recarga = window.setTimeout(() => this.load(), ms);
  }

  /** Vuelve a armar la propuesta con lo que traen los archivos; la promesa se cumple al terminar (nunca falla). */
  load(): Promise<void> {
    const id = this.excel;
    if (!id || this.progress()) return Promise.resolve();
    this.loading.set(true);
    return new Promise((fin) => this.http.get<Propuesta>(`/api/files/${encodeURIComponent(id)}/llenado`).subscribe({
      complete: () => fin(),
      next: (p) => {
        if (id !== this.excel) return;
        this.loading.set(false);
        this.error.set('');
        this.proposal.set(p);
        // Lo que el servidor ya ve escrito sale de la propuesta: ya no hace falta ocultarlo aquí.
        const ids = new Set(p.campos.map((c) => c.id));
        this.applied.update((s) => new Set([...s].filter((x) => ids.has(x))));
        // Por defecto se marcan los campos vacíos sin conflicto y las correcciones (la primera opción viene de
        // una fe de erratas o adenda). En un Formato 7A manda lo que dice su ficha de origen, aunque otro archivo diga otra cosa. Los demás conflictos y reemplazos los decide el usuario.
        const previa = this.choice();
        const nueva: Record<string, number | null> = {};
        for (const c of p.campos) {
          nueva[c.id] =
            c.id in previa && previa[c.id]! < c.opciones.length
              ? previa[c.id]!
              : (c.estado === 'nuevo' && !c.incompleta && (!c.conflicto || c.opciones[0]?.fuentes.some((f) => f.origen))) || c.opciones[0]?.fuentes.some((f) => f.corrige)
                ? 0
                : null;
        }
        this.choice.set(nueva);
        this.autoApply();
      },
      error: (e) => {
        this.loading.set(false);
        this.error.set(e.error?.error || 'No se pudo armar la propuesta de llenado.');
        fin();
      },
    }));
  }

  /** Cuántos datos escribió el llenado automático de este Excel (null = no hubo). */
  readonly autoDone = signal<number | null>(null);

  /** Llenado automático de un formato recién creado: una sola vez, cuando ya se leyeron todos los archivos. */
  private autoApply() {
    if (!this.attachments.autoFill() || this.attachments.busy() || this.progress() || this.open() || !this.bridge.ready()) return;
    if (!this.attachments.items().length) return;
    this.attachments.setAutoFill(false);
    if (!this.selectedCount()) return;
    void this.apply().then(() => this.autoDone.set(this.lastResult()?.escritos ?? 0));
  }

  isOn(id: string) {
    const elegido = this.choice();
    if (elegido[id] == null) return false;
    // Una fecha del cronograma solo se llena si el cronograma está elegido.
    const sigue = this.byId().get(id)?.sigue;
    return !sigue || elegido[sigue] != null;
  }

  /** Opción que se usará para un campo (las fechas del cronograma siguen la opción del cronograma). */
  idx(c: CampoPropuesto) {
    return (c.sigue ? this.choice()[c.sigue] : this.choice()[c.id]) ?? 0;
  }

  /** ¿Falta elegir el dato de control que decide este campo? */
  waiting(c: CampoPropuesto) {
    return !!c.sigue && this.choice()[c.sigue] == null;
  }

  toggle(c: CampoPropuesto) {
    this.choice.update((m) => ({ ...m, [c.id]: m[c.id] != null ? null : 0 }));
  }

  choose(c: CampoPropuesto, opcion: number) {
    this.choice.update((m) => ({ ...m, [c.id]: opcion }));
  }

  /** Marca o desmarca un grupo; en los conflictos marcar elige la opción con más respaldo. */
  setGroup(g: FillGroup, on: boolean) {
    this.choice.update((m) => {
      const n = { ...m };
      for (const c of g.campos) n[c.id] = on ? (m[c.id] ?? 0) : null;
      return n;
    });
  }

  groupState(g: FillGroup): 'todos' | 'algunos' | 'ninguno' {
    const n = g.campos.filter((c) => this.isOn(c.id)).length;
    return n === 0 ? 'ninguno' : n === g.campos.length ? 'todos' : 'algunos';
  }

  /** Campo al que se fue desde el panel: la hoja lo centra y lo hace parpadear (ver FieldMarkers). */
  readonly spot = signal<SpotCell | null>(null);

  /** Lleva la hoja al campo (su hoja y celda) y lo resalta. Sin rango, se usa la celda de `celda`. */
  goTo(c: { hoja: string; celda: string } & Partial<CeldaGeo>) {
    goToCell(this.bridge, c.hoja, c.celda);
    const geo = c.fila && c.col ? { fila: c.fila, col: c.col, filaFin: c.filaFin ?? c.fila, colFin: c.colFin ?? c.col } : celdaGeo(c.celda);
    if (geo) this.spot.set({ hoja: c.hoja, ...geo, t: performance.now() });
  }

  /** Totales que no cuadran con lo que declaran los documentos (y no tienen datos pendientes). */
  readonly mismatches = computed(() => (this.proposal()?.cuadres ?? []).filter((k) => k.estado === 'distinto'));

  /** Archivos analizados antes de que se mapearan los anexos. */
  readonly outdated = computed(() => (this.proposal()?.archivos ?? []).filter((a) => a.desactualizado));

  /** Vuelve a analizar los archivos desactualizados (para sacar también los datos de los anexos). */
  reanalyzeOutdated() {
    const ids = new Set(this.outdated().map((a) => a.id));
    for (const a of this.attachments.items()) if (ids.has(a.id)) this.attachments.reanalyze(a);
  }

  /** Detiene el llenado en curso después de la celda actual (lo ya escrito se queda). */
  stop() {
    this.stopRequested = true;
  }

  /**
   * Escribe en la ficha los campos marcados (o solo los indicados), en el orden de llenado. Mientras
   * escribe, los campos laten y brillan en la hoja; al final el servidor verifica el archivo guardado
   * y deja un registro en storage/logs/llenado (también va a la consola del navegador).
   * `previo`: resultado de la primera vuelta, cuando esta es la segunda (ver continuar); se suman.
   */
  async apply(ids?: string[], previo?: FillResult) {
    const p = this.proposal();
    if (!p || this.progress() || !this.bridge.ready()) return;
    const excel = this.excel;
    // Montos en % de una base que la ficha aún no tiene (GG del costo directo): tras este llenado ya la tendrá.
    const esperan = new Set(previo ? [] : (p.esperan ?? []));
    const solo = ids ? new Set(ids) : null;
    const items = this.pending()
      .filter((c) => !c.virtual && (solo ? solo.has(c.id) : this.isOn(c.id)))
      .map((c) => ({ campo: c, valor: c.opciones[this.idx(c)]!.valor }));
    if (!items.length) return;

    // Animación: los campos que se van a llenar empiezan a latir en su hoja.
    const run = new FillRun(items.map((x) => x.campo));
    this.run.set(run);
    const hojas = [...new Set(items.map((x) => x.campo.hoja))];

    const inicio = Date.now();
    const t0 = performance.now();
    const ms = () => Math.round(performance.now() - t0);
    const log: LogItem[] = items.map((x) => ({
      id: x.campo.id,
      hoja: x.campo.hoja,
      celda: x.campo.celda,
      seccion: x.campo.seccion,
      nombre: x.campo.nombre,
      valor: x.valor,
    }));
    const eventos: LogEvent[] = [];
    const evento = (nivel: LogEvent['nivel'], texto: string) => {
      eventos.push({ t: ms(), nivel, texto });
      const out = nivel === 'error' ? console.error : nivel === 'aviso' ? console.warn : console.info;
      out(`[llenado] ${texto}`);
    };
    const dejar = this.bridge.listen((m: CollaboraMessage) => {
      if (!m.MessageId || RUIDO.has(m.MessageId)) return;
      const v = m.Values;
      const fallo = v?.success === false || /error/i.test(m.MessageId);
      const datos = v ? ' ' + JSON.stringify(v).slice(0, 200) : '';
      evento(fallo ? 'error' : 'info', `Collabora: ${m.MessageId}${datos}`);
    });
    // Los diálogos de Collabora (p. ej. "celda protegida") no llegan por mensaje: se miran tras cada celda.
    let dialogo = this.bridge.openDialogText();
    if (dialogo) evento('info', `Aviso ya abierto en Collabora al empezar: ${dialogo}`);

    console.groupCollapsed(`[llenado] ${items.length} campos en ${hojas.length} hoja(s): ${hojas.join(', ')}`);
    this.stopRequested = false;
    this.lastResult.set(null);
    this.progress.set({ hechos: 0, total: items.length });
    let hechos = 0;
    let guardadoDesde = 0;
    let guardado = false;
    try {
      hechos = await writeCells(
        this.bridge,
        items.map((x) => ({ hoja: x.campo.hoja, celda: x.campo.celda, valor: x.valor, texto: x.campo.texto })),
        {
          stop: () => this.stopRequested || this.excel !== excel,
          onAbort: (motivo) => evento('error', `El llenado se detuvo: ${motivo}`),
          onStart: (i) => {
            log[i]!.t = ms();
            run.start(i);
            if (i > 0 && log[i - 1]!.hoja !== log[i]!.hoja) evento('info', `Pasa a la hoja ${log[i]!.hoja}`);
          },
          onDone: (i, texto) => {
            const it = log[i]!;
            it.texto = texto;
            run.done(i);
            console.debug(`[llenado] ${it.hoja}!${it.celda} ← ${texto}  (${it.seccion} ${it.nombre})`);
            const d = this.bridge.openDialogText();
            if (d && d !== dialogo) evento('error', `Collabora mostró un aviso tras ${it.celda}: ${d}`);
            dialogo = d;
            this.progress.set({ hechos: i + 1, total: items.length });
          },
        },
      );
      if (this.stopRequested) evento('aviso', `Llenado detenido por el usuario tras ${hechos} campos`);
      // Collabora puede autoguardar a mitad del llenado: lo que vale es el guardado pedido al final.
      if (hechos) {
        guardadoDesde = Date.now();
        guardado = await saveAndWait(this.bridge);
        evento(guardado ? 'info' : 'aviso', guardado ? 'Collabora guardó el archivo' : 'Collabora no confirmó el guardado en 30 s');
      }
      this.applied.update((s) => new Set([...s, ...items.slice(0, hechos).map((x) => x.campo.id)]));
    } catch (e) {
      evento('error', `El llenado se interrumpió: ${(e as Error).message}`);
    } finally {
      dejar();
      run.finish();
      this.progress.set(null);
      console.groupEnd();
      // Se deja dibujar hasta que se apaguen los últimos destellos.
      window.setTimeout(() => this.run() === run && this.run.set(null), 2000);
    }

    const fin = Date.now();
    const base: FillResult = {
      estado: 'verificando',
      escritos: hechos,
      total: items.length,
      segundos: Math.round((fin - inicio) / 100) / 10,
      cancelado: hechos < items.length,
      observaciones: eventos.filter((e) => e.nivel !== 'info').map((e) => e.texto),
      problemas: [],
    };
    if (!excel || !hechos) {
      this.lastResult.set(sumar(previo, { ...base, estado: 'listo' }));
      this.scheduleLoad(RECARGA_TRAS_GUARDAR_MS);
      return;
    }
    this.lastResult.set(sumar(previo, base));
    // El servidor espera el guardado de Collabora, relee las celdas y deja el registro en storage/logs.
    const body = {
      hojas,
      inicio,
      fin,
      guardadoDesde,
      guardado,
      cancelado: base.cancelado,
      items: log.slice(0, hechos),
      eventos,
      navegador: navigator.userAgent,
    };
    // Si al verificar falta o difiere alguna celda, puede que Collabora guardara antes de aplicar las últimas
    // (las escribe un poco después de recibirlas): se guarda una vez más y se vuelve a verificar.
    const verificar = (intento: number) =>
      this.http.post<ServerResult>(`/api/files/${encodeURIComponent(excel)}/llenado/registro`, body).subscribe({
        next: async (r) => {
          if (this.excel !== excel) return;
          const res = r.resumen;
          if (intento === 0 && guardado && res && res.vacias + res.distintos > 0 && this.bridge.ready()) {
            console.info(`[llenado] ${res.vacias + res.distintos} celda(s) sin confirmar: se guarda de nuevo y se reverifica`);
            body.guardadoDesde = Date.now();
            body.guardado = await saveAndWait(this.bridge);
            if (this.excel === excel) verificar(1);
            return;
          }
          const obs = [...base.observaciones, ...r.observaciones];
          const listo = sumar(previo, { ...base, ...r, observaciones: obs, estado: 'listo' });
          this.lastResult.set(listo);
          console.info(
            `[llenado] verificado en el archivo guardado: ${res?.ok} ok · ${res?.distintos} distintos · ` +
              `${res?.vacias} vacías · registro: ${r.archivo}`,
          );
          if (r.problemas.length) console.table(r.problemas);
          for (const o of r.observaciones) console.warn(`[llenado] ${o}`);
          if (esperan.size && !base.cancelado) {
            clearTimeout(this.recarga);
            void this.load().then(() => this.excel === excel && this.continuar(esperan, listo));
          } else this.scheduleLoad(0);
        },
        error: (e) => {
          if (this.excel !== excel) return;
          const msg = e.error?.error || 'No se pudo verificar el llenado en el servidor.';
          this.lastResult.set(sumar(previo, { ...base, estado: 'error', observaciones: [...base.observaciones, msg] }));
          this.scheduleLoad(RECARGA_TRAS_GUARDAR_MS);
        },
      });
    verificar(0);
  }

  /**
   * Segunda vuelta: escribe los montos que esperaban una base (p. ej. «GG 10 %» del costo directo) si, con lo
   * recién escrito, la propuesta ya los trae marcados. Solo una vez: la segunda vuelta no espera nada.
   */
  private continuar(esperan: Set<string>, previo: FillResult) {
    if (this.progress() || !this.bridge.ready() || this.stopRequested) return;
    const ids = this.pending()
      .filter((c) => esperan.has(c.id) && !c.virtual && this.isOn(c.id))
      .map((c) => c.id);
    if (!ids.length) return;
    console.info(`[llenado] segunda vuelta: ${ids.length} monto(s) que esperaban su costo base (${ids.join(', ')})`);
    void this.apply(ids, previo);
  }

  /** Usa un valor sugerido para un solo campo (desde la guía). */
  applyOne(c: CampoPropuesto, opcion = 0) {
    this.choose(c, opcion);
    return this.apply([c.id]);
  }
}

/** Resultado de las dos vueltas de un llenado, como uno solo (la segunda solo agrega celdas). */
function sumar(a: FillResult | undefined, b: FillResult): FillResult {
  if (!a) return b;
  const x = a.resumen;
  const y = b.resumen;
  const resumen =
    x && y
      ? {
          escritos: x.escritos + y.escritos,
          ok: x.ok + y.ok,
          distintos: x.distintos + y.distintos,
          vacias: x.vacias + y.vacias,
          sinVerificar: x.sinVerificar + y.sinVerificar,
        }
      : (y ?? x);
  return {
    ...b,
    escritos: a.escritos + b.escritos,
    total: a.total + b.total,
    segundos: Math.round((a.segundos + b.segundos) * 10) / 10,
    cancelado: a.cancelado || b.cancelado,
    resumen,
    observaciones: [...a.observaciones, ...b.observaciones],
    problemas: [...a.problemas, ...b.problemas],
  };
}

/** "K203" o "K203:S205" → posición (filas y columnas desde 1). */
function celdaGeo(ref: string): CeldaGeo | null {
  const [a, b] = ref.split(':').map((x) => /^\$?([A-Z]+)\$?(\d+)$/.exec(x.trim().toUpperCase()));
  if (!a) return null;
  const col = (l: string) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
  return { col: col(a[1]!), fila: +a[2]!, colFin: col((b ?? a)[1]!), filaFin: +(b ?? a)[2]! };
}
