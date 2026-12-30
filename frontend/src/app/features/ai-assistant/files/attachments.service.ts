import { HttpClient, HttpErrorResponse, HttpEventType } from '@angular/common/http';
import { Injectable, OnDestroy, computed, inject, signal } from '@angular/core';
import { avisarPf, mensajePf } from '../../../core/embed';
import { Adjunto, FichaOrigen } from '../models';

interface ListResponse {
  adjuntos: Adjunto[];
  /** Solo en los formatos que salen de otra ficha (7A): cuál es, o null si todavía no se sabe. */
  origen?: FichaOrigen | null;
  maxMb: number;
  maximo: number;
  extensiones: string[];
}

/** Subida en curso (o fallida) que todavía no está en la lista. */
export interface Upload {
  key: number;
  nombre: string;
  progreso: number; // 0–100
  error?: string;
}

/** Resultado de una subida: el adjunto, o el motivo por el que no se subió. */
export type UploadResult = { ok: true; adjunto: Adjunto } | { ok: false; error: string };

const POLL_MS = 2500; // mientras haya archivos convirtiéndose a texto o analizándose
const EN_CURSO = new Set(['en-cola', 'analizando']);

const CLAVE_AUTO = 'ne.llenar.';
function leerAuto(fileId: string) {
  try {
    return localStorage.getItem(CLAVE_AUTO + fileId) === '1';
  } catch {
    return false;
  }
}

/** Clase de un archivo por su extensión (para el ícono, antes de que el servidor responda). */
export function claseDe(nombre: string): Adjunto['clase'] {
  const ext = nombre.split('.').pop()?.toLowerCase() ?? '';
  if (ext === 'pdf') return 'pdf';
  if (['png', 'jpg', 'jpeg', 'gif', 'webp'].includes(ext)) return 'imagen';
  if (['xlsx', 'xlsm', 'xls', 'ods', 'csv'].includes(ext)) return 'hoja';
  if (['docx', 'doc', 'odt', 'rtf', 'pptx', 'ppt', 'odp'].includes(ext)) return 'documento';
  return 'texto';
}

/**
 * Qué le pasó a un archivo: 'lectura' (no se pudo leer su contenido), 'error' (falló el análisis),
 * 'incompleto' (faltaron bloques) o 'sin-analizar' (nunca entró a la cola). null si está bien o en curso.
 * Todos se reintentan con reanalyze() (si no se pudo leer, el servidor vuelve a leerlo y luego lo analiza).
 */
export function analysisProblem(a: Adjunto): 'lectura' | 'error' | 'incompleto' | 'sin-analizar' | null {
  if (a.estado === 'error') return 'lectura';
  if (a.estado !== 'listo') return null;
  if (!a.analisis) return 'sin-analizar';
  if (a.analisis.estado === 'error') return 'error';
  if (a.analisis.estado === 'listo' && a.analisis.incompletos?.length) return 'incompleto';
  return null;
}

/**
 * Archivos que el usuario le pasa a la IA para el Excel abierto (PDF, imágenes, Excel, Word…), suban
 * por la pestaña Archivos o por el chat. Una instancia por editor; `use(idExcel)` cambia de Excel.
 */
@Injectable()
export class AttachmentsService implements OnDestroy {
  private readonly http = inject(HttpClient);

  readonly items = signal<Adjunto[]>([]);
  readonly uploads = signal<Upload[]>([]);
  /** Ficha o perfil del que sale este formato: null = sin identificar; undefined = este formato no sale de otra ficha. */
  readonly origin = signal<FichaOrigen | null | undefined>(undefined);
  /** El archivo de esa ficha. */
  readonly originFile = computed(() => this.find(this.origin()?.id ?? null));
  /** Los demás archivos («Tus archivos»). */
  readonly others = computed(() => {
    const o = this.originFile();
    return o ? this.items().filter((a) => a.id !== o.id) : this.items();
  });
  /** Cómo se llama en los textos lo que se está llenando. */
  readonly target = computed(() => (this.origin() === undefined ? 'la ficha' : 'el formato'));
  /** Las palabras de los textos: en un Formato 7A lo que se llena es «el formato» y «la ficha técnica» es la de origen. */
  readonly w = computed(() => {
    const o = this.origin();
    if (o === undefined) return { la: 'la ficha', La: 'La ficha', de: 'de la ficha', a: 'a la ficha', toda: 'toda la ficha', lista: 'lista', origen: '' };
    return { la: 'el formato', La: 'El formato', de: 'del formato', a: 'al formato', toda: 'todo el formato', lista: 'listo', origen: o?.tipo === 'perfil' ? 'el perfil' : 'la ficha técnica' };
  });
  /** Al terminar de leer los archivos, llenar sin preguntar lo que no tenga dudas (se guarda por si se cierra la página). */
  readonly autoFill = signal(false);
  readonly maxMb = signal(25);
  readonly maxCount = signal(40);
  readonly extensions = signal<string[]>([]);
  readonly loadError = signal('');

