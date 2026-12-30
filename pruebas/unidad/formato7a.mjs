// Formato 7A generado desde una ficha técnica (backend/formato7a.mjs, formato7a-fichas.mjs y xlsx-valores.mjs).
//   node pruebas/unidad/formato7a.mjs
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { componer, fecha, fichasCon7A, llenar7A, Origenes7A } from '../../backend/formato7a.mjs';
import { aUtm, coordenadas, leerProyecto, numero } from '../../backend/formato7a-fichas.mjs';
import { ponerValores } from '../../backend/xlsx-valores.mjs';
import { abrirLibro } from '../../backend/xlsx-celdas.mjs';
import { inflate, readZip } from '../../backend/xlsx-lock.mjs';
import { Registro } from '../../backend/conocimiento/registro.mjs';

let ok = 0;
let mal = 0;
const igual = (nombre, a, b) => {
  const bien = JSON.stringify(a) === JSON.stringify(b);
  bien ? ok++ : mal++;
  console.log(`  ${bien ? 'ok ' : 'MAL'} ${nombre}${bien ? '' : `\n      obtenido: ${JSON.stringify(a)}\n      esperado: ${JSON.stringify(b)}`}`);
};
const lanza = (nombre, fn, re) => {
  try {
    fn();
    igual(nombre, 'no lanzó', 'error');
  } catch (e) {
    igual(nombre, re.test(e.message), true);
  }
};

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const plantillas = path.join(RAIZ, 'conocimiento', 'plantillas');
const mapa = JSON.parse(fs.readFileSync(path.join(plantillas, 'fmt-7a', 'mapa.json'), 'utf8'));
const una = mapa.una;
const suma = (xs) => xs.reduce((a, b) => a + (b ?? 0), 0);
const R30 = (m) => [...m.acciones, ...Object.values(m.otras)];

// ---- datos sueltos
igual('número con separador de miles', [numero('1 250'), numero('1,250.50'), numero('S/ 30'), numero('dos')], [1250, 1250.5, 30, undefined]);
igual('fecha: mes y año, día completo, imposible', [fecha('05/2027'), fecha('01/05/2027'), fecha('31/02/2027'), fecha('mayo')], [46508, 46508, undefined, undefined]);
igual('fichas que llenan el 7A', fichasCon7A(), ['fte-riego', 'fte-adp', 'fte-ebr', 'fte-salud', 'fte-salud-mental', 'ftg-6a']);

