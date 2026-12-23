// Evaluador de fórmulas de Excel, chico y sin dependencias: lo justo para anticipar qué escribe una
// fórmula del formato si cambia una celda (IF, AND, OR, comparaciones, textos, sumas, redondeo,
// COUNTIF/SUMIF, VLOOKUP/INDEX/MATCH…).
// Si la fórmula usa algo que no conoce, lanza NoSoportada: el que llama dice "no se puede anticipar"
// en vez de adivinar.
//
//   evaluarFormula('IF(C6="X","IOARR","PI")', 'Sección A', (hoja, celda) => valor)

export class NoSoportada extends Error {}

const ERROR = Symbol('error'); // #N/A, #DIV/0!… dentro de la fórmula

/** Texto de la fórmula → tokens. */
function tokens(f) {
  const out = [];
  const s = f.replace(/^=/, '').replace(/_xlfn\.|_xlws\./g, '');
  let i = 0;
  const ref = /^(?:(?:'((?:[^']|'')+)'|([A-Za-z_][\w.]*))!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?(?![\w(])/;
  while (i < s.length) {
    const ch = s[i];
    if (/\s/.test(ch)) {
      i++;
      continue;
    }
    if (ch === '"') {
      let j = i + 1;
      let txt = '';
      for (; j < s.length; j++) {
        if (s[j] === '"') {
          if (s[j + 1] === '"') {
            txt += '"';
            j++;
          } else break;
        } else txt += s[j];
      }
      out.push({ t: 'txt', v: txt });
      i = j + 1;
      continue;
    }
    const resto = s.slice(i);
    const m = ref.exec(resto);
    if (m) {
      const hoja = m[1]?.replace(/''/g, "'") ?? m[2] ?? null;
      out.push(m[5] ? { t: 'rango', hoja, a: `${m[3]}${m[4]}`, b: `${m[5]}${m[6]}` } : { t: 'ref', hoja, celda: `${m[3]}${m[4]}` });
      i += m[0].length;
      continue;
    }
    const num = /^\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(resto);
    if (num) {
      out.push({ t: 'num', v: Number(num[0]) });
      i += num[0].length;
      continue;
    }
    const fn = /^([A-Za-z_][\w.]*)\s*\(/.exec(resto);
    if (fn) {
      out.push({ t: 'fn', v: fn[1].toUpperCase() });
      i += fn[0].length;
      continue;
    }
    const bool = /^(TRUE|FALSE|VERDADERO|FALSO)(?![\w(])/i.exec(resto);
    if (bool) {
      out.push({ t: 'bool', v: /^(TRUE|VERDADERO)$/i.test(bool[1]) });
      i += bool[0].length;
      continue;
    }
    const err = /^#(?:N\/A|DIV\/0!|VALUE!|REF!|NAME\?|NUM!|NULL!)/.exec(resto);
    if (err) {
      out.push({ t: 'err' });
      i += err[0].length;
      continue;
    }
    const op = /^(<>|<=|>=|[-+*/^&=<>%(),;])/.exec(resto);
    if (op) {
      out.push({ t: 'op', v: op[1] === ';' ? ',' : op[1] });
      i += op[1].length;
      continue;
    }
    throw new NoSoportada(`no se entiende «${resto.slice(0, 20)}»`);
  }
  return out;
}

/** Tokens → árbol. Precedencia de Excel: comparación < & < + - < * / < ^ < signo < %. */
function arbol(toks) {
  let i = 0;
  const ver = () => toks[i];
  const es = (v) => toks[i]?.t === 'op' && toks[i].v === v;
  const tomar = (v) => {
    if (!es(v)) throw new NoSoportada(`se esperaba «${v}»`);
    i++;
  };
  const binario = (siguiente, ops) => () => {
    let izq = siguiente();
    while (toks[i]?.t === 'op' && ops.includes(toks[i].v)) {
      const op = toks[i++].v;
      izq = { k: 'bin', op, izq, der: siguiente() };
    }
    return izq;
  };
  const primario = () => {
    const tk = toks[i++];
    if (!tk) throw new NoSoportada('fórmula incompleta');
    if (tk.t === 'num' || tk.t === 'txt' || tk.t === 'bool') return { k: 'val', v: tk.v };
    if (tk.t === 'err') return { k: 'val', v: ERROR };
    if (tk.t === 'ref') return { k: 'ref', hoja: tk.hoja, celda: tk.celda };
    if (tk.t === 'rango') return { k: 'rango', hoja: tk.hoja, a: tk.a, b: tk.b };
    if (tk.t === 'fn') {
      const args = [];
      if (!es(')')) {
        for (;;) {
          args.push(es(',') || es(')') ? { k: 'val', v: null } : comparacion());
          if (es(',')) {
            i++;
            continue;
          }
          break;
        }
      }
      tomar(')');
      return { k: 'fn', fn: tk.v, args };
    }
    if (tk.t === 'op' && tk.v === '(') {
      const e = comparacion();
      tomar(')');
      return e;
    }
    throw new NoSoportada(`no se esperaba «${tk.v ?? tk.t}»`);
  };
  const porciento = () => {
    let e = primario();
    while (es('%')) {
      i++;
      e = { k: 'bin', op: '/', izq: e, der: { k: 'val', v: 100 } };
    }
    return e;
  };
  const signo = () => {
    if (es('-') || es('+')) {
      const op = toks[i++].v;
      const e = signo();
      return op === '-' ? { k: 'neg', e } : e;
    }
    return porciento();
  };
  const potencia = binario(signo, ['^']);
  const producto = binario(potencia, ['*', '/']);
  const suma = binario(producto, ['+', '-']);
  const concat = binario(suma, ['&']);
  const comparacion = binario(concat, ['=', '<>', '<', '>', '<=', '>=']);
  const e = comparacion();
  if (i < toks.length) throw new NoSoportada(`sobra «${ver().v ?? ver().t}»`);
  return e;
}

/** Árbol de una fórmula ({ k: 'ref' | 'rango' | 'val' | 'neg' | 'bin' | 'fn', … }). Lanza NoSoportada. */
export const analizar = (f) => arbol(tokens(f));

const colNum = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const colLetras = (n) => {
  let s = '';
  for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + ((n - 1) % 26)) + s;
  return s;
};
const MAX_RANGO = 60000;

