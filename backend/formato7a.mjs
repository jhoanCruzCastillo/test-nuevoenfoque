// Formato N° 07-A generado desde la ficha técnica de un proyecto, sin IA.
//
// Quien elige su ficha recibe el 7A lleno. Tres reglas:
//   - Nada se inventa: lo que la ficha tiene vacío o no pide queda vacío en el 7A y se informa como pendiente.
//   - Lo que no se copia tal cual (un reparto, una suma) se informa como calculado, para que alguien lo revise.
//   - El resultado VIABLE / NO VIABLE nunca se marca: es una declaración jurada de la Unidad Formuladora.
//
// Las celdas del 7A salen de mapa.json (lo genera plantillas/fmt-7a/generar.py). Los datos, de formato7a-fichas.mjs.
import crypto from 'node:crypto';
import fsp from 'node:fs/promises';
import path from 'node:path';
import { fichasCon7A, leerProyecto, norma, numero } from './formato7a-fichas.mjs';
import { abrirLibro } from './xlsx-celdas.mjs';
import { ponerValores } from './xlsx-valores.mjs';

export { fichasCon7A };

const NATURALEZAS = ['Creación', 'Ampliación', 'Mejoramiento', 'Recuperación', 'Mejoramiento y ampliación'];
const GOBIERNOS = ['Gobierno Nacional', 'Gobierno Regional', 'Gobierno Local'];
const PERIODOS = ['Mes', 'Bimestre', 'Trimestre', 'Cuatrimestre', 'Semestre', 'Año'];
const NIVELES = ['Bajo', 'Medio', 'Alto', 'Muy alto'];
const FACTORES = { equipos: 'Equipo', vehiculos: 'Vehículo', mobiliarios: 'Mobiliario', terrenos: 'Terreno', intangible: 'Intangibles' };
const PELIGROS = [
  [/inundac/, 'Inundaciones'], [/huayco|flujo/, 'Flujos de lodo (huaycos)'], [/movimientos? en masa|desliza/, 'Deslizamientos'], [/lluvia/, 'Lluvias intensas'], [/helada/, 'Heladas'], [/friaje/, 'Friajes'],
  [/sismo/, 'Sismos'], [/tsunami/, 'Tsunamis'], [/sequia/, 'Sequías'], [/volcan/, 'Erupciones volcánicas'], [/vulcan/, 'Erupciones volcánicas'], [/granizo|granizada/, 'Granizadas'], [/avalancha|alud/, 'Avalanchas'], [/viento/, 'Vientos fuertes'],
];
const OTROS_PELIGROS = 'Otros peligros';
const CRITERIOS = ['VAN', 'TIR', 'VAE', 'VAC', 'CAE', 'costo por capacidad de producción', 'costo por beneficiario directo'];
// Quien opera es una organización privada (numeral 8.5) y no una unidad ejecutora presupuestal (8.4).
const PRIVADA = /\b(comision|comite|junta|asociacion|organizacion|cooperativa|empresa|jass|usuarios|regantes)\b/;

const elegir = (v, lista) => lista.find((x) => norma(x) === norma(v));
const redondo = (n, d = 2) => Math.round((n + Number.EPSILON) * 10 ** d) / 10 ** d;
const soles = (n) => `S/ ${redondo(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).replace(/,/g, ' ')}`;
const cifra = (n) => redondo(n, 4).toLocaleString('en-US', { maximumFractionDigits: 4 }).replace(/,/g, ' ');
const frase = (s) => (/[.;:]$/.test(String(s).trim()) ? String(s).trim() : `${String(s).trim()}.`);
const minuscula = (s) => (/^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]/.test(s) ? s[0].toLowerCase() + s.slice(1) : s);
const suma = (xs) => xs.reduce((a, b) => a + (b || 0), 0);

/** Fecha de la ficha como número de serie de Excel, o undefined si no se entiende. */
export function fecha(v) {
  if (typeof v === 'number') return v > 20000 && v < 80000 ? v : undefined;
  const m = /^(?:(\d{1,2})[/.-])?(\d{1,2})[/.-](\d{4})$/.exec(String(v ?? '').trim());
  if (!m) return undefined;
  const [dia, mes, anio] = [Number(m[1] ?? 1), Number(m[2]), Number(m[3])];
  const t = Date.UTC(anio, mes - 1, dia);
  const f = new Date(t);
  return f.getUTCMonth() === mes - 1 && f.getUTCDate() === dia ? t / 86400000 + 25569 : undefined;
}

/**
 * Valores del 7A para un proyecto.
 * @param {object} p proyecto leído de la ficha (formato7a-fichas.mjs)
 * @param {object} m mapa.json de la plantilla
 * @returns {{ valores: Map<string, string|number>, calculados: object[], faltantes: object[], avisos: object[] }}
 */
