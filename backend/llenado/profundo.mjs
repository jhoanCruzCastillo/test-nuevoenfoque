// Análisis profundo de la ficha: además de lo del análisis general (observaciones y guías), la IA
//   1. determina el ALCANCE del proyecto con sus archivos (p. ej. qué niveles educativos interviene) y la
//      plataforma deduce, sin IA, qué partes de la ficha no le aplican y qué marca de la ficha lo contradice;
//   2. da un VEREDICTO: si la ficha está lista o qué falta, con las observaciones verificadas, lo que la ficha
//      tiene escrito, lo que dicen los archivos, el instructivo y los documentos oficiales (MEF y sector).
//
// El alcance se declara por tipo de ficha en plantilla.json → "profundo" (el código no sabe de ninguna ficha):
//   "profundo": {
//     "identidad": [{ "celda": "C13", "nombre": "Nombre del proyecto" }, …]   lo que identifica al proyecto
//     "alcance": [{
//       "id": "servicios", "numeral": "4.1", "pregunta": "¿Qué … interviene ESTE proyecto?", "pista"?: "…",
//       "opciones": [{ "id": "inicial", "nombre": "Educación Inicial", "celda": "K70", "marca": "X",
//                      "numerales": ["14.2.1"], "reglas": ["benef-inicial"] }, …]
//     }],
//     (una opción que se marca en cualquiera de varias filas —la lista «objeto de intervención», una por fila—
//     trae "celdas": ["N32:N35"] en vez de "celda": cuenta si alguna tiene la marca, y se marca en la primera vacía)
//     "comprobar": ["…"]   qué debe verificar además el veredicto en este formato (coherencia entre numerales)
//     "consulta": "…"   qué buscar en la biblioteca para el veredicto (criterios de contenido y de viabilidad)
//   }
// Una opción que el proyecto NO interviene deja fuera sus "numerales" (falta llenar) y sus "reglas" (avisos de
// la revisión); si la ficha la tiene marcada, eso es una observación de alcance («quita la marca»), y al revés.
//
// Sin falsos positivos: una respuesta de alcance vale solo si trae una cita que está de verdad en el archivo
// que nombra (o en los datos que se leyeron de él); si no, queda «sin datos» y no se deja fuera nada. Lo que la
// IA sugiere que no aplica (fuera del alcance declarado) es solo una sugerencia: decide el usuario.
import crypto from 'node:crypto';
import fsp from 'node:fs/promises';
import { instruccionesSistema } from '../ia.mjs';
import { jsonDe } from './extractor.mjs';
import { expandir } from './revision.mjs';
import { clave } from './valores.mjs';

const ESFUERZO = 'medium'; // el profundo razona más que el general (y cuesta más)
const MAX_INICIO = 1800; // caracteres del comienzo de cada archivo que ve la IA para el alcance
const MAX_CAMPOS_FICHA = 260;
const MAX_POR_NUMERAL = 6;
const MAX_HALLAZGOS = 8;
const MAX_CELDAS = 6; // celdas de la ficha que se citan en un hallazgo
const MAX_ARCHIVOS = 4; // archivos del usuario que se citan en un hallazgo

