import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

/** Íconos de trazo (24×24). Para agregar uno, basta sumar su path aquí. */
const PATHS = {
  sparkle: 'M12 2l2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2z',
  close: 'M6 6l12 12M18 6L6 18',
  send: 'M4 12l16-8-6 16-2-6z',
  stop: 'M7 7h10v10H7z',
  book: 'M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2zM4 21V5M8 7h7',
  chat: 'M4 5h16v11H9l-5 4z',
  cell: 'M4 4h16v16H4zM4 10h16M10 4v16',
  folder: 'M3 6a1 1 0 0 1 1-1h5l2 2h9a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z',
  upload: 'M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
  trash: 'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13',
  file: 'M6 3h8l4 4v14H6zM14 3v4h4',
  'file-text': 'M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6',
  image: 'M4 5h16v14H4zM4 16l5-5 4 4 2-2 5 5M15 9.5a1 1 0 1 0 0-.01',
  sheet: 'M5 3h14v18H5zM5 9h14M5 15h14M11 3v18',
  clip: 'M20 11.5l-8 8a5 5 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7L9.7 17.2a1.7 1.7 0 0 1-2.4-2.4L15 7',
  check: 'M5 12.5l4.5 4.5L19 7.5',
  copy: 'M9 9h11v11H9zM5 15H4V4h11v1',
  alert: 'M12 4l9 16H3zM12 10v4M12 17.2v.01',
  external: 'M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5',
  'chevron-left': 'M15 5l-7 7 7 7',
  'chevron-right': 'M9 5l7 7-7 7',
  download: 'M12 4v12M7 11l5 5 5-5M4 20h16',
  refresh: 'M20 11a8 8 0 0 0-14.3-4.9L4 8M4 4v4h4M4 13a8 8 0 0 0 14.3 4.9L20 16M20 20v-4h-4',
  // Panel pegado a la izquierda / ventana flotante (asistente dentro de ProyectaFácil).
  'panel-left': 'M4 4h16v16H4zM10 4v16M6.5 8h1M6.5 11h1',
  window: 'M5 7h12v12H5zM8 4h12v12',
  // Tarjetas de la pestaña Análisis.
  bolt: 'M13 3L5 13.5h6L10 21l8-10.5h-6z',
  layers: 'M12 3l9 4.5-9 4.5-9-4.5zM3 12l9 4.5 9-4.5M3 16.5l9 4.5 9-4.5',
  clock: 'M12 3a9 9 0 1 0 .01 0zM12 7.5V12l3 2',
  gauge: 'M4 16a8 8 0 0 1 16 0M12 16l3.5-4.5M12 16h.01M4 19h16',
  target: 'M12 3a9 9 0 1 0 .01 0zM12 7.5a4.5 4.5 0 1 0 .01 0zM12 12h.01',
  crown: 'M4 19h16M5 16L3.5 7.5l5 3.5L12 5l3.5 6 5-3.5L19 16z',
} as const;

export type IconName = keyof typeof PATHS;

@Component({
  selector: 'app-icon',
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { 'aria-hidden': 'true' },
  template: `<svg viewBox="0 0 24 24" [class.filled]="filled()"><path [attr.d]="d()" /></svg>`,
  styles: `
    :host {
      display: inline-grid;
      width: 1.25em;
      height: 1.25em;
      flex: none;
    }
    svg {
      width: 100%;
      height: 100%;
      fill: none;
      stroke: currentColor;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
    svg.filled {
      fill: currentColor;
      stroke: none;
    }
  `,
})
export class Icon {
  readonly name = input.required<IconName>();
  readonly filled = input(false);
  protected readonly d = computed(() => PATHS[this.name()]);
}
