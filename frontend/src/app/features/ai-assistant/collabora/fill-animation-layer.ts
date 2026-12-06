import { DONE_FADE_MS, FillRun, RunField } from '../fill/fill-run';
import { CollaboraApp } from './collabora';
import { FieldRect, GRADIENT, clipToCells, fieldRects } from './active-field-layer';

const PULSE_MS = 1200; // un latido de los campos en cola
const WAVE = 0.22; // desfase entre campos consecutivos: el pulso recorre la ficha como una onda
const SHIMMER_MS = 650; // barrido de brillo sobre el campo que se está escribiendo

/**
 * Dibuja el llenado en curso sobre la hoja visible (`hoja`), en el mismo canvas que las celdas:
 *   - en cola: relleno y borde violeta que laten (onda que avanza en el orden de llenado);
 *   - escribiendo: relleno con degradado IA, borde con brillo y un barrido de luz;
 *   - escrito: destello que se apaga en DONE_FADE_MS.
 */
export function drawFillRun(
  ctx: CanvasRenderingContext2D,
  app: CollaboraApp,
  run: FillRun,
  hoja: string,
) {
  const rect = fieldRects(app);
  if (!rect) return;
  const now = performance.now();
  const w = ctx.canvas.width;
  const h = ctx.canvas.height;
  let clipped = false;

  ctx.save();
  for (const f of run.fields) {
    if (f.campo.hoja !== hoja) continue; // solo los campos de la hoja que se está viendo
    if (f.estado === 'hecho' && now - f.t >= DONE_FADE_MS) continue;
    const r = rect(f.campo);
    if (r.x2 < r.ax || r.y2 < r.ay || r.x1 > w || r.y1 > h) continue; // fuera de la vista
    if (!clipped) {
      clipToCells(ctx, r.ax, r.ay);
      clipped = true;
    }
    if (f.estado === 'cola') drawQueued(ctx, r, f, now - run.started);
    else if (f.estado === 'escribiendo') drawWriting(ctx, r, now - f.t);
    else drawDone(ctx, r, 1 - (now - f.t) / DONE_FADE_MS);
  }
  ctx.restore();
}

function drawQueued(ctx: CanvasRenderingContext2D, r: FieldRect, f: RunField, elapsed: number) {
  const p = 0.5 + 0.5 * Math.sin((2 * Math.PI * elapsed) / PULSE_MS - f.orden * WAVE);
  ctx.globalAlpha = 1;
  ctx.fillStyle = `rgba(139, 92, 246, ${0.05 + 0.11 * p})`;
  ctx.fillRect(r.x1, r.y1, r.x2 - r.x1, r.y2 - r.y1);
  ctx.lineWidth = 1.25 * r.k;
  ctx.strokeStyle = `rgba(167, 139, 250, ${0.25 + 0.5 * p})`;
  ctx.strokeRect(r.x1, r.y1, r.x2 - r.x1, r.y2 - r.y1);
}

function gradientOf(ctx: CanvasRenderingContext2D, r: FieldRect) {
  const g = ctx.createLinearGradient(r.x1, r.y1, r.x2, r.y2);
  GRADIENT.forEach((c, i) => g.addColorStop(i / (GRADIENT.length - 1), c));
  return g;
}

function glowBorder(ctx: CanvasRenderingContext2D, r: FieldRect, alpha: number, blur: number) {
  const e = 2.5 * r.k;
  ctx.globalAlpha = alpha;
  ctx.lineJoin = 'round';
  ctx.lineWidth = e;
  ctx.strokeStyle = gradientOf(ctx, r);
  ctx.shadowColor = 'rgba(192, 38, 211, 0.8)';
  ctx.shadowBlur = blur * r.k;
  ctx.strokeRect(r.x1 - e / 2, r.y1 - e / 2, r.x2 - r.x1 + e, r.y2 - r.y1 + e);
  ctx.shadowBlur = 0;
  ctx.strokeRect(r.x1 - e / 2, r.y1 - e / 2, r.x2 - r.x1 + e, r.y2 - r.y1 + e);
}

function drawWriting(ctx: CanvasRenderingContext2D, r: FieldRect, t: number) {
  const w = r.x2 - r.x1;
  const hgt = r.y2 - r.y1;
  ctx.globalAlpha = 0.26;
  ctx.fillStyle = gradientOf(ctx, r);
  ctx.fillRect(r.x1, r.y1, w, hgt);

  // Barrido de luz de izquierda a derecha, solo dentro del campo.
  const band = Math.max(28 * r.k, w * 0.35);
  const cx = r.x1 - band + ((t % SHIMMER_MS) / SHIMMER_MS) * (w + 2 * band);
  const s = ctx.createLinearGradient(cx - band, 0, cx + band, 0);
  s.addColorStop(0, 'rgba(255,255,255,0)');
  s.addColorStop(0.5, 'rgba(255,255,255,0.75)');
  s.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.save();
  ctx.beginPath();
  ctx.rect(r.x1, r.y1, w, hgt);
  ctx.clip();
  ctx.globalAlpha = 1;
  ctx.fillStyle = s;
  ctx.fillRect(r.x1, r.y1, w, hgt);
  ctx.restore();

  glowBorder(ctx, r, 1, 22);
}

function drawDone(ctx: CanvasRenderingContext2D, r: FieldRect, e: number) {
  const a = e * e; // se apaga rápido al principio y suave al final
  ctx.globalAlpha = 0.24 * a;
  ctx.fillStyle = gradientOf(ctx, r);
  ctx.fillRect(r.x1, r.y1, r.x2 - r.x1, r.y2 - r.y1);
  glowBorder(ctx, r, a, 18 * a);
}