export function componer(p, m) {
  const valores = new Map();
  const calculados = [];
  const faltantes = [];
  const avisos = [];
  const una = m.una;
  const poner = (celda, v) => {
    if (celda && v !== undefined && v !== null && v !== '') valores.set(celda, v);
  };
  const calculo = (numeral, celda, texto) => calculados.push({ numeral, celda, texto });
  const aviso = (numeral, celda, texto) => avisos.push({ numeral, celda, texto });
  /** Pendiente: `donde` es la celda de la ficha que está vacía; sin ella, la ficha no pide ese dato. */
  const falta = (numeral, celda, nombre, donde) => faltantes.push({ numeral, celda, nombre, ...(donde ? { enFicha: donde } : {}) });
  /** Copia un dato de la ficha. `como` lo convierte; si no lo entiende, se avisa y no se escribe. */
  const copiar = (numeral, celda, nombre, dato, como) => {
    if (dato?.v === undefined) return falta(numeral, celda, nombre, dato?.donde);
    const v = como ? como(dato.v) : dato.v;
    if (v === undefined) return aviso(numeral, celda, `${nombre}: la ficha dice «${dato.v}» (${dato.donde}) y el formato no lo admite. Complétalo a mano.`);
    poner(celda, v);
  };
  const lista = (opciones) => (v) => elegir(v, opciones);
  const texto = (v) => String(v);

  // ------------------------------------------------------------ 0, A y B
  const nat = p.naturaleza.v && (elegir(p.naturaleza.v, NATURALEZAS) ?? p.naturaleza.v);
  if (nat && p.objeto.v) {
    const objeto = String(p.objeto.v);
    const partes = [`${nat} ${/^(servicio|sistema)/i.test(objeto) ? 'del' : 'de'} ${objeto}`];
    if (p.cadena) partes.push(`de la cadena productiva de ${p.cadena}`);
    if (p.enNombre && !norma(p.localizacionTexto.v).includes(norma(p.enNombre))) partes.push(`en ${p.enNombre}`);
    if (p.localizacionTexto.v) partes.push(minuscula(String(p.localizacionTexto.v)).replace(/,(?=\S)/g, ', '));
    poner(una.nombre, partes.join(' ').replace(/\s+/g, ' ').toUpperCase());
    calculo('0', una.nombre, 'El nombre del proyecto se armó con la naturaleza, el servicio, la unidad productora y la localización de la ficha.');
    if (!p.localizacionTexto.v) falta('0', una.nombre, 'Localización en el nombre del proyecto', p.localizacionTexto.donde);
  } else falta('0', una.nombre, 'Nombre del proyecto de inversión', (nat ? p.objeto : p.naturaleza).donde);
  falta('0', una.programaNo, '¿El proyecto pertenece a un programa de inversión?');

  copiar('A', una.funcion, 'Función', p.funcion, texto);
  copiar('A', una.division, 'División funcional', p.division, texto);
  copiar('A', una.grupo, 'Grupo funcional', p.grupo, texto);
  copiar('A', una.sector, 'Sector responsable', p.sector, texto);
  copiar('A', una.tipologia, 'Tipología de proyecto', p.tipologia, texto);
  p.servicios.slice(0, m.servicios.length).forEach((s, i) => {
    const c = m.servicios[i];
    copiar('A', c.servicio, 'Servicio público con brecha', s.servicio, texto);
    copiar('A', c.indicador, 'Indicador de brecha', s.indicador, texto);
    copiar('A', c.um, 'Unidad de medida del indicador de brecha', s.um, texto);
    copiar('A', c.espacio, 'Espacio geográfico del indicador de brecha', s.espacio, texto);
    copiar('A', c.anio, 'Año del indicador de brecha', s.anio, numero);
    copiar('A', c.valor, 'Valor del indicador de brecha', s.valor, numero);
    copiar('A', c.contribucion, 'Contribución al cierre de la brecha', s.contribucion, numero);
  });
  const [gob, ent, uf, resp] = p.uf;
  copiar('B', m.uf[0], 'Nivel de gobierno de la Unidad Formuladora', gob, lista(GOBIERNOS));
  copiar('B', m.uf[1], 'Entidad de la Unidad Formuladora', ent, texto);
  copiar('B', m.uf[2], 'Nombre de la Unidad Formuladora', uf, texto);
  copiar('B', m.uf[3], 'Responsable de la Unidad Formuladora', resp, texto);
  falta('B', m.opmi[0], 'Datos de la Oficina de Programación Multianual de Inversiones (OPMI)');
  falta('B', m.uei[0], 'Datos de la Unidad Ejecutora de Inversiones (UEI)');
  falta('B', m.uep, 'Nombre de la Unidad Ejecutora Presupuestal (UEP)');

  // ------------------------------------------------------------ 1. Identificación
  if (p.up.codigo.v !== undefined) poner(m.upCodigo[0], String(p.up.codigo.v)); // solo es obligatorio si el Sector lo definió
  copiar('1.2', m.upNombre[0], 'Nombre de la unidad productora', p.up.nombre, texto);
  copiar('1.3', una.naturaleza, 'Naturaleza de intervención', p.naturaleza, lista(NATURALEZAS));
  copiar('1.4', una.objeto, 'Servicio a intervenir', p.objeto, texto);
  const enColumnas = (numeral, lugares, destino, nombre) => {
    if (!lugares.length) return falta(numeral, destino[0][0], nombre);
    lugares.slice(0, destino.length).forEach((l, i) => {
      l.lugar.forEach((v, j) => poner(destino[i][j], v));
      if (destino[i][4]) l.utm ? poner(destino[i][4], l.utm) : falta(numeral, destino[i][4], `Coordenada UTM de la localización ${i + 1}`, 'UNIDAD PRODUCTORA, 3.03');
    });
    if (lugares.length > destino.length) aviso(numeral, destino[0][0], `La ficha tiene ${lugares.length} lugares y en el formato caben ${destino.length}: adjunta el resto en un archivo.`);
  };
  enColumnas('1.5', p.localizacion, m.localizacion, 'Localización de la unidad productora');
  enColumnas('1.6', p.ambito, m.ambito, 'Ámbito de influencia');

  // ------------------------------------------------------------ 2. Justificación
  copiar('2.1', una.objetivo, 'Objetivo central', p.objetivo.texto, texto);
  copiar('2.1', una.indicador, 'Indicador del objetivo central', p.objetivo.indicador, texto);
  copiar('2.1', una.indicadorUm, 'Unidad de medida del indicador del objetivo', p.objetivo.um, texto);
  copiar('2.1', una.meta, 'Meta del indicador del objetivo', p.objetivo.meta, numero);
  copiar('2.1', una.fuenteMeta, 'Fuente de información del indicador del objetivo', p.objetivo.fuente, texto);
  const pob = numero(p.beneficiarios.total.v);
  const anios = numero(p.costos.funcionamiento.v) ?? p.horizonte.funcionamiento;
  if (pob === undefined) falta('2.2', una.beneficiariosUltimo, 'Número de beneficiarios directos', p.beneficiarios.total.donde);
  else {
    poner(una.beneficiarios, [`Población afectada${p.beneficiarios.tipo ? ` (${norma(p.beneficiarios.tipo)})` : ''}`, p.beneficiarios.fuente && `Fuente: ${p.beneficiarios.fuente}`].filter(Boolean).join('. '));
    copiar('2.2', una.beneficiariosUm, 'Unidad de medida de los beneficiarios', p.beneficiarios.um, texto);
    poner(una.beneficiariosUltimo, pob);
    if (anios > 0) poner(una.beneficiariosSuma, pob * anios);
    calculo('2.2', una.beneficiariosUltimo, `La ficha no proyecta a los beneficiarios: se usó la población afectada (${cifra(pob)})${anios > 0 ? `, igual en los ${anios} años de funcionamiento` : ''}. Revísalo si la población crece.`);
  }

  // ------------------------------------------------------------ 3. Alternativas
  // La recomendada es la 1: a ella se refieren las conclusiones y los indicadores de la ficha.
  const alternativas = p.alternativas.map((a, i) => ({ ...a, i })).filter((a) => a.i === 0 || a.mercado > 0 || (a.acciones.length && a.v && !/^alternativa \d$/.test(norma(a.v))));
  alternativas.forEach((a, k) => {
    if (k >= m.alternativas.length) return;
    if (!a.v && !a.acciones.length) return falta('3', m.alternativas[k], `Descripción de la alternativa ${k + 1}`, a.donde);
    poner(m.alternativas[k], [a.v && frase(a.v), a.acciones.length && `Acciones: ${a.acciones.map((x) => String(x).trim().replace(/\.$/, '')).join('; ')}.`].filter(Boolean).join(' '));
  });
  if (alternativas.length > m.alternativas.length) aviso('3', m.alternativas[0], `La ficha tiene ${alternativas.length} alternativas y en el formato caben ${m.alternativas.length}: la última queda solo en la ficha.`);

  // ------------------------------------------------------------ 4. Oferta y demanda
  p.capacidad.slice(0, m.capacidad.length).forEach((x, i) => {
    const r = m.capacidad[i];
    poner(`C${r}`, x.servicio);
    poner(`D${r}`, x.um);
    copiar('4', `E${r}`, 'Capacidad de producción actual', x.actual, numero);
    copiar('4', `F${r}`, 'Capacidad de producción optimizada', x.optimizada, numero);
    if (x.conProyecto !== undefined) {
      poner(`G${r}`, redondo(x.conProyecto, 6));
      calculo('4', `G${r}`, 'La capacidad con proyecto es la capacidad optimizada más la contribución al cierre de la brecha.');
    } else falta('4', `G${r}`, 'Capacidad de producción con proyecto');
  });
  copiar('4', una.horizonte, 'Horizonte de evaluación (años)', p.horizonte.total, numero);
  p.brecha.slice(0, m.brecha.length).forEach((x, i) => {
    const r = m.brecha[i];
    if (!x.anios.some((n) => n !== undefined)) return falta('4', `${m.anios[0]}${r}`, 'Balance oferta demanda de cada año', x.donde);
    poner(`C${r}`, x.servicio);
    poner(`D${r}`, x.um);
    x.anios.forEach((n, j) => n !== undefined && poner(`${m.anios[j]}${r}`, redondo(n, 6)));
    if (x.anios[0] > 0) aviso('4', `${m.anios[0]}${r}`, `La brecha del año 1 sale positiva (${cifra(x.anios[0])}): según la ficha, la oferta ya cubre la demanda. Revisa la demanda y la oferta de la ficha.`);
  });

  // ------------------------------------------------------------ 5. Costos y cronogramas
  const K = p.costos;
  const factorDe = (v) => elegir(v, m.factores) ?? FACTORES[norma(v)];
  const sinComponente = [];
  const otras = new Map(); // factor → lo que no cabe en el cuadro
  K.acciones.forEach((a, i) => {
    const factor = factorDe(a.factor);
    const nombre = [a.accion, a.activo].filter(Boolean).join(' ') || `acción de la fila ${a.fila}`;
    if (!factor) aviso('5.1', `E${m.acciones[Math.min(i, m.acciones.length - 1)]}`, `«${nombre}» no tiene un factor productivo que el formato admita${a.factor ? ` (la ficha dice «${a.factor}»)` : ''}.`);
    const f = a.fechas.map(fecha);
    if (i >= m.acciones.length) {
      const o = otras.get(factor) ?? { costo: 0, fechas: [[], [], [], []], n: 0 };
      o.costo += a.costo;
      o.n += 1;
      f.forEach((x, j) => x && o.fechas[j].push(x));
      return otras.set(factor, o);
    }
    const r = m.acciones[i];
    poner(`B${r}`, a.componente);
    if (!a.componente) sinComponente.push({ nombre, celda: `B${r}` });
    poner(`C${r}`, a.accion);
    poner(`D${r}`, a.activo);
    if (!a.activo) falta('5.1', `D${r}`, `Activo de «${nombre}»`, `COSTO TOTAL, E${a.fila}`);
    poner(`E${r}`, factor);
    poner(`F${r}`, a.fisica.um);
    if (a.fisica.cantidad > 0) poner(`G${r}`, a.fisica.cantidad);
    if (a.dimension.um || a.dimension.cantidad > 0) {
      poner(`H${r}`, a.dimension.um);
      if (a.dimension.cantidad > 0) poner(`I${r}`, a.dimension.cantidad);
    }
    if (a.costo > 0) poner(`J${r}`, redondo(a.costo));
    ['K', 'L', 'M', 'N'].forEach((x, j) => poner(`${x}${r}`, f[j]));
  });
  if (!K.acciones.length) falta('5.1', `C${m.acciones[0]}`, 'Acciones de la alternativa recomendada, con sus costos', 'COSTO TOTAL, 11.01');
  else calculo('5.1', `J${m.acciones[0]}`, 'El costo de cada acción incluye su parte de los gastos generales, la utilidad y el IGV, como pide el formato.');
  if (sinComponente.length) falta('5.1', sinComponente[0].celda, `Componente de ${sinComponente.length === 1 ? 'una acción' : `${sinComponente.length} acciones`}: ${sinComponente.map((x) => x.nombre).join('; ')}`);
  for (const [factor, o] of otras) {
    const r = m.otras[factor];
    if (!r) continue;
    poner(`J${r}`, redondo(o.costo));
    o.fechas.forEach((xs, j) => xs.length && poner(`${'KLMN'[j]}${r}`, (j % 2 ? Math.max : Math.min)(...xs)));
    aviso('5.1', `J${r}`, `En el cuadro caben ${m.acciones.length} acciones: ${o.n} de ${factor.toLowerCase()} se sumaron en «Otras acciones».`);
  }
  if (K.acciones.length && !K.acciones[0].fechas.some((x) => fecha(x))) falta('5.1', `K${m.acciones[0]}`, 'Fechas del expediente técnico y de la ejecución', 'GESTIÓN, 9.01');

  const nombresOtros = ['Gestión del proyecto', 'Expediente técnico', 'Supervisión', 'Liquidación'];
  K.otros.forEach((d, i) => copiar('5.2', m.otrosCostos[i], nombresOtros[i], d, numero));

  copiar('5.3', una.inicioEjecucion, 'Fecha prevista de inicio de ejecución', K.inicioEjecucion, fecha);
  copiar('5.3', una.tipoPeriodo, 'Tipo de periodo', K.tipoPeriodo, lista(PERIODOS));
  copiar('5.3', una.periodos, 'Número de periodos', K.periodos, numero);
  const porFactor = new Map();
  for (const a of K.acciones) {
    const f = factorDe(a.cronograma.factor);
    if (!f) continue;
    const s = porFactor.get(f) ?? [];
    a.cronograma.montos.forEach((n, j) => (s[j] = (s[j] ?? 0) + n));
    porFactor.set(f, s);
  }
  const enPeriodos = (fila, montos) => montos.forEach((n, j) => n > 0 && poner(`${m.periodosCol[j]}${fila}`, redondo(n)));
  for (const [f, s] of porFactor) enPeriodos(m.cronograma[f], s);
  K.otrosCronograma.forEach((s, i) => enPeriodos(m.cronogramaOtros[i], s));
  const conCronograma = K.totalCronograma > 0;
  if (!conCronograma) falta('5.3', `${m.periodosCol[0]}${m.cronograma[m.factores[0]]}`, 'Cronograma de inversión por periodos', 'COSTO TOTAL, 11.03');
  else if (K.total > 0 && Math.abs(K.total - K.totalCronograma) > 1)
    aviso('5.3', una.inicioEjecucion, `El costo total de la ficha (${soles(K.total)}) no coincide con el total de su cronograma (${soles(K.totalCronograma)}): hay ${soles(Math.abs(K.total - K.totalCronograma))} de diferencia. El aplicativo del MEF no deja registrarlo así; corrígelo en la ficha.`);

  if (K.aporte > 0) {
    poner(una.aporteSi, 'X');
    poner(una.aporte, redondo(K.aporte));
  } else if (K.marcaAporte) {
    poner(una.aporteSi, 'X');
    falta('5.4', una.aporte, 'Monto del aporte de los beneficiarios', 'COSTO TOTAL, celda F584');
  } else if (K.publicos > 0 && conCronograma && Math.abs(K.publicos - K.totalCronograma) <= 1) poner(una.aporteNo, 'X');
  else falta('5.4', una.aporteSi, '¿El proyecto tiene aporte de los beneficiarios?', 'COSTO TOTAL, celda F584');

  // 5.5: la meta de cada acción se reparte según lo que se gasta en ella en cada periodo.
  let hayMetas = false;
  if (conCronograma)
    for (const f of m.factores) {
      const medida = (a) => (f === 'Infraestructura' && a.dimension.um && a.dimension.cantidad > 0 ? a.dimension : a.fisica);
      const deFactor = K.acciones.filter((a) => factorDe(a.cronograma.factor) === f && medida(a).um && medida(a).cantidad > 0 && suma(a.cronograma.montos) > 0);
      if (!deFactor.length) continue;
      const mayor = deFactor.reduce((x, y) => (suma(y.cronograma.montos) > suma(x.cronograma.montos) ? y : x));
      const um = medida(mayor).um;
      const mismas = deFactor.filter((a) => norma(medida(a).um) === norma(um));
      const metas = mayor.cronograma.montos.map((_, j) => suma(mismas.map((a) => (medida(a).cantidad * a.cronograma.montos[j]) / suma(a.cronograma.montos))));
      const ultimo = metas.findLastIndex((n) => n > 0);
      const red = metas.map((n) => redondo(n));
      red[ultimo] = redondo(red[ultimo] + suma(mismas.map((a) => medida(a).cantidad)) - suma(red)); // el redondeo va al último periodo
      poner(`D${m.metas[f]}`, um);
      red.forEach((n, j) => n > 0 && poner(`${m.periodosCol[j]}${m.metas[f]}`, n));
      hayMetas = true;
    }
  if (hayMetas) calculo('5.5', `D${m.metas[m.factores[0]]}`, 'Las metas físicas de cada periodo se repartieron según el avance del gasto, en la unidad de la acción más costosa de cada factor. La ficha no trae este cuadro: revísalo.');
  else if (K.acciones.length) falta('5.5', `D${m.metas[m.factores[0]]}`, 'Cronograma de metas físicas');

  alternativas.slice(0, m.social.length).forEach((a, k) => {
    if (k && a.mercado > 0) poner(m.mercado[k], redondo(a.mercado));
    if (a.social > 0) poner(m.social[k], redondo(a.social));
    else falta('5.6', m.social[k], `Costo a precios sociales${a.criterios.length ? '' : ' e indicadores de rentabilidad'} de la alternativa ${k + 1}`, k ? undefined : 'EVALUACION SOCIAL, 12.02');
  });

  // ------------------------------------------------------------ 6 y 7
  copiar('6', una.inicioOperacion, 'Fecha prevista de inicio de operaciones', K.inicioOperacion, fecha);
  copiar('6', una.funcionamiento, 'Horizonte de funcionamiento (años)', K.funcionamiento, numero);
  const nombresOym = ['Costo de operación sin proyecto', 'Costo de mantenimiento sin proyecto', 'Costo de operación con proyecto', 'Costo de mantenimiento con proyecto'];
  K.oym.forEach((x, i) => {
    if (!x.montos.some((n) => n !== undefined)) return falta('6', `${m.anios[0]}${m.oym[i]}`, nombresOym[i], x.donde);
    x.montos.forEach((n, j) => n !== undefined && poner(`${m.anios[j]}${m.oym[i]}`, redondo(n)));
  });
  if (anios > m.anios.length) aviso('6', una.funcionamiento, `El proyecto funciona ${anios} años y en el cuadro caben ${m.anios.length}.`);
  alternativas.slice(0, 3).forEach((a, k) =>
    a.criterios.forEach((n, i) => {
      if (n !== undefined) poner(`${'EFG'[k]}${m.criterios[i]}`, i === 1 ? redondo(n, 6) : redondo(n));
    }),
  );
  const [van, tir] = p.alternativas[0].criterios;
  if (!p.alternativas[0].criterios.some((n) => n !== undefined)) falta('7', `E${m.criterios[0]}`, `Indicadores de rentabilidad social (${CRITERIOS.slice(0, 2).join(' y ')})`, 'EVALUACION SOCIAL, 12.04');
  if (van < 0) aviso('7', `E${m.criterios[0]}`, `El VAN social de la alternativa recomendada es negativo (${soles(van)}).`);

  // ------------------------------------------------------------ 8. Sostenibilidad y riesgos
  const partes = p.sostenibilidad.filter((x) => x.v !== undefined);
  if (partes.length) poner(una.sostenibilidad, partes.map((x) => `${x.titulo}: ${frase(x.v)}`).join('\n'));
  if (partes.length < p.sostenibilidad.length)
    for (const x of p.sostenibilidad) if (x.v === undefined) falta('8.1', una.sostenibilidad, `Análisis de sostenibilidad: ${x.titulo.toLowerCase()}`, x.donde);
  const porPeligro = new Map();
  for (const q of p.peligros) {
    const nombre = PELIGROS.find(([re]) => re.test(norma(q.nombre)))?.[1] ?? OTROS_PELIGROS;
    porPeligro.set(nombre, [...(porPeligro.get(nombre) ?? []), q]);
  }
  for (const [nombre, qs] of porPeligro) {
    const r = m.peligros[nombre];
    const niveles = qs.map((q) => NIVELES.indexOf(elegir(String(q.nivel ?? '').replace(/a$/i, 'o'), NIVELES)));
    const nivel = Math.max(...niveles);
    if (nivel >= 0) poner(`E${r}`, NIVELES[nivel]);
    else falta('8.2', `E${r}`, `Nivel del peligro «${qs.map((q) => q.nombre).join(', ')}»`, 'AREA DE ESTUDIO, caracterización de peligros');
    const medidas = qs.map((q) => (q.medidas.length ? `${nombre === OTROS_PELIGROS ? `${q.nombre}: ` : ''}${[...new Set(q.medidas)].join('; ')}` : '')).filter(Boolean);
    if (medidas.length) poner(`F${r}`, medidas.join('. '));
    else if (nivel >= 1) falta('8.2', `F${r}`, `Medida de reducción de riesgo para «${qs.map((q) => q.nombre).join(', ')}» (nivel ${NIVELES[nivel].toLowerCase()})`);
  }
  if (p.medidasSinPeligro?.length) aviso('8.2', `F${m.peligros[OTROS_PELIGROS]}`, `Hay medidas de reducción de riesgo que la ficha no relaciona con un peligro marcado con «SI»: ${p.medidasSinPeligro.join('; ')}.`);
  const riesgos = K.acciones.filter((a) => a.riesgo && a.costo > 0);
  if (riesgos.length) {
    poner(una.costoRiesgos, redondo(suma(riesgos.map((a) => a.costo))));
    calculo('8.3', una.costoRiesgos, 'El costo de las medidas suma las acciones de reducción de riesgos del costo total, con sus gastos generales, utilidad e IGV.');
    const directo = suma(riesgos.map((a) => a.costoDirecto));
    if (p.costoRiesgosHoja && Math.abs(p.costoRiesgosHoja - directo) > 1)
      aviso('8.3', una.costoRiesgos, `La hoja MRR MACC suma ${soles(p.costoRiesgosHoja)} en medidas de riesgo y el costo total considera ${soles(directo)} de costo directo.`);
  } else if (p.costoRiesgosHoja) poner(una.costoRiesgos, redondo(p.costoRiesgosHoja));
  else if (porPeligro.size) falta('8.3', una.costoRiesgos, 'Costo de las medidas de reducción de riesgos', 'COSTO TOTAL, medidas de reducción del riesgo');
  if (p.operador.v === undefined) falta('8.4', una.uep, 'Quién financiará la operación y el mantenimiento', p.operador.donde);
  else {
    const privada = PRIVADA.test(norma(p.operador.v));
    poner(privada ? una.privada : una.uep, String(p.operador.v));
    calculo(privada ? '8.5' : '8.4', privada ? una.privada : una.uep, `La ficha dice que «${p.operador.v}» se hará cargo de la operación y el mantenimiento: confirma que también los financia.`);
  }

  // ------------------------------------------------------------ 9 a 12
  p.modalidad.forEach((si, i) => si && poner(m.modalidad[i], 'X'));
  if (!p.modalidad.some(Boolean)) falta('9', m.modalidad[0], 'Modalidad de ejecución', 'GESTIÓN, 9.02');
  p.fuente.forEach((si, i) => si && poner(m.fuente[i], 'X'));
  if (!p.fuente.some(Boolean)) falta('10', m.fuente[0], 'Fuente de financiamiento', 'GESTIÓN, 9.05');
  poner(`E${m.documento[['Ficha técnica simplificada', 'Ficha técnica estándar', 'Ficha técnica (de baja y mediana complejidad)', 'Perfil'].indexOf(p.documento)]}`, 'X');
  falta('12.1', m.viable, 'Resultado VIABLE o NO VIABLE: lo marca la persona responsable de la Unidad Formuladora');

  const s0 = p.servicios[0];
  const aporta = numero(s0?.contribucion.v);
  const argumentos = [
    s0?.indicador.v && aporta > 0 && `El proyecto contribuye al cierre de la brecha «${s0.indicador.v}» con ${cifra(aporta)}${s0.um.v ? ` (${norma(s0.um.v)})` : ''}.`,
    van !== undefined && `A precios sociales, el VAN de la alternativa recomendada es de ${soles(van)}${tir !== undefined ? ` y la TIR, de ${cifra(redondo(tir * 100))} %` : ''}.`,
    p.operador.v && `La operación y el mantenimiento estarán a cargo de ${String(p.operador.v).replace(/^(El|La|Los|Las)\b/, (a) => a.toLowerCase()).replace(/\.$/, '')}.`,
    ...p.atributos.map(frase).map((t) => t[0].toUpperCase() + t.slice(1)),
  ].filter(Boolean);
  let arg = '';
  let fuera = 0;
  for (const t of argumentos) {
    if (arg.length + t.length + 1 <= 1000) arg = arg ? `${arg} ${t}` : t;
    else fuera += 1;
  }
  if (arg) {
    poner(una.argumentos, arg);
    calculo('12.2', una.argumentos, 'Los argumentos se redactaron con la brecha, la rentabilidad, el operador y las conclusiones de la ficha.');
    if (fuera) aviso('12.2', una.argumentos, `No entraron ${fuera} conclusiones de la ficha: el aplicativo del MEF admite 1 000 caracteres.`);
  } else falta('12.2', una.argumentos, 'Argumentos que sustentan el resultado');

  // Los textos se copian enteros aunque pasen el máximo del aplicativo: recortarlos es decisión de la persona.
  const maximos = [[una.objetivo, 200, 'El objetivo central', '2.1'], [una.indicador, 100, 'El nombre del indicador del objetivo', '2.1'], [una.beneficiarios, 500, 'La denominación de los beneficiarios', '2.2'],
    ...m.alternativas.map((c, i) => [c, 3000, `La alternativa ${i + 1}`, '3']), [una.sostenibilidad, 3000, 'El análisis de sostenibilidad', '8.1'], ...Object.entries(m.peligros).map(([n, r]) => [`F${r}`, 200, `La medida para «${n}»`, '8.2'])];
  for (const [celda, max, nombre, numeral] of maximos) {
    const largo = String(valores.get(celda) ?? '').length;
    if (largo > max) aviso(numeral, celda, `${nombre} tiene ${cifra(largo)} caracteres y el aplicativo del MEF admite ${cifra(max)}: resúmelo.`);
  }
  return { valores, calculados, faltantes, avisos };
}

