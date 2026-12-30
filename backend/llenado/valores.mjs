// Validación y normalización de valores propuestos para un campo, según su regla del formato
// (lista desplegable, regla numérica o fecha). Todo en código: la IA propone, aquí se decide si sirve.
import { leerInicio } from './cronograma.mjs';

const sinTildes = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '');
export const clave = (v) => sinTildes(String(v ?? '')).toLowerCase().replace(/\s+/g, ' ').trim();

// Siglas de uso común en las fichas de inversión pública (MEF, Invierte.pe): se distinguen por mayúsculas, para
// no confundir «ES» con «es» ni «ET» con «et».
const SIGLAS = [
  [/\bE\.?T\.?(?=[\s,.;:)|]|$)/g, 'expediente técnico'],
  [/\bP\.?I\.?(?=[\s,.;:)|]|$)/g, 'proyecto de inversión'],
  [/\bO\s*(?:&|y)\s*M\b/g, 'operación y mantenimiento'],
  [/\bI\.\s?E\.|\bIIEE\b|\bIE\b/g, 'institución educativa'],
  [/\bE\.\s?S\.|\bEESS\b|\bES\b/g, 'establecimiento de salud'],
  [/\bUF\b/g, 'unidad formuladora'],
  [/\bUEI\b/g, 'unidad ejecutora de inversiones'],
  [/\bUPSS\b/g, 'unidad productora de servicios de salud'],
  [/\bSS\.\s?HH\.?|\bSSHH\b/g, 'servicios higiénicos'],
];
/** «Contratación del ET» → «Contratación del expediente técnico»: para comparar una cita con el rótulo de un campo. */
export const sinSiglas = (t) => SIGLAS.reduce((s, [re, largo]) => s.replace(re, largo), String(t ?? ''));

/** "4,850.00 m2" → 4850 ; "0,38" → 0.38 ; 12 → 12. Devuelve null si no hay número. */
export function aNumero(v) {
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  const m = String(v ?? '').match(/-?\d[\d.,\s]*/);
  if (!m) return null;
  let s = m[0].replace(/\s/g, '');
  const coma = s.lastIndexOf(',');
  const punto = s.lastIndexOf('.');
  if (coma >= 0 && punto >= 0) {
    // El último separador es el decimal.
    s = coma > punto ? s.replace(/\./g, '').replace(',', '.') : s.replace(/,/g, '');
  } else if (coma >= 0) {
    s = /^-?\d{1,3}(,\d{3})+$/.test(s) ? s.replace(/,/g, '') : s.replace(',', '.');
  } else if (/^-?\d{1,3}(\.\d{3}){2,}$/.test(s)) {
    s = s.replace(/\./g, '');
  }
  const n = Number(s.replace(/[.,]$/, ''));
  return Number.isFinite(n) ? n : null;
}

/** ¿La cita trae este mismo número seguido de "%"? ("tasa: -0,42 % anual" con n = -0.42) */
function conSignoPorcentaje(n, cita) {
  for (const m of String(cita ?? '').matchAll(/-?\d[\d.,\s]*?\s*%/g)) {
    const x = aNumero(m[0]);
    if (x !== null && Math.abs(Math.abs(x) - Math.abs(n)) < 1e-9) return true;
  }
  return false;
}

/** "Número entero entre 2018 y 2050" → { entero, min, max, minEstricto, maxEstricto } */
function reglaNumero(detalle = '') {
  const r = { entero: /entero/i.test(detalle), min: -Infinity, max: Infinity, minEstricto: false };
  let m;
  if ((m = detalle.match(/entre\s+(-?[\d.]+)\s+y\s+(-?[\d.]+)/i))) {
    r.min = Number(m[1]);
    r.max = Number(m[2]);
  } else if ((m = detalle.match(/(≥|>|≤|<|=)\s*(-?[\d.]+)/))) {
    const n = Number(m[2]);
    if (m[1] === '≥') r.min = n;
    if (m[1] === '>') (r.min = n), (r.minEstricto = true);
    if (m[1] === '≤') r.max = n;
    if (m[1] === '<') r.max = n - 1e-9;
    if (m[1] === '=') r.min = r.max = n;
  }
  return r;
}

const DUDA =
  /\bno se (?:la |lo |le )?(?:identifica|indica|precisa|especifica|menciona|declara|dice|señala|confirma)\b[^.;]{0,40}\b(?:expresamente|explícitamente|explicitamente)\b|\b(?:no|ni) (?:la |lo |le )?(?:identifica|indica|precisa|declara|dice|señala|confirma)\b[^.;]{0,30}\b(?:expresamente|explícitamente|explicitamente)\b|\bse infiere\b|\binferid[oa]s?\b|\bse deduce\b|\bdeducid[oa]s?\b|\bse asume\b|\basumiendo\b|\bse supone\b|\bsuponiendo\b|\bprobablemente\b|\bposiblemente\b|\baparentemente\b|\bse omite\s*\.?\s*$|\bno (?:aparece|está|esta|figura|se encuentra)\b[^.;]{0,30}\b(?:entre|en) (?:las |la |los )?(?:opciones|lista|valores permitidos)\b|\bopci[oó]n m[aá]s (?:cercana|parecida|similar|pr[oó]xima|aproximada)\b/i;