const vacio = (v) => v === null || v === undefined || String(v).trim() === '';
const corto = (s, n) => {
  const t = String(s ?? '').replace(/\s+/g, ' ').trim();
  return t.length > n ? `${t.slice(0, n - 1)}…` : t;
};
const mostrar = (v) => (vacio(v) ? 'vacía' : typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 2 }) : `«${corto(v, 90)}»`);
/** Texto comparable: sin tildes, minúsculas, espacios simples (para verificar citas). */
const normal = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[«»"“”'‘’]/g, '')
    .replace(/\s+/g, ' ')
    .trim();

export const configProfundo = (plantilla) => plantilla.manifiesto.profundo ?? null;

/** ¿La celda tiene la marca de la opción? */
const marcada = (op, v) => !vacio(v) && clave(v) === clave(op.marca ?? 'X');
/** Celdas donde puede ir la marca de una opción (una, o varias filas de la misma lista). */
const celdasDe = (op) => (op.celdas ? expandir(op.celdas) : [op.celda]);
/** Celda de la marca de una opción: la que la tiene; si ninguna, la primera vacía (donde se pondría), o la primera. */
const celdaDe = (op, valor) => {
  const cs = celdasDe(op);
  return cs.find((c) => marcada(op, valor(c))) ?? cs.find((c) => vacio(valor(c))) ?? cs[0];
};

// ------------------------------------------------------------------ 1. alcance

const REGLAS_ALCANCE = [
  '',
  'TAREA DE AHORA: determinar el ALCANCE de ESTE proyecto de inversión con los archivos del usuario. No llenas la ficha: respondes qué interviene el proyecto.',
  '- Para cada opción responde "si" (los archivos dicen que este proyecto la interviene), "no" (los archivos dicen qué interviene este proyecto y esta opción no está) o "sin-datos" (no se puede saber, o los archivos se contradicen).',
  '- Cada "si" o "no" lleva "archivo" (el nombre exacto, tal como aparece en la lista) y "cita": una frase COPIADA LITERALMENTE de ese archivo (de 20 a 200 caracteres) que lo demuestre. Sin cita literal, la respuesta es "sin-datos".',
  '- Un archivo puede hablar de otros proyectos o de otras instituciones (por ejemplo, una resolución que aprueba un programa con varias inversiones, o datos de todo el distrito): solo cuenta lo que es de ESTE proyecto (su nombre, su institución, su código). Lo que la ficha tiene marcado ahora no prueba nada: pudo llenarse mal.',
  '- "motivo": una oración simple de por qué.',
  'En esta tarea respondes solo con un objeto JSON válido, sin texto antes ni después:',
  '{"alcance":[{"id":"<id de la pregunta>","resumen":"<1 oración: qué interviene el proyecto>","opciones":[{"id":"<id de la opción>","atiende":"si|no|sin-datos","archivo":"<nombre>","cita":"<frase literal>","motivo":"<por qué>"}]}]}',
].join('\n');

/** Lo que cada archivo aporta para el alcance: su resumen, su comienzo y lo que se leyó de él para las marcas. */
async function pruebasDeArchivos({ adjuntos, analizador, idExcel, celdasMarca }) {
  const out = [];
  for (const a of await adjuntos.listar(idExcel)) {
    if (a.estado !== 'listo') continue;
    let texto = '';
    const ruta = adjuntos.rutaTexto(idExcel, a);
    if (ruta) texto = await fsp.readFile(ruta, 'utf8').catch(() => '');
    const d = await analizador.datos(idExcel, a.id).catch(() => null);
    const datos = (d?.datos ?? []).filter((x) => celdasMarca.has(x.campo)).map((x) => ({ campo: x.campo, valor: x.valor, cita: x.cita ?? '' }));
    out.push({ id: a.id, nombre: a.nombre, resumen: a.analisis?.resumen ?? '', texto, datos, citas: (d?.datos ?? []).map((x) => x.cita ?? '') });
  }
  return out;
}

/** ¿La cita está de verdad en el archivo (su texto, su resumen o las citas de lo que se leyó de él)? */
function citaValida(prueba, cita) {
  const c = normal(cita);
  if (!prueba || c.length < 12) return false;
  if (normal(prueba.texto).includes(c)) return true;
  // Archivos sin texto (imágenes, escaneados): lo que se leyó de ellos con su cita.
  return prueba.citas.some((x) => {
    const n = normal(x);
    return n.length >= 12 && (n.includes(c) || c.includes(n));
  });
}

/**
 * La IA a veces copia la línea entera de la opción como id («nacional · Red vial nacional (064)»), tal como la
 * ve en las preguntas: cuenta si lo que va antes del «·» es el id de la opción, o lo de después su nombre.
 */
export function idCopiado(id, opcion) {
  const partes = String(id ?? '').split('·').map((s) => s.trim());
  if (partes.length < 2) return false;
  return clave(partes[0]) === clave(opcion.id) || clave(partes.slice(1).join(' ')) === clave(opcion.nombre);
}

/**
 * Alcance del proyecto según sus archivos (una llamada a la IA). Devuelve, por pregunta, cada opción con
 * `atiende` ('si' | 'no' | 'sin-datos'), su archivo y su cita verificada.
 */
export async function determinarAlcance({ plantilla, config, actuales, adjuntos, analizador, idExcel, proveedor, signal }) {
  const principal = plantilla.manifiesto.hojaPrincipal;
  const valor = (c) => actuales.get(principal)?.get(c);
  const celdasMarca = new Set(config.alcance.flatMap((p) => p.opciones.flatMap(celdasDe)));
  const pruebas = await pruebasDeArchivos({ adjuntos, analizador, idExcel, celdasMarca });
  if (!pruebas.length) return { alcance: [], archivos: [] };

  const identidad = (config.identidad ?? []).map((x) => `- ${x.nombre} (${x.celda}): ${mostrar(valor(x.celda))}`);
  const preguntas = config.alcance.map(
    (p) =>
      `- id: ${p.id}\n  pregunta: ${p.pregunta}${p.pista ? `\n  cuidado: ${p.pista}` : ''}\n  opciones:\n` +
      p.opciones.map((o) => `    - id: ${o.id} · ${o.nombre} (en la ficha ahora: ${marcada(o, valor(celdaDe(o, valor))) ? 'marcada' : 'sin marcar'})`).join('\n'),
  );
  const archivos = pruebas.map(
    (x) =>
      `### ${x.nombre}\nresumen: ${corto(x.resumen, 500) || '(sin resumen)'}` +
      (x.datos.length ? `\nleído para las marcas: ${x.datos.map((d) => `${d.campo}=${mostrar(d.valor)} «${corto(d.cita, 160)}»`).join(' · ')}` : '') +
      (x.texto ? `\ncomienzo del archivo:\n${x.texto.slice(0, MAX_INICIO)}` : ''),
  );
  const contexto = [
    `## Ficha\n${plantilla.manifiesto.nombre}`,
    identidad.length ? `## Lo que la ficha dice del proyecto (puede estar mal llenado)\n${identidad.join('\n')}` : '',
    `## Preguntas de alcance\n${preguntas.join('\n')}`,
    `## Archivos del usuario\n${archivos.join('\n\n')}`,
  ]
    .filter(Boolean)
    .join('\n\n');

  const texto = await proveedor.completar({
    sistema: instruccionesSistema(plantilla.instruccionesIa()) + '\n' + REGLAS_ALCANCE,
    contexto,
    mensajes: [{ rol: 'usuario', texto: 'Determina el alcance de este proyecto para cada pregunta. Responde con el JSON pedido.' }],
    segundoPlano: true,
    esfuerzo: ESFUERZO,
    signal,
  });
  const r = jsonDe(texto);
  const porNombre = new Map(pruebas.map((x) => [normal(x.nombre), x]));
  // La respuesta puede venir como lista o como objeto por id ({"tipologia": {...}}), con el id o el nombre de la
  // opción, y con «sí» acentuado: se aceptan esas formas, nunca una respuesta sin cita verificada.
  const lista = (v) =>
    Array.isArray(v) ? v : v && typeof v === 'object' ? Object.entries(v).map(([k, x]) => (x && typeof x === 'object' ? { id: k, ...x } : { id: k, atiende: x })) : [];
  const dichos = lista(r.alcance);
  const alcance = config.alcance.map((p) => {
    const dicho = dichos.find((x) => String(x?.id) === p.id) ?? dichos.find((x) => clave(x?.id) === clave(p.id));
    const dichas = lista(dicho?.opciones);
    return {
      id: p.id,
      numeral: p.numeral ?? '',
      resumen: corto(dicho?.resumen, 300),
      opciones: p.opciones.map((o) => {
        const x =
          dichas.find((y) => String(y?.id) === o.id) ??
          dichas.find((y) => [clave(o.id), clave(o.nombre)].includes(clave(y?.id)) || (y?.nombre && clave(y.nombre) === clave(o.nombre))) ??
          dichas.find((y) => idCopiado(y?.id, o));
        if (dicho && !x) console.warn(`[profundo] alcance ${p.id}.${o.id}: la respuesta no trae esa opción (${corto(JSON.stringify(dicho.opciones ?? null), 200)})`);
        const dice = clave(x?.atiende);
        let atiende = dice === 'si' || dice === 'no' ? dice : 'sin-datos';
        const prueba = porNombre.get(normal(x?.archivo));
        // Sin una cita que esté de verdad en el archivo nombrado, no se decide nada.
        if (atiende !== 'sin-datos' && !citaValida(prueba, x?.cita)) {
          console.warn(`[profundo] alcance ${p.id}.${o.id}: la cita no está en «${x?.archivo ?? '?'}», queda sin datos`);
          atiende = 'sin-datos';
        }
        return {
          id: o.id,
          nombre: o.nombre,
          atiende,
          archivo: atiende === 'sin-datos' ? null : prueba.nombre,
          adjunto: atiende === 'sin-datos' ? null : prueba.id,
          cita: atiende === 'sin-datos' ? '' : corto(x.cita, 220),
          motivo: corto(x?.motivo, 300),
        };
      }),
    };
  });
  return { alcance, archivos: pruebas.map((x) => x.id).sort() };
}

/**
 * Lo que el alcance cambia en las observaciones de ahora (sin IA, con los valores actuales de la ficha):
 *  - una observación de alcance por cada marca que contradice a los archivos (marcada y no la interviene, o
 *    sin marcar y sí la interviene);
 *  - las observaciones que no aplican al proyecto (numerales y reglas de las opciones que no interviene).
 * @returns {{ nuevas: any[], fuera: Map<string, { opcion: string, motivo: string, por: string | null }> }}
 */
export function efectosDelAlcance({ plantilla, config, alcance, actuales, obs }) {
  const principal = plantilla.manifiesto.hojaPrincipal;
  const valor = (c) => actuales.get(principal)?.get(c);
  const nuevas = [];
  const fuera = new Map();
  for (const p of config.alcance) {
    const dicho = alcance.find((x) => x.id === p.id);
    if (!dicho) continue;
    const intervenidas = dicho.opciones.filter((o) => o.atiende === 'si').map((o) => o.nombre);
    for (const o of p.opciones) {
      const d = dicho.opciones.find((x) => x.id === o.id);
      if (!d || d.atiende === 'sin-datos') continue;
      const celda = celdaDe(o, valor);
      const tiene = marcada(o, valor(celda));
      let id = null;
      if (d.atiende === 'no' && tiene) {
        id = `alcance|${p.id}|${o.id}`;
        nuevas.push({
          id,
          clase: 'alcance',
          numeral: p.numeral ?? '',
          titulo: o.nombre,
          hoja: principal,
          celda,
          rango: celda,
          mensaje:
            `La ficha marca ${o.nombre}, pero según tus archivos este proyecto ${intervenidas.length ? `interviene solo ${lista(intervenidas)}` : `no la interviene`}. ` +
            `Quita la marca: así no se te piden las partes de ${o.nombre} y el nombre del proyecto se arma bien.`,
          accion: { tipo: 'quitar', hoja: principal, celda, valor: '' },
          alcance: { opcion: o.id, archivo: d.archivo, adjunto: d.adjunto, cita: d.cita, motivo: d.motivo },
          firma: `quitar|${d.cita}`,
        });
      } else if (d.atiende === 'si' && !tiene) {
        id = `alcance|${p.id}|${o.id}`;
        nuevas.push({
          id,
          clase: 'alcance',
          numeral: p.numeral ?? '',
          titulo: o.nombre,
          hoja: principal,
          celda,
          rango: celda,
          mensaje: `Tus archivos dicen que este proyecto interviene ${o.nombre}, pero la ficha no la marca. Márcala para que se te pidan sus partes.`,
          accion: { tipo: 'marcar', hoja: principal, celda, valor: o.marca ?? 'X' },
          alcance: { opcion: o.id, archivo: d.archivo, adjunto: d.adjunto, cita: d.cita, motivo: d.motivo },
          firma: `marcar|${d.cita}`,
        });
      }
      if (d.atiende !== 'no') continue;
      // Lo que no aplica porque el proyecto no interviene esta opción.
      const numerales = new Set(o.numerales ?? []);
      const reglas = new Set(o.reglas ?? []);
      const motivo = `No aplica: este proyecto no interviene ${o.nombre}${intervenidas.length ? ` (interviene ${lista(intervenidas)})` : ''}.`;
      for (const x of obs) {
        const deNumeral = x.clase === 'falta' && [...numerales].some((n) => x.numeral === n || String(x.numeral).startsWith(`${n}.`));
        const deRegla = x.regla && reglas.has(x.regla);
        if (deNumeral || deRegla) fuera.set(x.id, { opcion: o.nombre, motivo, por: id });
      }
    }
  }
  return { nuevas, fuera };
}

/** Quita de un texto de la IA los id internos de observaciones («error|FICHA!U789|16.1|control»). */
const ID = String.raw`[a-z]+\|[^\s,;()]*?\|[^\s,;()]*?(?=\.?(?:\s|$|[,;)]))`;
const sinIds = (t) =>
  String(t ?? '')
    .replace(new RegExp(String.raw`\s*,?\s*\(?\b(?:ids?|id:)\s+${ID}(?:\s*(?:,|y)\s*${ID})*\)?`, 'gi'), '')
    .replace(new RegExp(ID, 'gi'), '')
    .replace(/\(\s*\)/g, '')
    .replace(/\s+([,.;)])/g, '$1')
    .replace(/,(\p{L})/gu, ', $1') // «,y» que dejó un id quitado (no toca los números: 3,833.80)
    .replace(/[,;]\s*([.;])/g, '$1')
    .replace(/\s{2,}/g, ' ')
    .trim();

