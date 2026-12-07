// Validación y normalización de valores propuestos para un campo, según su regla del formato
// (lista desplegable, regla numérica o fecha). Todo en código: la IA propone, aquí se decide si sirve.
import { leerInicio } from './cronograma.mjs';

const sinTildes = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '');
export const clave = (v) => sinTildes(String(v ?? '')).toLowerCase().replace(/\s+/g, ' ').trim();

/** "4,850.00 m2" → 4850 ; "0,38" → 0.38 ; 12 → 12. Devuelve null si no hay número. */
export function aNumero(v) {
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  const m = String(v ?? '').match(/-?\d[\d.,\s]*/);
  if (!m) return null;
  let s = m[0].replace(/\s/g, '');
  const coma = s.lastIndexOf(',');
  const punto = s.lastIndexOf('.');
  if (coma >= 0 && punto >= 0) {
    // El último separador es el decimal.
    s = coma > punto ? s.replace(/\./g, '').replace(',', '.') : s.replace(/,/g, '');
  } else if (coma >= 0) {
    s = /^-?\d{1,3}(,\d{3})+$/.test(s) ? s.replace(/,/g, '') : s.replace(',', '.');
  } else if (/^-?\d{1,3}(\.\d{3}){2,}$/.test(s)) {
    s = s.replace(/\./g, '');
  }
  const n = Number(s.replace(/[.,]$/, ''));
  return Number.isFinite(n) ? n : null;
}

/** ¿La cita trae este mismo número seguido de "%"? ("tasa: -0,42 % anual" con n = -0.42) */
function conSignoPorcentaje(n, cita) {
  for (const m of String(cita ?? '').matchAll(/-?\d[\d.,\s]*?\s*%/g)) {
    const x = aNumero(m[0]);
    if (x !== null && Math.abs(Math.abs(x) - Math.abs(n)) < 1e-9) return true;
  }
  return false;
}

/** "Número entero entre 2018 y 2050" → { entero, min, max, minEstricto, maxEstricto } */
function reglaNumero(detalle = '') {
  const r = { entero: /entero/i.test(detalle), min: -Infinity, max: Infinity, minEstricto: false };
  let m;
  if ((m = detalle.match(/entre\s+(-?[\d.]+)\s+y\s+(-?[\d.]+)/i))) {
    r.min = Number(m[1]);
    r.max = Number(m[2]);
  } else if ((m = detalle.match(/(≥|>|≤|<|=)\s*(-?[\d.]+)/))) {
    const n = Number(m[2]);
    if (m[1] === '≥') r.min = n;
    if (m[1] === '>') (r.min = n), (r.minEstricto = true);
    if (m[1] === '≤') r.max = n;
    if (m[1] === '<') r.max = n - 1e-9;
    if (m[1] === '=') r.min = r.max = n;
  }
  return r;
}

/**
 * Ajusta un valor a la regla del campo.
 * @returns {{ ok: true, valor: string|number } | { ok: false, motivo: string }}
 */
export function validar(campo, valor, cita = '') {
  if (valor === null || valor === undefined || String(valor).trim() === '') return { ok: false, motivo: 'vacío' };
  const v = campo.validacion;
  if (v?.tipo === 'lista') {
    const k = clave(valor);
    const exacto = v.valores.find((x) => clave(x) === k);
    if (exacto !== undefined) return { ok: true, valor: exacto };
    // "Si" por "Sí", "X" marcado como "x", "(1) Pozo propio" escrito como "Pozo propio"…
    const parecido = v.valores.filter((x) => clave(x).replace(/^\(\w+\)\s*/, '') === k.replace(/^\(\w+\)\s*/, ''));
    if (parecido.length === 1) return { ok: true, valor: parecido[0] };
    // Opción larga copiada del índice, donde va recortada con "…" (ver regla() en esquema.mjs): vale si
    // solo una opción empieza así.
    const recorte = /^(.*?)\s*(?:…|\.\.\.)$/.exec(String(valor).trim());
    if (recorte && recorte[1].length >= 10) {
      const p = clave(recorte[1]);
      const empiezan = v.valores.filter((x) => clave(x).startsWith(p));
      if (empiezan.length === 1) return { ok: true, valor: empiezan[0] };
    }
    return { ok: false, motivo: `no está en la lista (${v.valores.slice(0, 6).join(' | ')})` };
  }
  if (v?.tipo === 'numero') {
    const n = aNumero(valor);
    if (n === null) return { ok: false, motivo: 'no es un número' };
    // Monto que el documento da como porcentaje ("GG 10 %"): se guarda "10 %" y la propuesta lo convierte
    // en monto con la celda base de la ficha (ver enMonto en propuesta.mjs).
    if (campo.porcentajeDe && (/%/.test(String(valor)) || conSignoPorcentaje(n, cita))) {
      return n >= 0 && n <= 100 ? { ok: true, valor: `${n} %` } : { ok: false, motivo: 'porcentaje fuera de rango' };
    }
    const r = reglaNumero(v.detalle);
    if (r.entero && !Number.isInteger(n)) return { ok: false, motivo: `debe ser entero (${v.detalle})` };
    if (n < r.min || (r.minEstricto && n === r.min) || n > r.max) return { ok: false, motivo: `fuera de rango (${v.detalle})` };
    // Celda con formato de porcentaje: se guarda la fracción ("0.85 %" → 0.0085). Sin el signo, un número
    // mayor que 10 también es un porcentaje ("85" → 0.85); uno menor ya es la fracción o un índice ("1.12").
    // La IA a veces da el número sin el signo aunque el documento lo traiga ("-0,42 %" → -0.42): vale la cita.
    if (v.porcentaje && (/%/.test(String(valor)) || Math.abs(n) > 10 || conSignoPorcentaje(n, cita)))
      return { ok: true, valor: Math.round(n * 1e6) / 1e8 };
    return { ok: true, valor: n };
  }
  if (v?.tipo === 'fecha') {
    const f = fechaTexto(valor);
    return f ? { ok: true, valor: f } : { ok: false, motivo: 'no es una fecha completa (dd/mm/aaaa)' };
  }
  const texto = String(valor).trim();
  return { ok: true, valor: typeof valor === 'number' ? valor : texto.slice(0, 2000) };
}

