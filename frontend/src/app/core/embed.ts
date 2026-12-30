/**
 * Modo incrustado: la app dentro de ProyectaFácil (plantillas D1).
 *
 * ProyectaFácil abre en un iframe /api/pf/entrar?t=<token>; el servidor deja la cookie de la ficha y redirige a
 * /?doc=<id>&pf=1&n=<nombre>. En este modo no hay lista de archivos ni código de acceso, el asistente es una
 * ventana flotante (Guía, Chat, Archivos, Análisis) y la página de ProyectaFácil la maneja con mensajes:
 *
 *   ProyectaFácil → aquí   { fuente: 'pf', tipo: 'contexto', accion: 'abrir' | 'cerrar' | 'alternar', pestana? }
 *                          { fuente: 'pf', tipo: 'descargar' }
 *                          { fuente: 'pf', tipo: 'guardar' }                  antes de actualizar el Formato 7A desde su ficha
 *                          { fuente: 'pf', tipo: 'selector-archivos' }        ofrece su ventana para elegir archivos
 *                          { fuente: 'pf', tipo: 'archivos', archivos: File[], llenar? }  los que eligió ahí el usuario;
 *                            `llenar`: al terminar de leerlos se llena solo lo que no tenga dudas (Formato 7A nuevo)
 *   aquí → ProyectaFácil   { fuente: 'd1', tipo: 'listo' }                     el documento cargó
 *                          { fuente: 'd1', tipo: 'contexto', abierto }         se abrió o cerró la ventana
 *                          { fuente: 'd1', tipo: 'progreso', llenos, campos, porcentaje }
 *                          { fuente: 'd1', tipo: 'descarga', estado: 'preparando' | 'lista' | 'error' }
 *                          { fuente: 'd1', tipo: 'guardado', ok }              respuesta a «guardar»
 *                          { fuente: 'd1', tipo: 'elegir-archivos', extensiones, maxMb, nombres }  clic en la zona de subida
 *                          { fuente: 'd1', tipo: 'actualizar-ficha' }          pasar al Formato 7A lo que cambió en su ficha
 *                          { fuente: 'd1', tipo: 'sesion-vencida' }
 *                          { fuente: 'd1', tipo: 'error', mensaje }             no se pudo abrir (p. ej. disco lleno)
 */
const q = new URLSearchParams(window.location.search);

function detectar(): boolean {
  let dentro = false;
  try {
    dentro = window.parent !== window;
  } catch {
    dentro = true;
  }
  if (!dentro) return false;
  try {
    if (q.get('pf') === '1') sessionStorage.setItem('ne.pf', '1');
    return q.get('pf') === '1' || sessionStorage.getItem('ne.pf') === '1';
  } catch {
    return q.get('pf') === '1';
  }
}

/** true = la app corre dentro de ProyectaFácil. */
export const embebido = detectar();

/** Nombre del usuario de ProyectaFácil (lo ven los demás editores en Collabora). */
export const nombreEmbebido = (q.get('n') ?? '').trim().slice(0, 60);

export type MensajePf =
  | { fuente: 'pf'; tipo: 'contexto'; accion: 'abrir' | 'cerrar' | 'alternar'; pestana?: string }
  | { fuente: 'pf'; tipo: 'descargar' }
  | { fuente: 'pf'; tipo: 'guardar' }
  | { fuente: 'pf'; tipo: 'selector-archivos' }
  | { fuente: 'pf'; tipo: 'archivos'; archivos: File[]; llenar?: boolean };

/** Avisa a ProyectaFácil (solo en modo incrustado). Si el mensaje lleva algo del usuario, dar el `origen` exacto. */
export function avisarPf(msg: Record<string, unknown>, origen = '*') {
  if (!embebido) return;
  window.parent.postMessage({ fuente: 'd1', ...msg }, origen);
}

/** Mensaje de la página que contiene a la app, o null si no es de ProyectaFácil. */
export function mensajePf(e: MessageEvent): MensajePf | null {
  if (!embebido || e.source !== window.parent) return null;
  const d = e.data as Partial<MensajePf> | null;
  return d && typeof d === 'object' && d.fuente === 'pf' && typeof d.tipo === 'string' ? (d as MensajePf) : null;
}