const lista = (xs) => (xs.length <= 1 ? (xs[0] ?? '') : `${xs.slice(0, -1).join(', ')} y ${xs.at(-1)}`);

// ------------------------------------------------------------------ 2. veredicto

const REGLAS_VEREDICTO = [
  '',
  'TAREA DE AHORA: el VEREDICTO de la ficha. Le dices al formulador si su ficha está lista para presentarse o qué le falta, como lo revisaría un evaluador de la OPMI.',
  '- Tienes: las observaciones que la plataforma YA verificó en la ficha (son hechos: un error o un numeral exigido sin llenar impide que esté lista), el alcance del proyecto según sus archivos, lo que la ficha tiene escrito, lo que dicen sus archivos, el instructivo y los documentos oficiales (MEF y sector) que se te entregan.',
  '- "estado": "lista" solo si no queda nada que impida presentarla; "casi" si solo quedan detalles menores (avisos por revisar, datos por confirmar); "no-lista" si faltan numerales exigidos, hay errores o incoherencias de fondo.',
  '- "bloqueantes": lo que impide que esté lista, de lo más importante a lo menos (máximo 8). Usa el id de la observación cuando sea una de la lista.',
  '- "noAplican": observaciones de la lista que ENTERAS no corresponden a este proyecto, por su alcance o por lo que dice el instructivo. Si una parte de la observación sí aplica (por ejemplo, un numeral con partes de varios niveles y el proyecto interviene alguno), NO va aquí: dilo en los bloqueantes. Cada una lleva "completa": true (no aplica nada de ella), su motivo y su fuente (numeral del instructivo, norma, o archivo y frase). Nunca pongas algo aquí solo porque falta el dato o porque es difícil de conseguir.',
  `- "hallazgos": incoherencias de fondo que NO están ya en la lista de observaciones (máximo ${MAX_HALLAZGOS}): entre lo escrito en la ficha y los archivos, o con el instructivo y las normas. Cada uno con numeral, qué pasa, qué hacer y su fuente. Si no hay, lista vacía.`,
  '- Si se te entregan observaciones que el usuario YA APARTÓ (las marcó como solucionadas o decidió dejar la ficha como está), no cuentan como pendientes: no las pongas en bloqueantes, no las repitas como hallazgos y no las menciones en el resumen (la plataforma lo dice aparte, con su cantidad). Juzga la ficha con lo demás.',
  '- En el resumen no digas que dejas de lado observaciones ni que algo no aplica: lo que no aplica va solo en "noAplican", con su fuente.',
  '- Lo que la ficha tiene escrito se te entrega como una MUESTRA (pocos campos por numeral, sin las tablas): que un campo no aparezca ahí no prueba que esté vacío. Qué falta llenar lo dice SOLO la lista de observaciones verificadas: un campo vacío que no está en esa lista no se exige, o lo calcula el formato. No reportes por tu cuenta campos vacíos o sin marcar, salvo que el instructivo los exija y lo cites.',
  '- "bloqueantes" son observaciones de la lista (con su id). Lo que encuentres fuera de la lista va en "hallazgos", con su fuente.',
  '- Cada hallazgo dice DÓNDE: en "celdas", las celdas de la ficha donde está lo que observas (la celda como aparece en «lo que la ficha tiene escrito»; "hoja" con el nombre de la hoja, o vacía si es la hoja principal); en "archivos", los archivos del usuario en que te apoyas, con su nombre exacto de la lista, y "cita" solo si copias una frase literal de lo que se te entregó de ese archivo (si no, vacía). No pongas celdas ni archivos que no tengan que ver.',
  '- Usa solo lo que se te entrega. Nunca inventes valores, montos, normas ni numerales; si algo no se puede saber con lo entregado, dilo.',
  '- Los id van solo en el campo "id": nunca los escribas dentro de los textos (motivo, resumen, detalle); ahí nombra el numeral y la celda.',
  '- Escribe para alguien que llena la ficha por primera vez: frases cortas, sin jerga, sin Markdown.',
  'En esta tarea respondes solo con un objeto JSON válido, sin texto antes ni después:',
  '{"estado":"lista|casi|no-lista","titulo":"<frase corta>","resumen":"<2 a 4 oraciones>","bloqueantes":[{"id":"<id de observación o vacío>","numeral":"","motivo":""}],"noAplican":[{"id":"<id de observación>","completa":true,"motivo":"","fuente":""}],"hallazgos":[{"numeral":"","titulo":"","detalle":"","accion":"","fuente":"","celdas":[{"hoja":"","celda":""}],"archivos":[{"archivo":"","cita":""}]}],"recomendaciones":["<máximo 4>"]}',
].join('\n');

