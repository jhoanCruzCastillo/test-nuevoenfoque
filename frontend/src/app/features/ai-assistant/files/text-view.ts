import { HttpClient } from '@angular/common/http';
import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  afterRenderEffect,
  computed,
  effect,
  inject,
  input,
  signal,
} from '@angular/core';
import { Lexer } from 'marked';
import { markdown } from '../../../core/markdown';
import { ubicarCita } from './source-match';

/** Un bloque del documento (párrafo, título, lista, tabla…) y si contiene la cita. */
interface Bloque {
  html?: string; // Markdown ya convertido
  antes?: string; // texto plano: lo que va antes, dentro y después de la cita
  marca?: string;
  despues?: string;
  hit: boolean;
}

/**
 * Muestra un .txt o .md. Con `cita`, resalta el párrafo donde aparece (y el texto exacto en los .txt)
 * y lo lleva a la vista.
 */
@Component({
  selector: 'app-text-view',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    @if (error()) {
      <p class="msg">{{ error() }}</p>
    } @else if (texto() === null) {
      <p class="msg">Cargando…</p>
    } @else {
      @if (cita() && !ubicada()) {
        <p class="aviso">No se encontró el texto exacto en el archivo: «{{ cita() }}»</p>
      }
      <article class="doc" [class.md]="md()">
        @for (b of bloques(); track $index) {
          @if (b.html !== undefined) {
            <div class="blk ai-md" [class.hit]="b.hit" [innerHTML]="b.html"></div>
          } @else {
            <p class="blk txt" [class.hit]="b.hit">{{ b.antes }}<mark>{{ b.marca }}</mark>{{ b.despues }}</p>
          }
        }
      </article>
    }
  `,
  styles: `
    :host {
      display: block;
      height: 100%;
      overflow: auto;
      background: var(--surface);
    }
    .doc {
      max-width: 820px;
      margin: 0 auto;
      padding: 20px 24px 40px;
      font-size: 13.5px;
      line-height: 1.6;
      color: var(--text);
    }
    .blk {
      margin: 0 0 10px;
      padding: 2px 8px;
      border-left: 3px solid transparent;
      border-radius: 4px;
    }
    .txt {
      white-space: pre-wrap;
      word-break: break-word;
      font-family: ui-monospace, 'Cascadia Mono', Consolas, monospace;
      font-size: 12.5px;
    }
    .blk.hit {
      border-left-color: #f2b705;
      background: #fff6cc;
    }
    mark {
      background: #ffe066;
      color: inherit;
      text-decoration: underline 2px #e0a100;
      text-underline-offset: 3px;
      border-radius: 2px;
    }
    .blk:not(.hit) mark {
      background: none;
      text-decoration: none;
    }
    .msg,
    .aviso {
      margin: 16px;
      font-size: 13px;
      color: var(--muted);
    }
    .aviso {
      margin: 12px 16px 0;
      padding: 8px 10px;
      border-radius: 8px;
      background: #fff4e5;
      color: #8a4b00;
    }
  `,
})
export class TextView {
  readonly url = input.required<string>();
  /** Se interpreta como Markdown (.md) o texto plano (.txt). */
  readonly md = input(false);
  readonly cita = input<string | null>(null);

  private readonly http = inject(HttpClient);
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  protected readonly texto = signal<string | null>(null);
  protected readonly error = signal('');

  private readonly rango = computed(() => {
    const t = this.texto();
    const c = this.cita();
    return t && c ? ubicarCita(t, c) : null;
  });
  protected readonly ubicada = computed(() => !!this.rango());

  protected readonly bloques = computed<Bloque[]>(() => {
    const t = this.texto();
    if (t === null) return [];
    const r = this.rango();
    const toca = (ini: number, fin: number) => !!r && r.inicio < fin && r.fin > ini;
    const out: Bloque[] = [];
    let pos = 0;
    if (this.md()) {
      for (const tok of Lexer.lex(t, { gfm: true })) {
        const ini = pos;
        pos += tok.raw.length;
        if (tok.type === 'space') continue;
        out.push({ html: markdown(tok.raw), hit: toca(ini, pos) });
      }
    } else {
      const plano = (s: string, hit = false): Bloque => ({ antes: s, marca: '', despues: '', hit });
      for (const parte of t.split(/(\r?\n[ \t\r]*\n)/)) {
        const ini = pos;
        pos += parte.length;
        if (!parte.trim()) continue;
        if (!r || !toca(ini, pos)) {
          out.push(plano(parte));
          continue;
        }
        // Párrafo largo (listas sin líneas en blanco): resaltar solo las líneas del dato.
        const a = Math.max(0, r.inicio - ini);
        const b = Math.min(parte.length, r.fin - ini);
        let desde = 0;
        let hasta = parte.length;
        if (parte.split('\n').length > 6) {
          desde = parte.lastIndexOf('\n', a - 1) + 1;
          const fin = parte.indexOf('\n', b);
          hasta = fin < 0 ? parte.length : fin;
        }
        if (desde > 0) out.push(plano(parte.slice(0, desde).replace(/\r?\n$/, '')));
        out.push({ antes: parte.slice(desde, a), marca: parte.slice(a, b), despues: parte.slice(b, hasta), hit: true });
        if (hasta < parte.length) out.push(plano(parte.slice(hasta).replace(/^\r?\n/, '')));
      }
    }
    return out;
  });

  constructor() {
    effect((onCleanup) => {
      const url = this.url();
      this.texto.set(null);
      this.error.set('');
      const sub = this.http.get(url, { responseType: 'text' }).subscribe({
        next: (t) => this.texto.set(t),
        error: () => this.error.set('No se pudo abrir el archivo.'),
      });
      onCleanup(() => sub.unsubscribe());
    });
    // Llevar el párrafo resaltado a la vista.
    afterRenderEffect(() => {
      if (!this.bloques().some((b) => b.hit)) return;
      this.host.nativeElement.querySelector('.hit')?.scrollIntoView({ block: 'center' });
    });
  }
}
