import { Injectable, computed, signal } from '@angular/core';
import { assistantApi } from './assistant-api';
import { sectionChain } from './field-info';
import { Campo, Documento, Guia, Seccion } from './models';

type Estado = 'sin-plantilla' | 'cargando' | 'lista' | 'error';

/**
 * Guía de llenado del tipo de ficha abierto: campos de su hoja principal, numerales, documentos de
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

  /** "col,fila" (índices desde 0) → campo que contiene esa celda. */
  readonly cells = computed(() => {
    const map = new Map<string, Campo>();
    for (const c of this.data()?.campos ?? []) {
      for (let f = c.fila - 1; f < c.filaFin; f++) {
        for (let k = c.col - 1; k < c.colFin; k++) {
          if (!map.has(`${k},${f}`)) map.set(`${k},${f}`, c);
        }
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
      const r = await fetch(assistantApi.guide(plantilla));
      if (plantilla !== this.plantilla) return; // se cambió de ficha mientras cargaba
      this.data.set(r.ok ? await r.json() : null);
      this.estado.set(r.ok ? 'lista' : 'error');
    } catch {
      if (plantilla === this.plantilla) this.estado.set('error');
    }
  }

  field(id: string | null): Campo | null {
    return id ? (this.data()?.campos.find((c) => c.id === id) ?? null) : null;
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
      const r = await fetch(assistantApi.section(plantilla, id));
      const j = r.ok ? await r.json() : { markdown: '' };
      texto = j.markdown || '_Sin texto en el instructivo._';
    } catch {
      this.requested.delete(id); // reintentar la próxima vez
      texto = '_No se pudo cargar el instructivo._';
    }
    if (plantilla === this.plantilla) this.texts.update((t) => ({ ...t, [id]: texto }));
  }
}
