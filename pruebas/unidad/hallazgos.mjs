// Prueba de backend/llenado/hallazgos.mjs: qué deja una búsqueda dirigida, según la propuesta de llenado.
//   node pruebas/unidad/hallazgos.mjs
// Usa las plantillas reales (todas las de conocimiento/plantillas) con propuestas armadas a mano, así no
// depende de un Excel ni de la IA. Sirve igual para una ficha nueva: no hay nada propio de una plantilla.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { esquemaListo } from '../../backend/llenado/tipos.mjs';
import { delPunto, resumirBusqueda } from '../../backend/llenado/hallazgos.mjs';
import { seccionEnFila } from '../../backend/llenado/revision.mjs';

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
const campo = (c, hoja, estado = 'nuevo', valor = 'x', extra = {}) => ({ id: c.id, hoja, celda: c.celda, seccion: c.seccion, estado, opciones: [{ valor, fuentes: [] }], ...extra });

// Numeral de una fila (backend/llenado/revision.mjs): dónde está un control del formato o un error de fórmula.
log('\nnumeral de una fila');
{
  const p = {
    manifiesto: { hojaPrincipal: 'Ficha' },
    secciones: [{ id: '1', filaIni: 1, filaFin: 20 }, { id: '1.2', filaIni: 10, filaFin: 20 }, { id: '3.6', filaIni: 0, filaFin: 0 }],
    anexos: { hojas: [
      { hoja: 'Costos', bloques: [{ id: '3.6', filaIni: 6, filaFin: 90 }, { id: '3.6.4', filaIni: 60, filaFin: 90 }, { id: '3.6.4.A' }] },
      { hoja: 'Sin filas', bloques: [{ id: 'X.1' }] },
    ] },
  };
  igual('hoja principal: el numeral más interno', seccionEnFila(p, 'Ficha', 12)?.id, '1.2');
  igual('hoja de apoyo con filas en sus bloques', seccionEnFila(p, 'Costos', 75)?.id, '3.6.4');
  igual('hoja de apoyo sin filas: como antes, ninguno', seccionEnFila(p, 'Sin filas', 5), null);
  igual('una fila fuera de todos, o una hoja desconocida', [seccionEnFila(p, 'Costos', 2), seccionEnFila(p, 'Otra', 1)], [null, null]);
}

for (const plantilla of registro.plantillas.values()) {
  const esquema = await esquemaListo(plantilla);
  log(`\n${plantilla.id}`);
  // Dos numerales distintos del mismo bloque de la hoja principal (el caso real: se busca 4.3 y la IA lee 4.1).
  const principales = [...esquema.porId.values()].filter((c) => c.celda && !c.virtual && (c.hoja ?? esquema.hoja) === esquema.hoja);
  const bloque = [...esquema.bloques.keys()].find((b) => new Set(principales.filter((c) => esquema.bloqueDe(c.id) === b).map((c) => c.seccion)).size >= 2);
  if (bloque === undefined) {
    log('  --  cada numeral se pide en su propio bloque: no hay otro con quien confundirlo');
    continue;
  }
  const delBloque = principales.filter((c) => esquema.bloqueDe(c.id) === bloque);
  const a = delBloque[0];
  const b = delBloque.find((c) => c.seccion !== a.seccion && !c.seccion.startsWith(`${a.seccion}.`) && !a.seccion.startsWith(`${c.seccion}.`));
  const punto = { numeral: b.seccion, hoja: esquema.hoja, celda: b.celda };
  const vacia = { campos: [] };

  // 1. La IA leyó datos del otro numeral que la ficha ya tiene: no hay nada que ver en el llenado.
  igual(
    `lo leído ya está escrito (se busca ${b.seccion}, se leyó ${a.seccion})`,
    resumirBusqueda({ esquema, punto, antes: vacia, despues: vacia, hallazgos: { campos: [a.id] } }),
    { punto: 0, otros: 0, nuevos: 0, distintos: 0, secciones: [], yaEscritos: 1 },
  );
  // 2. Trajo el dato del punto.
  igual(
    'trae el dato del punto',
    resumirBusqueda({ esquema, punto, antes: vacia, despues: { campos: [campo(b, esquema.hoja)] }, hallazgos: { campos: [b.id] } }),
    { punto: 1, otros: 0, nuevos: 1, distintos: 0, secciones: [b.seccion], yaEscritos: 0 },
  );
  // 3. Trajo un dato de otro numeral que reemplazaría lo escrito: se dice aparte y va primero lo del punto.
  igual(
    'trae un dato de otro numeral (reemplazo)',
    resumirBusqueda({ esquema, punto, antes: vacia, despues: { campos: [campo(a, esquema.hoja, 'distinto')] }, hallazgos: { campos: [a.id] } }),
    { punto: 0, otros: 1, nuevos: 0, distintos: 1, secciones: [a.seccion], yaEscritos: 0 },
  );
  // 4. Lo de otros numerales que ya estaba propuesto antes no es de esta búsqueda; lo del punto sí se cuenta
  //    aunque ya estuviera (es lo que el usuario vino a resolver). Un valor nuevo para un campo ya propuesto cuenta.
  const antes = { campos: [campo(a, esquema.hoja), campo(b, esquema.hoja)] };
  igual(
    'lo que ya estaba propuesto',
    resumirBusqueda({ esquema, punto, antes, despues: antes, hallazgos: {} }),
    { punto: 1, otros: 0, nuevos: 1, distintos: 0, secciones: [b.seccion], yaEscritos: 0 },
  );
  igual(
    'un valor nuevo para un campo ya propuesto',
    resumirBusqueda({ esquema, punto, antes, despues: { campos: [{ ...campo(a, esquema.hoja), opciones: [{ valor: 'x', fuentes: [] }, { valor: 'y', fuentes: [] }] }] }, hallazgos: {} }).otros,
    1,
  );
  // 5. Los datos de control (no se escriben) no cuentan.
  igual(
    'un dato de control no cuenta',
    resumirBusqueda({ esquema, punto, antes: vacia, despues: { campos: [campo(b, esquema.hoja, 'nuevo', 'x', { virtual: true })] }, hallazgos: {} }).punto,
    0,
  );
  // 6. Celdas de las que depende el punto (las de «Por qué»), aunque sean de otro numeral u otra hoja.
  igual('una celda de la que depende el punto', delPunto(esquema, punto, [{ hoja: esquema.hoja, celda: a.celda }])(campo(a, esquema.hoja)), true);
  // 7. Tablas de los anexos: el punto se nombra por la sección de la tabla (o por su id).
  for (const t of [...esquema.tablas.values()].slice(0, 3)) {
    const celda = { id: `${t.codigo}!${t.columnas[0].col}${t.filaIni}`, hoja: t.hoja, celda: `${t.columnas[0].col}${t.filaIni}`, seccion: t.id, tabla: t.id, estado: 'nuevo', opciones: [{ valor: 1, fuentes: [] }] };
    igual(`tabla ${t.id}`, delPunto(esquema, { numeral: t.seccion ?? t.id, hoja: t.hoja, celda: celda.celda })(celda), true);
    igual(`tabla ${t.id} frente a otro numeral`, delPunto(esquema, punto)(celda), false);
  }
}
log(`\n${ok}/${ok + mal}`);
process.exit(mal ? 1 : 0);
