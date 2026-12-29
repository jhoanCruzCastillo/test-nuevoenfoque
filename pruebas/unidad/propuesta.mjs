// Pruebas de las reglas generales de la propuesta y de la revisión de lo que devuelve la IA:
// sumas revisadas en código y desempates de un conflicto (fila completa, cita que nombra el campo).
// Sin IA: corre sobre la plantilla fte-ebr con datos armados aquí.
//   node pruebas/unidad/propuesta.mjs
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { Extractor, corregirSuma, lineasSinUsar, opcionesSinUsar, palabrasDistintivas, sumaDeclarada, valorDeColumna, valorDePeriodo } from '../../backend/llenado/extractor.mjs';
import { sumaDeOtrasFilas, adjuntoSinDecir, armarPropuesta, copiasEntreGrupos, agruparPeriodos, guionSinNombrar, marcasOpuestas, noAplicaEnCondicional, marcasSinNombrar, palabrasDeRotulo, partesDeOtraLinea, filasCorridas, periodoNombrado, lineaEnDosFilas, lineaEnOtroCuadro, gemelasDeOtraLinea, fueraDePeriodos, marcaEnOtraColumna, grupoSinTitulo, totalDeVariasFilas } from '../../backend/llenado/propuesta.mjs';
import { esquemaListo } from '../../backend/llenado/tipos.mjs';
import { alternativaDe, alternativaDeLinea, dicenUnaSola, mismaLineaEnDosAlternativas, parDeLaAlternativa1, retoqueDeLaAlternativa1 } from '../../backend/llenado/alternativas.mjs';
import { negativoPorAusencia, opcionesPorClave, sinDato } from '../../backend/llenado/valores.mjs';
import { controlesDelFormato } from '../../backend/llenado/revision.mjs';
import { enProsa } from '../../backend/llenado/mapa.mjs';
import { conEncabezado } from '../../backend/llenado/propuesta.mjs';
import { separarGemelos, sinMarcasDeMas } from '../../backend/llenado/gemelos.mjs';
import { alinearNumeradas, seguirNombres, tablasNumeradas } from '../../backend/llenado/numeradas.mjs';
import { filasNombradas, filasPorNombre } from '../../backend/llenado/porNombre.mjs';
import { leerHojas } from '../../backend/xlsx-celdas.mjs';
import { montosAgrupados } from '../../backend/llenado/agrupar.mjs';
import { accionesEnSuGrupo, cronogramaPorNombre, sinDeducidos, activosEnSuProceso, enDosCeldas, filasConCifras, montosEnSuPeriodo, sinSuNombre, ubigeosPorNombre } from '../../backend/llenado/porCuadro.mjs';
import { marcasPorCodigo } from '../../backend/llenado/matriz.mjs';
import { filaConEncabezado, hojasPorContexto, columnaDeRotulo, montoDePeriodoCitado, periodosCorridos, repetidosPorSuFila } from '../../backend/llenado/extractor.mjs';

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

log('sumas');
igual('toma la expresión con más sumandos', sumaDeclarada('suma: 28 + 29 + 25 + 28 + 27 + 26 (aulas 3 + 2)')?.total, 163);
igual('sin "+" no hay suma', sumaDeclarada('total de 163 estudiantes'), null);
igual('suma mal hecha por la IA: vale la de código', corregirSuma(198, 'Suma explícita de los grados: 28+29+25+28+27+26')?.valor, 163);
igual('suma bien hecha: no se toca', corregirSuma(163, 'suma: 28 + 29 + 25 + 28 + 27 + 26'), null);
igual('nota sin "suma"/"total": no se toca', corregirSuma(7, 'dato de la fila 3 + 4'), null);
igual('porcentajes: no se tocan', corregirSuma(0.18, 'suma: 8 % + 10 %'), null);
igual('miles con separador', corregirSuma(5000, 'total: 1,250.50 + 2,000 + 1,749.50')?.valor ?? null, null);
igual('miles con separador, mal sumado', corregirSuma(5100, 'total: 1,250.50 + 2,000 + 1,749.50')?.valor, 5000);
igual('la suma de la nota es una comprobación: el valor es uno de los sumandos', corregirSuma(22, 'Mes 6 (22 UBS). Suma de periodos: 25 + 40 + 40 + 22 = 127, igual al metrado.'), null);
igual('miles con espacio', sumaDeclarada('Suma de periodos: 1 310 + 1 300 = 2 610')?.total, 2610);
igual('miles con espacio: el valor es un sumando', corregirSuma(1300, 'Trimestre 3. Suma de periodos: 1 310 + 1 300 = 2 610.'), null);
igual('el valor en otra escala (fracción) cuenta como bien sumado', corregirSuma(0.5, 'suma: 20 + 30'), null);

log('\nrótulos');
igual('palabras del rótulo de la fila, sin genéricas', palabrasDeRotulo({ etiqueta: 'Ejecución del proyecto', columna: 'N° Meses' }), ['ejecucion', 'proyecto']);
igual('sin etiqueta usa la columna', palabrasDeRotulo({ columna: 'Número de periodos' }), ['periodos']);

// Propuesta con dos archivos que se contradicen, sobre campos reales de la ficha EBR.
const esquema = await esquemaListo(registro.get('fte-ebr'));
const fila289 = [...esquema.porId.values()].filter((c) => c.hoja === esquema.hoja && c.fila === 289 && ['G', 'I', 'O'].includes(c.celda.replace(/\d+/, '')));
const [G289, I289, O289] = ['G', 'I', 'O'].map((l) => fila289.find((c) => c.celda === `${l}289`));
const H822 = esquema.porId.get('H822') ?? null;
const propuesta = async (datosPorArchivo) => {
  const adjuntos = Object.keys(datosPorArchivo).map((id) => ({ id, nombre: `${id}.pdf`, analisis: { estado: 'listo' } }));
  return armarPropuesta({
    esquema,
    adjuntos,
    datosDe: async (id) => ({ version: 99, datos: datosPorArchivo[id] }),
    actuales: new Map(),
  });
};
const primera = (p, id) => p.campos.find((c) => c.id === id)?.opciones?.[0]?.valor;

log('\ndesempates');
if (G289 && I289 && O289) {
  // a (primero en orden) da una mención suelta; b trae la fila entera de la tabla.
  const p = await propuesta({
    a: [{ campo: G289.id, valor: 2, pagina: 1, cita: '2 aulas de madera inhabitables' }],
    b: [
      { campo: G289.id, valor: 6, pagina: 3, cita: 'Aula primaria | 6 | 4 | 2' },
      { campo: I289.id, valor: 4, pagina: 3, cita: 'Aula primaria | 6 | 4 | 2' },
      { campo: O289.id, valor: 2, pagina: 3, cita: 'Aula primaria | 6 | 4 | 2' },
    ],
  });
  igual('el valor que llega con su fila completa va primero', primera(p, G289.id), 6);
  igual('y el conflicto queda marcado', p.campos.find((c) => c.id === G289.id)?.conflicto, true);
} else igual('la ficha EBR tiene la fila 289 (G, I, O)', false, true);

const L20 = esquema.porId.get('H824');
if (L20) {
  // H824 «Número de periodos»: la cita que lo nombra gana a la deducción de otra frase.
  const p = await propuesta({
    a: [{ campo: L20.id, valor: 23, pagina: 2, cita: 'fase de ejecución de 23 meses' }],
    b: [{ campo: L20.id, valor: 12, pagina: 5, cita: 'número de periodos: 12' }],
  });
  igual(`la cita que nombra el campo va primero (${L20.id}: ${palabrasDeRotulo(L20).join(', ')})`, primera(p, L20.id), 12);
} else igual('la ficha EBR tiene H824', false, true);

log('\nrótulo copiado como dato');
const { esRotulo, validar } = await import('../../backend/llenado/valores.mjs');
igual('el rótulo de la fila no es un dato', esRotulo({ etiqueta: 'Consultorio', columna: 'Unidad Física · Cantidad' }, 'Consultorio'), true);
igual('un texto sin números en una columna de cantidad no es un dato', esRotulo({ etiqueta: 'Equipos', columna: 'Cantidad' }, 'Equipo'), true);
igual('un número en una columna de cantidad sí', esRotulo({ etiqueta: 'Consultorio', columna: 'Cantidad' }, '17'), false);
igual('un texto en una columna de texto sí', esRotulo({ etiqueta: 'Funcional', columna: 'Funcional con:' }, 'Salud mental'), false);
igual('un nombre con números sí (aunque la columna sea de cantidad)', esRotulo({ etiqueta: 'Partida', columna: 'N° de partida' }, 'P11028745'), false);
igual('validar lo rechaza', validar({ etiqueta: 'Ambiente', columna: 'Cantidad' }, 'Ambiente').ok, false);
const deCodigo = { etiqueta: 'Acciones de la alternativa, fila 1', columna: 'Acción excluyente (Ae) · código, ej. «a 1.1» · alternativa 1', validacion: { tipo: 'texto' } };
igual('«Ninguna» no es el código de una acción', validar(deCodigo, 'Ninguna').ok, false);
igual('«a 2.1» sí', validar(deCodigo, 'a 2.1'), { ok: true, valor: 'a 2.1' });
igual('«No.» vale por «No» en una lista que mezcla puntos', validar({ etiqueta: 'P12', validacion: { tipo: 'lista', valores: ['Sí.', 'No'] } }, 'No.'), { ok: true, valor: 'No' });
igual('una lista decide sola (su opción puede llamarse como la fila)', validar({ etiqueta: 'Sí', validacion: { tipo: 'lista', valores: ['Sí', 'No'] } }, 'Sí').ok, true);

log('\ncasillas X / -');
const G459 = esquema.porId.get('G459');
if (G459) {
  igual('«-» deducido de otra frase: no se propone', guionSinNombrar(G459, { valor: '-', cita: 'Inicial: brecha de COBERTURA (no hay aula para los niños de 3 años)' }), true);
  igual('«-» cuando la cita nombra la opción: sí', guionSinNombrar(G459, { valor: '-', cita: 'Insuficiente e inadecuado equipo educativo: No' }), false);
  igual('«X» no se toca', guionSinNombrar(G459, { valor: 'X', cita: 'otra cosa' }), false);
  igual('«-» con una celda «-» en la fila: sí', guionSinNombrar(G459, { valor: '-', cita: 'Insuficiente e inadecuado equipo educativo | - | X' }), false);
  const K976 = esquema.porId.get('K976');
  igual('«-» cuando la cita nombra la opción y la afirma: no se propone', guionSinNombrar(K976, { valor: '-', cita: 'Modalidad de ejecución del expediente técnico: Administración indirecta - Obras por Impuestos' }), true);
  igual('«-» cuando la cita la descarta: sí', guionSinNombrar(K976, { valor: '-', cita: 'No se ejecutará por Administración indirecta - Obras por Impuestos' }), false);
  // Dos marcas «X» de un mismo archivo en la fila, cada una con su cita, son dos datos (no una frase copiada).
  const O459 = esquema.porId.get('O459');
  const p = await propuesta({
    a: [
      { campo: G459.id, valor: 'X', pagina: 1, cita: 'Insuficiente e inadecuado equipo educativo\tSí' },
      { campo: O459.id, valor: 'X', pagina: 1, cita: 'Baja cobertura del servicio educativo\tSí' },
    ],
    b: [{ campo: G459.id, valor: '-', pagina: 2, cita: 'Insuficiente e inadecuado equipo educativo: no' }],
  });
  igual('dos marcas con su cita pesan como fila completa', primera(p, G459.id), 'X');
} else igual('la ficha EBR tiene G459', false, true);

log('\nsubtablas de la ficha de salud (H2: una por UPSS)');
const salud = await esquemaListo(registro.get('fte-salud'));
{
  const criterios = ['Materiales constructivos | X | |', 'Zonificación sísmica | X | |', 'Antigüedad | X | |', 'Tipo de cimentación | X | |'];
  const ce = criterios.map((cita, i) => ({ campo: `H!G${58 + i}`, valor: 0, pagina: 1, cita }));
  // La copia cita la misma fila con otro texto (la IA no cita igual en cada llamada).
  const copia = criterios.slice(0, 3).map((cita, i) => ({ campo: `H!G${94 + i}`, valor: 0, pagina: 1, cita: cita.replace(' | X | |', ' | Bajo | X') }));
  igual('la misma evaluación copiada en otra UPSS se descarta', [...copiasEntreGrupos(salud, [...ce, ...copia])], [4, 5, 6]);
  const otra = criterios.slice(0, 3).map((cita, i) => ({ campo: `H!G${94 + i}`, valor: 0, pagina: 2, cita: `Urgencias: ${cita}` }));
  igual('otra evaluación (otras líneas) de otra UPSS se queda', [...copiasEntreGrupos(salud, [...ce, ...otra])], []);
  const partes = salud.partes(['H2']);
  igual('H2 se pide en partes y cada una dice qué va en las otras', partes.length > 1 && partes.every((p) => p.partido?.[0]?.otras?.length > 0), true);
  igual('la parte nombra sus subtablas', /Urgencias - Emergencias \(filas 94 a 104\)/.test(partes.map((p) => p.partido?.[0]?.aqui).join(' ')), true);
}

log('\nlíneas sin usar');
{
  const texto = [
    'Servicio | Oferta | H1 | H2',
    'Control Pre Natal | 3787 | 1 | 1578',
    'Consultorio CRED | 3787 | 1 | 1578',
    'Odontología | 2120 | 1 | 1578',
    'Actividad de pruebas rápidas | NTS 113 | 1 | 0 | Ambiente improvisado',
    'Atención de urgencia | NTS 113 | 2 | 0 | Tópico compartido',
    'Atención de medicamentos | NTS 113 | 1 | 0 | Farmacia de 8 m2',
  ].join('\n');
  const e = {
    datos: [
      { c: 'M140', v: 3787, cita: 'Control Pre Natal | 3787' },
      { c: 'M146', v: 2120, cita: 'Odontología | 2120' },
      { c: 'O93', v: 2, cita: 'Atención de urgencia | NTS 113 | 2 | 0 | Tópico compartido' },
    ],
    filas: [],
  };
  const l = lineasSinUsar(texto, e, false);
  igual('la fila con los mismos números que otra ya usada sigue sin usar', l.some((x) => x.startsWith('Consultorio CRED')), true);
  igual('la fila de conteos chicos y un código repetido sigue sin usar', l.some((x) => x.startsWith('Actividad de pruebas')), true);
  igual('la fila citada está usada', l.some((x) => x.startsWith('Atención de urgencia')), false);
  igual('la fila con su rótulo citado está usada', l.some((x) => x.startsWith('Control Pre Natal')), false);
  const dos = [
    'Costos de inversión de la alternativa 1',
    'Plan de mantenimiento de infraestructura y equipamiento\t46 000\t38 235',
    'Costos de inversión de la alternativa 2',
    'Plan de mantenimiento de infraestructura y equipamiento\t46 000',
  ].join('\n');
  const usadaAlt1 = { datos: [{ c: 'U561', v: 46000, cita: 'Plan de mantenimiento de infraestructura y equipamiento\t46 000\t38 235' }], filas: [] };
  igual('la línea repetida de la otra alternativa (prefijo de la ya citada) sigue sin usar', lineasSinUsar(dos, usadaAlt1, false), ['Plan de mantenimiento de infraestructura y equipamiento 46 000']);
}

log('\nnotas de duda');
const { notaDudosa } = await import('../../backend/llenado/valores.mjs');
for (const [nota, esperado] of [
  ['Área explícita del predio; no se identifica expresamente como área de levantamiento topográfico.', true],
  ['No se indica explícitamente la modalidad; se omite.', true],
  ['Se infiere intervención en el nivel de inicial por la demolición del aula.', true],
  ['No se declara explícitamente la disponibilidad física; se usa el resultado de búsqueda catastral', true],
  ['Solución técnica explícita; el documento no la identifica expresamente como MRR ni precisa su presupuesto.', true],
  ['Se omite el cero inicial del DNI al expresarlo como número.', false],
  ['Se marca «Otros supuestos»; los demás supuestos de la lista no están afirmados explícitamente.', false],
  ['El supuesto explícito para primaria corresponde al máximo por aula con proyecto.', false],
  ['Monto del presupuesto de obra; suma: 1200 + 300', false],
  ['Peligro 2 = Deslizamientos. Se asume el mismo orden que en 2.1.5.', false],
  ['Se asume el mismo orden que en 2.1.5; se infiere el grado medio.', true],
  ['Se asume que es la 1.ª meta de infraestructura de 8.06.', false],
  ['Se asume el orden del cuadro porque las filas no traen número.', false],
  ['Se asume que el orden de las unidades productoras coincide con el orden de las filas del documento.', false],
  ['Se asume que los bimestres 1 a 4 son los periodos 1 a 4.', false],
  ['Se asume que es un monto anual.', true],
  ['Se asume que es la 1.ª meta; se infiere el costo.', true],
  ['', false],
]) igual(`${esperado ? 'dudosa' : 'no dudosa'}: «${nota.slice(0, 60)}»`, notaDudosa(nota), esperado);

log('\nfilas con total y desglose (control del formato «total = suma de las partes»)');
{
  const e = await esquemaListo(registro.get('fte-ebr'));
  igual('se leen del formato (8.2.4: G303 = SUM(I303:O303))', e.sumasDeFila.find((r) => r.total === 'G303')?.partes, ['I303', 'K303', 'L303', 'M303', 'N303', 'O303']);
  const fuente = (cita, adjunto = 'a4') => ({ adjunto, nombre: '04_Diagnostico.docx', cita });
  const linea = '1 | 0 | 1 | Dirección de madera';
  const campo = (id, valor, cita, adjunto) => ({ id, hoja: 'FICHA', celda: id, opciones: [{ valor, fuentes: [fuente(cita, adjunto)] }] });
  const caso = () => [
    campo('G303', 1, linea),
    campo('I303', 0, linea),
    campo('K303', 1, 'se construyen 3 aulas de inicial (hoy hay una sola aula multiedad de madera)', 'a1'),
    campo('N303', 1, 'hoy hay una sola aula multiedad de madera', 'a1'),
    campo('O303', 1, linea),
  ];
  let campos = caso();
  const avisos = partesDeOtraLinea(e, campos, new Map());
  igual('quita las partes de otra línea si sin ellas la fila cuadra con su total', campos.map((c) => c.id), ['G303', 'I303', 'O303']);
  igual('y lo avisa', avisos.length === 1 && /K303 = 1 y N303 = 1/.test(avisos[0]), true);
  campos = caso().filter((c) => c.id !== 'O303');
  partesDeOtraLinea(e, campos, new Map());
  igual('si sin ellas tampoco cuadra, no toca nada', campos.map((c) => c.id), ['G303', 'I303', 'K303', 'N303']);
  campos = [campo('G289', 3, 'Aulas de primaria: 3'), campo('K289', 2, 'se construyen 2 aulas', 'a1'), campo('O289', 1, 'se demuele 1 aula', 'a1')];
  partesDeOtraLinea(e, campos, new Map());
  igual('una fila que ya cuadra no se toca', campos.length, 3);
}

log('\ncronograma más largo que las columnas del formato');
{
  const e = await esquemaListo(registro.get('fte-ebr'));
  const fuente = (cita) => ({ adjunto: 'a9', nombre: '09_Anexos.xlsx', cita });
  const caso = () => [
    { id: 'H823', hoja: 'FICHA', celda: 'H823', fila: 823, col: 8, opciones: [{ valor: 'meses', fuentes: [fuente('Tipo de periodo | meses')] }] },
    { id: 'H824', hoja: 'FICHA', celda: 'H824', fila: 824, col: 8, opciones: [{ valor: 17, fuentes: [fuente('Número de periodos | 17')] }] },
  ];
  let campos = caso();
  const avisos = agruparPeriodos(e, campos, new Map());
  igual('17 meses no caben en 12 columnas: 6 trimestres', campos.map((c) => c.opciones[0].valor), ['trimestres', 6]);
  igual('con la cuenta en la nota y un aviso', /17 ÷ 3/.test(campos[1].opciones[0].fuentes[0].nota) && avisos.length === 1, true);
  campos = caso();
  campos[1].opciones[0].valor = 10;
  agruparPeriodos(e, campos, new Map());
  igual('10 meses caben: no se toca', campos.map((c) => c.opciones[0].valor), ['meses', 10]);
  campos = [...caso(), { id: 'E830', hoja: 'FICHA', celda: 'E830', fila: 830, col: 5, opciones: [{ valor: 120000, fuentes: [fuente('Mes 1 | 120000')] }] }];
  agruparPeriodos(e, campos, new Map());
  igual('con montos por mes propuestos no se agrupa (lo avisa la revisión)', campos.map((c) => c.opciones[0].valor), ['meses', 17, 120000]);
  campos = caso().slice(1);
  agruparPeriodos(e, campos, new Map([['FICHA', new Map([['H823', 'meses']])]]));
  igual('el tipo ya escrito en la ficha se propone cambiar', campos.map((c) => [c.id, c.opciones[0].valor, c.estado ?? '']), [['H824', 6, ''], ['H823', 'trimestres', 'distinto']]);
  // La ficha ya se llenó con la regla (trimestres, 6): comparado con «17 meses» salía «distinto» sin serlo.
  campos = caso().map((c, i) => ({ ...c, actual: ['trimestres', 6][i], estado: 'distinto' }));
  let coinciden = 0;
  agruparPeriodos(e, campos, new Map([['FICHA', new Map([['H823', 'trimestres'], ['H824', 6]])]]), () => coinciden++);
  igual('la ficha ya dice 6 trimestres: no se propone nada y cuenta como coincidencia', [campos.length, coinciden], [0, 2]);
  campos = caso().map((c, i) => ({ ...c, actual: ['meses', 6][i], estado: 'distinto' }));
  agruparPeriodos(e, campos, new Map());
  igual('si solo coincide el número, el tipo se sigue proponiendo', campos.map((c) => c.id), ['H823']);
  igual('y la nota no se repite', (campos[0].opciones[0].fuentes[0].nota.match(/17 ÷ 3/g) ?? []).length, 1);
}

log('\nfila del cuadro con su total');
{
  const e = await esquemaListo(registro.get('fte-ebr'));
  const fila07 = (cita) => ({ adjunto: 'd07', nombre: '07_Diagnostico.pdf', cita });
  const linea = '10 | 0 | 0 | 4 | 0 | 6';
  const campos = [
    { id: 'G308', opciones: [{ valor: 4, fuentes: [{ adjunto: 'd04', nombre: '04.pptx', cita: 'Remodelación de 4 SS.HH.' }, { adjunto: 'd08', nombre: '08.xlsx', cita: 'SS.HH. existente 1; SS.HH. existente 2' }] }, { valor: 10, fuentes: [fila07(linea)] }] },
    { id: 'I308', opciones: [{ valor: 0, fuentes: [fila07(linea)] }] },
    { id: 'M308', opciones: [{ valor: 4, fuentes: [fila07(linea)] }] },
    { id: 'O308', opciones: [{ valor: 6, fuentes: [fila07(linea)] }] },
  ];
  const avisos = partesDeOtraLinea(e, campos, new Map());
  igual('el total que cuadra con su fila va primero (10, no la mención suelta 4)', campos[0].opciones.map((o) => o.valor), [10, 4]);
  igual('y no se quita ninguna parte', [campos.length, /cuadra con el desglose/.test(avisos[0] ?? '')], [4, true]);
  const s1 = (campo, valor, cita) => ({ campo, valor, cita });
  const numeros = [s1('I289', 0, '18 | 0 | 0 | 0 | 0 | 0 | 18'), s1('O289', 18, '18 | 0 | 0 | 0 | 0 | 0 | 18'), s1('I298', 0, '1 | 0 | 0 | 0 | 0 | 0 | 1'), s1('O298', 1, '1 | 0 | 0 | 0 | 0 | 0 | 1'), s1('I290', 0, '1 | 0 | 0 | 0 | 0 | 0 | 1')];
  igual('citas de solo números no hacen pasar una subtabla por copia de otra', copiasEntreGrupos(e, numeros).size, 0);
  const niveles = [
    s1('G289', 18, 'Aula de Educación Primaria | 18'), s1('I289', 0, '18 | 0 | 0 | 0 | 0 | 0 | 18'), s1('G290', 1, 'Laboratorios y/o Talleres | 1'),
    s1('G296', 15, 'Aula de Educación Secundaria | 15'), s1('G298', 1, 'Laboratorios y/o Talleres | 1'),
  ].map((d) => ({ ...d, pagina: 3 }));
  igual('una línea en común y otra que nombra «secundaria»: no es copia', copiasEntreGrupos(e, niveles).size, 0);
}

