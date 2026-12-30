// Pruebas de la ficha de origen de un Formato 7A (backend/ficha-origen.mjs) y del texto de un Excel (xlsx-texto.mjs).
// Uso: node pruebas/unidad/ficha-origen.mjs   (no usa IA ni Collabora)
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { coincidencia, esFichaTecnica, observacionesDeOrigen, origenDe, porQueFalta, reconocerFicha, reglasDeOrigen, textoDeOrigen } from '../../backend/ficha-origen.mjs';
import { documentoDeOrigen } from '../../backend/llenado/extractor.mjs';
import { observacionesDe } from '../../backend/llenado/analisis.mjs';
import { armarPropuesta } from '../../backend/llenado/propuesta.mjs';
import { esquemaListo } from '../../backend/llenado/tipos.mjs';
import { enColumnas, sinPartidasVacias, textoDeLibro } from '../../backend/xlsx-texto.mjs';
import { cifrasEnteras } from '../../backend/pdf-texto.mjs';
import { soloAcciones } from '../../backend/llenado/acciones.mjs';
import { dicenUnaSola } from '../../backend/llenado/alternativas.mjs';
import { sinDato, validar } from '../../backend/llenado/valores.mjs';

const plantillas = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', 'conocimiento', 'plantillas');
let bien = 0;
let mal = 0;
const igual = (que, a, b) => {
  const ok = JSON.stringify(a) === JSON.stringify(b);
  ok ? bien++ : mal++;
  if (!ok) console.log(`MAL ${que}\n   es ${JSON.stringify(a)}\n   debe ${JSON.stringify(b)}`);
};

igual('solo las fichas técnicas son origen', ['fte-riego', 'ftg-6a', 'fts-riego-tecnificado', 'ioarr-7c', 'fmt-7a', null].map(esFichaTecnica), [true, true, true, false, false, false]);

// Cada ficha en blanco se reconoce; con lector, además, es exacta.
const registro = await Registro.cargar(path.dirname(plantillas));
const conLector = ['fte-riego', 'fte-adp', 'fte-ebr', 'fte-salud', 'fte-salud-mental', 'ftg-6a'];
for (const id of [...conLector, 'ftg-6b', 'fte-ciai']) {
  const f = await reconocerFicha(registro, registro.get(id).rutaBase);
  igual(`${id}: reconocida`, [f?.plantilla, f?.exacta], [id, conLector.includes(id)]);
}
igual('una IOARR no es ficha de origen', await reconocerFicha(registro, registro.get('ioarr-7c').rutaBase), null);

// La IA solo identifica el documento si el título que da está en él.
const dice = (tipo, titulo, texto) => documentoDeOrigen([{ origen: { tipo, titulo } }], texto);
igual('perfil con su título', dice('perfil', 'Estudio de preinversión a nivel de perfil', 'ESTUDIO DE PREINVERSION A NIVEL DE PERFIL del proyecto')?.tipo, 'perfil');
igual('título que no está en el texto', dice('perfil', 'Otro título', 'Informe'), null);
igual('sin tipo', dice(null, 'Informe', 'Informe'), null);
igual('imagen sin texto: vale lo que leyó', dice('ficha técnica', 'Ficha técnica', null)?.tipo, 'ficha');