/**
 * "5/8/2026", "05-08-2026" o "2026-08-05" → "05/08/2026" (se teclea así y Calc la guarda como fecha).
 * Si el documento solo da mes y año ("mayo de 2027"), se usa el día 1 del mes.
 */
function fechaTexto(v) {
  const s = String(v).trim();
  let m = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$/.exec(s);
  let d, mes, a;
  if (m) [, d, mes, a] = m;
  else if ((m = /^(\d{4})-(\d{1,2})-(\d{1,2})/.exec(s))) [, a, mes, d] = m;
  else {
    const mesAnio = leerInicio(s);
    if (!mesAnio) return null;
    [d, mes, a] = [1, mesAnio.mes, mesAnio.anio];
  }
  const f = new Date(Date.UTC(+a, +mes - 1, +d));
  if (f.getUTCMonth() !== +mes - 1 || f.getUTCDate() !== +d) return null;
  return `${String(d).padStart(2, '0')}/${String(mes).padStart(2, '0')}/${a}`;
}

/** "05/08/2026" o "2026-08-05" → número de serie de fecha de Excel (Calc guarda así las fechas). */
function serieFecha(v) {
  let m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(String(v).trim());
  let d, mes, a;
  if (m) [, d, mes, a] = m;
  else if ((m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(v).trim()))) [, a, mes, d] = m;
  else return null;
  return (Date.UTC(+a, +mes - 1, +d) - Date.UTC(1899, 11, 30)) / 86_400_000;
}

/** ¿Dos valores ya validados dicen lo mismo? */
export function iguales(a, b) {
  // Una fecha tecleada como texto queda guardada como número de serie.
  if (typeof a === 'number' && typeof b === 'string' && serieFecha(b) === a) return true;
  if (typeof b === 'number' && typeof a === 'string' && serieFecha(a) === b) return true;
  if (typeof a === 'number' || typeof b === 'number') {
    const x = aNumero(a);
    const y = aNumero(b);
    return x !== null && y !== null && Math.abs(x - y) < 1e-6;
  }
  return clave(a) === clave(b) || casiIgual(a, b);
}

/**
 * Textos que dicen lo mismo con otra forma, para no proponer reemplazar una celda por una variante sin
 * cambio real: solo difieren en la puntuación final ("…a 1,40 m" / "…a 1,40 m."), o uno es solo la cifra
 * del otro con su unidad o rótulo ("186.40" / "186.40 m", "2105.40" / "Área: 2105.40 m²").
 */
function casiIgual(a, b) {
  // Mismas cifras con otro formato (2,105.40 / 2105.40) y unidades m² / m2 cuentan como iguales. Los
  // códigos con ceros a la izquierda (00004500) se comparan tal cual.
  const cifras = (v) =>
    clave(v)
      .replace(/²/g, '2')
      .replace(/³/g, '3')
      .replace(/-?\d[\d.,]*\d|\d/g, (n) => (/^-?0\d/.test(n) ? n : String(aNumero(n) ?? n)));
  const sinCola = (v) => cifras(v).replace(/[\s.,;:]+$/, '');
  if (sinCola(a) === sinCola(b)) return true;
  const cifra = (x, y) => {
    if (!/^-?\d[\d.,\s]*$/.test(String(x).trim())) return false;
    const nums = String(y).match(/-?\d[\d.,]*\d|\d/g) ?? [];
    const resto = String(y).replace(/-?\d[\d.,]*\d|\d/g, '').replace(/[\s.,;:]/g, '');
    const n = aNumero(x);
    return nums.length === 1 && n !== null && aNumero(nums[0]) === n && resto.length > 0 && resto.length <= 12;
  };
  return cifra(a, b) || cifra(b, a);
}