log('\nalternativas');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  igual('campo del numeral con gemelo «(Alternativa 2)» es de la 1', alternativaDe(salud, salud.porId.get('X520')), 1);
  igual('campo de la hoja de la alternativa 2', alternativaDe(salud, salud.porId.get('ALT2!X61')), 2);
  igual('rótulo «· alternativa 2» (anexo EBR)', [alternativaDe(ebr, ebr.porId.get('A5!L18')), alternativaDe(ebr, ebr.porId.get('A5!F7'))], [2, 1]);
  igual('campo común a todas', alternativaDe(ebr, ebr.porId.get('C964')), null);
  igual('«No hay alternativa 2.» dice que hay una sola', dicenUnaSola([{ nombre: 'a.xlsx', texto: 'Valor residual\t0.1\nNo hay alternativa 2.' }])?.cita, 'No hay alternativa 2.');
  igual('«Básica Alternativa» o «alternativa 1 y 2» no', dicenUnaSola([{ nombre: 'b', texto: 'CEBA: Básica Alternativa 275\nCostos de la alternativa 1 y la alternativa 2' }]), null);
  const texto = [
    '7. Impactos ambientales (iguales para las dos alternativas)',
    'Deterioro del suelo\tEjecución\tNegativo\tSí',
    '8. Alternativa 2',
    'Metas de infraestructura de la alternativa 2 (el resto de metas es igual a la alternativa 1): Consulta Externa: 28 ambientes; Plan de contingencia: 420 m2',
    'Plan de mantenimiento de infraestructura y equipamiento\t46 000',
  ].join('\n');
  igual('la línea nombra primero la alternativa 2', alternativaDeLinea(texto, 'Plan de contingencia: 420 m2'), 2);
  igual('una línea bajo «8. Alternativa 2»', alternativaDeLinea(texto, 'Plan de mantenimiento de infraestructura y equipamiento | 46 000'), 2);
  igual('bajo un título «iguales para las dos alternativas»', alternativaDeLinea(texto, 'Deterioro del suelo | Ejecución | Negativo'), 'comun');
  const datos = [
    { campo: 'X520', valor: 420, cita: 'Plan de contingencia: 420 m2' },
    { campo: 'ALT2!X61', valor: 420, cita: 'Plan de contingencia: 420 m2' },
  ];
  const r = mismaLineaEnDosAlternativas(salud, datos, texto);
  igual('la misma línea en las dos alternativas: se queda la que nombra', [...r.fuera], [0]);
  igual('sin texto del archivo no se decide', [...mismaLineaEnDosAlternativas(salud, datos, null).fuera], []);
  const dosVeces = [
    '4. Costos de la alternativa 1',
    'Rubro\tPrecio de mercado (S/)\tPrecio social (S/)',
    'Plan de mantenimiento de infraestructura y equipamiento\t46 000\t38 235',
    '8. Alternativa 2',
    'Costos de inversión de la alternativa 2 (solo por rubro, a precios de mercado):',
    'Plan de mantenimiento de infraestructura y equipamiento\t46 000',
  ].join('\n');
  igual('la línea está bajo las dos alternativas: es de las dos', alternativaDeLinea(dosVeces, 'Plan de mantenimiento de infraestructura y equipamiento 46 000'), null);
  const plan = [
    { campo: 'U561', valor: 46000, cita: 'Plan de mantenimiento de infraestructura y equipamiento 46 000' },
    { campo: 'ALT2!U103', valor: 46000, cita: 'Plan de mantenimiento de infraestructura y equipamiento 46 000' },
  ];
  igual('y se quedan los dos datos', [...mismaLineaEnDosAlternativas(salud, plan, dosVeces).fuera], []);
  igual('con la línea solo en la 1, el de la 2 sale', [...mismaLineaEnDosAlternativas(salud, plan, dosVeces.split('\n').slice(0, 3).join('\n')).fuera], [1]);
  const adjuntos = [{ id: 'd04', nombre: '04.pptx', texto: true, analisis: { estado: 'listo' } }, { id: 'd08', nombre: '08.xlsx', texto: true, analisis: { estado: 'listo' } }];
  const textos = { d04: 'Mantenimiento | 12,800.00 | 152,862.16', d08: 'Factor de corrección de O&M\t0.75\nNo hay alternativa 2.' };
  const p = await armarPropuesta({
    esquema: ebr,
    adjuntos,
    datosDe: async (id) => ({ version: 99, datos: id === 'd04' ? [{ campo: 'A5!L18', valor: 152862.16, cita: 'Mantenimiento | 12,800.00 | 152,862.16' }, { campo: 'A5!D9', valor: 0.75, cita: 'Factor de corrección de O&M 0.75' }] : [] }),
    textoDe: async (a) => textos[a.id],
    actuales: new Map(),
  });
  igual('«una sola alternativa»: no se propone el dato de la alternativa 2, sí el de la 1', p.campos.map((c) => c.id).sort(), ['A5!D9']);
  igual('y se avisa', p.avisos.some((a) => /una sola alternativa/.test(a) && /No hay alternativa 2/.test(a)), true);
  const fechas = await armarPropuesta({
    esquema: salud,
    adjuntos: [{ id: 'd01', nombre: '01.pdf', texto: true, analisis: { estado: 'listo' } }, { id: 'd04', nombre: '04.docx', texto: true, analisis: { estado: 'listo' } }],
    datosDe: async (id) => ({ version: 99, datos: id === 'd01' ? [{ campo: 'ALT2!I117', valor: '01/04/2028', cita: 'Inicio previsto de la obra: abril de 2028.' }] : [{ campo: 'ALT2!I117', valor: '01/04/2027', cita: 'Cronograma de la alternativa 2: inicio 01/04/2027' }] }),
    textoDe: async (a) => (a.id === 'd01' ? 'Resumen ejecutivo\nInicio previsto de la obra: abril de 2028.' : '8. Alternativa 2\nCronograma de la alternativa 2: inicio 01/04/2027, 11 periodos trimestrales.'),
    actuales: new Map(),
  });
  igual('en un campo de la alternativa 2 va primero la fecha de una línea de la alternativa 2', fechas.campos.find((c) => c.id === 'ALT2!I117')?.opciones.map((o) => o.valor), ['01/04/2027', '01/04/2028']);
}

log('\nfilas seguidas en una tabla sin rótulos');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const fila = (f, codigo, n) => [{ campo: `G!C${f}`, valor: codigo, cita: `${codigo} P.S.` }, { campo: `G!I${f}`, valor: n, cita: `${codigo} P.S. ${n}` }];
  const datos = [...fila(24, '00006102', 173), ...fila(25, '00006103', 129), ...fila(26, '00006091', 112), ...fila(28, '00006098', 87)];
  const otroDice = (v) => (id) => (id === 'G!C27' ? new Set([v]) : null);
  const r = filasCorridas(salud, datos, otroDice('00006098'));
  igual('filas 1, 2, 3 y 5: la 5 va en la 4', [...r.destino.values()], ['G!C27', 'G!I27']);
  igual('con aviso', /saltó la fila 4 de 5/.test(r.aviso ?? ''), true);
  igual('si otro archivo dice otra cosa en la fila 4, no se mueve', filasCorridas(salud, datos, otroDice('00009999')).destino.size, 0);
  igual('un archivo que empieza más abajo (sigue la lista de otro) no se mueve', filasCorridas(salud, [...fila(27, '00006098', 87), ...fila(28, '00006099', 50)]).destino.size, 0);
  igual('filas seguidas: nada que mover', filasCorridas(salud, [...fila(24, 'a', 1), ...fila(25, 'b', 2)]).destino.size, 0);
}

log('\nuna línea en dos filas');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const linea = 'Construcción de ambientes de patología clínica\tAmbiente\t3\t92 m2';
  const datos = [
    { campo: 'X509', valor: 92, cita: linea.replace(/\t/g, ' | ') },
    { campo: 'X510', valor: 92, cita: linea },
    { campo: 'T510', valor: 3, cita: linea },
  ];
  igual('la línea nombra «patología clínica»: sale la fila de anatomía patológica', [...lineaEnDosFilas(salud, datos)], [1, 2]);
  const ambas = [{ campo: 'X509', valor: 92, cita: 'Patología clínica y anatomía patológica: 92 m2 cada una' }, { campo: 'X510', valor: 92, cita: 'Patología clínica y anatomía patológica: 92 m2 cada una' }];
  igual('si nombra las dos, se quedan', lineaEnDosFilas(salud, ambas).size, 0);
  const ninguna = [{ campo: 'X509', valor: 92, cita: 'Ambientes nuevos: 92 m2 en total' }, { campo: 'X510', valor: 92, cita: 'Ambientes nuevos: 92 m2 en total' }];
  igual('si no nombra ninguna, no se toca', lineaEnDosFilas(salud, ninguna).size, 0);
  const tipoYNumero = [{ campo: 'ALT2!I118', valor: 'trimestres', cita: '11 periodos trimestrales' }, { campo: 'ALT2!I119', valor: 11, cita: '11 periodos trimestrales' }];
  igual('datos distintos de una misma línea (tipo y número de periodos) se quedan', lineaEnDosFilas(salud, tipoYNumero).size, 0);
  const et = 'Expediente técnico: 01/07/2027 a 31/12/2027';
  const dosCuadros = [{ campo: 'Y538', valor: '01/07/2027', cita: et }, { campo: 'AA538', valor: '31/12/2027', cita: et }, { campo: 'U564', valor: 412600, cita: et }, { campo: 'AC564', valor: '01/07/2027', cita: et }];
  igual('la misma línea en el cronograma físico y en el resumen financiero (otro cuadro) se queda', lineaEnDosFilas(salud, dosCuadros).size, 0);
  igual('siglas: «Contratación del ET 2» nombra «Contratación del Expediente Técnico»', primera(await armarPropuesta({
    esquema: salud,
    adjuntos: ['a', 'b'].map((id) => ({ id, nombre: `${id}.pdf`, analisis: { estado: 'listo' } })),
    datosDe: async (id) => ({ version: 99, datos: id === 'a' ? [{ campo: 'N212', valor: 7, cita: 'fase de ejecución de 23 meses (expediente técnico 7 meses y ejecución física 16 meses)' }] : [{ campo: 'N212', valor: 2, cita: 'Contratación del ET 2' }] }),
    actuales: new Map(),
  }), 'N212'), 2);
}

log('\ndescripción con más detalle');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const general = 'Terreno nuevo en el distrito de Pachacámac, transferido en donación por la Municipalidad Distrital de Pachacámac al MINSA.';
  const detallada = 'Predio municipal ubicado en la Mz. K, Lote 1, Av. Víctor Malásquez km 4.5, sector Portada II. Área inscrita: 3 250.00 m².';
  const p = await armarPropuesta({
    esquema: salud,
    adjuntos: ['a', 'b'].map((id) => ({ id, nombre: `${id}.pdf`, analisis: { estado: 'listo' } })),
    datosDe: async (id) => ({ version: 99, datos: [{ campo: 'J!B8', valor: id === 'a' ? general : detallada, cita: id === 'a' ? 'El terreno cumple con criterios de localización.' : 'Área inscrita: 3 250.00 m2' }] }),
    actuales: new Map(),
  });
  igual('en una descripción va primero la que trae la dirección, el lote y el área', primera(p, 'J!B8'), detallada);
}

log('\nperiodo que nombra la cita');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const fuente = { adjunto: 'd04', nombre: '04.docx', cita: 'D. Campañas de difusión: T10 28 500' };
  const conTipo = (tipo) => {
    const porCampo = new Map([['AB602', [{ valor: 28500, fuentes: [{ ...fuente }] }]]]);
    if (tipo) porCampo.set('I576', [{ valor: tipo, fuentes: [{ adjunto: 'd04', nombre: '04.docx', cita: `Tipo de periodo: ${tipo}` }] }]);
    const avisos = periodoNombrado(salud, porCampo);
    return { ids: [...porCampo.keys()].filter((id) => id !== 'I576'), avisos };
  };
  const t = conTipo('Trimestral');
  igual('«T10» en la columna del periodo 12: va al periodo 10', t.ids, ['X602']);
  igual('con aviso', /periodo 10/.test(t.avisos[0] ?? ''), true);
  igual('sin tipo de periodo conocido no se mueve', conTipo(null).ids, ['AB602']);
  igual('tipo mensual y la cita en trimestres: no se mueve', conTipo('Mensual').ids, ['AB602']);
}

log('\nqué opción va primero en un conflicto');
{
  const e = await esquemaListo(registro.get('fte-ebr'));
  const armar = (porArchivo, corrigen = []) =>
    armarPropuesta({
      esquema: e,
      adjuntos: Object.keys(porArchivo).map((id) => ({ id, nombre: `${id}.pdf`, analisis: { estado: 'listo' } })),
      datosDe: async (id) => ({ version: 99, datos: porArchivo[id], ...(corrigen.includes(id) ? { corrige: true } : {}) }),
      actuales: new Map(),
    });
  let p = await armar({
    r1: [{ campo: 'C964', valor: 'Acta de compromiso (archivo 10)', cita: '(acta de compromiso en el archivo 10)' }],
    r2: [{ campo: 'C964', valor: 'Acta de compromiso (archivo 10)', cita: 'ver acta de compromiso' }],
    a10: [{ campo: 'C964', valor: 'Acta de Compromiso N.° 018-2026-MINEDU/VMGI-DRELM-UGEL.05', cita: 'ACTA DE COMPROMISO N° 018-2026' }],
  });
  igual('el documento identificado (con su número) antes que dos menciones genéricas', primera(p, 'C964'), 'Acta de Compromiso N.° 018-2026-MINEDU/VMGI-DRELM-UGEL.05');
  p = await armar({
    r1: [{ campo: 'N144', valor: 'Las Flores', cita: 'AA.HH. Las Flores' }],
    r2: [{ campo: 'N144', valor: 'Las Flores', cita: 'Las Flores' }],
    r3: [{ campo: 'N144', valor: 'Las Flores de Primavera', cita: 'localidad Las Flores de Primavera' }],
  });
  igual('el texto que precisa a otro va primero («Las Flores de Primavera» frente a «Las Flores»)', primera(p, 'N144'), 'Las Flores de Primavera');
  p = await armar(
    {
      d07: [{ campo: 'L203', valor: 6542.09, cita: 'Área del levantamiento: 6,542.09 m2' }],
      d09: [{ campo: 'L203', valor: 6524.09, cita: 'debe decir 6,524.09 m2' }],
    },
    ['d09'],
  );
  igual('la fe de erratas que corrige ese dato va primero', primera(p, 'L203'), 6524.09);
  p = await armar(
    {
      d02: [{ campo: 'F615', valor: 47, cita: 'Inicial: 47' }],
      d03: [{ campo: 'F615', valor: 47, cita: 'Estudiantes de inicial: 47' }],
      d10: [{ campo: 'F615', valor: 18, cita: 'Por favor usen 18 para 3 años' }],
    },
    ['d10'],
  );
  igual('un correo que corrige OTRO dato (18 niños de 3 años) no pasa delante del total (47)', primera(p, 'F615'), 47);
  p = await armar({ x02: [{ campo: 'F615', valor: 41, cita: 'Camión 2E 12 10 11 41 13' }], x08: [{ campo: 'F615', valor: 14, cita: 'el jueves fueron 14' }] }, ['x08']);
  igual('cifras cambiadas de lugar (41 → 14): la fe de erratas va primero aunque no se parezca en tamaño', primera(p, 'F615'), 14);
  p = await armar({ x02: [{ campo: 'F615', valor: 120, cita: 'Inicial: 120' }], x08: [{ campo: 'F615', valor: 35, cita: 'DEBE DECIR: 35 estudiantes' }] }, ['x08']);
  igual('la cita dice «debe decir»: la fe de erratas va primero aunque el número sea otro', primera(p, 'F615'), 35);
  p = await armar({ x02: [{ campo: 'F615', valor: 47, cita: 'Inicial: 47' }], x08: [{ campo: 'F615', valor: 74, cita: 'usen 74 para el aforo' }] }, ['x08']);
  igual('cifras cambiadas pero dentro de la mitad y el doble: igual va primero (regla de siempre)', primera(p, 'F615'), 74);
  p = await armar({ x02: [{ campo: 'F615', valor: 205, cita: 'Población afectada: 205' }], x08: [{ campo: 'F615', valor: 18, cita: 'usen 18 para 3 años' }] }, ['x08']);
  igual('otro número sin «debe decir» ni cifras cambiadas: no pasa delante', primera(p, 'F615'), 205);
}

log('\nmarcas que una línea general pone en muchas filas');
{
  const s2 = await esquemaListo(registro.get('fte-salud'));
  const datos = ['J!I80', 'J!I81', 'J!I82', 'J!I83'].map((campo) => ({ campo, valor: 'X', cita: 'Cargas y gravámenes: ninguno.' }));
  igual('«Cargas y gravámenes: ninguno.» no marca cuatro variables del terreno', [...marcasSinNombrar(s2, datos)], [0, 1, 2, 3]);
  const conNombre = [...datos, { campo: 'J!I84', valor: 'X', cita: 'Cargas y gravámenes: ninguno.' }];
  conNombre[0] = { ...conNombre[0], cita: 'Suelos que presentan fenómenos de licuefacción: no' };
  igual('si la línea nombra la fila, esa marca queda', marcasSinNombrar(s2, conNombre).has(0), false);
  igual('dos filas con la misma línea no bastan para descartar', marcasSinNombrar(s2, datos.slice(0, 2)).size, 0);
}

log('\nfila con «Sí» y «No» marcadas');
{
  const s2 = await esquemaListo(registro.get('fte-salud'));
  const f = (nombre, cita) => ({ adjunto: nombre, nombre, cita });
  let porCampo = new Map([
    ['J!H40', [{ valor: 'X', fuentes: [f('01', 'hoy tiene zonificación residencial RDM')] }]],
    ['J!I40', [{ valor: 'X', fuentes: [f('04', 'Zonificación compatible para salud: NO (zonificación vigente RDM)')] }]],
  ]);
  let avisos = marcasOpuestas(s2, porCampo);
  igual('se queda la marca cuya cita responde la pregunta de la fila', [...porCampo.keys()], ['J!I40']);
  igual('y se avisa', avisos.length === 1 && /Se propone «No»/.test(avisos[0]), true);
  porCampo = new Map([
    ['J!H40', [{ valor: 'X', fuentes: [f('01', 'sí')] }]],
    ['J!I40', [{ valor: 'X', fuentes: [f('04', 'no')] }]],
  ]);
  avisos = marcasOpuestas(s2, porCampo);
  igual('si ninguna responde mejor, ninguna se propone', [porCampo.size, /elige en la ficha/.test(avisos[0] ?? '')], [0, true]);
}

log('\n«No aplica» en un campo condicional');
{
  const e = await esquemaListo(registro.get('fte-ebr'));
  igual('18.5 «Si es el caso…»: «No aplica» no se propone', noAplicaEnCondicional(e.porId.get('M959'), { valor: 'No aplica (I.E. pública de gestión directa)' }), true);
  igual('alternativa 2: «No se plantea una segunda alternativa» no se propone', noAplicaEnCondicional(e.porId.get('F479'), { valor: 'No se plantea una segunda alternativa: el terreno no lo permite' }), true);
  igual('un dato de verdad en ese campo sí', noAplicaEnCondicional(e.porId.get('M959'), { valor: 'Asociación Educativa Los Andes' }), false);
  igual('en un campo que no es condicional, «No aplica» queda (lo decide la revisión)', noAplicaEnCondicional(e.porId.get('G31') ?? { etiqueta: 'Responsabilidad funcional' }, { valor: 'No aplica' }), false);
}

log('\ncolumna de un cuadro ancho');
{
  const texto = [
    'Servicio | Oferta',
    'sin PI',
    'H1 | H2 | H3 | H4 | H5 | I1 | I2 | I3 | I4 | E1 | E2 | E3 | E4',
    'Medicina General | 29 952 | 6 | 1 560 | 0.8 | 1 248 | 4 | 3 | 12 | 3 744 | 4 | 3 | 12 | 3 744 | 4',
    'Odontología General | 4 992 | 2 | 1 560 | 0.8 | 1 248 | 2 | 1 | 12 | 3 744 | 2 | 1 | 12 | 3 744 | 2',
  ].join('\n');
  const cita = 'Odontología General | 4 992 | 2 | 1 560 | 0.8 | 1 248 | 2 | 1…';
  igual('I4 sale de la columna I4 aunque el encabezado venga partido', valorDeColumna(texto, { columna: 'I4 = estándar de rendimiento del ambiente' }, cita), { valor: 2, codigo: 'I4' });
  igual('E1 también', valorDeColumna(texto, { columna: 'E1 = cantidad de ambientes equipados' }, cita)?.valor, 1);
  igual('sin código en la columna no se toca', valorDeColumna(texto, { columna: 'Atenciones' }, cita), null);
  igual('una fila que no está en el texto no se toca', valorDeColumna(texto, { columna: 'I4 = x' }, 'Pediatría | 1 | 2'), null);
}

log('\ncolumna de un periodo en un cuadro por años');
{
  const e = await esquemaListo(registro.get('fte-ebr'));
  const fila = (r, ...n) => [r, ...n].join('\t');
  const texto = [
    'Educación Primaria: demanda efectiva por grado (año 0 = 2025)',
    fila('Grado / Año', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10),
    fila('Demanda 2do Grado', 110, 110, 111, 111, 112, 112, 113, 113, 114, 114, 114),
    fila('Demanda 3er Grado', 109, 109, 110, 110, 111, 111, 112, 112, 113, 113, 113),
    '',
    'Educación Secundaria: demanda efectiva por grado (año 0 = 2025)',
    fila('Grado / Año', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10),
    fila('Demanda 2do Grado', 110, 110, 111, 111, 112, 112, 113, 113, 114, 114, 114),
    fila('Demanda 3er Grado', 108, 108, 109, 109, 110, 110, 111, 111, 112, 112, 112),
  ].join('\n');
  const sec = { distintivas: palabrasDistintivas(e.titulos, '14.2.3') };
  const p1 = { columna: 'Periodo 1', seccion: '14.2.3' };
  igual('palabras propias de 14.2.3 frente a 14.2.1 y 14.2.2', sec.distintivas, ['secundaria']);
  igual('cita corrida (saltó el año 0 y el 1): Periodo 1 = la columna «1»', valorDeColumna(texto, p1, 'Demanda 2do Grado 111 111 112 112 113 113 114 114 114 114', sec), { valor: 110, codigo: 'Periodo 1' });
  igual('dos cuadros con el mismo rótulo y números distintos: el del título del numeral', valorDeColumna(texto, { ...p1, columna: 'Periodo 3' }, 'Demanda 3er Grado 109 109 110 110 111 111 112 112 112 112', sec)?.valor, 109);
  igual('sin palabras que los distingan, no se toca', valorDeColumna(texto, p1, 'Demanda 3er Grado 109 109 110 110', {}), null);
  igual('cita tal cual y unidad distinta (Año / Periodo): se respeta la lectura', valorDeColumna(texto, p1, 'Demanda 2do Grado 110 110 111 111 112', sec), null);
  const meses = [fila('Componente', 'Mes 1', 'Mes 2', 'Mes 3', 'Mes 4'), fila('Infraestructura', 100, 200, 300, 400)].join('\n');
  igual('encabezado en meses y columna «Periodo»: no se toca', valorDeColumna(meses, p1, 'Infraestructura 600 400', {}), null);
  igual('montos de un cronograma con tipo de periodo variable: no se toca', valorDeColumna(texto, p1, 'Demanda 2do Grado 111 111 112', { ...sec, variable: true }), null);
  const anos = [fila('Rubro', 'Año 1', 'Año 2', 'Año 3', 'Año 4'), fila('Mantenimiento', 1000, 1100, 1200, 1300)].join('\n');
  igual('misma unidad («Año 2» ⇄ «Año 2»): se corrige aunque la cita sea literal', valorDeColumna(anos, { columna: 'Año 2' }, 'Mantenimiento | 1000 | 1100 | 1200', {}), { valor: 1100, codigo: 'Año 2' });
}

log('\nfilas sin rótulo');
{
  const s = await esquemaListo(registro.get('fte-salud'));
  igual('G2.1.2: cada fila dice cuál es', ['G!B92', 'G!C93', 'G!E99'].map((id) => s.nombre(s.porId.get(id))), ['N° (fila 1 de 8)', 'Principales referencias (fila 2 de 8)', 'Cantidad (fila 8 de 8)']);
  const e = await esquemaListo(registro.get('fte-ebr'));
  igual('5.2: el rótulo de la fila no viene del 5.1 de al lado', ['L106', 'L107', 'L108'].map((id) => e.nombre(e.porId.get(id)).replace(/^.*\(/, '(')), ['(fila 1 de 3)', '(fila 2 de 3)', '(fila 3 de 3)']);
}

log('\nvalores que dicen que no hay dato');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const k48 = salud.porId.get('J!K48');
  const d48 = salud.porId.get('J!D48');
  igual('«No especificada» no es un dato', validar(k48, 'No especificada').ok, false);
  igual('«Sin información» tampoco', validar(k48, 'Sin información').ok, false);
  igual('una cita que dice que el dato no se menciona no respalda nada', validar(d48, 'No', 'No se menciona en el documento').ok, false);
  igual('«No» en una lista Sí/No sí es un dato', validar(d48, 'No', 'Heladas | No | - | -').ok, true);
  igual('«Ninguno» sigue siendo una respuesta', validar(k48, 'Ninguno').ok, true);
  const { codigoSinCita } = await import('../../backend/llenado/valores.mjs');
  const prosa = 'horas con rol de Puerta de Entrada, RENIPRESS 00006092); el C.S. referirá a su vez a la zona sanitaria,';
  igual('un RENIPRESS que no está en su cita no va (aunque esté en la misma línea de texto corrido)', codigoSinCita('00006092', 'el C.S. referirá a su vez a la zona sanitaria', prosa), true);
  igual('con el código en la cita, sí', codigoSinCita('00006092', 'C.S. Portada de Manchay | 00006092', prosa), false);
  igual('la cita sin los ceros de la izquierda, también', codigoSinCita('00006092', 'C.S. Portada de Manchay (RENIPRESS 6092)'), false);
  igual('otro número que contiene las cifras no cuenta', codigoSinCita('00006092', 'Población asignada: 160921'), true);
  igual('una cita recortada no se puede comparar: se queda', codigoSinCita('00006092', 'Con el proyecto, los cuatro puestos vinculados referirán al C.S. Portada de Manchay (destino…'), false);
  const cuadro = 'N° | RENIPRESS | Establecimiento | Categoría | Distancia | Tiempo\n5 | 00004499 | Puesto de Salud Matibamba | I-1 | 21.4 | 75';
  igual('un tramo de celdas de la fila que trae el código en otra celda: sí', codigoSinCita('00004499', 'Puesto de Salud Matibamba | I-1 | 21.4 | 75', cuadro), false);
  igual('un tramo de celdas de otra fila: no', codigoSinCita('00004498', 'Puesto de Salud Matibamba | I-1 | 21.4 | 75', cuadro + '\n4 | 00004498 | Puesto de Salud Huagal | I-1 | 9.8 | 30'), true);
  igual('de una imagen, un tramo de celdas no se puede comprobar: se queda', codigoSinCita('00004499', 'Puesto de Salud Matibamba | I-1 | 21.4 | 75', null), false);
  const p = await armarPropuesta({
    esquema: salud,
    adjuntos: [{ id: 'a', nombre: 'foto.jpg', analisis: { estado: 'listo' } }],
    datosDe: async () => ({ version: 99, datos: [{ campo: 'J!K48', valor: 'No especificada', cita: 'Diseño sismorresistente según la norma E.030' }, { campo: 'J!O48', valor: 'Diseño sismorresistente según la norma E.030', cita: 'Diseño sismorresistente según la norma E.030' }] }),
    actuales: new Map(),
  });
  igual('un análisis anterior con «No especificada» no la propone', [primera(p, 'J!K48'), primera(p, 'J!O48')], [undefined, 'Diseño sismorresistente según la norma E.030']);
}

log('\ncantidad con su unidad');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const n221 = salud.porId.get('N221');
  igual('«10 años (120 meses)» en «N° Meses» es 120', validar(n221, '10 años (120 meses)').valor, 120);
  igual('«10 años» solo no se convierte', validar(n221, '10 años').valor, '10 años');
  const p = await armarPropuesta({
    esquema: salud,
    adjuntos: ['a', 'b'].map((id) => ({ id, nombre: `${id}.pdf`, analisis: { estado: 'listo' } })),
    datosDe: async (id) => ({ version: 99, datos: [{ campo: 'N221', valor: id === 'a' ? '10 años (120 meses)' : '120', cita: id === 'a' ? 'fase de funcionamiento de 10 años (120 meses)' : 'Fase de funcionamiento\t120' }] }),
    actuales: new Map(),
  });
  const n = p.campos.find((x) => x.id === 'N221');
  igual('los dos archivos dicen lo mismo: una sola opción, sin conflicto', [n?.opciones.length, n?.conflicto], [1, false]);
}

log('\nfe de erratas que nombra el documento de paso');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const dos = (deFe, deOtro) =>
    armarPropuesta({
      esquema: salud,
      adjuntos: ['fe', 'otro'].map((id) => ({ id, nombre: `${id}.pdf`, analisis: { estado: 'listo' } })),
      datosDe: async (id) => ({ version: 99, corrige: id === 'fe', datos: [{ campo: 'T673', valor: id === 'fe' ? deFe : deOtro, cita: id === 'fe' ? deFe : deOtro }] }),
      actuales: new Map(),
    });
  igual('va primero el documento con su número, no la mención de paso del correo', primera(await dos('Acta de Compromiso de O&M', 'Acta de Compromiso N° 027-2026-DIRIS-LS/DG'), 'T673'), 'Acta de Compromiso N° 027-2026-DIRIS-LS/DG');
  igual('si nada la precisa, la fe de erratas sigue primero', primera(await dos('Convenio con la DIRIS Lima Sur', 'Acta de la Municipalidad de Pachacámac'), 'T673'), 'Convenio con la DIRIS Lima Sur');
}