// ---- lector y compositor con una ficha de riego inventada
const DG = 'DATOS GENERALES';
const CT = 'COSTO TOTAL';
const ficha = {
  [DG]: { G29: '10 Agropecuaria', B44: 'Mejoramiento', J44: 'servicio de provisión de agua para riego', U44: 'Distrito de Ejemplo, Provincia de Ejemplo', M51: 'Servicio de riego', B55: 'Superficie sin riego', M55: 'Hectárea', M58: '120' },
  'UNIDAD PRODUCTORA': { F14: 'Sistema de riego Ejemplo', C23: 'Piura', F23: 'Piura', I23: 'Tambogrande' },
  'PROBLEMA-OBJETIVO': { B49: 'Adecuado acceso', B56: 1, C56: 'Infraestructura suficiente', G56: 'Construcción', I56: 'Canales', B104: 'Alternativa con canal revestido', F104: 'a 1.1' },
  [CT]: { B21: 'Construcción', E21: 'Canal', G21: 'Infraestructura', I21: 'Metro', J21: 500, N21: 1000, N37: 1000, M45: 200, I524: 700, J524: 500, G524: 'Infraestructura', M96: 50, F515: '01/05/2027', F516: 'Mes', F517: 2, M103: 1250, L578: 1200, M193: 0 },
  GESTIÓN: { F26: '01/01/2027', G26: '28/02/2027', F40: '01/05/2027', G40: '30/06/2027', XFD52: 'VERDADERO', XFD85: true, B78: 'Comisión de Usuarios Ejemplo' },
};
const libro = (hojas) => ({ hoja: (h) => (hojas[h] ? new Map(Object.entries(hojas[h])) : undefined) });
const r = componer(leerProyecto('fte-riego', libro(ficha)), mapa);
const v = (c) => r.valores.get(c);
const [fila] = mapa.acciones;
igual('nombre del proyecto en mayúsculas', v(una.nombre), 'MEJORAMIENTO DEL SERVICIO DE PROVISIÓN DE AGUA PARA RIEGO EN SISTEMA DE RIEGO EJEMPLO DISTRITO DE EJEMPLO, PROVINCIA DE EJEMPLO');
igual('la función se copia', v(una.funcion), '10 Agropecuaria');
igual('componente, acción y activo', ['B', 'C', 'D'].map((c) => v(`${c}${fila}`)), ['Infraestructura suficiente', 'Construcción', 'Canal']);
igual('el costo de la acción lleva sus gastos generales', v(`J${fila}`), 1200);
igual('cronograma por factor', mapa.periodosCol.slice(0, 2).map((c) => v(`${c}${mapa.cronograma.Infraestructura}`)), [700, 500]);
igual('las metas físicas suman la cantidad total', mapa.periodosCol.reduce((s, c) => s + (v(`${c}${mapa.metas.Infraestructura}`) ?? 0), 0), 500);
igual('la alternativa cita sus acciones', v(mapa.alternativas[0]), 'Alternativa con canal revestido. Acciones: Construcción de Canales.');
igual('avisa si los costos no cuadran', r.avisos.some((a) => /50\.00 de diferencia/.test(a.texto)), true);
igual('una comisión de usuarios va al 8.5', [v(una.privada), v(una.uep)], ['Comisión de Usuarios Ejemplo', undefined]);
igual('modalidad y fuente marcadas', [v(mapa.modalidad[0]), v(mapa.fuente[0])], ['X', 'X']);
igual('nunca marca «viable»: queda pendiente', [v(mapa.viable), r.faltantes.some((f) => f.celda === mapa.viable)], [undefined, true]);
igual('un dato vacío se dice dónde llenarlo en la ficha', r.faltantes.find((f) => f.celda === una.objetivo) ?? r.faltantes.find((f) => f.celda === una.meta)?.enFicha, 'PROBLEMA-OBJETIVO, celda P49');
const vacia = componer(leerProyecto('fte-adp', libro({})), mapa);
const modelo = componer(leerProyecto('fte-riego', libro({
  [DG]: { B44: 'Mejoramiento', J44: 'Servicio de riego', U44: 'En la localidad de , distrito de , provincia de , departamento de' },
  'BRECHA DE SERVICIO': { G48: 0, L48: 0, F65: 0, G65: 0 },
  'EVALUACION SOCIAL': { F325: 0 },
  [CT]: { M103: 0 },
})), mapa);
igual('el texto modelo de la localización no va al nombre', modelo.valores.get(una.nombre), 'MEJORAMIENTO DEL SERVICIO DE RIEGO');
igual('los ceros de una ficha sin datos quedan pendientes', [[`E${mapa.capacidad[0]}`, `${mapa.anios[0]}${mapa.brecha[0]}`, `E${mapa.criterios[0]}`].map((c) => modelo.valores.get(c)), modelo.valores.has(una.argumentos)], [[null, null, null], false]);
{
  // Un texto que no cabe hace crecer su fila; los cortos y los números la dejan como estaba.
  const base = fs.readFileSync(path.join(plantillas, 'fmt-7a', 'base.xlsx'));
  const alto = (buf, fila) => Number(new RegExp(`<row r="${fila}"[^>]*?\\bht="([^"]+)"`).exec(inflate(readZip(buf).find((e) => e.name === 'xl/worksheets/sheet1.xml')).toString('utf8'))?.[1]);
  const lleno = ponerValores(base, mapa.hoja, new Map([['B210', 'Adecuada infraestructura de derivación y captación del sistema de riego'], ['B211', 'Riego'], ['J212', 5]]));
  igual('la fila crece solo si el texto no cabe', [alto(lleno, 210) > alto(base, 210), alto(lleno, 211), alto(lleno, 212)], [true, alto(base, 211), alto(base, 212)]);
}
igual('una ficha vacía no inventa datos', [...vacia.valores.keys()].filter((c) => c !== `E${mapa.documento[1]}`), []);