/**
 * Lo que la IA afirma POR SU CUENTA que está vacío o sin marcar vale solo si la revisión lo confirma: las
 * celdas que nombra son campos de ingreso exigidos y vacíos o, si no nombra celdas, su numeral tiene alguno.
 * (Un campo que el formato calcula, o de un numeral opcional, no «falta» aunque se vea vacío.)
 * @param {Map<string, string> | undefined} vacias 'hoja!celda' → numeral (de la revisión)
 */
const DICE_VACIO =
  /\b(vac[ií][oa]s?|sin (?:llenar|marcar|registrar|completar)|no (?:est[aá]n?|aparecen?|figuran?) (?:marcad|llenad|registrad|completad)\w*|faltan? (?:llenar|registrar|marcar|completar|el|la|los|las|un|una|dato|datos|marca|marcas)\b)/i;
const partesNumeral = (n) =>
  String(n ?? '')
    .split(/[,;/]|\sy\s/)
    .map((x) => x.trim())
    .filter((x) => x && !/…|\.\.\./.test(x));
const mismoNumeral = (a, b) => a === b || a.startsWith(`${b}.`) || b.startsWith(`${a}.`);
export function sostenida(texto, numeral, vacias) {
  if (!vacias || !DICE_VACIO.test(texto)) return true;
  const celdas = [...new Set([...String(texto).matchAll(/\b[A-Z]{1,3}[1-9]\d{0,3}\b(?!\.\d)/g)].map((m) => m[0]))];
  if (celdas.length) {
    const claves = [...vacias.keys()];
    return celdas.every((c) => claves.some((k) => k.endsWith(`!${c}`)));
  }
  const nums = partesNumeral(numeral);
  const secciones = [...new Set(vacias.values())];
  return nums.length > 0 && nums.some((n) => secciones.some((s) => mismoNumeral(s, n)));
}

