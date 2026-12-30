// Lectores de las fichas técnicas para generar el Formato 7A (ver formato7a.mjs).
//
// Cada ficha guarda lo mismo en celdas distintas. Un lector convierte su libro en un «proyecto» con la forma de
// abajo; formato7a.mjs lo escribe en el formato sin saber de qué ficha salió. Para admitir otra ficha basta con
// añadir su lector a FICHAS.
//
// Un «dato» es { v, donde }: el valor (undefined si la celda está vacía) y dónde está en la ficha, para decirle a
// la persona qué celda le falta llenar. Un dato que la ficha no pide va como null.

export const norma = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase();

const R = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
const cols = (a, b) => R(a.charCodeAt(0), b.charCodeAt(0)).map((n) => String.fromCharCode(n));

/** Lee celdas de un libro abierto con abrirLibro. */
function lectorDe(libro) {
  const vacio = new Map();
  const val = (hoja, celda) => {
    const v = (libro.hoja(hoja) ?? vacio).get(celda);
    if (v === undefined || v === null) return undefined;
    if (typeof v === 'number') return v;
    const s = String(v).replace(/\r\n?/g, '\n').trim();
    return !s || /^#(N\/A|REF!|VALUE!|DIV\/0!|NAME\?|NUM!|NULL!)$/i.test(s) ? undefined : s;
  };
  return {
    val,
    num: (hoja, celda) => numero(val(hoja, celda)),
    si: (hoja, celda) => /^(verdadero|true|1|x|si)$/.test(norma(val(hoja, celda))),
    dato: (hoja, celda, v = val(hoja, celda)) => ({ v, donde: `${hoja}, celda ${celda}` }),
  };
}

/** Número de una celda, o undefined. Un número escrito como texto («1 250», «1,250.50») también vale. */
export function numero(v) {
  if (typeof v === 'number') return v;
  if (typeof v !== 'string') return undefined;
  const s = v.replace(/[\s\u00a0\u202f]/g, '').replace(/^S\/\.?/i, '');
  if (/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) return Number(s.replace(/,/g, ''));
  return /^-?\d+(\.\d+)?$/.test(s) ? Number(s) : undefined;
}

// ---------------------------------------------------------------- lo que comparten las fichas del MIDAGRI
const CT = 'COSTO TOTAL';
const ES = 'EVALUACION SOCIAL';
const DG = 'DATOS GENERALES';
const RIESGOS = 'Medidas de reducción del riesgo de desastres y mitigación ambiental';

/** Dónde llena la persona en la ficha lo que falta en el 7A y no es una sola celda. */
const DONDE_MIDAGRI = {
  activo: (a) => `COSTO TOTAL, E${a.fila}`,
  acciones: 'COSTO TOTAL, 11.01',
  fechas: 'GESTIÓN, 9.01',
  cronograma: 'COSTO TOTAL, 11.03',
  aporte: 'COSTO TOTAL, celda F584',
  social: 'EVALUACION SOCIAL, 12.02',
  criterios: 'EVALUACION SOCIAL, 12.04',
  nivelPeligro: 'AREA DE ESTUDIO, caracterización de peligros',
  riesgos: 'COSTO TOTAL, medidas de reducción del riesgo',
  modalidad: 'GESTIÓN, 9.02',
  fuente: 'GESTIÓN, 9.05',
  utm: 'UNIDAD PRODUCTORA, 3.03',
};

function institucional(L) {
  const d = (c) => L.dato(DG, c);
  return { donde: DONDE_MIDAGRI, uf: ['R17', 'R19', 'R21', 'R23'].map(d), funcion: d('G29'), division: d('G31'), grupo: d('G33'), sector: d('G35'), tipologia: d('G37'), naturaleza: d('B44') };
}

/** La hoja COSTO TOTAL es la misma en las dos fichas (alternativa 1 en las filas 16 a 103, 407 a 430 y 513 a 586). */
function costos(L, componenteDe) {
  const G = 'GESTIÓN';
  const v = (c) => L.val(CT, c);
  const n = (c) => L.num(CT, c);
  // Los gastos generales, la utilidad y el IGV se reparten según el costo directo, como hace la propia ficha.
  const conIndirectos = (directo, indirecto) => (n(directo) > 0 ? 1 + (n(indirecto) ?? 0) / n(directo) : 1);
  const infra = conIndirectos('N37', 'M45');
  const intangible = conIndirectos('N82', 'M90');
  const et = [L.val(G, 'F26'), L.val(G, 'G26')];
  const bloques = [
    { filas: R(21, 29), crono: 524, indice: infra, fechas: 40, riesgo: false },
    { filas: R(31, 36), crono: 534, indice: infra, fechas: 40, riesgo: true },
    { filas: R(54, 74), crono: 541, indice: intangible, fechas: 41, riesgo: false },
    { filas: R(76, 81), crono: 563, indice: intangible, fechas: 41, riesgo: true },
  ];
  const acciones = [];
  const t = (celda) => v(celda) || undefined; // una fórmula que apunta a una celda vacía da 0: no es un texto
  for (const b of bloques) {
    b.filas.forEach((r, i) => {
      const costoDirecto = n(`N${r}`);
      const c = b.crono + i;
      const montos = cols('I', 'P').map((x) => n(`${x}${c}`) ?? 0);
      if (!(costoDirecto > 0) && !montos.some((m) => m > 0)) return; // fila sin usar (la ficha copia ahí el nombre del activo)
      const activo = t(`E${r}`);
      acciones.push({
        fila: r,
        componente: componenteDe(t(`B${r}`), activo) ?? (b.riesgo ? RIESGOS : undefined),
        accion: t(`B${r}`),
        activo,
        factor: t(`G${r}`),
        fisica: { um: t(`I${r}`), cantidad: n(`J${r}`) },
        dimension: { um: t(`K${r}`), cantidad: n(`L${r}`) },
        costoDirecto: costoDirecto ?? 0,
        costo: (costoDirecto ?? 0) * b.indice,
        fechas: [...et, L.val(G, `F${b.fechas}`), L.val(G, `G${b.fechas}`)],
        riesgo: b.riesgo,
        cronograma: { factor: t(`G${c}`) ?? t(`G${r}`), montos },
      });
    });
  }
  return {
    acciones,
    otros: ['M96', 'M97', 'M98', 'M99'].map((c) => L.dato(CT, c)),
    otrosCronograma: R(573, 576).map((r) => cols('D', 'K').map((x) => n(`${x}${r}`) ?? 0)),
    total: n('M103'),
    totalCronograma: n('L578'),
    totales: ['M103', 'M193', 'M283', 'M373'].map(n),
    inicioEjecucion: L.dato(CT, 'F515'),
    tipoPeriodo: L.dato(CT, 'F516'),
    periodos: L.dato(CT, 'F517'),
    aporte: n('F584'),
    marcaAporte: L.si(CT, 'H584'),
    // La ficha solo calcula este monto cuando la pregunta del aporte está respondida.
    publicos: n('F586'),
    inicioOperacion: L.dato(CT, 'G410'),
    funcionamiento: L.dato(CT, 'G411'),
    // Sin proyecto: operación y mantenimiento; con proyecto: operación y mantenimiento.
    oym: [421, 416, 428, 423].map((r) => ({ donde: `${CT}, fila ${r}`, montos: cols('F', 'O').map((x) => n(`${x}${r}`)) })),
  };
}

/** Localización para el nombre del proyecto; la ficha trae el modelo «distrito de , provincia de ,» sin completar. */
const localizacionTexto = (L, celda) => {
  const v = L.val(DG, celda);
  return { ...L.dato(DG, celda), v: /\bde\s*(,|$)/i.test(String(v ?? '')) ? undefined : v };
};

const marcas = (L, filas) => filas.map((r) => L.si('GESTIÓN', `XFD${r}`));

/** Un indicador «Porcentaje de…» que la ficha guarda como fracción (se ve 100 % y vale 1): en el 7A se escribe 100. */
const enPorcentaje = (v, indicador) => {
  const n = Number(v);
  return /^\s*porcentaje/i.test(String(indicador ?? '')) && n > 0 && n <= 1 ? Math.round(n * 1e6) / 1e4 : v;
};

/** Capacidad de producción y brecha: mismas columnas en las dos fichas. */
function balance(L, { capacidad, total, brecha }, contribucion, um) {
  const H = 'BRECHA DE SERVICIO';
  const fila = { servicio: L.val(H, `B${capacidad}`), um: L.val(H, `F${capacidad}`), actual: L.dato(H, `G${total}`), optimizada: L.dato(H, `L${total}`) };
  const opt = numero(fila.optimizada.v);
  const mas = numero(contribucion.v);
  // La capacidad con proyecto es la optimizada más lo que aporta el proyecto, si las dos se miden en la misma unidad.
  const mismaUnidad = fila.um && um.v && norma(fila.um) === norma(um.v);
  if (mismaUnidad && opt !== undefined && mas !== undefined) fila.conProyecto = opt + mas;
  const anios = cols('F', 'O').map((x) => L.num(H, `${x}${brecha}`));
  // Sin datos, las fórmulas de la ficha dan cero en todo: eso no es una capacidad ni una brecha de cero.
  if (![numero(fila.actual.v), opt, ...anios].some((n) => n)) {
    fila.actual.v = fila.optimizada.v = undefined;
    anios.fill(undefined);
  }
  const b = { servicio: L.val(H, `B${brecha}`), um: L.val(H, `E${brecha}`), anios, donde: `${H}, fila ${brecha}` };
  return { capacidad: [fila], brecha: [b] };
}

const lugares = (L, hoja, filas, columnas, utm) =>
  filas
    .map((r) => {
      const l = columnas.map((x) => L.val(hoja, `${x}${r}`));
      const p = utm ? utm.map((x) => L.val(hoja, `${x}${r}`)) : [];
      return { lugar: l, utm: p[0] !== undefined && p[1] !== undefined ? `${p[0]}; ${p[1]}` : undefined };
    })
    .filter((x) => x.lugar.some((y) => y !== undefined));