/**
 * ¿La nota de la IA dice que el valor no está explícito en el documento (lo dedujo, lo supone, «no se
 * identifica expresamente como…»), que el campo se omite o que lo que dice el documento no está entre las
 * opciones de la lista (y eligió otra, «la más cercana»)? Entonces no es un dato del documento: no se propone
 * y el campo queda como faltante, para que lo decida quien llena.
 */
export function notaDudosa(nota, campo = null) {
  // Una causa directa que la ficha ya trae escrita (la única opción) se marca cuando el documento reconoce una de sus
  // causas indirectas: que la nota lo explique así no es una duda.
  const fija = campo?.validacion?.tipo === 'lista' && campo.validacion.valores?.length === 1;
  const texto = fija ? String(nota ?? '').replace(/\b(?:se )?(?:deduc|infer|infier)\w+ (?:de|por|a partir de) (?:las? )?causas? indirectas?\b[^.;]*/gi, '') : String(nota ?? '');
  // «Se asume el mismo orden que en 2.1.5» habla de la fila en que va, no del valor.
  return DUDA.test(texto.replace(/\bse asum(?:e|ió) (?:que es |que sigue )?(?:el|en el) mismo orden\b[^.;]*/gi, '')
      // «Se asume 2025 como año -1» dice a qué columna va el año del cuadro, no de dónde sale el valor.
      .replace(/\bse asum(?:e|ió) (?:que )?(?:el (?:año )?)?20\d\d (?:como|es|corresponde a) (?:el )?(?:últim[oa] año[^.;()-]{0,20}\(?\s*)?(?:año\s*)?[-–−]\s?\d\b[^.;]*/gi, '')
      // «Se asume que es la 1.ª meta de infraestructura», «se asume el orden del cuadro»: la fila en que va, no el valor.
      .replace(/\bse asum(?:e|ió) (?:(?:que (?:es|corresponde a|va en) |como )(?:la |el )?(?:(?:\d+\s?[.º°ª]*|primer[ao]?|segund[ao]|tercer[ao]?|cuart[ao]|quint[ao]|últim[ao]) )?(?:fila|meta|acción|obra|medida)\b|(?:que )?el orden (?:de|del|en)\b)[^.;]*/gi, '')
      // «Se asume que los bimestres 1 a 4 son los periodos 1 a 4» dice a qué columna del cronograma va cada uno.
      .replace(/\b(?:se asum(?:e|ió)|supon\w+)(?: que)? (?:cada|el|los)\s+(?:mes(?:es)?|bimestres?|trimestres?|semestres?|años?|periodos?)\b[^.;]*\bperiodos?\b[^.;]*/gi, ''));
}

/**
 * Respuesta Sí / No que la nota de la IA da al revés que el valor («el documento responde No…, por lo que el valor
 * es No», y puso «Sí»): vale la de la nota, que es la que explica. null si la nota no la dice o dice lo mismo.
 */
export function respuestaDeLaNota(campo, valor, nota) {
  const v = campo?.validacion;
  if (v?.tipo !== 'lista' || v.valores.length !== 2) return null;
  const m = /\b(?:el valor|la respuesta)(?: correct[oa])? es «?(s[ií]|no)»?(?=\s*(?:[.,;)]|$))/i.exec(String(nota ?? ''));
  if (!m) return null;
  const dicha = v.valores.find((x) => clave(x) === clave(m[1]));
  const otra = v.valores.find((x) => clave(x) === (clave(m[1]) === 'no' ? 'si' : 'no'));
  return dicha !== undefined && otra !== undefined && clave(valor) === clave(otra) ? dicha : null;
}

/**
 * Un «No» (o «-») que la nota de la IA explica por lo que el documento no nombra («no se nombra una tercera
 * institución intervenida», «solo se menciona la I.E. N° 16327»): lo dedujo de una ausencia y no es un dato. Si
 * el documento no lo dice, la casilla queda vacía (como faltante) en vez de responder «No». Solo las respuestas
 * negativas: una altitud con la nota «no se indica altitud diferenciada por nivel» sí es un dato.
 */
const POR_AUSENCIA =
  /\b(?:no|solo|sólo|únicamente|unicamente) se (?:la |lo |le |los |las )?(?:nombra|menciona|indica|cita|registra|lista|enumera|describe|señala|identifica)n?\b/i;
export function negativoPorAusencia(valor, nota) {
  return /^(?:no|-)$/i.test(String(valor ?? '').trim()) && POR_AUSENCIA.test(String(nota ?? ''));
}

/**
 * Un 0 que la IA puso donde el cuadro del documento trae una raya («–», «—», «-») en lugar de un número: el
 * documento no da ese dato y la celda queda vacía (escribir 0 sería inventarlo). No aplica si la cita trae un cero
 * escrito («0», «0.00», «0 %») o lo dice con palabras («cero», «ninguno», «no hay»): ahí el cero sí es el dato.
 */
