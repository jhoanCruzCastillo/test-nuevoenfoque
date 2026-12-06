import { CeldaGeo } from '../models';

/** Lo que la animación necesita de un campo: su hoja y su posición. */
export interface RunCell extends CeldaGeo {
  hoja: string;
}

/** Momento de cada campo en un llenado: en cola, escribiéndose o ya escrito. */
export type RunState = 'cola' | 'escribiendo' | 'hecho';

export interface RunField {
  campo: RunCell;
  orden: number;
  estado: RunState;
  /** performance.now() del último cambio de estado. */
  t: number;
}

/** Tras escribirse, el campo brilla y se apaga en este tiempo. */
export const DONE_FADE_MS = 1400;

/**
 * Estado vivo del llenado para la animación sobre la hoja. No es un signal: la capa de dibujo lo lee
 * en cada cuadro (requestAnimationFrame) y cambiarlo no debe disparar la detección de cambios.
 */
export class FillRun {
  readonly fields: RunField[];
  readonly started = performance.now();
  finished: number | null = null;

  constructor(campos: RunCell[]) {
    this.fields = campos.map((campo, orden) => ({ campo, orden, estado: 'cola', t: this.started }));
  }

  start(i: number) {
    const f = this.fields[i];
    if (f) Object.assign(f, { estado: 'escribiendo', t: performance.now() });
  }

  done(i: number) {
    const f = this.fields[i];
    if (f) Object.assign(f, { estado: 'hecho', t: performance.now() });
  }

  finish() {
    this.finished = performance.now();
    // Lo que quedó en cola (llenado detenido) deja de latir.
    for (const f of this.fields) if (f.estado !== 'hecho') f.estado = 'hecho';
  }

  /** ¿Queda algo que animar? (en curso, o destellos que aún no se apagan). */
  alive(now = performance.now()) {
    return this.finished === null || now - this.finished < DONE_FADE_MS;
  }
}