const peligros = (L, filas, matriz, colNivel) => {
  const H = 'AREA DE ESTUDIO';
  const nivel = new Map(matriz.filter((r) => L.val(H, `B${r}`)).map((r) => [norma(L.val(H, `B${r}`)), L.val(H, `${colNivel}${r}`)]));
  return filas
    .filter((r) => L.val(H, `B${r}`) && norma(L.val(H, `G${r}`)) === 'si')
    .map((r) => ({ nombre: L.val(H, `B${r}`), nivel: nivel.get(norma(L.val(H, `B${r}`))), medidas: [] }));
};

const sostenibilidad = (L, filas) =>
  filas.map((r, i) => ({ ...L.dato('SOSTENIBILIDAD', `G${r}`), titulo: ['Responsable de la operación y mantenimiento', 'Recursos', 'Arreglos institucionales', 'Capacidad de gestión del operador'][i] }));

/** Lo que la persona escribió en cada atributo de las conclusiones, debajo del encabezado que trae la celda. */
const atributos = (L) =>
  ['B12', 'B13', 'B14']
    .map((c) => String(L.val('CONCLUSIONES', c) ?? '').split('\n').slice(1).join(' ').trim())
    .filter(Boolean);

const singular = (s) =>
  norma(s)
    .split(' ')
    .map((w) => (w.length > 4 ? w.replace(/(?<=[^aeiou])es$|s$/, '') : w))
    .join(' ');

/** Componente (medio fundamental) de una acción: el de la fila del activo en el árbol de medios. */
function componentes(L, desde, hasta) {
  const H = 'PROBLEMA-OBJETIVO';
  const por = new Map();
  let medio;
  for (const r of R(desde, hasta)) {
    if (L.val(H, `B${r}`) !== undefined) medio = L.val(H, `C${r}`);
    const activo = L.val(H, `I${r}`);
    if (!activo || !medio) continue;
    for (const k of [`${singular(L.val(H, `G${r}`))}|${singular(activo)}`, singular(activo)]) if (!por.has(k)) por.set(k, medio);
  }
  return (accion, activo) => (activo ? (por.get(`${singular(accion)}|${singular(activo)}`) ?? por.get(singular(activo))) : undefined);
}

const PO = 'PROBLEMA-OBJETIVO';
const objetivo = (L, r, verificacion) => ({
  texto: L.dato(PO, `B${r}`),
  indicador: L.dato(PO, `F${r}`),
  um: L.dato(PO, `O${r}`),
  meta: L.dato(PO, `P${r}`),
  fuente: L.dato('MARCO LOGICO', verificacion),
});
const beneficiarios = (L) => {
  const H = 'INVOLUCRADOS';
  return { total: L.dato(H, 'B16'), tipo: L.val(H, 'E16'), um: L.dato(H, 'H16'), fuente: L.val(H, 'K16') };
};
const horizonte = (L) => ({ total: L.dato('HORIZONTE DE EVALUACIÓN', 'H29'), funcionamiento: L.num('HORIZONTE DE EVALUACIÓN', 'H20') });

// ---------------------------------------------------------------- riego (FTE del MIDAGRI)
function leerRiego(L) {
  const d = (c) => L.dato(DG, c);
  const p = { ...institucional(L), documento: 'Ficha técnica estándar' };
  const medio = componentes(L, 56, 88);
  p.objeto = d('J44');
  p.cadena = undefined;
  p.localizacionTexto = localizacionTexto(L, 'U44');
  p.up = { nombre: L.dato('UNIDAD PRODUCTORA', 'F14'), codigo: L.dato('UNIDAD PRODUCTORA', 'J16') };
  p.enNombre = p.up.nombre.v;
  p.servicios = [{ servicio: d('M51'), indicador: d('B55'), um: d('M55'), espacio: d('Q55'), anio: d('U55'), valor: d('Y55'), contribucion: d('M58') }];
  p.localizacion = lugares(L, 'UNIDAD PRODUCTORA', R(23, 25), ['C', 'F', 'I', 'L'], ['O', 'Q']);
  p.ambito = lugares(L, 'AREA DE ESTUDIO', R(27, 29), ['C', 'G', 'K', 'O']);
  p.objetivo = objetivo(L, 49, 'H17');
  p.beneficiarios = beneficiarios(L);
  Object.assign(p, balance(L, { capacidad: 43, total: 48, brecha: 65 }, p.servicios[0].contribucion, p.servicios[0].um));
  p.horizonte = horizonte(L);
  p.costos = costos(L, medio);
  // Las alternativas citan las acciones por su código («a 2.3»: la tercera acción del segundo medio).
  const accion = (codigo) => {
    const m = /(\d+)\.(\d+)/.exec(String(codigo));
    if (!m) return codigo;
    const r = 56 + (Number(m[1]) - 1) * 3 + Number(m[2]) - 1;
    const t = [L.val(PO, `G${r}`), L.val(PO, `I${r}`)];
    return t[1] ? t.filter(Boolean).join(' de ') : undefined;
  };
  p.alternativas = R(0, 3).map((k) => {
    const evaluada = k === 0 && p.costos.totales[0] > 0; // la ficha solo evalúa a precios sociales la alternativa 1; sin costos, da cero
    const filas = R(104 + k * 10, 113 + k * 10);
    const acciones = ['F', 'J', 'N'].flatMap((x) => filas.map((r) => L.val(PO, `${x}${r}`))).filter((x) => x !== undefined).map(accion).filter(Boolean);
    return {
      ...L.dato(PO, `B${104 + k * 10}`),
      acciones,
      mercado: p.costos.totales[k],
      social: evaluada ? L.num(ES, 'F252') : undefined,
      criterios: !evaluada ? [] : [325, 326, 327].map((r) => L.num(ES, `F${r}`)),
    };
  });
  p.sostenibilidad = sostenibilidad(L, R(39, 42));
  p.operador = L.dato('GESTIÓN', 'B78');
  p.peligros = peligros(L, R(90, 105), R(123, 138), 'Q');
  const M = 'MRR MACC (COSTOS)';
  let activoRiesgo = 0;
  for (const r of R(7, 54)) {
    const medida = L.val(M, `D${r}`);
    if (!medida || norma(medida) === 'subtotal') continue;
    activoRiesgo += L.num(M, `P${r}`) ?? 0;
    const q = p.peligros.find((x) => norma(x.nombre) === norma(L.val(M, `N${r}`)));
    if (q) q.medidas.push(medida);
    else (p.medidasSinPeligro ??= []).push(medida);
  }
  p.costoRiesgosHoja = activoRiesgo || undefined;
  // La ficha las lista en otro orden que el 7A: directa, contrata, APP, núcleo ejecutor, obras por impuestos.
  const mod = marcas(L, R(52, 56));
  p.modalidad = [mod[0], mod[1], mod[2], mod[4], mod[3]];
  p.fuente = marcas(L, R(85, 89));
  p.atributos = atributos(L);
  return p;
}

// ---------------------------------------------------------------- desarrollo productivo agropecuario (FTE del MIDAGRI)
function leerAgropecuaria(L) {
  const d = (c) => L.dato(DG, c);
  const p = { ...institucional(L), documento: 'Ficha técnica estándar' };
  const U = 'UNIDAD PRODUCTORA';
  p.objeto = d('H44');
  p.cadena = L.val(DG, 'P44');
  p.localizacionTexto = localizacionTexto(L, 'W44');
  const oficina = [[L.val(U, 'F14'), L.val(U, 'I14')].filter(Boolean).join(' '), L.val(U, 'O14')].filter(Boolean).join(' – ');
  p.up = { nombre: L.dato(U, 'F14', oficina || undefined), codigo: L.dato(U, 'F16') };
  p.servicios = [{ servicio: d('M51'), indicador: d('B55'), um: d('M55'), espacio: d('Q55'), anio: d('U55'), valor: d('Y55'), contribucion: d('M59') }];
  p.localizacion = lugares(L, U, R(22, 24), ['C', 'F', 'I', 'L'], ['O', 'Q']);
  p.ambito = lugares(L, 'AREA DE ESTUDIO', R(44, 63), ['C', 'G', 'K', 'O']);
  p.objetivo = objetivo(L, 46, 'H16');
  p.beneficiarios = beneficiarios(L);
  Object.assign(p, balance(L, { capacidad: 37, total: 42, brecha: 59 }, p.servicios[0].contribucion, p.servicios[0].um));
  p.horizonte = horizonte(L);
  p.costos = costos(L, componentes(L, 54, 79));
  const social = ['F261', 'K261', 'F483', 'K483'];
  p.alternativas = R(0, 3).map((k) => {
    const filas = R(99 + k * 10, 108 + k * 10);
    const con = p.costos.totales[k] > 0; // sin costos, la ficha calcula un VAN que no es de ninguna alternativa
    return {
      ...L.dato(PO, `B${99 + k * 10}`),
      acciones: ['F', 'J', 'N'].flatMap((x) => filas.map((r) => L.val(PO, `${x}${r}`))).filter((x) => typeof x === 'string'),
      mercado: p.costos.totales[k],
      social: con ? L.num(ES, social[k]) : undefined,
      criterios: con ? R(648, 654).map((r) => L.num(ES, `${'FGHI'[k]}${r}`)) : [],
    };
  });
  p.sostenibilidad = sostenibilidad(L, R(16, 19));
  p.operador = L.dato('GESTIÓN', 'B204');
  p.peligros = peligros(L, R(122, 137), R(143, 158), 'P');
  const mod = marcas(L, R(151, 155));
  p.modalidad = [mod[0], mod[1], mod[2], mod[4], mod[3]];
  p.fuente = marcas(L, R(211, 215));
  p.atributos = atributos(L);
  return p;
}

