// Texto de los PDF: tablas con bordes, celdas de varios renglones y casillas vacías. Sin IA ni red.
// Uso: node pruebas/unidad/pdf.mjs
import path from 'node:path';
import { textoPdf } from '../../backend/pdf-texto.mjs';
import { cuadrosPorCodigo } from '../../backend/llenado/matriz.mjs';

const casos = path.join(import.meta.dirname, '..');
let bien = 0;
let total = 0;
const igual = (nombre, real, esperado) => {
  total++;
  const ok = JSON.stringify(real) === JSON.stringify(esperado);
  if (ok) bien++;
  console.log(`  ${ok ? 'ok ' : 'MAL'} ${nombre}${ok ? '' : `\n      real     ${JSON.stringify(real)}\n      esperado ${JSON.stringify(esperado)}`}`);
};
const lineas = async (ruta) => (await textoPdf(path.join(casos, ruta))).texto.split('\n');

const red = await lineas('fte-salud-mental/caso-sunampe/02_Red_y_Referencias.pdf');
igual('encabezado con «Medicina general» en dos renglones', red.find((l) => l.startsWith('Origen')), 'Origen | Destino | Tiempo | Distancia | Medicina general | Psiquiatría | Psicología | Laboratorio | Hospitalización psiquiátrica | Emergencia');
igual('celdas de varios renglones y casillas vacías en su columna', red.find((l) => l.includes('Regional de Ica (00003358) |')), 'CSMC Nuevo Horizonte (00027199) | Hospital Regional de Ica (00003358) | 90 min | 102 km |  | X |  |  | X | ');

const cartera = await lineas('fte-salud-mental/caso-huanta/04_Perfil_Epidemiologico_y_Cartera.pdf');
const [cuadro] = cuadrosPorCodigo(cartera.join('\n'));
igual('matriz: un establecimiento por columna', cuadro.codigos, [null, '00003655', '00026014', '00027666', '00003658', '00003659', '00003660']);
igual('matriz: marcas de una fila', cuadro.filas.find((f) => f.rotulo === 'control prenatal').marcas, [false, false, true, true, false, false]);

console.log(`${bien}/${total}`);
process.exit(bien === total ? 0 : 1);
