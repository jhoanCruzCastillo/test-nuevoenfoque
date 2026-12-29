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
const PAUSA_FINAL_MS = 1200; // tras la última celda, antes de que quien llama guarde

/**
 * Referencia absoluta de Calc: "$FICHA.$L$18", "$'Anexo 1'.$C$5", "$'A2.Demanda'.$C$8".
 * Sin comillas solo va un nombre de letras, cifras y _ que no parezca una celda: con un punto
 * ("A2.Demanda") Calc corta el nombre en el punto y responde «Referencia no válida».
 */
export function cellRef(hoja: string, celda: string): string {
  const m = /^([A-Z]+)(\d+)$/.exec(celda);
  if (!m) throw new Error(`celda inválida: ${celda}`);
  const simple = /^[A-Za-z_]\w*$/.test(hoja) && !/^[A-Za-z]{1,3}\d+$/.test(hoja);
  const h = simple ? hoja : `'${hoja.replace(/'/g, "''")}'`;
  return `$${h}.$${m[1]}$${m[2]}`;
}

/** Un número decimal escrito como texto con punto: "0.735", las opciones de una lista de factores. */
const DECIMAL_CON_PUNTO = /^-?\d+\.\d+$/;

/**
 * Texto que se teclea en la celda: números con el separador del idioma; "080608" sigue siendo texto.
 * Un decimal que llega como texto ("0.735", opción de una lista) también va con el separador del idioma
 * y sus mismos decimales: tecleado tal cual, una hoja en español toma el punto por separador de miles (735).
 * En una celda con formato Texto no se antepone el apóstrofo: Calc lo guardaría como parte del valor.
 */
export function cellText(valor: string | number, locale: string, texto = false): string {
  if (texto) return String(valor);
  if (typeof valor === 'number') {
    return new Intl.NumberFormat(locale, { useGrouping: false, maximumFractionDigits: 10 }).format(
      valor,
    );
  }
  if (DECIMAL_CON_PUNTO.test(valor)) {
    const decimales = valor.length - valor.indexOf('.') - 1;
    return new Intl.NumberFormat(locale, {
      useGrouping: false,
      minimumFractionDigits: decimales,
      maximumFractionDigits: decimales,
    }).format(Number(valor));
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
  /** Collabora dejó de aceptar lo que se escribe a mitad del llenado: se detiene (lo escrito se queda). */
  onAbort?: (motivo: string) => void;
}

/** Collabora cerró la hoja por inactividad: lo que se le mande se pierde hasta que se recargue. */
export const HOJA_INACTIVA =
  'Collabora cerró la hoja por inactividad y no recibe lo que se escribe: pasa el ratón o haz clic sobre la ' +
  'hoja para recargarla y vuelve a intentarlo.';

/**
 * Escribe celdas en el documento abierto, como si se tecleara (queda en el historial: Ctrl+Z deshace).
 * Cada celda lleva su hoja: GoToCell con la referencia completa cambia de hoja sola.
 * No guarda: eso lo hace quien llama (ver saveAndWait).
 * Devuelve cuántas se escribieron. Si la hoja no se puede despertar, lanza HOJA_INACTIVA sin escribir nada.
 */
export async function writeCells(
  bridge: EditorBridge,
  items: CellWrite[],
  hooks: WriteHooks = {},
): Promise<number> {
  // Mientras se revisa en el panel la hoja se duerme y Collabora descarta en silencio lo que se le manda:
  // se despierta antes de escribir.
  if (items.length && !(await bridge.ensureActive())) throw new Error(HOJA_INACTIVA);
  const locale = bridge.locale();
  let hechos = 0;
  for (let i = 0; i < items.length; i++) {
    if (hooks.stop?.()) break;
    // Cada comando la mantiene despierta (EditorBridge.uno); si aun así el servidor la cerró, no se sigue
    // escribiendo en el vacío.
    if (bridge.isActive() === false && !(await bridge.ensureActive())) {
      hooks.onAbort?.(HOJA_INACTIVA);
      break;
    }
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
  // Collabora aplica cada EnterString un poco después de recibirlo: si se guarda enseguida, la última celda
  // puede quedar fuera del archivo guardado (se vio con un texto largo al final de la hoja).
  await sleep(PAUSA_FINAL_MS);
  return hechos;
}

/** ¿El archivo quedó guardado? Si no había nada que guardar, Collabora contesta success=false con result «unmodified». */
export const guardadoOk = (v: { success?: unknown; result?: unknown } | undefined) => v?.success !== false || v.result === 'unmodified';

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
      if (m.MessageId === 'Action_Save_Resp') fin(guardadoOk(m.Values));
    });
    bridge.save(); // despierta la hoja si duerme
    // Si sigue dormida (el servidor la cerró por inactividad), Collabora descarta el guardado: no se espera.
    if (bridge.isActive() === false) fin(false);
  });
}