// ---------------------------------------------------------------- educación básica regular (FTE del MINEDU)
const FI = 'FICHA';
const DONDE_MINEDU = {
  activo: () => undefined, // los otros factores productivos (intangibles) no piden un activo
  acciones: 'FICHA, 15.2 (sale de los anexos 2 y 3)',
  fechas: 'FICHA, 15.2, columnas P a S',
  cronograma: 'FICHA, 16.2',
  aporte: 'FICHA, 16.3',
  social: 'FICHA, 17.2',
  criterios: 'FICHA, 17.3 (sale del anexo 5)',
  nivelPeligro: 'FICHA, 18.2',
  riesgos: 'FICHA, 18.3 (solo suma los muros de contención)',
  modalidad: 'FICHA, 19, columna «Ejecución de obra»',
  fuente: 'FICHA, 20',
  utm: 'FICHA, celdas L212 y O212',
  localizacion: 'FICHA, celda H100 (código de local)',
  capacidad: 'FICHA, 14.4',
  programa: 'FICHA, celdas L20 y N20',
  ambito: 'FICHA, filas 144 a 147',
  sumaRiesgos: 'La celda M955 de la ficha',
};
/** El medio fundamental de cada factor, con las palabras de la ficha (12.2). */
const MEDIO_EBR = { Infraestructura: 'C473', Mobiliario: 'C474', Equipo: 'C475' };

function leerEducacion(L) {
  const d = (c) => L.dato(FI, c);
  const n = (c) => L.num(FI, c);
  const x = (c) => L.si(FI, c);
  // Una fórmula que apunta a una celda vacía da 0 y las filas sin usar traen un guion: no son textos.
  const t = (c) => {
    const v = L.val(FI, c);
    return v === 0 || v === '-' || v === '0' ? undefined : v;
  };
  const dt = (c) => ({ ...d(c), v: t(c) });
  const no = (c) => norma(L.val(FI, c)) === 'no';
  const ANIOS = [...'GHIKLMNOPQ']; // la columna J está oculta en toda la ficha
  const PERIODOS = [...'EFGHIKLMNOPQ'];
  const p = { documento: 'Ficha técnica estándar', donde: DONDE_MINEDU, funcion: d('G27'), division: d('G29'), grupo: dt('G31'), sector: d('G33'), tipologia: null, naturaleza: d('L18') };
  p.programa = { si: x('L20'), no: x('N20'), codigo: d('L23') };
  const organo = (r) => [0, 1, 2, 3].map((i) => dt(`I${r + i}`));
  p.opmi = organo(39);
  p.uf = organo(47);
  p.uei = organo(55);
  p.uep = dt('I63');

  // Servicios: primero la brecha de calidad de cada uno y después la de cobertura, para que quepan todos los servicios.
  const NIVELES = ['Inicial', 'Primaria', 'Secundaria', 'Básica Alternativa'];
  const conX = [0, 1, 2, 3].filter((i) => x(`K${70 + i}`));
  const indicador = (i, r) => ({ servicio: d(`D${70 + i}`), indicador: dt(`D${r}`), um: dt(`H${r}`), espacio: d(`I${r}`), anio: d(`L${r}`), valor: d(`M${r}`), contribucion: d(`O${r}`), umContribucion: t(`P${r}`) });
  const brechas = [[x('P70'), 80], [x('P72'), 88]].filter(([si]) => si).flatMap(([, r]) => conX.map((i) => indicador(i, r + i)));
  const pendiente = (c) => ({ v: undefined, donde: `${FI}, ${c}` });
  const sinBrecha = { indicador: pendiente('4.1, tipo de brecha'), um: pendiente('4.2'), espacio: pendiente('4.2'), anio: pendiente('4.2'), valor: pendiente('4.2'), contribucion: pendiente('4.3') };
  p.servicios = brechas.length ? brechas : conX.length ? conX.map((i) => ({ servicio: d(`D${70 + i}`), ...sinBrecha })) : [{ servicio: pendiente('4.1'), ...sinBrecha }];
  const lista = conX.map((i) => NIVELES[i].toLowerCase());
  p.objeto = { v: lista.length ? `Servicio educativo de ${lista.length > 1 ? `${lista.slice(0, -1).join(', ')} y ${lista.at(-1)}` : lista[0]}` : undefined, donde: `${FI}, 4.1` };

  // Unidad productora: con «No» en la columna L, la institución o el código modular no se interviene.
  const nombres = R(106, 108).filter((r) => t(`G${r}`) && !no(`L${r}`)).map((r) => t(`G${r}`));
  const codigos = R(118, 125).filter((r) => t(`E${r}`) && !no(`L${r}`)).map((r) => String(t(`E${r}`)));
  p.up = { nombre: { v: nombres[0], donde: DONDE_MINEDU.localizacion }, nombres, codigo: { v: codigos[0], donde: DONDE_MINEDU.localizacion }, codigos, codigoObligatorio: true };
  // El nombre del proyecto lo arma la ficha; con datos vacíos la frase queda incompleta y no sirve.
  p.nombre = { v: p.naturaleza.v && lista.length && nombres.length ? String(L.val(FI, 'C13') ?? '').replace(/\s+/g, ' ').trim() || undefined : undefined, donde: `${FI}, 1.1 (sale de la naturaleza, los servicios y el código de local)` };
  const [e, nn] = [L.val(FI, 'L212'), L.val(FI, 'O212')];
  const lugar = [t('D104'), t('D106'), t('D108'), undefined];
  p.localizacion = lugar[0] ? [{ lugar, utm: e !== undefined && nn !== undefined ? `${e}; ${nn}` : undefined, sinLocalidad: true }] : [];
  // Las localizaciones 2 y 3 repiten por fórmula el distrito de la 1: solo cuentan si tienen su localidad.
  p.ambito = R(144, 147).filter((r) => t(`N${r}`) || (r === 144 && t('G144'))).map((r) => ({ lugar: ['G', 'I', 'L', 'N'].map((c) => t(`${c}${r}`)) }));

  p.objetivo = { texto: { v: nombres.length && lista.length ? String(L.val(FI, 'C466') ?? '').replace(/\s+/g, ' ').trim() || undefined : undefined, donde: `${FI}, 12.1` }, indicador: null, um: null, meta: null, fuente: null };
  const grupos = R(602, 606).map((r) => ({ nombre: String(t(`D${r}`) ?? '').replace(/\s*\(\*\)$/, ''), um: t(`H${r}`), ultimo: n(`K${r}`), suma: n(`N${r}`) })).filter((g) => g.ultimo > 0);
  p.beneficiarios = {
    total: { v: grupos.length ? n('K607') : undefined, donde: `${FI}, 14.3` },
    suma: { v: n('N607') || undefined, donde: `${FI}, 14.3` },
    um: { v: grupos.find((g) => g.um)?.um, donde: `${FI}, 14.3, columna H` },
    denominacion: grupos.map((g) => `${g.nombre}: ${g.ultimo}`).join('; '),
  };

  // Capacidad: la ficha separa los dos ciclos de inicial, que son un solo servicio.
  const filasCapacidad = [['Inicial', [614, 615]], ['Primaria', [616]], ['Secundaria', [617]], ['Básica Alternativa', [618]]];
  const total = (filas, de) => {
    const vs = filas.map(de).filter((v) => v !== undefined);
    return vs.length ? vs.reduce((a, b) => a + b, 0) : undefined;
  };
  // La ficha deja vacío el total cuando hay cero aulas; cero aulas escritas son cero estudiantes.
  const cupo = (aulas, max) => (r) => (n(`${aulas}${r}`) === 0 ? 0 : n(`${aulas}${r}`) !== undefined && n(`${max}${r}`) !== undefined ? n(`${aulas}${r}`) * n(`${max}${r}`) : undefined);
  if (filasCapacidad[0][1].every((r) => n(`F${r}`) || n(`L${r}`))) p.notaCapacidad = 'La capacidad del servicio de inicial suma sus dos ciclos.';
  p.capacidad = filasCapacidad
    .map(([nombre, filas]) => ({
      servicio: `Servicio de Educación ${nombre}`,
      um: 'Estudiantes',
      actual: { v: total(filas, (r) => n(`F${r}`)), donde: `${FI}, celda F${filas[0]}` },
      optimizada: { v: total(filas, cupo('H', 'I')), donde: `${FI}, celdas H${filas[0]} e I${filas[0]}` },
      proyecto: { v: total(filas, cupo('L', 'M')), donde: `${FI}, celdas L${filas[0]} y M${filas[0]}` },
    }))
    .filter((c) => c.actual.v || c.optimizada.v || c.proyecto.v);
  // Balance: un año sin oferta o sin demanda escritas da cero en la ficha, y eso no es una brecha de cero.
  const balances = [['Inicial', [528, 531, 534, 538, 541, 544]], ['Primaria', [554, 557, 560, 563, 566, 569]], ['Secundaria', [579, 582, 585, 588, 591]]];
  p.brecha = balances
    .map(([nombre, filas]) => ({
      servicio: `Servicio de Educación ${nombre}`,
      um: 'Estudiantes',
      donde: `${FI}, 14.2`,
      anios: ANIOS.map((c) => {
        const [oferta, demanda] = [total(filas, (r) => n(`${c}${r}`)), total(filas, (r) => n(`${c}${r + 1}`))];
        return oferta === undefined || demanda === undefined ? undefined : oferta - demanda;
      }),
    }))
    .filter((b) => b.anios.some((v) => v !== undefined));
  if (!p.brecha.length) p.brecha = [{ anios: [], donde: `${FI}, 14.2` }];
  p.horizonte = { total: { v: n('L500') > 0 ? n('L504') : undefined, donde: `${FI}, 13` }, funcionamiento: n('L502') };

  // Costos. La ficha ya trae cada acción con gastos generales, utilidad e IGV (columna O) y sin ellos (columna T).
  const accion = (r, mas) => ({
    fila: r,
    componente: L.val(FI, MEDIO_EBR[t(`H${r}`)] ?? 'XFD1'),
    accion: t(`D${r}`),
    activo: t(`E${r}`),
    factor: t(`H${r}`),
    fisica: { um: t(`I${r}`), cantidad: n(`K${r}`) },
    dimension: { um: t(`L${r}`), cantidad: n(`M${r}`) },
    costoDirecto: n(`T${r}`) ?? 0,
    costo: n(`O${r}`) ?? 0,
    fechas: ['P', 'Q', 'R', 'S'].map((c) => t(`${c}${r}`)),
    riesgo: norma(t(`E${r}`)) === 'muro de contencion',
    ...mas,
  });
  const usada = (a) => a.costo > 0 || a.costoDirecto > 0;
  const acciones = R(678, 735).map((r) => accion(r)).filter(usada);
  const activos = [...acciones];
  for (const r of R(792, 794)) if (n(`K${r}`) > 0) acciones.push({ fila: r, accion: t(`C${r}`), factor: 'Intangibles', fisica: {}, dimension: {}, costoDirecto: n(`K${r}`), costo: n(`K${r}`), fechas: [] });
  const noEstrategicos = t('D740')?.replace(/\s+/g, ' '); // una sola celda combinada para las tres filas
  acciones.push(...R(740, 742).map((r) => accion(r, { accion: noEstrategicos })).filter(usada));
  const montos = (r) => PERIODOS.map((c) => n(`${c}${r}`) ?? 0);
  const [definitivas, contingencia] = [montos(830), montos(831)];
  const cronograma = { Infraestructura: definitivas.map((v, i) => v + contingencia[i]), Mobiliario: montos(833), Equipo: montos(834), Intangibles: montos(835) };
  const cuenta = (factor, de) => activos.filter((a) => a.factor === factor).reduce((s, a) => s + (de(a) || 0), 0);
  const inicio = d('I873');
  // Sin costos escritos, estas filas dan cero por fórmula: solo son datos si alguna tiene un monto.
  const oym = [878, 879, 881, 882].map((r) => ({ donde: `${FI}, fila ${r}`, montos: ANIOS.map((c) => n(`${c}${r}`)) }));
  if (!oym.some((x) => x.montos.some((v) => v > 0))) for (const x of oym) x.montos = [];
  p.costos = {
    acciones,
    conIndirectosDeLaFicha: true,
    otros: R(801, 804).map((r) => d(`K${r}`)),
    concurrente: n('K812'),
    otrosCronograma: R(838, 841).map(montos),
    cronograma,
    // La ficha reparte las metas así (16.3), pero cruza las filas de equipo y mobiliario y no suma las acciones desde la fila 706.
    metas: [
      { factor: 'Infraestructura', um: 'm2', total: cuenta('Infraestructura', (a) => (norma(a.dimension.um) === 'm2' ? a.dimension.cantidad : 0)), montos: definitivas },
      { factor: 'Mobiliario', um: 'Nro. Mobiliario', total: cuenta('Mobiliario', (a) => a.fisica.cantidad), montos: cronograma.Mobiliario },
      { factor: 'Equipo', um: 'Nro. Equipo', total: cuenta('Equipo', (a) => a.fisica.cantidad), montos: cronograma.Equipo },
    ],
    total: n('K807'),
    totalCronograma: n('R843'),
    inicioEjecucion: d('H822'),
    tipoPeriodo: L.dato(FI, 'H823', { meses: 'Mes', trimestres: 'Trimestre' }[norma(L.val(FI, 'H823'))] ?? L.val(FI, 'H823')),
    periodos: d('H824'),
    aporte: n('M855'),
    marcaAporte: x('F855'),
    sinAporte: x('F857'),
    inicioOperacion: d('I872'),
    funcionamiento: { ...inicio, v: numero(String(inicio.v ?? '').replace(/\s*a[nñ]os?\.?$/i, '')) ?? inicio.v }, // «10 años»
    oym,
  };

  p.notaMetas = 'Las metas físicas se repartieron con el cronograma de cada factor, como hace la ficha (16.3), pero sumando todas sus acciones y con las filas de equipo y mobiliario en su sitio: revísalas.';

  // Costo-eficacia: VAC, CAE y el ratio por beneficiario. Sin costos, el anexo 5 da ceros.
  p.costoEficacia = true;
  const criterios = (c, con) => (con ? [undefined, undefined, undefined, n(`${c}909`), n(`${c}911`), undefined, n(`${c}910`)] : []);
  p.alternativas = [
    { ...L.dato(FI, 'F478', String(t('F478') ?? '').replace(/[,\s]+$/, '') || undefined), mercado: n('K807'), social: n('G903') || undefined, criterios: criterios('K', n('K807') > 0) },
    { ...dt('F479'), mercado: n('I902'), social: n('I903') || undefined, criterios: criterios('M', n('I902') > 0) },
  ].map((a) => ({ ...a, acciones: [], redactada: true }));

  const acuerdos = R(964, 966)
    .map((r) => {
      const [doc, entidad, compromiso] = [t(`C${r}`), t(`G${r}`), t(`L${r}`)];
      const rotulo = /^(órgano técnico responsable de la|análisis de la disponibilidad oportuna|descripción de los arreglos institucionales)/i.test(String(doc ?? '')); // lo trae la ficha en blanco
      return [rotulo ? undefined : doc, entidad, compromiso].filter(Boolean).join(' – ');
    })
    .filter(Boolean);
  p.sostenibilidad = [{ ...dt('C921'), nombre: 'Análisis de sostenibilidad' }];
  if (acuerdos.length) p.sostenibilidad.push({ titulo: 'Acuerdos que respaldan la operación y el mantenimiento', v: acuerdos.join('; ') });
  p.operador = dt('M957');
  p.financiaOperacion = { publica: p.operador, privada: dt('M959') };

  const peligro = (r, medida) => ({ nombre: String(t(`C${r}`) ?? 'Otro peligro').trim(), nivel: t(`F${r}`), medidas: medida && !no(`P${r}`) ? [medida] : [], sinPresupuesto: medida && no(`P${r}`) ? medida : undefined });
  const siAfecta = (r) => norma(L.val(FI, `E${r}`)) === 'si';
  p.peligros = R(931, 950).filter(siAfecta).map((r) => peligro(r, t(`K${r}`)));
  if (!R(931, 950).some((r) => L.val(FI, `E${r}`) !== undefined)) p.peligros = R(339, 358).filter(siAfecta).map((r) => peligro(r)); // 18.2 sin llenar: el diagnóstico (8.3)
  for (const q of p.peligros) if (/cambio climatico/.test(norma(q.nombre))) q.grupo = 'Otros riesgos relacionados con el cambio climático';
  p.costoRiesgosHoja = n('M955') || undefined;
  p.notaRiesgos = 'El costo de las medidas es el de los muros de contención, lo único que suma la ficha (18.3), con sus gastos generales, utilidad e IGV. Si el presupuesto incluye otras medidas, agrégalas.';

  // El 7A no tiene concurso oferta, convenio ni Estado a Estado; la APP y el núcleo ejecutor no están en la ficha.
  p.modalidad = [x('M974'), x('M975'), false, x('M976'), false];
  p.modalidadOtra = [977, 978, 979].filter((r) => x(`M${r}`)).map((r) => String(L.val(FI, `C${r}`) ?? '').replace(/^\d+\.\s*/, '').trim());
  p.fuente = R(984, 988).map((r) => x(`K${r}`));
  if (x('K996')) p.elaborador = [dt('C1011'), dt('G1011'), dt('K1011')];
  p.argumentos = dt('C1028');
  p.atributos = [];
  return p;
}

