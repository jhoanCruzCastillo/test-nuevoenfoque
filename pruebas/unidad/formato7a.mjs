// Formato 7A generado desde una ficha técnica (backend/formato7a.mjs, formato7a-fichas.mjs y xlsx-valores.mjs).
//   node pruebas/unidad/formato7a.mjs
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { componer, fecha, fichasCon7A, llenar7A, Origenes7A } from '../../backend/formato7a.mjs';
import { leerProyecto, numero } from '../../backend/formato7a-fichas.mjs';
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

// ---- datos sueltos
igual('número con separador de miles', [numero('1 250'), numero('1,250.50'), numero('S/ 30'), numero('dos')], [1250, 1250.5, 30, undefined]);
igual('fecha: mes y año, día completo, imposible', [fecha('05/2027'), fecha('01/05/2027'), fecha('31/02/2027'), fecha('mayo')], [46508, 46508, undefined, undefined]);
igual('fichas que llenan el 7A', fichasCon7A(), ['fte-riego', 'fte-adp']);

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

// ---- el libro
const base = path.join(plantillas, 'fmt-7a', 'base.xlsx');
const reg = Registro.cargar(path.join(RAIZ, 'conocimiento')).get('fmt-7a');
igual('la plantilla carga en el editor', [!!reg?.rutaBase, reg.campos.length > 1000], [true, true]);
const libres = new Set(reg.campos.map((c) => c.celda));
igual('todo lo que escribe es un campo del formato', [...r.valores.keys()].filter((c) => !libres.has(c)), []);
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