log('\nfila repetida en una tabla sin rótulos');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const ex = new Extractor({ proveedor: null, ficha: 'FTE Salud' });
  const fila = (f, cod, nums) => {
    const cita = `${cod} Puesto de Salud ${nums.join(' ')}`;
    return [{ c: `G!C${f}`, v: cod, cita }, ...nums.map((n, j) => ({ c: `G!${'IJK'[j]}${f}`, v: n, cita }))];
  };
  const e = { datos: [...fila(24, '00004497', [30, 33, 31]), ...fila(25, '00004498', [26, 27, 25]), ...fila(26, '00004496', [17, 19, 18]), ...fila(27, '00004496', [17, 19, 18]), ...fila(28, '00004495', [20, 21, 21])], filas: [], totales: [] };
  ex.correrFilasRepetidas(salud, ['G1.3'], e, Date.now());
  const r = ex.revisar(salud, ['G1.3'], e, { resumen: '', t0: Date.now() });
  const de = (id) => r.datos.find((d) => d.campo === id)?.valor;
  igual('sale la repetida y la de abajo sube: la última queda libre', [de('G!C26'), de('G!C27'), de('G!I27'), de('G!C28')], ['00004496', '00004495', 20, undefined]);
  igual('la repetida queda anotada como descartada', r.descartados.filter((d) => d.motivo === 'fila repetida de otra fila').length, 4);
  const sin = { datos: [...fila(24, '00004497', [30, 33, 31]), ...fila(26, '00004496', [17, 19, 18])], filas: [], totales: [] };
  ex.correrFilasRepetidas(salud, ['G1.3'], sin, Date.now());
  igual('sin fila repetida no se mueve nada aquí (lo decide la propuesta, con los demás archivos)', sin.datos.filter((d) => d.c === 'G!C26').length, 1);
}

log('\nfilas iguales que el formato distingue con su rótulo');
{
  const rural = await esquemaListo(registro.get('fte-saneamiento-rural'));
  const ex = new Extractor({ proveedor: null, ficha: 'FTE Saneamiento Rural' });
  const fila = (f, rotulo, fechas, q) => {
    const cita = `${rotulo} ${fechas.join(' ')} ${q}`;
    return [{ c: `INVE!I${f}`, v: fechas[0], cita }, { c: `INVE!J${f}`, v: fechas[1], cita }, { c: `INVE!M${f}`, v: q, cita }];
  };
  const obra = ['05/04/2027', '30/09/2027'];
  const e = { datos: [...fila(147, 'Supervisión de la obra', obra, 0.2), ...fila(148, 'Supervisión del componente social', obra, 0.2), ...fila(150, 'Liquidación', ['06/09/2027', '30/09/2027'], 1)], filas: [], totales: [] };
  ex.correrFilasRepetidas(rural, ['3.6.3.F'], e, Date.now());
  const r = ex.revisar(rural, ['3.6.3.F'], e, { resumen: '', t0: Date.now() });
  igual('la supervisión social lleva las mismas fechas que la de la obra y no se descarta', ['INVE!I148', 'INVE!M148', 'INVE!M150'].map((id) => r.datos.find((d) => d.campo === id)?.valor), ['05/04/2027', 0.2, 1]);
  const dos = (f) => [['D', 'Construcción'], ['F', 'Reservorio'], ['H', 'und'], ['I', 1], ['J', 64200]].map(([c, v]) => ({ c: `INVE!${c}${f}`, v, cita: 'Construcción Reservorio und 1 64 200' }));
  const r2 = ex.revisar(rural, ['3.6.1.A'], { datos: [...dos(12), ...dos(13)], filas: [], totales: [] }, { resumen: '', t0: Date.now() });
  igual('en una lista numerada la fila repetida sí sobra', r2.datos.filter((d) => /13$/.test(d.campo)).length, 0);
}

log('\ncronogramas: una sola fecha para todos y cuadros de un solo activo');
{
  const rural = await esquemaListo(registro.get('fte-saneamiento-rural'));
  const d = (campo, valor, cita) => ({ campo, valor, cita });
  const una = 'Intangibles (componente social) 05/04/2027 24/09/2027';
  const fechas = [139, 140].flatMap((f) => [d(`INVE!I${f}`, '05/04/2027', una), d(`INVE!J${f}`, '24/09/2027', una)]);
  const alineadas = alinearNumeradas(rural, new Map([['a', fechas]])).get('a') ?? fechas;
  igual('la misma fecha para cada intangible se queda en todos', alineadas.map((x) => x.campo), ['INVE!I139', 'INVE!J139', 'INVE!I140', 'INVE!J140']);
  const costos = [['Captación subterránea', 12], ['Línea de conducción', 13]].flatMap(([v, f]) => [d(`INVE!D${f}`, 'Construcción', v), d(`INVE!F${f}`, v, v)]);
  const ubs = 'Unidad Básica de Saneamiento (UBS)';
  const costosUbs = [d('INVE!D31', 'Construcción', ubs), d('INVE!F31', ubs, ubs)];
  const crono = [d('INVE!L93', 1, 'Captación subterránea;und;1;;1;;'), d('INVE!M94', 1500, 'Línea de conducción;ml;1 500;;;1 500;'), d('INVE!M95', 20, `${ubs};und;34;;;20;14`), d('INVE!N95', 14, `${ubs};und;34;;;20;14`)];
  const van = seguirNombres(rural, new Map([['p', [...costos, ...costosUbs]], ['c', crono]])).get('c') ?? crono;
  igual('las UBS listadas tras el agua van en su cronograma', van.map((x) => x.campo), ['INVE!L93', 'INVE!M94', 'INVE!M111', 'INVE!N111']);
}

log('\ncuadros por centro poblado (lugares.mjs)');
{
  const { cadaUnoEnSuLugar } = await import('../../backend/llenado/lugares.mjs');
  const rural = await esquemaListo(registro.get('fte-saneamiento-rural'));
  const d = (campo, valor, cita) => ({ campo, valor, cita });
  const lugares = [d('N39', 'Paccha Alta', 'Paccha Alta'), d('N40', 'Alto Paccha Alta', 'Alto Paccha Alta')];
  const linea = 'Alto Paccha Alta | Sistema de saneamiento básico | Población | 12 %';
  const mal = [d('GEST!C15', 'SISTEMA DE SANEAMIENTO BÁSICO', linea), d('GEST!E15', 'Población', linea)];
  const ids = (m, k) => m.get(k)?.map((x) => x.campo);
  igual('la fila del segundo centro poblado pasa a su cuadro, desde la primera fila', ids(cadaUnoEnSuLugar(rural, new Map([['a', [...lugares, ...mal]]])), 'a'), ['N39', 'N40', 'GEST!C17', 'GEST!E17']);
  const yaEsta = d('GEST!C17', 'SISTEMA DE SANEAMIENTO BÁSICO', linea);
  igual('si ya está en su cuadro, la de más se quita', ids(cadaUnoEnSuLugar(rural, new Map([['a', [...lugares, ...mal, yaEsta]]])), 'a'), ['N39', 'N40', 'GEST!C17']);
  igual('si solo otro archivo lo llenó, se suma al cuadro de su lugar', ids(cadaUnoEnSuLugar(rural, new Map([['a', [...lugares, ...mal]], ['b', [yaEsta]]])), 'a'), ['N39', 'N40', 'GEST!C17', 'GEST!E17']);
  igual('la fila de su propio centro poblado no se toca', cadaUnoEnSuLugar(rural, new Map([['a', [...lugares, d('GEST!C12', 'x', 'Paccha Alta | Sistema de agua | JASS')]]])).size, 0);
  const metas = d('ALTE!J83', 34, 'Unidad Básica de Saneamiento (UBS) | und | 34');
  const titulo = 'Metas del componente\nUBS de Alto Paccha Alta\nActivo | Unidad | Cantidad\nUnidad Básica de Saneamiento (UBS) | und | 34';
  igual('sin nombre en la cita, manda el título del cuadro', ids(cadaUnoEnSuLugar(rural, new Map([['a', [...lugares, metas]]]), new Map([['a', titulo]])), 'a'), ['N39', 'N40', 'ALTE!J89']);
  igual('si nada nombra el lugar, se queda', cadaUnoEnSuLugar(rural, new Map([['a', [...lugares, metas]]])).size, 0);
  igual('una ficha sin cuadros por lugar no cambia', cadaUnoEnSuLugar(await esquemaListo(registro.get('fte-saneamiento-urbano')), new Map([['a', lugares]])).size, 0);
}

log('\nla vuelta que completa no copia un texto en otra columna de la fila');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const ex = new Extractor({ proveedor: null, ficha: 'FTE Salud' });
  const medida = 'Diseño sismorresistente según la norma E.030';
  ex.extraerBloques = async () => ({
    datos: [{ c: 'J!I48', v: medida, cita: medida }, { c: 'J!I57', v: 'Muro de contención y canal de derivación', cita: 'Muro de contención y canal de derivación' }, { c: 'J!E57', v: 'Medio', cita: 'Flujos de lodo | Sí | Medio' }],
    filas: [], totales: [], incompletos: [], falla: null,
  });
  const e = { datos: [{ c: 'J!O48', v: medida, cita: medida }, { c: 'J!D48', v: 'Sí', cita: 'Sismos | Sí' }], filas: [], totales: [] };
  const r = await ex.completarBloques(salud, ['J6'], null, null, [], e, [], true);
  igual('la medida ya puesta en O48 no se copia en I48; lo nuevo sí entra', r.datos.map((d) => d.c), ['J!I57', 'J!E57']);
}

log('\ncolumna de un número solo (edades) en un cuadro ancho');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const n27 = salud.porId.get('G!N27'); // columna «5» (5 años)
  const texto = [
    'Población asignada por establecimiento y edad – 2026',
    'RENIPRESS\tEstablecimiento\tRol\t0\t1\t2\t3\t4\t5\tTOTAL',
    '00004496\tPuesto de Salud Tinyayoc\tVinculado\t17\t19\t19\t19\t19\t18\t111',
    '00004495\tPuesto de Salud Huagal\tVinculado\t20\t21\t21\t21\t20\t19\t122',
  ].join('\n');
  igual('la cita copia la línea sin el código: el 5 sale de la columna «5»', valorDePeriodo(texto, n27, 'Puesto de Salud Huagal\tVinculado\t20\t21\t21')?.valor, 19);
  igual('también si la cita empieza por el código', valorDePeriodo(texto, n27, '00004495\tPuesto de Salud Huagal\tVinculado\t20')?.valor, 19);
  const enMeses = texto.replace('\t0\t1\t2\t3\t4\t5\t', '\tMes 0\tMes 1\tMes 2\tMes 3\tMes 4\tMes 5\t');
  igual('un encabezado en meses no responde una columna de un número solo', valorDePeriodo(enMeses, n27, 'Puesto de Salud Huagal\tVinculado\t20\t21\t21'), null);
}

log('\ncita «rótulo: número (año k)» en un cuadro por años');
{
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  const texto = ['Educación Secundaria: demanda efectiva por grado (año 0 = 2025)', 'Grado / Año\t0\t1\t2\t3\t4\t5', 'Demanda 2do Grado\t110\t110\t111\t111\t112\t112'].join('\n');
  igual('«Demanda 2do Grado: 111 (año 1)» con el valor del año 2: va el del año 1', valorDePeriodo(texto, ebr.porId.get('G583'), 'Demanda 2do Grado: 111 (año 1)')?.valor, 110);
  igual('si ya es el de su año, no cambia', valorDePeriodo(texto, ebr.porId.get('H583'), 'Demanda 2do Grado: 111 (año 2)')?.valor, 111);
}

log('\nfe de erratas: todas sus líneas con cifras van a la repesca');
{
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  const ex = new Extractor({ proveedor: null, ficha: 'FTE EBR' });
  let pedido = '';
  ex.pedir = async (prompt) => ((pedido = prompt), { numerales: ['8', '9'] });
  const texto = 'Asunto: FE DE ERRATAS\nEl área correcta del levantamiento es 6,524.09 m2, como figura en el plano.\nPor favor usen 6,524.09 m2 en la ficha.';
  const e = { datos: [{ c: 'F380', v: 6524.09, cita: 'el área correcta es 6,524.09 m2' }], filas: [], totales: [] };
  await ex.repescar(ebr, { texto }, null, ['9'], e, null, false);
  igual('sin fe de erratas, la línea ya usada no va a la repesca', /6,524\.09/.test(pedido), false);
  const con = await ex.repescar(ebr, { texto }, null, ['9'], e, null, true);
  igual('con fe de erratas, va también la línea usada y sale el numeral que faltaba', [con.bloques, /6,524\.09/.test(pedido), /corrige datos de otros archivos/.test(pedido)], [['8'], true, true]);
}

log('\nla misma marca en dos columnas gemelas de una fila');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const texto = [
    'ES de referencia | RENIPRESS | Tiempo | Distancia | Vía | Comunicación | Traslado | UPSS que refiere',
    'C.S. San Marcos (I-4) | 00004501 | 1 h 40 min | 48 km | Afirmado | Celular del ES | Ambulancia ES | Partos, emergencias, ecografía, rayos X',
    'Hospital Regional Docente de Cajamarca (II-2) | 00004535 | 3 h 30 min | 112 km | Pista | Celular del ES | Ambulancia ES | Especialidades, internamiento',
  ].join('\n');
  const datos = [
    { campo: 'G!H44', valor: '1 h 40 min', cita: '1 h 40 min | 48 km' },
    { campo: 'G!M44', valor: 'X', cita: 'Partos, emergencias, ecografía, rayos X' },
    { campo: 'G!Q44', valor: '3 h 30 min', cita: '3 h 30 min | 112 km' },
    { campo: 'G!T44', valor: 'X', cita: 'Especialidades, internamiento' },
    { campo: 'G!W44', valor: 'X', cita: 'Especialidades, internamiento' },
    { campo: 'G!K44', valor: 'X', cita: 'Especialidades, internamiento' },
    { campo: 'G!N44', valor: 'X', cita: 'Especialidades, internamiento' },
  ];
  igual('las UPSS del destino 2 copiadas en el destino 1 salen; las del destino 2 se quedan', [...gemelasDeOtraLinea(salud, datos, texto)].sort(), [5, 6]);
  igual('sin texto no se decide', gemelasDeOtraLinea(salud, datos, null).size, 0);
  igual('si la cita está en dos líneas, tampoco', gemelasDeOtraLinea(salud, datos, texto + '\nOtro | Especialidades, internamiento').size, 0);
}

log('\nla misma línea citada entera en una fila y recortada en otra');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const datos = [
    { campo: 'U540', valor: 768310, cita: 'Construcción Patología Clínica\t768 310' },
    { campo: 'W540', valor: 638619, cita: 'Construcción Patología Clínica\t768 310\t638 619' },
    { campo: 'W541', valor: 638619, cita: 'Construcción Patología Clínica 638 619' },
    { campo: 'U541', valor: 412000, cita: 'Construcción Anatomía Patológica\t412 000' },
  ];
  igual('el monto recortado en la fila vecina sale; el de su fila y el de la vecina con su línea se quedan', [...lineaEnDosFilas(salud, datos)], [2]);
}

log('\nuna línea de un cuadro con rótulos no llena una fila libre de otro numeral');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const linea = 'Deterioro del suelo\tEjecución\tNegativo\tSí';
  const ruido = 'Molestias por ruido de la obra\tEjecución\tNegativo\tSí';
  const datos = [
    { campo: 'N486', valor: 'X', cita: linea },
    { campo: 'O486', valor: 'Negativo', cita: linea },
    { campo: 'G497', valor: 'Deterioro del suelo', cita: 'Deterioro del suelo' },
    { campo: 'S497', valor: 'Sí', cita: linea.replace(/\t/g, ' | ') },
    { campo: 'N488', valor: 'X', cita: ruido },
    { campo: 'G498', valor: 'Molestias por ruido de la obra', cita: ruido },
    { campo: 'G499', valor: 'Deslizamiento de material en el talud', cita: 'Deslizamiento de material en el talud | Media | Alto' },
  ];
  igual('los impactos ambientales no van también en la gestión del riesgo; el riesgo propio se queda', [...lineaEnOtroCuadro(salud, datos)].sort(), [2, 3, 5]);
  igual('sin la fila con rótulo, la fila libre se queda', lineaEnOtroCuadro(salud, datos.filter((d) => !/^[NO]4/.test(d.campo))).size, 0);
}

log('\nuna palabra que la IA partió al copiarla');
{
  const { comoEnDocumento } = await import('../../backend/llenado/valores.mjs');
  const texto = 'Malat (-7.14, -78.06), Liclíconga (-7.27, -77.91), Tinyayoc (-7.19, -78.04)\nPuesto de Salud Liclíconga | I-2';
  igual('«Lic líconga» se escribe como en el documento', comoEnDocumento('Lic líconga', texto), 'Liclíconga');
  igual('dentro de un nombre más largo', comoEnDocumento('Puesto de Salud Lic líconga', texto), 'Puesto de Salud Liclíconga');
  igual('dos palabras que el documento trae separadas no se juntan', comoEnDocumento('Puesto de Salud', texto + '\nPuestodeSalud'), 'Puesto de Salud');
  igual('sin texto (una imagen) no se toca', comoEnDocumento('Lic líconga', null), 'Lic líconga');
  igual('números con espacios de miles no se tocan', comoEnDocumento('1 480 m2', '1480 m2'), '1 480 m2');
}

log('\nun porcentaje tecleado queda guardado como fracción');
{
  const { iguales } = await import('../../backend/llenado/valores.mjs');
  igual('0.12 y «12 %» dicen lo mismo', iguales(0.12, '12 %'), true);
  igual('al revés también', iguales('10%', 0.1), true);
  igual('0.005 y «0.5 %»', iguales(0.005, '0.5 %'), true);
  igual('12 y «12 %» siguen siendo iguales', iguales(12, '12 %'), true);
  igual('0.12 y «14 %» no', iguales(0.12, '14 %'), false);
  igual('0.12 y «12» (sin %) no', iguales(0.12, '12'), false);
}

log('\nun campo a precios sociales sin respaldo');
{
  const { socialSinRespaldo } = await import('../../backend/llenado/valores.mjs');
  const salud = await esquemaListo(registro.get('fte-salud'));
  const i663 = salud.porId.get('I663');
  const w538 = salud.porId.get('W538');
  igual('de una imagen que no habla de precios sociales: no va', socialSinRespaldo(i663, { resumen: 'Acuerdo de concejo y acta de compromiso de O&M', cita: 'Costo anual de operación y mantenimiento incremental: S/ 1 082 190.' }), true);
  igual('de un documento con su columna «Precio social»: sí', socialSinRespaldo(w538, { texto: 'Rubro\tPrecio de mercado (S/)\tPrecio social (S/)\nObra\t4 120 000\t3 479 835' }), false);
  igual('un campo que no es a precios sociales no se mira', socialSinRespaldo(salud.porId.get('U561'), { texto: 'Plan de mantenimiento 46 000' }), false);
}

log('\nopciones de un campo vacío en una línea ya citada');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const linea = 'C.S. San Marcos (I-4) | 00004501 | 1 h 40 min | 48 km | Afirmado | Celular del ES | Ambulancia ES | Partos, emergencias';
  const texto = ['Referencias actuales del C.S. (G2.1)', 'ES de referencia | RENIPRESS | Tiempo | Distancia | Vía de acceso | Comunicación | Traslado | UPSS', linea].join('\n');
  const validos = { datos: [{ campo: 'G!J42', valor: '00004501', cita: 'C.S. San Marcos (I-4) | 00004501' }, { campo: 'G!H44', valor: '1 h 40 min', cita: 'C.S. San Marcos (I-4) | 00004501 | 1 h 40 min | 48 km' }] };
  const r = opcionesSinUsar(salud, texto, ['G2.1', 'G2.2'], validos);
  igual('la vía de acceso y la comunicación quedaron vacías: G2.1 se completa con esa línea', [r.bloques, r.lineas.length, /«Afirmado», «Celular del ES», «Ambulancia ES»/.test(r.lineas[0] ?? '')], [['G2.1'], 1, true]);
  const lleno = { datos: [...validos.datos, { campo: 'G!J49', valor: 'Afirmado', cita: 'Afirmado' }, { campo: 'G!J50', valor: 'Celular del ES', cita: 'Celular del ES' }, { campo: 'G!N50', valor: 'Ambulancia ES', cita: 'Ambulancia ES' }] };
  igual('si ya se usaron, no hay nada que completar', opcionesSinUsar(salud, texto, ['G2.1'], lleno).bloques, []);
  // La fila del medio de comunicación ya tiene la modalidad de traslado, citada con «Celular del ES» al lado.
  const aMedias = { datos: [...validos.datos, { campo: 'G!J49', valor: 'Afirmado', cita: linea }, { campo: 'G!N50', valor: 'Ambulancia ES', cita: 'Celular del ES | Ambulancia ES' }] };
  const r2 = opcionesSinUsar(salud, texto, ['G2.1'], aMedias);
  igual('en una fila con datos, si un dato de esa fila cita la opción: se completa', [r2.bloques, /«Celular del ES»/.test(r2.lineas[0] ?? '')], [['G2.1'], true]);
  const otraFila = { datos: [...validos.datos, { campo: 'G!J49', valor: 'Afirmado', cita: 'Afirmado' }, { campo: 'G!N50', valor: 'Ambulancia ES', cita: 'Ambulancia ES por la carretera' }] };
  igual('si ningún dato de la fila cita la línea, no', opcionesSinUsar(salud, texto, ['G2.1'], otraFila).bloques, []);
}

log('\nopción de lista que el documento parte en dos líneas');
{
  const { opcionDelTexto } = await import('../../backend/llenado/valores.mjs');
  const salud = await esquemaListo(registro.get('fte-salud'));
  const c16 = salud.porId.get('A!C16');
  const texto = 'Tenencia del terreno nuevo: ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE\nTRANSFERENCIA (Acuerdo de Concejo N° 048-2026-MDP y Resolución de Gerencia Municipal N° 112-2026).';
  const corto = 'ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE…';
  igual('con «…»: la línea siguiente dice cuál', opcionDelTexto(c16, corto, texto), 'ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE TRANSFERENCIA');
  igual('sin «…» también', opcionDelTexto(c16, corto.replace('…', ''), texto), 'ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE TRANSFERENCIA');
  igual('sin texto no se completa', opcionDelTexto(c16, corto, null), null);
  igual('si el documento dice las dos, no se sabe cuál', opcionDelTexto(c16, corto, `${texto}\nAntes: ACUERDO DE CONCEJO MUNICIPAL Y RESOLUCIÓN ADMINISTRATIVA DE CESIÓN EN USO.`), null);
  igual('una opción entera no se toca', opcionDelTexto(c16, 'CESIÓN EN USO', texto), null);
  igual('y lo que no es comienzo de ninguna, tampoco', opcionDelTexto(c16, 'Terreno donado por la comunidad', texto), null);
}

log('\nnota que dice que la opción no está en la lista');
igual('«no aparece entre las opciones permitidas»', notaDudosa('La medida se registra literalmente en la descripción, pero no aparece entre las opciones permitidas de esta lista.'), true);
igual('«la opción más cercana»', notaDudosa('Se eligió la opción más cercana a lo que dice el documento.'), true);
igual('una nota común no', notaDudosa('Dato de la tabla de costos, fila de campañas.'), false);

log('\nmonto en un periodo que el cronograma no tiene');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const campo = (id, valor) => {
    const c = salud.porId.get(id);
    return { id, hoja: c.hoja ?? salud.hoja, celda: c.celda, fila: c.fila, col: c.col, seccion: c.seccion, opciones: [{ valor, fuentes: [] }] };
  };
  const armar = (n) => [...(n === null ? [] : [campo('I577', n)]), campo('V601', 46000), campo('X602', 9000), campo('AB602', 28500)];
  const diez = armar(10);
  const avisos = fueraDePeriodos(salud, diez, new Map());
  igual('10 periodos: el monto del periodo 12 sale y se avisa', [diez.map((c) => c.id), avisos.length, /AB602 \(periodo 12\)/.test(avisos[0] ?? '')], [['I577', 'V601', 'X602'], 1, true]);
  const doce = armar(12);
  igual('12 periodos: todo se queda', [fueraDePeriodos(salud, doce, new Map()).length, doce.length], [0, 4]);
  const dudoso = armar(10);
  dudoso[0].opciones.push({ valor: 12, fuentes: [] });
  igual('si el número de periodos está en conflicto (10 o 12), vale el mayor', [fueraDePeriodos(salud, dudoso, new Map()).length, dudoso.length], [0, 4]);
  const ficha = armar(null);
  const hoja = salud.porId.get('I577').hoja ?? salud.hoja;
  igual('el número de periodos también puede venir de la ficha', [fueraDePeriodos(salud, ficha, new Map([[hoja, new Map([['I577', 10]])]])).length, ficha.map((c) => c.id)], [1, ['V601', 'X602']]);
}

log('\nmarcas «iguales para las dos alternativas»');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const comun = 'Impactos ambientales (iguales para las dos alternativas)';
  const datos = [
    { campo: 'ALT2!N27', valor: 'X', cita: comun },
    { campo: 'ALT2!N28', valor: 'X', cita: comun },
    { campo: 'ALT2!N29', valor: 'X', cita: comun },
  ];
  const n27 = salud.porId.get('ALT2!N27');
  const gemelo = (id) => salud.campos.find((c) => c.id !== id && c.fila_texto === salud.porId.get(id).fila_texto && c.columna === salud.porId.get(id).columna);
  const g27 = gemelo('ALT2!N27');
  const g28 = gemelo('ALT2!N28');
  const todos = [...datos,
    { campo: g27.id, valor: 'X', cita: `${g27.etiqueta} | Ejecución | Negativo | Sí` },
    { campo: g28.id, valor: 'X', cita: `${g28.etiqueta} | Ejecución | Negativo | Sí` }];
  igual('se quedan las de la alternativa 2 cuyo gemelo de la 1 está marcado y nombrado', [...marcasSinNombrar(salud, datos, todos)], [2]);
  igual('sin los datos de la alternativa 1, salen todas', [...marcasSinNombrar(salud, datos)].length, 3);
  const otra = datos.map((d) => ({ ...d, cita: 'Impactos ambientales de la obra' }));
  igual('si la línea no dice que son iguales, salen todas', [...marcasSinNombrar(salud, otra, [...otra, ...todos.slice(3)])].length, 3);
  igual('el gemelo de ALT2!N27 es el de la alternativa 1', [g27.id, n27.seccion !== g27.seccion], ['N486', true]);
  // Rótulo largo del formato: «Molestía por ruido por acondicionamiento del terreno, empleo de maquinarias…».
  const g29 = gemelo('ALT2!N29');
  const ruido = [...datos, { campo: g29.id, valor: 'X', cita: 'Molestias por ruido de la obra | Ejecución | Negativo | Sí' }];
  igual('el gemelo con su propia línea (dos palabras de un rótulo largo) también cuenta', [...marcasSinNombrar(salud, datos, ruido)].sort(), [0, 1]);
}

log('\nfila de un cuadro por edades que la IA copió con un número de menos');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const texto = [
    'RENIPRESS\tEstablecimiento\tRol\t0\t1\t2\t3\t4\t5\t6\t7\t8\t9\t10\t11\t12\t13\t14\t15',
    '00004497\tPuesto de Salud Malat\tVinculado\t30\t33\t33\t32\t32\t32\t31\t31\t31\t31\t30\t30\t30\t29\t29\t29',
    '00004495\tPuesto de Salud Huagal\tVinculado\t20\t21\t21\t21\t20\t20\t20\t20\t20\t19\t19\t19\t19\t19\t18\t18',
  ].join('\n');
  // La IA copió cuatro «19» en vez de cinco: el tramo ya no está en el documento.
  const mal = '00004495\tPuesto de Salud Huagal\tVinculado\t20\t21\t21\t21\t20\t20\t20\t20\t20\t19\t19\t19\t19\t18';
  igual('la línea se reconoce por su código y su nombre: edad 13 → 19', valorDePeriodo(texto, salud.porId.get('G!V27'), mal)?.valor, 19);
  igual('y la edad 14 → 18', valorDePeriodo(texto, salud.porId.get('G!W27'), `${mal}\t18`)?.valor, 18);
  igual('sin nombre (solo números) no se reconoce', valorDePeriodo(texto, salud.porId.get('G!V27'), '20\t21\t21\t21\t20\t20\t20\t20\t20\t19\t19\t19\t19\t18'), null);
}

