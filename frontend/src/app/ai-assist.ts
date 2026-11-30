import { Component, ElementRef, OnDestroy, computed, effect, inject, input, signal, viewChild } from '@angular/core';
import { markdown } from './markdown';

/**
 * Asistente de llenado de la Ficha Técnica Estándar (FTE) EBR del MINEDU.
 *
 * Marca en la hoja FICHA todos los campos que se llenan (los trae /api/guia/ficha-ebr, generado
 * desde el formato oficial y el instructivo). Las marcas no son una capa encima del editor: se
 * registran en la sección nativa "cell range marker" de Collabora, que las pinta en el mismo cuadro
 * que las celdas (siguen al scroll y al zoom sin retraso y sin cálculos propios). Al hacer clic en
 * un campo se abre la ventana "Asistencia con IA" con dos pestañas:
 *   - Guía: valores permitidos, texto literal del instructivo para ese numeral y documentos de apoyo.
 *   - Chat: preguntas a la IA con el contexto del campo (POST /api/chat, respuesta en streaming).
 * No llena la ficha: solo ayuda a llenarla a mano.
 *
 * El editor de Collabora se sirve desde el mismo origen que la app, así que se puede usar su API
 * interna (secciones del canvas y geometría de la hoja). Son APIs internas de Collabora 26.04:
 * si cambian en otra versión, las marcas simplemente no aparecen (no rompe el editor).
 */

interface Validacion {
  tipo: 'lista' | 'numero';
  valores?: string[];
  detalle?: string;
  ayuda?: string;
}

interface Campo {
  id: string;
  celda: string;
  rango: string;
  fila: number; // 1 = fila 1 de Excel
  col: number; // 1 = columna A
  filaFin: number;
  colFin: number;
  seccion: string;
  etiqueta: string;
  columna: string;
  ejemplo: string;
  validacion: Validacion | null;
  predefinido?: boolean;
}

interface Seccion {
  id: string;
  titulo: string;
  padre: string | null;
}

interface Documento {
  id: string;
  titulo: string;
  emisor: string;
  norma: string;
  url: string | null;
  uso: string;
  secciones: string[];
}

interface Guia {
  hoja: string;
  secciones: Seccion[];
  campos: Campo[];
  documentos: Documento[];
  ia: { proveedor: string; modelo: string | null } | null;
}

interface Mensaje {
  rol: 'usuario' | 'asistente';
  texto: string;
  campo?: string; // celda sobre la que se preguntó
  fuentes?: { titulo: string; norma: string }[];
  error?: boolean;
}