const partes = (celda) => {
  const [, c, f] = /^([A-Z]+)(\d+)$/.exec(celda);
  return [colNum(c), Number(f)];
};

/** Celdas de un rango, por filas: [["A1","B1"],["A2","B2"]]. */
function rejilla(a, b) {
  const [[ca, fa], [cb, fb]] = [partes(a), partes(b)];
  const [x1, x2] = [ca, cb].sort((p, q) => p - q);
  const [y1, y2] = [fa, fb].sort((p, q) => p - q);
  if ((x2 - x1 + 1) * (y2 - y1 + 1) > MAX_RANGO) throw new NoSoportada('rango demasiado grande');
  const out = [];
  for (let r = y1; r <= y2; r++) {
    const fila = [];
    for (let c = x1; c <= x2; c++) fila.push(`${colLetras(c)}${r}`);
    out.push(fila);
  }
  return out;
}
export const celdasDe = (a, b) => rejilla(a, b).flat();

const vacio = (v) => v === undefined || v === null || v === '';
const aNumero = (v) => {
  if (v === ERROR) return ERROR;
  if (typeof v === 'number') return v;
  if (typeof v === 'boolean') return v ? 1 : 0;
  if (vacio(v)) return 0;
  const n = Number(String(v).replace(',', '.'));
  return Number.isFinite(n) ? n : ERROR;
};
const aTexto = (v) => (v === ERROR ? ERROR : vacio(v) ? '' : typeof v === 'boolean' ? (v ? 'VERDADERO' : 'FALSO') : String(v));
const aBool = (v) => (v === ERROR ? ERROR : typeof v === 'boolean' ? v : typeof v === 'number' ? v !== 0 : vacio(v) ? false : /^(true|verdadero)$/i.test(String(v)) ? true : /^(false|falso)$/i.test(String(v)) ? false : ERROR);

