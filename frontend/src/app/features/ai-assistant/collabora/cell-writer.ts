import { EditorBridge } from './editor-bridge';

export interface CellWrite {
  hoja: string;
  celda: string; // "L18"
  valor: string | number;
  /** La celda tiene formato Texto: lo tecleado se guarda tal cual, sin apóstrofo. */
  texto?: boolean;
}

const PAUSA_MS = 60; // entre celdas: Collabora procesa los comandos en orden (y se alcanza a ver el avance)
const PAUSA_HOJA_MS = 450; // al pasar a otra hoja

/** Referencia absoluta de Calc: "$FICHA.$L$18", "$'Anexo 1'.$C$5". */
export function cellRef(hoja: string, celda: string): string {
  const m = /^([A-Z]+)(\d+)$/.exec(celda);
  if (!m) throw new Error(`celda inválida: ${celda}`);
  const h = /^[A-Za-z_][\w.]*$/.test(hoja) ? hoja : `'${hoja.replace(/'/g, "''")}'`;
  return `$${h}.$${m[1]}$${m[2]}`;
}

/**
 * Texto que se teclea en la celda: números con el separador del idioma; "080608" sigue siendo texto.
 * En una celda con formato Texto no se antepone el apóstrofo: Calc lo guardaría como parte del valor.
 */
export function cellText(valor: string | number, locale: string, texto = false): string {
  if (texto) return String(valor);
  if (typeof valor === 'number') {
    return new Intl.NumberFormat(locale, { useGrouping: false, maximumFractionDigits: 10 }).format(
      valor,
    );
  }
  return /^0\d+$/.test(valor) || valor.startsWith('=') ? `'${valor}` : valor;
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** Lleva el cursor de Collabora a una celda. */
export function goToCell(bridge: EditorBridge, hoja: string, celda: string) {
  bridge.uno('.uno:GoToCell', { ToPoint: { type: 'string', value: cellRef(hoja, celda) } });
}

export interface WriteHooks {
  /** Antes de escribir la celda i. */
  onStart?: (i: number) => void;
  /** Después de enviar la celda i, con el texto tecleado. */
  onDone?: (i: number, texto: string) => void;
  /** Se consulta antes de cada celda: true detiene el llenado (lo escrito se queda). */
  stop?: () => boolean;
}

/**
 * Escribe celdas en el documento abierto, como si se tecleara (queda en el historial: Ctrl+Z deshace).
 * Cada celda lleva su hoja: GoToCell con la referencia completa cambia de hoja sola.
 * No guarda: eso lo hace quien llama (ver saveAndWait).
 * Devuelve cuántas se escribieron.
 */
export async function writeCells(
  bridge: EditorBridge,
  items: CellWrite[],
  hooks: WriteHooks = {},
): Promise<number> {
  const locale = bridge.locale();
  let hechos = 0;
  for (let i = 0; i < items.length; i++) {
    if (hooks.stop?.()) break;
    const { hoja, celda, valor, texto: comoTexto } = items[i]!;
    hooks.onStart?.(i);
    const texto = cellText(valor, locale, comoTexto);
    goToCell(bridge, hoja, celda);
    bridge.uno('.uno:EnterString', { StringName: { type: 'string', value: texto } });
    // Al cambiar de hoja Collabora carga sus teselas: una pausa más larga evita que se atrase la cola.
    const cambia = i + 1 < items.length && items[i + 1]!.hoja !== hoja;
    await sleep(cambia ? PAUSA_HOJA_MS : PAUSA_MS);
    hechos++;
    hooks.onDone?.(i, texto);
  }
  await sleep(300);
  return hechos;
}

/**
 * Pide a Collabora guardar y espera su respuesta (Action_Save_Resp), que llega cuando el archivo ya se
 * guardó en el servidor. Devuelve true si guardó, false si falló o no respondió a tiempo.
 */
export function saveAndWait(bridge: EditorBridge, timeoutMs = 30_000): Promise<boolean> {
  return new Promise((resolve) => {
    const fin = (ok: boolean) => {
      clearTimeout(t);
      dejar();
      resolve(ok);
    };
    const t = setTimeout(() => fin(false), timeoutMs);
    const dejar = bridge.listen((m) => {
      if (m.MessageId === 'Action_Save_Resp') fin(m.Values?.['success'] !== false);
    });
    bridge.save();
  });
}