interface Caja {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** Rango de celdas como lo usa Collabora (índices desde 0, ambos extremos incluidos). */
interface Rango {
  min: { x: number; y: number };
  max: { x: number; y: number };
}

interface Geo {
  x: number;
  y: number;
  w?: number; // sin w/h la ventana usa su tamaño natural
  h?: number;
}

type Borde = 'n' | 's' | 'e' | 'w' | 'ne' | 'nw' | 'se' | 'sw';
type Pestana = 'guia' | 'chat';

const PANEL_W = 400;
const MIN_W = 300;
const MIN_H = 200;
// Claves de nuestras marcas en la sección de Collabora (no chocan con las suyas).
const MARCA = {
  fondo: 'nuevo-enfoque:campos:fondo',
  borde: 'nuevo-enfoque:campos:borde',
  encimaFondo: 'nuevo-enfoque:encima:fondo',
  encimaBorde: 'nuevo-enfoque:encima:borde',
} as const;
const SECCION_RESALTE = 'nuevo-enfoque campo activo';
const SUGERENCIAS = ['¿Qué debo poner en este campo?', '¿De dónde saco este dato?', 'Dame un ejemplo de cómo llenarlo'];

@Component({
  selector: 'app-ai-assist',
  host: { class: 'ai-layer' },
  template: `
    @if (abierto() && campo(); as f) {
      @if (arrastre()) {
        <div class="ai-shield"></div>
      }
      <aside
        #panel
        class="ai-panel"
        [class.dragging]="arrastre()"
        [style.left.px]="geo()?.x"
        [style.top.px]="geo()?.y"
        [style.width.px]="geo()?.w"
        [style.height.px]="geo()?.h ?? altoInicial()"
        aria-label="Asistencia con IA"
      >
        <header class="ai-head" (pointerdown)="empezar($event, panel, 'mover')" title="Arrastra para mover">
          <span class="ai-logo"><svg viewBox="0 0 24 24" aria-hidden="true"><path [attr.d]="estrella" /></svg></span>
          <h2>Asistencia con IA</h2>
          <button class="ai-x" (pointerdown)="$event.stopPropagation()" (click)="cerrar()" title="Cerrar">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
          </button>
        </header>

        <section class="ai-campo">
          <div class="ai-campo-top">
            <span class="ai-chip mono">{{ f.rango }}</span>
            <span class="ai-chip">Numeral {{ f.seccion }}</span>
            <span class="ai-state" [attr.data-estado]="estado(f)">{{ estado(f) }}</span>
          </div>
          <strong class="ai-campo-nombre">{{ nombre(f) }}</strong>
          @if (seccion(); as s) {
            <span class="ai-campo-sec">{{ s.titulo }}</span>
          }
        </section>

        <nav class="ai-tabs" role="tablist">
          <button role="tab" [class.on]="pestana() === 'guia'" (click)="pestana.set('guia')">Guía de llenado</button>
          <button role="tab" [class.on]="pestana() === 'chat'" (click)="irAlChat()">
            Chat con IA
            @if (pensando()) {
              <span class="ai-dot"></span>
            }
          </button>
        </nav>

        @if (pestana() === 'guia') {
          <div class="ai-body">
            @if (f.predefinido) {
              <div class="ai-card">
                <div class="ai-card-title">Valor predefinido</div>
                <div class="ai-md"><p><strong>{{ f.ejemplo }}</strong> — viene fijado en el formato oficial; no se cambia.</p></div>
              </div>
            }
            @if (f.validacion?.tipo === 'lista') {
              <div class="ai-card">
                <div class="ai-card-title">Valores permitidos <span class="ai-sub">lista desplegable de la celda</span></div>
                <div class="ai-md" [innerHTML]="tablaValores()"></div>
              </div>
            }
            @if (f.validacion?.tipo === 'numero') {
              <div class="ai-card">
                <div class="ai-card-title">Tipo de dato</div>
                <div class="ai-md"><p>{{ f.validacion!.detalle }}</p></div>
              </div>
            }
            @if (f.validacion?.ayuda) {
              <p class="ai-note">{{ f.validacion!.ayuda }}</p>
            }

            <div class="ai-card">
              <div class="ai-card-title">Qué dice el instructivo <span class="ai-sub">numeral {{ f.seccion }}, texto literal</span></div>
              @if (instructivo(); as html) {
                <div class="ai-md ai-instr" [innerHTML]="html"></div>
              } @else {
                <p class="ai-cargando">Cargando…</p>
              }
            </div>

            @if (documentos().length) {
              <div class="ai-card">
                <div class="ai-card-title">Documentos de apoyo</div>
                <ul class="ai-docs">
                  @for (d of documentos(); track d.id) {
                    <li>
                      @if (d.url) {
                        <a [href]="d.url" target="_blank" rel="noopener noreferrer">{{ d.titulo }}</a>
                      } @else {
                        <span class="ai-doc-t">{{ d.titulo }}</span>
                      }
                      <span class="ai-doc-n">{{ d.norma }}</span>
                      <span class="ai-doc-u">{{ d.uso }}</span>
                    </li>
                  }
                </ul>
              </div>
            }

            <button class="ai-act primary" (click)="preguntar('¿Cómo debo llenar este campo? Indica qué valor va, de dónde saco el dato y en qué norma se basa.')">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path [attr.d]="estrella" /></svg>
              Preguntar a la IA sobre este campo
            </button>
          </div>
        } @else {
          <div class="ai-chat">
            <div class="ai-msgs" #msgs>
              @if (!mensajes().length) {
                <div class="ai-vacio">
                  <p>Pregunta lo que necesites para llenar la ficha. La IA ve el campo seleccionado, el instructivo y los documentos normativos cargados.</p>
                  @for (s of sugerencias; track s) {
                    <button class="ai-sug" (click)="preguntar(s)">{{ s }}</button>
                  }
                </div>
              }
              @for (m of mensajes(); track $index) {
                <div class="ai-msg" [class.yo]="m.rol === 'usuario'" [class.err]="m.error">
                  @if (m.rol === 'usuario') {
                    @if (m.campo) {
                      <span class="ai-msg-campo">{{ m.campo }}</span>
                    }
                    <p>{{ m.texto }}</p>
                  } @else {
                    @if (m.texto) {
                      <div class="ai-md" [innerHTML]="md(m.texto)"></div>
                    } @else {
                      <p class="ai-cargando">Pensando…</p>
                    }
                    @if (m.fuentes?.length && !pensando()) {
                      <details class="ai-fuentes">
                        <summary>Fuentes consultadas ({{ m.fuentes!.length }})</summary>
                        <ul>
                          @for (x of m.fuentes; track x.titulo) {
                            <li>{{ x.titulo }} <span>{{ x.norma }}</span></li>
                          }
                        </ul>
                      </details>
                    }
                  }
                </div>
              }
            </div>
            <form class="ai-input" (submit)="$event.preventDefault(); enviar(caja)">
              <textarea
                #caja
                rows="2"
                placeholder="Escribe tu pregunta sobre {{ f.rango }}…"
                (keydown.enter)="teclaEnter($event, caja)"
              ></textarea>
              @if (pensando()) {
                <button type="button" class="ai-send stop" (click)="detener()" title="Detener">
                  <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="7" width="10" height="10" rx="1" /></svg>
                </button>
              } @else {
                <button type="submit" class="ai-send" title="Enviar (Enter)">
                  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12l16-8-6 16-2-6z" /></svg>
                </button>
              }
            </form>
            <p class="ai-pie">
              {{ iaNombre() }}
              @if (mensajes().length && !pensando()) {
                · <button class="ai-link" (click)="mensajes.set([])">Nueva conversación</button>
              }
            </p>
          </div>
        }

        @for (d of bordes; track d) {
          <span class="ai-rz" [attr.data-d]="d" (pointerdown)="empezar($event, panel, d)"></span>
        }
      </aside>
    }
  `,
})
export class AiAssist implements OnDestroy {
  readonly frame = input.required<HTMLIFrameElement>();