// ---------------------------------------------------------------- salud (FTE del MINSA)
// La ficha de los establecimientos de 12 horas y la de los centros de salud mental son el mismo formulario con
// las filas corridas; abajo, dónde está cada cosa en cada una.
const SA = 'FTE Sección B-F';
const FILAS_SALUD = {
  'fte-salud': {
    sectorOpmi: 29, sectorUf: 35, colUei: 'AB', contribucion: 'AF21', ambito: [48, 53], up: 69, coord: ['AA69', 'AD69'], objetivo: 175, indicador: 179, acciones: [185, 199], alternativas: 203,
    ejecucion: 'P210', funcionamiento: 'N221', horizonte: 'N222', anioFunciona: () => 3,
    capacidad: [['Consulta externa', [121, 148], [402, 433]], ['Urgencias y emergencias', [149, 151], [435, 440]], ['Otras actividades (pruebas rápidas, ecografía, medicamentos y afines)', [152, 157], [442, 459]]],
    brecha: [[276, 359], [361, 369], [371, 393]], balance: ['J', 'L', 'M', 'N', 'P', 'R', 'T', 'V', 'X', 'Z', 'AA', 'AC', 'AD'],
    riesgosTecnicos: [497, 502], costos: { infra: [538, 551], equipo: [552, 559], plan: 561, difusion: 562, metas: -31, fechas: ['Y', 'AA', 'AC', 'AE'] }, subtotal: 549,
    otros: 564, total: 569, concurrente: 571, inicio: 575, fisico: 582, financiero: 597, periodos: ['I', 'J', 'L', 'M', 'N', 'P', 'R', 'T', 'V', 'X', 'Z', 'AB'], totalPeriodos: 'AC',
    oym: { anios: ['I', 'K', 'M', 'O', 'Q', 'S', 'U', 'W', 'Y', 'AA', 'AC', 'AD', 'AF'], opSin: 628, mantSin: 634, opCon: 643, mantCon: 649 },
    operador: 'P671', compromiso: 'T673', cobertura: ['S675', 'W675'], mitigacion: [679, 683], costoMedida: 'AB', criterios: 687, modalidad: 699, fuente: 'J703', argumentos: 'C716', alt2: 'U111', pertinencia: 'F23',
  },
  'fte-salud-mental': {
    sectorOpmi: 30, sectorUf: 37, colUei: 'AA', contribucion: 'AE21', ambito: [50, 55], up: 71, coord: ['Z71', 'AC71'], objetivo: 182, indicador: 186, acciones: [192, 206], alternativas: 210,
    ejecucion: 'P217', funcionamiento: 'N228', horizonte: 'N229', anioFunciona: (n) => ([1, 2, 3].includes(n('XFD217')) ? n('XFD217') : 3),
    capacidad: [['Consulta externa', [122, 134], [346, 382]], ['Centro de rehabilitación psicosocial', [135, 137], [384, 388]], ['Urgencias, farmacia y otras actividades', [138, 142], [390, 413]]],
    brecha: [[268, 306], [308, 316], [318, 336]], balance: [...'JKLMNOPQRSTUV'],
    riesgosTecnicos: [451, 456], costos: { infra: [489, 499], equipo: [500, 507], plan: 509, difusion: 510, metas: -28, fechas: ['Y', 'Z', 'AB', 'AD'] }, subtotal: 497,
    otros: 512, total: 517, concurrente: 519, inicio: 523, fisico: 530, financiero: 545, periodos: ['I', 'J', 'L', 'M', 'N', 'P', 'R', 'T', 'V', 'X', 'Y', 'AA'], totalPeriodos: 'AB',
    oym: { anios: ['I', 'K', 'M', 'O', 'Q', 'S', 'U', 'W', 'Y', 'Z', 'AB', 'AC', 'AE'], opSin: 576, mantSin: 582, opCon: 591, mantCon: 597 },
    operador: 'P631', compromiso: 'T633', cobertura: ['S635', 'W635'], mitigacion: [639, 643], costoMedida: 'AA', criterios: 647, modalidad: 659, fuente: 'J663', argumentos: 'C676', alt2: 'U104', pertinencia: 'F21', beneficios: [621, 626],
  },
};
const FUENTES = ['recursos ordinarios', 'recursos directamente recaudados', 'recursos por operaciones oficiales de credito', 'donaciones y transferencias', 'recursos determinados'];

