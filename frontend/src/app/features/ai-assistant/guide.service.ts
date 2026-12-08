import { Injectable, computed, signal } from '@angular/core';
import { checkAccess } from '../../core/access';
import { assistantApi } from './assistant-api';
import { sectionChain } from './field-info';
import { Campo, Documento, Guia, Seccion } from './models';

type Estado = 'sin-plantilla' | 'cargando' | 'lista' | 'error';
/** Rectángulo de celdas (1 = fila 1 / columna A). */
type Marca = Pick<Campo, 'fila' | 'col' | 'filaFin' | 'colFin'>;

const colNum = (letras: string) => [...letras].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);

/**
 * Guía de llenado del tipo de ficha abierto: campos de todas sus hojas (con las tablas de los anexos), numerales, documentos de
 * apoyo y texto del instructivo por numeral. Una instancia por editor; `use(id)` cambia de ficha.
 */
@Injectable()
export class GuideService {
  private readonly data = signal<Guia | null>(null);
  private readonly estado = signal<Estado>('sin-plantilla');
  private readonly texts = signal<Record<string, string>>({}); // instructivo por numeral (Markdown)
  private requested = new Set<string>();
  private plantilla: string | null = null;

  readonly guide = this.data.asReadonly();
  readonly status = this.estado.asReadonly();

  /** Campos fijos y, por cada tabla de los anexos, un campo por celda de sus filas visibles. */
  readonly fields = computed(() => {
    const g = this.data();
    if (!g) return [];
    const out = [...g.campos];
    for (const t of g.tablas ?? []) {
      const ocultas = new Set(t.ocultas);
      for (let r = t.filaIni; r <= t.filaFin; r++) {
        if (ocultas.has(r)) continue;
        const n = r - t.filaIni + 1;
        for (const k of t.columnas) {
          const celda = `${k.col}${r}`;
          out.push({
            id: `${t.codigo}!${celda}`,
            hoja: t.hoja,
            celda,
            rango: k.colFin !== k.col ? `${celda}:${k.colFin}${r}` : celda,
            fila: r,
            col: colNum(k.col),
            filaFin: r,
            colFin: colNum(k.colFin),
            seccion: t.seccion,
            etiqueta: `${t.titulo} · fila ${n}`,
            columna: k.nombre,
            ejemplo: '',
            validacion: k.validacion,
            tabla: t.id,
            filaTabla: n,
            nota: t.nota,
          });
        }
      }
    }
    return out;
  });

  private readonly byId = computed(() => new Map(this.fields().map((c) => [c.id, c])));

  /** "hoja|col,fila" (índices desde 0) → campo que contiene esa celda. */
  readonly cells = computed(() => {
    const map = new Map<string, Campo>();
    for (const c of this.fields()) {
      for (let f = c.fila - 1; f < c.filaFin; f++) {
        for (let k = c.col - 1; k < c.colFin; k++) {
          const key = `${c.hoja}|${k},${f}`;
          if (!map.has(key)) map.set(key, c);
        }
      }
    }
    return map;
  });

  /**
   * Hoja → rectángulos a marcar: uno por campo fijo y, en las tablas, uno por columna y tramo de filas
   * visibles (marcar celda por celda serían miles de marcas).
   */
  readonly marks = computed(() => {
    const map = new Map<string, Marca[]>();
    const add = (hoja: string, m: Marca) => {
      if (!map.has(hoja)) map.set(hoja, []);
      map.get(hoja)!.push(m);
    };
    const g = this.data();
    for (const c of g?.campos ?? []) add(c.hoja, c);
    for (const t of g?.tablas ?? []) {
      const ocultas = new Set(t.ocultas);
      for (let r = t.filaIni; r <= t.filaFin; r++) {
        if (ocultas.has(r)) continue;
        let fin = r;
        while (fin < t.filaFin && !ocultas.has(fin + 1)) fin++;
        for (const k of t.columnas) add(t.hoja, { fila: r, filaFin: fin, col: colNum(k.col), colFin: colNum(k.colFin) });
        r = fin;
      }
    }
    return map;
  });

  readonly aiLabel = computed(() => {
    const ia = this.data()?.ia;
    if (!ia) return 'IA no configurada';
    const nombres: Record<string, string> = {
      openai: 'OpenAI',
      anthropic: 'Claude (API)',
      'claude-cli': 'Claude (tu cuenta, vía Claude Code)',
    };
    return `${nombres[ia.proveedor] ?? ia.proveedor} · ${ia.modelo ?? ''}`;
  });

  /** Id del tipo de ficha cargado (para las llamadas al backend). */
  get templateId() {
    return this.plantilla;
  }

  /** Carga la guía de un tipo de ficha (o ninguna, con null). */
  async use(plantilla: string | null) {
    if (plantilla === this.plantilla) return;
    this.plantilla = plantilla;
    this.data.set(null);
    this.texts.set({});
    this.requested = new Set();
    if (!plantilla) {
      this.estado.set('sin-plantilla');
      return;
    }
    this.estado.set('cargando');
    try {
      const r = checkAccess(await fetch(assistantApi.guide(plantilla)));
      if (plantilla !== this.plantilla) return; // se cambió de ficha mientras cargaba
      this.data.set(r.ok ? await r.json() : null);
      this.estado.set(r.ok ? 'lista' : 'error');
    } catch {
      if (plantilla === this.plantilla) this.estado.set('error');
    }
  }

  field(id: string | null): Campo | null {
    return id ? (this.byId().get(id) ?? null) : null;
  }

  /** Campo que contiene la celda "H100" de una hoja (o null). */
  fieldAt(hoja: string, celda: string): Campo | null {
    const m = /^([A-Z]+)(\d+)$/.exec(celda);
    if (!m) return null;
    return this.cells().get(`${hoja}|${colNum(m[1]) - 1},${Number(m[2]) - 1}`) ?? null;
  }

  section(id: string): Seccion | null {
    return this.data()?.secciones.find((s) => s.id === id) ?? null;
  }

  /** Texto del instructivo; `undefined` mientras no se haya pedido con `loadSection`. */
  sectionText(id: string): string | undefined {
    return this.texts()[id];
  }

  /** Documentos del numeral (y sus padres) primero; los generales (instructivo, ejemplos) al final. */
  documentsFor(c: Campo): Documento[] {
    const docs = this.data()?.documentos ?? [];
    const cadena = sectionChain(c.seccion);
    const propios = docs.filter((d) => d.secciones.some((s) => cadena.includes(s)));
    const generales = docs.filter((d) => d.secciones.includes('*') && d.url);
    return [...propios, ...generales];
  }

  async loadSection(id: string) {
    const plantilla = this.plantilla;
    if (!plantilla || this.requested.has(id)) return;
    this.requested.add(id);
    let texto: string;
    try {
      const r = checkAccess(await fetch(assistantApi.section(plantilla, id)));
      const j = r.ok ? await r.json() : { markdown: '' };
      texto = j.markdown || '_Sin texto en el instructivo._';
    } catch {
      this.requested.delete(id); // reintentar la próxima vez
      texto = '_No se pudo cargar el instructivo._';
    }
    if (plantilla === this.plantilla) this.texts.update((t) => ({ ...t, [id]: texto }));
  }
}
