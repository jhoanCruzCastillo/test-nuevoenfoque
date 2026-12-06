import { Campo, CeldaGeo } from '../models';
import { CollaboraApp } from './collabora';

export const GRADIENT = ['#8b5cf6', '#d946ef', '#3b82f6'];
const BADGE = '✦ IA';

/** Rectángulo de un campo en píxeles del canvas, con la escala y el origen de la zona de celdas. */
export interface FieldRect {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  /** Escala de pantalla (píxeles del canvas por píxel CSS). */
  k: number;
  /** Esquina superior izquierda de la zona de celdas (después de los encabezados). */
  ax: number;
  ay: number;
}

/** Medidor de rectángulos para el cuadro actual (null si Collabora aún no tiene geometría). */
export function fieldRects(app: CollaboraApp): ((c: CeldaGeo) => FieldRect) | null {
  const L = app.activeDocument?.activeLayout;
  const geo = app.map?._docLayer?.sheetGeometry;
  if (!L || !geo) return null;
  const k = app.roundedDpiScale || app.dpiScale || 1;
  const [ax, ay] = L._documentAnchorPosition ?? [0, 0];
  return (c) => {
    const a = geo.getCellSimpleRectangle(c.col - 1, c.fila - 1);
    const b = geo.getCellSimpleRectangle(c.colFin - 1, c.filaFin - 1);
    return {
      x1: L.documentToViewX({ pX: a.pX1 }),
      y1: L.documentToViewY({ pY: a.pY1 }),
      x2: L.documentToViewX({ pX: b.pX2 }),
      y2: L.documentToViewY({ pY: b.pY2 }),
      k,
      ax,
      ay,
    };
  };
}

/** Prepara el contexto para dibujar solo sobre la zona de celdas, nunca sobre los encabezados. */
export function clipToCells(ctx: CanvasRenderingContext2D, ax: number, ay: number) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.beginPath();
  ctx.rect(ax, ay, ctx.canvas.width - ax, ctx.canvas.height - ay);
  ctx.clip();
}

/**
 * Dibuja el campo activo en el canvas de Collabora: relleno suave con degradado, borde de 2.5 px con
 * brillo y la etiqueta "✦ IA" en la esquina superior derecha (dentro del campo si no cabe arriba).
 */
export function drawActiveField(ctx: CanvasRenderingContext2D, app: CollaboraApp, c: Campo) {
  const rect = fieldRects(app);
  if (!rect) return;
  const { x1, y1, x2, y2, k, ax, ay } = rect(c);

  ctx.save();
  clipToCells(ctx, ax, ay);

  const grad = ctx.createLinearGradient(x1, y1, x2, y2);
  GRADIENT.forEach((color, i) => grad.addColorStop(i / (GRADIENT.length - 1), color));

  ctx.globalAlpha = 0.12;
  ctx.fillStyle = grad;
  ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
  ctx.globalAlpha = 1;

  const e = 2.5 * k;
  ctx.lineJoin = 'round';
  ctx.lineWidth = e;
  ctx.strokeStyle = grad;
  ctx.shadowColor = 'rgba(192, 38, 211, 0.75)';
  ctx.shadowBlur = 18 * k;
  ctx.strokeRect(x1 - e / 2, y1 - e / 2, x2 - x1 + e, y2 - y1 + e);
  ctx.shadowBlur = 0;
  ctx.strokeRect(x1 - e / 2, y1 - e / 2, x2 - x1 + e, y2 - y1 + e);

  drawBadge(ctx, { x1, x2, y1, ay, e, k });
  ctx.restore();
}

function drawBadge(
  ctx: CanvasRenderingContext2D,
  p: { x1: number; x2: number; y1: number; ay: number; e: number; k: number },
) {
  const { x1, x2, y1, ay, e, k } = p;
  ctx.font = `700 ${Math.round(11 * k)}px system-ui, -apple-system, 'Segoe UI', sans-serif`;
  const bw = ctx.measureText(BADGE).width + 18 * k;
  const bh = 18 * k;
  const bx = Math.max(x1, x2 - bw + e / 2);
  let by = y1 - e / 2 - bh;
  if (by < ay) by = y1 + 2 * k;
  const arriba = by < y1;

  const bg = ctx.createLinearGradient(bx, by, bx + bw, by);
  bg.addColorStop(0, GRADIENT[0]!);
  bg.addColorStop(1, GRADIENT[1]!);
  ctx.fillStyle = bg;
  ctx.shadowColor = 'rgba(124, 58, 237, 0.45)';
  ctx.shadowBlur = 6 * k;
  ctx.beginPath();
  ctx.roundRect(bx, by, bw, bh, [5 * k, 5 * k, arriba ? 0 : 5 * k, arriba ? 0 : 5 * k]);
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#fff';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'center';
  ctx.fillText(BADGE, bx + bw / 2, by + bh / 2 + 0.5 * k);
}
