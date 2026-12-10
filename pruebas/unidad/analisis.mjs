// Prueba de backend/llenado/analisis.mjs: qué observaciones salen de una revisión y una propuesta, si los
// archivos traen datos para cada una y en qué orden se resuelven. Sin Excel y sin IA.
//   node pruebas/unidad/analisis.mjs
// Corre sobre todas las plantillas de conocimiento/plantillas: una ficha nueva se prueba sola.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { esquemaListo } from '../../backend/llenado/tipos.mjs';
import { observacionesDe, ordenar } from '../../backend/llenado/analisis.mjs';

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

for (const plantilla of registro.plantillas.values()) {
  const esquema = await esquemaListo(plantilla);
  log(`\n${plantilla.id}`);
  const hoja = esquema.hoja;
  const principales = [...esquema.porId.values()].filter((c) => c.celda && !c.virtual && (c.hoja ?? hoja) === hoja).sort((a, b) => a.fila - b.fila);
  // Tres campos de numerales distintos, en el orden de la ficha: a (arriba), b, c (abajo).
  const distinto = (x, y) => x.seccion !== y.seccion && !x.seccion.startsWith(`${y.seccion}.`) && !y.seccion.startsWith(`${x.seccion}.`);
  const a = principales[0];
  const b = principales.find((x) => distinto(x, a) && x.fila > a.fila);
  const c = principales.find((x) => distinto(x, a) && distinto(x, b) && x.fila > b.fila);
  const lugar = (x) => ({ numeral: x.seccion, titulo: `Numeral ${x.seccion}`, hoja, celda: x.celda, fila: x.fila, col: x.col });
  const propuesto = (x, estado, actual, valor, extra = {}) => ({
    id: x.id, hoja, celda: x.celda, rango: x.celda, seccion: x.seccion, fila: x.fila, col: x.col, filaFin: x.fila, colFin: x.col,
    nombre: `Campo ${x.celda}`, estado, actual, conflicto: false, opciones: [{ valor, fuentes: [{ adjunto: 'f1', nombre: 'informe.pdf', pagina: 1, cita: '' }] }], ...extra,
  });

  // Revisión: falta llenar el numeral de c; arriba, en el numeral de a, un control que depende de una celda de c.
  // (un control es una celda con fórmula, no una de ingreso: está en el numeral de a, en otra columna)
  const control = { ...lugar(a), celda: `ZZ${a.fila}`, nivel: 'error', tipo: 'control', mensaje: 'El formato marca «no coincide»', entradas: [{ hoja, celda: c.celda, nombre: 'dato de c', valor: null, falta: true }] };
  const aviso = { ...lugar(b), nivel: 'aviso', tipo: 'regla', mensaje: 'Revisa esto' };
  const revision = { errores: [control, aviso], faltan: [{ ...lugar(c), campos: 2 }] };
  const propuesta = {
    campos: [
      propuesto(b, 'distinto', 'Sí', 'No'), // la ficha y el archivo no concuerdan
      propuesto(a, 'distinto', 'x'.repeat(60), 'y'.repeat(60)), // redacción: no es observación
      propuesto(c, 'nuevo', null, 5), // dato nuevo para el numeral que falta
      propuesto(a, 'nuevo', null, 1, { id: 'ctl', virtual: true }), // dato de control: no cuenta
    ],
    cuadres: [
      { id: 'total', nombre: 'Costo total', hoja, celda: a.celda, bloque: esquema.bloqueDe(c.id), documento: 100, ficha: 90, estado: 'distinto', opciones: [] },
      { id: 'otro', nombre: 'Otro total', hoja, celda: a.celda, bloque: 'x', documento: 1, ficha: 1, estado: 'ok', opciones: [] },
    ],
  };
  const adjuntos = [
    { id: 'f1', nombre: 'informe.pdf', estado: 'listo', analisis: { estado: 'listo' } },
    { id: 'f2', nombre: 'roto.pdf', estado: 'error', error: 'dañado' },
    { id: 'f3', nombre: 'a-medias.pdf', estado: 'listo', analisis: { estado: 'listo', incompletos: ['4'] } },
  ];

  const obs = observacionesDe({ esquema, revision, propuesta, adjuntos });
  const de = (clase) => obs.filter((o) => o.clase === clase);
  igual('una observación por cada cosa que resolver', Object.fromEntries(['archivo', 'error', 'aviso', 'falta', 'cuadre', 'distinto'].map((k) => [k, de(k).length])), { archivo: 2, error: 1, aviso: 1, falta: 1, cuadre: 1, distinto: 1 });
  igual('ids únicos', new Set(obs.map((o) => o.id)).size, obs.length);
  igual('un texto redactado de otra forma no es observación', de('distinto')[0].campo, b.id);
  // ¿Los archivos traen datos? Solo lo que se puede llenar en ese punto.
  igual('sin llenar: cuenta lo propuesto para su numeral', de('falta')[0].enArchivos, { datos: 1, nuevos: 1, distintos: 0, secciones: [c.seccion] });
  igual('control: cuenta lo propuesto para las celdas de las que depende', de('error')[0].enArchivos.datos, 1);
  igual('aviso: un dato propuesto en su misma celda cuenta', de('aviso')[0].enArchivos.datos, 1);
  const sinDatos = observacionesDe({ esquema, revision, propuesta: { campos: [propuesto(a, 'nuevo', null, 1)], cuadres: [] }, adjuntos: [] });
  igual('sin llenar y sin datos en los archivos: se dice (0)', sinDatos.find((o) => o.clase === 'falta').enArchivos.datos, 0);
  igual('control: un dato de otro lugar del numeral no cuenta', sinDatos.find((o) => o.clase === 'error').enArchivos.datos, 0);

  // Orden: archivos primero; el control (arriba en la ficha) va después del numeral sin llenar del que
  // depende; el total que no cuadra, después de llenar su numeral; lo demás, en el orden de la ficha.
  const orden = ordenar(obs, esquema);
  const paso = (o) => orden.find((x) => x.id === o.id).paso;
  igual('pasos 1…n', orden.map((o) => o.paso), obs.map((_, i) => i + 1));
  igual('los archivos van primero', orden.slice(0, 2).map((o) => o.clase), ['archivo', 'archivo']);
  igual('el control va después de lo que le falta', paso(de('error')[0]) > paso(de('falta')[0]), true);
  igual('y lo dice', orden.find((o) => o.clase === 'error').antes, [de('falta')[0].id]);
  igual('el total va después de llenar su numeral', orden.find((o) => o.clase === 'cuadre').antes, [de('falta')[0].id]);
  igual('lo que no depende de nada sigue el orden de la ficha', paso(de('aviso')[0]) < paso(de('falta')[0]), true);
  // Dos puntos que dependen uno del otro no cuelgan el orden.
  const ciclo = ordenar(
    [
      { id: 'p', clase: 'error', hoja, celda: a.celda, entradas: [{ hoja, celda: b.celda }] },
      { id: 'q', clase: 'error', hoja, celda: b.celda, entradas: [{ hoja, celda: a.celda }] },
    ],
    esquema,
  );
  igual('un ciclo se corta por el orden de la ficha', ciclo.map((o) => o.id), ['p', 'q']);
}
log(`\n${ok}/${ok + mal}`);
process.exit(mal ? 1 : 0);