// ---- educación básica regular, con una ficha inventada
const escritas = [...r.valores.keys()]; // más abajo se comprueba que todas sean campos del formato
{
  const fila = (r, xs) => Object.fromEntries(Object.entries(xs).map(([c, x]) => [`${c}${r}`, x]));
  const meses = 'EFGHIKLMNOPQ';
  const FICHA = {
    C13: 'MEJORAMIENTO del servicio educativo de inicial y primaria de la I.E. Ejemplo', L18: 'MEJORAMIENTO', L20: 'X', L23: 123456, G27: '22- Educación', G31: 0,
    I39: 'Gobierno Local', I47: 'Gobierno Local', I55: 'Gobierno Local', I63: 'Municipalidad de Ejemplo',
    K70: 'X', K71: 'X', D70: 'Servicio de Educación Inicial', D71: 'Servicio de Educación Primaria', P70: 'X', P72: 'X',
    ...fila(80, { D: 'Calidad inicial', H: '%', M: 50, O: 1, P: 'Local educativo' }), ...fila(81, { D: 'Calidad primaria', H: '%' }), ...fila(88, { D: 'Cobertura inicial' }), ...fila(89, { D: 'Cobertura primaria' }),
    D104: 'PIURA', D106: 'PIURA', D108: 'TAMBOGRANDE', G106: 'EJEMPLO', E118: '0000001', L118: 'Sí', E119: '0000002', L119: 'No', E120: '0000003', L212: 500000, O212: 9400000,
    ...fila(144, { G: 'PIURA', I: 'PIURA', L: 'TAMBOGRANDE', N: 'Centro' }), ...fila(145, { G: 'PIURA', I: 'PIURA', L: 'TAMBOGRANDE' }),
    C466: 'Los estudiantes acceden a un servicio adecuado', F478: 'Construcción de aulas, ', L500: 2, L502: 10, L504: 12,
    ...fila(602, { D: 'Estudiantes de Educación Inicial (ciclo 1)', H: 'Estudiantes', K: 10, N: 100 }), ...fila(604, { D: 'Estudiantes de Educación Primaria', H: 'Estudiantes', K: 0, N: 0 }), K607: 10, N607: 100,
    ...fila(614, { F: 8, H: 0, I: 12, L: 1, M: 12 }), ...fila(615, { F: 20, H: 1, I: 25, L: 2, M: 25 }),
    ...fila(678, { D: 'Construcción', E: 'Aula', H: 'Infraestructura', I: 'aulas', K: 2, L: 'm2', M: 100, O: 1180, T: 1000, R: 46508 }),
    ...fila(679, { D: 'Construcción', E: 'Muro de contención', H: 'Infraestructura', I: 'estructuras', K: 1, L: 'ml', M: 30, O: 236, T: 200 }),
    ...fila(680, { D: 'Adquisición', E: 'Mobiliario de aula', H: 'Mobiliario', I: 'Nro. Mobiliario', K: 40, L: 0, M: '-', O: 118, T: 100 }), ...fila(681, { K: '-', M: '-', O: 0, T: 0 }),
    C473: 'Infraestructura adecuada', C474: 'Mobiliario adecuado', C792: 'Capacitación', K792: 50,
    K801: 10, K802: 20, K803: 30, K804: 40, K807: 1684, K812: 0, H822: 46508, H823: 'meses', H824: 12, R843: 1684,
    ...Object.fromEntries([...meses].flatMap((c) => [[`${c}829`, 118], [`${c}830`, 118], [`${c}831`, 0]])), O833: 59, Q833: 59, Q834: 0, Q835: 50, E838: 10,
    F857: 'X', I872: '05/2028', I873: '10 años', ...fila(881, { G: 5 }), G903: 1400, K909: 1500, K910: 15, K911: 200, I902: 0, M909: 300,
    C921: 'La municipalidad mantiene el local.', M957: 'Municipalidad de Ejemplo', M959: 'APAFA Ejemplo', M955: 200,
    ...fila(931, { C: 'Sismos', E: 'Sí', F: 'Muy Alto', K: 'Reforzamiento', P: 'Sí' }), ...fila(932, { C: 'Heladas', E: 'Sí', F: 'Medio', K: 'Doble vidrio', P: 'No' }),
    M975: 'X', M978: 'X', C978: '5. Modalidad de Administración Indirecta - Convenio', K984: 'X', K996: 'X', C1011: 'Consultora Ejemplo', G1011: 0, C1028: 'Cierra la brecha.', F1022: 'X',
  };
  const e = componer(leerProyecto('fte-ebr', libro({ FICHA })), mapa);
  const w = (c) => e.valores.get(c);
  const avisa = (re) => e.avisos.some((a) => re.test(a.texto));
  const falta = (c) => e.faltantes.some((f) => f.celda === c);
  const s = mapa.servicios;
  const [a1] = mapa.acciones;
  const fd = mapa.documento[1];
  const del = (r) => mapa.periodosCol.map((c) => w(`${c}${r}`));
  igual('EBR: el nombre viene armado de la ficha', w(una.nombre), 'MEJORAMIENTO DEL SERVICIO EDUCATIVO DE INICIAL Y PRIMARIA DE LA I.E. EJEMPLO');
  igual('EBR: programa de inversión con su código', [w(una.programaSi), w(una.programaNo), w(una.programaCodigo)], ['X', undefined, '123456']);
  igual('EBR: un cero de fórmula no es un texto', [w(una.grupo), falta(una.grupo), w(`H${fd}`), falta(`H${fd}`)], [undefined, true, undefined, true]);
  igual('EBR: primero la brecha de calidad; lo que no cabe se avisa', [s.map((x) => w(x.indicador)), avisa(/4 indicadores de brecha.*Cobertura primaria/)], [['Calidad inicial', 'Calidad primaria', 'Cobertura inicial'], true]);
  igual('EBR: copia OPMI, UF, UEI y UEP', [mapa.opmi[0], mapa.uf[0], mapa.uei[0], mapa.uep].map(w), ['Gobierno Local', 'Gobierno Local', 'Gobierno Local', 'Municipalidad de Ejemplo']);
  igual('EBR: los códigos modulares que se intervienen', mapa.upCodigo.map(w), ['0000001', '0000003', undefined, undefined]);
  igual('EBR: una localización copiada por fórmula no es otro lugar', [w(mapa.ambito[0][3]), w(mapa.ambito[1][0])], ['Centro', undefined]);
  igual('EBR: beneficiarios proyectados por la ficha', [w(una.beneficiarios), w(una.beneficiariosUltimo), w(una.beneficiariosSuma)], ['Estudiantes de Educación Inicial (ciclo 1): 10', 10, 100]);
  igual('EBR: la capacidad de inicial suma sus dos ciclos', ['E', 'F', 'G'].map((c) => w(`${c}${mapa.capacidad[0]}`)), [28, 25, 62]);
  igual('EBR: la acción se copia con sus indirectos', ['B', 'C', 'D', 'G', 'I', 'J'].map((c) => w(`${c}${a1}`)), ['Infraestructura adecuada', 'Construcción', 'Aula', 2, 100, 1180]);
  igual('EBR: el mobiliario no lleva dimensión; el intangible no pide activo', [w(`H${a1 + 2}`), w(`E${a1 + 3}`), falta(`D${a1 + 3}`)], [undefined, 'Intangibles', false]);
  igual('EBR: doce meses se juntan en seis bimestres', [w(una.tipoPeriodo), w(una.periodos), del(mapa.cronograma.Infraestructura), del(mapa.cronograma.Mobiliario).slice(4, 6)], ['Bimestre', 6, [236, 236, 236, 236, 236, 236, undefined, undefined, undefined], [59, 59]]);
  igual('EBR: las metas suman el total de la ficha', [suma(del(mapa.metas.Infraestructura)), suma(del(mapa.metas.Mobiliario)), w(`D${mapa.metas.Mobiliario}`)], [100, 40, 'Nro. Mobiliario']);
  igual('EBR: el costo total cuadra', [avisa(/no coincide|suman/), suma(R30(mapa).map((r) => w(`J${r}`))) + suma(mapa.otrosCostos.map(w))], [false, 1684]);
  igual('EBR: «10 años» es 10', w(una.funcionamiento), 10);
  igual('EBR: costo-eficacia sin VAN; la alternativa 2 sin costos no lleva indicadores', [0, 3, 4, 6].map((i) => w(`E${mapa.criterios[i]}`)).concat(w(`F${mapa.criterios[3]}`)), [undefined, 1500, 200, 15, undefined]);
  igual('EBR: peligros; una medida sin presupuesto se avisa', [w(`E${mapa.peligros.Sismos}`), w(`F${mapa.peligros.Sismos}`), w(`F${mapa.peligros.Heladas}`), avisa(/Doble vidrio/)], ['Muy alto', 'Reforzamiento', undefined, true]);
  igual('EBR: costo de las medidas con indirectos', w(una.costoRiesgos), 236);
  igual('EBR: financia la entidad y la organización privada', [w(una.uep), w(una.privada)], ['Municipalidad de Ejemplo', 'APAFA Ejemplo']);
  igual('EBR: modalidad sin equivalente', [w(mapa.modalidad[1]), avisa(/Convenio/)], ['X', true]);
  igual('EBR: quien elaboró la ficha y sus argumentos', [w(`F${fd}`), w(una.argumentos)], ['Consultora Ejemplo', 'Cierra la brecha.']);
  igual('EBR: no marca VIABLE aunque la ficha lo diga', [w(mapa.viable), falta(mapa.viable)], [undefined, true]);
  const otras = componer(leerProyecto('fte-ebr', libro({ FICHA: { ...FICHA, H823: 'trimestres', H824: 40 } })), mapa);
  igual('EBR: si ni juntando cabe, se avisa', otras.avisos.some((a) => /40 periodos/.test(a.texto)), true);
  const nueva = componer(leerProyecto('fte-ebr', await abrirLibro(path.join(plantillas, 'fte-ebr', 'base.xlsx'))), mapa);
  igual('EBR: una ficha vacía no inventa datos', [...nueva.valores.keys()], [una.funcion, una.division, una.sector, `E${fd}`]);
  escritas.push(...e.valores.keys());
}