/** Coordenadas geográficas (WGS84, hemisferio sur) a UTM. Devuelve undefined fuera del Perú. */
export function aUtm(a, b) {
  const [lat, lon] = [a, b].sort((x, y) => y - x); // en el Perú la latitud siempre es mayor que la longitud
  if (!(lat <= 0.1 && lat >= -18.6 && lon >= -81.6 && lon <= -68.4)) return undefined;
  const [radio, e2, k0, g] = [6378137, 0.00669437999014, 0.9996, Math.PI / 180];
  const zona = Math.floor((lon + 180) / 6) + 1;
  const [f, ep2] = [lat * g, e2 / (1 - e2)];
  const [N, T, C, A] = [radio / Math.sqrt(1 - e2 * Math.sin(f) ** 2), Math.tan(f) ** 2, ep2 * Math.cos(f) ** 2, (lon - (zona * 6 - 183)) * g * Math.cos(f)];
  const M = radio * ((1 - e2 / 4 - (3 * e2 ** 2) / 64 - (5 * e2 ** 3) / 256) * f - ((3 * e2) / 8 + (3 * e2 ** 2) / 32 + (45 * e2 ** 3) / 1024) * Math.sin(2 * f) + ((15 * e2 ** 2) / 256 + (45 * e2 ** 3) / 1024) * Math.sin(4 * f) - ((35 * e2 ** 3) / 3072) * Math.sin(6 * f));
  const este = k0 * N * (A + ((1 - T + C) * A ** 3) / 6 + ((5 - 18 * T + T ** 2 + 72 * C - 58 * ep2) * A ** 5) / 120) + 500000;
  const norte = k0 * (M + N * Math.tan(f) * (A ** 2 / 2 + ((5 - T + 9 * C + 4 * C ** 2) * A ** 4) / 24 + ((61 - 58 * T + T ** 2 + 600 * C - 330 * ep2) * A ** 6) / 720)) + 10000000;
  return { este: Math.round(este), norte: Math.round(norte), zona };
}

const NATURAL = /desastre|climatic|sismo|inunda|desliza|lluvia|huayco|helada|friaje|granizo|viento|sequia|erosion/;
const CON_FILA = /inundac|huayco|flujo|desliza|movimientos? en masa|lluvia|helada|friaje|sismo|tsunami|sequia|volcan|granizo|granizada|avalancha|alud|viento/;
/** El 8.2 del formato es de desastres y cambio climático; estas fichas mezclan ahí los riesgos legales, sociales y otros. */
function soloNaturales(riesgos, avisos) {
  const natural = (x) => NATURAL.test(norma(`${x.tipo} ${x.nombre}`));
  const ajenos = riesgos.filter((x) => !natural(x));
  if (ajenos.length) avisos?.push({ numeral: '8.2', donde: 'costoRiesgos', texto: `Estos riesgos de la ficha no son de desastres ni de cambio climático y no se copiaron: ${ajenos.map((x) => x.nombre).join('; ')}.` });
  return riesgos.filter(natural).map((x) => ({ ...x, grupo: /climatic/.test(norma(x.tipo)) && !CON_FILA.test(norma(x.nombre)) ? 'Otros riesgos relacionados con el cambio climático' : undefined }));
}

