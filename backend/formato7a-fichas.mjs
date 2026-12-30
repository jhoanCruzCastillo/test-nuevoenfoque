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

const FICHAS = { 'fte-riego': leerRiego, 'fte-adp': leerAgropecuaria, 'fte-ebr': leerEducacion };

/** Tipos de ficha de los que se puede generar el 7A. */
export const fichasCon7A = () => Object.keys(FICHAS);
/** El proyecto de una ficha llena. @param {string} plantilla id de su plantilla; `libro` abierto con abrirLibro */
export const leerProyecto = (plantilla, libro) => FICHAS[plantilla](lectorDe(libro));