// ---- lector de salud (la misma ficha con dos numeraciones de filas)
igual('coordenadas geográficas a UTM: Lima, en cualquier orden, y fuera del Perú', [aUtm(-12.0464, -77.0428), aUtm(-77.0428, -12.0464), aUtm(40, -3)], [{ este: 277617, norte: 8667488, zona: 18 }, { este: 277617, norte: 8667488, zona: 18 }, undefined]);
for (const [plantilla, archivo, { up, sectorUf, colUei, obj, ind, acc, eje, fun, cap, infra, equipo, total, inicio, fin, col, tot, ries, colCosto, mod, alt }] of [
  ['fte-salud', 'base.xlsm', { up: 69, sectorUf: 35, colUei: 'AB', obj: 175, ind: 179, acc: 185, eje: 'P210', fun: 'N221', cap: [121, 149], infra: 538, equipo: 552, total: 569, inicio: 575, fin: 597, col: ['I', 'J', 'L', 'M'], tot: 'AC', ries: 679, colCosto: 'AB', mod: 699, alt: 203 }],
  ['fte-salud-mental', 'base.xlsx', { up: 71, sectorUf: 37, colUei: 'AA', obj: 182, ind: 186, acc: 192, eje: 'P217', fun: 'N228', cap: [122, 135], infra: 489, equipo: 500, total: 517, inicio: 523, fin: 545, col: ['I', 'J', 'L', 'M'], tot: 'AB', ries: 639, colCosto: 'AA', mod: 659, alt: 210 }],
]) {
  const B = {
    I5: 'Mejoramiento', L5: 'DEL SERVICIO DE SALUD DE CENTRO EJEMPLO', I10: '20 SALUD', I13: 'SALUD', C17: 'SERVICIO DE SALUD', C19: 'NO PROCEDE LA FORMULACIÓN', X21: 5,
    [`K${sectorUf}`]: 'GOBIERNOS REGIONALES', [`${colUei}${sectorUf === 35 ? 29 : 30}`]: 'MANCOMUNIDADES MUNICIPALES', [`C${up}`]: '00001234', [`G${up}`]: 'CENTRO EJEMPLO', [`M${up}`]: 'LIMA',
    [`J${obj}`]: 'Adecuado acceso', [`C${ind}`]: 'Atenciones', [`J${acc}`]: 'Construcción de infraestructura', [`U${acc}`]: 'Construcción con módulos', [`K${alt}`]: 'Ampliar', [`T${alt}`]: 'Módulos',
    [eje]: 18, [fun]: 120, [fun.replace('N', 'N').replace(/\d+/, (x) => +x + 1)]: '13 años',
    [`M${cap[0]}`]: 100, [`AF${cap[0]}`]: 80, [`M${cap[0] + 1}`]: 50, [`AF${cap[0] + 1}`]: 40, [`AF${cap[1]}`]: 999,
    [`C${infra}`]: 'A. Infraestructura adecuada', [`J${infra}`]: 'Construcción de Consulta Externa', [`S${infra}`]: 'Infraestructura', [`U${infra}`]: 1000, [`C${equipo}`]: 'B. Equipamiento adecuado', [`J${equipo}`]: 'Adquisición de Equipos', [`S${equipo}`]: 'Equipamiento', [`U${equipo}`]: 500,
    [`U${total}`]: 1500, [`U${total + 2}`]: 30, [`I${inicio + 1}`]: 'MESES', [`I${inicio + 2}`]: 2, [`I${fin}`]: 600, [`J${fin}`]: 400, [`J${fin + 2}`]: 500, [`${tot}${fin + 11}`]: 1500,
    [`C${ries}`]: 'Desastre', [`I${ries}`]: 'Sismos', [`U${ries}`]: 'Alto', [`X${ries}`]: 'Reforzamiento', [`${colCosto}${ries}`]: 70, [`C${ries + 1}`]: 'Legal', [`I${ries + 1}`]: 'Saneamiento del predio', [`U${ries + 1}`]: 'Medio', [`X${ries + 1}`]: 'Trámite', [`${colCosto}${ries + 1}`]: 25,
    [`J${mod}`]: 'Administración Indirecta - Por contrata',
  };
  const e = componer(leerProyecto(plantilla, libro({ 'FTE Sección B-F': B })), mapa);
  const w = (c) => e.valores.get(c);
  const falta = (c) => e.faltantes.some((f) => f.celda === c);
  const avisa = (re) => e.avisos.some((a) => re.test(a.texto));
  const [a1, a2] = mapa.acciones;
  const n = `${plantilla}:`;
  igual(`${n} nombre, y «NO PROCEDE» no es un dato`, [w(una.nombre), w(mapa.servicios[0].indicador), falta(mapa.servicios[0].indicador)], ['MEJORAMIENTO DEL SERVICIO DE SALUD DE CENTRO EJEMPLO', undefined, true]);
  igual(`${n} nivel de gobierno según el sector`, [w(mapa.uf[0]), w(mapa.uei[0])], ['Gobierno Regional', 'Gobierno Local']);
  igual(`${n} la capacidad suma solo los ambientes que existen`, ['E', 'F'].map((c) => w(`${c}${mapa.capacidad[0]}`)).concat(w(`F${mapa.capacidad[1]}`)), [150, 120, undefined]);
  igual(`${n} acciones con su componente, activo y factor`, [a1, a2].map((r) => ['B', 'C', 'D', 'E', 'J'].map((c) => w(`${c}${r}`))), [['Infraestructura adecuada', 'Construcción', 'Consulta Externa', 'Infraestructura', 1000], ['Equipamiento adecuado', 'Adquisición', 'Equipos', 'Equipo', 500]]);
  igual(`${n} cronograma y total cuadran`, [w(`${mapa.periodosCol[0]}${mapa.cronograma.Infraestructura}`), w(`${mapa.periodosCol[1]}${mapa.cronograma.Equipo}`), avisa(/no coincide/)], [600, 500, false]);
  igual(`${n} el control concurrente no se copia: va en la Ejecución`, [[...e.valores.values()].includes(30), avisa(/control concurrente/)], [false, true]);
  igual(`${n} 120 meses de funcionamiento son 10 años`, w(una.funcionamiento), 10);
  igual(`${n} solo riesgos de desastres; el legal se avisa`, [w(`E${mapa.peligros.Sismos}`), w(una.costoRiesgos), avisa(/Saneamiento del predio/)], ['Alto', 70, true]);
  igual(`${n} por contrata`, w(mapa.modalidad[1]), 'X');
  igual(`${n} no marca VIABLE`, [w(mapa.viable), falta(mapa.viable)], [undefined, true]);
  const nueva = componer(leerProyecto(plantilla, await abrirLibro(path.join(plantillas, plantilla, archivo))), mapa);
  igual(`${n} una ficha vacía no inventa establecimiento, costos ni beneficiarios`, [mapa.upNombre[0], una.nombre, una.beneficiariosUltimo, `J${a1}`, mapa.localizacion[0][0]].map((c) => nueva.valores.get(c)), Array(5).fill(undefined));
  escritas.push(...e.valores.keys());
}

