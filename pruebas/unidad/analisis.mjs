// Prueba de backend/llenado/analisis.mjs: qué observaciones salen de una revisión y una propuesta, si los
// archivos traen datos para cada una y en qué orden se resuelven. Sin Excel y sin IA.
//   node pruebas/unidad/analisis.mjs
// Corre sobre todas las plantillas de conocimiento/plantillas: una ficha nueva se prueba sola.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { esquemaListo } from '../../backend/llenado/tipos.mjs';
import { observacionesDe, ordenar } from '../../backend/llenado/analisis.mjs';
import { efectosDelAlcance, hallazgosComoObs, sostenida, firmaDe, idCopiado } from '../../backend/llenado/profundo.mjs';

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
  if (!b || !c) continue; // la hoja principal de riego solo tiene dos numerales por llenar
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

// ---- Sin Excel: lo que no depende de la plantilla.
log('\nfalta llenar: vacío solo si lo está');
{
  const esquema = { porId: new Map(), hojas: ['F'], hoja: 'F' };
  const falta = (extra) => observacionesDe({ esquema, revision: { faltan: [{ numeral: '5', titulo: 'T', hoja: 'F', celda: 'A1', campos: 8, ...extra }] }, propuesta: {}, adjuntos: [] })[0];
  igual('todo vacío: «están vacíos»', [falta({}).mensaje, falta({}).porConfirmar, falta({}).firma], ['Sus 8 campos están vacíos.', false, 'falta']);
  const fab = falta({ deFabrica: 8 });
  igual('todos con el valor que trae el formato: por confirmar, no «vacíos»', [/tienen los valores que trae el formato/.test(fab.mensaje), /\bvac[ií][oa]s?\b/.test(fab.mensaje), fab.porConfirmar], [true, false, true]);
  igual('y otra firma: lo marcado antes no vale si la situación cambia', fab.firma === falta({}).firma, false);
  const mixto = falta({ deFabrica: 3 });
  igual('unos de fábrica y otros vacíos: lo dice y sigue faltando', [/3 tienen el valor que trae el formato y los otros 5 están vacíos/.test(mixto.mensaje), mixto.porConfirmar], [true, false]);
}

log('\nveredicto: lo que la IA afirma que falta vale solo si la revisión lo confirma');
{
  const vacias = new Map([['Hoja B!W727', 'F3.1'], ['Hoja B!W728', 'F3.1'], ['FICHA!G31', '2']]);
  igual('celdas que el formato calcula o de un numeral opcional: no', sostenida('La celda C13 y el código en L16 aparecen vacíos', '1.1 y 1.2', vacias), false);
  igual('celda de ingreso exigida y vacía: sí', sostenida('El campo G31 está vacío', '2', vacias), true);
  igual('sin celdas, por su numeral: sí si tiene campos exigidos vacíos', sostenida('No aparecen marcados los documentos F3.1.1 y F3.1.2', 'F3.1', vacias), true);
  igual('sin celdas y sin campos vacíos en su numeral: no', sostenida('Faltan los datos del anexo', 'A5.1', vacias), false);
  igual('un código de numeral no es una celda (A5.1, F3.1)', sostenida('Falta marcar F3.1.1', 'F3.1', vacias), true);
  igual('lo que no habla de vacíos no se toca', sostenida('El costo del expediente (S/ 3,833,633.80) no coincide con 16.1', '16.1', vacias), true);
  igual('sin revisión no se descarta nada', sostenida('La celda C13 está vacía', '1.1', undefined), true);
}