// ---------------------------------------------------------------- archivo
const igual = (a, b) => {
  const [x, y] = [a ?? '', b ?? ''];
  if (typeof x === 'number' && typeof y === 'number') return Math.abs(x - y) <= 1e-6 * Math.max(1, Math.abs(x));
  return String(x).replace(/\s+/g, ' ').trim() === String(y).replace(/\s+/g, ' ').trim();
};

/** En Windows el antivirus puede tener abierto un instante el archivo recién copiado: se reintenta. */
async function reemplazar(tmp, destino) {
  for (let i = 0; ; i++) {
    try {
      return await fsp.rename(tmp, destino);
    } catch (e) {
      if (i >= 8 || !['EPERM', 'EBUSY', 'EACCES'].includes(e.code)) {
        await fsp.rm(tmp, { force: true });
        throw e;
      }
      await new Promise((r) => setTimeout(r, 150 * (i + 1)));
    }
  }
}

/**
 * Llena el 7A de `destino` con los datos de la ficha de `origen`.
 *
 * Con `antes` (los valores que escribió la vez anterior) actualiza: cambia las celdas que siguen como las dejó
 * la generación y respeta las que alguien corrigió o completó a mano; de esas informa las que la ficha contradice.
 * @param {{ origen: string, plantilla: string, destino: string, mapa: object, campos?: object[], antes?: Record<string, string|number> }} o
 * @returns {Promise<{ generado: Record<string, string|number>, resumen: object }>}
 */