const leerSalud = (F) => (L) => {
  const d = (c) => L.dato(SA, c);
  const n = (c) => L.num(SA, c);
  const en = (texto) => `${SA}, ${texto}`;
  // Una fórmula que apunta a una celda vacía da 0: no es un texto.
  const t = (c) => {
    const v = L.val(SA, c);
    return v === 0 || v === '0' || v === '-' ? undefined : typeof v === 'string' ? v.replace(/\s+/g, ' ') : v;
  };
  const dt = (c) => ({ ...d(c), v: t(c) });
  const suma = (xs) => (xs.some((x) => x !== undefined) ? xs.reduce((a, b) => a + (b ?? 0), 0) : undefined);
  const { costos: C, oym: O } = F;
  const avisos = [];
  const procede = (c) => ({ ...dt(c), v: /^no procede/.test(norma(t(c))) ? undefined : t(c), donde: /^no procede/.test(norma(t(c))) ? `Sección A, celda ${F.pertinencia} (análisis previo de pertinencia)` : en(`celda ${c}`) });

  const p = {
    documento: 'Ficha técnica estándar',
    donde: {
      activo: () => undefined,
      acciones: en('E2.4.4.2'),
      fechas: en(`E2.4.4.2, columnas ${C.fechas[0]} a ${C.fechas[3]}`),
      cronograma: en('E2.4.4.3, cronograma de ejecución financiera'),
      metas: en('E2.4.4.3, cronograma de ejecución física'),
      social: en('E2.4.4.2, columna W (la alternativa 2, en la hoja «Alt 2»)'),
      criterios: en('E3.3 (se calcula con la inversión y la operación con proyecto)'),
      nivelPeligro: en('E3.2, columna U'),
      riesgos: en(`E3.2, columna ${F.costoMedida}`),
      modalidad: en(`celda J${F.modalidad}`),
      fuente: en(`celda ${F.fuente}`),
      localizacion: en(`celda C${F.up} (código RENIPRESS)`),
      utm: en(`celdas ${F.coord.join(' y ')}`),
      capacidad: en('E1.1.3.4, columna M'),
      ambito: en('E1.1.1 (sale de la Sección G)'),
    },
    avisos,
    funcion: d('I10'), division: d('I11'), grupo: d('I12'), sector: d('I13'), tipologia: dt('P23'), naturaleza: d('I5'),
  };
  if (/^no /.test(norma(L.val('Sección A', F.pertinencia)))) avisos.push({ numeral: '0', donde: 'nombre', texto: `El análisis previo de la ficha (Sección A) dice: «${L.val('Sección A', F.pertinencia)}». Revísalo antes de registrar el proyecto.` });

  const gobierno = (v) => (v === undefined ? undefined : /regional/.test(norma(v)) ? 'Gobierno Regional' : /local|municipal/.test(norma(v)) ? 'Gobierno Local' : 'Gobierno Nacional');
  const organo = (col, r) => [{ ...d(`${col}${r}`), v: gobierno(t(`${col}${r}`)) }, ...[1, 2, 3].map((i) => dt(`${col}${r + i}`))];
  p.opmi = organo('K', F.sectorOpmi);
  p.uei = organo(F.colUei, F.sectorOpmi);
  p.uf = organo('K', F.sectorUf);
  p.operador = dt(F.operador);
  p.uep = p.operador;
  p.servicios = [{ servicio: procede('C17'), indicador: procede('C19'), um: dt('I21'), espacio: dt('Q21'), anio: dt('U21'), valor: { ...d('X21'), v: p.naturaleza.v && enPorcentaje(t('X21'), t('C19')) }, contribucion: d(F.contribucion) }];
  p.objeto = p.servicios[0].servicio;

  // El establecimiento sale de su código RENIPRESS; sin él, la plantilla muestra uno cualquiera.
  const codigo = t(`C${F.up}`);
  const deUp = (c) => (codigo === undefined ? undefined : t(`${c}${F.up}`));
  const lugar = ['M', 'P', 'T', 'W'].map(deUp);
  const nombre = { v: deUp('G'), donde: p.donde.localizacion };
  p.up = { codigo: { v: codigo }, nombre };
  const resto = procede('L5');
  p.nombre = { ...resto, v: p.naturaleza.v && nombre.v && resto.v ? `${p.naturaleza.v} ${resto.v}` : undefined, donde: !p.naturaleza.v ? p.naturaleza.donde : !nombre.v ? p.donde.localizacion : resto.donde };
  const utm = codigo !== undefined && aUtm(n(F.coord[0]) ?? NaN, n(F.coord[1]) ?? NaN);
  if (utm) p.notaUtm = `Las coordenadas geográficas de la ficha se convirtieron a UTM (WGS84, zona ${utm.zona} sur).`;
  p.localizacion = lugar[0] ? [{ lugar, utm: utm ? `${utm.este}; ${utm.norte}` : undefined, sinLocalidad: !lugar[3] }] : [];
  p.ambito = R(...F.ambito).map((r) => ({ lugar: ['J', 'L', 'N', 'Q'].map((c) => t(`${c}${r}`)) })).filter((x) => x.lugar.some(Boolean));

  const i = F.indicador;
  const conMeta = n(`M${i}`) !== undefined || n(`K${i}`) !== undefined; // el nombre del indicador viene puesto de fábrica
  p.objetivo = { texto: dt(`J${F.objetivo}`), indicador: conMeta ? dt(`C${i}`) : { v: undefined, donde: en(`celda C${i}`) }, um: conMeta ? dt(`I${i}`) : { v: undefined, donde: en(`celda I${i}`) }, meta: d(`M${i}`), fuente: dt(`O${i}`) };
  const personas = (c) => ({ v: Math.round(n(c) ?? 0) || undefined, donde: en(`celda ${c} (sale de la población de la Sección G)`) });
  p.beneficiarios = { total: personas(`R${i}`), suma: personas(`T${i}`), um: { v: 'Personas' }, denominacion: 'Beneficiarios directos: personas atendidas por el establecimiento de salud' };

  // Capacidad y balance: el formato tiene tres filas y la ficha, decenas de ambientes con la misma unidad (atenciones).
  p.capacidad = F.capacidad
    .map(([servicio, [a, b], pmf]) => {
      const filas = R(a, b).filter((r) => n(`M${r}`) !== undefined);
      const vpo = pmf && R(...pmf).filter((r) => n(`V${r}`) > 0 && n(`M${r}`) > 0);
      return {
        servicio, um: 'Atenciones',
        actual: { v: suma(filas.map((r) => n(`M${r}`))), donde: en(`E1.1.3.4, columna M, filas ${a} a ${b}`) },
        optimizada: { v: suma(filas.map((r) => n(`AF${r}`))), donde: en(`E1.1.3.4, filas ${a} a ${b}`) },
        proyecto: vpo?.length ? { v: vpo.reduce((s, r) => s + n(`V${r}`) * n(`M${r}`), 0) } : undefined,
      };
    })
    .filter((c) => c.actual.v > 0 || c.optimizada.v > 0 || c.proyecto?.v > 0);
  p.notaCapacidad = p.capacidad.length ? `La capacidad y el balance suman los ambientes de cada grupo de servicios de la ficha.${p.capacidad.some((c) => c.proyecto) ? ' La capacidad con proyecto multiplica los ambientes del programa médico funcional por su valor de producción de referencia (VPO).' : ''}` : undefined;
  const desde = F.anioFunciona(n);
  const ANIOS = F.balance.slice(desde, desde + 10);
  p.brecha = F.brecha
    .map(([a, b], k) => {
      const filas = R(a, b).filter((r) => norma(L.val(SA, `I${r}`)) === 'oferta');
      return {
        servicio: F.capacidad[k][0], um: 'Atenciones', donde: en('E2.3 (la demanda sale de la Sección G)'),
        // Una demanda con error o en cero en todo el grupo es una demanda sin calcular, no una brecha.
        anios: ANIOS.map((c) => {
          const [oferta, demanda] = [filas.map((r) => n(`${c}${r}`)), filas.map((r) => n(`${c}${r + 1}`))];
          return demanda.includes(undefined) || oferta.includes(undefined) || !demanda.some((x) => x > 0) ? undefined : suma(oferta) - suma(demanda);
        }),
      };
    })
    .filter((b) => b.anios.some((v) => v !== undefined));
  if (!p.brecha.length) p.brecha = [{ anios: [], donde: en('E2.3 (la demanda sale de la Sección G y está sin calcular)') }];
  const funciona = n(F.funcionamiento);
  const aniosFunciona = funciona > 30 ? funciona / 12 : funciona; // la columna pide meses, pero hay quien pone años
  p.horizonte = { total: { v: n(F.ejecucion) > 0 ? numero(String(L.val(SA, F.horizonte) ?? '').replace(/\s*a[nñ]os?$/i, '')) : undefined, donde: en(`celda ${F.ejecucion}`) }, funcionamiento: aniosFunciona };

  // Costos: cada acción ya trae gastos generales, utilidad e IGV. Las fechas están una vez por bloque.
  const accion = (r, bloque) => {
    const [, hace, que] = /^(Construcción|Adquisición)\s+(?:de |para la )?(.+)$/i.exec(t(`J${r}`) ?? '') ?? [, t(`J${r}`)];
    const m = r + C.metas;
    return {
      fila: r,
      componente: String(t(`C${bloque}`) ?? '').replace(/^[A-D]\.\s*/, '').trim() || undefined,
      accion: hace?.trim(),
      activo: que && (que[0].toUpperCase() + que.slice(1)).trim(),
      factor: { equipamiento: 'Equipo', intangible: 'Intangibles' }[norma(t(`S${r}`))] ?? t(`S${r}`),
      fisica: { um: t(`R${m}`), cantidad: n(`T${m}`) },
      dimension: { um: n(`X${m}`) > 0 ? t(`V${m}`) : undefined, cantidad: n(`X${m}`) },
      costoDirecto: 0,
      costo: n(`U${r}`) ?? 0,
      fechas: C.fechas.map((c) => t(`${c}${bloque}`)),
    };
  };
  const acciones = [...R(...C.infra).filter((r) => r !== F.subtotal).map((r) => accion(r, C.infra[0])), ...R(...C.equipo).map((r) => accion(r, C.equipo[0])), accion(C.plan, C.plan), accion(C.difusion, C.difusion)].filter((a) => a.costo > 0);
  const [f, fi] = [F.financiero, F.fisico];
  const montos = (...filas) => F.periodos.map((c) => suma(filas.map((r) => n(`${c}${r}`))) ?? 0);
  const fisico = (...filas) => cols('L', 'W').map((c) => suma(filas.map((r) => n(`${c}${r}`))) ?? 0);
  const meta = (factor, um, xs) => ({ factor, um, montos: xs, total: xs.reduce((a, b) => a + b, 0) });
  const otro = (r) => ({ v: suma([n(`U${r}`), n(`U${r + 1}`)]), donde: en(`celda U${r}`) });
  const [total, u] = [n(`U${F.total}`), F.otros];
  const inicio = F.inicio;
  const tipo = { meses: 'Mes', trimestres: 'Trimestre' }[norma(t(`I${inicio + 1}`))] ?? t(`I${inicio + 1}`);
  // Operación y mantenimiento de los años en que funciona. Sin sus partes escritas, el total de la ficha da cero.
  const operacion = O.anios.slice(desde, desde + 10);
  const partes = (r, k) => (c) => (R(r - k, r - 1).some((x) => n(`${c}${x}`) !== undefined) ? n(`${c}${r}`) : undefined);
  const serie = (r, k, positivo) => {
    const xs = operacion.map(partes(r, k));
    return { donde: en(`fila ${r}`), montos: positivo && !xs.some((x) => x > 0) ? [] : xs };
  };
  const oym = [serie(O.opSin, 4), serie(O.mantSin, 2), serie(O.opCon, 4, true), serie(O.mantCon, 2, true)];
  if (!oym.some((x) => x.montos.some((v) => v > 0))) for (const x of oym) x.montos = []; // hay ceros que trae la plantilla
  ['de operación sin proyecto', 'de mantenimiento sin proyecto'].forEach((que, k) => {
    const vacios = oym[k].montos.filter((x) => x === undefined).length;
    if (vacios && vacios < oym[k].montos.length) avisos.push({ numeral: '6', donde: 'funcionamiento', texto: `A la ficha le faltan ${vacios} de los ${oym[k].montos.length} años del costo ${que} (${oym[k].donde}).` });
  });
  p.costos = {
    acciones,
    conIndirectosDeLaFicha: true,
    otros: [{ v: undefined }, otro(u), otro(u + 2), { v: n(`U${u + 4}`), donde: en(`celda U${u + 4}`) }],
    concurrente: n(`U${F.concurrente}`),
    cronograma: { Infraestructura: montos(f, f + 1), Equipo: montos(f + 2), Mobiliario: montos(f + 3), Intangibles: montos(f + 4, f + 5) },
    otrosCronograma: [[], montos(f + 6, f + 7), montos(f + 8, f + 9), montos(f + 10)],
    metas: [meta('Infraestructura', 'm2', fisico(fi)), meta('Equipo', 'Nro. Equipo', fisico(fi + 2)), meta('Mobiliario', 'Nro. Mobiliario', fisico(fi + 3)), meta('Intangibles', 'Nro. Documento', fisico(fi + 4, fi + 5))],
    total,
    totalCronograma: n(`${F.totalPeriodos}${f + 11}`),
    inicioEjecucion: dt(`I${inicio}`),
    tipoPeriodo: { ...d(`I${inicio + 1}`), v: tipo },
    periodos: dt(`I${inicio + 2}`),
    inicioOperacion: { v: undefined },
    funcionamiento: { v: aniosFunciona, donde: en(`celda ${F.funcionamiento}`) },
    oym,
  };
  p.notaMetas = 'Las metas físicas se copiaron del cronograma de la ficha. En intangibles se sumaron el plan de mantenimiento y los informes de difusión.';

  p.costoEficacia = true;
  const conOperacion = oym[2].montos.length > 0;
  const criterios = (c, hay) => (hay && conOperacion ? [undefined, undefined, undefined, n(`${c}${F.criterios + 2}`) || undefined, undefined, n(`${c}${F.criterios + 4}`) || undefined, n(`${c}${F.criterios + 6}`) || undefined] : []);
  const mercado2 = L.num('Alt 2', F.alt2);
  const deAlternativa = (col) => [...new Set(R(...F.acciones).map((r) => t(`${col}${r}`)).filter(Boolean))];
  p.alternativas = [
    { ...dt(`K${F.alternativas}`), mercado: total, social: n(`I${F.criterios}`) || undefined, criterios: criterios('I', total > 0), acciones: total > 0 || t(`K${F.alternativas}`) ? deAlternativa('J') : [] },
    { ...dt(`T${F.alternativas}`), mercado: mercado2, social: n(`L${F.criterios}`) || undefined, criterios: criterios('L', mercado2 > 0), redactada: true, acciones: mercado2 > 0 || t(`T${F.alternativas}`) ? deAlternativa('U') : [] },
  ];

  const cobertura = L.val(SA, F.cobertura[0]);
  const cubre = typeof cobertura === 'number' ? `${Math.round(cobertura * 10000) / 100} %` : cobertura;
  p.sostenibilidad = [
    { titulo: 'Responsable de la operación y el mantenimiento', ...p.operador },
    { titulo: 'Documento de compromiso', ...dt(F.compromiso) },
    { titulo: 'Cobertura de los costos incrementales de operación y mantenimiento', ...d(F.cobertura[0]), v: cubre && [cubre, t(F.cobertura[1])].filter(Boolean).join('. ') },
  ];
  p.financiaOperacion = { publica: p.operador, privada: { v: undefined } };

  const riesgo = (r, [tipo2, que, nivel, medida]) => ({ tipo: t(`${tipo2}${r}`) ?? '', nombre: t(`${que}${r}`) ?? t(`${tipo2}${r}`), nivel: t(`${nivel}${r}`), medidas: [t(`${medida}${r}`)].filter(Boolean), costo: n(`${F.costoMedida}${r}`) });
  let riesgos = R(...F.mitigacion).map((r) => riesgo(r, ['C', 'I', 'U', 'X'])).filter((x) => x.nombre);
  if (riesgos.length) {
    p.costoRiesgosHoja = suma(soloNaturales(riesgos, avisos).map((x) => x.costo)) || undefined;
    p.notaCostoRiesgos = 'El costo suma las medidas de desastres y de cambio climático de la ficha (E3.2).';
  } else riesgos = R(...F.riesgosTecnicos).map((r) => ({ ...riesgo(r, ['C', 'G', 'P', 'S']), costo: undefined })).filter((x) => x.nombre); // E3.2 sin llenar: el E2.4.2
  p.peligros = soloNaturales(riesgos);

  const modalidadDe = (v) => {
    const s = norma(v);
    return !s ? -1 : /impuestos/.test(s) ? 3 : /privada|\bapp\b/.test(s) ? 2 : /contrata/.test(s) ? 1 : /directa/.test(s) && !/indirecta/.test(s) ? 0 : -1;
  };
  const [obra, equipo] = [t(`J${F.modalidad}`), t(`J${F.modalidad + 2}`)];
  const elegida = modalidadDe(obra) >= 0 ? modalidadDe(obra) : modalidadDe(equipo);
  p.modalidad = [0, 1, 2, 3, 4].map((k) => k === elegida);
  if (modalidadDe(equipo) >= 0 && modalidadDe(equipo) !== elegida) avisos.push({ numeral: '9', donde: 'modalidad', texto: `Se marcó la modalidad de la infraestructura (${obra}). La ficha pone otra para el equipamiento: ${equipo}.` });
  p.fuente = FUENTES.map((x) => x === norma(t(F.fuente)));
  p.argumentos = dt(F.argumentos);
  p.atributos = (F.beneficios ? R(...F.beneficios) : []).map((r) => t(`D${r}`)).filter(Boolean);
  return p;
};