log('\nuna sola marca en la línea: una sola columna');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const texto = [
    '4. Grado de seguridad – bloque de Consulta Externa',
    'Criterio | Bajo | Medio | Alto',
    'Materiales constructivos | X |  | ',
    'Servicios generales |  | X | ',
  ].join('\n');
  const datos = [
    { campo: 'H!G58', valor: 0, cita: 'Materiales constructivos | X |  |' },
    { campo: 'H!H58', valor: 0.5, cita: 'Materiales constructivos | X |  |' },
    { campo: 'H!G60', valor: 0, cita: 'Antigüedad | X |  |' },
  ];
  igual('se queda la del encabezado marcado (Bajo) y sale la otra (Medio)', [...marcaEnOtraColumna(salud, datos, texto)], [1]);
  igual('sin el encabezado no se sabe cuál: salen las dos', [...marcaEnOtraColumna(salud, datos, texto.split('\n').filter((l) => !l.startsWith('Criterio')).join('\n'))].sort(), [0, 1]);
  igual('una sola columna por línea no se toca', [...marcaEnOtraColumna(salud, datos.slice(0, 1), texto)], []);
}

log('\nla misma línea en dos grupos de columnas: el que nombra el título');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const texto = [
    '4. Grado de seguridad – bloque de Consulta Externa (evaluación de la UPSS Consulta Externa)',
    'Criterio | Bajo | Medio | Alto',
    'Confort |  | X | ',
    '5. Grado de seguridad – bloque de Urgencias y Emergencias (evaluación de la UPSS)',
    'Criterio | Bajo | Medio | Alto',
    'Confort |  | X | ',
  ].join('\n');
  const datos = [
    { campo: 'H!H102', valor: 0.5, cita: 'Confort |  | X |' },
    { campo: 'H!U102', valor: 0.5, cita: 'Confort |  | X |' },
  ];
  igual('sale la UPSS que ningún título nombra', [...grupoSinTitulo(salud, datos, texto)], [1]);
  igual('si ningún título nombra un grupo, se quedan todos', [...grupoSinTitulo(salud, datos, texto.replace(/– bloque de .*$/gm, ''))], []);
}

log('\nun total de dos filas hermanas puesto en una sola');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const datos = [
    { campo: 'T525', valor: 412, cita: 'Adquisición de mobiliario clínico y administrativo | Mobiliario | 412' },
    { campo: 'T524', valor: 35, cita: 'Adquisición de instrumental | Equipamiento | 35' },
    { campo: 'V601', valor: 46000, cita: 'Plan de mantenimiento de infraestructura y equipamiento 46 000' },
  ];
  igual('el mobiliario clínico y administrativo junto no va en la fila del clínico', [...totalDeVariasFilas(salud, datos)], [0]);
  igual('si la línea da un número para cada fila, no se toca', [...totalDeVariasFilas(salud, [{ ...datos[0], cita: 'Mobiliario clínico 300 y administrativo 112' }])], []);
  igual('si la misma cita llenó las dos filas, es un dato de las dos', [...totalDeVariasFilas(salud, [...datos, { campo: 'T526', valor: 412, cita: datos[0].cita }])], []);
  const mtc = await esquemaListo(registro.get('fte-mtc-carreteras'));
  igual('el rótulo entero de una fila que nombra a otra («Pickup/Panel») es de esa fila', [...totalDeVariasFilas(mtc, [{ campo: 'A2!C20', valor: 24, cita: 'Camioneta (Pickup/Panel) | 24' }])], []);
  // Cuadro de ambientes (H1): la otra fila aparece en la columna «Funcional con», no junto a la suya.
  const ambientes = [
    { campo: 'H!E8', valor: 1, cita: 'Medicina general | Funcional | Salud mental | 1 | 11.0' },
    { campo: 'H!E9', valor: 1, cita: 'Salud mental | Funcional | Medicina general | 1' },
  ];
  igual('la otra fila en la columna de otra cosa no es un total de las dos', [...totalDeVariasFilas(salud, ambientes)], []);
}

log('\nun campo que pide pasos y plazos no prefiere el valor con el número de un documento');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  const p = await armarPropuesta({
    esquema: salud,
    adjuntos: [{ id: 'd01', nombre: '01.pdf', texto: true, analisis: { estado: 'listo' } }, { id: 'd07', nombre: '07.pdf', texto: true, analisis: { estado: 'listo' } }],
    datosDe: async (id) => ({ version: 99, datos: id === 'd01'
      ? [{ campo: 'J!B17', valor: 'Inscribir la transferencia del predio a favor del MINSA; la partida N° 03216574 aún figura a nombre de la municipalidad.', cita: 'la partida N° 03216574 aún figura a nombre de la municipalidad' }]
      : [{ campo: 'J!B17', valor: 'Inscribir la transferencia a favor del MINSA ante SUNARP en un plazo de 6 meses; responsable: la Oficina de Patrimonio.', cita: 'la Oficina de Patrimonio inscribirá la transferencia a favor del MINSA ante SUNARP en un plazo de 6 meses.' }] }),
    textoDe: async (a) => (a.id === 'd01' ? 'la partida N° 03216574 aún figura a nombre de la municipalidad' : 'la Oficina de Patrimonio inscribirá la transferencia a favor del MINSA ante SUNARP en un plazo de 6 meses.'),
    actuales: new Map(),
  });
  const b17 = p.campos.find((c) => c.id === 'J!B17');
  igual('J!B17 (pasos, plazo, responsable): no va primero la que trae el número de partida', /SUNARP/.test(b17?.opciones?.[0]?.valor ?? ''), true);
}

log('\n«No» por ausencia');
igual('«No» explicado por lo que no se nombra: no es un dato', negativoPorAusencia('No', 'El padrón registra dos instituciones educativas en el local; no se nombra una tercera institución intervenida.'), true);
igual('«No» explicado por lo único que se nombra: tampoco', negativoPorAusencia('No', 'solo se nombra la I.E. N° 16327 como intervenida, correspondiente a la fila 1.'), true);
igual('un número con esa nota sí es un dato', negativoPorAusencia(520, 'Corresponde al local educativo; no se indica altitud diferenciada por nivel.'), false);
igual('un «No» que el documento dice se queda', negativoPorAusencia('No', 'El informe indica que el local no fue afectado.'), false);

log('\nfilas que solo distingue una palabra corta');
{
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  const cita = 'Losa deportiva multiusos con cobertura metálica';
  const datos = [
    { campo: 'K323', valor: 'X', cita },
    { campo: 'K324', valor: 'X', cita },
    { campo: 'K321', valor: 'X', cita: 'Cerco perimétrico de albañilería con portada' },
  ];
  igual('«con cobertura» en la línea: sale la marca de «sin cobertura»', [...lineaEnDosFilas(ebr, datos)], [0]);
  const ambas = [{ campo: 'K323', valor: 'X', cita: 'Losa sin cobertura y losa con cobertura' }, { campo: 'K324', valor: 'X', cita: 'Losa sin cobertura y losa con cobertura' }];
  igual('si la línea dice las dos, se quedan', lineaEnDosFilas(ebr, ambas).size, 0);
}

log('\nalternativa 2 retocada desde la 1');
{
  const salud = await esquemaListo(registro.get('fte-salud'));
  igual('par de la alternativa 1 en la misma fila', parDeLaAlternativa1(salud, salud.porId.get('AB185'))?.id, 'Q185');
  const datos = [
    { campo: 'Q185', valor: 'Demolición de los bloques de adobe y construcción de dos bloques de dos niveles en concreto armado, sistema convencional.', cita: 'demolición de los bloques de adobe y construcción de dos bloques de dos niveles en concreto armado, sistema CONVENCIONAL' },
    { campo: 'AB185', valor: 'Demolición de los bloques de adobe y construcción de dos bloques de dos niveles en concreto armado, sistema no convencional.', cita: 'estructura metálica liviana con paneles termoacústicos' },
    { campo: 'AB186', valor: 'Edificación temporal en el terreno actual, como plan de contingencia.', cita: 'edificación temporal en el terreno actual' },
  ];
  igual('la 1 con una palabra cambiada y nada de su cita: sale', [...retoqueDeLaAlternativa1(salud, datos)], [1]);
  const propia = [datos[0], { ...datos[1], valor: 'Demolición de los bloques de adobe y construcción de dos bloques con estructura metálica liviana con paneles termoacústicos.' }];
  igual('si dice lo de su cita, se queda', retoqueDeLaAlternativa1(salud, propia).size, 0);
  const copia = [datos[0], { ...datos[1], valor: datos[0].valor, cita: 'mismas acciones que la alternativa 1' }];
  igual('una copia exacta de la 1 se queda', retoqueDeLaAlternativa1(salud, copia).size, 0);
}

log('\n¿se adjunta?');
{
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  const h364 = ebr.porId.get('H364');
  igual('«No» con una cita que no habla de adjuntar ni del informe: no va', adjuntoSinDecir(h364, { valor: 'No', cita: 'MINUTA DE DONACIÓN DE TERRENO' }), true);
  igual('«No» citado se queda', adjuntoSinDecir(h364, { valor: 'No', cita: '¿Se adjunta informe técnico del saneamiento? No' }), false);
  igual('«Sí» no se toca', adjuntoSinDecir(h364, { valor: 'Sí', cita: 'MINUTA DE DONACIÓN DE TERRENO' }), false);
}

log('\ndato sin cita ni nota');
{
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  const p = await armarPropuesta({
    esquema: ebr,
    adjuntos: [{ id: 'd11', nombre: '11_Oficio.pdf', texto: true, analisis: { estado: 'listo' } }],
    datosDe: async () => ({ version: 99, datos: [
      { campo: 'G435', valor: 'No', cita: '' },
      { campo: 'G433', valor: 'No', cita: '   ' },
      { campo: 'G434', valor: 'Sí', cita: '', nota: 'Leído del sello de la partida escaneada.' },
      { campo: 'O308', valor: 0, cita: 'SS.HH. y vestidores: 0 por demoler' },
    ] }),
    textoDe: async () => 'SS.HH. y vestidores: 0 por demoler',
    actuales: new Map(),
  });
  igual('sin cita ni nota no va; con nota o con cita, sí', p.campos.map((c) => c.id).sort(), ['G434', 'O308']);
}

log('\ncasillas, párrafos del formato y hojas omitidas');
{
  const casilla = { etiqueta: 'Por contrata — casilla', validacion: { tipo: 'lista', valores: ['VERDADERO', 'FALSO'] } };
  igual('el booleano de JSON vale en una casilla (true → VERDADERO)', validar(casilla, true), { ok: true, valor: 'VERDADERO' });
  igual('false → FALSO', validar(casilla, false), { ok: true, valor: 'FALSO' });
  igual('«true» escrito como texto también', validar(casilla, 'true').valor, 'VERDADERO');
  igual('un booleano no vale en una lista sin VERDADERO/FALSO', validar({ etiqueta: 'x', validacion: { tipo: 'lista', valores: ['Sí', 'No'] } }, true).ok, false);
  // Un párrafo que arma el formato con datos de la ficha («… debemos indicar que …») no es un aviso.
  const hoja = new Map([['B9', '4. Los costos … debemos indicar que la alternativa es rentable'], ['C3', 'CORREGIR GG']]);
  hoja.formulas = ['B9', 'C3'];
  hoja.formula = (c) => ({ B9: '"4. Los costos … debemos indicar que "&D9', C3: 'IF(D3>1,"CORREGIR GG","OK")' })[c];
  const leer = (prosa) =>
    controlesDelFormato({ actuales: new Map([['CONCLUSIONES', hoja]]), enBase: () => '', ocultas: new Map(), hojas: ['CONCLUSIONES'], prosa }).map((a) => a.celda).sort();
  igual('sin «prosa», el párrafo sale como aviso (el caso que se corrige)', leer([]), ['B9', 'C3']);
  igual('con «prosa» (rango), solo queda el control de verdad', leer(['CONCLUSIONES!B6:B11']), ['C3']);
  igual('«prosa» de otra hoja no lo excluye', leer(['OTRA!B6:B11']), ['B9', 'C3']);
  igual('«prosa» con la hoja entera', leer(['CONCLUSIONES']), []);
  const lc = new Map([['F282', 1500000], ['F283', 1300000], ['F284', ' NO CUMPLE']]);
  lc.formulas = ['F284'];
  lc.formula = (c) => ({ F284: 'IF(OR(F282="0",F282="",F283=""),"",IF(F283>=F282,"SI CUMPLE"," NO CUMPLE"))' })[c];
  // Fórmula de la línea de corte de la FTE de carreteras (F284).
  const det = controlesDelFormato({ actuales: new Map([['Ficha', lc]]), enBase: () => '', ocultas: new Map(), hojas: ['Ficha'], alertas: ['no cumple'] }).map((a) => a.detalle);
  igual('la celda que la condición lee dos veces se nombra una vez en el detalle', det, ['F282 = 1,500,000 · F283 = 1,300,000']);
  igual('enProsa: celda dentro y fuera del rango', [enProsa(['CONCLUSIONES!B6:B11'])('CONCLUSIONES', 'B11'), enProsa(['CONCLUSIONES!B6:B11'])('CONCLUSIONES', 'B12')], [true, false]);
  // Celda de prosa con encabezado de fábrica: el texto va debajo, sin repetir el encabezado.
  igual('encabezado + salto de línea + texto', conEncabezado('Otros aspectos:', 'El terreno está saneado.'), 'Otros aspectos:\nEl terreno está saneado.');
  igual('si el texto ya trae el encabezado, no se repite', conEncabezado('Otros aspectos:', 'Otros aspectos: el terreno está saneado.'), 'Otros aspectos: el terreno está saneado.');
  const nombreAtr = 'Atributo 1 del proyecto (escribe debajo del encabezado que trae la celda)';
  igual('la IA antepuso el nombre del campo: se quita', conEncabezado('7. Atributo 1: alineado al cierre de brechas.', 'Atributo 1 del proyecto\nMejora el servicio.', nombreAtr), '7. Atributo 1: alineado al cierre de brechas.\nMejora el servicio.');
  igual('una primera línea que no es el nombre se queda', conEncabezado('7. Atributo 1:', 'Cadena del palto\nMejora el servicio.', nombreAtr), '7. Atributo 1:\nCadena del palto\nMejora el servicio.');
  igual('si solo trae el nombre, no se borra todo', conEncabezado('7. Atributo 1:', 'Atributo 1 del proyecto', nombreAtr), '7. Atributo 1:\nAtributo 1 del proyecto');
  // Una hoja anexa omitida (un protocolo que llena quien evalúa) no entra al esquema de llenado.
  for (const plantilla of registro.plantillas.values()) {
    const omitir = plantilla.manifiesto.llenado?.omitir ?? [];
    const esquema = await esquemaListo(plantilla);
    const hojas = (plantilla.anexos?.hojas ?? []).filter((h) => omitir.includes(h.codigo));
    for (const h of hojas) igual(`${plantilla.id}: la hoja omitida ${h.codigo} no tiene campos en el esquema`, [...esquema.porId.keys()].filter((id) => id.startsWith(`${h.codigo}!`)).length, 0);
  }
}

log('\ncuadros con los tipos en columnas y subtítulos de alternativa');
{
  const texto = [
    'Composición porcentual del costo',
    '',
    'Alternativa 1: acción\tCosto (S/)\t\tInsumo no transable\tInsumo transable\tMano de obra calificada\tMano de obra semicalificada\tMano de obra no calificada\tCombustibles',
    'Módulos demostrativos\t513000\t\t55%\t15%\t10%\t\t20%',
    'Capacidad de articulación\t152000\t\t50%\t\t50%',
    '',
    'Alternativa 2: acción\tCosto (S/)\t\tInsumo no transable\tInsumo transable\tMano de obra calificada\tMano de obra semicalificada\tMano de obra no calificada\tCombustibles',
    'Capacidad de articulación\t171000\t\t50%\t\t50%',
  ].join('\n');
  const fc = filaConEncabezado(texto, 'Capacidad de articulación 152000 50% 50%');
  igual('la fila citada (con espacios en vez de tabulaciones) y su encabezado', [fc?.linea, fc?.encabezado[5]], [4, 'Mano de obra calificada']);
  const campo = (rotulo) => ({ etiqueta: `Acción 7 (la 7.ª acción con costo de 11.01) · ${rotulo}` });
  igual('el rótulo del campo es una columna del encabezado', columnaDeRotulo(fc.encabezado, campo('Mano de obra calificada')), 5);
  igual('rótulo con asteriscos del formato', columnaDeRotulo(fc.encabezado, campo('Mano de obra no calificada***')), 7);
  igual('«Insumo transable» no es «Insumo no transable»', columnaDeRotulo(fc.encabezado, campo('Insumo transable')), 4);
  igual('la celda de combustibles está vacía en esa fila', fc.fila[columnaDeRotulo(fc.encabezado, campo('Combustibles'))] ?? '', '');
  igual('cita con «|» y sin las celdas vacías', filaConEncabezado(texto, 'Capacidad de articulación | 152000 | 50% | 50%')?.linea, 4);
  igual('cita que está en las dos alternativas: no se sabe la fila', filaConEncabezado(texto, 'Capacidad de articulación'), null);
  igual('la misma fila con los mismos números en los dos cuadros: vale la primera', filaConEncabezado(texto.replace('171000', '152000'), 'Capacidad de articulación 152000 50% 50%')?.linea, 4);
  // Subtítulo sin número que nombra la alternativa, sobre un cuadro repetido.
  const metas = ['3. Metas físicas de la alternativa 1', '1\tAdquisición\tMódulos demostrativos\t5', 'Metas físicas de la alternativa 2', 'La alternativa 2 tiene las mismas metas.', '1\tAdquisición\tMódulos demostrativos con microaspersión\t5'].join('\n');
  igual('subtítulo sin número: la línea es de la alternativa 2', alternativaDeLinea(metas, 'Módulos demostrativos con microaspersión'), 2);
  igual('un título numerado largo manda sobre un subtítulo anterior', alternativaDeLinea(['Metas de la alternativa 2', '1\tMódulos', '4. Costos de inversión a precios de mercado – Alternativa 1: módulos demostrativos con riego por goteo y escuelas de campo', 'Equipo de capacitación\t6\t18 000'].join('\n'), 'Equipo de capacitación 6 18 000'.replace(/ (?=6|18)/, '\t')), 1);
  igual('una oración que nombra la alternativa no es un título', alternativaDeLinea(['3. Metas de la alternativa 1', 'Se compara con la alternativa 2.', 'Equipo de capacitación 6'].join('\n'), 'Equipo de capacitación 6'), 1);
}
{
  // Cronograma con guion en el semestre 1: la IA corrió los montos un periodo, pero la cita nombra el semestre.
  const texto = [
    '7. Cronograma de inversión de la alternativa 1',
    'Acción (activo)\tSemestre 1\tSemestre 2\tSemestre 3\tSemestre 4\tTotal (S/)',
    'Módulos demostrativos\t-\t359 100\t153 900\t-\t513 000',
    'Capacidad humana\t-\t261 250\t418 000\t365 750\t1 045 000',
    '',
    '8. Cronograma de inversión de la alternativa 2',
    'Acción (activo)\tSemestre 1\tSemestre 2\tSemestre 3\tSemestre 4\tTotal (S/)',
    'Capacidad humana\t-\t300 000\t440 000\t400 000\t1 140 000',
  ].join('\n');
  const campo = (alt, p) => ({ columna: `Cronograma de inversión, monto en soles · alternativa ${alt} · Periodo ${p}` });
  igual('«Semestre 2 418 000» en el periodo 2: va el 261 250 del documento', montoDePeriodoCitado(texto, campo(1, 2), 'Capacidad humana: Semestre 2 418 000')?.valor, 261250);
  igual('la alternativa 2 lee su propio cuadro', montoDePeriodoCitado(texto, campo(2, 2), 'Capacidad humana: Semestre 2 261 250')?.valor, 300000);
  igual('semestre con guion: no hay monto', montoDePeriodoCitado(texto, campo(1, 1), 'Capacidad humana: Semestre 1 261 250')?.vacia, true);
  igual('la cita nombra otro periodo que el del campo: no se toca', montoDePeriodoCitado(texto, campo(1, 3), 'Capacidad humana: Semestre 2 261 250'), null);
  igual('sin el periodo en la cita: no se toca', montoDePeriodoCitado(texto, campo(1, 2), 'Capacidad humana: 418 000'), null);
  igual('el documento cuenta en otra unidad: no se toca', montoDePeriodoCitado(texto.replace(/Semestre/g, 'Trimestre'), campo(1, 2), 'Capacidad humana: Semestre 2 418 000'), null);
  igual('rótulo en dos cuadros sin la alternativa en el campo: no se toca', montoDePeriodoCitado(texto, { columna: 'Cronograma · Periodo 2' }, 'Capacidad humana: Semestre 2 418 000'), null);
  igual('fila que está en un solo cuadro', montoDePeriodoCitado(texto, { columna: 'Cronograma · Periodo 3' }, 'Módulos demostrativos: Semestre 3 359 100')?.valor, 153900);
}

log('\nnumeral con subnumerales en bloques aparte (clasificación)');
{
  const e = await esquemaListo(registro.get('fte-mtc-carreteras'));
  igual('«18» de la clasificación trae también el bloque 18.3 (cuadro de peligros)', e.resolverBloques('18', true), ['18', '18.3']);
  igual('«18» fuera de la clasificación sigue siendo solo su bloque', e.resolverBloques('18'), ['18']);
  igual('«18.3» es solo su bloque', e.resolverBloques('18.3', true), ['18.3']);
  igual('un bloque sin subnumerales aparte no cambia («19»)', e.resolverBloques('19', true), ['19']);
  igual('un numeral que no es bloque propio va a sus bloques («A2»)', e.resolverBloques('A2', true), ['A2.1', 'A2.2', 'A2.3', 'A2.4', 'A2.5']);
}

log('\ncronograma del documento con más periodos que la ficha: montos sumados (montosAgrupados)');
{
  const e = await esquemaListo(registro.get('fte-salud-mental'));
  const meses = Array.from({ length: 15 }, (_, k) => `Mes ${k + 1}`).join(' | ');
  const fila = (nombre, m) => [nombre, ...Array.from({ length: 15 }, (_, k) => m[k + 1] ?? ''), 0].join(' | ');
  const texto = [
    'Alternativa 1: se programa en 15 meses.',
    'Cronograma financiero',
    `Componente | ${meses} | Total`,
    fila('Infraestructura', { 8: '1 000.50', 9: 2000, 10: 3000, 13: 500 }),
    fila('Plan de mantenimiento', { 14: 900 }),
    fila('Liquidación', { 15: 700 }),
    'Supervisión | 10 | 10 | 10 | 30',
  ].join('\n');
  const base = () => [
    { campo: 'I524', valor: 'meses', cita: 'se programa en 15 meses' },
    { campo: 'I525', valor: 15, cita: 'se programa en 15 meses' },
    { campo: 'T545', valor: 1000.5, cita: texto.split('\n')[3] },
    { campo: 'V545', valor: 2000, cita: texto.split('\n')[3] },
    { campo: 'I553', valor: 10, cita: 'Supervisión | 10 | 10 | 10 | 30' },
  ];
  const agrupa = (t) => {
    const datos = base();
    const descartados = [];
    montosAgrupados(e, datos, t, descartados);
    return [datos.map((d) => `${d.campo}=${d.valor}`).sort(), descartados.length];
  };
  igual('15 meses son 5 trimestres: se suman, se completan las filas de los meses 13 a 15 y sale la que perdió sus columnas', agrupa(texto), [
    ['I524=trimestres', 'I525=5', 'L545=3000.5', 'M545=3000', 'N545=500', 'N549=900', 'N555=700'], 1]);
  igual('12 meses caben: no se toca nada', agrupa(texto.replace(' | Mes 13 | Mes 14 | Mes 15', ''))[0].length, 5);
  const datos = base();
  montosAgrupados(e, datos, texto);
  const campos = datos.map((d) => ({ ...e.porId.get(d.campo), id: d.campo, hoja: e.porId.get(d.campo).hoja ?? e.hoja, opciones: [{ valor: d.campo === 'I524' ? 'meses' : d.campo === 'I525' ? 15 : d.valor, fuentes: [{ cita: d.cita, ...(d.agrupado ? { agrupado: true } : {}) }] }] }));
  agruparPeriodos(e, campos, new Map());
  igual('con los montos ya sumados, el tipo y el número de otro archivo también se agrupan', campos.filter((c) => /^I52[45]$/.test(c.id)).map((c) => c.opciones[0].valor), ['trimestres', 5]);
}

log('\nmatriz con un establecimiento por columna (marcasPorCodigo)');
{
  const e = await esquemaListo(registro.get('fte-salud-mental'));
  const codigos = { 'G!J41': '00003414', 'G!C56': '00027199', 'G!C57': 7015 };
  const marcas = (t) => { const r = marcasPorCodigo(e, t, (id) => codigos[id]); return [r.datos.map((d) => d.campo), r.cubiertos.has('G!E103')]; };
  const cab = 'Servicio\tCruz Blanca (00007015)\tHospital San José (00003414)\tCSMC Nuevo Horizonte (00027199)\tOtro (00009999)';
  igual('cada marca va a la columna de su código, no a la del documento', marcas(`${cab}\nMedicina familiar\t\t\tX\nPsiquiatria\t\tX\tX\tX`), [['G!F103', 'G!E104', 'G!F104'], true]);
  igual('en un PDF que perdió las celdas vacías no se adivina', marcas(`${cab.replaceAll('\t', ' | ')}\nMedicina familiar | X`), [[], false]);
  igual('un cuadro de referencias (origen y destino con código) no es una matriz', marcas('Cruz Blanca (00007015)\tHospital San José (00003414)\t12 min\nMedicina familiar\tX\t'), [[], false]);
}

log('\ncuadros iguales, uno por subtabla (copiasEntreGrupos)');
{
  const e = await esquemaListo(registro.get('fte-salud-mental'));
  const filas = ['Materiales constructivos', 'Zonificación sísmica', 'Deterioro por antigüedad'];
  const de = (celdas) => celdas.map((campo, i) => ({ campo, valor: 0, cita: `${filas[i]} | Bajo` }));
  const datos = [...de(['H!G37', 'H!G38', 'H!G39']), ...de(['H!G54', 'H!G55', 'H!G56'])];
  const cuadro = filas.map((f) => `${f} | Bajo`).join('\n');
  igual('un solo cuadro en el documento: la segunda subtabla es copia', copiasEntreGrupos(e, datos, cuadro).size, 3);
  const suelto = [{ campo: 'H!G71', valor: 0, cita: `${filas[0]} | Bajo` }];
  igual('un dato suelto puesto en una tercera no hace copias a las que sí tienen su cuadro', [...copiasEntreGrupos(e, [...suelto, ...datos], `${cuadro}\n${cuadro}`)].filter((i) => i > 0).length, 0);
  igual('dos cuadros en el documento: cada subtabla tiene el suyo', copiasEntreGrupos(e, datos, `${cuadro}\n${cuadro}`).size, 0);
}