/** Comparación como la de Excel: textos sin distinguir mayúsculas; una celda vacía vale "" o 0. */
function comparar(a, b, op) {
  if (a === ERROR || b === ERROR) return ERROR;
  if (vacio(a)) a = typeof b === 'number' ? 0 : typeof b === 'boolean' ? false : '';
  if (vacio(b)) b = typeof a === 'number' ? 0 : typeof a === 'boolean' ? false : '';
  let r;
  if (typeof a === 'number' && typeof b === 'number') r = a < b ? -1 : a > b ? 1 : 0;
  else if (typeof a === typeof b) {
    const x = String(a).toLowerCase();
    const y = String(b).toLowerCase();
    r = x < y ? -1 : x > y ? 1 : 0;
  } else r = typeof a === 'number' ? -1 : typeof b === 'number' ? 1 : typeof a === 'string' ? -1 : 1; // número < texto < lógico
  return { '=': r === 0, '<>': r !== 0, '<': r < 0, '>': r > 0, '<=': r <= 0, '>=': r >= 0 }[op];
}

const redondear = (x, n, modo = Math.round) => {
  const p = 10 ** n;
  return (Math.sign(x) * modo(+(Math.abs(x) * p).toFixed(9))) / p;
};

/**
 * Criterio de COUNTIF/SUMIF/MATCH… → función que dice si un valor lo cumple: 5, ">0", "<>", "=texto",
 * "tex*" (comodines * y ?, ~ para escaparlos). Textos sin distinguir mayúsculas.
 */
function criterio(c) {
  if (c === ERROR) return () => false;
  let op = '=';
  let rhs = c;
  if (typeof c === 'string') {
    const m = /^(<>|<=|>=|=|<|>)?([\s\S]*)$/.exec(c);
    op = m[1] ?? '=';
    rhs = m[2];
    if (rhs.trim() !== '' && Number.isFinite(Number(rhs))) rhs = Number(rhs);
  }
  if (vacio(rhs)) return op === '<>' ? (v) => !vacio(v) : (v) => vacio(v);
  if (typeof rhs === 'number')
    return (v) => {
      if (vacio(v) || typeof v === 'boolean') return false;
      const x = typeof v === 'number' ? v : Number(v);
      return Number.isFinite(x) ? comparar(x, rhs, op) : op === '<>';
    };
  if (typeof rhs === 'boolean') return (v) => (typeof v === 'boolean' ? comparar(v, rhs, op) : op === '<>');
  if (op === '=' || op === '<>') {
    const patron = rhs.replace(/~([*?~])|([*?])|[.+^${}()|[\]\\/]/g, (m, esc, w) => (esc ? `\\${esc}` : w === '*' ? '[\\s\\S]*' : w === '?' ? '[\\s\\S]' : `\\${m}`));
    const re = new RegExp(`^${patron}$`, 'i');
    return (v) => (typeof v === 'string' && re.test(v)) === (op === '=');
  }
  return (v) => typeof v === 'string' && !vacio(v) && comparar(v, rhs, op);
}

/**
 * Posición de `x` en `vals` como VLOOKUP/MATCH: tipo 0 exacta (con comodines en textos), 1 la mayor que
 * no pasa de x (lista ascendente), -1 la menor que no baja de x (lista descendente). -1 si no hay.
 */
