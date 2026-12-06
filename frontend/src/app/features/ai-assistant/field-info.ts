import { Campo } from './models';

/** Nombre legible del campo (etiqueta de la fila y encabezado de la columna, sin repetir). */
export function fieldName(f: Campo): string {
  const partes = [...new Set([f.etiqueta, f.columna])].filter((x) => x && !/^marcar con/i.test(x));
  const n = partes.join(' — ') || f.columna || `Campo ${f.celda}`;
  return n.length > 140 ? n.slice(0, 137) + '…' : n;
}

export type FieldKind = 'Predefinido' | 'Lista' | 'Número' | 'Fecha' | 'Editable';

export function fieldKind(f: Campo): FieldKind {
  if (f.predefinido) return 'Predefinido';
  if (f.validacion?.tipo === 'lista') return 'Lista';
  if (f.validacion?.tipo === 'numero') return 'Número';
  if (f.validacion?.tipo === 'fecha') return 'Fecha';
  return 'Editable';
}

/** Numeral y sus padres: "8.2.1" → ["8.2.1", "8.2", "8"]. */
export function sectionChain(id: string): string[] {
  const cadena: string[] = [];
  for (let x: string | null = id; x; x = x.includes('.') ? x.slice(0, x.lastIndexOf('.')) : null)
    cadena.push(x);
  return cadena;
}
