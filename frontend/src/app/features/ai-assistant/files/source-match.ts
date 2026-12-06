// Ubica la cita que dio la IA ("texto literal, máx. 90 caracteres") dentro del texto de un documento.
// La IA a veces cambia espacios, tildes, comillas o corta palabras, así que se compara una versión
// normalizada (sin tildes, minúsculas, solo letras y números) y, si la cita completa no aparece, se
// prueban trozos de ella (inicio, medio, final).

/** Texto normalizado + de qué posición del original viene cada carácter. */
export interface Normalizado {
  texto: string;
  origen: number[];
}

export function normalizar(s: string): Normalizado {
  let texto = '';
  const origen: number[] = [];
  for (let i = 0; i < s.length; i++) {
    const base = s[i]!.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
    for (const ch of base) {
      if (/[a-z0-9ñ]/.test(ch)) {
        texto += ch;
        origen.push(i);
      }
    }
  }
  return { texto, origen };
}

/** Un tramo del texto original [inicio, fin). */
export interface Tramo {
  inicio: number;
  fin: number;
}

/**
 * Dónde está la cita en `texto` (posiciones del texto original), o null si no aparece. Si no aparece
 * completa (p. ej. en tablas, donde el PDF intercala el texto de varias celdas), devuelve los trozos
 * de la cita que sí coinciden, cerca unos de otros. `exacta` dice si apareció completa.
 */
export function ubicarCita(texto: string, cita: string): { inicio: number; fin: number; tramos: Tramo[]; exacta: boolean } | null {
  const doc = normalizar(texto);
  const c = normalizar(cita).texto;
  if (c.length < 4 || !doc.texto) return null;

  const tramo = (pos: number, largo: number): Tramo => ({
    inicio: doc.origen[pos]!,
    fin: doc.origen[pos + largo - 1]! + 1,
  });
  const resultado = (tramos: Tramo[], exacta: boolean) => ({
    inicio: Math.min(...tramos.map((t) => t.inicio)),
    fin: Math.max(...tramos.map((t) => t.fin)),
    tramos,
    exacta,
  });

  const directo = doc.texto.indexOf(c);
  if (directo >= 0) return resultado([tramo(directo, c.length)], true);

  // Partir la cita en trozos y buscar cada uno cerca del anterior; quedarse con el ancla que junte
  // más trozos.
  const L = c.length >= 40 ? 12 : 8;
  const trozos: { ini: number; txt: string }[] = [];
  for (let i = 0; i + L <= c.length; i += L) trozos.push({ ini: i, txt: c.slice(i, i + L) });
  const resto = c.length % L;
  if (resto) trozos.push({ ini: c.length - L, txt: c.slice(-L) });

  let mejor: { pos: number; largo: number }[] = [];
  for (let k = 0; k < trozos.length && mejor.length < trozos.length; k++) {
    let desde = 0;
    for (let n = 0; n < 20; n++) {
      const ancla = doc.texto.indexOf(trozos[k]!.txt, desde);
      if (ancla < 0) break;
      desde = ancla + 1;
      const encontrados = [{ pos: ancla, largo: L }];
      const ventana = c.length * 4;
      for (const t of trozos.slice(k + 1)) {
        const ultimo = encontrados[encontrados.length - 1]!;
        const p = doc.texto.indexOf(t.txt, ultimo.pos + 1);
        if (p >= 0 && p - ancla <= ventana) encontrados.push({ pos: p, largo: L });
      }
      if (encontrados.length > mejor.length) mejor = encontrados;
    }
  }
  // Al menos la mitad de la cita tiene que coincidir.
  if (mejor.length * L < c.length * 0.5) return null;
  return resultado(
    mejor.map((m) => tramo(m.pos, m.largo)),
    false,
  );
}
