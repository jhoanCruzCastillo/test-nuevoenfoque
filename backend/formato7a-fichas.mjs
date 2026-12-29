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

function institucional(L) {
  const d = (c) => L.dato(DG, c);
  return { uf: ['R17', 'R19', 'R21', 'R23'].map(d), funcion: d('G29'), division: d('G31'), grupo: d('G33'), sector: d('G35'), tipologia: d('G37'), naturaleza: d('B44') };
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

const FICHAS = { 'fte-riego': leerRiego, 'fte-adp': leerAgropecuaria };

/** Tipos de ficha de los que se puede generar el 7A. */
export const fichasCon7A = () => Object.keys(FICHAS);
/** El proyecto de una ficha llena. @param {string} plantilla id de su plantilla; `libro` abierto con abrirLibro */
export const leerProyecto = (plantilla, libro) => FICHAS[plantilla](lectorDe(libro));
