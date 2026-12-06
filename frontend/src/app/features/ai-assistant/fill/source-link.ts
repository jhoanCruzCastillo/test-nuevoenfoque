import { ChangeDetectionStrategy, Component, computed, inject, input } from '@angular/core';
import { Icon } from '../../../shared/icon/icon';
import { FuenteDato } from '../models';
import { SourceViewerService } from '../files/source-viewer';

/**
 * De dónde salió un dato ("05_Infraestructura · pág. 3"). PDF, imágenes, .txt y .md se abren en la
 * ventanita flotante con el párrafo resaltado; Word, Excel y lo demás se descargan (al pasar el
 * mouse se indica).
 */
@Component({
  selector: 'app-source-link',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon],
  template: `
    @if (viewable()) {
      <button
        type="button"
        class="src-link"
        (click)="abrir($event)"
        [title]="fuente().cita ? 'Ver en el archivo: «' + fuente().cita + '»' : 'Ver en el archivo'"
      >
        <app-icon name="file" /><span class="txt">{{ etiqueta() }}</span>
      </button>
    } @else {
      <a
        class="src-link dl"
        [href]="sv.url(fuente())"
        [attr.download]="fuente().nombre"
        (click)="$event.stopPropagation()"
        [attr.aria-label]="'Descargar ' + fuente().nombre"
      >
        <app-icon name="file" /><span class="txt">{{ etiqueta() }}</span>
        <span class="tip" role="tooltip">
          <app-icon name="download" /> Descargar archivo
          @if (fuente().cita) {
            <small>«{{ fuente().cita }}»</small>
          }
        </span>
      </a>
    }
  `,
  styles: `
    :host {
      display: inline;
      min-width: 0;
    }
    .src-link {
      position: relative;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      max-width: 100%;
      padding: 1px 4px;
      margin: -1px -4px;
      border: 0;
      border-radius: 5px;
      background: none;
      color: inherit;
      font: inherit;
      text-decoration: none;
      cursor: pointer;
    }
    .txt {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      text-decoration: underline dotted;
      text-underline-offset: 2px;
    }
    .src-link:hover,
    .src-link:focus-visible {
      background: var(--ai-soft);
      color: var(--ai-strong);
    }
    .tip {
      position: absolute;
      left: 0;
      bottom: calc(100% + 6px);
      z-index: 20;
      display: none;
      flex-wrap: wrap;
      align-items: center;
      gap: 5px;
      width: max-content;
      max-width: 260px;
      padding: 6px 9px;
      border-radius: 7px;
      background: #1f1a2e;
      color: #fff;
      font-size: 11.5px;
      font-weight: 600;
      white-space: normal;
      box-shadow: 0 6px 18px rgb(0 0 0 / 0.25);
      pointer-events: none;
    }
    .tip small {
      flex-basis: 100%;
      font-weight: 400;
      opacity: 0.75;
    }
    .dl:hover .tip,
    .dl:focus-visible .tip {
      display: flex;
    }
  `,
})
export class SourceLink {
  readonly fuente = input.required<FuenteDato>();
  protected readonly sv = inject(SourceViewerService);
  protected readonly viewable = computed(() => this.sv.canOpen(this.fuente()));
  protected readonly etiqueta = computed(() => {
    const f = this.fuente();
    return f.nombre.replace(/\.[^.]+$/, '') + (f.pagina ? ` · pág. ${f.pagina}` : '');
  });

  protected abrir(e: MouseEvent) {
    // Dentro de una opción de conflicto (un <label>): no marcar la opción al abrir la fuente.
    e.preventDefault();
    e.stopPropagation();
    this.sv.open(this.fuente());
  }
}
