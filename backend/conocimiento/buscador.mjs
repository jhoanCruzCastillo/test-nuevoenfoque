// Buscador BM25 en memoria sobre fragmentos de texto. No sabe nada de fichas ni de normas.

const normalizar = (s) =>
  s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9ñ.]+/g, ' ');

const VACIAS = new Set(
  'de la el los las y o a en del al por para con que se un una su sus es lo como mas no si ser son este esta estos estas cual ' +
    'entre sobre segun cada debe deben puede otros otro the and of ficha campo'.split(' '),
);

export function tokens(s) {
  return normalizar(s)
    .split(/\s+/)
    .map((t) => t.replace(/^\.+|\.+$/g, ''))
    .filter((t) => t.length > 1 && !VACIAS.has(t));
}

/** Fragmentos de ~`max` caracteres cortados en límites de párrafo. */
export function fragmentar(texto, max = 1400) {
  const parrafos = texto
    .replace(/\r/g, '')
    .split(/\n\s*\n/)
    .map((p) => p.replace(/[ \t]{2,}/g, ' ').trim())
    .filter(Boolean);
  const out = [];
  let actual = '';
  for (const p of parrafos) {
    if (actual && actual.length + p.length > max) {
      out.push(actual);
      actual = '';
    }
    actual += (actual ? '\n' : '') + p;
    while (actual.length > max * 1.6) {
      out.push(actual.slice(0, max));
      actual = actual.slice(max);
    }
  }
  if (actual) out.push(actual);
  return out;
}

export class Indice {
  frags = [];
  df = new Map();
  prom = 1;

  /** Agrega el texto de un documento, partido en fragmentos. */
  agregar(doc, texto) {
    for (const t of fragmentar(texto)) {
      const tk = tokens(t);
      if (tk.length < 15) continue;
      const tf = new Map();
      for (const x of tk) tf.set(x, (tf.get(x) || 0) + 1);
      this.frags.push({ doc, texto: t, tf, largo: tk.length });
      for (const x of tf.keys()) this.df.set(x, (this.df.get(x) || 0) + 1);
    }
    this.prom = this.frags.reduce((a, f) => a + f.largo, 0) / Math.max(1, this.frags.length);
  }

  /**
   * Fragmentos más relevantes. `permitidos`: solo esos documentos; `preferidos`: se les sube el puntaje.
   * Máximo `porDoc` fragmentos por documento, para variar las fuentes.
   */
  buscar(consulta, { k = 5, permitidos = null, preferidos = null, porDoc = 2 } = {}) {
    const q = [...new Set(tokens(consulta))];
    if (!q.length) return [];
    const N = this.frags.length;
    const k1 = 1.4;
    const b = 0.7;
    const res = [];
    for (const f of this.frags) {
      if (permitidos && !permitidos.has(f.doc)) continue;
      let s = 0;
      for (const t of q) {
        const tf = f.tf.get(t);
        if (!tf) continue;
        const df = this.df.get(t);
        const idf = Math.log(1 + (N - df + 0.5) / (df + 0.5));
        s += (idf * tf * (k1 + 1)) / (tf + k1 * (1 - b + (b * f.largo) / this.prom));
      }
      if (s > 0) res.push({ s: preferidos?.has(f.doc) ? s * 1.35 : s, f });
    }
    res.sort((a, c) => c.s - a.s);
    const cuenta = new Map();
    const out = [];
    for (const { s, f } of res) {
      const n = cuenta.get(f.doc) || 0;
      if (n >= porDoc) continue;
      cuenta.set(f.doc, n + 1);
      out.push({ doc: f.doc, puntaje: +s.toFixed(2), texto: f.texto });
      if (out.length >= k) break;
    }
    return out;
  }
}