// Los mensajes: cortos y con el nombre del dato.
const externa = { id: 'a', tipo: 'ficha', nombre: 'Ficha de riego', como: 'formato', archivo: 'riego.xlsx', datos: 10 };
const propia = { ...externa, como: 'plataforma' };
const vacio = { numeral: '6', celda: 'E329', nombre: 'Costo de operación con proyecto', enFicha: 'FORMATO, fila 643' };
const noTrae = { numeral: '5.2', celda: 'D253', nombre: 'Gestión del proyecto' };
igual('vacío en la ficha externa', porQueFalta(externa, [vacio]), 'Falta: costo de operación con proyecto. La ficha técnica de la que se origina lo tiene vacío (FORMATO, fila 643). Complétalo ahí y aquí.');
igual('vacío en la ficha de la plataforma', /ahí y actualiza el formato\.$/.test(porQueFalta(propia, [vacio])), true);
igual('la ficha no lo pide', porQueFalta(externa, [noTrae]), 'Falta: gestión del proyecto. La ficha técnica de la que se origina no lo trae: complétalo aquí.');
igual('de un perfil', /El perfil del que se origina no los trae: complétalos aquí/.test(porQueFalta({ ...externa, tipo: 'perfil' }, [noTrae, noTrae])), true);
igual('una pregunta no lleva «?.»', porQueFalta(externa, [{ numeral: '0', celda: 'E17', nombre: '¿Es de un programa?' }]).includes('?.'), false);
igual('VIABLE lo decide la persona', porQueFalta(externa, [{ numeral: '12.1', celda: 'D419', nombre: 'Resultado VIABLE o NO VIABLE: lo marca la persona responsable de la Unidad Formuladora' }]), 'Lo marca la persona responsable de la Unidad Formuladora.');

const generado = { faltantes: [vacio, noTrae], avisos: [{ numeral: '9', celda: 'G386', texto: 'Revisa la modalidad.' }], calculados: [] };
const obs = (vacias, faltan) => observacionesDeOrigen({ origen: externa, generado, hoja: 'H', vacias: new Map(vacias.map((c) => [`H!${c}`, ''])), faltan }).map((o) => o.id);
igual('solo lo que sigue vacío, y los avisos', obs(['E329'], []), ['origen|falta|E329', 'origen|aviso|G386|0']);
igual('no repite un numeral que ya sale como falta', obs(['E329', 'D253'], [{ numeral: '6' }]), ['origen|falta|D253', 'origen|aviso|G386|0']);

const f = (adjunto) => ({ adjunto });
const propuesta = {
  campos: [
    { id: 'C11', celda: 'C11', seccion: '0', nombre: 'Nombre', estado: 'distinto', actual: 'B', opciones: [{ valor: 'A', fuentes: [f('a')] }] },
    { id: 'E29', celda: 'E29', seccion: 'A', nombre: 'Grupo', estado: 'nuevo', opciones: [{ valor: 'G', fuentes: [f('a')] }] },
    { id: 'E30', celda: 'E30', seccion: 'A', nombre: 'Otro', estado: 'nuevo', opciones: [{ valor: 'G', fuentes: [f('b')] }] },
  ],
};
igual('cuánto coincide', coincidencia(externa, propuesta), { datos: 10, iguales: 8, distintos: 1, porLlenar: 1 });
const texto = textoDeOrigen({ ...externa, generado }, propuesta);
igual('lo que recibe el análisis profundo', [/el formato dice: B \| la ficha técnica dice: A/.test(texto), /Gestión del proyecto/.test(texto), /Revisa la modalidad/.test(texto)], [true, true, true]);
igual('las reglas nombran bien cada documento', [/llámalo «el formato»/.test(reglasDeOrigen(externa)), /pulsa «Actualizar»/.test(reglasDeOrigen(propia)), /«el perfil»/.test(reglasDeOrigen({ ...externa, tipo: 'perfil' })), /Todavía no se sabe/.test(reglasDeOrigen(null))], [true, true, true, true]);

// Si la ficha de origen dice otra cosa que el formato, se avisa aunque otro archivo coincida con lo escrito.
const esquema = await esquemaListo(registro.get('fmt-7a'));
const listo = { estado: 'listo', analisis: { estado: 'listo' } };
const dosArchivos = (origen, escrito) =>
  armarPropuesta({
    esquema,
    origen,
    adjuntos: [{ id: 'ficha', nombre: 'ficha.xlsx', ...listo }, { id: 'otro', nombre: 'otro.pdf', ...listo }],
    datosDe: async (id) => ({ datos: [{ campo: celdaServicio, valor: id === 'ficha' ? 'SERVICIO DE LA FICHA' : 'SERVICIO DE OTRO ARCHIVO', cita: 'x' }], filas: [], totales: [], numerales: ['1.4'] }),
    actuales: new Map([[esquema.hoja, new Map(escrito ? [[celdaServicio, escrito]] : [])]]),
  }).then((p) => p.campos.find((c) => c.celda === celdaServicio));