const RAYA_SOLA = /^[–—-]{1,3}$/;
const CERO_EN_PALABRAS = /\b(?:cero|ningun[oa]?s?|nul[oa]s?|no\s+(?:hay|existen?|cuentan?|tienen?|aplica|corresponde))\b/i;
export function ceroPorRaya(valor, cita) {
  if (typeof valor !== 'number' && !/^\s*-?[\d.,\s]+%?\s*$/.test(String(valor ?? ''))) return false;
  if (aNumero(valor) !== 0) return false;
  const t = String(cita ?? '');
  if (CERO_EN_PALABRAS.test(t) || /\bsin\s+[a-záéíóúñ]/i.test(t)) return false;
  const cifras = t.match(/\d[\d.,]*/g) ?? [];
  if (cifras.some((n) => aNumero(n) === 0)) return false;
  // Con una raya en la cita, el cero salió de la raya. Sin raya, si la cita es un renglón de cifras (dos o más) y
  // ninguna es cero («Mano de obra semicalificada | personal | 2 | 1 900 | 12», recortada antes de las rayas), el
  // cero tampoco está escrito: no hay de dónde sale.
  return t.split(/[\s|]+/).some((x) => RAYA_SOLA.test(x)) || cifras.length >= 2;
}

// Valor que dice que el documento no trae el dato («No especificada», «Sin información», «No se indica en el
// documento», «S/D», «Por designar»): no es un dato. La IA lo escribe a veces para no dejar vacía una columna. Lo mismo una
// «cita» que solo dice que el dato no se menciona.
const SIN_DATO =
  /^(?:no\s+(?:se\s+)?(?:especific|indic|precis|consign|mencion|detall|identific|encuentr)\w*|sin\s+(?:datos?|informacion|especificar|precisar|indicar)\b|(?:datos?|informacion)\s+no\s+disponible|no\s+(?:hay|existe|tiene|figura)\s+(?:datos?|informacion)\b|no\s+disponible|(?:aun\s+|todavia\s+)?no\s+(?:tiene|cuenta\s+con|posee)\s+(?:un\s+|ningun\s+)?codigo|s\s*\/\s*d|n\s*\/\s*d|desconocid[oa]|no\s+determinad[oa]|(?:(?:cargo|puesto|plaza|nombre|responsable|titular|funcionari[oa]|encargad[oa]|profesional|persona|dato)\s+)?(?:aun\s+|todavia\s+)?(?:por\s+(?:designar|definir|determinar|precisar|confirmar|establecer|asignar|nombrar|cubrir)(?:se)?|pendiente\s+de\s+(?:designa|defini|nombra|asigna)\w*)\s*\.?$)(?:\b|$)/;