  /** Para el atributo `accept` del selector de archivos. */
  readonly accept = computed(() =>
    this.extensions()
      .map((e) => '.' + e)
      .join(','),
  );
  /** Archivos que la IA ya puede leer. */
  readonly readyCount = computed(() => this.items().filter((a) => a.estado === 'listo').length);
  /** Archivos leídos cuyo análisis falló, quedó incompleto o nunca se hizo: hay que volver a analizarlos. */
  readonly failed = computed(() => this.items().filter((a) => analysisProblem(a) !== null));

  /** Vuelve a analizar todos los archivos con problemas. */
  reanalyzeFailed() {
    for (const a of this.failed()) this.reanalyze(a);
  }
  /**
   * Archivos que se pueden volver a analizar ya: leídos (o que fallaron al leerse) y sin análisis en curso.
   * Son los mismos que muestran el botón de volver a analizar uno por uno.
   */
  readonly reanalyzable = computed(() =>
    this.items().filter((a) => a.estado === 'error' || (a.estado === 'listo' && !EN_CURSO.has(a.analisis?.estado ?? ''))),
  );

  /** Vuelve a analizar todos los archivos subidos (el servidor los atiende en cola, de a pocos). */
  reanalyzeAll() {
    for (const a of this.reanalyzable()) this.reanalyze(a);
  }

  /** Archivos cuyo análisis para la ficha sigue en curso. */
  readonly analyzing = computed(
    () =>
      this.items().filter(
        (a) => a.estado === 'procesando' || EN_CURSO.has(a.analisis?.estado ?? ''),
      ).length,
  );
  /** Hay archivos subiendo, leyéndose o analizándose. */
  readonly busy = computed(() => this.analyzing() > 0 || this.uploads().some((u) => !u.error));
  /** Cambia cada vez que termina un análisis (para recargar la propuesta de llenado). */
  readonly analysisKey = computed(() =>
    this.items()
      .filter((a) => a.analisis?.estado === 'listo')
      .map((a) => a.id)
      .join(','),
  );

  /**
   * Origen de ProyectaFácil si ofrece su ventana para elegir archivos (computadora o «Documentos de trabajo»);
   * vacío = se usa el selector del navegador.
   */
  private readonly pfOrigin = signal('');
  readonly hasPfPicker = computed(() => !!this.pfOrigin());

  private readonly onPfMessage = (e: MessageEvent) => {
    const m = mensajePf(e);
    if (m?.tipo === 'selector-archivos') this.pfOrigin.set(e.origin);
    else if (m?.tipo === 'archivos' && Array.isArray(m.archivos)) {
      if (m.llenar) this.setAutoFill(true);
      this.upload(m.archivos.filter((f) => f instanceof File));
    }
  };

  constructor() {
    window.addEventListener('message', this.onPfMessage);
  }

  /** Pide a ProyectaFácil que abra su ventana; lo elegido llega como mensaje «archivos» y se sube como siempre. */
  openPfPicker() {
    avisarPf(
      {
        tipo: 'elegir-archivos',
        extensiones: this.extensions(),
        maxMb: this.maxMb(),
        nombres: this.items().map((a) => a.nombre),
      },
      this.pfOrigin(),
    );
  }

  private fileId: string | null = null;
  private poll = 0;
  private nextKey = 0;

  get excelId() {
    return this.fileId;
  }

  ngOnDestroy() {
    window.removeEventListener('message', this.onPfMessage);
    clearTimeout(this.poll);
  }

  use(fileId: string | null) {
    if (fileId === this.fileId) return;
    this.fileId = fileId;
    this.items.set([]);
    this.uploads.set([]);
    this.origin.set(undefined);
    this.autoFill.set(!!fileId && leerAuto(fileId));
    clearTimeout(this.poll);
    if (fileId) this.refresh();
  }

  setAutoFill(on: boolean) {
    this.autoFill.set(on);
    try {
      if (on) localStorage.setItem(CLAVE_AUTO + this.fileId, '1');
      else localStorage.removeItem(CLAVE_AUTO + this.fileId);
    } catch {
      // Sin almacenamiento: vale mientras la página esté abierta.
    }
  }

  /** La persona dice cuál de sus archivos es la ficha o el perfil del que sale el formato. */
  setOrigin(a: Adjunto): Promise<string> {
    return new Promise((fin) =>
      this.http.post(`${this.url(a)}/origen`, {}).subscribe({
        next: () => void this.refresh().then(() => fin('')),
        error: (e: HttpErrorResponse) => fin(e.error?.error || 'No se pudo cambiar la ficha de origen.'),
      }),
    );
  }