const celdaServicio = [...esquema.porId.values()].find((c) => String(c.seccion) === '1.4').celda;
igual('manda la ficha: sus datos van primero', (await dosArchivos('ficha')).opciones.map((o) => o.valor), ['SERVICIO DE LA FICHA', 'SERVICIO DE OTRO ARCHIVO']);
igual('la ficha dice otra cosa', (await dosArchivos('ficha', 'SERVICIO DE OTRO ARCHIVO'))?.estado, 'distinto');
igual('la ficha dice lo mismo', await dosArchivos('ficha', 'SERVICIO DE LA FICHA'), undefined);
igual('sin ficha de origen basta un archivo', await dosArchivos(null, 'SERVICIO DE OTRO ARCHIVO'), undefined);

const distintoDe = (origen, valor, actual) =>
  observacionesDe({
    esquema,
    revision: { faltan: [], errores: [], avisos: [] },
    propuesta: { campos: [{ id: 'C11', hoja: esquema.hoja, celda: 'C11', seccion: '0', nombre: 'Nombre', estado: 'distinto', actual, opciones: [{ valor, fuentes: [{ adjunto: 'a', nombre: 'x', origen: true }] }] }] },
    adjuntos: [],
    origen,
  }).find((o) => o.clase === 'distinto')?.mensaje;
const LARGO = 'MEJORAMIENTO DEL SERVICIO DE SALUD EN EL CENTRO POBLADO DE MANCHAY';
const { generado: _, ...leidaPorIa } = externa;
igual('nombre de otro proyecto: se avisa aunque sea largo', /«CONSTRUCCION DE UN PUENTE/.test(distintoDe(leidaPorIa, 'CONSTRUCCION DE UN PUENTE VEHICULAR SOBRE EL RIO CHILLON EN CARABAYLLO', LARGO)), true);
igual('leída por la IA, otra redacción no es una diferencia', distintoDe(leidaPorIa, `${LARGO}, DISTRITO`, LARGO), undefined);
igual('con lector, cualquier diferencia, desde donde empieza', /dice «…PACHACAMAC» y el formato dice «…MANCHAY»/.test(distintoDe({ ...externa, generado: { calculados: [], faltantes: [], avisos: [] } }, LARGO.replace('MANCHAY', 'PACHACAMAC'), LARGO)), true);

igual('sin archivos no hay origen', origenDe([]), null);

// El texto de un Excel sale del propio archivo: hojas visibles, con sus rótulos.
const t = await textoDeLibro(registro.get('fte-salud').rutaBase);
igual('texto del Excel', [t.length > 20000, /FTE Sección B-F/.test(t)], [true, true]);

// En un cronograma, cada monto conserva su periodo: los vacíos llevan una raya, también tras unas filas en blanco.
const F = (n, texto) => [n, texto.split('|').map((x, i) => [i + 1, x]).filter((x) => x[1])];
igual('cronograma con periodos vacíos', enColumnas([F(1, 'Acción|1|2|3|Total'), F(2, 'Obra||500|250|750'), F(9, 'Curso|||80|80'), F(10, 'Nota||ver anexo||'), F(11, 'Otro||7||')]), [
  'Acción\t1\t2\t3\tTotal', 'Obra\t–\t500\t250\t750', 'Curso\t–\t–\t80\t80', 'Nota\t\tver anexo', 'Otro\t\t7',
]);
const xs = (t) => F(1, t)[1];
igual('partida del presupuesto modelo sin usar', [sinPartidasVacias(xs('01.01.10.23|ANCLAJE|und|0')).length, sinPartidasVacias(xs('01.01.01|MURO|m2|32|0|02.01.01|TECHO|m2|0')).length], [0, 5]);

