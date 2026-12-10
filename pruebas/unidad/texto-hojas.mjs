// Pruebas del paso de hoja de cálculo (HTML de Collabora) a texto: una línea por fila.
// Uso: node pruebas/unidad/texto-hojas.mjs
import assert from 'node:assert/strict';
import { htmlATexto } from '../../backend/adjuntos.mjs';

let ok = 0;
const prueba = (nombre, fn) => {
  try {
    fn();
    ok++;
    console.log(`  ok  ${nombre}`);
  } catch (e) {
    console.log(`  MAL ${nombre}\n      ${e.message.split('\n').join('\n      ')}`);
    process.exitCode = 1;
  }
};

// Así lo entrega Collabora: saltos de línea y sangrías entre las celdas, valores dentro de <font>.
const html = `<html><body>
<h1>Sheet 1: Población</h1>
<table cellspacing="0" border="0">
\t<tr>
\t\t<td height="20" align="left"><font color="#000000">RENIPRESS</font></td>
\t\t<td align="left"><font color="#000000">Establecimiento</font></td>
\t\t<td colspan=2 align="center"><b>Edades</b></td>
\t\t<td align="left">TOTAL</td>
\t</tr>
\t<tr>
\t\t<td align="left" sdnum="1033;0;@"><font color="#000000">00004495</font></td>
\t\t<td align="left"><font color="#000000">Puesto de Salud Huagal</font></td>
\t\t<td align="right" sdval="20">20</td>
\t\t<td align="right" sdval="21">21</td>
\t\t<td align="right" sdval="41">41</td>
\t</tr>
\t<tr>
\t\t<td align="left">Nota:<br>línea 2 &amp; más</td>
\t\t<td></td>
\t\t<td></td>
\t</tr>
</table>
<h1>Sheet 2: Otra</h1>
<p>Texto &quot;suelto&quot; &lt;fuera&gt; de tabla</p>
</body></html>`;

const t = htmlATexto(html);
const lineas = t.split('\n');

prueba('cada fila de la tabla en una sola línea', () => {
  assert.ok(lineas.includes('00004495\tPuesto de Salud Huagal\t20\t21\t41'), t);
});
prueba('una celda combinada deja los tabuladores de las columnas que ocupa', () => {
  assert.ok(lineas.includes('RENIPRESS\tEstablecimiento\tEdades\t\tTOTAL'), t);
});
prueba('un salto dentro de una celda no parte la fila; las entidades se decodifican', () => {
  assert.ok(lineas.includes('Nota: línea 2 & más'), t);
});
prueba('los ceros a la izquierda se conservan (es texto)', () => assert.match(t, /\b00004495\b/));
prueba('cada hoja con su título', () => {
  assert.ok(lineas.includes('## Sheet 1: Población') && lineas.includes('## Sheet 2: Otra'), t);
});
prueba('texto fuera de tablas en su propia línea', () => {
  assert.ok(lineas.includes('Texto "suelto" <fuera> de tabla'), t);
});
prueba('sin líneas que sean solo tabuladores ni espacios al final', () => {
  assert.ok(lineas.every((l) => !/^\t+$/.test(l) && !/[ \t]$/.test(l)), JSON.stringify(lineas));
});

console.log(`\n${ok} de 7 pruebas bien`);