log('\nuna línea que da el dato de las dos alternativas');
{
  const e = await esquemaListo(registro.get('fte-salud-mental'));
  const texto = ['Descripción de la alternativa 2', 'Actividad | Alternativa 1 | Alternativa 2', 'Contratación del expediente técnico | 1 | 1', 'Metas de la alternativa 2', 'Son 11 años en la alternativa 1 y 11 años en la alternativa 2.', 'Ambientes de consulta externa | 7'].join('\n');
  const par = (a, b, cita, valor) => [...mismaLineaEnDosAlternativas(e, [{ campo: a, valor, cita }, { campo: b, valor, cita }], texto).fuera];
  igual('cuadro con una columna por alternativa: se quedan los dos', par('N219', 'S219', 'Contratación del expediente técnico | 1 | 1', 1), []);
  igual('oración que nombra las dos, citada a medias', par('N228', 'S228', 'Son 11 años en la alternativa 1 y 11 años', '11 años'), []);
  igual('una línea bajo «Metas de la alternativa 2» sigue siendo de la 2', par('T461', 'ALT2!T48', 'Ambientes de consulta externa | 7', 7), [0]);
  const conNota = (campo, nota, valor = 7) => [...mismaLineaEnDosAlternativas(e, [{ campo, valor, cita: 'Ambientes de consulta externa | 7', nota }], texto).fuera];
  igual('en la 1, con la nota «de la alternativa 2» y la línea de la 2: no se propone', conNota('T461', 'Metas de la alternativa 2.'), [0]);
  igual('«igual que en la alternativa 2» sí vale para la 1', conNota('T461', 'Igual que en la alternativa 2.'), []);
  const imp = ['Impactos de la alternativa 1', 'Impacto | Tipo', 'Deterioro del suelo | Negativo'];
  const iguales = (frase) => [...mismaLineaEnDosAlternativas(e, ['O440', 'ALT2!O27'].map((campo) => ({ campo, valor: 'Negativo', cita: imp[2] })), [...imp, frase].join('\n')).fuera];
  igual('la frase tras el cuadro dice que los de la 2 son los mismos: se quedan los dos', iguales('Los impactos de la alternativa 2 son los mismos que los de la alternativa 1.'), []);
  igual('sin esa frase, el cuadro es solo de la 1', iguales('Ambas se evaluaron en campo.'), [1]);
  const costos = [['ALT2!U76', 443520], ['ALT2!U77', 260480], ['ALT2!U78', 66330]].map(([campo, valor]) => ({ campo, valor }));
  igual('la suma de filas que ya tienen la suya no va en otra', [...sumaDeOtrasFilas(e, [...costos, { campo: 'ALT2!U80', valor: 770330, nota: 'Suma de las tres construcciones.' }])], [3]);
  igual('una suma de otras cosas se queda', [...sumaDeOtrasFilas(e, [...costos, { campo: 'ALT2!U80', valor: 90480, nota: 'Suma de dos renglones.' }])], []);
  const lugar = (campo) => ({ campo, valor: '220101', cita: 'Moyobamba Moyobamba San Martín (distrito, provincia, departamento)' });
  igual('el mismo distrito en dos filas (zona sanitaria y sector) no es una copia', [...lineaEnDosFilas(e, [lugar('G!F9'), lugar('G!F10')])], []);
}

log('\nfila de un cuadro por periodos corrida por sus celdas vacías (periodosCorridos)');
{
  const campo = (fila, k, columna = 'Meta física ejecutada') => ({ id: `C!${k}_${fila}`, hoja: 'Costos', seccion: '3.6', fila, col: k + 8, etiqueta: `Componente ${fila}`, columna: `${columna} · Periodo ${k}`, validacion: { tipo: 'numero', detalle: 'Número' } });
  const tipo = { id: 'C!T', hoja: 'Costos', seccion: '3.6', fila: 1, col: 1, etiqueta: 'Periodicidad', columna: '', validacion: { tipo: 'lista', valores: ['Mes', 'Bimestre', 'Trimestre'] } };
  const campos = [tipo, ...[2, 3].flatMap((f) => [1, 2, 3, 4, 5, 6, 7, 8].map((k) => campo(f, k)))];
  const esquema = { campos, porId: new Map(campos.map((c) => [c.id, c])) };
  const texto = [
    'Componente\tUnidad\tMeta total\tTrimestre 1\tTrimestre 2\tTrimestre 3\tTrimestre 4\tTrimestre 5',
    'Conexiones de alcantarillado\tund\t1420\t\t\t400\t620\t400',
    'Reservorio (reforzamiento)\tund\t1\t\t\t\t1',
  ].join('\n');
  const conexiones = (ks, t = texto) => {
    const datos = [400, 620, 400].map((valor, j) => ({ campo: `C!${ks[j]}_2`, valor, cita: 'Conexiones de alcantarillado\tund\t1420\t\t\t400\t620\t400' }));
    periodosCorridos(esquema, datos, t);
    return datos.map((d) => `${d.campo}=${d.valor}`);
  };
  igual('tres montos corridos un periodo vuelven al de su encabezado', conexiones([4, 5, 6]), ['C!3_2=400', 'C!4_2=620', 'C!5_2=400']);
  igual('los que ya están en su periodo no cambian', conexiones([3, 4, 5]), ['C!3_2=400', 'C!4_2=620', 'C!5_2=400']);
  igual('corrimiento desigual sin la unidad de la ficha: no se toca', conexiones([2, 4, 6]), ['C!2_2=400', 'C!4_2=620', 'C!6_2=400']);
  const reservorio = (conTipo, t = texto) => {
    const datos = [...(conTipo ? [{ campo: 'C!T', valor: conTipo, cita: 'Cronogramas por trimestre' }] : []), { campo: 'C!5_3', valor: 1, cita: 'Reservorio (reforzamiento) und 1 1' }];
    periodosCorridos(esquema, datos, t);
    return datos.at(-1).campo;
  };
  igual('un solo monto, con la ficha en trimestres como el documento', reservorio('Trimestre'), 'C!4_3');
  igual('un solo monto sin saber en qué cuenta la ficha: no se toca', reservorio(null), 'C!5_3');
  igual('la ficha en bimestres y el documento en trimestres: no se toca', reservorio('Bimestre'), 'C!5_3');
  const suelto = [{ campo: 'C!T', valor: 'Trimestre', cita: 'Cronogramas por trimestre' }, { campo: 'C!4_2', valor: 620, cita: 'Conexiones de alcantarillado\tund\t1420\t\t\t400\t620' }, { campo: 'C!5_2', valor: 400, cita: 'Conexiones de alcantarillado ... 400' }];
  periodosCorridos(esquema, suelto, texto);
  igual('falta un monto de la línea: se completa con la misma línea', suelto.map((d) => `${d.campo}=${d.valor}`), ['C!T=Trimestre', 'C!3_2=400', 'C!4_2=620', 'C!5_2=400']);
  igual('montos que no son los de la fila: no se toca', conexiones([4, 5, 6], texto.replace('620', '630')), ['C!4_2=400', 'C!5_2=620', 'C!6_2=400']);
}

log('\nla misma celda dos veces en una respuesta (repetidosPorSuFila)');
{
  const campos = ['E', 'F', 'G', 'I'].map((l) => ({ id: `OYM!${l}111`, hoja: 'O&M', fila: 111 }));
  const e = { porId: new Map(campos.map((c) => [c.id, c])) };
  const linea = 'Mano de obra no calificada | personal | 3 | 1 250 | 6';
  const datos = [{ c: 'OYM!G111', v: 5, cita: 'Las diarreas en menores de 5 años bajan 30 %' }, { c: 'OYM!E111', v: 'personal', cita: linea }, { c: 'OYM!F111', v: 3, cita: linea }, { c: 'OYM!G111', v: 1250, cita: linea }];
  igual('va el de la línea que llena su fila', repetidosPorSuFila(e, datos).find((d) => d.c === 'OYM!G111').v, 1250);
  igual('sin una línea que llene la fila, el orden no cambia', repetidosPorSuFila(e, [datos[0], { ...datos[3], cita: 'otra frase suelta 1 250' }])[0].v, 5);
}

log('\ncuadros gemelos: la línea del cuadro de un sistema no llena el de otro (gemelos.mjs)');
{
  const san = await esquemaListo(registro.get('fte-saneamiento-urbano'));
  const cuadro = (...filas) => ['Rubro\tUnidad\tCantidad\tCosto unitario (S/)\tVeces', ...filas, ''];
  const doc = (titulo2) => ['Agua potable', 'Mantenimiento periódico', ...cuadro('Mano de obra calificada\tpersonal\t1\t3 400\t1', 'Herramientas\tglobal\t1\t600\t1'), 'Costo anual de operación y mantenimiento: S/ 465 980', titulo2, 'Mantenimiento periódico', ...cuadro('Mano de obra calificada\tpersonal\t–\t–\t–', 'Herramientas\tglobal\t1\t700\t1')].join('\n');
  const d = (campo, valor, cita) => ({ campo: `OYM!${campo}`, valor, cita });
  const linea = 'Mano de obra calificada personal 1 3 400 1';
  const ver = (datos, texto) => separarGemelos(san, datos, texto)?.map((x) => `${x.campo.slice(4)}=${x.valor}`) ?? null;
  igual('pasa al cuadro de su sistema', ver([d('G116', 3400, linea)], doc('Alcantarillado sanitario')), ['G30=3400']);
  igual('si ese cuadro ya lo tiene, se quita', ver([d('G30', 3400, linea), d('G116', 3400, linea)], doc('Alcantarillado sanitario')), ['G30=3400']);
  igual('la línea de su propio cuadro se queda', ver([d('G119', 700, 'Herramientas global 1 700 1')], doc('Alcantarillado sanitario')), null);
  igual('sin un título que diga de qué sistema es, no se toca', ver([d('G116', 3400, linea)], doc('Alcantarillado sanitario').replace('Agua potable', 'Cuadro 1')), null);
  igual('si el documento no trae cuadro propio del otro sistema, no se toca', ver([d('G116', 3400, linea)], doc('Agua potable')), null);

  const m = (campo, cita) => ({ campo: `SOST!${campo}`, valor: 'X', cita });
  const marcas = (...datos) => sinMarcasDeMas(san, datos)?.map((x) => x.campo.slice(5)) ?? null;
  igual('la casilla que su cita no nombra sobra si otra sí la nombra', marcas(m('H53', 'Administración indirecta, por contrata.'), m('H54', 'por administración indirecta, por contrata.')), ['H53']);
  igual('dos fuentes que el documento nombra se quedan', marcas(m('O52', 'recursos ordinarios'), m('O56', 'recursos determinados (canon)')), null);
  igual('una sola marca se queda aunque la cita no la nombre', marcas(m('H54', 'por administración indirecta, por contrata.')), null);
}

log('\nceldas sin el prefijo de su hoja (hojasPorContexto)');
{
  const pedidos = new Set(['OYM!F30', 'OYM!F31', 'OYM!G77', 'PSOC!G76', 'PSOC!G77', 'PSOC!F30', 'PSOC!G78', 'I33', 'OYM!I33']);
  const datos = ['OYM!F31', 'F30', 'PSOC!G76', 'G77', 'PSOC!G78', 'Z99'].map((c) => ({ c, v: 1 }));
  igual('es la de la hoja del dato con prefijo más cercano', datos.map((d) => hojasPorContexto(datos, pedidos).get(d) ?? null), [null, 'OYM!F30', null, 'PSOC!G77', null, null]);
  const alInicio = [{ c: 'G77' }, { c: 'PSOC!G78' }];
  igual('al comienzo de la lista vale la del dato siguiente', hojasPorContexto(alInicio, pedidos).get(alInicio[0]), 'PSOC!G77');
  const san = await esquemaListo(registro.get('fte-saneamiento-urbano'));
  const ex = Object.create(Extractor.prototype);
  const cita = 'Mano de obra calificada personal 1 3 400 1';
  const r = ex.revisar(san, ['1.3', '3.7.1', '3.7.2', '4.3'], { datos: [{ c: 'OYM!E30', v: 'personal', cita }, { c: 'F30', v: 1, cita }, { c: 'G30', v: 3400, cita }, { c: 'PSOC!G76', v: 0.847, cita: 'bienes no transables 0.847' }, { c: 'G77', v: 0.79, cita: 'mano de obra calificada 0.79' }] }, { resumen: '', t0: Date.now() });
  igual('los datos sin prefijo ya no se pierden', r.datos.map((d) => `${d.campo}=${d.valor}`), ['OYM!E30=personal', 'OYM!F30=1', 'OYM!G30=3400', 'PSOC!G76=0.847', 'PSOC!G77=0.79']);
}

log('\nuna celda sin prefijo que también está en la hoja principal (riego tecnificado)');
{
  const rt = await esquemaListo(registro.get('fts-riego-tecnificado'));
  const ex = Object.create(Extractor.prototype);
  const cita = '2.2 Componentes de Aducción Canal de concreto 48.5 l/s 820 m 128 104 960';
  const de = (datos) => ex.revisar(rt, ['2', '19.1'], { datos }, `${cita}\nEN EL SECTOR 128`).datos.map((d) => `${d.campo}=${d.valor}`);
  igual('si sale de la línea que llena su fila en el anexo, es del anexo', de([{ c: 'COS!D23', v: 'Canal de concreto', cita }, { c: 'COS!F23', v: 820, cita }, { c: 'G23', v: 128, cita }, { c: 'COS!J23', v: 48.5, cita }]).includes('COS!G23=128'), true);
  igual('si sale de otra línea, es de la principal', de([{ c: 'COS!D23', v: 'Canal de concreto', cita }, { c: 'COS!F23', v: 820, cita }, { c: 'G23', v: 'EN EL SECTOR 128', cita: 'EN EL SECTOR 128' }]).includes('G23=EN EL SECTOR 128'), true);
  const { completarPorRotulo } = await import('../../backend/llenado/renglones.mjs');
  const oua = ['Organización\tNombre', 'Junta de usuarios\tJunta Bagua', 'Comisión de usuarios\tComisión La Peca', 'Comité de usuarios\tComité La Tranquilla'];
  const dado = [['E92', 1], ['E93', 2], ['E94', 3]].map(([campo, i]) => ({ campo, valor: oua[i].split('\t')[1], cita: oua[i] }));
  igual('el encabezado de un cuadro no es el dato de la fila que se le parece', completarPorRotulo(rt, dado, oua.join('\n')).map((d) => `${d.campo}=${d.valor}`), []);
  igual('una fila que sí está se completa', completarPorRotulo(rt, dado.slice(0, 2), oua.join('\n')).map((d) => `${d.campo}=${d.valor}`), ['E94=Comité La Tranquilla']);
  const lugar = [['E63', 'Junín'], ['E64', 'Tarma'], ['E65', 'Acobamba']].map(([campo, valor]) => ({ campo, valor, cita: 'x' }));
  igual('el ubigeo de la hoja principal, con sus nombres uno debajo de otro', ubigeosPorNombre(rt, new Map([['a', lugar]])).get('a').at(-1).valor, '120702');
}

log('\nvalores que dicen que el dato no está');
{
  igual('«Por designar» no es un dato', sinDato('Por designar'), true);
  igual('«Por definirse.» no es un dato', sinDato('Por definirse.'), true);
  igual('«Por definir con la comunidad el punto de captación» sí dice algo', sinDato('Por definir con la comunidad el punto de captación'), false);
  igual('una raya en un texto libre es una celda vacía', validar({ etiqueta: 'Características' }, '—').ok, false);
  igual('una raya que es opción de la lista sí vale', validar({ etiqueta: 'Bajo', validacion: { tipo: 'lista', valores: ['X', '-'] } }, '-').ok, true);
}

log('\ntablas de filas numeradas: el mismo elemento en la misma fila (numeradas.mjs)');
{
  // «Activo 1» a «Activo 8» (nombre, cantidad, estado), un cronograma sin nombres y los años de una proyección (su número dice cuál es).
  const campo = (hoja, seccion, etiqueta, fila, col, columna, validacion = null) => ({ id: `${hoja}!${'ABCDEFGH'[col - 1]}${fila}`, hoja, celda: `${'ABCDEFGH'[col - 1]}${fila}`, seccion, etiqueta, fila, col, columna, validacion });
  const num = { tipo: 'numero', detalle: 'Número' };
  const campos = [
    ...[1, 2, 3, 4, 5, 6, 7, 8].flatMap((k) => [campo('X', '2', `Activo ${k}`, 10 + k, 1, 'Activo'), campo('X', '2', `Activo ${k}`, 10 + k, 2, 'Cantidad', num), campo('X', '2', `Activo ${k}`, 10 + k, 3, 'Estado')]),
    ...[1, 2, 3, 4].flatMap((k) => [1, 2, 3].map((c) => campo('X', '3', `Componente ${k}`, 30 + k, c, `Periodo ${c}`, num))),
    ...[1, 2, 3].map((k) => campo('X', '4', `Reposición · Año ${k}`, 40 + k, 1, 'Monto', num)),
  ];
  const e = { campos, porId: new Map(campos.map((c) => [c.id, c])) };
  igual('reconoce las dos tablas de elementos, no la de años', tablasNumeradas(e).tablas.map((t) => `${t.rotulo}:${t.filas.length}`), ['Activo:8', 'Componente:4']);
  const fila = (f, nombre, cantidad, estado) => [['A', nombre], ['B', cantidad], ['C', estado]].filter(([, v]) => v !== undefined).map(([c, valor]) => ({ campo: `X!${c}${f}`, valor, cita: `${nombre} | ${cantidad}` }));
  const ver = (m, id, antes) => (m.get(id) ?? antes).map((d) => `${d.campo.slice(2)}=${d.valor}`).join(' ');
  const operador = [...fila(11, 'Captación', 1, 'Regular'), ...fila(12, 'Reservorio', 1, 'Malo'), ...fila(17, 'Conexiones domiciliarias', 3440, 'Regular')];
  let m = alinearNumeradas(e, new Map([['operador', operador]]));
  igual('una fila saltada (la tabla se pidió en dos llamadas) sube', ver(m, 'operador', operador), 'A11=Captación B11=1 C11=Regular A12=Reservorio B12=1 C12=Malo A13=Conexiones domiciliarias B13=3440 C13=Regular');
  const otro = [{ campo: 'X!A11', valor: 'Reservorio' }, { campo: 'X!C11', valor: 'Con fisuras' }, { campo: 'X!A12', valor: 'Conexiones' }, { campo: 'X!B12', valor: 3440 }, { campo: 'X!A13', valor: 'Línea de aducción' }, { campo: 'X!B13', valor: 1320 }, { campo: 'X!A14', valor: 'Presa de relaves' }];
  m = alinearNumeradas(e, new Map([['otro', otro], ['operador', operador]]));
  igual('otro archivo sigue el orden del que trae más datos; lo nuevo va al final y un nombre suelto no abre fila', ver(m, 'otro', otro), 'A12=Reservorio C12=Con fisuras A13=Conexiones B13=3440 A14=Línea de aducción B14=1320');
  m = alinearNumeradas(e, new Map([['operador', fila(11, 'Captación', 1, 'Regular')]]), new Map([['X', new Map([['A11', 'Reservorio'], ['B11', 1], ['A12', 'Captación'], ['B12', 1]])]]));
  igual('si la ficha ya tiene filas, manda su orden', ver(m, 'operador'), 'A12=Captación B12=1 C12=Regular');
  const doble = [...fila(11, 'Emisor', 1), ...fila(12, 'Captación', 1, 'Malo'), ...fila(13, 'Emisor', 1, 'Roto')];
  igual('el mismo elemento dos veces, sin contradecirse, es una fila', ver(alinearNumeradas(e, new Map([['x', doble]])), 'x', doble), 'A11=Emisor B11=1 A12=Captación B12=1 C12=Malo C11=Roto');
  const distintos = [...fila(11, 'Reservorio', 1, 'Malo'), ...fila(12, 'Reservorio', 2, 'Bueno')];
  igual('dos elementos con el mismo nombre y otros datos se quedan', alinearNumeradas(e, new Map([['x', distintos]])).size, 0);
  const crono = [['A31', 0.5, 'Plan de comunicación und 1 0.5 0.5'], ['B31', 0.5, 'Plan de comunicación und 1 0.5 0.5'], ['C32', 1, 'Plan de monitoreo und 1 1'], ['A33', 0.5, 'Plan de comunicación und 1 0.5 0.5']].map(([c, valor, cita]) => ({ campo: `X!${c}`, valor, cita }));
  igual('en un cronograma sin nombres, la línea repetida en otra fila se quita y los huecos se respetan', ver(alinearNumeradas(e, new Map([['x', crono]])), 'x', crono), 'A31=0.5 B31=0.5 C32=1');
  const anios = [{ campo: 'X!A42', valor: 7000, cita: 'Año 2: 7 000' }];
  igual('un cuadro por años no se toca', alinearNumeradas(e, new Map([['x', anios]])).size, 0);

  const san = await esquemaListo(registro.get('fte-saneamiento-urbano'));
  const d = (campo, valor, cita) => ({ campo: `INVE!${campo}`, valor, cita: cita ?? String(valor) });
  const nombres = [d('D12', 'Construcción'), d('E12', 'Reservorio'), d('D13', 'Reforzamiento'), d('E13', 'Reservorio'), d('D35', 'Construcción'), d('E35', 'Colector secundario'), d('D36', 'Construcción'), d('E36', 'Colector primario')];
  const fisico = [d('J95', 0.5, 'Reservorio (construcción) und 1 0.5'), d('J96', 1, 'Reservorio (reforzamiento) und 1 1'), d('J97', 4000, 'Colector secundario (construcción) ... 4000'), d('J98', 2500, 'Colector primario (construcción) ... 2500'), d('J115', 4000, 'Colector secundario (construcción) ml 19400 4000'), d('K99', 7, 'Línea sin cuadro con nombre 7')];
  const sigue = seguirNombres(san, new Map([['x', [...nombres, ...fisico]]])).get('x') ?? [];
  igual('el cronograma sigue las filas de su cuadro con nombres, también si es de otro sistema', sigue.slice(nombres.length).map((x) => `${x.campo}=${x.valor}`), ['INVE!J95=0.5', 'INVE!J96=1', 'INVE!J116=2500', 'INVE!J115=4000', 'INVE!K99=7']);
  igual('sin cuadro con nombres no se toca', seguirNombres(san, new Map([['x', fisico]])).size, 0);
  const todas = san.partes([...san.bloques.keys()].filter((b) => san.tieneBloque(b)));
  const enPartes = (t) => todas.filter((p) => [...t.campo.values()].some((c) => p.ids.has(c.id))).length;
  igual('una tabla numerada que cabe en una llamada no se corta', tablasNumeradas(san).tablas.filter((t) => t.campo.size <= 120 && enPartes(t) > 1).map((t) => t.seccion), []);
  const b1 = san.partes([san.bloqueDe('UPAP!C42')]).flatMap((p) => p.cortadas ?? []).filter((x) => x.seccion === '2.2.2.B.1');
  igual('la que no cabe dice qué filas van en cada llamada, sin saltar ninguna', [b1.length > 1, b1[0].de, b1.at(-1).a, b1.every((x, i) => i === 0 || x.de === b1[i - 1].a + 1)], [true, 1, 20, true]);
}

// Un 0 puesto donde el cuadro trae una raya no es un dato (saneamiento, O&M sin proyecto: «– – –»).
{
  const { ceroPorRaya } = await import('../../backend/llenado/valores.mjs');
  igual('0 leído de una raya del cuadro: no es un dato', ceroPorRaya(0, 'Equipos\tmensual\t1\t900\t6\t–\t–\t–'), true);
  igual('lo mismo con guion y con el 0 como texto', ceroPorRaya('0', 'Mano de obra calificada | personal | - | - | -'), true);
  igual('un cero escrito en la cita sí es el dato', ceroPorRaya(0, 'Equipos\tmensual\t0\t900\t6\t–\t–\t–'), false);
  igual('«0.00» también', ceroPorRaya(0, 'Expropiaciones – S/ 0.00'), false);
  igual('un cero dicho con palabras se respeta', ceroPorRaya(0, 'Conexiones con medidor – ninguna'), false);
  igual('un valor distinto de 0 no se toca', ceroPorRaya(6, 'Equipos\tmensual\t1\t900\t6\t–\t–\t–'), false);
  igual('sin raya en la cita no aplica', ceroPorRaya(0, 'Tarifa por conexión nueva: gratuita'), false);
  igual('un texto no es un cero', ceroPorRaya('No', 'Riesgo – – –'), false);
  igual('un cero con la cita recortada antes de las rayas: tampoco está escrito', ceroPorRaya(0, 'Mano de obra semicalificada\tpersonal\t2\t1 900\t12'), true);
  igual('«sin utilidad» dice el cero', ceroPorRaya(0, 'Administración directa, sin utilidad: 14 % de gastos generales sobre 2 400 000'), false);
  igual('una cita con una sola cifra no basta para dudar', ceroPorRaya(0, 'Conexiones clandestinas detectadas en 2025'), false);
}

// --- «Cargo por designar», cantidades con letras, renglones repetidos, celdas de un anexo sin prefijo y campos que
// nombran la alternativa 2 para decir que no la hay.
{
  const { enCifras, cantidadEnLetras, iguales } = await import('../../backend/llenado/valores.mjs');
  const { renglonRepetido } = await import('../../backend/llenado/propuesta.mjs');
  const { alternativaDeTexto } = await import('../../backend/llenado/alternativas.mjs');
  igual('«(cargo por designar)» no es un dato', sinDato('(cargo por designar)'), true);
  igual('«Responsable aún por designar.» tampoco', sinDato('Responsable aún por designar.'), true);
  igual('«[Por definir]» tampoco', sinDato('[Por definir]'), true);
  igual('«Pendiente de designación» tampoco', sinDato('Pendiente de designación'), true);
  igual('un nombre con «por» sí es un dato', sinDato('Ing. Julio César Huamán Llanos'), false);
  igual('una frase que solo menciona designar sí es un dato', sinDato('Supervisor designado por la entidad'), false);
  igual('«Dos carriles» en cifras', enCifras('Dos carriles'), '2 carriles');
  igual('un texto con cifras no se toca', enCifras('Dos tramos de 5.8 km'), 'Dos tramos de 5.8 km');
  igual('«Dos carriles» es lo mismo que «2»', iguales('Dos carriles', '2'), true);
  igual('y que el número 2', iguales(2, 'Dos carriles'), true);
  igual('pero no que 3', iguales('Dos carriles', '3'), false);
  igual('un texto largo que empieza con una cantidad no es la cifra', iguales('Dos carriles pavimentados con bermas de 1,20 m', '2'), false);
  igual('«Dos carriles» es cantidad con letras', cantidadEnLetras('Dos carriles'), true);
  igual('«Doscientos» no', cantidadEnLetras('Doscientos'), false);
  // Renglón repetido: dos filas libres de una columna de texto (dos campos de texto del mismo numeral y columna).
  const esq = await esquemaListo(registro.get('fte-adp'));
  const [f1, f2] = ['S2!AD94', 'S2!AD96'].map((id) => esq.porId.get(id));
  if (f1 && f2) {
    const dd = [
      { campo: 'S2!AD94', valor: 'Vía departamental AY-101 Huanta - Luricocha', cita: 'Vía departamental AY-101 Huanta - Luricocha' },
      { campo: 'S2!AD95', valor: 'Caminos vecinales a los anexos', cita: 'Caminos vecinales a los anexos' },
      { campo: 'S2!AD96', valor: 'Vía departamental AY-101 Huanta - Luricocha', cita: 'Vía departamental AY-101 Huanta - Luricocha | 7 km asfaltados' },
    ];
    const una = 'Vías\nVía departamental AY-101 Huanta - Luricocha | 7 km asfaltados\nCaminos vecinales a los anexos | 24 km afirmados';
    igual('el mismo renglón en dos filas: sale la segunda', [...renglonRepetido(esq, dd, una)], [2]);
    igual('si el documento lo trae dos veces, se quedan las dos', renglonRepetido(esq, dd, `${una}\nVía departamental AY-101 Huanta - Luricocha | otra`).size, 0);
    igual('sin el texto del documento no se toca', renglonRepetido(esq, dd, null).size, 0);
  } else igual('la plantilla fte-adp tiene las filas de vías', false, true);
  // Celdas sin prefijo de un anexo no pedido.
  const dx = [{ c: 'SOST!C61' }, { c: 'F61' }, { c: 'SOST!I61' }, { c: 'E68' }, { c: 'OM!E19' }];
  const todas = { has: (id) => ['SOST!F61', 'SOST!E68', 'OM!E68'].includes(id) };
  const m = hojasPorContexto(dx, todas, true);
  igual('«F61» entre dos datos de SOST es de SOST', m.get(dx[1]), 'SOST!F61');
  igual('«E68» entre SOST y OM, que los dos la tienen: no se adivina', m.has(dx[3]), false);
  igual('sin el modo estricto se queda con el de antes', hojasPorContexto(dx, todas).get(dx[3]), 'SOST!E68');
  igual('«(solo si no hay alternativa 2)» no es un campo de la alternativa 2', alternativaDeTexto('Sustento técnico de por qué hay una sola alternativa de solución (solo si no hay alternativa 2).'), null);
  igual('«sin alternativa 2» tampoco', alternativaDeTexto('Proyecto sin alternativa 2'), null);
  igual('«… · alternativa 2» sí', alternativaDeTexto('Tasa social de descuento · alternativa 2'), 2);
  igual('«no se plantea una segunda alternativa; metas de la alternativa 1» es de la 1', alternativaDeTexto('No se plantea una segunda alternativa; metas de la alternativa 1'), 1);
}

