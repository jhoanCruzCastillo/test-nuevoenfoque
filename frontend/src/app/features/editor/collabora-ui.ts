/**
 * Interfaz mínima de Collabora para llenar fichas: solo datos, sin formato.
 *
 * Se ocultan:
 *  - el menú Archivo/Editar/Ver… (mensaje oficial Hide_Menubar),
 *  - la barra de estado con el zoom (mensaje oficial Hide_StatusBar; el zoom queda con Ctrl + rueda),
 *  - la barra de formato (negrita, colores, fuente, bordes…). Para esta no hay mensaje oficial: se
 *    oculta con una hoja de estilo dentro del iframe (mismo origen). Si Collabora cambia el id, la barra
 *    simplemente vuelve a verse.
 *
 * Se mantienen la barra de fórmulas (cuadro de nombre y contenido de la celda) y las pestañas de hojas.
 */

const STYLE_KEY = '__nuevoEnfoqueUi';
const HIDDEN_CSS = `
  /* barra de formato del modo compacto */
  #toolbar-row { display: none !important; }
`;

export type PostToCollabora = (msg: { MessageId: string; Values?: unknown }) => void;

export function simplifyCollaboraUi(frame: HTMLIFrameElement, post: PostToCollabora) {
  post({ MessageId: 'Hide_Menubar' }); // se vuelve a mostrar con Show_Menubar
  post({ MessageId: 'Hide_StatusBar' }); // se vuelve a mostrar con Show_StatusBar
  hideFormattingToolbar(frame);
}

type FrameWindow = Window & typeof globalThis & { [STYLE_KEY]?: CSSStyleSheet };

/**
 * La política de seguridad (CSP) de Collabora bloquea los <style> insertados, pero no las hojas de
 * estilo construidas por código (adoptedStyleSheets): la regla sigue valiendo aunque Collabora vuelva
 * a dibujar la barra.
 */
function hideFormattingToolbar(frame: HTMLIFrameElement) {
  try {
    const doc = frame.contentDocument;
    const win = frame.contentWindow as FrameWindow | null;
    if (!doc || !win || win[STYLE_KEY]) return;
    const sheet = new win.CSSStyleSheet();
    sheet.replaceSync(HIDDEN_CSS);
    doc.adoptedStyleSheets = [...doc.adoptedStyleSheets, sheet];
    win[STYLE_KEY] = sheet;
    // Que Collabora recalcule el alto de la hoja con el espacio liberado.
    win.dispatchEvent(new win.Event('resize'));
  } catch {
    /* iframe de otro origen: la barra queda visible */
  }
}