  protected readonly estrella = 'M12 2l2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2z';
  protected readonly bordes: Borde[] = ['n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw'];
  protected readonly sugerencias = SUGERENCIAS;

  private guia = signal<Guia | null>(null);
  protected abierto = signal(false);
  protected elegido = signal<string | null>(null);
  protected pestana = signal<Pestana>('guia');
  protected geo = signal<Geo | null>(null);
  protected arrastre = signal(false);
  protected mensajes = signal<Mensaje[]>([]);
  protected pensando = signal(false);
  private textos = signal<Record<string, string>>({}); // instructivo por numeral (Markdown)

  protected campo = computed(() => this.guia()?.campos.find((c) => c.id === this.elegido()) ?? null);
  protected seccion = computed(() => {
    const f = this.campo();
    return f ? (this.guia()?.secciones.find((s) => s.id === f.seccion) ?? null) : null;
  });
  protected instructivo = computed(() => {
    const f = this.campo();
    const t = f ? this.textos()[f.seccion] : undefined;
    return t === undefined ? null : markdown(t.replace(/^##[^\n]*\n/, '') || '_El instructivo no tiene texto propio para este numeral._');
  });
  protected tablaValores = computed(() => {
    const v = this.campo()?.validacion?.valores ?? [];
    return markdown(['| Valor |', '|:--|', ...v.map((x) => `| ${x.replace(/\|/g, '\\|')} |`)].join('\n'));
  });
  protected documentos = computed(() => {
    const f = this.campo();
    const g = this.guia();
    if (!f || !g) return [];
    const cadena: string[] = [];
    for (let x: string | null = f.seccion; x; x = x.includes('.') ? x.slice(0, x.lastIndexOf('.')) : null) cadena.push(x);
    // Primero los propios del numeral; los generales (instructivo, ejemplos) al final.
    const propios = g.documentos.filter((d) => d.secciones.some((s) => cadena.includes(s)));
    const generales = g.documentos.filter((d) => d.secciones.includes('*') && d.url);
    return [...propios, ...generales];
  });
  protected iaNombre = computed(() => {
    const ia = this.guia()?.ia;
    if (!ia) return 'IA no configurada';
    return ia.proveedor === 'claude-cli' ? `Claude (tu cuenta, vía Claude Code · ${ia.modelo})` : `${ia.proveedor} · ${ia.modelo ?? ''}`;
  });

  private host = inject<ElementRef<HTMLElement>>(ElementRef);
  private lista = viewChild<ElementRef<HTMLElement>>('msgs');
  private doc: Document | null = null;
  private corte: AbortController | null = null;
  private porCelda = new Map<string, Campo>(); // "col,fila" (desde 0) -> campo que la contiene
  private encima: Campo | null = null; // campo bajo el mouse
  private pintado = ''; // estado de las marcas ya registradas en Collabora
  private vigilante = 0;

  private onMove = (e: MouseEvent) => {
    const c = this.campoEnPunto(e);
    if (c === this.encima) return;
    this.encima = c;
    this.pintar();
  };
  private onLeave = () => {
    if (!this.encima) return;
    this.encima = null;
    this.pintar();
  };
  private onDown = (e: MouseEvent) => {
    if (e.button !== 0) return;
    const c = this.campoEnPunto(e);
    if (c) this.abrir(c);
  };
  private onLoad = () => this.attach();
  private onResize = () => {
    const g = this.geo();
    if (g) this.geo.set(this.encajar(g));
  };

  constructor() {
    window.addEventListener('resize', this.onResize);
    fetch('/api/guia/ficha-ebr')
      .then((r) => (r.ok ? r.json() : null))
      .then((g: Guia | null) => {
        this.guia.set(g);
        this.indexar(g);
        this.pintar();
      })
      .catch(() => this.guia.set(null));
    effect((onCleanup) => {
      const f = this.frame();
      f.addEventListener('load', this.onLoad);
      this.attach();
      onCleanup(() => f.removeEventListener('load', this.onLoad));
    });
    // Traer el texto del instructivo del numeral al elegir un campo.
    effect(() => {
      const f = this.campo();
      if (f && this.textos()[f.seccion] === undefined) this.cargarSeccion(f.seccion);
    });
    // Bajar al último mensaje mientras llega la respuesta.
    effect(() => {
      this.mensajes();
      const el = this.lista()?.nativeElement;
      if (el) queueMicrotask(() => (el.scrollTop = el.scrollHeight));
    });
    // Marcar como activo el campo elegido mientras la ventana está abierta.
    effect(() => {
      this.abierto();
      this.elegido();
      this.pintar();
    });
    // Collabora pinta las marcas por su cuenta (scroll, zoom, cambio de hoja). Solo hay que volver a
    // registrarlas si el editor se recargó o la hoja FICHA cambió de posición.
    this.vigilante = window.setInterval(() => this.pintar(), 1000);
  }

  ngOnDestroy() {
    window.removeEventListener('resize', this.onResize);
    clearInterval(this.vigilante);
    this.corte?.abort();
    this.limpiarMarcas();
    this.detach();
  }

  protected nombre(f: Campo) {
    const partes = [...new Set([f.etiqueta, f.columna])].filter((x) => x && !/^marcar con/i.test(x));
    const n = partes.join(' — ') || f.columna || `Campo ${f.celda}`;
    return n.length > 140 ? n.slice(0, 137) + '…' : n;
  }

  protected estado(f: Campo) {
    if (f.predefinido) return 'Predefinido';
    if (f.validacion?.tipo === 'lista') return 'Lista';
    if (f.validacion?.tipo === 'numero') return 'Número';
    return 'Editable';
  }

  protected md(t: string) {
    return markdown(t);
  }

  protected altoInicial() {
    const base = this.host.nativeElement.getBoundingClientRect();
    const y = this.geo()?.y ?? 0;
    return Math.max(MIN_H, Math.min(620, base.height - y - 10));
  }

  protected cerrar() {
    this.abierto.set(false);
  }

  protected irAlChat() {
    this.pestana.set('chat');
  }

  private abrir(c: Campo) {
    this.elegido.set(c.id);
    if (this.abierto()) return;
    // La primera vez se abre a la derecha, a la altura del campo; luego queda donde la dejen.
    if (!this.geo()) {
      const base = this.host.nativeElement.getBoundingClientRect();
      const y = this.yPantalla(c) ?? 60;
      this.geo.set(this.encajar({ x: base.width - PANEL_W - 16, y: Math.max(10, Math.min(y - 40, base.height - 600)), w: PANEL_W }));
    }
    this.abierto.set(true);
  }

  private async cargarSeccion(id: string) {
    this.textos.update((t) => ({ ...t, [id]: t[id] ?? '' }));
    try {
      const r = await fetch(`/api/guia/ficha-ebr/seccion/${encodeURIComponent(id)}`);
      const j = r.ok ? await r.json() : { markdown: '' };
      this.textos.update((t) => ({ ...t, [id]: j.markdown || '_Sin texto en el instructivo._' }));
    } catch {
      this.textos.update((t) => ({ ...t, [id]: '_No se pudo cargar el instructivo._' }));
    }
  }

  // ---------- chat ----------

  protected teclaEnter(e: Event, caja: HTMLTextAreaElement) {
    const k = e as KeyboardEvent;
    if (k.shiftKey) return;
    k.preventDefault();
    this.enviar(caja);
  }

  protected enviar(caja: HTMLTextAreaElement) {
    const t = caja.value.trim();
    if (!t || this.pensando()) return;
    caja.value = '';
    this.preguntar(t);
  }

  protected detener() {
    this.corte?.abort();
  }

  protected async preguntar(texto: string) {
    if (this.pensando()) return;
    const f = this.campo();
    this.pestana.set('chat');
    const previos = this.mensajes().filter((m) => !m.error);
    const nuevo: Mensaje = { rol: 'usuario', texto, campo: f?.rango };
    this.mensajes.set([...this.mensajes(), nuevo, { rol: 'asistente', texto: '' }]);
    this.pensando.set(true);
    const corte = new AbortController();
    this.corte = corte;
    const ultimo = (cambio: Partial<Mensaje>) =>
      this.mensajes.update((l) => [...l.slice(0, -1), { ...l[l.length - 1]!, ...cambio }]);

    try {
      // Cada pregunta lleva la celda sobre la que se hizo, para que la IA sepa de qué campo se hablaba.
      const historial = [...previos, nuevo].map((m) => ({
        rol: m.rol,
        texto: m.rol === 'usuario' && m.campo ? `[Campo ${m.campo}] ${m.texto}` : m.texto,
      }));
      const r = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ campo: f?.id, seccion: f?.seccion, mensajes: historial }),
        signal: corte.signal,
      });
      if (!r.ok || !r.body) {
        const j = await r.json().catch(() => ({}));
        throw new Error(j.error || `Error ${r.status}`);
      }
      const lector = r.body.pipeThrough(new TextDecoderStream()).getReader();
      let buf = '';
      let acumulado = '';
      while (true) {
        const { value, done } = await lector.read();
        if (done) break;
        buf += value;
        let i;
        while ((i = buf.indexOf('\n\n')) >= 0) {
          const bloque = buf.slice(0, i);
          buf = buf.slice(i + 2);
          const linea = bloque.split('\n').find((l) => l.startsWith('data: '));
          if (!linea) continue;
          const ev = JSON.parse(linea.slice(6));
          if (ev.tipo === 'texto') {
            acumulado += ev.texto;
            ultimo({ texto: acumulado });
          } else if (ev.tipo === 'fuentes') {
            const vistos = new Set<string>();
            ultimo({ fuentes: ev.fuentes.filter((x: { titulo: string }) => !vistos.has(x.titulo) && vistos.add(x.titulo)) });
          } else if (ev.tipo === 'error') {
            throw new Error(ev.error);
          }
        }
      }
    } catch (e: any) {
      if (corte.signal.aborted) {
        ultimo({ texto: (this.mensajes().at(-1)?.texto || '') + '\n\n_(respuesta detenida)_' });
      } else {
        ultimo({ texto: `**No se pudo responder.** ${e?.message ?? e}`, error: true });
      }
    } finally {
      this.pensando.set(false);
      this.corte = null;
    }
  }

  // ---------- marcas dentro de Collabora ----------

  private collabora(): any | null {
    try {
      const app = (this.frame().contentWindow as any)?.app;
      return app?.map?._docLayer?.sheetGeometry && app.sectionContainer ? app : null;
    } catch {
      return null; // iframe de otro origen
    }
  }

  private indexar(g: Guia | null) {
    this.porCelda.clear();
    for (const c of g?.campos ?? []) {
      for (let f = c.fila - 1; f < c.filaFin; f++) {
        for (let k = c.col - 1; k < c.colFin; k++) {
          if (!this.porCelda.has(`${k},${f}`)) this.porCelda.set(`${k},${f}`, c);
        }
      }
    }
  }

  private static rango(c: Campo): Rango {
    return { min: { x: c.col - 1, y: c.fila - 1 }, max: { x: c.colFin - 1, y: c.filaFin - 1 } };
  }

  /**
   * Registra los campos en la sección "cell range marker" de Collabora (la misma que usa para marcar
   * rangos). Collabora los dibuja en coordenadas de celda, en el mismo paso que el resto de la hoja.
   * Con fillOpacity dibuja solo el relleno y sin él solo el borde: por eso cada estado usa dos claves.
   */
  private pintar() {
    const g = this.guia();
    const app = this.collabora();
    const sec = app?.sectionContainer.getSectionWithName('cell range marker');
    if (!g || !sec?.setMarkers) {
      this.pintado = '';
      return;
    }
    const parte = (app.map._docLayer._partNames ?? []).indexOf(g.hoja);
    if (parte < 0) return;
    const activo = this.abierto() ? this.campo() : null;
    const encima = this.encima && this.encima !== activo ? this.encima : null;
    const estado = `${parte}|${activo?.id}|${encima?.id}`;
    // Si Collabora recreó la sección (recarga del documento), las marcas ya no están.
    if (estado === this.pintado && sec.sectionProperties.markers.has(MARCA.borde)) return;
    this.pintado = estado;

    const todos = g.campos.map(AiAssist.rango);
    sec.setMarkers(MARCA.fondo, todos, parte, { color: 'rgb(124, 58, 237)', fillOpacity: 0.07 });
    sec.setMarkers(MARCA.borde, todos, parte, { color: 'rgba(124, 58, 237, 0.5)' });
    if (encima) {
      sec.setMarkers(MARCA.encimaFondo, [AiAssist.rango(encima)], parte, { color: 'rgb(124, 58, 237)', fillOpacity: 0.08 });
      sec.setMarkers(MARCA.encimaBorde, [AiAssist.rango(encima)], parte, { color: 'rgb(124, 58, 237)' });
    } else {
      sec.clearMarkers(MARCA.encimaFondo);
      sec.clearMarkers(MARCA.encimaBorde);
    }
    // El campo activo lo dibuja nuestra propia sección (degradado, brillo y etiqueta "IA").
    this.seccionResalte(app);
    app.sectionContainer.requestReDraw();
  }

  /**
   * Sección propia dentro del canvas de Collabora, hecha con la misma clase base que sus secciones
   * nativas. Collabora la dibuja en cada cuadro junto con la hoja, justo encima de su cursor de celda.
   */
  private seccionResalte(app: any) {
    const sc = app.sectionContainer;
    if (sc.getSectionWithName(SECCION_RESALTE)) return;
    const modelo = sc.getSectionWithName('cell range marker');
    const Base: any = modelo && Object.getPrototypeOf(modelo.constructor);
    if (!Base) return;
    const yo = this;
    class Resalte extends Base {
      constructor() {
        super(SECCION_RESALTE);
        const t = this as any;
        t.processingOrder = modelo.processingOrder;
        t.drawingOrder = 94; // cursor de celda propio: 93; marcador de autorrelleno: 95
        t.zIndex = modelo.zIndex;
        t.documentObject = true;
        t.interactable = false;
        t.position = [0, 0];
        t.isAlwaysVisible = true;
      }
      onDraw() {
        yo.dibujarActivo((this as any).context);
      }
    }
    sc.addSection(new Resalte());
  }

  private dibujarActivo(ctx: CanvasRenderingContext2D) {
    const g = this.guia();
    const c = this.abierto() ? this.campo() : null;
    const app = this.collabora();
    if (!g || !c || !app) return;
    const dl = app.map._docLayer;
    if (dl._partNames?.[dl._selectedPart] !== g.hoja) return;
    const L = app.activeDocument?.activeLayout;
    const geo = dl.sheetGeometry;
    if (!L || !geo) return;
    const a = geo.getCellSimpleRectangle(c.col - 1, c.fila - 1);
    const b = geo.getCellSimpleRectangle(c.colFin - 1, c.filaFin - 1);
    const x1 = L.documentToViewX({ pX: a.pX1 });
    const y1 = L.documentToViewY({ pY: a.pY1 });
    const x2 = L.documentToViewX({ pX: b.pX2 });
    const y2 = L.documentToViewY({ pY: b.pY2 });
    const k = app.roundedDpiScale || app.dpiScale || 1;
    const [ax, ay] = L._documentAnchorPosition ?? [0, 0];

    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    // Solo sobre la zona de celdas, nunca sobre los encabezados de fila y columna.
    ctx.beginPath();
    ctx.rect(ax, ay, ctx.canvas.width - ax, ctx.canvas.height - ay);
    ctx.clip();

    const grad = ctx.createLinearGradient(x1, y1, x2, y2);
    grad.addColorStop(0, '#8b5cf6');
    grad.addColorStop(0.5, '#d946ef');
    grad.addColorStop(1, '#3b82f6');

    // Relleno suave con el mismo degradado.
    ctx.globalAlpha = 0.12;
    ctx.fillStyle = grad;
    ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
    ctx.globalAlpha = 1;

    // Borde de 2 px con brillo.
    const e = 2.5 * k;
    ctx.lineJoin = 'round';
    ctx.lineWidth = e;
    ctx.strokeStyle = grad;
    ctx.shadowColor = 'rgba(192, 38, 211, 0.75)';
    ctx.shadowBlur = 18 * k;
    ctx.strokeRect(x1 - e / 2, y1 - e / 2, x2 - x1 + e, y2 - y1 + e);
    ctx.shadowBlur = 0;
    ctx.strokeRect(x1 - e / 2, y1 - e / 2, x2 - x1 + e, y2 - y1 + e);

    // Etiqueta "✦ IA" en la esquina superior derecha (dentro si no cabe arriba).
    const texto = '✦ IA';
    ctx.font = `700 ${Math.round(11 * k)}px system-ui, -apple-system, 'Segoe UI', sans-serif`;
    const bw = ctx.measureText(texto).width + 18 * k;
    const bh = 18 * k;
    const bx = Math.max(x1, x2 - bw + e / 2);
    let by = y1 - e / 2 - bh;
    if (by < ay) by = y1 + 2 * k;
    const bg = ctx.createLinearGradient(bx, by, bx + bw, by);
    bg.addColorStop(0, '#8b5cf6');
    bg.addColorStop(1, '#d946ef');
    ctx.fillStyle = bg;
    ctx.shadowColor = 'rgba(124, 58, 237, 0.45)';
    ctx.shadowBlur = 6 * k;
    ctx.beginPath();
    ctx.roundRect(bx, by, bw, bh, [5 * k, 5 * k, by < y1 ? 0 : 5 * k, by < y1 ? 0 : 5 * k]);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#fff';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'center';
    ctx.fillText(texto, bx + bw / 2, by + bh / 2 + 0.5 * k);
    ctx.restore();
  }

  private limpiarMarcas() {
    const sec = this.collabora()?.sectionContainer.getSectionWithName('cell range marker');
    for (const k of Object.values(MARCA)) sec?.clearMarkers?.(k);
    try {
      const sc = this.collabora()?.sectionContainer;
      if (sc?.getSectionWithName(SECCION_RESALTE)) sc.removeSection(SECCION_RESALTE);
    } catch {
      /* el editor ya se cerró */
    }
    this.pintado = '';
  }

  /** Campo bajo el mouse: la posición se pasa a celda con los índices de filas y columnas de la hoja. */
  private campoEnPunto(e: MouseEvent): Campo | null {
    const app = this.collabora();
    const g = this.guia();
    if (!app || !g || (e.target as HTMLElement)?.id !== 'document-canvas') return null;
    const dl = app.map._docLayer;
    if (dl._partNames?.[dl._selectedPart] !== g.hoja) return null;
    const L = app.activeDocument?.activeLayout;
    if (!L?._viewedRectangle || L.isRTL?.()) return null;
    const cv = (e.target as HTMLCanvasElement).getBoundingClientRect();
    const s = app.dpiScale || 1;
    const [ax, ay] = L._documentAnchorPosition ?? [0, 0];
    const cx = (e.clientX - cv.x) * s;
    const cy = (e.clientY - cv.y) * s;
    if (cx < ax || cy < ay) return null; // encabezados de fila o columna
    const geo = dl.sheetGeometry;
    const col = geo._columns.getIndexFromPos(cx + L._viewedRectangle.pX1 - ax, 'corepixels');
    const fila = geo._rows.getIndexFromPos(cy + L._viewedRectangle.pY1 - ay, 'corepixels');
    return this.porCelda.get(`${col},${fila}`) ?? null;
  }

  /** Altura en pantalla (relativa al editor) de un campo, para abrir la ventana a su lado. */
  private yPantalla(c: Campo): number | null {
    try {
      const app = this.collabora();
      const w = this.frame().contentWindow as any;
      const cv = w.document.getElementById('document-canvas').getBoundingClientRect();
      const r = app.map._docLayer.sheetGeometry.getCellRect(c.col - 1, c.fila - 1);
      return cv.y + app.activeDocument.activeLayout.documentToViewY({ pY: r.min.y }) / (app.dpiScale || 1);
    } catch {
      return null;
    }
  }

  private attach() {
    this.detach();
    try {
      const d = this.frame().contentDocument;
      if (!d) return;
      d.addEventListener('mousemove', this.onMove, true);
      d.addEventListener('mouseleave', this.onLeave, true);
      d.addEventListener('mousedown', this.onDown, true);
      this.doc = d;
    } catch {
      /* iframe de otro origen: sin asistente */
    }
  }

  private detach() {
    this.doc?.removeEventListener('mousemove', this.onMove, true);
    this.doc?.removeEventListener('mouseleave', this.onLeave, true);
    this.doc?.removeEventListener('mousedown', this.onDown, true);
    this.doc = null;
  }

  // ---------- mover y cambiar el tamaño de la ventana ----------

  // Mientras dura, una capa transparente cubre el editor para que el iframe no se quede con el mouse.
  protected empezar(e: PointerEvent, panel: HTMLElement, modo: 'mover' | Borde) {
    if (e.button !== 0) return;
    e.preventDefault();
    e.stopPropagation();
    const base = this.host.nativeElement.getBoundingClientRect();
    const r = panel.getBoundingClientRect();
    const ini: Caja = { x: r.left - base.left, y: r.top - base.top, w: r.width, h: r.height };
    const x0 = e.clientX;
    const y0 = e.clientY;
    this.arrastre.set(true);

    const mover = (ev: PointerEvent) => {
      const dx = ev.clientX - x0;
      const dy = ev.clientY - y0;
      if (modo === 'mover') {
        this.geo.set(this.encajar({ ...this.geo(), x: ini.x + dx, y: ini.y + dy, h: this.geo()?.h ?? ini.h }, ini));
        return;
      }
      let { x, y, w, h } = ini;
      if (modo.includes('e')) w = Math.min(Math.max(MIN_W, ini.w + dx), base.width - ini.x);
      if (modo.includes('s')) h = Math.min(Math.max(MIN_H, ini.h + dy), base.height - ini.y);
      if (modo.includes('w')) {
        w = Math.min(Math.max(MIN_W, ini.w - dx), ini.x + ini.w);
        x = ini.x + ini.w - w;
      }
      if (modo.includes('n')) {
        h = Math.min(Math.max(MIN_H, ini.h - dy), ini.y + ini.h);
        y = ini.y + ini.h - h;
      }
      this.geo.set({ x, y, w, h });
    };
    const soltar = () => {
      window.removeEventListener('pointermove', mover);
      window.removeEventListener('pointerup', soltar);
      window.removeEventListener('pointercancel', soltar);
      this.arrastre.set(false);
    };
    window.addEventListener('pointermove', mover);
    window.addEventListener('pointerup', soltar);
    window.addEventListener('pointercancel', soltar);
  }

  // Mantener la ventana dentro del área del editor, achicándola si la ventana del navegador es más chica.
  private encajar(g: Geo, medida?: Caja): Geo {
    const base = this.host.nativeElement.getBoundingClientRect();
    const w = Math.min(g.w ?? medida?.w ?? PANEL_W, base.width);
    const h = g.h !== undefined ? Math.min(g.h, base.height) : undefined;
    const alto = h ?? medida?.h ?? 200;
    return {
      ...g,
      w,
      h,
      x: Math.min(Math.max(0, g.x), base.width - w),
      y: Math.min(Math.max(0, g.y), Math.max(0, base.height - alto)),
    };
  }
}