// --- «No hay norma técnica…» en la columna «Norma técnica» y el nombre de un archivo como dato.
{
  const { niegaLoPedido, esNombreDeArchivo } = await import('../../backend/llenado/propuesta.mjs');
  const norma = { columna: 'Cumple con los estándares de calidad del Sector · Norma técnica', etiqueta: 'Cumple con los estándares de calidad del Sector · Norma técnica' };
  igual('«No hay norma técnica específica…» en «Norma técnica»: no se propone', niegaLoPedido(norma, { valor: 'No hay norma técnica específica para estos activos' }), true);
  igual('«No existe una norma técnica» tampoco', niegaLoPedido(norma, { valor: 'No existe una norma técnica del sector' }), true);
  igual('el nombre de una norma sí', niegaLoPedido(norma, { valor: 'NTP 209.038 y R.M. 0274-2020-MIDAGRI' }), false);
  igual('un «No hay» de otra cosa sí', niegaLoPedido(norma, { valor: 'No hay plan operativo de mantenimiento' }), false);
  igual('un campo que pide describir se respeta', niegaLoPedido({ columna: 'Descripción', etiqueta: 'Descripción' }, { valor: 'No hay descripción del servicio de internet en la zona' }), false);
  igual('una lista (Sí / No) no entra', niegaLoPedido({ columna: 'Norma técnica', validacion: { tipo: 'lista', valores: ['SI', 'NO'] } }, { valor: 'No hay norma técnica' }), false);
  const nombres = ['04_Planteamiento_Tecnico_Costos_Cronograma_OyM.docx', '07_Acuerdo_Concejo.pdf'];
  igual('el nombre del archivo como dato: no se propone', esNombreDeArchivo('04_Planteamiento_Tecnico_Costos_Cronograma_OyM.docx', nombres), true);
  igual('sin la extensión y con espacios, igual', esNombreDeArchivo('04 Planteamiento Tecnico Costos Cronograma OyM', nombres), true);
  igual('un documento que el archivo nombra sí es un dato', esNombreDeArchivo('Acuerdo de Concejo N° 045-2026-MDL', nombres), false);
}

// --- Campos que el formato pide iguales (llenado.mismos).
{
  const { mismoDato } = await import('../../backend/llenado/propuesta.mjs');
  const vias = await esquemaListo(registro.get('fte-mtc-carreteras'));
  const f = [{ adjunto: 'a', nombre: '06.png', cita: 'Avance por BIMESTRE' }];
  const uno = new Map([['G238', [{ valor: 'BIMENSUAL', fuentes: f }]]]);
  mismoDato(vias, uno);
  igual('la periodicidad del cronograma físico pasa al financiero', uno.get('G226')?.[0]?.valor, 'BIMENSUAL');
  igual('con una nota que dice de dónde sale', /mismo dato/.test(uno.get('G226')?.[0]?.fuentes[0]?.nota ?? ''), true);
  const dos = new Map([['G238', [{ valor: 'BIMENSUAL', fuentes: f }]], ['G226', [{ valor: 'MENSUAL', fuentes: f }]]]);
  mismoDato(vias, dos);
  igual('si los archivos dan los dos, no se toca', dos.get('G226')[0].valor, 'MENSUAL');
  const duda = new Map([['G238', [{ valor: 'BIMENSUAL', fuentes: f }, { valor: 'MENSUAL', fuentes: f }]]]);
  mismoDato(vias, duda);
  igual('con dos valores en conflicto no se copia', duda.has('G226'), false);
}

// --- Cuadros leídos a medias, listas corridas y erratas (renglones.mjs), y reglas de descarte de la propuesta.
{
  const { completarRenglones, erratasDeMas, erratasSinUbicar, listasDesdeArriba } = await import('../../backend/llenado/renglones.mjs');
  const seis = await esquemaListo(registro.get('ftg-6b'));
  const { alinearNumeradas, seguirNombres } = await import('../../backend/llenado/numeradas.mjs');
  const { niegaLoPedido, cifraEnExplicacion, ceroInventado } = await import('../../backend/llenado/propuesta.mjs');
  const { validar } = await import('../../backend/llenado/valores.mjs');
  const san = await esquemaListo(registro.get('fte-saneamiento-urbano'));
  const adp = await esquemaListo(registro.get('fte-adp'));

  const factor = { validacion: { tipo: 'lista', valores: ['0.80', '0.62', '0.42', '0.50'] } };
  igual('«0.5» es la opción «0.50»', validar(factor, 0.5).valor, '0.50');
  igual('un número que no está en la lista no entra', validar(factor, 0.55).ok, false);

  const cuadro = [
    'Naturaleza\tComponente\tUnidad\tCantidad\tCosto unitario (S/)\tCosto directo (S/)',
    'Construcción\tColector secundario\tml\t8400\t205.4\t1725360',
    'Construcción\tEstación de bombeo de aguas residuales\tund\t1\t468000\t468000',
    'Construcción\tLínea de impulsión de aguas residuales\tml\t780\t298\t232440',
    'Construcción\tConexiones domiciliarias de alcantarillado\tund\t780\t–\t752700',
    'Total\t\t\t\t\t3178500',
  ].join('\n');
  const fila = (n, linea, vs) => Object.entries(vs).map(([col, valor]) => ({ campo: `INVE!${col}${n}`, valor, cita: cuadro.split('\n')[linea] }));
  const leido = [
    ...fila(36, 2, { D: 'Construcción', E: 'Estación de bombeo de aguas residuales', F: 'und', G: 1 }),
    ...fila(37, 3, { E: 'Línea de impulsión de aguas residuales', H: 298 }),
    ...fila(38, 4, { E: 'Conexiones domiciliarias de alcantarillado' }),
  ];
  const mas = new Map(completarRenglones(san, leido, cuadro).map((d) => [d.campo, d.valor]));
  igual('completa el costo del renglón leído a medias', mas.get('INVE!H36'), 468000);
  igual('y su cantidad', mas.get('INVE!G37'), 780);
  igual('completa el renglón de al lado que se saltó entero', [mas.get('INVE!E35'), mas.get('INVE!H35')], ['Colector secundario', 205.4]);
  igual('una raya no se completa', mas.has('INVE!H38'), false);
  igual('la fila del total no entra', [...mas.keys()].some((k) => /39$/.test(k)), false);
  igual('lo descartado por el análisis no vuelve', completarRenglones(san, leido, cuadro, [{ campo: 'INVE!H36' }]).some((d) => d.campo === 'INVE!H36'), false);
  igual('una sola fila leída no basta', completarRenglones(san, leido.slice(0, 4), cuadro).length, 0);
  igual('sin el texto del documento no hace nada', completarRenglones(san, leido, null).length, 0);
  // 3.05 del 06-B: tras la infraestructura quedan filas vacías y siguen los equipos. El renglón del tecle ya está en su fila.
  const f6b = await esquemaListo(registro.get('ftg-6b'));
  const activos = ['Sala de matanza | Norma 1 | Con filtraciones | Demoler la sala', 'Desagüe de la sala | Norma 2 | Canaleta abierta | Instalar la red', 'Tecle manual | Norma 3 | Cadena oxidada | Reemplazar por un riel'];
  const enSuFila = (f, i, n = 4) => activos[i].split(' | ').slice(0, n).map((valor, k) => ({ campo: `UP!${'EGJO'[k]}${f}`, valor, cita: activos[i] }));
  const conTecle = [...enSuFila(47, 0), ...enSuFila(48, 1), ...enSuFila(50, 2)];
  igual('un renglón que ya está en otra fila del cuadro no se copia al lado', completarRenglones(f6b, conTecle, activos.join('\n')).length, 0);
  igual('si no está en ninguna, sí se completa', completarRenglones(f6b, conTecle.slice(0, 8), activos.join('\n')).map((d) => d.campo), ['UP!E49', 'UP!G49', 'UP!J49', 'UP!O49']);

  const lista = ['(1) Implementación de Capacidades humanas', '(2) Implementación de Registro de cooperativas'].map((cita, i) => ({ campo: `S5!N${103 + i}`, valor: cita.slice(4), cita }));
  igual('una lista (1), (2) que empezó más abajo va desde la primera fila', [...listasDesdeArriba(adp, lista).values()], ['S5!N99', 'S5!N100']);
  igual('si los números no son 1, 2… no se mueve', listasDesdeArriba(adp, lista.map((d) => ({ ...d, cita: d.cita.replace('(1)', '(4)') }))).size, 0);

  const errata = 'Presupuesto, fila del equipo para inseminación artificial (kit).\n   DICE:       costo unitario directo S/ 5 600 por kit\n   DEBE DECIR: costo unitario directo S/ 6 500 por kit';
  const ajeno = [{ campo: 'S11!M24', valor: 5600, cita: 'Equipo para inseminación artificial (kit)\tS/ por unidad\t12\t5600' }];
  igual('la errata sin ubicar va al campo que tiene el valor errado', erratasSinUbicar(adp, errata, [], ajeno).map((d) => [d.campo, d.valor]), [['S11!M24', 6500]]);
  igual('«es Alta, no Media» corrige una opción de lista', erratasSinUbicar(seis, 'En la matriz de riesgos, la probabilidad de la baja asistencia en los meses de cosecha es Alta, no Media.', [], [{ campo: 'SOST!H80', valor: 'Media', cita: 'Mercado | Baja asistencia en los meses de cosecha | Media' }, { campo: 'SOST!H79', valor: 'Media', cita: 'Operacional | Fallas del sonido | Media' }]).map((d) => [d.campo, d.valor]), [['SOST!H80', 'Alta']]);
  const hogares = 'En la población afectada, el número de hogares es 28 140 y no 27 550.';
  const dosVeces = [{ campo: 'INVO!G24', valor: 28140, cita: hogares }, { campo: 'INVO!B7', valor: 28140, cita: hogares }];
  igual('la corrección va solo donde estaba el valor errado', [...erratasDeMas(dosVeces, [{ campo: 'INVO!G24', valor: 27550 }, { campo: 'INVO!B7', valor: 96420 }])].map((d) => d.campo), ['INVO!B7']);
  igual('y si nadie tenía el valor errado, no se quita nada', erratasDeMas(dosVeces, [{ campo: 'INVO!B7', valor: 96420 }]).size, 0);
  igual('si el valor errado está en dos campos, no se adivina', erratasSinUbicar(adp, errata, [], [...ajeno, { ...ajeno[0], campo: 'S11!M25' }]).length, 0);
  igual('si la línea habla de otra cosa, tampoco', erratasSinUbicar(adp, errata, [], [{ ...ajeno[0], cita: 'Alquiler de camioneta\t5600' }]).length, 0);
  const rural = await esquemaListo(registro.get('fte-saneamiento-rural'));
  const enLinea = '1. Informe de campo (documento 03): el caudal mínimo de la quebrada Shitariyacu dice 3.8 l/s; debe decir 3.1 l/s, por error de copia del 21/07/2026.';
  igual('«es de X, no de Y» también', erratasSinUbicar(rural, 'En el documento 03, el caudal de la quebrada Shitariyacu es de 3.1 l/s, no de 3.8 l/s.', [], [{ campo: 'AREA!L40', valor: 3.8, cita: 'Caudal quebrada Shitariyacu 3.8' }]).map((d) => [d.campo, d.valor]), [['AREA!L40', 3.1]]);
  igual('la errata en una sola línea también se ubica', erratasSinUbicar(rural, enLinea, [], [{ campo: 'AREA!L40', valor: 3.8, cita: 'Quebrada Shitariyacu 21/07/2026 4.2 3.8 1 236' }]).map((d) => [d.campo, d.valor]), [['AREA!L40', 3.1]]);

  // 8.03: un archivo trae el cuadro con todas sus columnas; otro nombra los activos en otro orden.
  const tec = (n, activo, resto = {}) => [['E', activo], ...Object.entries(resto)].map(([col, valor]) => ({ campo: `S8!${col}${n}`, valor, cita: activo }));
  const propio = [...tec(34, 'Tanque de nitrógeno', { B: 'Capacitación', L: 'Autonomía de 120 días' }), ...tec(35, 'Cercos', { B: 'Capacitación', L: 'Permite 12 potreros' })];
  const metas = [...tec(34, 'Cercos', { G: 'Cerco eléctrico' }), ...tec(35, 'Motos', { G: 'Motocicletas de 150 cc' }), ...tec(36, 'Tanque de nitrógeno', { G: 'Tanque de 35 litros' })];
  const alineado = new Map(alinearNumeradas(adp, new Map([['a', propio], ['b', metas]])).get('b').map((d) => [d.campo, d.valor]));
  igual('la tecnología de cada activo va en la fila de ese activo', [alineado.get('S8!G34'), alineado.get('S8!G35')], ['Tanque de 35 litros', 'Cerco eléctrico']);
  igual('y un activo que el cuadro no trae va al final', alineado.get('S8!E36'), 'Motos');

  // El cronograma del alcantarillado copiado en el de la PTAR, que no tiene componentes.
  const nombres = ['Colector secundario', 'Estación de bombeo de aguas residuales'].map((v, i) => ({ campo: `INVE!E${35 + i}`, valor: v, cita: v }));
  const meses = (fila0) => [[0, 'K', 1400], [0, 'L', 2000], [1, 'L', 0.4], [1, 'M', 0.6]].map(([f, col, valor]) => ({ campo: `INVE!${col}${fila0 + f}`, valor, cita: String(valor) }));
  const alc = meses(115);
  const sin = seguirNombres(san, new Map([['a', [...nombres, ...alc, ...meses(125)]]])).get('a') ?? [];
  igual('el cronograma copiado en un sistema sin componentes no se propone', [sin.some((d) => /12[56]$/.test(d.campo)), sin.filter((d) => /11[56]$/.test(d.campo)).length], [false, 4]);

  igual('«no tiene» en el correo no es un dato', niegaLoPedido({ etiqueta: 'Correo electrónico del representante' }, { valor: 'no tiene' }), true);
  igual('pero responde «Bermas»', niegaLoPedido({ etiqueta: 'Bermas: situación sin proyecto.' }, { valor: 'No tiene' }), false);
  igual('«No definido» nunca es un dato', niegaLoPedido({ etiqueta: 'Código de la UP' }, { valor: 'No definido' }), true);
  igual('una cifra suelta no explica los factores empleados', cifraEnExplicacion({ etiqueta: 'Tratamiento de aguas residuales: factores empleados para elegir la localización' }, { valor: 1070 }), true);
  igual('en una cantidad sí vale', cifraEnExplicacion({ etiqueta: 'Cantidad de medidores' }, { valor: 1070 }), false);
  igual('un cero con una cita que no está en el documento no vale', ceroInventado({ valor: 0, cita: 'No se reportan beneficios adicionales por año.' }, 'Tarifa media S/ 26.40\nUsuarios 2 600'), true);
  igual('si la frase está escrita, sí', ceroInventado({ valor: 0, cita: 'No se reportan beneficios adicionales' }, 'Nota: no se reportan beneficios adicionales.'), false);
}

log('\nacciones y cronogramas de otro archivo (Formato 6A, porCuadro.mjs)');
{
  const f6 = await esquemaListo(registro.get('ftg-6a'));
  const d = (campo, valor, cita = String(valor)) => ({ campo, valor, cita });
  const costos = [
    d('COST!B10', 'Central'), d('COST!B11', 'Construcción de la central'), d('COST!K11', 'm2'), d('COST!L11', 236), d('COST!J11', 1), d('COST!N11', 700),
    d('COST!B21', 'Patrullaje'), d('COST!B22', 'Adquisición de camionetas'), d('COST!J22', 3), d('COST!N22', 445),
    d('COST!B23', 'Adquisición de motocicletas'), d('COST!J23', 8), d('COST!N23', 143),
  ];
  const suelto = [
    d('COST!B11', 'Adquisición de camionetas'), d('COST!N11', 445), d('COST!B12', 'Construcción de la central'), d('COST!J12', 236), d('COST!N12', 700),
    d('COST!F103', 'Trimestres'), d('COST!F104', 5), d('COST!O176', 78, 'x'),
  ];
  const enGrupo = accionesEnSuGrupo(f6, new Map([['a', costos], ['b', suelto]]));
  igual('las acciones de un archivo sin componentes van al suyo; el metrado puesto en la cantidad se quita', enGrupo.get('b').slice(0, 4).map((x) => `${x.campo}=${x.valor}`), ['COST!B22=Adquisición de camionetas', 'COST!N22=445', 'COST!B11=Construcción de la central', 'COST!N11=700']);
  igual('el archivo que nombra los componentes no cambia', enGrupo.has('a'), false);
  igual('si ninguno los nombra, no se toca nada', accionesEnSuGrupo(f6, new Map([['b', suelto]])).size, 0);

  const enc = ['Acción', ...Array.from({ length: 15 }, (_, i) => `Mes ${i + 1}`), 'Total'].join('\t');
  const fila = (n, en, total) => [n, ...Array.from({ length: 15 }, (_, i) => en[i + 1] ?? ''), total].join('\t');
  const financiero = [enc, fila('Adquisición de camionetas', { 14: 445 }, 445), fila('Construcción de la central', { 2: 300, 3: 300, 4: 100 }, 700), fila('Adquisición de motocicletas', { 13: 143 }, 143)].join('\n');
  const fisico = [enc, fila('Construcción de la central', { 2: 78, 3: 78, 4: 80 }, 236), fila('Adquisición de camionetas', { 14: 3 }, 3), fila('Adquisición de motocicletas', { 13: 8 }, 8)].join('\n');
  const leido = (texto, datos = enGrupo.get('b')) => (cronogramaPorNombre(f6, new Map([['a', costos], ['b', datos]]), new Map([['b', texto]])).get('b') ?? []).filter((x) => x.agrupado || /Periodo \d/.test(x.nota ?? '')).map((x) => `${x.campo}=${x.valor}`).sort();
  igual('cada fila en su acción, de tres en tres meses, y cada cuadro en el suyo', leido(`${financiero}\n\n${fisico}`), ['COST!I111=600', 'COST!J111=100', 'COST!J176=156', 'COST!K176=80', 'COST!M122=445', 'COST!M123=143', 'COST!N186=3', 'COST!N187=8']);
  igual('un mes puesto como trimestre se corrige', cronogramaPorNombre(f6, new Map([['a', costos], ['b', enGrupo.get('b')]]), new Map([['b', fisico]])).get('b').some((x) => x.campo === 'COST!O176'), false);
  igual('un cuadro que no suma con las acciones no se usa', leido(financiero.replace(/\b(445|143|300|100)\b/g, '7')), []);
  igual('con otro tipo de periodo en la ficha, tampoco', leido(financiero, [d('COST!F103', 'Semestres')]), []);
  const otros = [d('COST!E58', 150), d('COST!E59', 60), d('COST!E60', 90)];
  const deOtros = [enc, fila('Gestión del proyecto', Object.fromEntries(Array.from({ length: 15 }, (_, i) => [i + 1, 10])), 150), fila('Expediente técnico', { 2: 40, 4: 20 }, 60), fila('Supervisión', { 7: 90 }, 90)].join('\n');
  igual('los otros costos, por el nombre fijo de su fila, aunque la IA se salte el cuadro', cronogramaPorNombre(f6, new Map([['a', otros], ['b', [d('COST!F103', 'Meses')]]]), new Map([['b', deOtros]])).get('b').slice(1).map((x) => `${x.campo}=${x.valor}`), ['COST!D152=30', 'COST!E152=30', 'COST!F152=30', 'COST!G152=30', 'COST!H152=30', 'COST!D153=40', 'COST!E153=20', 'COST!F154=90']);

  const lugar = [d('AREA!C10', 'Ucayali'), d('AREA!G10', 'Coronel Portillo'), d('AREA!K10', 'Yarinacocha'), d('AREA!C11', 'Ucayali')];
  igual('el ubigeo que falta sale de los nombres de su fila', ubigeosPorNombre(f6, new Map([['a', lugar]])).get('a').slice(4).map((x) => `${x.campo}=${x.valor}`), ['AREA!S10=250105']);
  igual('y no se toca si ya está', ubigeosPorNombre(f6, new Map([['a', [...lugar, d('AREA!S10', '250101')]]])).size, 0);

  const quedan = (datos, texto = null, otros = {}) => {
    const por = new Map(Object.entries({ a: datos, ...otros }));
    return (sinDeducidos(f6, por, new Map([['a', texto]])).get('a') ?? datos).map((x) => x.campo);
  };
  const deMontos = [d('GEST!B30', 'Construcción de la central', 'Construcción de la central | | 300 | 300 | 100'), d('GEST!F30', '01/06/2027', 'Construcción de la central | | 300…'), d('GEST!F15', '03/05/2027', 'Expediente técnico | 03/05/2027 | 30/06/2027')];
  igual('un cronograma de montos no da las fechas de las actividades', quedan(deMontos, financiero), ['GEST!F15']);
  igual('sin ese cronograma en el archivo, se quedan', quedan(deMontos, 'Construcción de la central | 01/06/2027').length, 3);
  const anios = [d('HORI!H10', 10, 'El horizonte es de 10 años'), d('HORI!L10', 10, 'El horizonte es de 10 años')];
  igual('la alternativa 3 que nadie describe no se llena', quedan(anios), ['HORI!H10']);
  igual('salvo que la cita la nombre', quedan([d('HORI!L10', 10, 'Alternativa 3: 10 años de funcionamiento')]), ['HORI!L10']);
  igual('o que otro archivo la describa', quedan(anios, null, { b: [d(f6.soloSi[1].con, 'Losa de asfalto')] }).length, 2);
  const impacto = [d('AMBI!F9', 'Riego diario', 'Polvo en obra\tRiego diario\t3 600'), d('COST!B46', 'Riego diario', 'Polvo en obra | Riego diario | 3 600'), d('COST!N46', 3600, 'Polvo en obra | Riego diario | 3 600')];
  igual('una medida del cuadro de impactos no es además una acción de 8.01', quedan(impacto), ['AMBI!F9']);
  igual('la que sí está en el cuadro de costos, se queda', quedan([impacto[0], d('COST!B46', 'Riego diario', 'M.3 Riego diario | Mes | 6 | 600 | 3 600')]), ['AMBI!F9', 'COST!B46']);
  const deCostos = 'M.2 | Riego y control de polvo | Obra | Mes | 6 | 1 500 | 9 000';
  igual('ni se quita si es el cuadro ambiental el que copió la fila de costos', quedan([d('AMBI!F9', 'Riego y control de polvo', deCostos), d('COST!B46', 'Riego y control de polvo', deCostos), d('COST!J46', 6, deCostos), d('COST!N46', 9000, deCostos)]).length, 4);
  const soloMencion = [d('BREC!B30', 'Servicio de seguridad', 'el servicio de seguridad'), d('BREC!B29', 'Patrullaje', 'el patrullaje')];
  igual('quien no da cifras de la oferta no agrega un servicio que nadie más tiene', filasConCifras(f6, new Map([['a', soloMencion], ['b', [d('BREC!B29', 'Patrullaje'), d('BREC!F29', 1095)]]])).get('a').map((x) => x.campo), ['BREC!B29']);
  igual('y si nadie las da, se queda lo que hay', filasConCifras(f6, new Map([['a', soloMencion]])).size, 0);

  // 06-B: activos por proceso, reposición en su año, dos acciones en una celda y filas sin nombre.
  const b6 = await esquemaListo(registro.get('ftg-6b'));
  const van = (m, id = 'a') => (m.get(id) ?? []).map((x) => `${x.campo}=${x.valor}`).sort();
  const t803 = ['Atención | Infraestructura | Edificio | Opció n 1 | Estructura metálica | Seguridad', 'Atención | Infraestructura | Edificio | Opción 2 | Concreto armado | Clima', 'Embarque | Infraestructura | Patio | Opción 1 | Pavimento rígido | Clima', 'Embarque | Intangibles | Sistema | Opción 1 | Software libre | Clima'].join('\n');
  const mal803 = [d('TECN!G46', 'Estructura metálica'), d('TECN!G47', 'Concreto armado'), d('TECN!E49', 'Patio'), d('TECN!G49', 'Pavimento rígido'), d('TECN!L49', 'Resiste'), d('TECN!G56', 'Software libre')];
  igual('cada activo de 8.03 va en su proceso y con su nombre', van(activosEnSuProceso(b6, new Map([['a', mal803]]), new Map([['a', t803]]))),
    ['TECN!E46=Edificio', 'TECN!E62=Patio', 'TECN!E72=Sistema', 'TECN!G46=Estructura metálica', 'TECN!G47=Concreto armado', 'TECN!G62=Pavimento rígido', 'TECN!G72=Software libre', 'TECN!L62=Resiste']);
  igual('si una tecnología no está en el cuadro, no se mueve nada', activosEnSuProceso(b6, new Map([['a', [...mal803, d('TECN!G58', 'Otra cosa')]]]), new Map([['a', t803]])).size, 0);
  const t902 = 'Activo\tUnidad\tCantidad\tAño 1\tAño 2\tAño 3\tAño 4\tAño 5\nLuces\tConjunto\t1\t\t\t206400\t\t';
  igual('la reposición va en el año del encabezado', van(montosEnSuPeriodo(b6, new Map([['a', [d('COST!B73', 'Luces'), d('COST!I73', 206400)]]]), new Map([['a', t902]]))), ['COST!B73=Luces', 'COST!H73=206400']);
  igual('y si ya está bien, no se toca', montosEnSuPeriodo(b6, new Map([['a', [d('COST!B73', 'Luces'), d('COST!H73', 206400)]]]), new Map([['a', t902]])).size, 0);
  igual('dos acciones en una celda van en dos', van(enDosCeldas(b6, new Map([['a', [d('BREC!I49', 'Cambio de cadena / Segundo operario')]]]))), ['BREC!I49=Cambio de cadena', 'BREC!I50=Segundo operario']);
  igual('una acción con barra pegada no se parte', enDosCeldas(b6, new Map([['a', [d('BREC!I49', 'Mantenimiento de equipos y/o redes')]]])).size, 0);
  igual('la medida sin su impacto no compite con la que sí lo nombra', van(sinSuNombre(b6, new Map([['a', [d('AMBI!F8', 'Drenaje'), d('COST!B11', 'Drenaje')]], ['b', [d('AMBI!B8', 'Polvo'), d('AMBI!F8', 'Riego')]]]))), ['COST!B11=Drenaje']);
  igual('y se queda si nadie nombra el impacto', sinSuNombre(b6, new Map([['a', [d('AMBI!F8', 'Drenaje')]]])).size, 0);
  const frase = 'El servicio consiste en poner a disposición de la población un espacio seguro';
  igual('la frase del documento gana a la que arma la IA', quedan([d('BREC!B9', 'Servicios deportivos: práctica libre', 'Práctica libre | Vecinos de 15 a 64 años')], null, { b: [d('BREC!B9', frase)] }), []);
  igual('si nadie trae la frase, no se quita ninguna', quedan([d('BREC!B9', 'Servicios deportivos: práctica libre', 'Práctica libre | Vecinos de 15 a 64 años')], null, { b: [d('BREC!B9', 'Otro texto armado', 'Vecinos de 15 a 64 años')] }), ['BREC!B9']);
}