/** Clases de observación que impiden que la ficha esté lista. */
const DURAS = new Set(['falta', 'error', 'archivo', 'alcance']);

/**
 * Veredicto de la ficha (una llamada a la IA). `pendientes`: observaciones de ahora que siguen por resolver
 * (sin las que el alcance deja fuera), con su guía si la tienen. `apartadas`: las que el usuario marcó como
 * solucionadas o decidió dejar como están (no cuentan como pendientes; el veredicto lo dice).
 */
export async function veredicto({ plantilla, esquema, config, alcance, pendientes, apartadas = [], fuera, revision, actuales, archivos, proveedor, signal, adjuntos, analizador, idExcel, reglas = '', deOrigen = '' }) {
  const principal = plantilla.manifiesto.hojaPrincipal;
  // En un Formato 7A «la ficha» es la de origen: lo que se juzga es «el formato» (ver ficha-origen.mjs).
  const [este, listo] = plantilla.manifiesto.origen ? ['El formato', 'listo'] : ['La ficha', 'lista'];
  const valor = (h, c) => actuales.get(h)?.get(c);
  const identidad = (config?.identidad ?? []).map((x) => `- ${x.nombre} (${x.celda}): ${mostrar(valor(principal, x.celda))}`);
  const alc = alcance.map(
    (p) =>
      `- ${p.resumen || p.id}: ` +
      p.opciones.map((o) => `${o.nombre} = ${{ si: 'la interviene', no: 'no la interviene', 'sin-datos': 'sin datos' }[o.atiende]}${o.cita ? ` («${corto(o.cita, 120)}», ${o.archivo})` : ''}`).join('; '),
  );
  const avance = (revision.avance ?? []).map((a) => `- ${a.id} ${corto(a.titulo, 70)}: ${a.llenos} de ${a.total} partes con datos`);
  // Lo escrito en la ficha: los campos llenos (sin las filas de las tablas de los anexos), unos pocos por
  // numeral para que se vea toda la ficha y no solo el comienzo.
  const escritos = [];
  const porNumeral = new Map();
  for (const c of esquema.porId.values()) {
    if (escritos.length >= MAX_CAMPOS_FICHA) break;
    if (!c.celda || c.virtual) continue;
    const h = c.hoja ?? esquema.hoja;
    const v = valor(h, c.celda);
    if (vacio(v)) continue;
    const n = porNumeral.get(c.seccion) ?? 0;
    if (n >= MAX_POR_NUMERAL) continue;
    porNumeral.set(c.seccion, n + 1);
    escritos.push(`${h === principal ? '' : `${h}!`}${c.celda} | ${c.seccion ?? ''} | ${corto(`${c.etiqueta ?? ''} ${c.columna ?? ''}`, 70)} | ${mostrar(v)}`);
  }
  const describir = (o) =>
    `- id: ${o.id} · ${o.porConfirmar ? 'por confirmar (tiene los valores que trae el formato)' : ({ falta: 'falta llenar', error: 'por corregir', aviso: 'por revisar', cuadre: 'no cuadra con el documento', distinto: 'no concuerda con el archivo', archivo: 'archivo sin analizar', alcance: 'marca que contradice el alcance' }[o.clase] ?? o.clase)}` +
    ` · ${o.numeral ? `numeral ${o.numeral} ` : ''}${corto(o.titulo, 90)}: ${corto(o.mensaje, 260)}` +
    (o.guia?.resumen ? `\n  guía: ${corto(o.guia.resumen, 220)}` : '');
  const consulta = config?.consulta ?? 'contenido mínimo de la ficha técnica, consistencia de la información, criterios de viabilidad y aprobación';
  const base = plantilla.contextoChat({ campoId: null, seccionId: null, pregunta: consulta });
  const contexto = [
    base.texto,
    identidad.length ? `## El proyecto según la ficha\n${identidad.join('\n')}` : '',
    deOrigen,
    alc.length ? `## Alcance del proyecto según sus archivos\n${alc.join('\n')}` : '',
    fuera.size ? `## Lo que no aplica por el alcance (ya fuera de la lista)\n${[...fuera.values()].map((x) => `- ${x.motivo}`).filter((x, i, a) => a.indexOf(x) === i).join('\n')}` : '',
    `## Avance de la ficha por numeral (partes exigidas con datos)\n${avance.join('\n') || '(sin datos)'}`,
    `## Observaciones verificadas por la plataforma, por resolver (${pendientes.length})\n${pendientes.map(describir).join('\n') || 'Ninguna.'}`,
    apartadas.length
      ? `## Observaciones que el usuario YA APARTÓ: las marcó como solucionadas o decidió dejar la ficha como está (${apartadas.length}; no cuentan como pendientes)\n` +
        apartadas.map((o) => `- ${o.numeral ? `numeral ${o.numeral} ` : ''}${corto(o.titulo, 90)}: ${corto(o.mensaje, 200)}`).join('\n')
      : '',
    `## Lo que la ficha tiene escrito (celda | numeral | qué es | valor; sin las filas de las tablas)\n${escritos.join('\n')}`,
    `## Archivos del usuario\n${archivos.map((a) => `- ${a.nombre}: ${corto(a.analisis?.resumen, 300) || '(sin resumen)'}`).join('\n') || 'Ninguno.'}`,
  ]
    .filter(Boolean)
    .join('\n\n');

  const texto = await proveedor.completar({
    sistema: [
      instruccionesSistema(plantilla.instruccionesIa()),
      REGLAS_VEREDICTO,
      reglas,
      config?.comprobar?.length ? `- Comprueba además, y reporta como hallazgo solo si de verdad no se cumple con lo que se te entrega:\n${config.comprobar.map((x) => `  · ${x}`).join('\n')}` : '',
    ]
      .filter(Boolean)
      .join('\n'),
    contexto,
    mensajes: [{ rol: 'usuario', texto: `¿${plantilla.manifiesto.origen ? 'Mi formato está listo' : 'Mi ficha está lista'} para presentarse? Dame el veredicto con el JSON pedido.` }],
    segundoPlano: true,
    esfuerzo: ESFUERZO,
    signal,
  });
  const r = jsonDe(texto);
  const ids = new Map(pendientes.map((o) => [o.id, o]));
  const textos = (xs, n) => (Array.isArray(xs) ? xs : []).filter((x) => typeof x === 'string' && x.trim()).slice(0, n).map((x) => corto(x, 300));

  const noAplican = {};
  for (const x of Array.isArray(r.noAplican) ? r.noAplican : []) {
    const o = ids.get(String(x?.id ?? ''));
    // Solo observaciones de la lista, con motivo y fuente; las de alcance y archivos no se ignoran.
    // Solo lo que no aplica entero: si una parte sí aplica, quitarla de los pendientes sería un falso positivo.
    const parcial = /\b(no exime|s[oó]lo (la|una) parte|la parte (de|referida)|en lo que (corresponde|aplica))\b/i.test(String(x?.motivo ?? ''));
    if (!o || o.clase === 'alcance' || o.clase === 'archivo' || x.completa !== true || vacio(x.motivo) || vacio(x.fuente) || parcial) {
      console.warn(`[profundo] «no aplica» sin aceptar (${!o ? 'no es de la lista' : x.completa !== true || parcial ? 'no aplica entera' : 'sin motivo o fuente'}): ${x?.id ?? '?'}`);
      continue;
    }
    noAplican[o.id] = { firma: o.firma, motivo: corto(sinIds(x.motivo), 300), fuente: corto(x.fuente, 200) };
  }
  // Lo que impide que esté lista es un hecho de la revisión: la IA no puede darla por lista si queda algo duro
  // (salvo lo que ella misma sugiere que no aplica: eso lo decide el usuario, y se dice en el resumen).
  // Un numeral que solo tiene los valores de fábrica del formato está por confirmar: no es un dato que falte.
  const duras = pendientes.filter((o) => DURAS.has(o.clase) && !o.porConfirmar && !noAplican[o.id]);
  let estado = ['lista', 'casi', 'no-lista'].includes(r.estado) ? r.estado : 'no-lista';
  if (estado === 'lista' && pendientes.some((o) => !noAplican[o.id])) estado = duras.length ? 'no-lista' : 'casi';
  if (estado === 'casi' && duras.length) estado = 'no-lista';
  // Los textos de los archivos, para comprobar las citas de los hallazgos.
  const pruebas = adjuntos && analizador ? await pruebasDeArchivos({ adjuntos, analizador, idExcel, celdasMarca: new Set() }).catch(() => []) : [];
  const porNombre = new Map(pruebas.map((x) => [normal(x.nombre), x]));
  const vacias = revision.vacias;
  const descartar = (que, x) => console.warn(`[profundo] ${que} sin respaldo en la revisión, no se muestra: ${corto(x, 140)}`);
  const hallazgos = (Array.isArray(r.hallazgos) ? r.hallazgos : [])
    .filter((x) => !vacio(x?.detalle) && !vacio(x?.fuente))
    .filter((x) => sostenida(`${x.titulo ?? ''} ${x.detalle}`, x.numeral, vacias) || descartar('hallazgo', x.detalle))
    .map((x) => ({
      numeral: corto(x.numeral, 20),
      titulo: corto(sinIds(x.titulo), 120),
      detalle: corto(sinIds(x.detalle), 400),
      accion: corto(sinIds(x.accion), 300),
      fuente: corto(x.fuente, 300),
      // Dónde: lo que nombra la IA. Las celdas se comprueban contra el esquema al mostrarlas (hallazgosComoObs);
      // los archivos, contra los del usuario, y su cita solo vale si está de verdad en el archivo.
      celdas: (Array.isArray(x.celdas) ? x.celdas : [])
        .filter((c) => c && !vacio(c.celda))
        .slice(0, MAX_CELDAS)
        .map((c) => ({ hoja: corto(c.hoja, 60), celda: corto(c.celda, 20) })),
      archivos: (Array.isArray(x.archivos) ? x.archivos : [])
        .filter((f) => f && !vacio(f.archivo))
        .slice(0, MAX_ARCHIVOS)
        .map((f) => {
          const prueba = porNombre.get(normal(f.archivo));
          const cita = prueba && !vacio(f.cita) && (citaValida(prueba, f.cita) || normal(prueba.resumen).includes(normal(f.cita))) ? corto(f.cita, 220) : '';
          return { nombre: prueba?.nombre ?? corto(f.archivo, 120), cita };
        }),
    }));
  // Bloqueantes: cada uno es una observación de la lista (por su id o por su numeral). Lo que la IA pone por
  // su cuenta pasa a ser un hallazgo (así tiene estado como las demás), si la revisión no lo desmiente.
  const deNumeral = (n) => {
    for (const t of partesNumeral(n)) {
      const o = pendientes.find((p) => p.numeral && mismoNumeral(String(p.numeral), t));
      if (o) return o;
    }
    return null;
  };
  const bloqueantes = [];
  for (const x of Array.isArray(r.bloqueantes) ? r.bloqueantes : []) {
    if (vacio(x?.motivo)) continue;
    const motivo = corto(sinIds(x.motivo), 400);
    const o = ids.get(String(x.id ?? '')) ?? deNumeral(x.numeral);
    if (o) bloqueantes.push({ id: o.id, numeral: corto(x.numeral, 20), motivo });
    else if (!sostenida(motivo, x.numeral, vacias)) descartar('bloqueante', motivo);
    else if (!hallazgos.some((h) => h.numeral === corto(x.numeral, 20)))
      hallazgos.push({ numeral: corto(x.numeral, 20), titulo: 'Señalado por la IA', detalle: motivo, accion: '', fuente: 'Veredicto de la IA con lo que la ficha tiene escrito y el instructivo' });
  }
  hallazgos.splice(MAX_HALLAZGOS);
  // Un hallazgo es algo por resolver: con hallazgos la ficha no está «lista» todavía.
  if (estado === 'lista' && hallazgos.length) estado = 'casi';

  return {
    estado,
    // Si el estado que dio la IA se corrigió con los hechos, su título ya no vale.
    // «Lista» dejando de lado lo que el usuario apartó: se dice así, con palabras de la plataforma.
    titulo:
      (estado === 'lista' && apartadas.length ? `Según lo que marcaste, ${este.toLowerCase()} estaría ${listo}` : '') ||
      (estado === r.estado && corto(r.titulo, 120)) || { lista: `${este} está ${listo}`, casi: `Falta poco para que ${este.toLowerCase()} esté ${listo}`, 'no-lista': `${este} todavía no está ${listo}` }[estado],
    // «Dejando de lado…» lo dice la plataforma con sus números, no la IA.
    resumen: corto(
      sinIds(r.resumen)
        .split(/(?<=[.!?])\s+/)
        .filter((f) => !/\bdejando de lado\b/i.test(f))
        .join(' '),
      900,
    ),
    bloqueantes: bloqueantes.slice(0, 8),
    noAplican,
    hallazgos,
    recomendaciones: textos(r.recomendaciones, 4),
    fuentes: base.fuentes?.slice(0, 5) ?? [],
    duras: duras.length,
    // Cuántas observaciones dejó de lado el usuario para este veredicto (se le dice junto al veredicto).
    apartadas: apartadas.length,
  };
}