export async function llenar7A({ origen, plantilla, destino, mapa, campos = [], antes }) {
  const { valores, calculados, faltantes, avisos } = componer(leerProyecto(plantilla, await abrirLibro(origen)), mapa);
  const buf = await fsp.readFile(destino);
  const hoy = (await abrirLibro(destino)).hoja(mapa.hoja);
  const escribir = new Map();
  const respetados = [];
  const actualizadas = new Set();
  const nombreDe = new Map(campos.map((c) => [c.celda, { numeral: c.seccion, nombre: [c.etiqueta, c.columna].filter(Boolean).join(' · ') }]));
  for (const celda of new Set([...valores.keys(), ...Object.keys(antes ?? {})])) {
    const nuevo = valores.get(celda);
    const actual = hoy.get(celda);
    if (igual(actual, nuevo)) continue;
    const deLaPersona = !igual(actual, antes?.[celda]); // la celda no está como la dejó la generación (vacía, si no la llenó)
    if (deLaPersona) {
      // Si la ficha sigue diciendo lo mismo que la vez pasada, la corrección ya se conoce: no hace falta repetirla.
      if (nuevo !== undefined && !igual(nuevo, antes?.[celda])) respetados.push({ celda, ...nombreDe.get(celda), enElFormato: actual ?? '', enLaFicha: nuevo });
      continue;
    }
    escribir.set(celda, nuevo ?? null);
    actualizadas.add(celda);
  }
  if (escribir.size) {
    const tmp = `${destino}.${crypto.randomBytes(6).toString('hex')}.7a`;
    await fsp.writeFile(tmp, ponerValores(buf, mapa.hoja, escribir));
    await reemplazar(tmp, destino);
  }
  // Un pendiente que la persona ya completó en el 7A deja de serlo.
  const lleno = (c) => (escribir.has(c) ? escribir.get(c) !== null : hoy.get(c) !== undefined && hoy.get(c) !== '');
  const pendientes = faltantes.filter((f) => !antes || !lleno(f.celda) || valores.has(f.celda));
  return {
    generado: Object.fromEntries(valores),
    resumen: { llenados: valores.size, cambiados: actualizadas.size, calculados, faltantes: pendientes, avisos, respetados },
  };
}

/** Guarda qué generó la plataforma en cada 7A, aparte del Excel, para poder actualizarlo sin pisar lo escrito a mano. */
export class Origenes7A {
  constructor(dir) {
    this.dir = dir;
  }
  ruta(id) {
    return path.join(this.dir, `${id}.json`);
  }
  async leer(id) {
    try {
      return JSON.parse(await fsp.readFile(this.ruta(id), 'utf8'));
    } catch (e) {
      if (e.code === 'ENOENT') return null;
      throw e;
    }
  }
  async guardar(id, datos) {
    await fsp.mkdir(this.dir, { recursive: true });
    const tmp = `${this.ruta(id)}.${crypto.randomBytes(6).toString('hex')}.tmp`;
    await fsp.writeFile(tmp, JSON.stringify(datos));
    await fsp.rename(tmp, this.ruta(id));
  }
  quitar(id) {
    return fsp.rm(this.ruta(id), { force: true });
  }
}