function buscar(x, vals, tipo) {
  if (tipo === 0) {
    const p = typeof x === 'string' ? criterio(`=${x}`) : (v) => typeof v === typeof x && v === x;
    return vals.findIndex((v) => p(v));
  }
  let hallado = -1;
  for (const [i, v] of vals.entries()) {
    if (vacio(v) || typeof v !== typeof x) continue;
    if (comparar(v, x, tipo > 0 ? '<=' : '>=')) hallado = i;
    else break;
  }
  return hallado;
}

/**
 * Valor de una fórmula. `valor(hoja, celda)` da el valor de cada celda que lee (ya calculado si es otra
 * fórmula). Devuelve número, texto, lógico o null (error de Excel). Lanza NoSoportada si no la entiende.
 * `traza(hoja, celda, rol)`, si se da, recibe cada celda que se lee: rol 'valor' si entra en el resultado
 * (en un IF solo la rama que se toma, en un SUMIF solo las filas que cumplen, en un BUSCARV la celda que
 * devuelve) o 'criterio' si solo se usa para buscar o elegir (la columna del criterio, la de búsqueda).
 */
export function evaluarFormula(f, hoja, valor, traza = null) {
  const e = arbol(tokens(f));
  let rol = 'valor';
  const leer = (h, c) => {
    traza?.(h ?? hoja, c, rol);
    return valor(h ?? hoja, c);
  };
  const comoCriterio = (fn) => {
    const antes = rol;
    rol = 'criterio';
    try {
      return fn();
    } finally {
      rol = antes;
    }
  };
  const lista = (n) => (n.k === 'rango' ? celdasDe(n.a, n.b).map((c) => leer(n.hoja, c)) : [ev(n)]);
  const todos = (args) => args.flatMap(lista);
  /** Valores de un rango por filas; con `forma`, del mismo tamaño que ella desde su esquina (SUMIF…). */
  const celdasArea = (n, forma = null) => {
    if (n?.k !== 'rango' && n?.k !== 'ref') throw new NoSoportada('se esperaba un rango');
    const [a, b] = n.k === 'ref' ? [n.celda, n.celda] : [n.a, n.b];
    const g = rejilla(a, b);
    if (!forma) return g;
    const [c, f] = partes(g[0][0]);
    return rejilla(g[0][0], `${colLetras(c + forma[0].length - 1)}${f + forma.length - 1}`);
  };
  const area = (n, forma = null) => celdasArea(n, forma).map((fila) => fila.map((c) => leer(n.hoja, c)));
  const nums = (vals) => vals.filter((v) => typeof v === 'number');
  /** Índices (en el rango aplanado) que cumplen todos los pares rango/criterio de COUNTIFS/SUMIFS. */
  const cumplen = (pares, forma) => {
    const conds = [];
    for (let k = 0; k + 1 < pares.length; k += 2) conds.push([comoCriterio(() => area(pares[k], forma).flat()), criterio(ev(pares[k + 1]))]);
    if (!conds.length) throw new NoSoportada('faltan criterios');
    return conds[0][0].map((_, i) => i).filter((i) => conds.every(([vals, p]) => p(vals[i])));
  };
  const promedio = (vals) => (vals.length ? vals.reduce((s, x) => s + x, 0) / vals.length : ERROR);

  function ev(n) {
    switch (n.k) {
      case 'val':
        return n.v;
      case 'ref':
        return leer(n.hoja, n.celda);
      case 'rango':
        throw new NoSoportada('rango fuera de una función');
      case 'neg': {
        const x = aNumero(ev(n.e));
        return x === ERROR ? ERROR : -x;
      }
      case 'bin': {
        const a = ev(n.izq);
        const b = ev(n.der);
        if (n.op === '&') {
          const [x, y] = [aTexto(a), aTexto(b)];
          return x === ERROR || y === ERROR ? ERROR : x + y;
        }
        if (['=', '<>', '<', '>', '<=', '>='].includes(n.op)) return comparar(a, b, n.op);
        const [x, y] = [aNumero(a), aNumero(b)];
        if (x === ERROR || y === ERROR) return ERROR;
        if (n.op === '/' && y === 0) return ERROR;
        return { '+': x + y, '-': x - y, '*': x * y, '/': x / y, '^': x ** y }[n.op];
      }
      case 'fn':
        return funcion(n.fn, n.args);
    }
    throw new NoSoportada('nodo desconocido');
  }

  function funcion(fn, args) {
    const arg = (k) => (args[k] ? ev(args[k]) : null);
    switch (fn) {
      case 'IF':
      case 'SI': {
        const c = aBool(arg(0));
        if (c === ERROR) return ERROR;
        if (c) return args[1] ? ev(args[1]) : true;
        return args[2] ? ev(args[2]) : false;
      }
      case 'AND':
      case 'Y':
      case 'OR':
      case 'O': {
        const vals = todos(args).filter((v) => !vacio(v)).map(aBool);
        if (vals.includes(ERROR)) return ERROR;
        return fn === 'AND' || fn === 'Y' ? vals.every(Boolean) : vals.some(Boolean);
      }
      case 'NOT':
      case 'NO': {
        const c = aBool(arg(0));
        return c === ERROR ? ERROR : !c;
      }
      case 'IFERROR':
      case 'SI.ERROR': {
        const v = arg(0);
        return v === ERROR ? arg(1) : v;
      }
      case 'IFNA':
      case 'SI.ND': {
        const v = arg(0);
        return v === ERROR ? arg(1) : v;
      }
      case 'ISBLANK':
      case 'ESBLANCO':
        return vacio(arg(0));
      case 'ISERROR':
      case 'ESERROR':
        return arg(0) === ERROR;
      case 'ISNUMBER':
      case 'ESNUMERO':
        return typeof arg(0) === 'number';
      case 'SUM':
      case 'SUMA': {
        let t = 0;
        for (const v of todos(args)) {
          if (v === ERROR) return ERROR;
          if (typeof v === 'number') t += v;
        }
        return t;
      }
      case 'MAX':
      case 'MIN': {
        const nums = todos(args).filter((v) => typeof v === 'number');
        if (!nums.length) return 0;
        return fn === 'MAX' ? Math.max(...nums) : Math.min(...nums);
      }
      case 'ABS': {
        const x = aNumero(arg(0));
        return x === ERROR ? ERROR : Math.abs(x);
      }
      case 'ROUND':
      case 'REDONDEAR': {
        const [x, d] = [aNumero(arg(0)), aNumero(arg(1))];
        return x === ERROR || d === ERROR ? ERROR : redondear(x, d);
      }
      case 'COUNTA':
      case 'CONTARA':
        return todos(args).filter((v) => !vacio(v)).length;
      case 'COUNT':
      case 'CONTAR':
        return todos(args).filter((v) => typeof v === 'number').length;
      case 'LEN':
      case 'LARGO': {
        const t = aTexto(arg(0));
        return t === ERROR ? ERROR : t.length;
      }
      case 'TRIM':
      case 'ESPACIOS': {
        const t = aTexto(arg(0));
        return t === ERROR ? ERROR : t.trim().replace(/\s+/g, ' ');
      }
      case 'VALUE':
      case 'VALOR':
        return aNumero(arg(0));
      case 'FIND':
      case 'ENCONTRAR': {
        const [que, t, desde] = [aTexto(arg(0)), aTexto(arg(1)), args[2] ? aNumero(arg(2)) : 1];
        if ([que, t, desde].includes(ERROR) || desde < 1) return ERROR;
        const i = t.indexOf(que, desde - 1);
        return i < 0 ? ERROR : i + 1;
      }
      case 'LEFT':
      case 'IZQUIERDA': {
        const [t, n] = [aTexto(arg(0)), args[1] ? aNumero(arg(1)) : 1];
        return t === ERROR || n === ERROR || n < 0 ? ERROR : t.slice(0, n);
      }
      case 'MID':
      case 'EXTRAE': {
        const [t, i, n] = [aTexto(arg(0)), aNumero(arg(1)), aNumero(arg(2))];
        return [t, i, n].includes(ERROR) || i < 1 || n < 0 ? ERROR : t.slice(i - 1, i - 1 + n);
      }
      case 'UPPER':
      case 'MAYUSC': {
        const t = aTexto(arg(0));
        return t === ERROR ? ERROR : t.toUpperCase();
      }
      case 'LOWER':
      case 'MINUSC': {
        const t = aTexto(arg(0));
        return t === ERROR ? ERROR : t.toLowerCase();
      }
      case 'CONCATENATE':
      case 'CONCATENAR':
      case 'CONCAT': {
        const ts = todos(args).map(aTexto);
        return ts.includes(ERROR) ? ERROR : ts.join('');
      }
      case 'TRUE':
      case 'VERDADERO':
        return true;
      case 'FALSE':
      case 'FALSO':
        return false;
      case 'ROUNDUP':
      case 'REDONDEAR.MAS':
      case 'ROUNDDOWN':
      case 'REDONDEAR.MENOS':
      case 'TRUNC':
      case 'TRUNCAR': {
        const [x, d] = [aNumero(arg(0)), args[1] ? aNumero(arg(1)) : 0];
        if (x === ERROR || d === ERROR) return ERROR;
        return redondear(x, d, fn === 'ROUNDUP' || fn === 'REDONDEAR.MAS' ? Math.ceil : Math.floor);
      }
      case 'INT':
      case 'ENTERO': {
        const x = aNumero(arg(0));
        return x === ERROR ? ERROR : Math.floor(x);
      }
      case 'MOD':
      case 'RESIDUO': {
        const [x, y] = [aNumero(arg(0)), aNumero(arg(1))];
        if (x === ERROR || y === ERROR || y === 0) return ERROR;
        return x - y * Math.floor(x / y);
      }
      case 'AVERAGE':
      case 'PROMEDIO': {
        const vals = todos(args);
        return vals.includes(ERROR) ? ERROR : promedio(nums(vals));
      }
      case 'COUNTBLANK':
      case 'CONTAR.BLANCO':
        return todos(args).filter(vacio).length;
      case 'COUNTIF':
      case 'CONTAR.SI': {
        const p = criterio(arg(1));
        return comoCriterio(() => area(args[0]).flat()).filter(p).length;
      }
      case 'COUNTIFS':
      case 'CONTAR.SI.CONJUNTO':
        return cumplen(args, celdasArea(args[0])).length;
      case 'SUMIF':
      case 'SUMAR.SI':
      case 'AVERAGEIF':
      case 'PROMEDIO.SI': {
        const rango = comoCriterio(() => area(args[0]));
        const p = criterio(arg(1));
        // Solo se leen los valores de las filas que cumplen (las tablas suelen ser grandes).
        const suma = args[2] ?? args[0];
        const celdas = celdasArea(suma, args[2] ? rango : null).flat();
        const elegidos = rango.flat().flatMap((v, i) => (p(v) ? [leer(suma.hoja, celdas[i])] : []));
        if (elegidos.includes(ERROR)) return ERROR;
        const n = nums(elegidos);
        return fn === 'SUMIF' || fn === 'SUMAR.SI' ? n.reduce((s, x) => s + x, 0) : promedio(n);
      }
      case 'SUMIFS':
      case 'SUMAR.SI.CONJUNTO': {
        const forma = celdasArea(args[0]);
        const plana = forma.flat();
        const elegidos = cumplen(args.slice(1), forma).map((i) => leer(args[0].hoja, plana[i]));
        return elegidos.includes(ERROR) ? ERROR : nums(elegidos).reduce((s, x) => s + x, 0);
      }
      case 'VLOOKUP':
      case 'BUSCARV':
      case 'HLOOKUP':
      case 'BUSCARH': {
        const x = arg(0);
        if (x === ERROR || vacio(x)) return ERROR;
        // Solo se leen la columna donde se busca y la celda que se devuelve (las tablas suelen ser grandes).
        let tabla = celdasArea(args[1]);
        if (fn === 'HLOOKUP' || fn === 'BUSCARH') tabla = tabla[0].map((_, c) => tabla.map((fila) => fila[c]));
        const k = aNumero(arg(2));
        if (k === ERROR || k < 1 || k > tabla[0].length) return ERROR;
        const exacta = args[3] ? aBool(arg(3)) === false : false;
        const i = buscar(x, comoCriterio(() => tabla.map((fila) => leer(args[1].hoja, fila[0]))), exacta ? 0 : 1);
        if (i < 0) return ERROR;
        const v = leer(args[1].hoja, tabla[i][Math.trunc(k) - 1]);
        return vacio(v) ? 0 : v;
      }
      case 'MATCH':
      case 'COINCIDIR': {
        const x = arg(0);
        if (x === ERROR || vacio(x)) return ERROR;
        const tipo = args[2] ? aNumero(arg(2)) : 1;
        if (tipo === ERROR) return ERROR;
        const i = buscar(x, comoCriterio(() => area(args[1]).flat()), Math.sign(tipo));
        return i < 0 ? ERROR : i + 1;
      }
      case 'INDEX':
      case 'INDICE': {
        // Solo se lee la celda elegida.
        const tabla = celdasArea(args[0]);
        let [f, c] = [aNumero(arg(1)), args[2] ? aNumero(arg(2)) : 1];
        if (f === ERROR || c === ERROR) return ERROR;
        if (!args[2] && tabla.length === 1) [f, c] = [1, f];
        if (f < 1 || c < 1) throw new NoSoportada('INDEX de una fila o columna entera');
        const elegida = tabla[Math.trunc(f) - 1]?.[Math.trunc(c) - 1];
        if (elegida === undefined) return ERROR;
        const v = leer(args[0].hoja, elegida);
        return vacio(v) ? 0 : v;
      }
      case 'SUBTOTAL':
      case 'SUBTOTALES': {
        const cod = aNumero(arg(0));
        const nombre = { 1: 'AVERAGE', 2: 'COUNT', 3: 'COUNTA', 4: 'MAX', 5: 'MIN', 9: 'SUM' }[cod % 100];
        if (!nombre) throw new NoSoportada(`SUBTOTAL ${cod}`);
        return funcion(nombre, args.slice(1));
      }
      case 'NPV':
      case 'VNA': {
        const r = aNumero(arg(0));
        const vals = todos(args.slice(1));
        if (r === ERROR || vals.includes(ERROR)) return ERROR;
        return nums(vals).reduce((s, v, i) => s + v / (1 + r) ** (i + 1), 0);
      }
      case 'PMT':
      case 'PAGO': {
        const [r, n, pv, fv, tipo] = [arg(0), arg(1), arg(2), args[3] ? arg(3) : 0, args[4] ? arg(4) : 0].map(aNumero);
        if ([r, n, pv, fv, tipo].includes(ERROR) || n === 0) return ERROR;
        if (r === 0) return -(pv + fv) / n;
        const q = (1 + r) ** n;
        return (-r * (fv + pv * q)) / ((1 + r * (tipo ? 1 : 0)) * (q - 1));
      }
      case 'ROW':
      case 'FILA':
      case 'COLUMN':
      case 'COLUMNA': {
        const n = args[0];
        if (n?.k !== 'ref' && n?.k !== 'rango') throw new NoSoportada(`${fn} sin referencia`);
        const [c, f] = partes(n.k === 'ref' ? n.celda : n.a);
        return fn === 'ROW' || fn === 'FILA' ? f : c;
      }
    }
    throw new NoSoportada(`función ${fn}`);
  }

  const r = ev(e);
  return r === ERROR ? null : r;
}