/**
 * Dónde está un hallazgo de la IA, comprobado: las celdas de la ficha que nombra (en su lista de celdas o en
 * su texto) y los archivos del usuario que cita. Una celda vale si la hoja existe y, cuando la IA no dijo la
 * hoja, si es un campo conocido de la ficha (por su numeral se elige la hoja); un código de numeral («F2»,
 * «C2») no es una celda. Un archivo vale si es uno de los del usuario.
 */
function ubicar(h, { esquema, archivos = [] } = {}) {
  const celdas = [];
  if (esquema) {
    const principal = esquema.hoja;
    const hojas = new Map(esquema.hojas.map((x) => [normal(x), x]));
    const campos = new Map(); // celda → campos de ingreso en esa celda (uno por hoja)
    for (const c of esquema.porId.values()) {
      if (!c.celda || c.virtual) continue;
      if (!campos.has(c.celda)) campos.set(c.celda, []);
      campos.get(c.celda).push({ ...c, hoja: c.hoja ?? principal });
    }
    const nums = partesNumeral(h.numeral);
    const agregar = (hoja, celda, campo) => {
      if (celdas.length >= MAX_CELDAS || celdas.some((x) => x.hoja === hoja && x.celda === celda)) return;
      const c = campo ?? campos.get(celda)?.find((x) => x.hoja === hoja);
      celdas.push({ hoja, celda, principal: hoja === principal, rango: c?.rango ?? celda, fila: c?.fila, col: c?.col, filaFin: c?.filaFin, colFin: c?.colFin });
    };
    /** La hoja de una celda nombrada sin hoja: la de su campo (si hay varias, la del numeral o la principal). */
    const resolver = (celda) => {
      const cands = campos.get(celda) ?? [];
      if (cands.length <= 1) return cands[0] ?? null;
      return cands.find((c) => nums.some((n) => mismoNumeral(String(c.seccion ?? ''), n))) ?? cands.find((c) => c.hoja === principal) ?? null;
    };
    for (const x of Array.isArray(h.celdas) ? h.celdas : []) {
      const celda = String(x?.celda ?? '').toUpperCase().replace(/\$/g, '').split(':')[0].trim();
      if (!/^[A-Z]{1,3}[1-9]\d{0,4}$/.test(celda)) continue;
      const hoja = vacio(x.hoja) ? null : hojas.get(normal(x.hoja));
      if (hoja) agregar(hoja, celda);
      else if (vacio(x.hoja)) {
        const c = resolver(celda);
        // Sin hoja, la IA dice «la principal»; si la celda es un campo de otra hoja, vale esa.
        agregar(c?.hoja ?? principal, celda, c);
      }
    }
    const texto = `${h.titulo ?? ''} ${h.detalle ?? ''} ${h.accion ?? ''} ${h.fuente ?? ''}`;
    for (const m of texto.matchAll(/\b[A-Z]{1,3}[1-9]\d{0,3}\b(?!\.\d)/g)) {
      if (esquema.titulos?.has(m[0])) continue; // es un numeral, no una celda
      const c = resolver(m[0]);
      if (c) agregar(c.hoja, m[0], c);
    }
  }
  const citados = [];
  const texto = normal(`${h.detalle ?? ''} ${h.fuente ?? ''} ${h.accion ?? ''}`);
  const agregarArchivo = (a, cita = '') => {
    const ya = citados.find((x) => x.adjunto === a.id);
    if (ya) ya.cita ||= cita;
    else if (citados.length < MAX_ARCHIVOS) citados.push({ adjunto: a.id, nombre: a.nombre, pagina: null, cita, nota: null });
  };
  for (const f of Array.isArray(h.archivos) ? h.archivos : []) {
    const a = archivos.find((x) => normal(x.nombre) === normal(f?.nombre));
    if (a) agregarArchivo(a, f.cita ?? '');
  }
  for (const a of archivos) {
    const n = normal(a.nombre);
    const base = n.replace(/\.[a-z0-9]{2,5}$/, '');
    if (texto.includes(n) || (base.length >= 8 && texto.includes(base))) agregarArchivo(a);
  }
  return { celdas, archivos: citados };
}

