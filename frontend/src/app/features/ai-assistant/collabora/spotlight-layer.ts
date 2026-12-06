import { CeldaGeo } from '../models';
import { CollaboraApp } from './collabora';
import { GRADIENT, clipToCells, fieldRects } from './active-field-layer';

/** Campo al que se fue desde el panel (clic en la celda de un dato): se centra y parpadea. */
export interface SpotCell extends CeldaGeo {
  hoja: string;
  /** performance.now() del clic: cada clic vuelve a empezar el parpadeo. */
  t: number;
}

/** Lo que dura el parpadeo (después se apaga solo). */
export const SPOT_MS = 3200;
const PULSO_MS = 700;

/**
 * Desplaza la hoja para que el campo quede en el centro de la vista. GoToCell de Collabora solo lo hace
 * visible (lo deja pegado al borde de abajo o a medias si es una celda alta). Si el campo es más alto o
 * más ancho que la vista, se muestra desde su esquina superior izquierda.
 */
export function centerOn(app: CollaboraApp, c: CeldaGeo): boolean {
  const L = app.activeDocument?.activeLayout;
  const geo = app.map?._docLayer?.sheetGeometry;
  const v = L?._viewedRectangle;
  if (!L?.scrollTo || !geo || !v) return false;
  const a = geo.getCellSimpleRectangle(c.col - 1, c.fila - 1);
  const b = geo.getCellSimpleRectangle(c.colFin - 1, c.filaFin - 1);
  // La vista es la zona de celdas (sin los encabezados de filas y columnas), en píxeles del documento.
  const vw = v.pWidth;
  const vh = v.pHeight;
  const eje = (ini: number, fin: number, desde: number, largo: number, quietoSiSeVe: boolean) => {
    if (quietoSiSeVe && ini >= desde && fin <= desde + largo) return desde;
    if (fin - ini > largo * 0.85) return ini - largo * 0.08; // más grande que la vista: desde su inicio
    return (ini + fin) / 2 - largo / 2;
  };
  // En horizontal solo se mueve si el campo no se ve entero (la hoja no salta de lado a cada clic).
  const x = eje(a.pX1, b.pX2, v.pX1, vw, true);
  const y = eje(a.pY1, b.pY2, v.pY1, vh, false);
  L.scrollTo(Math.max(0, Math.round(x)), Math.max(0, Math.round(y)));
  app.sectionContainer?.requestReDraw?.();
  return true;
}

/**
 * Contorno que late y brilla alrededor del campo, con un anillo que se abre hacia afuera en cada pulso.
 * Se apaga en los últimos 600 ms.
 */
export function drawSpotlight(ctx: CanvasRenderingContext2D, app: CollaboraApp, c: SpotCell, now: number) {
  const rect = fieldRects(app);
  if (!rect) return;
  const { x1, y1, x2, y2, k, ax, ay } = rect(c);
  const t = now - c.t;
  if (t < 0 || t > SPOT_MS) return;
  const apagado = Math.min(1, (SPOT_MS - t) / 600);
  const fase = (t % PULSO_MS) / PULSO_MS;
  const latido = 0.5 + 0.5 * Math.sin(fase * Math.PI * 2);

  ctx.save();
  clipToCells(ctx, ax, ay);
  const grad = ctx.createLinearGradient(x1, y1, x2, y2);
  GRADIENT.forEach((color, i) => grad.addColorStop(i / (GRADIENT.length - 1), color));

  // Relleno que late.
  ctx.globalAlpha = apagado * (0.1 + 0.14 * latido);
  ctx.fillStyle = grad;
  ctx.fillRect(x1, y1, x2 - x1, y2 - y1);

  // Anillo que se abre y se desvanece.
  const abre = (4 + 14 * fase) * k;
  ctx.globalAlpha = apagado * (1 - fase) * 0.8;
  ctx.lineWidth = 2 * k;
  ctx.strokeStyle = grad;
  ctx.beginPath();
  ctx.roundRect(x1 - abre, y1 - abre, x2 - x1 + 2 * abre, y2 - y1 + 2 * abre, 6 * k);
  ctx.stroke();

  // Contorno con brillo.
  const e = 3 * k;
  ctx.globalAlpha = apagado;
  ctx.lineWidth = e;
  ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(192, 38, 211, 0.9)';
  ctx.shadowBlur = (8 + 18 * latido) * k;
  ctx.strokeRect(x1 - e / 2, y1 - e / 2, x2 - x1 + e, y2 - y1 + e);
  ctx.shadowBlur = 0;
  ctx.strokeRect(x1 - e / 2, y1 - e / 2, x2 - x1 + e, y2 - y1 + e);
  ctx.restore();
}
