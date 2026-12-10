// Prueba de backend/xlsx-formulas.mjs: fórmulas que el formato oficial olvidó en alguna celda.
//   node pruebas/unidad/formulas.mjs
// Hojas armadas a mano (sin Excel) para los casos de la regla, y las fichas en blanco reales de todas las
// plantillas: lo que ya está corregido en ellas no debe volver a aparecer como hueco.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { libroDe } from '../../backend/xlsx-celdas.mjs';
import { huecosDeFormula, ponerFormulas } from '../../backend/xlsx-formulas.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const log = console.log;
console.log = () => {};
const registro = Registro.cargar(path.join(ROOT, 'conocimiento'));
console.log = log;

let ok = 0;
let mal = 0;
const igual = (nombre, a, b) => {
  const bien = JSON.stringify(a) === JSON.stringify(b);
  bien ? ok++ : mal++;
  log(`${bien ? '  ok ' : 'FALLA'} ${nombre}${bien ? '' : `\n        esperado ${JSON.stringify(b)}\n        obtenido ${JSON.stringify(a)}`}`);
};

/** Hoja de mentira: { "E2": "=E1*2", "B3": 5 } → el mapa que dan libroDe/abrirLibro. */
function hoja(celdas) {
  const m = new Map();
  const textos = new Map();
  Object.defineProperty(m, 'formulas', { value: new Set() });
  Object.defineProperty(m, 'formula', { value: (c) => textos.get(c) });
  for (const [c, v] of Object.entries(celdas)) {
    if (typeof v === 'string' && v.startsWith('=')) {
      m.formulas.add(c);
      textos.set(c, v.slice(1));
    } else m.set(c, v);
  }
  return m;
}
const celdas = (m) => huecosDeFormula(m).map((h) => `${h.celda}=${h.formula}`);

// Una fila de periodos (E..I) por cada tipo, como el 16.3 de la FTE EBR: la última no trae G e H.
const periodos = (fila, sin = []) =>
  Object.fromEntries(['E', 'F', 'G', 'H', 'I'].filter((c) => !sin.includes(c)).map((c) => [`${c}${fila}`, `=IFERROR(${c}${fila - 30}/$R${fila - 30}*$T${fila},"")`]));

log('\nreglas');
igual('el caso del 16.3: faltan dos periodos de una fila', celdas(hoja({ ...periodos(34), ...periodos(35), ...periodos(36, ['G', 'H']) })), [
  'G36=IFERROR(G6/$R6*$T36,"")',
  'H36=IFERROR(H6/$R6*$T36,"")',
]);
igual('la celda tiene un dato: no se toca', celdas(hoja({ ...periodos(34), ...periodos(35), ...periodos(36, ['G']), G36: 7 })), []);
igual('sin una fila vecina con la misma fórmula, no se adivina', celdas(hoja(periodos(36, ['G']))), []);
igual(
  'una columna que ninguna fila lleva (angosta o combinada) no es hueco',
  celdas(hoja({ ...periodos(34, ['G']), ...periodos(35, ['G']), ...periodos(36, ['G']) })),
  [],
);
igual(
  'una fórmula que no se mueve ($A$1) no dice qué va en medio',
  celdas(hoja({ E1: '=$A$1', I1: '=$A$1', E2: '=$A$1', F2: '=$A$1', G2: '=$A$1', H2: '=$A$1', I2: '=$A$1' })),
  [],
);
// Columna de una tabla: subtotales cada 4 filas y, al lado, una fórmula en cada fila (otra fórmula).
const tabla = {};
for (let f = 1; f <= 9; f++) tabla[`H${f}`] = `=IFERROR(G${f}/F${f},"")`;
tabla.I5 = '=SUM(I1:I4)';
tabla.I9 = '=SUM(I5:I8)';
igual('las filas de datos entre dos subtotales no son huecos', celdas(hoja(tabla)), []);
igual(
  'también en columna (la fórmula copiada hacia abajo)',
  celdas(hoja({ B1: '=A1*2', B2: '=A2*2', B4: '=A4*2', C1: '=B1*2', C2: '=B2*2', C3: '=B3*2', C4: '=B4*2' })),
  ['B3=A3*2'],
);

log('\nescritura');
// Un libro mínimo: la celda vacía con estilo, una celda que no está en el XML y una con un dato.
const libroMin = fs.readFileSync(path.join(ROOT, 'conocimiento/plantillas/fte-ebr/base.xlsx'));
const r = ponerFormulas(libroMin, [
  { hoja: 'FICHA', celda: 'I867', formula: 'IFERROR(I835/$R835*$T867,"")' }, // ya tiene la fórmula
  { hoja: 'FICHA', celda: 'C867', formula: '1+1' }, // tiene el rótulo «Intangibles»
  { hoja: 'FICHA', celda: 'E835', formula: '1000' }, // vacía (con estilo)
  { hoja: 'FICHA', celda: 'ZZ867', formula: '2+2' }, // no está en el XML
]);
igual('solo se escribe en celdas vacías', r.celdas, ['FICHA!E835', 'FICHA!ZZ867']);
const m = libroDe(r.buf).hoja('FICHA');
igual('la fórmula queda escrita y lo demás igual', [m.formula('E835'), m.formula('ZZ867'), m.formula('I867'), m.get('C867')?.trim().split(/\s+/)[0]], [
  '1000',
  '2+2',
  'IFERROR(I835/$R835*$T867,"")',
  'Intangibles',
]);

log('\nplantillas');
for (const p of registro.plantillas.values()) {
  if (!p.rutaBase) continue;
  const libro = libroDe(fs.readFileSync(p.rutaBase));
  const hojas = [p.manifiesto.hojaPrincipal, ...p.anexos.hojas.map((h) => h.hoja)];
  const campos = new Set(p.camposGuia.map((c) => `${c.hoja}!${c.celda}`));
  const pendientes = hojas.flatMap((h) => (libro.hoja(h) ? huecosDeFormula(libro.hoja(h)) : []).map((x) => `${h}!${x.celda}`)).filter((c) => campos.has(c));
  igual(`${p.id}: ningún campo es un hueco de fórmula (${p.formulasFaltantes.length} ya corregidos)`, pendientes, []);
  igual(
    `${p.id}: los corregidos ya no son campos`,
    p.formulasFaltantes.filter((f) => campos.has(`${f.hoja}!${f.celda}`)).length,
    0,
  );
}
igual('fte-ebr: el 16.3 tiene sus tres fórmulas', registro.get('fte-ebr')?.formulasFaltantes.map((f) => f.celda), ['I867', 'K867', 'L867']);

log(`\n${ok}/${ok + mal}`);
process.exit(mal ? 1 : 0);