/**
 * Los hallazgos del veredicto como observaciones (clase 'hallazgo'): así tienen estado como las demás (el
 * usuario las marca solucionadas) y cuentan para saber si queda algo pendiente. Van al final de la lista.
 * El id sale del numeral y el título (estable mientras la IA no los cambie); la firma, de lo que dicen.
 * Con `contexto` ({ esquema, archivos: los adjuntos del usuario }) cada una lleva dónde está: su celda en la
 * ficha (la primera es la de la observación) y los archivos que cita, para ir a ellos con un clic.
 */
export function hallazgosComoObs(hallazgos, contexto = null) {
  const vistos = new Set();
  const out = [];
  for (const h of Array.isArray(hallazgos) ? hallazgos : []) {
    let id = `hallazgo|${crypto.createHash('sha1').update(`${normal(h.numeral)}|${normal(h.titulo)}`).digest('hex').slice(0, 12)}`;
    while (vistos.has(id)) id += '+';
    vistos.add(id);
    const donde = contexto ? ubicar(h, contexto) : { celdas: [], archivos: [] };
    const c = donde.celdas[0];
    out.push({
      id,
      clase: 'hallazgo',
      numeral: h.numeral ?? '',
      titulo: h.titulo || 'Hallazgo de la IA',
      hoja: c?.hoja ?? '',
      celda: c?.celda ?? '',
      ...(c ? { rango: c.rango, fila: c.fila, col: c.col, filaFin: c.filaFin, colFin: c.colFin } : {}),
      mensaje: h.detalle,
      hallazgo: { accion: h.accion ?? '', fuente: h.fuente ?? '', celdas: donde.celdas, archivos: donde.archivos },
      firma: String(h.detalle ?? ''),
    });
  }
  return out;
}

/** Firma de las observaciones pendientes: si cambia, el veredicto es de antes de los últimos cambios. */
export const firmaDe = (pendientes) =>
  crypto
    .createHash('sha1')
    .update(
      pendientes
        .map((o) => `${o.id}=${o.firma}`)
        .sort()
        .join('\n'),
    )
    .digest('hex');