log('\nhallazgos de la IA como observaciones');
{
  const hs = [
    { numeral: 'B', titulo: 'El nombre no refleja el alcance', detalle: 'd1', accion: 'a', fuente: 'f' },
    { numeral: 'B', titulo: 'El nombre no refleja el alcance', detalle: 'd2', accion: '', fuente: 'f' },
  ];
  const obs = hallazgosComoObs(hs);
  igual('una por hallazgo, clase «hallazgo», sin celda', obs.map((o) => [o.clase, o.celda, o.mensaje]), [['hallazgo', '', 'd1'], ['hallazgo', '', 'd2']]);
  igual('ids distintos aunque repitan numeral y título', new Set(obs.map((o) => o.id)).size, 2);
  igual('el mismo hallazgo conserva su id (para que siga marcado)', hallazgosComoObs(hs.slice(0, 1))[0].id, obs[0].id);
  igual('si cambia lo que dice, cambia su firma', hallazgosComoObs([{ ...hs[0], detalle: 'otro' }])[0].firma === obs[0].firma, false);
  igual('sin hallazgos', hallazgosComoObs(null), []);
  // Dónde está: celdas de la ficha y archivos del usuario, comprobados.
  const esq = {
    hoja: 'FICHA',
    hojas: ['FICHA', 'Anexo 2'],
    titulos: new Map([['F2', 'Alternativa'], ['B', 'Nombre']]),
    porId: new Map([
      ['I5', { celda: 'I5', seccion: 'B', rango: 'I5:K5', fila: 5, col: 9 }],
      ['A2!E12', { hoja: 'Anexo 2', celda: 'E12', seccion: 'A2.1', fila: 12, col: 5 }],
      ['E12', { celda: 'E12', seccion: '3.1', fila: 12, col: 5 }],
    ]),
  };
  const adj = [{ id: 'a1', nombre: '01_Resumen_Ejecutivo.pdf' }, { id: 'a2', nombre: '02_Costos.xlsx' }];
  const con = (h) => hallazgosComoObs([{ numeral: 'B', titulo: 't', detalle: 'd', accion: '', fuente: 'f', ...h }], { esquema: esq, archivos: adj })[0];
  let o = con({ detalle: 'En B (I5) dice «AMPLIACIÓN» y F2 elige la Alternativa 1.', fuente: 'Ficha; archivo 01_Resumen_Ejecutivo.pdf.' });
  igual('la celda nombrada en el texto se cita (un numeral como «F2» no es celda)', [o.hoja, o.celda, o.rango, o.hallazgo.celdas.map((c) => c.celda)], ['FICHA', 'I5', 'I5:K5', ['I5']]);
  igual('y el archivo nombrado, con su adjunto', o.hallazgo.archivos.map((f) => [f.adjunto, f.nombre]), [['a1', '01_Resumen_Ejecutivo.pdf']]);
  o = con({ numeral: 'A2.1', celdas: [{ hoja: 'anexo 2', celda: 'e12' }, { hoja: 'No existe', celda: 'B3' }, { hoja: '', celda: 'no' }], archivos: [{ nombre: '02_costos.XLSX', cita: 'frase' }, { nombre: 'inventado.pdf', cita: '' }] });
  igual('celdas que da la IA: vale la hoja que existe; la que no, no', o.hallazgo.celdas.map((c) => [c.hoja, c.celda, c.principal]), [['Anexo 2', 'E12', false]]);
  igual('archivos que da la IA: solo los del usuario, con su cita', o.hallazgo.archivos.map((f) => [f.adjunto, f.cita]), [['a2', 'frase']]);
  igual('una celda que está en dos hojas se resuelve por el numeral', con({ numeral: 'A2.1', detalle: 'El valor de E12 no concuerda.' }).hallazgo.celdas.map((c) => c.hoja), ['Anexo 2']);
  igual('una celda que no es un campo de la ficha no se cita', con({ detalle: 'Revisa Z99.' }).celda, '');
  igual('sin contexto no cita nada (solo id y firma)', hallazgosComoObs([{ numeral: 'B', titulo: 't', detalle: 'I5' }])[0].hallazgo.celdas, []);
  igual('la firma de los pendientes no depende del orden', firmaDe(obs) === firmaDe([...obs].reverse()), true);
  igual('y cambia al apartar una', firmaDe(obs) === firmaDe(obs.slice(1)), false);
}

log('\nalcance: la IA copia la línea entera de la opción como id');
{
  const vecinal = { id: 'vecinal', nombre: 'Red vial vecinal (066)' };
  igual('«vecinal · Red vial vecinal (066)» es la opción vecinal', idCopiado('vecinal · Red vial vecinal (066)', vecinal), true);
  igual('«nacional · Red vial nacional (064)» no lo es', idCopiado('nacional · Red vial nacional (064)', vecinal), false);
  igual('un id sin «·» no se toma por esta vía', idCopiado('vecinal', vecinal), false);
}

log('\nalcance: una opción que se marca en cualquiera de varias filas');
{
  const opcion = (id, marca) => ({ id, nombre: marca, celdas: ['N32:N35'], marca, numerales: [`3.${id}`], reglas: [] });
  const config = { alcance: [{ id: 'sistemas', numeral: '1.3.B', opciones: [opcion('1', 'AGUA'), opcion('2', 'ALCANTARILLADO'), opcion('3', 'UBS')] }] };
  const dicho = (a, b, c) => [{ id: 'sistemas', opciones: [a, b, c].map((atiende, i) => ({ id: String(i + 1), atiende, cita: 'x', archivo: 'f' })) }];
  const ficha = (m) => new Map([['Ficha', new Map(Object.entries(m))]]);
  const efectos = (alcance, m, obs = []) => efectosDelAlcance({ plantilla: { manifiesto: { hojaPrincipal: 'Ficha' } }, config, alcance, actuales: ficha(m), obs });
  const acciones = (r) => r.nuevas.map((x) => `${x.accion.tipo} ${x.accion.celda}=${x.accion.valor}`);
  igual('marcada en la segunda fila: no se pide otra vez', acciones(efectos(dicho('si', 'si', 'no'), { N32: 'Agua', N33: 'ALCANTARILLADO' })), []);
  igual('la que falta se marca en la primera fila vacía', acciones(efectos(dicho('si', 'si', 'no'), { N32: 'AGUA' })), ['marcar N33=ALCANTARILLADO']);
  igual('la que sobra se quita de su fila', acciones(efectos(dicho('si', 'no', 'no'), { N32: 'AGUA', N34: 'ALCANTARILLADO' })), ['quitar N34=']);
  const obs = [{ id: 'falta|3.2.A', clase: 'falta', numeral: '3.2.A' }, { id: 'falta|3.1', clase: 'falta', numeral: '3.1' }];
  igual('y deja fuera los numerales de lo que no interviene', [...efectos(dicho('si', 'no', 'no'), { N32: 'AGUA' }, obs).fuera.keys()], ['falta|3.2.A']);
}

log(`\n${ok}/${ok + mal}`);
process.exit(mal ? 1 : 0);