// ---- Formato 6A
{
  const cerca = (x, e, n) => !!x && Math.abs(x.este - e) < 60 && Math.abs(x.norte - n) < 60;
  igual('6A: coordenadas en una celda, escritas de varias formas', ['-12.0464, -77.0428', '-12,0464; -77,0428', `12°02'47" S  77°02'34" O`, 'Lat: -12.0464 Long: -77.0428', '18L 277617 8667488', 'E 277617 N 8667488'].map((x) => cerca(coordenadas(x), 277617, 8667488)), Array(6).fill(true));
  igual('6A: unas coordenadas que no se entienden no se inventan', [coordenadas('-12.0464'), coordenadas('ver plano'), coordenadas(undefined), coordenadas('40.4, -3.7')], Array(4).fill(undefined));
  igual('6A: fechas con el nombre del mes', [fecha('mayo de 2027'), fecha('Setiembre 2028'), fecha('septiembre de 2028'), fecha('15 de mayo del 2027'), fecha('mes 3 de 2027'), fecha('por definir 2027')], [46508, 46997, 46997, 46522, undefined, undefined]);

  const fila = (r, desde, xs) => Object.fromEntries(xs.map((x, i) => [`${String.fromCharCode(desde.charCodeAt(0) + i)}${r}`, x]));
  const accion = (r, B, E, G, I, J, N, mas) => ({ [`B${r}`]: B, [`E${r}`]: E, [`G${r}`]: G, [`I${r}`]: I, [`J${r}`]: J, [`N${r}`]: N, [`G${r + 100}`]: G, ...mas });
  const F6 = {
    'DATOS GENERALES': { R9: 'Gobierno Local', G21: '08 Comercio', G29: 'Mercado de abastos', B36: 'Mejoramiento', J36: 'servicio de comercialización en el mercado Ejemplo', Q36: 'distrito de Ejemplo', M43: 'Servicio de comercialización', B47: 'Porcentaje de mercados inadecuados', M47: 'Porcentaje', U47: 2025, Y47: 0.889, B48: 'Porcentaje de puestos sin servicio', M52: 96 },
    'AREA DE ESTUDIO': { ...Object.fromEntries([['C', 'Cusco'], ['G', 'Cusco'], ['K', 'Ejemplo'], ['O', 'Centro']].map(([c, v]) => [`${c}25`, v])), C10: 'Lima' },
    'UNIDAD PRODUCTORA': { F5: 'Mercado Ejemplo', J7: 'MA-01, MA-02', C14: 'Cusco', F14: 'Cusco', I14: 'Ejemplo', L14: 'Centro', O14: '-13.5183, -71.9781', C15: 'Cusco', O15: 'ver plano' },
    'PROBLEMA-OBJETIVO': { B45: 'Adecuado servicio', F45: 'Porcentaje de mercados inadecuados', M45: 'Porcentaje', N45: 0.889, B99: 'Módulo de un piso', B102: 'Módulo de dos pisos' },
    'HORIZONTE DE EVALUACIÓN': { H7: 1.5, H10: 10, H12: 11.5 },
    'BRECHA DE SERVICIO': { B15: 'Venta', E15: 'Puestos/Año', ...fila(15, 'F', [100, 110]), ...fila(29, 'F', [4, 4]), ...fila(43, 'F', [96, 106]) },
    'COSTO TOTAL': {
      B10: 'Infraestructura adecuada', ...accion(11, 'Construcción del módulo', 'Puestos', 'Infraestructura', 'Puesto', 96, 1000, { K11: 'm2', L11: 50, I111: 400, L111: 600, H176: 'm2', J176: 20, M176: 30 }),
      ...accion(12, 'Construcción de cobertura', 'Cobertura', 'Infraestructura', 'Cobertura', 1, 500, { K12: 'm2', L12: 10, J112: 500, H177: 'm2', K177: 10 }),
      B21: 'Equipamiento adecuado', ...accion(22, 'Adquisición de balanzas', 'Balanzas', 'Equipamiento', 'Equipo', 5, 200, { I122: 200, H186: 'Equipo', J186: 5 }),
      B43: 'Medidas de reducción del riesgo y de mitigación ambiental', ...accion(44, 'Construcción de canaletas', 'Drenaje', 'Infraestructura', 'Canaleta', 2, 100, { I144: 100, H204: 'm', J204: 7 }),
      E58: 30, E59: 20, E60: 10, E61: 5, E62: 15, E66: 1880, G84: 'setiembre de 2028', G85: 10, ...fila(93, 'F', [9, 9]),
      F102: 'mayo de 2027', F103: 'Cuatrimestres', F104: 12, ...fila(152, 'D', [30]), ...fila(153, 'D', [20]), ...fila(154, 'D', [10]), O155: 5, ...fila(156, 'D', [0, 15]), P158: 1880, H167: 1880,
    },
    'EVALUACION SOCIAL': { F9: 1500, F10: 0.21, G9: 900 },
    SOSTENIBILIDAD: { G7: 'Municipalidad de Ejemplo', K7: 'ROF', B18: 'Legal', E18: 'Reclamos por los puestos', B19: 'Contexto de cambio climático', E19: 'Lluvias más intensas', H19: 'Media', J19: 'Moderado', L19: 'Canaletas', B20: 'Contexto de cambio climático', E20: 'Tormentas que dañan la red', L20: 'Cable autosoportado' },
    'GESTIÓN': { F9: 46510, G9: 46600, F29: 46610, G29: 46900, G52: 'X', G58: 'x', G62: 'X' },
    CONCLUSIONES: { B6: 'Es socialmente rentable\nEs sostenible' },
  };
  const e = componer(leerProyecto('ftg-6a', libro(F6)), mapa);
  const w = (c) => e.valores.get(c);
  const falta = (c) => e.faltantes.some((f) => f.celda === c);
  const avisa = (re) => e.avisos.some((a) => re.test(a.texto));
  const calcula = (re) => e.calculados.some((a) => re.test(a.texto));
  const del = (r) => mapa.periodosCol.map((c) => w(`${c}${r}`)).slice(0, 5);
  const [a1] = mapa.acciones;
  const [s1, s2] = mapa.servicios;
  igual('6A: el nombre une el servicio con su lugar', w(una.nombre), 'MEJORAMIENTO DEL SERVICIO DE COMERCIALIZACIÓN EN EL MERCADO EJEMPLO DEL DISTRITO DE EJEMPLO');
  igual('6A: es una ficha simplificada', w(`E${mapa.documento[0]}`), 'X');
  igual('6A: un servicio con dos indicadores y una sola contribución', [s1, s2].map((x) => [w(x.servicio), w(x.valor), w(x.contribucion), falta(x.contribucion)]), [['Servicio de comercialización', 88.9, 96, false], ['Servicio de comercialización', undefined, undefined, true]]);
  igual('6A: varios códigos de unidad productora', mapa.upCodigo.slice(0, 3).map(w), ['MA-01', 'MA-02', undefined]);
  igual('6A: coordenadas a UTM; las que no se entienden se avisan', [/^\d{6}; \d{7}$/.test(w(mapa.localizacion[0][4])), w(mapa.localizacion[1][4]), falta(mapa.localizacion[1][4]), avisa(/ver plano/)], [true, undefined, false, true]);
  igual('6A: el ámbito es el área de influencia, no la de estudio', [w(mapa.ambito[0][0]), w(mapa.ambito[1][0])], ['Cusco', undefined]);
  igual('6A: el valor actual del indicador no es la meta', [w(una.meta), falta(una.meta), avisa(/punto de partida/)], [undefined, true, true]);
  igual('6A: la capacidad con proyecto suma la contribución', ['E', 'F', 'G'].map((c) => w(`${c}${mapa.capacidad[0]}`)), [undefined, 4, 100]);
  igual('6A: la brecha es oferta menos demanda', mapa.anios.slice(0, 3).map((c) => w(`${c}${mapa.brecha[0]}`)), [-96, -106, undefined]);
  igual('6A: acciones con su componente, factor y fechas de la etapa', ['B', 'C', 'D', 'E', 'G', 'I', 'J', 'K', 'L', 'M', 'N'].map((c) => w(`${c}${a1 + 2}`)), ['Equipamiento adecuado', 'Adquisición de balanzas', 'Balanzas', 'Equipo', 5, undefined, 200, 46510, 46600, 46610, 46900]);
  igual('6A: la línea de base va con la gestión y el total cuadra', [w(mapa.otrosCostos[0]), avisa(/suman|no coincide/), calcula(/línea de base/)], [45, false, true]);
  igual('6A: doce cuatrimestres se juntan en cuatro años', [w(una.tipoPeriodo), w(una.periodos), del(mapa.cronograma.Infraestructura), del(mapa.cronogramaOtros[0]), del(mapa.cronogramaOtros[3])], ['Año', 4, [1000, 600, undefined, undefined, undefined], [45, undefined, undefined, undefined, undefined], [undefined, undefined, undefined, 5, undefined]]);
  igual('6A: las metas de cada factor, solo en la unidad de su acción más costosa', [w(`D${mapa.metas.Infraestructura}`), del(mapa.metas.Infraestructura), w(`D${mapa.metas.Equipo}`), del(mapa.metas.Equipo)[0]], ['m2', [30, 30, undefined, undefined, undefined], 'Equipo', 5]);
  igual('6A: sin respuesta sobre el aporte, no se marca NO', [w(una.aporteNo), w(una.aporteSi), falta(una.aporteSi)], [undefined, undefined, true]);
  const con = (marcas) => componer(leerProyecto('ftg-6a', libro({ ...F6, 'COSTO TOTAL': { ...F6['COSTO TOTAL'], ...marcas } })), mapa).valores;
  igual('6A: aporte respondido', [con({ C167: 'X' }), con({ C165: 'X', H165: 80 }), con({ C165: 'X', C167: 'X' })].map((v) => [v.get(una.aporteSi), v.get(una.aporteNo), v.get(una.aporte)]), [[undefined, 'X', undefined], ['X', undefined, 80], [undefined, undefined, undefined]]);
  igual('6A: costo social y beneficiarios quedan pendientes: la ficha no los pide', [mapa.social[0], una.beneficiariosUltimo].map(falta), [true, true]);
  igual('6A: indicadores de las dos alternativas', ['E', 'F'].map((c) => w(`${c}${mapa.criterios[0]}`)), [1500, 900]);
  igual('6A: riesgos naturales sin inventar su nivel; el legal se avisa', [w(`F${mapa.peligros['Lluvias intensas']}`), w(`E${mapa.peligros['Lluvias intensas']}`), falta(`E${mapa.peligros['Lluvias intensas']}`), avisa(/probabilidad media, impacto moderado/), avisa(/no se copiaron: Reclamos por los puestos/)], ['Canaletas', undefined, true, true, true]);
  igual('6A: un riesgo climático sin fila propia va en «otros»', Object.entries(mapa.peligros).filter(([, r]) => w(`F${r}`) === 'Cable autosoportado').map(([n]) => n), ['Otros riesgos relacionados con el cambio climático']);
  igual('6A: costo de las medidas', w(una.costoRiesgos), 100);
  igual('6A: obras por impuestos y dos fuentes', [mapa.modalidad.map(w), mapa.fuente.map(w)], [[undefined, undefined, undefined, 'X', undefined], ['X', undefined, undefined, undefined, 'X']]);
  igual('6A: los argumentos dan la contribución en la unidad del servicio', [/con 96 puestos\/año\./.test(w(una.argumentos)), /Es sostenible\./.test(w(una.argumentos))], [true, true]);
  igual('6A: no marca VIABLE', [w(mapa.viable), falta(mapa.viable)], [undefined, true]);
  const sinPeligro = componer(leerProyecto('ftg-6a', libro({ ...F6, SOSTENIBILIDAD: {} })), mapa);
  igual('6A: medidas con costo y ningún peligro se avisan', sinPeligro.avisos.some((a) => /ninguno de sus riesgos/.test(a.texto)), true);
  const nueva = componer(leerProyecto('ftg-6a', await abrirLibro(path.join(plantillas, 'ftg-6a', 'base.xlsx'))), mapa);
  igual('6A: una ficha vacía no inventa datos', [[...nueva.valores.keys()], nueva.calculados.length, nueva.avisos.length], [[`E${mapa.documento[0]}`], 0, 0]);
  escritas.push(...e.valores.keys());
}

