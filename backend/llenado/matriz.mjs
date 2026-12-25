// Matriz «servicio × establecimiento» cuyas columnas son códigos que la ficha pone en otras celdas
// (plantilla.json → llenado.matrices). El documento trae el cuadro con un establecimiento por columna
// («Hospital San José (00003414) | CSMC Nuevo Horizonte (00027199) | …»), pero qué columna de la ficha le toca a
// cada uno depende de otro cuadro, que suele estar en otro archivo: la IA, que lee un archivo a la vez, no puede
// saberlo. Aquí se resuelve por código, con el código que la ficha propone para cada columna.
import { clave } from './valores.mjs';

const plana = (x) => clave(String(x ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').trim();
const celdasDe = (l) => (l.includes('\t') ? l.split('\t') : l.includes('|') ? l.split('|') : []).map((x) => x.trim());
const MARCA = /^(?:x|s[ií]|✓|✔|✗|✘)$/i;
const VACIA = /^(?:|-|–|—|no|n\/a)$/i;

/** Cuadros del texto cuyo encabezado tiene 2 o más códigos de `digitos` cifras, cada uno en su columna. */
export function cuadrosPorCodigo(texto, digitos = 8) {
  const re = new RegExp(`(?<!\\d)\\d{${digitos}}(?!\\d)`, 'g');
  const cuadros = [];
  let cuadro = null;
  let pagina = null;
  for (const linea of String(texto ?? '').split(/\r?\n/)) {
    const p = linea.match(/^--- Página (\d+) ---$/);
    if (p) pagina = Number(p[1]);
    const celdas = celdasDe(linea);
    const codigos = celdas.map((c) => c.match(re) ?? []);
    // Un encabezado: su primera celda es el rótulo y cada una de las demás trae a lo más un código.
    if (codigos.length > 2 && !codigos[0].length && codigos.every((c) => c.length <= 1) && codigos.filter((c) => c.length).length >= 2) {
      cuadro = { codigos: codigos.map((c) => c[0] ?? null), filas: [], pagina };
      cuadros.push(cuadro);
      continue;
    }
    if (!cuadro) continue;
    const n = cuadro.codigos.length;
    const resto = celdas.slice(1);
    const esFila = celdas.length >= 2 && celdas.length <= n && plana(celdas[0]) && resto.every((c) => MARCA.test(c) || VACIA.test(c));
    if (!esFila) {
      if (linea.trim()) cuadro = null;
      continue;
    }
    // Una hoja de cálculo no escribe las celdas vacías del final; en un PDF, una fila con menos celdas que el
    // encabezado perdió las vacías y no se sabe de qué columna es cada marca.
    if (celdas.length < n && !linea.includes('\t')) continue;
    cuadro.filas.push({ rotulo: plana(celdas[0]), marcas: resto.map((c) => MARCA.test(c)), cita: linea.trim(), pagina });
  }
  return cuadros.filter((c) => c.filas.length);
}

/**
 * Marcas de un archivo para las matrices de la ficha.
 * @param {(id: string) => any} codigoDe  código que la ficha propone (o ya tiene) en una celda
 * @returns {{ datos: Array<{campo: string, valor: string, cita: string, pagina: number|null}>, cubiertos: Set<string> }}
 *   `cubiertos`: casillas de las filas que el cuadro responde; lo que la IA marcó ahí desde este archivo no vale.
 */
export function marcasPorCodigo(esquema, texto, codigoDe) {
  const datos = [];
  const cubiertos = new Set();
  for (const m of esquema.matrices ?? []) {
    const digitos = m.digitos ?? 8;
    const cuadros = cuadrosPorCodigo(texto, digitos);
    if (!cuadros.length) continue;
    const columnas = Object.entries(m.columnas).map(([col, celda]) => [col, String(codigoDe(celda) ?? '').trim().padStart(digitos, '0')]);
    if (!columnas.some(([, codigo]) => /[1-9]/.test(codigo))) continue; // aún no se sabe quién es cada columna
    const filas = new Map(); // rótulo → columna → campo
    for (const c of esquema.porId.values()) {
      if (c.hoja !== m.hoja || c.fila < m.filas[0] || c.fila > m.filas[1]) continue;
      const col = c.celda.replace(/\d+$/, '');
      if (!(col in m.columnas)) continue;
      const r = plana(String(c.fila_texto || c.etiqueta).split(':').at(-1));
      if (!filas.has(r)) filas.set(r, new Map());
      filas.get(r).set(col, c);
    }
    for (const cuadro of cuadros) {
      for (const f of cuadro.filas) {
        const destino = filas.get(f.rotulo);
        if (!destino) continue;
        for (const [col, codigo] of columnas) {
          const campo = destino.get(col);
          if (!campo) continue;
          cubiertos.add(campo.id);
          const k = cuadro.codigos.indexOf(codigo);
          if (k > 0 && f.marcas[k - 1]) datos.push({ campo: campo.id, valor: 'X', cita: f.cita, pagina: f.pagina });
        }
      }
    }
  }
  return { datos, cubiertos };
}
