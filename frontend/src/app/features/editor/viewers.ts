/** Persona con el documento abierto, según los mensajes de Collabora. */
export interface Viewer {
  ViewId: string;
  UserName: string;
  Color: number;
  ReadOnly: boolean;
}

// Collabora manda ViewId/ReadOnly/Color como texto o número según el mensaje: normalizar.
export function toViewer(v: any): Viewer {
  return {
    ViewId: String(v?.ViewId ?? ''),
    UserName: String(v?.UserName ?? '?'),
    Color: Number(v?.Color ?? -1),
    ReadOnly:
      v?.ReadOnly === true || v?.ReadOnly === 'true' || v?.ReadOnly === '1' || v?.ReadOnly === 1,
  };
}

export function initials(name: string): string {
  return (
    name
      .split(/\s+/)
      .filter(Boolean)
      .slice(0, 2)
      .map((p) => p[0]!.toUpperCase())
      .join('') || '?'
  );
}

export function viewerColor(v: Viewer): string {
  return Number.isFinite(v.Color) && v.Color >= 0
    ? '#' + v.Color.toString(16).padStart(6, '0')
    : 'var(--accent)';
}

export function viewerTitle(v: Viewer): string {
  return v.UserName + (v.ReadOnly ? ' (solo lectura)' : '');
}