  url(a: { id: string }) {
    return `${this.base()}/${encodeURIComponent(a.id)}`;
  }

  find(id: string | null) {
    return id ? (this.items().find((a) => a.id === id) ?? null) : null;
  }

  /** Vuelve a pedir la lista; la promesa se cumple al terminar (nunca falla). */
  refresh(): Promise<void> {
    const id = this.fileId;
    if (!id) return Promise.resolve();
    return new Promise((fin) =>
      this.http.get<ListResponse>(this.base()).subscribe({
        next: (r) => {
          if (id === this.fileId) {
            this.items.set(r.adjuntos);
            this.origin.set(r.origen);
            this.maxMb.set(r.maxMb);
            this.maxCount.set(r.maximo);
            this.extensions.set(r.extensiones);
            this.loadError.set('');
            this.schedulePoll();
          }
          fin();
        },
        error: () => {
          this.loadError.set('No se pudo cargar la lista de archivos.');
          this.schedulePoll(true);
          fin();
        },
      }),
    );
  }

  /** Sube varios archivos (sin esperar). */
  upload(files: Iterable<File>, origen: Adjunto['origen'] = 'archivos') {
    for (const file of files) void this.uploadOne(file, origen);
  }

  remove(a: Adjunto) {
    this.items.update((l) => l.filter((x) => x.id !== a.id));
    if (this.origin()?.id === a.id) this.origin.set(null);
    this.http.delete(this.url(a)).subscribe({ next: () => this.origin() !== undefined && this.refresh(), error: () => this.refresh() });
  }

  /** Vuelve a extraer los datos del archivo para la ficha. */
  reanalyze(a: Adjunto) {
    this.patch(a.id, a.estado === 'error' ? { estado: 'procesando', error: null } : { analisis: { estado: 'en-cola' } });
    this.http.post(`${this.url(a)}/analizar`, {}).subscribe({
      next: () => this.schedulePoll(),
      error: () => this.refresh(),
    });
  }

  dismissUpload(key: number) {
    this.uploads.update((l) => l.filter((u) => u.key !== key));
  }

  /** Sube un archivo; la promesa nunca falla: devuelve el adjunto o el motivo del error. */
  uploadOne(file: File, origen: Adjunto['origen'] = 'archivos'): Promise<UploadResult> {
    const id = this.fileId;
    if (!id) return Promise.resolve({ ok: false, error: 'No hay un Excel abierto' });
    const key = this.nextKey++;
    const patch = (cambio: Partial<Upload>) =>
      this.uploads.update((l) => l.map((u) => (u.key === key ? { ...u, ...cambio } : u)));
    this.uploads.update((l) => [...l, { key, nombre: file.name, progreso: 0 }]);
    const fallo = (error: string): UploadResult => {
      patch({ error });
      return { ok: false, error };
    };

    const ext = file.name.split('.').pop()?.toLowerCase() ?? '';
    if (this.extensions().length && !this.extensions().includes(ext)) {
      return Promise.resolve(fallo(`Formato no admitido (.${ext})`));
    }
    if (file.size > this.maxMb() * 1024 * 1024) {
      return Promise.resolve(fallo(`Supera ${this.maxMb()} MB`));
    }

    const fd = new FormData();
    fd.append('file', file, file.name);
    return new Promise((resolve) => {
      this.http
        .post<Adjunto>(`${this.base()}?origen=${origen}`, fd, {
          reportProgress: true,
          observe: 'events',
        })
        .subscribe({
          next: (ev) => {
            if (ev.type === HttpEventType.UploadProgress && ev.total) {
              patch({ progreso: Math.round((100 * ev.loaded) / ev.total) });
            } else if (ev.type === HttpEventType.Response && ev.body) {
              this.dismissUpload(key);
              if (id === this.fileId) {
                this.items.update((l) => [...l, ev.body!]);
                // El análisis se encola después de responder: volver a preguntar aunque aún no figure.
                this.schedulePoll(false, true);
              }
              resolve({ ok: true, adjunto: ev.body });
            }
          },
          error: (err: HttpErrorResponse) => resolve(fallo(err.error?.error || 'No se pudo subir')),
        });
    });
  }

  private patch(id: string, cambio: Partial<Adjunto>) {
    this.items.update((l) => l.map((a) => (a.id === id ? { ...a, ...cambio } : a)));
  }

  // Conversión a texto y análisis corren en el servidor: preguntar hasta que terminen.
  private schedulePoll(retry = false, always = false) {
    clearTimeout(this.poll);
    if (retry || always || this.analyzing()) {
      this.poll = window.setTimeout(() => this.refresh(), retry ? POLL_MS * 4 : POLL_MS);
    }
  }

  private base() {
    return `/api/files/${encodeURIComponent(this.fileId ?? '')}/adjuntos`;
  }
}