// ---- el libro
const base = path.join(plantillas, 'fmt-7a', 'base.xlsx');
const reg = Registro.cargar(path.join(RAIZ, 'conocimiento')).get('fmt-7a');
igual('la plantilla carga en el editor', [!!reg?.rutaBase, reg.campos.length > 1000], [true, true]);
const libres = new Set(reg.campos.map((c) => c.celda));
igual('todo lo que escribe es un campo del formato', escritas.filter((c) => !libres.has(c)), []);
lanza('no escribe en una celda que no existe', () => ponerValores(fs.readFileSync(base), mapa.hoja, new Map([['ZZ9999', 1]])), /no tiene las celdas/);

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'f7a-'));
try {
  const origen = path.join(dir, 'ficha.xlsx');
  const destino = path.join(dir, '7a.xlsx');
  const enFicha = (hoja, valores) => fs.writeFileSync(origen, ponerValores(fs.readFileSync(origen), hoja, new Map(Object.entries(valores))));
  const en7a = (valores) => fs.writeFileSync(destino, ponerValores(fs.readFileSync(destino), mapa.hoja, new Map(Object.entries(valores))));
  const lee = async (c) => (await abrirLibro(destino)).hoja(mapa.hoja).get(c);
  const llenar = (antes) => llenar7A({ origen, plantilla: 'fte-riego', destino, mapa, campos: reg.campos, antes });
  fs.copyFileSync(path.join(plantillas, 'fte-riego', 'base.xlsx'), origen);
  fs.copyFileSync(base, destino);
  enFicha('UNIDAD PRODUCTORA', { F14: 'Riego <A> & "B"' });
  enFicha('INVOLUCRADOS', { B16: 100 });
  const g1 = await llenar({});
  igual('escribe textos con signos', await lee(mapa.upNombre[0]), 'Riego <A> & "B"');
  igual('escribe números', await lee(una.beneficiariosUltimo), 100);
  igual('sin cambios en la ficha, actualizar no toca nada', (await llenar(g1.generado)).resumen.cambiados, 0);

  en7a({ [mapa.upNombre[0]]: 'Nombre corregido a mano', [una.uep]: 'UEP escrita a mano' });
  enFicha('UNIDAD PRODUCTORA', { F14: 'Riego C' });
  enFicha('INVOLUCRADOS', { B16: 250 });
  const g2 = await llenar(g1.generado);
  igual('actualiza lo que nadie tocó', await lee(una.beneficiariosUltimo), 250);
  igual('respeta lo corregido y lo completado a mano', [await lee(mapa.upNombre[0]), await lee(una.uep)], ['Nombre corregido a mano', 'UEP escrita a mano']);
  igual('informa lo que la ficha contradice', g2.resumen.respetados.map((x) => [x.celda, x.enElFormato, x.enLaFicha]), [[mapa.upNombre[0], 'Nombre corregido a mano', 'Riego C']]);
  igual('lo completado a mano ya no está pendiente', [g1, g2].map((g) => g.resumen.faltantes.some((f) => f.celda === una.uep)), [true, false]);
  igual('un respeto ya informado no se repite', (await llenar(g2.generado)).resumen.respetados, []);
  enFicha('INVOLUCRADOS', { B16: null });
  await llenar(g2.generado);
  igual('si la ficha borra un dato, el 7A también', await lee(una.beneficiariosUltimo), undefined);

  const o = new Origenes7A(path.join(dir, 'origen'));
  await o.guardar('abc', { generado: { A1: 1 } });
  igual('guarda y lee el origen', [await o.leer('abc'), await o.leer('otro')], [{ generado: { A1: 1 } }, null]);
  await o.quitar('abc');
  igual('y lo quita', await o.leer('abc'), null);
} finally {
  fs.rmSync(dir, { recursive: true, force: true });
}

console.log(`\n${ok} bien, ${mal} mal`);
process.exit(mal ? 1 : 0);