// «(cargo por designar)», «[por definir]»: entre paréntesis o comillas dice lo mismo.
export const sinDato = (t) => typeof t === 'string' && t.trim().length <= 120 && SIN_DATO.test(clave(t).replace(/^[(\[«"'“\s]+|[)\]»"'”\s]+$/g, ''));

/**
 * La IA a veces parte una palabra al copiarla («Puesto de Salud Lic líconga» por «Liclíconga»). Dos palabras del
 * valor que en el documento van juntas, como una sola palabra, y separadas en ninguna parte, se escriben como en
 * el documento. Sin el texto del documento (una imagen) no se toca.
 */
let normalizado = { texto: null, plano: '', palabras: new Set() };
const LETRAS = /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+$/;
export function comoEnDocumento(valor, texto) {
  if (typeof valor !== 'string' || !texto || !/\S \S/.test(valor)) return valor;
  if (normalizado.texto !== texto) {
    const plano = ` ${clave(texto).replace(/[^a-z0-9ñ]+/g, ' ')} `;
    normalizado = { texto, plano, palabras: new Set(plano.split(' ').filter((w) => w.length >= 6)) };
  }
  const { plano: doc, palabras } = normalizado;
  const partes = valor.split(/( +)/);
  for (let i = 0; i + 2 < partes.length; i += 2) {
    const [a, b] = [partes[i], partes[i + 2]];
    if (!LETRAS.test(a) || !LETRAS.test(b)) continue;
    const junta = clave(a + b);
    if (!palabras.has(junta) || doc.includes(` ${clave(a)} ${clave(b)} `)) continue;
    partes.splice(i, 3, a + b);
    i -= 2;
  }
  return partes.join('');
}

/**
 * Un campo «a precios sociales» con un valor de un documento que no habla de precios sociales (ni de factores de
 * corrección, ni de precios de cuenta): el monto es a precios de mercado y es de otro campo («Costo anual de
 * operación y mantenimiento incremental: S/ 1 082 190» no es el costo de O&M a precios sociales). De una imagen,
 * sin texto, se mira lo que la IA dijo del documento (su resumen), la cita y la nota.
 */
const PIDE_SOCIAL = /precios? social/;
const HABLA_SOCIAL = /precios?\s+social|costos?\s+social|factor(?:es)?\s+de\s+correcci|precios?\s+de\s+cuenta|valor(?:es)?\s+social/;
export function socialSinRespaldo(campo, { texto = null, resumen = '', cita = '', nota = '' } = {}) {
  if (!PIDE_SOCIAL.test(clave([campo?.etiqueta, campo?.fila_texto, campo?.columna].filter(Boolean).join(' ')))) return false;
  return !HABLA_SOCIAL.test(clave(texto ?? [resumen, cita, nota].join(' ')));
}

/**
 * ¿Un código (cifras con ceros a la izquierda, como un RENIPRESS «00006092» o un código modular) que no está
 * en su cita? La IA lo tomó de otra línea: «el C.S. referirá a su vez a la zona sanitaria» no dice qué
 * establecimiento va en esa fila. Vale también escrito sin los ceros («RENIPRESS 6092»), y en un cuadro, si la
 * cita es un tramo de celdas de una fila del documento que trae el código en otra celda («Puesto de Salud
 * Matibamba | I-1 | 21.4 | 75» de «5 | 00004499 | Puesto de Salud Matibamba | I-1 | 21.4 | 75»). Sin el texto
 * (una imagen), un tramo de celdas no se puede comprobar y se deja pasar. Una cita recortada («…») no cuenta.
 */
const celdasDe = (t) => String(t).split(/\s*\|\s*|\t/).map((x) => clave(x)).filter(Boolean);
export function codigoSinCita(valor, cita, texto = null) {
  const v = String(valor ?? '').trim();
  const c = String(cita ?? '').trim();
  if (!/^0\d{5,}$/.test(v) || !c.length || /…$|\.\.\.$/.test(c) || c.replace(/\D/g, '').includes(v)) return false;
  if (new RegExp(`(?<!\\d)${v.replace(/^0+/, '')}(?!\\d)`).test(c)) return false;
  const deCita = celdasDe(c);
  if (deCita.length < 2) return true;
  if (!texto) return false;
  for (const l of String(texto).split(/\r?\n/)) {
    if (!l.includes(v)) continue;
    const fila = celdasDe(l);
    if (fila.length < 3 || !fila.includes(v)) continue;
    for (let k = 0; k + deCita.length <= fila.length; k++)
      if (deCita.every((x, n) => fila[k + n] === x || (n === deCita.length - 1 && fila[k + n].startsWith(x)))) return false;
  }
  return true;
}

// Cantidad con su unidad en una columna que ya la dice («N° Meses»): «10 años (120 meses)» → 120. Solo si el
// texto da un único número con esa unidad.
const UNIDAD_DE_COLUMNA = /^(?:n°|nº|nro\.?|numero de|cantidad de)\s*(mes|ano|dia|semana|trimestre|semestre|hora)(?:es|s)?\b/;
export function cantidadEnUnidad(campo, valor) {
  if (typeof valor !== 'string' || campo.validacion) return null;
  const u = UNIDAD_DE_COLUMNA.exec(clave(String(campo.columna ?? '').split(' · ').pop()));
  if (!u) return null;
  const re = new RegExp(`(\\d+(?:[.,]\\d+)?)\\s*${u[1]}(?:es|s)?\\b`, 'g');
  const numeros = [...new Set([...clave(valor).matchAll(re)].map((m) => m[1].replace(',', '.')))];
  return numeros.length === 1 ? Number(numeros[0]) : null;
}

const COLUMNA_DE_CANTIDAD = /^(cantidad|cant\.?|n°|nº|nro\.?|numero de\b|monto|costo|precio|importe)/;

/**
 * Lo que sigue al rótulo de la fila en la cita, cuando la IA copió solo el rótulo («Aprendizaje infantil (cuidado y
 * juego)» de «Aprendizaje infantil (cuidado y juego) Las sesiones de juego se hacen por turnos»). null si no es el caso.
 */
export function textoTrasRotulo(campo, valor, cita, texto = null) {
  if (campo.validacion || typeof valor !== 'string' || /\d/.test(valor)) return null;
  const v = palabrasDe(valor);
  if (!v || ![campo.etiqueta, campo.fila_texto].filter(Boolean).some((t) => palabrasDe(String(t).split(' · ')[0]) === v)) return null;
  const c = String(cita ?? '').trim();
  if (!c.toLowerCase().startsWith(valor.trim().toLowerCase())) return null;
  const resto = c.slice(valor.trim().length).replace(/^[\s|:;,.\t–—-]+/, '').trim();
  if (resto.length < 20) return null;
  // La cita va cortada a 90 caracteres: la celda entera está en el documento.
  const igual = (t) => t.replace(/\s+/g, ' ').toLowerCase();
  const comienzo = igual(resto.replace(/(?:…|\.\.\.)$/, '').trim());
  const celda = String(texto ?? '').split(/\r?\n|\t|\s\|\s/).map((x) => x.trim()).find((x) => igual(x).startsWith(comienzo));
  return celda ?? (/(?:…|\.\.\.)$/.test(resto) ? null : resto);
}

/**
 * ¿El valor es el rótulo de su propia fila («Consultorio» en la cantidad de consultorios, «Exclusivo» en
 * «Funcional con» de un ambiente exclusivo) o un texto sin números en una columna de cantidad? La IA copia a
 * veces el rótulo en vez del dato. Un campo con lista no pasa por aquí: su lista decide.
 */
export function esRotulo(campo, valor) {
  if (typeof valor !== 'string' || /\d/.test(valor)) return false;
  const v = clave(valor);
  if (!v) return false;
  const rotulos = [campo.etiqueta, campo.fila_texto].filter(Boolean).map((t) => clave(String(t).split(' · ')[0]));
  if (rotulos.includes(v)) return true;
  return COLUMNA_DE_CANTIDAD.test(clave(String(campo.columna ?? '').split(' · ').pop()));
}

/**
 * Opción de la lista de un campo que el documento dice entera, cuando la IA la copió a medias: el PDF parte la
 * línea («… RESOLUCIÓN ADMINISTRATIVA DE» / «TRANSFERENCIA (Acuerdo…») y la IA copia la primera parte, con «…»
 * o sin él. Si lo copiado es el comienzo de opciones de la lista y, juntando las líneas del documento, lo sigue
 * una sola de ellas entera, es esa. null si no hay texto, si lo copiado ya es una opción o si no se sabe cuál.
 */
export function opcionDelTexto(campo, valor, texto) {
  const v = campo?.validacion;
  if (v?.tipo !== 'lista' || !texto || typeof valor !== 'string') return null;
  const p = clave(valor.trim().replace(/\s*(?:…|\.\.\.)$/, ''));
  if (p.length < 10 || v.valores.some((x) => clave(x) === p)) return null;
  const empiezan = v.valores.filter((x) => clave(x).startsWith(p));
  if (!empiezan.length) return null;
  const corrido = clave(String(texto).replace(/\s*\r?\n\s*/g, ' '));
  const dichas = new Set();
  for (let i = corrido.indexOf(p); i >= 0; i = corrido.indexOf(p, i + 1)) {
    const sigue = corrido.slice(i, i + p.length + 400);
    for (const x of empiezan) {
      const k = clave(x);
      // La opción entera, y que no siga una palabra pegada («TRANSFERENCIAS»).
      if (sigue.startsWith(k) && !/^[a-z0-9ñ]/.test(sigue.slice(k.length))) dichas.add(x);
    }
  }
  // Si el documento dice más de una y una es el comienzo de la otra («… DE TRANSFERENCIA» y «… DE
  // TRANSFERENCIA DE DOMINIO»), vale la más larga; si dice dos distintas, no se sabe cuál.
  const lista = [...dichas].sort((a, b) => b.length - a.length);
  if (!lista.length) return null;
  return lista.slice(1).every((x) => clave(lista[0]).startsWith(clave(x))) ? lista[0] : null;
}

/** Lista larga por su clave (sin tildes ni mayúsculas): «Elías Soplín Vargas» → «Elías Soplin Vargas». Sin las que se confunden. */
export function opcionesPorClave(valores) {
  const m = new Map();
  for (const x of valores) m.set(clave(x), m.has(clave(x)) && m.get(clave(x)) !== x ? null : x);
  return m;
}

// «Distrito de San Sebastián, provincia de Cusco» → «san sebastian cusco»: los nombres, sin lo que los une.
const soloNombres = (t) =>
  clave(t)
    .replace(/[^a-z0-9]+/g, ' ')
    .replace(/\b(?:distrito|provincia|departamento|region|de|del)\b/g, ' ')
    .replace(/\bnasca\b/g, 'nazca') // el catálogo del INEI y los documentos los escriben distinto
    .replace(/\becharati\b/g, 'echarate')
    .replace(/\s+/g, ' ')
    .trim();

/**
 * Catálogo de códigos con sus nombres («080105 | San Sebastian | Cusco | Cusco»): el formato guarda el código, pero
 * los documentos traen los nombres. Vale el código o sus nombres juntos, en cualquiera de los dos sentidos.
 */
export function codigosPorNombre(filas) {
  const m = new Map();
  for (const f of filas) {
    const [codigo, ...nombres] = f.split('|').map((x) => x.trim());
    const n = nombres.map(soloNombres);
    for (const k of [codigo, n.join(' '), [...n].reverse().join(' ')]) m.set(k, m.has(k) && m.get(k)?.codigo !== codigo ? null : { codigo, nombre: n[0] });
  }
  return m;
}

/** ¿La cita nombra lo que significa el código? «…en la localidad de San Antonio, distrito de San Sebastián» y 080105. */
export function citaNombraCodigo(campo, valor, cita) {
  const nombre = campo?.validacion?.tipo === 'catalogo' ? campo.validacion.opciones?.get(String(valor ?? '').trim())?.nombre : null;
  return !!nombre && ` ${soloNombres(cita)} `.includes(` ${nombre} `);
}

// Texto de una opción para compararla sin signos. «Concejo» y «consejo» se escriben uno por otro en los documentos.
const palabrasDe = (t) =>
  clave(t)
    .replace(/[^a-z0-9ñ]+/g, ' ')
    .trim()
    .replace(/\bconcejo/g, 'consejo');
const NEGACION = /^(?:no|sin|ni|nunca|tampoco)$/;

/**
 * Opción de una lista de frases largas que la IA escribió a su manera: marcó con «X» la única que hay, la cortó
 * (en el índice va recortada) o la copió sin alguna frase intermedia. Vale solo si lleva a una sola opción y lo que
 * falta no es una negación. null si no se sabe cuál es.
 */
export function opcionAbreviada(valores, valor) {
  const k = palabrasDe(String(valor).replace(/\s*(?:…|\.\.\.)$/, ''));
  if (!k) return null;
  if (valores.length === 1 && /^(?:x|si|marcado|verdadero|true)$/.test(k) && palabrasDe(valores[0]).length >= 20) return valores[0];
  const opciones = valores.map((x) => ({ x, o: palabrasDe(x) }));
  // Solo el código con que empieza («Acción 1.1.1»).
  if (/^[a-zñ]* ?\d+(?: \d+)+$/.test(k)) {
    const suyas = opciones.filter(({ o }) => o.startsWith(`${k} `));
    return suyas.length === 1 ? suyas[0].x : null;
  }
  if (k.length < 20) return null;
  const empiezan = opciones.filter(({ o }) => o.startsWith(k));
  if (empiezan.length) return empiezan.length === 1 ? empiezan[0].x : null;
  // La IA ve las opciones largas cortadas a 60 caracteres y a veces las termina a su manera: decide el comienzo.
  const comun = (a, b) => {
    let i = 0;
    while (i < a.length && a[i] === b[i]) i++;
    return i;
  };
  const mismas = opciones.filter(({ o }) => comun(o, k) >= 54);
  if (mismas.length === 1) {
    // Lo que difiere, de los dos lados, no lleva una negación («no se puede optimizar» / «se puede optimizar»).
    const i = comun(mismas[0].o, k);
    if (![mismas[0].o, k].some((t) => t.slice(i).split(' ').some((p) => NEGACION.test(p)))) return mismas[0].x;
  }
  const mias = k.split(' ');
  if (mias.length < 8) return null;
  const caben = opciones.filter(({ o }) => {
    let i = 0;
    let saltada = false;
    for (const p of o.split(' ')) {
      if (p === mias[i]) i++;
      else if (NEGACION.test(p)) saltada = true;
    }
    return i === mias.length && !saltada;
  });
  return caben.length === 1 ? caben[0].x : null;
}

/**
 * Respuesta Sí / No que contradice al renglón citado («Alejado de botaderos y otros peligros | No», y puso «Sí»): vale la
 * del renglón, si pregunta lo mismo que el campo: comparten dos palabras, ninguno de los dos está en negativo y la nota
 * no explica el cambio. null si no es el caso.
 */
export function respuestaDeLaCita(campo, valor, cita, nota = '') {
  const v = campo.validacion;
  if (v?.tipo !== 'lista' || v.valores?.length !== 2 || String(nota ?? '').trim()) return null;
  if (!v.valores.every((x) => /^(?:si|no)$/.test(clave(x)))) return null;
  const celdas = celdasDe(String(cita ?? '')).filter(Boolean);
  if (celdas.length !== 2 || !/^(?:si|no)$/.test(clave(celdas[1])) || clave(celdas[1]) === clave(valor)) return null;
  // «(Sí/No)», «que no puedan ser mitigados» y «no mitigables» no ponen la pregunta en negativo.
  const de = (t) => palabrasDe(String(t).replace(/\(\s*s[ií]\s*\/\s*no\s*\)/gi, '').replace(/\bque no\b.*$|\bno \w+[ai]bles?\b/gi, '')).split(' ');
  const [suya, fila] = [de(campo.etiqueta ?? ''), de(celdas[0])];
  if ([suya, fila].some((ps) => ps.some((p) => NEGACION.test(p) || p === 'ningun' || p === 'ninguna'))) return null;
  if (fila.filter((p) => p.length >= 5 && suya.includes(p)).length < 2) return null;
  return v.valores.find((x) => clave(x) === clave(celdas[1])) ?? null;
}

/** Primera línea del texto (o dos seguidas, si el nombre está partido) que nombra lo que significa el código. */
export function lineaQueNombra(campo, valor, texto) {
  const l = String(texto ?? '').split(/\r?\n/).map((x) => x.trim()).filter(Boolean);
  return l.find((x) => citaNombraCodigo(campo, valor, x) || x.includes(String(valor))) ?? l.map((x, i) => `${x} ${l[i + 1] ?? ''}`).find((x) => citaNombraCodigo(campo, valor, x)) ?? null;
}

/**
 * Ajusta un valor a la regla del campo.
 * @returns {{ ok: true, valor: string|number } | { ok: false, motivo: string }}
 */
export function validar(campo, valor, cita = '') {
  if (valor === null || valor === undefined || String(valor).trim() === '') return { ok: false, motivo: 'vacío' };
  if (sinDato(String(valor))) return { ok: false, motivo: 'dice que el documento no trae el dato' };
  // Una raya sola en un texto libre es la celda vacía de un cuadro, no un dato. En una lista «-» puede ser una opción.
  if (!campo.validacion && /^[-–—_.\s]+$/.test(String(valor))) return { ok: false, motivo: 'una raya: el cuadro no trae el dato' };
  if (sinDato(cita)) return { ok: false, motivo: 'la cita dice que el dato no se menciona' };
  const v = campo.validacion;
  if (v?.tipo !== 'lista' && esRotulo(campo, valor)) return { ok: false, motivo: 'es el rótulo de la fila o un texto en una columna de cantidad, no un dato' };
  if (v?.tipo === 'lista') {
    // Casilla (lista VERDADERO / FALSO): la IA a veces devuelve el booleano de JSON (true / false).
    const logico = typeof valor === 'boolean' ? valor : /^(true|false)$/i.test(String(valor).trim()) ? /^true$/i.test(String(valor).trim()) : null;
    if (logico !== null) {
      const casilla = v.valores.find((x) => clave(x) === clave(logico ? 'VERDADERO' : 'FALSO'));
      if (casilla !== undefined) return { ok: true, valor: casilla };
    }
    const k = clave(valor);
    const exacto = v.valores.find((x) => clave(x) === k);
    if (exacto !== undefined) return { ok: true, valor: exacto };
    // «0.5» por la opción «0.50»: Excel guarda el factor sin el cero final. Vale si una sola opción es ese número.
    if (/^-?\d+(?:[.,]\d+)?$/.test(k)) {
      const n = aNumero(valor);
      const mismas = v.valores.filter((x) => /^-?\d+(?:[.,]\d+)?$/.test(clave(x)) && aNumero(x) === n);
      if (n !== null && mismas.length === 1) return { ok: true, valor: mismas[0] };
    }
    // "Si" por "Sí", "X" marcado como "x", "(1) Pozo propio" escrito como "Pozo propio"…
    const parecido = v.valores.filter((x) => clave(x).replace(/^\(\w+\)\s*/, '') === k.replace(/^\(\w+\)\s*/, ''));
    if (parecido.length === 1) return { ok: true, valor: parecido[0] };
    // «No.» por «No»: hay formatos con punto final en unas listas y en otras no.
    const sinPunto = (x) => clave(x).replace(/[\s.;:,]+$/, '');
    const sinSuPunto = sinPunto(valor) ? v.valores.filter((x) => sinPunto(x) === sinPunto(valor)) : [];
    if (sinSuPunto.length === 1) return { ok: true, valor: sinSuPunto[0] };
    // Opción larga copiada del índice, donde va recortada con "…" (ver regla() en esquema.mjs): vale si
    // solo una opción empieza así.
    const recorte = /^(.*?)\s*(?:…|\.\.\.)$/.exec(String(valor).trim());
    if (recorte && recorte[1].length >= 10) {
      const p = clave(recorte[1]);
      const empiezan = v.valores.filter((x) => clave(x).startsWith(p));
      if (empiezan.length === 1) return { ok: true, valor: empiezan[0] };
    }
    // Dos opciones, una la negación de la otra («Se incluye en el PI» / «No se incluye en el PI»), y un Sí o un No.
    if (v.valores.length === 2 && /^(?:si|no)$/.test(k)) {
      const [negada, otra] = [v.valores.find((x) => /^no\s/.test(clave(x))), v.valores.find((x) => !/^no\b/.test(clave(x)))];
      if (negada !== undefined && otra !== undefined && clave(negada) === `no ${clave(otra)}`) return { ok: true, valor: k === 'no' ? negada : otra };
    }
    const abreviada = opcionAbreviada(v.valores, valor);
    if (abreviada !== null) return { ok: true, valor: abreviada };
    return { ok: false, motivo: `no está en la lista (${v.valores.slice(0, 6).join(' | ')})` };
  }
  if (v?.tipo === 'numero') {
    const n = aNumero(valor);
    if (n === null) return { ok: false, motivo: 'no es un número' };
    // Monto que el documento da como porcentaje ("GG 10 %"): se guarda "10 %" y la propuesta lo convierte
    // en monto con la celda base de la ficha (ver enMonto en propuesta.mjs).
    if (campo.porcentajeDe && (/%/.test(String(valor)) || conSignoPorcentaje(n, cita))) {
      return n >= 0 && n <= 100 ? { ok: true, valor: `${n} %` } : { ok: false, motivo: 'porcentaje fuera de rango' };
    }
    const r = reglaNumero(v.detalle);
    if (r.entero && !Number.isInteger(n)) return { ok: false, motivo: `debe ser entero (${v.detalle})` };
    if (n < r.min || (r.minEstricto && n === r.min) || n > r.max) return { ok: false, motivo: `fuera de rango (${v.detalle})` };
    // Celda con formato de porcentaje: se guarda la fracción ("0.85 %" → 0.0085). Sin el signo, un número
    // mayor que 10 también es un porcentaje ("85" → 0.85); uno menor ya es la fracción o un índice ("1.12").
    // La IA a veces da el número sin el signo aunque el documento lo traiga ("-0,42 %" → -0.42): vale la cita.
    if (v.porcentaje && (/%/.test(String(valor)) || Math.abs(n) > 10 || conSignoPorcentaje(n, cita)))
      return { ok: true, valor: Math.round(n * 1e6) / 1e8 };
    return { ok: true, valor: n };
  }
  if (v?.tipo === 'fecha') {
    const f = fechaTexto(valor);
    return f ? { ok: true, valor: f } : { ok: false, motivo: 'no es una fecha completa (dd/mm/aaaa)' };
  }
  if (v?.tipo === 'catalogo') {
    const texto = String(valor).trim();
    const fila = v.opciones?.get(texto) ?? v.opciones?.get(soloNombres(texto));
    return fila ? { ok: true, valor: fila.codigo } : { ok: false, motivo: 'no está en el catálogo (va el código de 6 dígitos o «distrito, provincia, departamento»)' };
  }
  const deLista = v?.opciones?.get(clave(valor));
  if (deLista) return { ok: true, valor: deLista };
  const enUnidad = cantidadEnUnidad(campo, valor);
  if (enUnidad !== null) return { ok: true, valor: enUnidad };
  const texto = String(valor).trim();
  // Columna de códigos de acción («código, ej. «a 1.1»»): «Ninguna» escrita ahí cuenta como una acción más y corre las siguientes.
  if (/código, ej\. «a \d/.test(campo.columna ?? '') && !/^a\s*\d+\.\d/i.test(texto)) return { ok: false, motivo: 'no es el código de una acción («a 1.1»)' };
  return { ok: true, valor: typeof valor === 'number' ? valor : texto.slice(0, 2000) };
}

/**
 * "5/8/2026", "05-08-2026" o "2026-08-05" → "05/08/2026" (se teclea así y Calc la guarda como fecha).
 * Si el documento solo da mes y año ("mayo de 2027"), se usa el día 1 del mes.
 */
function fechaTexto(v) {
  const s = String(v).trim();
  let m = /^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$/.exec(s);
  let d, mes, a;
  if (m) [, d, mes, a] = m;
  else if ((m = /^(\d{4})-(\d{1,2})-(\d{1,2})/.exec(s))) [, a, mes, d] = m;
  else {
    const mesAnio = leerInicio(s);
    if (!mesAnio) return null;
    [d, mes, a] = [1, mesAnio.mes, mesAnio.anio];
  }
  const f = new Date(Date.UTC(+a, +mes - 1, +d));
  if (f.getUTCMonth() !== +mes - 1 || f.getUTCDate() !== +d) return null;
  return `${String(d).padStart(2, '0')}/${String(mes).padStart(2, '0')}/${a}`;
}

/** "05/08/2026" o "2026-08-05" → número de serie de fecha de Excel (Calc guarda así las fechas). */
function serieFecha(v) {
  let m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(String(v).trim());
  let d, mes, a;
  if (m) [, d, mes, a] = m;
  else if ((m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(v).trim()))) [, a, mes, d] = m;
  else return null;
  return (Date.UTC(+a, +mes - 1, +d) - Date.UTC(1899, 11, 30)) / 86_400_000;
}

/** "12 %" → 12; null si no es un porcentaje solo. */
function porcentaje(v) {
  const m = /^\s*(-?\d[\d.,]*)\s*%\s*$/.exec(String(v));
  return m ? aNumero(m[1]) : null;
}

/** ¿Dos valores ya validados dicen lo mismo? */
export function iguales(a, b) {
  // Una fecha tecleada como texto queda guardada como número de serie.
  if (typeof a === 'number' && typeof b === 'string' && serieFecha(b) === a) return true;
  if (typeof b === 'number' && typeof a === 'string' && serieFecha(a) === b) return true;
  // Un porcentaje tecleado («12 %») queda guardado como fracción (0.12) con formato %.
  const pb = typeof a === 'number' && typeof b === 'string' ? porcentaje(b) : null;
  const pa = typeof b === 'number' && typeof a === 'string' ? porcentaje(a) : null;
  if (pb !== null && Math.abs(a - pb / 100) < 1e-9) return true;
  if (pa !== null && Math.abs(b - pa / 100) < 1e-9) return true;
  if (typeof a === 'number' || typeof b === 'number') {
    const x = aNumero(a);
    const y = aNumero(b);
    if (x !== null && y !== null) return Math.abs(x - y) < 1e-6;
    // 2 frente a «Dos carriles».
    return (cantidadEnLetras(a) || cantidadEnLetras(b)) && casiIgual(String(a), String(b));
  }
  return clave(a) === clave(b) || casiIgual(a, b);
}

const EN_LETRAS = { un: 1, uno: 1, una: 1, dos: 2, tres: 3, cuatro: 4, cinco: 5, seis: 6, siete: 7, ocho: 8, nueve: 9, diez: 10, once: 11, doce: 12 };
const PALABRA_NUMERO = new RegExp(`^\\s*(${Object.keys(EN_LETRAS).join('|')})\\b`, 'i');
/** «Dos carriles» → «2 carriles»: la cantidad con letras al inicio de un texto sin cifras, en cifras. Si no, igual. */
export function enCifras(v) {
  const t = String(v ?? '');
  if (/\d/.test(t)) return t;
  const m = PALABRA_NUMERO.exec(sinTildes(t));
  return m ? `${EN_LETRAS[m[1].toLowerCase()]}${t.slice(m[0].length)}` : t;
}
/** ¿Es una cantidad escrita con letras («Dos carriles»), sin cifras? */
export const cantidadEnLetras = (v) => typeof v === 'string' && enCifras(v) !== v;

/**
 * Textos que dicen lo mismo con otra forma, para no proponer reemplazar una celda por una variante sin
 * cambio real: solo difieren en la puntuación final ("…a 1,40 m" / "…a 1,40 m."), o uno es solo la cifra
 * del otro con su unidad o rótulo ("186.40" / "186.40 m", "2105.40" / "Área: 2105.40 m²").
 */
function casiIgual(a, b) {
  // Mismas cifras con otro formato (2,105.40 / 2105.40) y unidades m² / m2 cuentan como iguales. Los
  // códigos con ceros a la izquierda (00004500) se comparan tal cual.
  const cifras = (v) =>
    clave(v)
      .replace(/²/g, '2')
      .replace(/³/g, '3')
      .replace(/-?\d[\d.,]*\d|\d/g, (n) => (/^-?0\d/.test(n) ? n : String(aNumero(n) ?? n)));
  const sinCola = (v) => cifras(v).replace(/[\s.,;:]+$/, '');
  if (sinCola(a) === sinCola(b)) return true;
  const cifra = (x, y0) => {
    if (!/^-?\d[\d.,\s]*$/.test(String(x).trim())) return false;
    // «Dos carriles» frente a «2»: una cantidad escrita con letras cuenta como su cifra (solo si no trae cifras).
    const y = enCifras(y0);
    const nums = String(y).match(/-?\d[\d.,]*\d|\d/g) ?? [];
    const resto = String(y).replace(/-?\d[\d.,]*\d|\d/g, '').replace(/[\s.,;:]/g, '');
    const n = aNumero(x);
    return nums.length === 1 && n !== null && aNumero(nums[0]) === n && resto.length > 0 && resto.length <= 12;
  };
  return cifra(a, b) || cifra(b, a);
}