log('\nfilas por nombre (ficha de riego)');
{
  const opciones = opcionesPorClave(['Elías Soplin Vargas', 'San Martín', 'San Martin', 'Rioja']);
  const distrito = { id: 'K19', etiqueta: 'Distrito', validacion: { tipo: 'texto', opciones } };
  igual('el distrito se escribe como en la lista de la ficha', validar(distrito, 'ELÍAS SOPLÍN VARGAS').valor, 'Elías Soplin Vargas');
  igual('dos opciones que solo cambian la tilde: se deja como vino', validar(distrito, 'San Martín').valor, 'San Martín');
  igual('uno que no está: se deja como vino', validar(distrito, 'Yuracyacu').valor, 'Yuracyacu');
  const cedula = ['Papa', 'Maíz amarillo duro', 'Papa', 'Alfalfa', null];
  igual('el nombre de la línea dice su fila', filasNombradas('Maíz amarillo duro | 53 | 3 500', cedula), [1]);
  igual('el mismo cultivo dos veces: las dos filas', filasNombradas('Papa blanca\t6000', cedula), [0, 2]);
  igual('una línea que nombra dos cultivos no dice cuál', filasNombradas('Papa y alfalfa: 5 000', cedula), null);
  igual('sin nombre, nada', filasNombradas('Total 12 500', cedula), null);
  const obras = ['Reforzamiento Estructural Canal de conducción', 'Construcción Canal de conduccion - Obras de arte', 'Implementación Capacidades del personal de la U.P. referente a la gestión.'];
  const naturalezas = ['Construcción', 'Reforzamiento Estructural', 'Implementación'];
  igual('«Canal de conducción» no son sus obras de arte', filasNombradas('Canal de conducción\tml\t2 450', obras, naturalezas), [0]);
  igual('y al revés', filasNombradas('Obras de arte del canal de conducción\tund\t6', obras, naturalezas), [1]);

  const riego = await esquemaListo(registro.get('fte-riego'));
  const actuales = await leerHojas(path.join(ROOT, 'conocimiento/plantillas/fte-riego/base.xlsx'), riego.hojas);
  const d = (campo, valor, cita) => ({ campo, valor, cita });
  const cult = [...['Papa', 'Maíz', 'Alfalfa'].map((v, i) => d(`BAL!A${101 + i}`, v, v)), ...['Cebolla', 'Papa', 'Maíz'].map((v, i) => d(`BAL!G${101 + i}`, v, v))];
  const costos = [d('VNP!C18', 3500, 'Maíz | 3 500'), d('VNP!C19', 3000, 'Alfalfa | 3 000'), d('VNP!C20', 6000, 'Papa | 6 000'), d('VNP!C139', 17000, 'Papa | 17 000 kg')];
  const van = new Map(filasPorNombre(riego, new Map([['a', cult], ['b', costos]]), actuales).get('b').map((x) => [x.campo, x.valor]));
  igual('el costo va a la fila de su cultivo en la cédula sin proyecto', [van.get('VNP!C18'), van.get('VNP!C19'), van.get('VNP!C20')], [6000, 3500, 3000]);
  igual('y el rendimiento con proyecto, a la de la cédula con proyecto', van.get('VNP!C140'), 17000);

  const acciones = [
    d('S5!G56', 'Reforzamiento Estructural', 'x'), d('S5!I56', 'Estructura de Captación (Bocatoma)', 'x'),
    d('S5!G59', 'Construcción', 'x'), d('S5!I59', 'Canal de conducción', 'x'),
    d('S5!G65', 'Implementación', 'x'), d('S5!I65', 'Capacidades del personal de la U.P. referente a la gestión.', 'x'),
    d('S5!F104', 'a 1.1', 'x'), d('S5!F105', 'a 2.1', 'x'), d('S5!J104', 'a 4.1', 'x'),
    d('S5!J22', 'Inadecuada infraestructura de derivación/captación.', 'x'), d('S5!J23', 'Inadecuada infraestructura de conducción.', 'x'), d('S5!J24', 'Inadecuada infraestructura de distribución.', 'x'), d('S5!J27', 'Débil organización de usuarios en la gestión.', 'x'),
  ];
  const obra = [d('S8!K89', 2450, 'Construcción del canal de conducción\tml\t2 450'), d('S11!M21', 612.5, 'Canal de conducción\tml\t612.50'), d('S11!M23', 9000, 'Capacidades del personal de la UP en gestión\tund\t9 000'), d('S11!K524', 88000, 'Estructura de captación (bocatoma)\t88 000')];
  const r = filasPorNombre(riego, new Map([['a', acciones], ['b', obra]]), actuales).get('b')?.map((x) => x.campo);
  igual('la meta, el costo y el intangible van a la fila de su acción', r, ['S8!K90', 'S11!M22', 'S11!M54', 'S11!K524']);

  const marcas = [d('S2!G90', 'NO', 'Inundaciones;No'), d('S2!G92', 'SI', 'Lluvias intensas;Sí'), d('S2!G96', 'SI', 'Sismos;Sí')];
  const planilla = [...marcas, d('CAR!D15', 1, 'Lluvias intensas;1;11'), d('CAR!D16', 8, 'Sismos;8;1')];
  const dePaso = [d('S2!G90', 'SI', 'Pierde la toma en cada creciente')];
  igual('un «SI» deducido en otro archivo no corre los peligros de la planilla', filasPorNombre(riego, new Map([['m', dePaso], ['p', planilla]]), actuales).has('p'), false);
  const expuestos = [...marcas, d('S3!B96', 'Estructura de Captación (Bocatoma)', 'x'), d('S3!B102', 'Canal de conducción', 'x')];
  const fragil = [d('VUL!F8', 'Mampostería', 'Lluvias intensas | Canal de conducción | Mampostería | 2'), d('VUL!J8', 2, 'Lluvias intensas | Canal de conducción | Mampostería | 2')];
  igual('peligro y activo juntos dicen la fila', filasPorNombre(riego, new Map([['a', [...expuestos, ...fragil]]]), actuales).get('a')?.slice(5).map((x) => x.campo), ['VUL!F9', 'VUL!J9']);
  igual('con el activo solo, no se mueve', filasPorNombre(riego, new Map([['a', [...expuestos, d('VUL!F8', 'Mampostería', 'Canal de conducción | Mampostería')]]]), actuales).size, 0);
  const medidas = [d('S3!B96', 'Estructura de Captación (Bocatoma)', 'x'), d('S3!B102', 'Canal de conducción', 'x'), d('MRR!D25', 'Canaletas de coronación', 'Canal de conducción | Canaletas de coronación | 48 000'), d('MRR!P25', 48000, 'Canal de conducción | Canaletas de coronación | 48 000')];
  igual('la medida de riesgo va al bloque de su activo', filasPorNombre(riego, new Map([['a', medidas]]), actuales).get('a')?.slice(2).map((x) => x.campo), ['MRR!D13', 'MRR!P13']);
  const { corregirSuma } = await import('../../backend/llenado/extractor.mjs');
  igual('una comprobación de porcentajes no cambia el valor', corregirSuma(0.4, 'Suma: 40 + 18 + 10 + 12 + 15 + 5 = 100'), null);
  igual('una suma mal hecha se corrige', corregirSuma(198, 'suma de 28 + 29 + 25 + 28 + 27 + 26')?.valor, 163);
  const { erratasSinUbicar } = await import('../../backend/llenado/renglones.mjs');
  const marzo = [{ campo: 'BAL!E61', valor: 18.6, cita: 'Marzo | 4.8 | 18.60 | 75 | 98 | 5' }];
  igual('«no es X sino Y»', erratasSinUbicar(riego, '- En el documento 07, la temperatura máxima de marzo no es 18.6 °C sino 18.9 °C.', [], marzo).map((x) => [x.campo, x.valor]), [['BAL!E61', 18.9]]);
  const activos = [d('S3!E48', 'Estructura de Captación (Bocatoma)', 'x'), d('S3!E53', 'Canal de conducción', 'x')];
  const mant = [d('S3!G74', '10/02/2026', 'Canal de conducción 10/02/2026 | Rutinario'), d('S3!XFB74', 'VERDADERO', '10/02/2026 | Rutinario')];
  igual('el mantenimiento va a la fila de su activo', filasPorNombre(riego, new Map([['a', [...activos, ...mant]]]), actuales).get('a')?.slice(2).map((x) => x.campo), ['S3!G78', 'S3!XFB78']);
}

// ---------------------------------------------------------------- catálogo de códigos (ubigeo del CIAI)
{
  const { codigosPorNombre, citaNombraCodigo } = await import('../../backend/llenado/valores.mjs');
  const ciai = await esquemaListo(registro.get('fte-ciai'));
  const c = ciai.porId.get('TERR!C7');
  const v = (x) => validar(c, x);
  igual('el código tal cual', v('080105').valor, '080105');
  igual('distrito, provincia y departamento', v('San Sebastián, Cusco, Cusco').valor, '080105');
  igual('escritos con sus títulos', v('Distrito de San Sebastián, provincia de Cusco, departamento de Cusco').valor, '080105');
  igual('Nasca y Echarati, que el catálogo escribe Nazca y Echarate', [v('Vista Alegre, Nasca, Ica').valor, v('Echarati, La Convención, Cusco').valor], ['110305', '080902']);
  igual('del departamento al distrito', v('Piura / Piura / Cura Mori').valor, '200107');
  igual('solo el distrito no basta: hay homónimos', v('San Sebastián').ok, false);
  igual('un código que no existe', v('999999').ok, false);
  igual('dos lugares con los mismos nombres: no se elige', codigosPorNombre(['01 | A | B | C', '02 | A | B | C']).get('a b c'), null);
  igual('la cita nombra el distrito del código', citaNombraCodigo(c, '080105', 'Ubicación: San Sebastián – Cusco'), true);
  igual('la cita habla de otro distrito', citaNombraCodigo(c, '080105', 'Ubicación: Santiago – Cusco'), false);
  igual('en un campo sin catálogo no vale', citaNombraCodigo(ciai.porId.get('UP!D14'), '080105', 'San Sebastián'), false);
}

// ---------------------------------------------------------------- opciones de lista marcadas, cortadas o abreviadas
{
  const { opcionAbreviada } = await import('../../backend/llenado/valores.mjs');
  const ciai = await esquemaListo(registro.get('fte-ciai'));
  const v = (id, x) => validar(ciai.porId.get(id), x);
  igual('«X» en una lista de una sola frase', v('PROB!B12', 'X').valor, 'Inadecuadas condiciones físicas para brindar el servicio de cuidado diurno');
  igual('«No» no marca la única frase', v('PROB!B12', 'No').ok, false);
  igual('«X» no elige entre varias', v('BREC!B39', 'X').ok, false);
  igual('cortada donde la corta el índice', String(v('PROB!G46', 'Acción 2.1.1 Implementación de capacidades humanas a los a').valor).replace(/\s+/g, ' ').startsWith('Acción 2.1.1 Implementación de capacidades humanas a los actores'), true);
  igual('cortada donde empiezan dos: no se elige', opcionAbreviada(['Transferencia de dominio a favor del Estado', 'Transferencia de dominio a favor del PNCM'], 'Transferencia de dominio a favor'), null);
  igual('«concejo» por «consejo»', String(v('UP!G85', 'Caso Municipalidad: Resolución de alcaldía y/o acuerdo de concejo').valor).startsWith('Caso Municipalidad'), true);
  igual('sin una frase intermedia', String(v('BREC!B39', 'El CIAI existe, sin embargo, dadas las condiciones de la infraestructura no se puede optimizar la oferta actual').valor).includes('factor de producción'), true);
  const { respuestaDeLaNota } = await import('../../backend/llenado/valores.mjs');
  const cond = ciai.porId.get('UP!I60');
  igual('la nota explica la respuesta contraria', respuestaDeLaNota(cond, 'Sí', 'El documento responde No: el local no está alejado, por lo que el valor es No.'), 'No');
  igual('la nota dice lo mismo que el valor', respuestaDeLaNota(cond, 'No', 'La pregunta está al revés, por lo que la respuesta es No.'), null);
  igual('la nota habla de otra cosa', respuestaDeLaNota(cond, 'Sí', 'El valor es No aplicable en el cuadro anterior'), null);
  const { corrigeAqui } = await import('../../backend/llenado/propuesta.mjs');
  const [antes, errata] = [{ valor: '28/05/2027', fuentes: [{ cita: 'Ejecución física' }] }, { valor: '11/06/2027', fuentes: [{ corrige: true, cita: 'termina el 11/06/2027 (dice 28/05/2027)' }] }];
  igual('una fecha corregida en la fe de erratas va primero', corrigeAqui(errata, [antes, errata]), 1);
  igual('terminada a su manera donde la corta el índice', v('PROB!F15', 'Insuficiente capacitación de recursos humanos que operan en el servicio').valor, 'Insuficiente capacitación de recursos humanos que operan en el CIAI');
  igual('«No» en una lista de dos con su negación', v('TECN!L66', 'No').valor, 'No se incluye en el PI');
  igual('«Sí» en una lista de dos con su negación', v('TECN!L66', 'Sí').valor, 'Se incluye en el PI');
  const directa = 'Causa directa deducida de las causas indirectas 1 y 2 que el documento reconoce.';
  igual('causa directa marcada por sus causas indirectas', notaDudosa(directa, ciai.porId.get('PROB!B12')), false);
  igual('esa explicación no sirve en un campo cualquiera', notaDudosa(directa, ciai.porId.get('UP!C9')), true);
  igual('«se asume 2025 como año -1» no es una duda del valor', notaDudosa('Se asume 2025 como año -1.'), false);
  igual('«se asume 2025 como último año completo (año -1)» tampoco', notaDudosa('Año -5 = 2021. Se asume 2025 como último año completo (año -1), según el periodo del documento.'), false);
  const { textoTrasRotulo } = await import('../../backend/llenado/valores.mjs');
  const juego = 'Aprendizaje infantil (cuidado y juego)';
  igual('copió solo el rótulo de la fila: vale lo que sigue', textoTrasRotulo(ciai.porId.get('UP!I28'), juego, `${juego} Las sesiones de juego se hacen por turnos`), 'Las sesiones de juego se hacen por turnos');
  igual('un texto que no es el rótulo se queda como está', textoTrasRotulo(ciai.porId.get('UP!I28'), 'Las sesiones', 'Las sesiones de juego se hacen por turnos'), null);
  igual('«se asume que son 30» sí lo es', notaDudosa('Se asume que son 30 niños en 2025.'), true);
  const { completarPorRotulo, erratasSinUbicar } = await import('../../backend/llenado/renglones.mjs');
  const { conHojaDeSuParte } = await import('../../backend/llenado/extractor.mjs');
  const anexos = ['A. Resumen ejecutivo', 'B. Informe técnico de la situación actual del CIAI', 'C. Evidencias de talleres, reuniones y acuerdos', 'D. Informe técnico de la propuesta de infraestructura', 'E. Opinión favorable del PNCM a la propuesta'];
  const txAnexos = ['Anexo\t¿Se presenta?', ...anexos.map((x, i) => `${x}\t${i === 4 ? '-' : 'Sí'}`)].join('\n');
  const dA = anexos.slice(0, 3).map((x, i) => ({ campo: `ANEX!P${7 + i}`, valor: 'Sí', cita: `${x} | Sí` }));
  igual('filas saltadas de un cuadro de rótulos fijos', completarPorRotulo(ciai, dA, txAnexos).map((d) => [d.campo, d.valor]), [['ANEX!P10', 'Sí']]);
  igual('con una sola fila leída no se sabe qué cuadro es', completarPorRotulo(ciai, dA.slice(0, 1), txAnexos), []);
  igual('una fila que el análisis descartó no se completa', completarPorRotulo(ciai, dA, txAnexos, [{ campo: 'ANEX!P10' }]), []);
  const riesgo = (n, xs) => [`Medidas, alternativa ${n}`, 'Peligro\tUnidad\tCantidad\tCosto unitario (S/)\tCosto total (S/)', ...xs, ''];
  const dR = (n, fila, l) => ['J', 'L', 'M', 'N'].map((col, i) => ({ campo: `COS${n}!${col}${fila}`, valor: i ? Number(l.split('\t')[i + 1]) : l.split('\t')[1], cita: l.replace(/\t/g, ' ') }));
  const [inu, inc, llu] = ['Inundaciones\tund\t32\t1450\t46400', 'Incendios urbanos\tml\t14\t760\t10640', 'Lluvias torrenciales\tml\t96\t118\t11328'];
  const inu2 = 'Inundaciones\tund\t32\t1690\t54080';
  const llu2 = 'Lluvias torrenciales\tml\t90\t118\t10620';
  const filaDe = (r) => ciai.campos.find((c) => c.id.startsWith('COS1!J') && c.etiqueta === `Medida frente a: ${r}`).fila;
  const dRiesgo = [...dR(1, filaDe('Inundaciones'), inu), ...dR(1, filaDe('Incendios urbanos'), inc), ...dR(1, filaDe('Lluvias intensas'), llu), ...dR(2, filaDe('Inundaciones'), inu2), ...dR(2, filaDe('Incendios urbanos'), inc)]
    .map((d) => (d.campo.startsWith('COS2') && d.cita.startsWith('Incendios') ? { ...d, cita: 'Incendios urbanos ml 15 760 11400', valor: { J: 'ml', L: 15, M: 760, N: 11400 }[d.campo[5]] } : d));
  const txRiesgo = [...riesgo(1, [inu, inc, llu]), ...riesgo(2, [inu2, 'Incendios urbanos\tml\t15\t760\t11400', llu2])].join('\n');
  igual('fila que falta en la alternativa 2, con el nombre leído en la 1', completarPorRotulo(ciai, dRiesgo, txRiesgo).map((d) => d.valor), ['ml', 90, 118, 10620]);
  const parte = conHojaDeSuParte({ datos: [{ c: 'I11', v: 104 }, { c: 'AMBI!I9', v: 1 }, { c: 'Z99', v: 1 }] }, new Set(['INVO!I11', 'AMBI!I9']));
  igual('celda sin prefijo: la de la hoja de su parte', parte.datos.map((d) => d.c), ['INVO!I11', 'AMBI!I9', 'Z99']);
  igual('celda que está en dos hojas de la parte: no se toca', conHojaDeSuParte({ datos: [{ c: 'I11' }] }, new Set(['INVO!I11', 'AMBI!I11'])).datos[0].c, 'I11');
  igual('celda que también está en la hoja principal: no se toca', conHojaDeSuParte({ datos: [{ c: 'B44' }] }, new Set(['GEST!B44']), ciai).datos[0].c, 'B44');
  const usuarios = [{ campo: 'UP!F121', valor: 30, cita: '2 021 | 30' }, { campo: 'UP!G121', valor: 30, cita: '2 022 | 30' }];
  igual('errata con el año: el del año que nombra', erratasSinUbicar(ciai, '- En el informe situacional (04), en 2021 el CIAI atendió a 31 niñas y niños, no a 30.', [], usuarios).map((d) => [d.campo, d.valor]), [['UP!F121', 31]]);
  igual('solo el código de la acción', String(v('PROB!G40', 'Acción 1.1.4').valor).includes('Rehabilitación'), true);
  igual('un código que no está', v('PROB!G40', 'Acción 1.1.9').ok, false);
  const { respuestaDeLaCita } = await import('../../backend/llenado/valores.mjs');
  igual('el renglón citado dice No', respuestaDeLaCita(cond, 'Sí', 'Alejado de botaderos, canales y otros peligros no mitigables | No'), 'No');
  igual('el renglón está en negativo: no se toca', respuestaDeLaCita(cond, 'Sí', 'No está alejado de agentes contaminantes | No'), null);
  igual('la nota explica el cambio: no se toca', respuestaDeLaCita(cond, 'Sí', 'Alejado de agentes contaminantes y otros peligros | No', 'La pregunta está al revés.'), null);
  igual('el renglón habla de otra cosa', respuestaDeLaCita(cond, 'Sí', 'Cuenta con cerco perimétrico | No'), null);
  const { marcasPorSustento } = await import('../../backend/llenado/propuesta.mjs');
  const sust = new Map([['PROB!J15', [{ valor: 'Ninguna cuidadora recibió formación', fuentes: [{ cita: 'x' }] }]]]);
  marcasPorSustento(ciai, sust);
  igual('la evidencia marca la causa indirecta y esta, la directa', [...sust.keys()], ['PROB!J15', 'PROB!F15', 'PROB!B15']);
  igual('sin la negación no es la misma opción', v('BREC!B39', 'El CIAI existe, sin embargo, dadas las condiciones de la infraestructura se puede optimizar la oferta actual').ok, false);
}

