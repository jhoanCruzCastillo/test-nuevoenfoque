import { Campo } from '../models';

/**
 * Acceso a la API interna de Collabora 26.04 (secciones del canvas y geometría de la hoja).
 * Funciona porque Collabora se sirve desde el mismo origen que la app. Si una versión futura cambia
 * estas piezas, las funciones devuelven null y el asistente simplemente no marca la hoja.
 */

// La API interna de Collabora no tiene tipos públicos.
export type CollaboraApp = any;

export const MARKER_SECTION = 'cell range marker';

/** Rango de celdas como lo usa Collabora (índices desde 0, ambos extremos incluidos). */
export interface CellRange {
  min: { x: number; y: number };
  max: { x: number; y: number };
}

export function collaboraApp(frame: HTMLIFrameElement): CollaboraApp | null {
  try {
    const app = (frame.contentWindow as any)?.app;
    return app?.map?._docLayer?.sheetGeometry && app.sectionContainer ? app : null;
  } catch {
    return null; // iframe de otro origen
  }
}

/** Índice de la hoja con ese nombre, o -1. */
export function sheetIndex(app: CollaboraApp, name: string): number {
  return (app.map._docLayer._partNames ?? []).indexOf(name);
}

export function isSheetSelected(app: CollaboraApp, name: string): boolean {
  return selectedSheet(app) === name;
}

/** Nombre de la hoja que se está viendo (o null). */
export function selectedSheet(app: CollaboraApp): string | null {
  const dl = app.map._docLayer;
  return dl._partNames?.[dl._selectedPart] ?? null;
}

export function toRange(c: Pick<Campo, 'fila' | 'col' | 'filaFin' | 'colFin'>): CellRange {
  return { min: { x: c.col - 1, y: c.fila - 1 }, max: { x: c.colFin - 1, y: c.filaFin - 1 } };
}

/** Celda bajo el mouse (índices desde 0), usando los índices de filas y columnas de la hoja. */
export function cellAtPointer(
  app: CollaboraApp,
  e: MouseEvent,
): { col: number; row: number } | null {
  const canvas = e.target as HTMLCanvasElement | null;
  if (canvas?.id !== 'document-canvas') return null;
  const L = app.activeDocument?.activeLayout;
  if (!L?._viewedRectangle || L.isRTL?.()) return null;
  const r = canvas.getBoundingClientRect();
  const s = app.dpiScale || 1;
  const [ax, ay] = L._documentAnchorPosition ?? [0, 0];
  const cx = (e.clientX - r.x) * s;
  const cy = (e.clientY - r.y) * s;
  if (cx < ax || cy < ay) return null; // encabezados de fila o columna
  const geo = app.map._docLayer.sheetGeometry;
  return {
    col: geo._columns.getIndexFromPos(cx + L._viewedRectangle.pX1 - ax, 'corepixels'),
    row: geo._rows.getIndexFromPos(cy + L._viewedRectangle.pY1 - ay, 'corepixels'),
  };
}

/**
 * Registra una sección propia en el canvas de Collabora, hecha con la misma clase base que sus
 * secciones nativas: Collabora la dibuja en cada cuadro junto con la hoja (sigue al scroll y al zoom).
 */
export function addCanvasSection(
  app: CollaboraApp,
  name: string,
  drawingOrder: number,
  draw: (ctx: CanvasRenderingContext2D) => void,
) {
  const sc = app.sectionContainer;
  if (sc.getSectionWithName(name)) return;
  const modelo = sc.getSectionWithName(MARKER_SECTION);
  const Base: any = modelo && Object.getPrototypeOf(modelo.constructor);
  if (!Base) return;
  class Seccion extends Base {
    constructor() {
      super(name);
      const t = this as any;
      t.processingOrder = modelo.processingOrder;
      t.drawingOrder = drawingOrder;
      t.zIndex = modelo.zIndex;
      t.documentObject = true;
      t.interactable = false;
      t.position = [0, 0];
      t.isAlwaysVisible = true;
    }
    onDraw() {
      draw((this as any).context);
    }
  }
  sc.addSection(new Seccion());
}

export function removeCanvasSection(app: CollaboraApp | null, name: string) {
  try {
    const sc = app?.sectionContainer;
    if (sc?.getSectionWithName(name)) sc.removeSection(name);
  } catch {
    /* el editor ya se cerró */
  }
}