// ---------------------------------------------------------------- Formato 6A (ficha técnica general simplificada)
const PERIODO_6A = { meses: 'Mes', bimestres: 'Bimestre', trimestres: 'Trimestre', cuatrimestres: 'Cuatrimestre', semestres: 'Semestre', anos: 'Año' };

/** Coordenadas escritas en una sola celda: «-12.86, -72.69», «12°51'58" S 72°41'36" O» o ya en UTM. */
export function coordenadas(texto) {
  const s = String(texto ?? '');
  const gms = [...s.matchAll(/(\d+(?:[.,]\d+)?)\s*[°º](?:\s*(\d+(?:[.,]\d+)?)\s*['’′](?:\s*(\d+(?:[.,]\d+)?)\s*(?:["”″]|''))?)?/g)].map((m) => -[1, 2, 3].reduce((a, i) => a + Number(String(m[i] ?? 0).replace(',', '.')) / 60 ** (i - 1), 0));
  const xs = gms.length === 2 ? gms : (s.match(/-?\d+(?:[.,]\d+)?/g) ?? []).map((x) => Number(x.replace(',', '.')));
  const [este, norte] = [xs.find((x) => x >= 100000 && x < 1000000), xs.find((x) => x >= 7900000 && x <= 10000000)];
  if (este && norte) return { este, norte };
  return xs.length === 2 ? aUtm(xs[0], xs[1]) : undefined;
}

function leerGeneralSimplificada(L) {
  const [UP, BR, SO, GE] = ['UNIDAD PRODUCTORA', 'BRECHA DE SERVICIO', 'SOSTENIBILIDAD', 'GESTIÓN'];
  // Una fórmula que apunta a una celda vacía da 0: no es un texto.
  const t = (h, c) => {
    const v = L.val(h, c);
    return v === 0 || v === '0' ? undefined : v;
  };
  const dt = (h, c) => L.dato(h, c, t(h, c));
  const d = (c) => dt(DG, c);
  const avisos = [];
  const p = {
    documento: 'Ficha técnica simplificada',
    donde: {
      activo: (a) => `${CT}, celda E${a.fila}`,
      acciones: `${CT}, 8.01`,
      fechas: `${GE}, 11.01`,
      cronograma: `${CT}, 8.04`,
      metas: `${CT}, 8.05`,
      aporte: `${CT}, 8.04 (celdas C165 y C167)`,
      criterios: `${ES}, 9.01`,
      modalidad: `${GE}, 11.02`,
      fuente: `${GE}, 11.03`,
      localizacion: `${UP}, 3.03`,
      utm: `${UP}, 3.03, columna O`,
      capacidad: `${BR}, 6.03`,
      ambito: 'AREA DE ESTUDIO, 2.02',
    },
    avisos,
    uf: ['R9', 'R11', 'R13', 'R15'].map(d), funcion: d('G21'), division: d('G23'), grupo: d('G25'), sector: d('G27'), tipologia: d('G29'), naturaleza: d('B36'),
    objeto: d('M43'), objetoNombre: d('J36'), localizacionTexto: localizacionTexto(L, 'Q36'),
  };
  // «… en el mercado San Isidro» + «distrito de Santa Ana»: falta la palabra que los une.
  const lugar = norma(p.localizacionTexto.v);
  const une = /^(distrito|departamento|centro poblado|caserio|anexo|sector|barrio|asentamiento)\b/.test(lugar) ? 'del ' : /^(provincia|ciudad|localidad|comunidad|region|urbanizacion)\b/.test(lugar) ? 'de la ' : '';
  if (une) p.localizacionTexto.v = une + p.localizacionTexto.v;

  // Un servicio con hasta tres indicadores y una sola contribución, que va en la unidad del servicio (instructivo, 1.04).
  const contribucion = d('M52');
  const filas = [47, 48, 49].filter((r) => t(DG, `B${r}`));
  p.servicios = (filas.length ? filas : [47]).map((r, i) => ({ servicio: d('M43'), indicador: d(`B${r}`), um: d(`M${r}`), espacio: d(`Q${r}`), anio: d(`U${r}`), valor: L.dato(DG, `Y${r}`, enPorcentaje(L.val(DG, `Y${r}`), t(DG, `B${r}`))), contribucion: i ? undefined : contribucion }));

  const codigos = String(t(UP, 'J7') ?? '').split(/[,;\n]/).map((x) => x.trim()).filter(Boolean);
  p.up = { nombre: dt(UP, 'F5'), codigo: { v: codigos[0] }, codigos };
  const zonas = new Set();
  p.localizacion = R(14, 19).filter((r) => ['C', 'F', 'I', 'L'].some((x) => t(UP, `${x}${r}`))).map((r) => {
    const escrita = t(UP, `O${r}`);
    const c = coordenadas(escrita);
    if (c?.zona) zonas.add(c.zona);
    if (escrita && !c) avisos.push({ numeral: '1.5', donde: 'utm', texto: `La ficha escribe las coordenadas así: «${escrita}». No se pudieron pasar a UTM: complétalas a mano.` });
    return { lugar: ['C', 'F', 'I', 'L'].map((x) => t(UP, `${x}${r}`)), utm: c && `${c.este}; ${c.norte}`, utmIlegible: escrita && !c };
  });
  if (zonas.size) p.notaUtm = `Las coordenadas geográficas de la ficha se convirtieron a UTM (WGS84, zona ${[...zonas].join(' y ')} sur).`;
  p.ambito = lugares(L, 'AREA DE ESTUDIO', R(25, 34), ['C', 'G', 'K', 'O']);

  // El valor del objetivo repite el del indicador de brecha: es el punto de partida, no la meta.
  p.objetivo = { texto: dt(PO, 'B45'), indicador: dt(PO, 'F45'), um: dt(PO, 'M45'), meta: null, fuente: null };
  const hoy = L.num(PO, 'N45');
  if (hoy !== undefined && p.objetivo.indicador.v) avisos.push({ numeral: '2.1', donde: 'meta', texto: `La ficha repite en el objetivo el valor actual del indicador (${hoy}): es el punto de partida, no la meta. Escribe el valor que se quiere alcanzar.` });
  p.beneficiarios = { total: { v: undefined } };

  // Oferta y demanda, una fila por servicio.
  const anios = (r) => cols('F', 'O').map((c) => L.num(BR, `${c}${r}`));
  const servicios = R(0, 5)
    .map((i) => {
      const de = (c) => [15, 29, 43].map((r) => t(BR, `${c}${r + i}`)).find((v) => v !== undefined);
      return { i, servicio: de('B'), um: de('E'), demanda: anios(15 + i), oferta: anios(29 + i), brecha: anios(43 + i) };
    })
    .filter((s) => s.servicio || [...s.demanda, ...s.oferta].some((v) => v !== undefined));
  p.capacidad = servicios.map((s) => ({ servicio: s.servicio, um: s.um, actual: undefined, optimizada: { v: s.oferta[0], donde: `${BR}, celda F${29 + s.i}` } }));
  const mas = numero(contribucion.v);
  // La contribución es la capacidad con proyecto menos la optimizada; con varios servicios no se sabe cuánto toca a cada uno.
  if (servicios.length === 1 && servicios[0].oferta[0] !== undefined && mas !== undefined) p.capacidad[0].conProyecto = servicios[0].oferta[0] + mas;
  if (servicios.some((s) => s.oferta[0] !== undefined)) p.notaCapacidad = 'La capacidad optimizada es la oferta optimizada del año 1 (6.03). La ficha no pide la capacidad actual.';
  const unidades = new Set(servicios.map((s) => norma(s.um)));
  p.servicios[0].umContribucion = unidades.size === 1 ? String(servicios[0].um ?? '').toLowerCase() : '';
  p.brecha = servicios.map((s) => ({
    servicio: s.servicio,
    um: s.um,
    donde: `${BR}, 6.02 y 6.03`,
    anios: s.demanda.map((n, j) => (n !== undefined && s.oferta[j] !== undefined ? s.oferta[j] - n : undefined)),
  }));
  if (!p.brecha.length) p.brecha = [{ anios: [], donde: `${BR}, 6.02 y 6.03` }];
  p.notaBrecha = 'La ficha resta la oferta de la demanda; aquí va al revés, oferta menos demanda, y lo que falta sale en negativo.';
  const H = 'HORIZONTE DE EVALUACIÓN';
  p.horizonte = { total: { v: L.num(H, 'H7') > 0 && L.num(H, 'H10') > 0 ? L.num(H, 'H12') : undefined, donde: `${H}, 5.01` }, funcionamiento: L.num(H, 'H10') };

  // Costos: cada acción ya trae gastos generales, utilidad e IGV. Las tres tablas (8.01, 8.04 y 8.05) siguen el mismo orden.
  const grupos = [[10, 11, 20], [21, 22, 27], [28, 29, 32], [33, 34, 37], [38, 39, 42], [43, 44, 47]];
  // Las fechas van por etapa: la ficha no las relaciona con cada acción de 8.01.
  const etapa = (...filas) => filas.map((r) => [L.val(GE, `F${r}`), L.val(GE, `G${r}`)]).find((x) => x.some((v) => v !== undefined)) ?? [];
  const [et, eje] = [etapa(15, 9), etapa(29, 23)];
  const fechas = [et[0], et[1], eje[0], eje[1]];
  const montos = (r, a, b) => cols(a, b).map((c) => L.num(CT, `${c}${r}`) ?? 0);
  const acciones = [];
  const metas = [];
  let k = -1;
  for (const [titulo, a, b] of grupos)
    for (const r of R(a, b)) {
      k += 1;
      const [riesgo, enMetas] = [titulo === 43, 176 + k];
      const costo = L.num(CT, `N${r}`) ?? 0;
      const crono = montos(r + 100, 'I', 'T');
      if (!t(CT, `B${r}`) && !(costo > 0) && !crono.some((x) => x > 0)) continue;
      const factor = t(CT, `G${r}`);
      acciones.push({
        fila: r,
        componente: riesgo ? RIESGOS : t(CT, `B${titulo}`),
        accion: t(CT, `B${r}`),
        activo: t(CT, `E${r}`),
        factor,
        fisica: { um: t(CT, `I${r}`), cantidad: L.num(CT, `J${r}`) },
        dimension: { um: t(CT, `K${r}`), cantidad: L.num(CT, `L${r}`) },
        costoDirecto: costo,
        costo,
        fechas,
        riesgo,
        cronograma: { factor, montos: crono },
      });
      const fisico = montos(enMetas, 'J', 'U');
      if (t(CT, `H${enMetas}`) && fisico.some((x) => x > 0)) metas.push({ factor, um: t(CT, `H${enMetas}`), montos: fisico, costo });
    }
  const sinCosto = acciones.filter((x) => !(x.costo > 0));
  if (sinCosto.length) avisos.push({ numeral: '5.1', donde: 'acciones', texto: `En la ficha no tienen costo: ${sinCosto.map((x) => x.accion ?? `la fila ${x.fila}`).join('; ')}.` });
  if (acciones.length && fechas.some((x) => x !== undefined)) p.notaFechas = 'Las fechas son las de la etapa (expediente técnico y ejecución) en el plan de implementación de la ficha (11.01), iguales para todas las acciones: ajústalas si alguna empieza o termina en otro momento.';
  // El formato pide una fila por factor: en la unidad de su acción más costosa se suman las que usan la misma.
  const porFactor = new Map();
  for (const x of [...metas].sort((x, y) => y.costo - x.costo)) {
    const y = porFactor.get(norma(x.factor));
    if (!y) porFactor.set(norma(x.factor), { factor: x.factor, um: x.um, montos: [...x.montos] });
    else if (norma(y.um) === norma(x.um)) x.montos.forEach((n, j) => (y.montos[j] += n));
  }
  p.notaMetas = 'Las metas físicas salen del cuadro 8.05 de la ficha. Cada factor va en la unidad de su acción más costosa y suma solo las acciones que usan esa unidad.';

  // «Otros (línea de base, etc.)» no tiene fila en el formato: va con la gestión, para que el total sea el de la ficha.
  const otros = R(58, 61).map((r) => L.dato(CT, `E${r}`));
  const otrosCronograma = R(152, 155).map((r) => montos(r, 'D', 'O'));
  const lineaBase = L.num(CT, 'E62');
  if (lineaBase > 0) {
    otros[0] = { v: (numero(otros[0].v) ?? 0) + lineaBase };
    montos(156, 'D', 'O').forEach((n, j) => (otrosCronograma[0][j] += n));
    p.notaOtros = `La gestión del proyecto incluye los S/ ${lineaBase.toLocaleString('en-US').replace(/,/g, ' ')} que la ficha pone en «Otros (línea de base, etc.)», porque el formato no tiene esa fila.`;
  }
  const [si, no] = [L.si(CT, 'C165'), L.si(CT, 'C167')];
  const tipo = L.val(CT, 'F103');
  p.costos = {
    acciones,
    conIndirectosDeLaFicha: true,
    otros,
    otrosCronograma,
    metas: [...porFactor.values()].map((x) => ({ ...x, total: x.montos.reduce((a, b) => a + b, 0) })),
    total: L.num(CT, 'E66'),
    totalCronograma: L.num(CT, 'P158'),
    inicioEjecucion: dt(CT, 'F102'),
    tipoPeriodo: L.dato(CT, 'F103', PERIODO_6A[norma(tipo)] ?? tipo),
    periodos: dt(CT, 'F104'),
    aporte: L.num(CT, 'H165'),
    marcaAporte: si && !no,
    respondeSinAporte: no && !si,
    inicioOperacion: dt(CT, 'G84'),
    funcionamiento: dt(CT, 'G85'),
    // Sin proyecto: operación y mantenimiento; con proyecto: operación y mantenimiento.
    oym: R(91, 94).map((r) => ({ donde: `${CT}, fila ${r}`, montos: cols('F', 'O').map((c) => L.num(CT, `${c}${r}`)) })),
  };

  p.alternativas = R(0, 2).map((i) => ({ ...dt(PO, `B${99 + 3 * i}`), criterios: R(9, 15).map((r) => L.num(ES, `${'FGH'[i]}${r}`)), acciones: [], redactada: true }));
  p.costoEficacia = p.alternativas[0].criterios[0] === undefined && p.alternativas[0].criterios.slice(3).some((n) => n !== undefined);

  p.sostenibilidad = sostenibilidad(L, R(7, 10)).map((x, i) => ({ ...x, v: x.v && t(SO, `K${7 + i}`) ? `${String(x.v).replace(/\.$/, '')} (fuente: ${t(SO, `K${7 + i}`)})` : x.v }));
  p.operador = dt(SO, 'G7');
  const riesgos = R(18, 25).map((r) => ({ tipo: t(SO, `B${r}`) ?? '', nombre: t(SO, `E${r}`) ?? t(SO, `B${r}`), probabilidad: t(SO, `H${r}`), impacto: t(SO, `J${r}`), medidas: [t(SO, `L${r}`)].filter(Boolean) })).filter((x) => x.nombre);
  p.peligros = soloNaturales(riesgos, avisos);
  if (p.peligros.length) avisos.push({ numeral: '8.2', donde: 'costoRiesgos', texto: `La ficha no da el nivel de cada peligro, sino su probabilidad y su impacto. Con eso pon bajo, medio o alto: ${p.peligros.map((x) => `${x.nombre} (probabilidad ${norma(x.probabilidad) || 'sin llenar'}, impacto ${norma(x.impacto) || 'sin llenar'})`).join('; ')}.` });
  else if (acciones.some((x) => x.riesgo && x.costo > 0)) avisos.push({ numeral: '8.2', donde: 'costoRiesgos', texto: 'La ficha tiene en 8.01 medidas de reducción del riesgo o de mitigación ambiental con costo, pero ninguno de sus riesgos (10.02) es de desastres ni de cambio climático. Llena el peligro que reducen o quita este costo.' });
  p.notaRiesgos = 'El costo suma todas las medidas del último grupo de 8.01, que junta la reducción del riesgo y la mitigación ambiental: quita las que sean solo ambientales.';

  // La ficha las lista en otro orden que el 7A: directa, contrata, APP, núcleo ejecutor, obras por impuestos.
  const mod = R(48, 52).map((r) => L.si(GE, `G${r}`));
  p.modalidad = [mod[0], mod[1], mod[2], mod[4], mod[3]];
  p.fuente = R(58, 62).map((r) => L.si(GE, `G${r}`));
  p.atributos = String(t('CONCLUSIONES', 'B6') ?? '').split('\n').map((x) => x.trim()).filter(Boolean);
  return p;
}

const FICHAS = {
  'fte-riego': leerRiego,
  'fte-adp': leerAgropecuaria,
  'fte-ebr': leerEducacion,
  'fte-salud': leerSalud(FILAS_SALUD['fte-salud']),
  'fte-salud-mental': leerSalud(FILAS_SALUD['fte-salud-mental']),
  'ftg-6a': leerGeneralSimplificada,
};

/** Tipos de ficha de los que se puede generar el 7A. */
export const fichasCon7A = () => Object.keys(FICHAS);
/** El proyecto de una ficha llena. @param {string} plantilla id de su plantilla; `libro` abierto con abrirLibro */
export const leerProyecto = (plantilla, libro) => FICHAS[plantilla](lectorDe(libro));