{
  log('dos registros según el monto (Formato N° 07-C)');
  const { juntarRegistros, repartirPorMonto, totalDeSuRegistro } = await import('../../backend/llenado/porMonto.mjs');
  const { hastaElNumero } = await import('../../backend/llenado/porCuadro.mjs');
  const { cuadrosPorPeriodos } = await import('../../backend/llenado/agrupar.mjs');
  const { erratasSinUbicar } = await import('../../backend/llenado/renglones.mjs');
  const io = await esquemaListo(registro.get('ioarr-7c'));
  const ebr = await esquemaListo(registro.get('fte-ebr'));
  const d = (o) => Object.entries(o).map(([campo, valor]) => ({ campo, valor, cita: String(valor) }));
  const en = (m, id) => Object.fromEntries((m.get(id) ?? []).map((x) => [x.campo, x.valor]));
  const costos = d({ C502: 'Rehabilitación', E502: 'Aulas', I502: 900000, C503: 'Reposición', E503: 'Proyectores', I503: 60000, C504: 'Reposición', E504: 'Carpetas', I504: 500000, I514: 20000, G577: 5 });
  const meses = d({ E532: 900000, F533: 60000, G534: 500000, F559: 12 });
  const porArchivo = new Map([['c', costos], ['m', meses]]);
  const r = repartirPorMonto(io, porArchivo);
  igual('el activo de 75 UIT o menos pasa al registro simplificado', [en(r, 'c').E621, en(r, 'c').I621], ['Proyectores', 60000]);
  igual('los que quedan suben una fila', [en(r, 'c').E502, en(r, 'c').E503, en(r, 'c').E504], ['Aulas', 'Carpetas', undefined]);
  igual('el cronograma va con su activo', en(r, 'm'), { E532: 900000, K621: 60000, G533: 500000 });
  igual('con los dos registros, los otros costos se quedan', en(r, 'c').I514, 20000);
  igual('el número de años vale para los dos', [en(r, 'c').G577, en(r, 'c').G641], [5, 5]);
  const solo = repartirPorMonto(io, new Map([['c', d({ E502: 'Camillas', I502: 11200, I514: 8400, E524: 'abril de 2027' })]]));
  igual('sin activos mayores, los otros costos pasan al simplificado y sobran las fechas del completo', en(solo, 'c'), { E621: 'Camillas', I621: 11200, I629: 8400 });
  const masiva = d({ E502: 'Cocina', I502: 30000, D460: 'I.E. 1', D461: 'I.E. 2' });
  igual('en una inversión masiva todos van en el registro completo', repartirPorMonto(io, new Map([['c', masiva]])).size, 0);
  const juntos = juntarRegistros(io, new Map([['c', d({ E502: 'Aulas', E621: 'Proyectores', J621: 100, E622: 'aulas' })]]));
  const reponer = d({ C336: 'Proyectores', E336: 'De 4 000 lúmenes', C337: 'Carpetas', E337: 'Talla 5' });
  igual('en la lista de reposición sale el activo del simplificado y el otro sube', en(repartirPorMonto(io, new Map([['c', costos], ['r', reponer]])), 'r'), { C336: 'Carpetas', E336: 'Talla 5' });
  const anual = [{ campo: 'E581', valor: 21700, cita: 'Costo anual de mantenimiento, después de rehabilitar | S/ 21 700' }];
  const cuadro = [{ campo: 'E581', valor: 3200, cita: 'Balanzas electrónicas | 3 200' }, { campo: 'E582', valor: 21700, cita: 'Cobertura de la nave | 21 700' }];
  igual('un monto anual sin decir de qué activo no compite con el cuadro', sinSuNombre(io, new Map([['a', [...d({ E502: 'Balanzas electrónicas', E503: 'Cobertura de la nave' }), ...cuadro]], ['b', anual]])).get('b'), []);
  const partida = 'La infraestructura está inscrita en la partida registral N° 40027715 de la Oficina Registral de Chincha';
  const deDos = ['H124', 'H152'].map((campo) => ({ campo, valor: '40027715', cita: partida }));
  igual('la misma frase escrita para dos activos: los dos', lineaEnDosFilas(io, deDos, `Cobertura. ${partida}.\nMuro. ${partida}.`).size, 0);
  igual('también si la lista lo nombra a medias', en(repartirPorMonto(io, new Map([['c', d({ E502: 'Aulas', I502: 900000, E503: 'Balanzas electrónicas', I503: 60000 })], ['r', d({ C336: 'Balanzas' })]])), 'r'), {});
  const { fichaJunta } = await import('../../backend/llenado/porMonto.mjs');
  const vista = fichaJunta(io, new Map([[io.hoja, new Map(Object.entries({ E502: 'Aulas', E621: 'Proyectores', J621: 100, E645: 7 }))]])).get(io.hoja);
  igual('lo escrito en los dos registros se ordena junto', [vista.get('E503'), vista.get('E533'), vista.get('E582'), vista.get('E621')], ['Proyectores', 100, 7, undefined]);
  igual('todos juntos antes de ordenar; el repetido, una vez', en(juntos, 'c'), { E502: 'Aulas', E503: 'Proyectores', E533: 100 });
  igual('ya escritos en la ficha: cada uno en su fila', en(repartirPorMonto(io, new Map([['c', d({ E502: 'Proyectores', I502: 60000 })]]), new Map([[io.hoja, new Map([['E621', 'Laptops'], ['E622', 'Proyectores']])]])), 'c'), { E622: 'Proyectores', I622: 60000 });
  {
    const llena = new Map([[io.hoja, new Map(Object.entries({ ...en(r, 'c'), ...en(r, 'm'), C336: 'Carpetas' }))]]);
    const c2 = d({ C502: 'Rehabilitación', E502: 'Aulas', I502: 900000, C503: 'Reposición', E503: 'Carpetas', I503: 500000, C504: 'Reposición', E504: 'Proyectores', I504: 60000 });
    const otra = repartirPorMonto(io, new Map([['c', c2], ['r', d({ C336: 'Carpetas', C337: 'Proyectores', E337: 'De 4 000 lúmenes' })]]), llena);
    igual('con la ficha ya llena, cada activo sigue en su registro', [en(otra, 'c').E621, en(otra, 'c').I621, en(otra, 'c').E503, en(otra, 'c').E504], ['Proyectores', 60000, 'Carpetas', undefined]);
    igual('…y el del simplificado no vuelve a la lista de reposición', en(otra, 'r'), { C336: 'Carpetas' });
  }
  igual('la capacidad de la parte de otro tipo pasa a la suya', en(repartirPorMonto(io, new Map([['c', d({ C502: 'Ampliación marginal del servicio', E502: 'Pozo', I502: 900000 })], ['f', d({ H207: 58.9 })]])), 'f'), { H241: 58.9 });
  const totales = new Map([['costo-total', [{ valor: 265200 }]]]);
  totalDeSuRegistro(io, totales, [{ id: 'E621' }]);
  igual('el total del documento es el del registro que tiene activos', [...totales.keys()], ['costo-simplificado']);
  const deLosDos = new Map([['costo-total', [{ valor: 1 }]]]);
  totalDeSuRegistro(io, deLosDos, [{ id: 'E621' }, { id: 'E502' }]);
  igual('con activos en los dos registros no se cambia', [...deLosDos.keys()], ['costo-total']);
  igual('sin la opción no hace nada', [juntarRegistros(ebr, porArchivo).size, repartirPorMonto(ebr, porArchivo).size], [0, 0]);
  const anios = hastaElNumero(io, new Map([['a', d({ G577: 3 })], ['b', d({ E581: 9, F581: 9, G581: 9, H581: 9, I581: 9 })]]));
  igual('los años que pasan del número que da otro archivo', Object.keys(en(anios, 'b')), ['E581', 'F581', 'G581']);
  igual('el archivo que da el número no se toca', hastaElNumero(io, new Map([['a', d({ G577: 1, E581: 9, F581: 9 })]])).size, 0);
  const porMes = 'Activo | Mes 1 | Mes 2 | Mes 3 | Total\nReservorio apoyado de 40 m3 | | 121 575 | 121 575 | 243 150';
  const deMes = ['Reservorio apoyado de 40 m3 ... 121 575 (Mes 3)', 'Reservorio apoyado de 40 m3 ... 01/04/2027'].map((cita) => ({ campo: 'J502', valor: '01/04/2027', cita }));
  igual('una fecha deducida del mes con monto, citada con puntos suspensivos', sinDeducidos(io, new Map([['a', deMes]]), new Map([['a', porMes]])).get('a')?.map((x) => x.cita), [deMes[1].cita]);
  const inicia = 'La ejecución se inicia en febrero de 2027 y dura 6 meses.';
  const general = ['J502', 'J503'].map((campo) => ({ campo, valor: '01/02/2027', cita: inicia }));
  const deFila = [{ campo: 'J502', valor: '01/03/2027', cita: 'Aulas | m2 | 1 840 | 01/03/2027 | 30/06/2027' }];
  igual('el inicio general de la obra no compite con la fecha de la fila', sinDeducidos(io, new Map([['a', general], ['b', deFila]]), new Map()).get('a')?.map((x) => x.campo), ['J503']);
  const generador = ['I504', 'J534', 'K534'].map((campo) => ({ campo, valor: campo === 'K534' ? 5 : 238600, cita: 'Generador eléctrico de respaldo | 238 600' }));
  const doble = 'El costo de inversión del generador eléctrico de respaldo no es S/ 238 600 sino S/ 246 100';
  igual('errata del costo y de su mes en la misma frase', erratasSinUbicar(io, `${doble}, y ese es también su monto en el mes 6 del cronograma. Lo demás no cambia.`, [], generador).map((x) => [x.campo, x.valor]), [['I504', 246100], ['J534', 246100]]);
  igual('si solo habla del costo, solo el costo', erratasSinUbicar(io, `${doble}.`, [], generador).map((x) => x.campo), ['I504']);
  const fuentes = ['F606', 'F610'].map((campo) => ({ campo, valor: 'X', cita: 'Se financia con recursos ordinarios y recursos' }));
  igual('dos marcas de una frase que el PDF partió en dos renglones', lineaEnDosFilas(io, fuentes, 'Se ejecutará por contrata. Se financia con recursos ordinarios y recursos\ndeterminados. Fin.').size, 0);
  igual('…y si la frase nombra una sola, solo esa', lineaEnDosFilas(io, fuentes, 'Se financia con recursos ordinarios y recursos\npropios. Fin.').size, 1);
  const { erratasConSuDato } = await import('../../backend/llenado/renglones.mjs');
  const suErrata = [{ campo: 'I503', valor: 95, cita: 'DEBE DECIR: 95', corrige: 90 }];
  const pasoA = new Map([['c', [{ campo: 'I502', valor: 90, cita: 'Camionetas 90' }, { campo: 'I503', valor: 60, cita: 'Aulas 60' }]], ['e', suErrata]]);
  igual('la errata sigue al dato que corrige', erratasConSuDato(pasoA, [{ archivo: 'e', campo: 'I503', valor: 90, cita: 'Camionetas 90' }]).get('e')?.map((x) => x.campo), ['I502']);
  igual('…y se queda si el dato no se movió', erratasConSuDato(pasoA, [{ archivo: 'e', campo: 'I502', valor: 90, cita: 'Camionetas 90' }]).size, 0);
  const pegado = cuadrosPorPeriodos(['Concepto | Mes 1 | Mes 2 Mes 3 | Mes 4', 'Supervisión | 100 | 8 360 8 360 | 50', 'Liquidación | | | 900'].join('\n'));
  igual('dos columnas que el PDF juntó', pegado[0].filas.map((f) => f.montos), [[100, 8360, 8360, 50], [null, null, null, 900]]);
  const otros = [{ campo: 'J532', valor: 230400, cita: 'Rehabilitación de aulas | 230 400 | 230 400' }, { campo: 'I532', valor: 230400, cita: 'Rehabilitación de aulas | 230 400 | 230 400' }];
  igual('errata con el mes: la columna de ese mes', erratasSinUbicar(io, 'En la programación financiera, el mes 6 de la rehabilitación de aulas es 243 400 y no 230 400.', [], otros).map((x) => [x.campo, x.valor]), [['J532', 243400]]);
  const escuela = (f, n, act) => d({ [`C${f}`]: `06012${n}`, [`D${f}`]: `I.E. ${['San Isidro', 'Victoria', 'Sapuena', 'Bagazán'][n]}`, [`F${f}`]: `61${n}400 E`, [`K${f}`]: act });
  const lista = alinearNumeradas(io, new Map([['h1', [...escuela(460, 0, 'Cocina'), ...escuela(461, 1, 'Cocina y purificador'), ...d({ I460: 'San Isidro' })]], ['h2', [...escuela(460, 2, 'Cocina'), ...escuela(461, 3, 'Cocina')]]]));
  igual('la segunda hoja de una lista sigue a la primera aunque repitan el activo', [en(lista, 'h2').D462, en(lista, 'h2').D463], ['I.E. Sapuena', 'I.E. Bagazán']);
  const objetivo = 'El objetivo de la optimización es aumentar el número de usuarios atendidos y reducir';
  const marcas = ['K193', 'K194', 'K195'].map((campo) => ({ campo, valor: 'X', cita: objetivo }));
  igual('la cita cortada se completa: la frase nombra las tres marcas', lineaEnDosFilas(io, marcas, `${objetivo} los tiempos de producción y reducir los tiempos del usuario en colas y desplazamientos.`).size, 0);
}

// ---------------------------------------------------------------- Formato 07-E: la memoria y el cuadro de costos
{
  const { filasConCifras } = await import('../../backend/llenado/porCuadro.mjs');
  const { erratasSinUbicar } = await import('../../backend/llenado/renglones.mjs');
  const e = await esquemaListo(registro.get('ioarr-7e'));
  const d = (o) => Object.entries(o).map(([campo, valor]) => ({ campo, valor, cita: String(valor) }));
  const en = (m, id) => Object.fromEntries((m.get(id) ?? []).map((x) => [x.campo, x.valor]));
  const memoria = d({ C100: 'Rehabilitación', D100: 'Cambio', E100: 'Apoyos de neopreno', F100: 'Infraestructura', C101: 'Rehabilitación', D101: 'Colocación', E101: 'Topes sísmicos', F101: 'Infraestructura', C102: 'Rehabilitación', D102: 'Reconstrucción', E102: 'Muros de contención', F102: 'Infraestructura', H102: 420 });
  const costos = d({ E100: 'Calzada asfaltada', G100: 'km', I100: 8648000, E101: 'Muros de contención', G101: 'm', I101: 1932000 });
  const juntos = new Map([['m', memoria], ['c', costos]]);
  const orden = alinearNumeradas(e, juntos);
  igual('el orden de los activos lo da el archivo con los costos', [en(orden, 'c').E100 ?? 'Calzada asfaltada', en(orden, 'm').E101], ['Calzada asfaltada', 'Muros de contención']);
  const limpio = filasConCifras(e, new Map([...juntos, ...orden]));
  igual('las partes que describe la memoria no son activos', Object.values(en(limpio, 'm')).some((x) => /neopreno|Topes/.test(x)), false);
  const discute = (otro) => en(filasConCifras(e, new Map([['c', d({ E100: 'Diques', G100: 'm3', H100: 3360, I100: 9, E101: 'Laptops', G101: 'Unidad', H101: 24, I101: 9, E102: 'Canal', G102: 'm', H102: 1340, I102: 9 })], ['o', d(otro)]])), 'o');
  igual('«cuatro diques» no discute con 3 360 m3', discute({ E100: 'Diques', H100: 4 }), {});
  igual('«20 laptops» sí discute con 24', discute({ E101: 'Laptops', H101: 20 }), { H101: 20 });
  igual('otra cantidad en la misma unidad también', filasConCifras(e, new Map([['c', d({ G102: 'm', H102: 1340, I102: 9 })], ['o', d({ G102: 'm', H102: 1430 })]])).get('o')?.map((x) => x.campo), ['H102']);
  const muro = ['I104', 'K134', 'J134'].map((campo) => ({ campo, valor: campo === 'I104' ? 299000 : 149500, cita: 'Muros parapeto | 149 500 | 149 500 | 299 000' }));
  const dos = 'El costo de inversión de los muros parapeto no es S/ 299 000 sino S/ 312 000; por eso su monto en el mes 7 del cronograma financiero no es S/ 149 500 sino S/ 162 500. Lo demás no cambia.';
  igual('dos correcciones en una frase: el costo y su mes', erratasSinUbicar(e, dos, [], muro).map((x) => [x.campo, x.valor]), [['I104', 312000], ['K134', 162500]]);
}

// ---------------------------------------------------------------- Ficha de defensa ribereña: las dos alternativas
{
  const { accionesSinRepetir } = await import('../../backend/llenado/porNombre.mjs');
  const { filasEnLasDos } = await import('../../backend/llenado/alternativas.mjs');
  const e = await esquemaListo(registro.get('fte-defensa-riberena'));
  const ids = (l) => (l ?? []).map((x) => x.campo);
  const obra = 'Construcción – Muro de protección\t865\t7 240\t6 262 600';
  const medida = 'Medidas de reducción del riesgo: Construcción – Muro de protección\t40\t7 240';
  const actuales = await leerHojas(path.join(ROOT, 'conocimiento/plantillas/fte-defensa-riberena/base.xlsx'), e.hojas);
  const accion = Object.entries({ 'S5!G56': 'Construcción', 'S5!I56': 'Muro de protección', 'S5!F104': 'a 1.1' }).map(([campo, valor]) => ({ campo, valor, cita: 'x' }));
  const sin = (cita, ...antes) => ids(accionesSinRepetir(e, new Map([['a', [...antes, m21, m31(cita)]]]), actuales).get('a'));
  const m31 = (cita) => ({ campo: 'S11!E31', valor: 'Muro de protección', cita });
  const m21 = { campo: 'S11!M21', valor: 7240, cita: obra };
  igual('el muro de la alternativa no es además una medida de reducción del riesgo', sin(obra, ...accion), ['S5!G56', 'S5!I56', 'S5!F104', 'S11!M21']);
  igual('si la línea dice que es una medida, se queda', sin(medida, ...accion), []);
  igual('sin las acciones de la alternativa no se decide', sin(obra), []);

  const plan = (uno, dos) => ['Cronograma físico de la alternativa 1', 'Acción\tBim 1\tBim 2', uno, '', 'Cronograma físico de la alternativa 2', 'Acción\tBim 1\tBim 2', dos].join('\n');
  const fila = 'Implementación – Plan de contingencia\t40 %\t60 %';
  const mitad = [{ campo: 'S11!J835', valor: 0.4, cita: fila }, { campo: 'S11!K835', valor: 0.6, cita: fila }];
  const con = (texto, datos = mitad) => ids(filasEnLasDos(e, new Map([['a', datos]]), new Map([['a', texto]])).get('a'));
  igual('la misma fila en las dos alternativas llena las dos', con(plan(fila, fila)), ['S11!J835', 'S11!K835', 'S11!J889', 'S11!K889']);
  igual('y de la 2 a la 1', con(plan(fila, fila), [{ campo: 'S11!J889', valor: 0.4, cita: fila }]), ['S11!J889', 'S11!J835']);
  igual('si la de la 2 es distinta, no se copia', con(plan(fila, fila.replace('40 %\t60', '50 %\t50'))), []);
  igual('si el valor no está en la línea, no se copia', con(plan(fila, fila), [{ ...mitad[0], valor: 0.7 }]), []);
  igual('si la línea ya está en otra fila de la otra alternativa, no se copia', con(plan(fila, fila), [mitad[0], { campo: 'S11!J890', valor: 0.4, cita: fila }]), []);
  const { renglonRepetido } = await import('../../backend/llenado/propuesta.mjs');
  const trazo = 'Ambas márgenes entre 0+000 y 1+450';
  const lugar = (cita) => [...renglonRepetido(e, [{ campo: 'S8!F59', valor: trazo, cita: trazo }, { campo: 'S8!F64', valor: trazo, cita }], `1\t${trazo}\n2\tMismo trazo de la alternativa 1`)];
  igual('«mismo trazo de la alternativa 1» no es un renglón repetido', lugar('2 | Mismo trazo de la alternativa 1'), []);
  igual('el renglón de la 1 copiado en la 2, sí', lugar(trazo), [1]);
  const dique = 'Construcción – Dique de protección\t20 %\t36 %';
  const doble = [
    ...Object.entries({ 'S5!G56': 'Construcción', 'S5!I56': 'Muro de protección', 'S5!G57': 'Construcción', 'S5!I57': 'Dique de protección', 'S5!G58': 'Construcción', 'S5!I58': 'Espigón', 'S5!F104': 'a 1.1', 'S5!F114': 'a 1.2', 'S5!F115': 'a 1.3' }).map(([campo, valor]) => ({ campo, valor, cita: 'x' })),
    { campo: 'S12!J49', valor: '0.80', cita: dique }, { campo: 'S12!H54', valor: 0.2, cita: dique }, { campo: 'S12!J56', valor: '0.80', cita: dique },
  ];
  igual('los porcentajes van con los factores de su acción', ids(filasPorNombre(e, new Map([['a', doble]]), actuales).get('a')).slice(9), ['S12!J49', 'S12!H47']);
  const { completarCronogramas } = await import('../../backend/llenado/porNombre.mjs');
  const acciones2 = doble.slice(0, 9);
  const avance = (n, ...filas) => [`Cronograma físico de la alternativa ${n}`, 'Acción\tTrimestre 1\tTrimestre 2\tTrimestre 3', ...filas].join('\n');
  const deDique = 'Construcción – Dique de protección\t\t40 %\t60 %';
  const deEspigon = 'Construcción – Espigón\t30 %\t70 %\t';
  const hoja = `${avance(1, 'Construcción – Muro de protección\t\t\t100 %')}\n\n${avance(2, deDique, deEspigon)}`;
  const completa = (...datos) => (completarCronogramas(e, new Map([['a', [...acciones2, ...datos]]]), new Map([['a', hoja]]), actuales).get('a') ?? []).slice(9 + datos.length).map((x) => [x.campo, x.valor]);
  igual('la fila del cronograma que falta se lee del cuadro', completa({ campo: 'S11!J873', valor: 0.3, cita: deEspigon }, { campo: 'S11!K873', valor: 0.7, cita: deEspigon }), [['S11!K872', 0.4], ['S11!L872', 0.6]]);
  const enHoja = (titulo) => completarCronogramas(e, new Map([['a', [...acciones2, { campo: 'S11!K872', valor: 0.4, cita: deDique }]]]), new Map([['a', `${titulo}\n${avance(2, deDique, 'Construcción – Espigón\t\t100 %')}`]]), actuales).get('a')?.slice(10).map((x) => x.campo);
  igual('en una hoja de cálculo, una fila sin sus vacías del final se lee', enHoja('## Sheet 3: Cronograma'), ['S11!K873']);
  igual('en otro texto no se sabe de qué periodo es', enHoja('Cronograma'), undefined);
  igual('si lo dado no coincide con el cuadro, no se completa', completa({ campo: 'S11!J873', valor: 0.5, cita: deEspigon }), []);
  igual('si no hay ninguna fila dada, tampoco', completa(), []);
  igual('si la otra alternativa ya tiene su dato, no se toca', con(plan(fila, fila), [mitad[0], { campo: 'S11!J889', valor: 0.4, cita: fila }]), []);
}

log('\nvolver a llenar y alternativa única');
{
  // Lo que un archivo nombra de paso en una lista que otro da completa no se propone, ni antes ni después de llenar.
  const adp = await esquemaListo(registro.get('fte-adp'));
  const agente = (n, nombre, resto = {}) => Object.entries({ B: nombre, ...resto }).map(([col, valor]) => ({ campo: `S4!${col}${n}`, valor, cita: `${nombre} ${valor}` }));
  const todo = { E: 'Cooperante', H: 'Baja natalidad del hato', N: 'Financia el proyecto' };
  const completa = ['Gobierno Regional', 'Municipalidad Distrital', 'Asociación de ganaderos', 'Comerciantes intermediarios'].flatMap((x, i) => agente(31 + i, x, todo));
  const dePaso = agente(31, 'Dirección Regional Agraria', { N: 'Padrón ganadero' });
  const quedan = (fichas) => {
    const m = alinearNumeradas(adp, new Map([['a', completa], ['b', dePaso]]), fichas);
    return { b: (m.get('b') ?? dePaso).length, avisos: m.avisos?.map((x) => `${x.nombre}|${x.lista}`) };
  };
  const esperado = { b: 0, avisos: ['Dirección Regional Agraria|a'] };
  igual('un agente nombrado de paso no se propone', quedan(new Map()), esperado);
  const llena = new Map([[adp.porId.get('S4!B31').hoja, new Map(completa.map((d) => [d.campo.slice(3), d.valor]))]]);
  igual('tampoco con la ficha ya llena', quedan(llena), esperado);
  const nueva = [...completa, ...agente(35, 'Universidad Nacional', todo)];
  const m = alinearNumeradas(adp, new Map([['a', nueva]]), llena);
  igual('un agente nuevo del archivo que da la lista sí', (m.get('a') ?? nueva).some((d) => d.campo === 'S4!B35' && d.valor === 'Universidad Nacional'), true);

  // El total de la inversión leído también como total de la alternativa 2, que no existe.
  const controles = async (texto) => {
    const p = await armarPropuesta({
      esquema: adp,
      adjuntos: [{ id: 'x', nombre: 'x.xlsx', texto: true, analisis: { estado: 'listo' } }],
      datosDe: async () => ({ version: 99, datos: [], totales: ['cronograma-total', 'cronograma-total-alt2'].map((control) => ({ control, valor: 2700000, cita: 'Total 2 700 000' })) }),
      textoDe: async () => texto,
      actuales: new Map(),
    });
    return p.cuadres.map((k) => k.id);
  };
  igual('con alternativa única no hay control de la alternativa 2', await controles('Total 2 700 000\nNo hay alternativa 2.'), ['cronograma-total']);
  igual('con dos alternativas sigue', await controles('Total 2 700 000'), ['cronograma-total', 'cronograma-total-alt2']);
}

// Limpieza pública: partidas de igual nombre, precios de reposición y filas «Otros»
{
  const lp = await esquemaListo(registro.get('fte-limpieza-publica'));
  const d = (campo, valor, cita = '') => ({ campo, valor, cita });
  const quedan = (datos, texto = '', b = []) => (sinDeducidos(lp, new Map([['a', datos], ['b', b]]), new Map([['a', texto]])).get('a') ?? datos).map((x) => x.campo);
  const geo = '03.02.02.05\tPROTECCIÓN DE GEOMEMBRANA CON GEOTEXTIL NO TEJIDO\tm2\t342.91\t48.37';
  igual('un renglón del presupuesto va en la partida de su código', quedan([d('PRS!D179', 342.91, geo), d('PRS!E179', 48.37, geo), d('PRS!D186', 342.91, geo), d('PRS!E186', 48.37, geo)], geo), ['PRS!D186', 'PRS!E186']);
  igual('aunque la cita no traiga el código', quedan([d('PRS!D179', 342.91, geo.slice(12)), d('PRS!D186', 342.91, geo)], geo), ['PRS!D186']);
  igual('dos renglones con el mismo metrado se quedan', quedan([d('PRS!D179', 342.91, geo.replace('02.05', '01.06')), d('PRS!D186', 342.91, geo)], `${geo.replace('02.05', '01.06')}\n${geo}`).length, 2);
  igual('con otra numeración en el documento no se quita nada', quedan([d('PRS!D179', 342.91, geo.replace('03.02.02.05', '7.1'))], geo.replace('03.02.02.05', '7.1')).length, 1);
  const rep = d('CE!H334', 7030, 'Reposición, Gestión: equipo de cómputo 7030');
  igual('el precio de reposición cede ante el de compra', quedan([rep], '', [d('CE!H334', 7300, 'Equipo de cómputo 1 7300')]), []);
  igual('si es el único, se queda', quedan([rep]), ['CE!H334']);
  const otras = [d('AB281', 'X', 'Otra acción'), d('AB286', 'X', 'Otro equipo')];
  igual('un «Otros» de gestión no lleva los carteles, que tienen fila propia', quedan([...otras, d('PT!D604', 4, 'Elaboración de carteles educativos y difusión en medios locales con mensajes 4'), d('PT!D610', 2, 'Pasantía a otra municipalidad 2')]), ['AB281', 'AB286', 'PT!D610']);
  igual('ni se llena si su acción no está marcada', quedan([d('PT!D610', 2, 'Pasantía a otra municipalidad 2')]), []);
  const planta = [d('PT!J367', 2, 'Extintor 2'), d('PT!J378', 2, 'Extintor 2')];
  igual('el cuadro de otro tipo de planta no se llena', quedan([d('PT!J353', 'SEMIMECANIZADO', 'Planta semimecanizada'), ...planta]), ['PT!J353', 'PT!J378']);
  igual('sin tipo conocido no se quita ninguno', quedan(planta).length, 2);
  igual('los precios del barrido manual sobran si solo es mixto', quedan([d('PT!C55', 'X', 'barrido mixto'), d('OM!H19', 15120, 'Barrenderos 15120')]), ['PT!C55']);
  igual('si están marcados los dos, se quedan', quedan([d('PT!C54', 'X', 'manual'), d('PT!C55', 'X', 'mixto'), d('OM!H19', 15120, 'Barrenderos 15120')]).length, 3);
}

// ---------------------------------------------------------------- Formato N° 05-B: fe de erratas en prosa y marcas en plural
{
  const { erratasDeMas, erratasSinUbicar } = await import('../../backend/llenado/renglones.mjs');
  const e = await esquemaListo(registro.get('fmt-5b'));
  const ajenos = [{ campo: 'E92', valor: 3460200, cita: 'Rehabilitación 3 460 200' }, { campo: 'L24', valor: 81.6, cita: 'Porcentaje de sistemas de riego en condiciones inadecuadas | 2024 | 81.6' }, { campo: 'L33', valor: 72.4, cita: 'Porcentaje de superficie agrícola sin riego | 2024 | 72.4' }];
  const costo = 'En el informe de costos se consignó por error S/ 3 460 200 para la rehabilitación: el costo referencial correcto\nes de S/ 3 640 200. El total corregido es de S/ 5 603 600.';
  const valor = 'El valor del indicador «Porcentaje de superficie agrícola sin riego» es 74.2 y no 72.4.';
  const halla = (t, a = ajenos) => erratasSinUbicar(e, t, [], a).map((x) => [x.campo, x.valor]);
  igual('«se consignó por error X…: el correcto es de Y», partido en dos renglones', halla(costo), [['E92', 3640200]]);
  igual('la errata que sigue también se ubica', halla(`${costo}\n${valor}`), [['E92', 3640200], ['L33', 74.2]]);
  igual('si nadie tiene el valor errado, nada', halla(costo, ajenos.slice(1)), []);
  const mal = [{ campo: 'H22', valor: 'Porcentaje de superficie agrícola sin riego', cita: valor }, { campo: 'L24', valor: 74.2, cita: valor }];
  igual('ya ubicada, sobra donde la puso la IA', [...erratasDeMas(mal.slice(1), ajenos, erratasSinUbicar(e, valor, mal, ajenos))].map((x) => x.campo), ['L24']);
  const otraFila = [{ campo: 'E91', valor: 3640200, cita: 'es de S/ 3 640 200' }];
  const conCosto = [...ajenos, { campo: 'E91', valor: 1875000, cita: 'Ampliación marginal del servicio 1 875 000' }];
  igual('el costo corregido no va en la fila de otro tipo', [...erratasDeMas(otraFila, conCosto, erratasSinUbicar(e, costo, otraFila, conCosto))].map((x) => x.campo), ['E91']);
  igual('si esa fila no tiene otro valor, se queda', erratasDeMas(otraFila, ajenos, erratasSinUbicar(e, costo, otraFila, ajenos)).size, 0);
  const frase = 'Las inversiones se ejecutarán por administración directa y con núcleos ejecutores.';
  const marcas = ['E103', 'E107'].map((campo) => ({ campo, valor: 'X', cita: frase }));
  igual('«núcleos ejecutores» nombra «Núcleo Ejecutor»: las dos marcas', lineaEnDosFilas(e, marcas, frase).size, 0);
  const una = 'Las inversiones se ejecutarán solo por administración directa de la entidad.';
  igual('si la frase nombra una sola, solo esa', [...lineaEnDosFilas(e, marcas.map((x) => ({ ...x, cita: una })), una)], [1]);
}

log(`\n${ok}/${ok + mal}`);
if (mal) process.exitCode = 1;