// Numeral 5.1: ni los estudios ni los subtotales van en el cuadro de acciones.
const { acciones } = registro.get('fmt-7a').manifiesto.llenado;
const enAcciones = (o) => {
  const datos = Object.entries(o).map(([campo, valor]) => ({ campo, valor }));
  soloAcciones(acciones, datos, []);
  return Object.fromEntries(datos.map((d) => [d.campo, d.valor]));
};
igual('el expediente sale y las de abajo suben', enAcciones({ C210: 'Expediente Técnico', J210: 62000, C211: 'Construcción de captación', G211: 1, J211: 500, C212: 'Capacitación en gestión del agua', J212: 80 }), {
  C210: 'Construcción de captación', G210: 1, J210: 500, C211: 'Capacitación en gestión del agua', J211: 80,
});
igual('una fila en cero no es una acción', enAcciones({ C210: 'Muro', J210: 10, C211: 'Plan de contingencia', J211: 0 }), { C210: 'Muro', J210: 10 });
igual('sin costos en el documento, se quedan', enAcciones({ C210: 'Muro', C211: 'Techo' }), { C210: 'Muro', C211: 'Techo' });
igual('«Otras acciones» que repite', enAcciones({ C210: 'Cámaras', E210: 'Equipo', J210: 900, G241: 1, J241: 900 }), { C210: 'Cámaras', E210: 'Equipo', J210: 900 });
igual('«Otras acciones» con otro monto', enAcciones({ C210: 'Cámaras', E210: 'Equipo', J210: 900, J241: 35 }), { C210: 'Cámaras', E210: 'Equipo', J210: 900, J241: 35 });
const conSubtotal = [{ campo: 'C210', valor: 'Mejoramiento de la carretera' }, { campo: 'G210', valor: 1 }, { campo: 'J210', valor: 22451782.12, cita: 'SUB TOTAL DEL COSTO DIRECTO DE LA INVERSIÓN (A) 16124520' }, { campo: 'C211', valor: 'Muro' }, { campo: 'J211', valor: 294000, cita: 'Construcción Muro 294000' }];
soloAcciones(acciones, conSubtotal, []);
igual('el subtotal de todas no es el costo de una', conSubtotal.map((x) => x.campo), ['C210', 'G210', 'C211', 'J211']);
const fila = 'Mantenimiento | 58 200 | 58 200 | 58 200 | 142';
igual('monto partido en dos renglones de un PDF', [cifrasEnteras(`${fila}\n000\nSin proyecto`), cifrasEnteras('Aulas | 3 | 12\n250'), cifrasEnteras('Op | 684 000 | 684 000 | 684 000 |\n740 384')], [`${fila} 000\nSin proyecto`, 'Aulas | 3 | 12\n250', 'Op | 684 000 | 684 000 | 684 000 | 740 384']);
igual('lo que nunca llena la IA', [...esquema.persona], ['D419', 'D421', 'D261']);

const unaSola = (texto) => !!dicenUnaSola([{ nombre: 'x', texto }]);
igual('una sola alternativa: la instrucción de la ficha no lo dice', ['NOTA: De evidenciarse solo una alternativa de solución, el formulador deberá sustentar las razones.', 'No obstante, en caso que sólo se proponga una única alternativa de solución, será necesario sustentar', 'Alternativa Única (Especificar)\tAlternativa 2\tAlternativa 3', 'ALTERNATIVA ÚNICA', 'No hay alternativa 2.'].map(unaSola), [false, false, false, true, true]);
igual('«No tiene código asignado» no es un código', [sinDato('No tiene código asignado'), sinDato('0295485')], [true, false]);
igual('la TIR se guarda como fracción', validar(esquema.porId.get('E337'), '14,6 %', 'TIR 14,6 %').valor, 0.146);

console.log(`${bien} bien, ${mal} mal`);
process.exit(mal ? 1 : 0);
