// Propuesta de llenado: junta los datos extraídos de todos los adjuntos de un Excel, los compara con lo
// que el libro ya tiene (en todas las hojas que se llenan) y marca los conflictos. Todo en código, sin IA.
//
// Por celda: opciones (valores distintos, cada uno con sus fuentes), valor actual y estado:
//   nuevo     la celda está vacía (o con el valor de ejemplo del formato en blanco)
//   distinto  la celda ya tiene otro valor (se propone reemplazarlo, desmarcado por defecto)
// Las celdas cuyo valor actual ya coincide no se devuelven (solo se cuentan).
//
// Tablas (filas de largo variable): las filas de todos los archivos se juntan por su clave (ej. edificación
// + piso + nombre del ambiente); la n-ésima fila con la misma clave de un archivo es la misma que la n-ésima
// de otro. Una fila que ya está escrita en la hoja conserva su lugar; las nuevas ocupan las primeras filas
// libres de la tabla, en el orden en que aparecen.
import { marcasPorCodigo } from './matriz.mjs';
import { Adjuntos, VERSION_TEXTO_HOJA } from '../adjuntos.mjs';
import { MAESTRO, derivarCronograma } from './cronograma.mjs';
import { VERSION_ESQUEMA } from './esquema.mjs';
import { separarGemelos, sinMarcasDeMas } from './gemelos.mjs';
import { cadaUnoEnSuLugar } from './lugares.mjs';
import { alinearNumeradas, seguirNombres } from './numeradas.mjs';
import { accionesEnSuGrupo, activosEnSuProceso, cronogramaPorNombre, hastaElNumero, sinDeducidos, enDosCeldas, filasConCifras, montosEnSuPeriodo, sinSuNombre, ubigeosPorNombre } from './porCuadro.mjs';
import { fichaJunta, juntarRegistros, repartirPorMonto, totalDeSuRegistro } from './porMonto.mjs';
import { accionesSinRepetir, completarCronogramas, filasPorNombre } from './porNombre.mjs';
import { alternativaDe, alternativaDeLinea, alternativaDeTexto, dicenIgualParaLasDos, dicenUnaSola, filasEnLasDos, gemeloDeAlternativa, mismaLineaEnDosAlternativas, retoqueDeLaAlternativa1, sinAlternativaNegada } from './alternativas.mjs';
import { completarPorRotulo, completarRenglones, erratasConSuDato, erratasDeMas, erratasSinUbicar, listasDesdeArriba, numeroSiEs } from './renglones.mjs';
import { aNumero, cantidadEnLetras, cantidadEnUnidad, ceroPorRaya, citaNombraCodigo, clave, codigoSinCita, comoEnDocumento, esRotulo, textoTrasRotulo, iguales, negativoPorAusencia, notaDudosa, sinDato, sinSiglas, socialSinRespaldo, validar } from './valores.mjs';

// `corrige`: el archivo dice que corrige o reemplaza datos de otro (fe de erratas, adenda).
const fuenteDe = (a, d, corrige = false) => ({
  adjunto: a.id,
  nombre: a.nombre,
  pagina: d.pagina ?? null,
  cita: d.cita ?? '',
  nota: d.nota ?? null,
  ...(corrige ? { corrige: true } : {}),
  ...(a.deOrigen ? { origen: true } : {}),
  ...(d.agrupado ? { agrupado: true } : {}),
});
const corrige = (o) => (o.fuentes.some((f) => f.corrige) ? 1 : 0);
// La ficha técnica o el perfil del que sale un Formato 7A: el formato la resume, así que su dato va primero.
const deLaFicha = (o) => (o.fuentes.some((f) => f.origen) ? 1 : 0);

/**
 * ¿La opción viene de un archivo que corrige a otros y corrige ESTE dato? Una fe de erratas cambia un dato por
 * otro parecido (6,542.09 → 6,524.09; 612 840 → 648 240). Si su número no se parece a ninguno de los que dan
 * los demás archivos (menos de la mitad o más del doble), es de otro dato: el correo «usen 18 para 3 años» no
 * corrige el total de inicial (47) ni la población afectada (205). Entonces no pasa adelante.
 * Salvo que la cita lo diga («DEBE DECIR: 14 vehículos», «léase…») o que sea el mismo número con las cifras
 * cambiadas de lugar (41 → 14, el error de digitación típico), aunque no se parezca en tamaño.
 */
const DICE_QUE_CORRIGE = /\b(debe\s+decir|l[eé]ase|donde\s+dice|en\s+lugar\s+de|se\s+corrige|corregido)\b/i;
const esFecha = (v) => /^\d{1,2}\/\d{1,2}\/\d{4}$/.test(String(v ?? '').trim());
const cifras = (n) => String(Math.abs(n)).replace(/[^0-9]/g, '').replace(/^0+/, '');
const mismasCifras = (n, m) => cifras(n).length >= 2 && cifras(n) !== cifras(m) && [...cifras(n)].sort().join('') === [...cifras(m)].sort().join('');
export function corrigeAqui(o, opciones) {
  if (!corrige(o)) return 0;
  // Una fecha por otra: no se comparan como números (el 11/06 no es «menos de la mitad» del 28/05).
  if (esFecha(o.valor) && opciones.some((x) => x !== o && !corrige(x) && esFecha(x.valor))) return 1;
  const n = numeroDe(o.valor);
  if (n === null || n === 0) return 1;
  const otros = opciones.filter((x) => x !== o && !corrige(x)).map((x) => numeroDe(x.valor)).filter((m) => m !== null && m !== 0);
  if (!otros.length) return 1;
  if (o.fuentes.some((f) => f.corrige && DICE_QUE_CORRIGE.test(String(f.cita ?? '')))) return 1;
  return otros.some((m) => (n / m >= 0.5 && n / m <= 2) || mismasCifras(n, m)) ? 1 : 0;
}

function agregarOpcion(opciones, valor, fuente) {
  const igual = opciones.find((o) => iguales(o.valor, valor));
  if (!igual) return void opciones.push({ valor, fuentes: [fuente] });
  igual.fuentes.push(fuente);
  // «Dos carriles» y «2» dicen lo mismo: en la celda va la cifra.
  if (cantidadEnLetras(igual.valor) && !cantidadEnLetras(valor) && aNumero(valor) !== null) igual.valor = valor;
}

// Campo que pide un documento, y lo que identifica uno (N° 123, Nro. 4, 15/11/2025, 1190-2025).
const PIDE_DOCUMENTO = /\b(documento|acta|resolucion|oficio|informe|convenio|ordenanza|acuerdo|certificado|partida|constancia|contrato|minuta|titulo|decreto)\b/;
const IDENTIFICA_DOCUMENTO = /\bn[°º.]\s*\d|\bnro\.?\s*\d|\bn[uú]mero\s+\d|\b\d{1,2}\/\d{1,2}\/\d{2,4}\b|\b\d{1,5}-\d{4}\b/i;

const vacia = (v) => v === undefined || String(v).trim() === '' || String(v).trim() === '-';
const colNum = (letras) => [...letras].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);

// Filas equivalentes con nombres distintos: un archivo dice "Cerco con portada" y otro "Cerco perimétrico
// de albañilería con portada". Si no hay clave exacta, dos filas son la misma cuando cada parte de la clave
// coincide, o una de las dos está vacía, o las palabras de una están todas en la otra. Los números cuentan
// como palabras ("Aula 1" ≠ "Aula 2"). Se elige la más parecida y cada fila se usa una sola vez.
const VACIAS = new Set(['de', 'del', 'la', 'las', 'el', 'los', 'y', 'e', 'o', 'u', 'con', 'para', 'en', 'a', 'al', 'por', 'sin', 'un', 'una', 'unos', 'unas', 'lo']);
const palabras = (s) => new Set(clave(s).split(/[^a-z0-9ñ]+/).filter((w) => w && !VACIAS.has(w)));

/** Parecido entre dos claves (listas de partes): 0–1, o -1 si no son la misma fila. */
export function parecido(a, b) {
  let min = 1;
  for (let i = 0; i < a.length; i++) {
    const x = a[i] ?? '';
    const y = b[i] ?? '';
    if (x === y) continue;
    if (!x || !y) {
      min = Math.min(min, 0.5);
      continue;
    }
    const px = palabras(x);
    const py = palabras(y);
    if (!px.size || !py.size) return -1;
    const comunes = [...px].filter((w) => py.has(w)).length;
    const contenida = comunes === Math.min(px.size, py.size);
    const jaccard = comunes / (px.size + py.size - comunes);
    if (!contenida && jaccard < 0.6) return -1;
    min = Math.min(min, jaccard);
  }
  return min;
}

/** La candidata más parecida que no esté usada (o undefined). */
function masParecida(partes, candidatas, usadas) {
  let mejor;
  let puntaje = -1;
  for (const c of candidatas) {
    if (usadas.has(c)) continue;
    const p = parecido(partes, c.partes);
    if (p > puntaje) [mejor, puntaje] = [c, p];
  }
  return puntaje >= 0 ? mejor : undefined;
}

// Respaldo de una opción: sus fuentes, más las de las opciones de texto que dicen el mismo número
// ("325 estudiantes según SIAGIE" y "325 estudiantes matriculados en 2025" respaldan el mismo dato).
const numeroDe = (v) => {
  if (typeof v === 'number') return v;
  const m = String(v ?? '').match(/^\D{0,40}?(\d{1,3}(?:[.,\s]\d{3})+|\d+)(?:[.,]\d+)?/);
  return m ? Number(m[1].replace(/[.,\s]/g, '')) : null;
};
const GENERICAS = new Set(['para', 'como', 'segun', 'cada', 'otro', 'otros', 'otra', 'otras', 'total', 'numero', 'valor', 'cantidad', 'marcar', 'indicar', 'especificar']);

/**
 * Palabras con que la ficha nombra el campo: las del rótulo de su fila (o, si no tiene, de su columna), sin
 * las genéricas. «Ejecución del proyecto · ALTERNATIVA 1 · N° Meses» → [ejecucion, proyecto].
 */
/**
 * Subtablas de un numeral (campos con "grupo": H2 tiene una por UPSS). Si un archivo llena una subtabla
 * casi solo con las mismas líneas (cita y página) que usó en otra del mismo numeral, es la evaluación de
 * un elemento copiada en otros: se queda la subtabla donde el archivo puso más datos (a igual cantidad,
 * la primera del formato). Devuelve los índices de los datos que no se proponen.
 */
export function copiasEntreGrupos(esquema, datos, texto = null) {
  // Un documento con un cuadro por subtabla repite los rótulos en cada uno: si la línea está en el texto tantas
  // veces como subtablas la usan, cada una tiene la suya y no es una copia.
  const veces = new Map(); // rótulo → líneas del texto que empiezan con él
  for (const l of texto ? String(texto).split(/\r?\n/) : []) {
    const r = clave(l.split(/\t|\||;/).map((x) => x.trim()).find((x) => (x.match(/[a-záéíóúñ]/gi) ?? []).length >= 4) ?? '');
    if (r) veces.set(r, (veces.get(r) ?? 0) + 1);
  }
  // La línea se reconoce por su rótulo (la primera celda con texto): la IA cita la misma fila de formas
  // distintas en cada llamada («Confort | X | |», «Confort | Bajo | X»).
  // Una cita solo de números («1 | 0 | 0 | 0 | 0 | 0 | 1») no dice qué línea es: dos filas distintas pueden
  // traer los mismos números. No cuenta como línea repetida.
  const rotuloDeCita = (cita) => {
    const celdas = String(cita ?? '').split(/\t|\||;/).map((x) => x.trim()).filter(Boolean);
    const rotulo = celdas.find((x) => (x.match(/[a-záéíóúñ]/gi) ?? []).length >= 4);
    return rotulo ? clave(rotulo) : null;
  };
  const porSeccion = new Map(); // sección → subtabla → { grupo, lineas, indices, orden }
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d.campo);
    if (!c?.grupo) return;
    if (!porSeccion.has(c.seccion)) porSeccion.set(c.seccion, new Map());
    const k = `${c.grupo}|${c.grupoCelda ?? ''}`;
    const g = porSeccion.get(c.seccion).get(k) ?? { grupo: c.grupo, lineas: new Set(), indices: [], orden: Infinity };
    const rotulo = rotuloDeCita(d.cita);
    if (rotulo) g.lineas.add(`${d.pagina ?? ''}|${rotulo}`);
    g.indices.push(i);
    g.orden = Math.min(g.orden, (c.fila ?? 0) * 1000 + (c.col ?? 0));
    porSeccion.get(c.seccion).set(k, g);
  });
  const fuera = new Set();
  for (const subtablas of porSeccion.values()) {
    const lista = [...subtablas.values()].sort((a, b) => b.indices.length - a.indices.length || a.orden - b.orden);
    const principal = lista[0];
    const palabrasDe = (t) => new Set(clave(t).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4));
    for (const [n, g] of lista.entries()) {
      if (!n) continue;
      const usos = (l) => lista.slice(0, n + 1).filter((x) => x.lineas.has(l)).length; // las que ponen más datos van primero
      if (!g.lineas.size) continue;
      if ([...g.lineas].every((l) => usos(l) <= (veces.get(l.slice(l.indexOf('|') + 1)) ?? 0))) continue;
      const repetidas = [...g.lineas].filter((l) => principal.lineas.has(l)).length;
      // Una sola línea en común no es una copia (las dos subtablas tienen una fila «Laboratorios y/o
      // Talleres»), ni lo es una subtabla con una línea que nombra lo que la distingue de la principal («Aula
      // de Educación Secundaria» en la del nivel secundaria, frente a la del nivel primaria).
      const propias = [...palabrasDe(g.grupo)].filter((w) => !palabrasDe(principal.grupo).has(w));
      const seNombra = [...g.lineas].some((l) => propias.some((w) => ` ${l.replace(/[^a-z0-9ñ|]+/g, ' ')} `.includes(` ${w} `)));
      if (repetidas >= 2 && repetidas * 2 >= g.lineas.size && !seNombra) for (const i of g.indices) fuera.add(i);
    }
  }
  return fuera;
}

/**
 * Una misma línea del documento puesta en dos filas distintas de un numeral cuando la línea nombra solo una:
 * «Construcción de ambientes de patología clínica | Ambiente | 3 | 92 m2» llenó la fila «Construcción de
 * Patología Clínica» y también «Construcción de Anatomía Patológica». Se queda la fila que la línea nombra,
 * contando solo las palabras que distinguen cada fila de las otras; las filas que no nombra salen si son una
 * copia de esa: una fila hermana (con las mismas columnas en el formato) a la que la línea da algún valor igual.
 * No se tocan una fila de otro cuadro («Expediente técnico: 01/07/2027 a 31/12/2027» en el cronograma físico y
 * en el resumen del financiero) ni dos filas a las que la línea da datos distintos («11 periodos trimestrales»:
 * el tipo de periodo en una y el número en la otra). Si no nombra ninguna (o nombra varias por igual), tampoco.
 * Devuelve los índices de los datos que no se proponen.
 */
export function lineaEnDosFilas(esquema, datos, texto = null) {
  const palabras = (t) => new Set(clave(sinSiglas(t)).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4 && !GENERICAS.has(w)));
  const plano = (t) => clave(sinSiglas(t)).replace(/[^a-z0-9ñ]+/g, ' ').trim();
  // La línea se reconoce por su rótulo (lo que va antes de la primera cifra): la IA cita la misma línea entera
  // en una fila y recortada en otra («Construcción Patología Clínica | 768 310 | 638 619» y «Construcción
  // Patología Clínica 638 619»). Un rótulo corto («Total») no basta: entonces cuenta la cita entera.
  const deLinea = (t) => {
    const r = t.split(/ (?=\d)/)[0];
    return r.length >= 12 && r.includes(' ') ? r : t;
  };
  // «Factor de corrección del expediente técnico (estudio definitivo) ...: 0.79»: la IA recortó la línea, que nombra más
  // filas («…, la supervisión, la gestión del proyecto y la liquidación»). Se mira la línea entera.
  const enteras = new Map();
  const entera = (cita, marca) => {
    const [ini, fin = ''] = String(cita).split(/\s*(?:…|\.\.\.)\s*/);
    // Una frase cortada sin puntos suspensivos («El objetivo es aumentar los usuarios atendidos y reducir») también.
    const frase = ini === String(cita) && ini.trim().length >= 40 && !/[|\t]|[.:;]\s*$/.test(ini);
    if (!texto || (ini === String(cita) && !frase) || ini.trim().length < 12) return cita;
    if (!enteras.has(cita)) {
      let en = String(texto).split(/\r?\n/).filter((l) => clave(l).startsWith(clave(ini)) && clave(l).includes(clave(fin).replace(/^[\s:.,]+/, '')));
      // El renglón del PDF tampoco termina la frase («…se vincula a la Política General de Gobierno y a / un objetivo estratégico del PEI.»).
      if (marca && frase && en.length === 1 && !/[|\t]|[.:;]\s*$/.test(en[0])) en = [];
      // Dos marcas de una frase que sigue en el renglón de abajo del PDF («Se financia con recursos ordinarios y recursos / determinados.»).
      const seguido = marca && frase && !en.length ? clave(texto).split(clave(ini)) : [];
      enteras.set(cita, en.length === 1 ? en[0] : seguido.length === 2 ? `${ini}${/^.{0,200}?(?=\.(?:\s|$)|$)/.exec(seguido[1])?.[0] ?? ''}` : cita);
    }
    return enteras.get(cita);
  };
  const grupos = new Map(); // hoja|sección|grupo|línea → fila → { campo, indices }
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    const cita = deLinea(plano(entera(d?.cita ?? '', /^x$/i.test(String(d?.valor ?? '')))));
    // Un lugar (validacion.catalogo) puede ser el mismo en dos filas: la zona sanitaria y su sector, en un distrito.
    if (!c || !Number.isInteger(c.fila) || cita.length < 12 || c.validacion?.catalogo) return;
    const k = `${c.hoja}|${c.seccion}|${c.grupo ?? ''}|${cita}`;
    if (!grupos.has(k)) grupos.set(k, new Map());
    const filas = grupos.get(k);
    if (!filas.has(c.fila)) filas.set(c.fila, { campo: c, indices: [] });
    filas.get(c.fila).indices.push(i);
  });
  const fuera = new Set();
  let textoPlano = null;
  for (const [k, filas] of grupos) {
    if (filas.size < 2) continue;
    const cita = ` ${k.split('|').slice(3).join('|')} `;
    // La misma frase escrita una vez por fila («…inscrita en la partida registral N° 40027715…» en dos activos): cada una es suya.
    if (texto && [...filas.values()].every(({ indices }) => indices.every((i) => !/[|\t]/.test(datos[i].cita)))) {
      const frase = plano(datos[[...filas.values()][0].indices[0]].cita);
      textoPlano ??= plano(texto);
      if (frase.length >= 30 && textoPlano.split(frase).length - 1 >= filas.size) continue;
    }
    const rotulos = [...filas.values()].map((f) => ({ ...f, marca: f.indices.every((i) => /^x$/i.test(String(datos[i].valor ?? ''))), p: palabras(`${f.campo.fila_texto ?? ''} ${f.campo.etiqueta ?? ''}`) }));
    const distintas = (conjunto) =>
      rotulos.map((r) => {
        const otras = new Set(rotulos.filter((x) => x !== r).flatMap((x) => [...conjunto(x)]));
        // En una marca, también el plural: «con núcleos ejecutores» nombra «Núcleo ejecutor».
        const dice = (w) => cita.includes(` ${w} `) || (w.length >= 5 && r.marca && (cita.includes(` ${w}s `) || cita.includes(` ${w}es `)));
        return [...conjunto(r)].filter((w) => !otras.has(w) && dice(w)).length;
      });
    let puntos = distintas((r) => r.p);
    // Filas que solo se distinguen por una palabra corta («Espacios Deportivos - sin cobertura» y «… - con
    // cobertura»): cuentan los pares de palabras seguidas que solo tiene el rótulo de esa fila («con cobertura»).
    if (Math.max(...puntos) === 0) {
      const pares = new Map(
        rotulos.map((r) => [
          r,
          new Set(
            [r.campo.fila_texto, r.campo.etiqueta].flatMap((t) => {
              const w = plano(t ?? '').split(' ').filter(Boolean);
              return w.slice(1).map((x, i) => `${w[i]} ${x}`);
            }),
          ),
        ]),
      );
      puntos = distintas((r) => pares.get(r));
    }
    const max = Math.max(...puntos);
    if (max === 0 || puntos.filter((x) => x === max).length > 1) continue;
    const nombrada = rotulos[puntos.indexOf(max)];
    const forma = (c) => formaDeFila(esquema).get(`${c.hoja}|${c.seccion}|${c.fila}`);
    const valores = (r) => new Set(r.indices.map((i) => clave(String(datos[i].valor ?? ''))));
    const susValores = valores(nombrada);
    rotulos.forEach((r, j) => {
      if (puntos[j] !== 0 || forma(r.campo) !== forma(nombrada.campo)) return;
      if ([...valores(r)].some((v) => susValores.has(v))) for (const i of r.indices) fuera.add(i);
    });
  }
  return fuera;
}

/**
 * Una línea del documento que llenó la fila con su rótulo en un cuadro («Deterioro del suelo | Ejecución |
 * Negativo | Sí» en los impactos ambientales, fila «Deterioro del suelo») no llena también una fila libre
 * («fila k de N», sin rótulo) de otro numeral (la gestión del riesgo): la línea es del cuadro que la nombra. La
 * fila con rótulo cuenta si comparte con la línea al menos la mitad de sus palabras (por su raíz: «Molestias
 * por ruido de la obra» nombra «Molestía por ruido por acondicionamiento…»). Devuelve los índices que no van.
 */
export function lineaEnOtroCuadro(esquema, datos) {
  const ordinales = esquema.ordinal ?? new Map();
  const raices = (t) => new Set(clave(t).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4 && !GENERICAS.has(w)).map((w) => w.slice(0, 6)));
  const porRotulo = new Map(); // rótulo de la línea → { nombran: numerales, libres: [{ i, seccion }] }
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    const rotulo = String(d?.cita ?? '').split(/\t|\s*\|\s*/)[0].trim();
    if (!c || (rotulo.match(/[a-záéíóúñ]/gi) ?? []).length < 8) return;
    const k = clave(rotulo);
    if (!porRotulo.has(k)) porRotulo.set(k, { nombran: new Set(), libres: [] });
    const g = porRotulo.get(k);
    if (ordinales.has(c.id)) {
      g.libres.push({ i, seccion: c.seccion });
      return;
    }
    const mias = raices(rotulo);
    const suyas = raices(c.etiqueta || String(c.fila_texto ?? '').split(' · ').pop());
    if (mias.size && [...mias].filter((w) => suyas.has(w)).length * 2 >= mias.size) g.nombran.add(c.seccion);
  });
  const fuera = new Set();
  for (const g of porRotulo.values()) if (g.nombran.size) for (const x of g.libres) if (!g.nombran.has(x.seccion)) fuera.add(x.i);
  return fuera;
}

/**
 * Un mismo renglón del documento copiado en dos filas de una lista: «Vía departamental AY-101 Huanta - Luricocha»
 * y su descripción en la fila 1 del cuadro de vías y otra vez en la fila 3. Es una copia cuando el mismo archivo
 * da el mismo texto (12 letras o más, en un campo sin lista de opciones) a la misma columna en dos filas del mismo
 * numeral y ese texto está una sola vez en el documento: se queda la primera fila. Sin texto del documento, o si
 * el texto está dos veces (la misma medida para dos impactos), no se toca nada. Tampoco en las celdas de `llenado.repite`:
 * la misma unidad productora está en un ecosistema y en dos zonas de peligro.
 * Devuelve los índices de los datos que no se proponen.
 */
export function renglonRepetido(esquema, datos, texto) {
  const fuera = new Set();
  if (!texto) return fuera;
  const pl = (t) => clave(String(t ?? '').replace(/[|;\t]/g, ' '));
  const doc = pl(texto);
  const veces = (t) => {
    let n = 0;
    for (let i = doc.indexOf(t); i >= 0 && n < 2; i = doc.indexOf(t, i + 1)) n++;
    return n;
  };
  const grupos = new Map(); // hoja|numeral|columna|texto → [{ i, fila }]
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    if (!c || c.validacion?.tipo === 'lista' || !Number.isInteger(c.fila) || !Number.isInteger(c.col) || typeof d.valor !== 'string') return;
    if (esquema.repite?.length && esquema.repite.some((r) => enRango(r, c.fila, c.col))) return;
    const v = pl(d.valor);
    if (v.replace(/[^a-zñ]/g, '').length < 12) return;
    // «Mismo trazo de la alternativa 1» es un dato de la 2, no el renglón de la 1 copiado.
    if ((alternativaDe(esquema, c) ?? 1) > 1 && /\bmism[oa]s?\b[^.;|]*\balternativa (?:n[°º.]? ?)?1\b/i.test(d.cita ?? '')) return;
    const k = `${c.hoja}|${c.seccion}|${c.col}|${v}`;
    if (!grupos.has(k)) grupos.set(k, []);
    grupos.get(k).push({ i, fila: c.fila, v });
  });
  for (const g of grupos.values()) {
    if (new Set(g.map((x) => x.fila)).size < 2 || veces(g[0].v) !== 1) continue;
    const primera = Math.min(...g.map((x) => x.fila));
    for (const x of g) if (x.fila !== primera) fuera.add(x.i);
  }
  return fuera;
}

/**
 * Una misma cita que marca la misma opción en dos columnas gemelas de una fila (mismo rótulo de columna: la UPSS
 * «Internamiento» del destino 1 y la del destino 2 en G2.1): la IA no supo de qué grupo de columnas es. Cada
 * grupo empieza donde empiezan los datos de su línea del documento (el tiempo y la distancia al destino 2 salen de
 * la línea del destino 2), así que la gemela va en el grupo cuyo dato de la izquierda es de la misma línea que la
 * cita. Sin texto, si la cita está en varias líneas o si ninguna gemela cae en el grupo de su línea, se quedan
 * todas. Devuelve los índices de los datos que no se proponen.
 */
export function gemelasDeOtraLinea(esquema, datos, texto) {
  const fuera = new Set();
  if (!texto) return fuera;
  const pl = (t) => clave(String(t ?? '').replace(/[|;\t]/g, ' '));
  const lineas = String(texto).split(/\r?\n/).map(pl);
  const lineaDe = new Map();
  const deLinea = (cita) => {
    const c = pl(cita).replace(/…$/, '').trim();
    if (c.length < 8) return null;
    if (!lineaDe.has(c)) {
      const en = lineas.flatMap((l, i) => (l.includes(c) ? [i] : []));
      lineaDe.set(c, en.length === 1 ? en[0] : null);
    }
    return lineaDe.get(c);
  };
  const porFila = new Map(); // hoja|fila → [{ i, c, linea }]
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    if (!c || !Number.isInteger(c.fila) || !Number.isInteger(c.col)) return;
    const k = `${c.hoja}|${c.fila}`;
    if (!porFila.has(k)) porFila.set(k, []);
    porFila.get(k).push({ i, c, linea: deLinea(d.cita), k: `${clave(c.columna ?? '')}|${clave(String(d.valor ?? ''))}|${pl(d.cita)}` });
  });
  for (const fila of porFila.values()) {
    const juegos = new Map();
    for (const x of fila) if (x.c.columna && x.linea !== null) juegos.set(x.k, [...(juegos.get(x.k) ?? []), x]);
    const gemelas = [...juegos.values()].filter((g) => new Set(g.map((x) => x.c.id)).size >= 2);
    if (!gemelas.length) continue;
    const enJuego = new Set(gemelas.flat().map((x) => x.i));
    const anclas = fila.filter((x) => !enJuego.has(x.i) && x.linea !== null).sort((a, b) => a.c.col - b.c.col);
    for (const g of gemelas) {
      const grupo = (x) => anclas.filter((a) => a.c.col <= x.c.col).at(-1)?.linea ?? null;
      const bien = g.filter((x) => grupo(x) === x.linea);
      const mal = g.filter((x) => grupo(x) !== null && grupo(x) !== x.linea);
      if (bien.length && mal.length) for (const x of mal) fuera.add(x.i);
    }
  }
  return fuera;
}

// Celdas de una línea de cuadro con sus vacías del medio («Confort |  | X |» → ['Confort', '', 'X']).
const celdasConVacias = (t) => {
  const c = String(t ?? '').split(/\s*\|\s*|\t/).map((x) => x.trim());
  while (c.length && !c[c.length - 1]) c.pop();
  while (c.length && !c[0]) c.shift();
  return c;
};
const MARCA = /^(?:x|✓|✔|√)$/i;
const TITULO_NUMERADO = /^\s*(?:\d+(?:\.\d+)*[.)]?|[ivxlc]+[.)])\s+\S/i;

/**
 * Una línea de un cuadro con una sola marca («Materiales constructivos | X |  |», bajo «Criterio | Bajo |
 * Medio | Alto») marca una sola columna. Si la IA llenó con esa cita dos columnas hermanas de una fila (mismo
 * rótulo salvo el final: «Consulta Externa · GRADO DE SEGURIDAD · Bajo · 0» y «… · Medio · 0.5»), se queda la
 * que nombra el encabezado de la columna marcada; si el encabezado no está o no nombra ninguna, ninguna (una de
 * las dos está mal y no se sabe cuál). Devuelve los índices de los datos que no se proponen.
 */
export function marcaEnOtraColumna(esquema, datos, texto) {
  const fuera = new Set();
  const lineas = String(texto ?? '').split(/\r?\n/).map(celdasConVacias);
  const juntas = (cs) => cs.map((x) => clave(x)).join('|');
  const encabezado = (cs) => cs.length >= 3 && cs.slice(1).every((x) => x && !/\d/.test(x) && !MARCA.test(x));
  const grupos = new Map();
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    const cs = celdasConVacias(d?.cita);
    if (!c || !Number.isInteger(c.fila) || cs.length < 2 || !cs[0] || MARCA.test(cs[0])) return;
    const resto = cs.slice(1);
    if (resto.filter((x) => MARCA.test(x)).length !== 1 || resto.some((x) => x && !MARCA.test(x))) return;
    const niveles = String(c.columna ?? '').split(' · ');
    if (niveles.length < 2) return;
    const corte = niveles.length >= 3 ? niveles.length - 2 : 1;
    const k = `${c.hoja}|${c.fila}|${clave(niveles.slice(0, corte).join(' · '))}|${juntas(cs)}`;
    if (!grupos.has(k)) grupos.set(k, []);
    grupos.get(k).push({ i, id: c.id, cs, cola: niveles.slice(corte).map((x) => clave(x)) });
  });
  for (const g of grupos.values()) {
    if (new Set(g.map((x) => x.id)).size < 2) continue;
    const { cs } = g[0];
    const j = cs.findIndex((x, n) => n > 0 && MARCA.test(x));
    const nombres = new Set();
    lineas.forEach((l, n) => {
      if (juntas(l) !== juntas(cs)) return;
      for (let h = n - 1; h >= 0 && h >= n - 30; h--) {
        if (lineas[h].length > j && encabezado(lineas[h])) {
          nombres.add(clave(lineas[h][j]));
          break;
        }
      }
    });
    const nombre = nombres.size === 1 ? [...nombres][0] : null;
    for (const x of g) if (!nombre || !x.cola.includes(nombre)) fuera.add(x.i);
  }
  return fuera;
}

/**
 * La misma cita en columnas gemelas de una fila que solo se diferencian por su grupo, el primer nivel del rótulo
 * (la UPSS: «Urgencias - Emergencias · GRADO DE SEGURIDAD · Medio» y «Salud Familiar y Comunitaria · GRADO DE
 * SEGURIDAD · Medio»): la línea es del grupo que nombra el título de su parte del documento («4. Grado de
 * seguridad – bloque de Urgencias y Emergencias»). Se quedan los grupos que nombra un título encima de la línea
 * (puede estar repetida en varias partes); si ninguno o todos están nombrados, se quedan todos. Devuelve los
 * índices de los datos que no se proponen.
 */
export function grupoSinTitulo(esquema, datos, texto) {
  const fuera = new Set();
  if (!texto) return fuera;
  const pl = (t) => clave(String(t ?? '').replace(/[|;\t]/g, ' ')).replace(/\s+/g, ' ').trim();
  const crudas = String(texto).split(/\r?\n/);
  const planas = crudas.map(pl);
  const grupos = new Map();
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    const niveles = String(c?.columna ?? '').split(' · ');
    const cita = pl(d?.cita).replace(/…$/, '').trim();
    if (!c || !Number.isInteger(c.fila) || niveles.length < 2 || !niveles[0].trim() || cita.length < 6) return;
    const k = `${c.hoja}|${c.fila}|${clave(niveles.slice(1).join(' · '))}|${cita}`;
    if (!grupos.has(k)) grupos.set(k, []);
    grupos.get(k).push({ i, grupo: clave(niveles[0]), cita });
  });
  for (const g of grupos.values()) {
    if (new Set(g.map((x) => x.grupo)).size < 2) continue;
    const encima = [];
    planas.forEach((l, n) => {
      if (!l.includes(g[0].cita)) return;
      for (let h = n - 1; h >= 0 && h >= n - 60; h--) {
        if (TITULO_NUMERADO.test(crudas[h])) {
          encima.push(` ${planas[h]} `);
          break;
        }
      }
    });
    if (!encima.length) continue;
    const nombra = (grupo) => {
      const ps = grupo.match(/[a-zñ]{4,}/g) ?? [];
      return ps.length > 0 && encima.some((t) => ps.filter((p) => t.includes(` ${p}`)).length * 2 > ps.length);
    };
    const nombrados = g.filter((x) => nombra(x.grupo));
    if (!nombrados.length || nombrados.length === g.length) continue;
    for (const x of g) if (!nombra(x.grupo)) fuera.add(x.i);
  }
  return fuera;
}

/**
 * La IA sumó varios renglones que ya puso cada uno en su fila («Suma de las cinco construcciones») y escribió la
 * suma en otra fila del mismo cuadro: se contaría dos veces. Solo si ella misma anota que es una suma, da lo mismo
 * que 3 o más filas seguidas de esa columna, es un monto (no una cuenta de 0.8) y la fila no es de un total. Devuelve los índices que no se proponen.
 */
export function sumaDeOtrasFilas(esquema, datos) {
  const fuera = new Set();
  const columnas = new Map(); // hoja|numeral|columna → datos con número
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    if (!c || !Number.isInteger(c.fila) || typeof d.valor !== 'number') return;
    const k = `${c.hoja}|${c.seccion}|${c.col}`;
    if (!columnas.has(k)) columnas.set(k, []);
    columnas.get(k).push({ i, c, v: d.valor, suma: /\bsuma\b/.test(clave(d.nota ?? '')) });
  });
  for (const lista of columnas.values()) {
    for (const x of lista) {
      if (!x.suma || x.v < 1000 || /\b(?:sub)?total(?:es)?\b|\bcosto directo\b/.test(clave(`${x.c.etiqueta ?? ''} ${x.c.fila_texto ?? ''}`))) continue;
      const otras = lista.filter((o) => o.c.fila !== x.c.fila).sort((a, b) => a.c.fila - b.c.fila);
      const da = otras.some((_, a) => {
        let s = 0;
        for (let b = a; b < otras.length; b++) {
          s += otras[b].v;
          if (b - a >= 2 && Math.abs(s - x.v) < 0.05) return true;
        }
        return false;
      });
      if (da) fuera.add(x.i);
    }
  }
  return fuera;
}

/**
 * Un número que la línea da para dos filas hermanas juntas, puesto en una sola de ellas: «Adquisición de
 * mobiliario clínico y administrativo | Mobiliario | 412» es el total de las dos filas (clínico y
 * administrativo) y no se puede repartir. Filas hermanas: del mismo numeral y columna, con un rótulo que solo
 * cambia en un nivel («… · Adquisición de mobiliario clínico · Mobiliario» y «… · Adquisición de mobiliario
 * administrativo · Mobiliario»). Se descarta si la cita nombra la palabra propia de la fila y todas las de una
 * hermana, trae un solo número y ningún dato de la hermana usa la misma cita (entonces es un dato de las dos).
 * Devuelve los índices de los datos que no se proponen.
 */
export function totalDeVariasFilas(esquema, datos) {
  const fuera = new Set();
  const pl = (t) => ` ${clave(String(t ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').trim()} `;
  const palabras = (t) => new Set(clave(String(t ?? '')).match(/[a-zñ]{4,}/g) ?? []);
  datos.forEach((d, i) => {
    const c = esquema.porId.get(d?.campo);
    if (!c || !Number.isInteger(c.fila) || !c.fila_texto || numeroDeCelda(d.valor) === null) return;
    // Un solo número en la cita («412», «46 000»); «1 | 11.0» son dos.
    if ((String(d.cita ?? '').match(/\d{1,3}(?:[ .,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?/g) ?? []).length !== 1) return;
    // Las dos filas tienen que estar nombradas en la misma celda («mobiliario clínico y administrativo»), no
    // una en la columna de otra cosa («Medicina general | Funcional | Salud mental | 1»: «Funcional con»).
    const celdas = String(d.cita ?? '').split(/\s*\|\s*|\t/).map(pl);
    const niveles = String(c.fila_texto).split(' · ');
    for (const h of esquema.bloques.get(c.seccion) ?? []) {
      if (h.id === c.id || h.hoja !== c.hoja || h.col !== c.col || h.fila === c.fila || h.columna !== c.columna || !h.fila_texto) continue;
      const otros = String(h.fila_texto).split(' · ');
      if (otros.length !== niveles.length) continue;
      const distintos = niveles.map((x, n) => n).filter((n) => clave(niveles[n]) !== clave(otros[n]));
      if (distintos.length !== 1) continue;
      const [suyo, deLaOtra] = [palabras(niveles[distintos[0]]), palabras(otros[distintos[0]])];
      const propias = [...suyo].filter((w) => !deLaOtra.has(w));
      const ajenas = [...deLaOtra].filter((w) => !suyo.has(w));
      if (!propias.length || !ajenas.length) continue;
      // La celda es el rótulo entero de la fila («Camioneta (Pickup/Panel)», habiendo otra fila «Panel»): es de ella.
      if (celdas.includes(pl(niveles[distintos[0]]))) continue;
      if (!celdas.some((x) => propias.some((w) => x.includes(` ${w}`)) && ajenas.every((w) => x.includes(` ${w}`)))) continue;
      if (datos.some((o) => o?.campo === h.id && pl(o.cita) === pl(d.cita))) continue;
      fuera.add(i);
      break;
    }
  });
  return fuera;
}

const formas = new WeakMap(); // esquema → «hoja|sección|fila» → columnas de sus campos («T,U,X»)
function formaDeFila(esquema) {
  if (formas.has(esquema)) return formas.get(esquema);
  const cols = new Map();
  for (const c of esquema.porId.values()) {
    if (!Number.isInteger(c.fila) || !Number.isInteger(c.col)) continue;
    const k = `${c.hoja}|${c.seccion}|${c.fila}`;
    if (!cols.has(k)) cols.set(k, new Set());
    cols.get(k).add(c.col);
  }
  const forma = new Map([...cols].map(([k, s]) => [k, [...s].sort((a, b) => a - b).join(',')]));
  formas.set(esquema, forma);
  return forma;
}

/**
 * Marcas «X» que una misma línea del documento pone en tres filas o más de un numeral sin nombrar ninguna:
 * la IA dedujo de una frase general algo que el documento no dice fila por fila («Cargas y gravámenes:
 * ninguno.» no dice que el terreno no esté cerca de un volcán ni de una estación de servicio). Si la línea
 * nombra alguna de esas filas («agua, desagüe y luz»), se quedan todas. Si la línea dice que es igual para
 * las dos alternativas («Impactos ambientales (iguales para las dos alternativas)») y las marcas son de la
 * alternativa 2, se queda la de cada fila cuyo gemelo de la alternativa 1 (misma fila y columna en el formato)
 * está marcado con una línea propia (que dice al menos dos palabras de su rótulo), en cualquier archivo
 * (`todos`). Devuelve los índices que no se proponen.
 */
export function marcasSinNombrar(esquema, datos, todos = datos) {
  const enCita = (campo, cita) => {
    const palabras = palabrasDeRotulo(campo);
    const t = ` ${clave(cita ?? '').replace(/[^a-z0-9ñ]+/g, ' ')} `;
    return { total: palabras.length, dichas: palabras.filter((w) => t.includes(` ${w}`)).length };
  };
  const nombra = (campo, cita) => {
    const { total, dichas } = enCita(campo, cita);
    return !total || dichas * 2 >= total;
  };
  // El gemelo de la alternativa 1 tiene su propia línea si esta dice al menos dos palabras de su rótulo (los
  // rótulos largos del formato: «Molestía por ruido por acondicionamiento del terreno, empleo de maquinarias…»
  // frente a «Molestias por ruido de la obra»).
  const conSuLinea = (campo, cita) => {
    const { total, dichas } = enCita(campo, cita);
    return total > 0 && (dichas * 2 >= total || dichas >= 2);
  };
  const grupos = new Map(); // sección|cita → índices
  datos.forEach((d, i) => {
    const campo = esquema.porId.get(d.campo);
    if (!campo || !/^x$/i.test(String(d.valor ?? '').trim()) || !String(d.cita ?? '').trim()) return;
    const k = `${campo.hoja}|${campo.seccion}|${clave(d.cita).replace(/[^a-z0-9ñ]+/g, ' ').trim()}`;
    if (!grupos.has(k)) grupos.set(k, []);
    grupos.get(k).push(i);
  });
  const fuera = new Set();
  let marcados = null; // ids de campos marcados con una cita que nombra su fila, en todos los archivos
  for (const indices of grupos.values()) {
    const filas = new Set(indices.map((i) => esquema.porId.get(datos[i].campo).fila));
    if (filas.size < 3) continue;
    if (indices.some((i) => nombra(esquema.porId.get(datos[i].campo), datos[i].cita))) continue;
    const comun = dicenIgualParaLasDos(datos[indices[0]].cita);
    if (comun && !marcados) {
      marcados = new Set();
      for (const d of todos) {
        const c = esquema.porId.get(d?.campo);
        if (c && /^x$/i.test(String(d.valor ?? '').trim()) && conSuLinea(c, d.cita)) marcados.add(c.id);
      }
    }
    for (const i of indices) {
      const campo = esquema.porId.get(datos[i].campo);
      const gemelo = comun && alternativaDe(esquema, campo) === 2 ? gemeloDeAlternativa(esquema, campo) : null;
      if (!gemelo || !marcados.has(gemelo.id)) fuera.add(i);
    }
  }
  return fuera;
}

/**
 * Una fila con columnas «Sí» y «No» marcadas las dos (un archivo marca «Sí» y otro «No»): se queda la marca
 * cuya cita responde la pregunta de la fila («Zonificación compatible para salud: NO») y no la que la deduce
 * de otro dato («hoy tiene zonificación residencial RDM»). Si ninguna la responde mejor, no se propone
 * ninguna: se avisa para que se elija en la ficha. Cambia `porCampo`; devuelve los avisos.
 */
const tablasSinRotulo = new WeakMap(); // esquema → tablas de filas sin rótulo («fila k de N»)
function tablasOrdinales(esquema) {
  if (tablasSinRotulo.has(esquema)) return tablasSinRotulo.get(esquema);
  const columnas = new Map(); // hoja|sección|columna|grupo → campos de esa columna, por fila
  for (const id of esquema.ordinal?.keys?.() ?? []) {
    const c = esquema.porId.get(id);
    const k = `${c.hoja}|${c.seccion}|${c.col}|${c.columna ?? ''}|${c.grupoCelda ?? ''}`;
    if (!columnas.has(k)) columnas.set(k, []);
    columnas.get(k).push(c);
  }
  // Una tabla: las columnas de un numeral (y grupo) con las mismas filas.
  const tablas = new Map();
  for (const lista of columnas.values()) {
    lista.sort((a, b) => a.fila - b.fila);
    const filas = lista.map((c) => c.fila);
    const k = `${lista[0].hoja}|${lista[0].seccion}|${lista[0].grupoCelda ?? ''}|${filas.join(',')}`;
    if (!tablas.has(k)) tablas.set(k, { seccion: lista[0].seccion, filas, celda: new Map() });
    for (const c of lista) tablas.get(k).celda.set(`${c.col}|${c.fila}`, c.id);
  }
  const deCampo = new Map();
  for (const t of tablas.values()) for (const id of t.celda.values()) deCampo.set(id, t);
  tablasSinRotulo.set(esquema, deCampo);
  return deCampo;
}

/** La tabla de filas sin rótulo («fila k de N») de un campo, o null. */
export const tablaOrdinal = (esquema, id) => tablasOrdinales(esquema).get(id) ?? null;

/**
 * Las filas de una tabla sin rótulos («fila k de N») van seguidas: si un archivo llenó las filas 1, 2, 3 y 5
 * (la IA contó una fila del documento que la tabla no lleva, como el ES del proyecto en la lista de los
 * vinculados), lo de la 5 va en la 4. Solo si el archivo empieza en la fila 1 (otro archivo que siga la lista
 * empezaría más abajo) y si en la fila de destino ningún otro archivo dice otra cosa (`otros(id)`: valores de
 * los demás archivos para ese campo). Devuelve { destino: índice del dato → campo, aviso }.
 */
export function filasCorridas(esquema, datos, otros = () => null) {
  const deCampo = tablasOrdinales(esquema);
  const usadas = new Map(); // tabla → filas que llena este archivo
  datos.forEach((d) => {
    const t = deCampo.get(d?.campo);
    if (!t) return;
    if (!usadas.has(t)) usadas.set(t, new Set());
    usadas.get(t).add(esquema.porId.get(d.campo).fila);
  });
  const destino = new Map();
  const movidas = [];
  for (const [t, set] of usadas) {
    const llenas = [...set].sort((a, b) => a - b);
    if (llenas[0] !== t.filas[0] || llenas.every((f, j) => f === t.filas[j])) continue;
    const nueva = new Map(llenas.map((f, j) => [f, t.filas[j]]));
    const cambios = [];
    let seguro = true;
    datos.forEach((d, i) => {
      if (!seguro || deCampo.get(d?.campo) !== t) return;
      const c = esquema.porId.get(d.campo);
      const a = nueva.get(c.fila);
      if (a === c.fila) return;
      const id = t.celda.get(`${c.col}|${a}`);
      const dicen = id && otros(id);
      if (!id || (dicen && !dicen.has(clave(String(d.valor ?? ''))))) seguro = false;
      else cambios.push([i, id]);
    });
    if (!seguro || !cambios.length) continue;
    for (const [i, id] of cambios) destino.set(i, id);
    const k = (f) => t.filas.indexOf(f) + 1;
    const saltos = llenas.filter((f, j) => f !== t.filas[j]);
    movidas.push(`${t.seccion}: saltó la fila ${t.filas.filter((f) => !set.has(f) && f < Math.max(...llenas)).map(k).join(', ')} de ${t.filas.length}; lo de la fila ${saltos.map(k).join(', ')} se propone en la ${saltos.map((f) => k(nueva.get(f))).join(', ')} (las filas de esa tabla no tienen rótulo y van seguidas)`);
  }
  return { destino, aviso: movidas.length ? `${movidas.join('; ')}.` : null };
}

const UNIDAD_DE_PERIODO = [
  [/\bT(\d{1,2})\b/g, 'trimestre'],
  [/\btrimestre\s*(?:n[°º.]?\s*)?(\d{1,2})\b/gi, 'trimestre'],
  [/\bmes\s*(?:n[°º.]?\s*)?(\d{1,2})\b/gi, 'mes'],
  [/\bsemestre\s*(?:n[°º.]?\s*)?(\d{1,2})\b/gi, 'semestre'],
  [/\bperiodo\s*(?:n[°º.]?\s*)?(\d{1,2})\b/gi, 'periodo'],
];
const unidadDeTipo = (t) => {
  const k = clave(String(t ?? ''));
  return /trimest/.test(k) ? 'trimestre' : /\bmes|mensual/.test(k) ? 'mes' : /semest/.test(k) ? 'semestre' : /\bano|anual/.test(k) ? 'ano' : null;
};
const numeroDePeriodo = (c) => {
  const ultimo = String(c?.columna ?? '').split(' · ').pop().trim();
  const m = /^(?:periodo\s+)?(\d{1,2})$/i.exec(ultimo);
  return m ? Number(m[1]) : null;
};

/**
 * Monto de un cronograma cuya cita nombra su periodo («D. Campañas de difusión: T10 28 500») puesto en la
 * columna de otro periodo (el 12): va en la del periodo que dice la cita, en la misma fila. Solo si la cita
 * nombra un único periodo y su unidad es la del tipo de periodo del cronograma (trimestres con «T10»).
 * Cambia `porCampo` y devuelve los avisos.
 */
export function periodoNombrado(esquema, porCampo, actuales = new Map()) {
  const avisos = [];
  const cronogramaDe = (c) =>
    (esquema.periodos ?? []).find((p) => {
      const pref = (id) => (String(id).includes('!') ? String(id).split('!')[0] : '');
      return pref(p.tipo) === pref(c.id) && (p.montos ?? []).some((r) => enRango(r, c.fila, c.col));
    });
  const tipoDe = (p) => {
    const campo = esquema.porId.get(p.tipo);
    return porCampo.get(p.tipo)?.[0]?.valor ?? (campo ? actuales.get(campo.hoja ?? esquema.hoja)?.get(campo.celda) : null);
  };
  for (const [id, opciones] of [...porCampo]) {
    const c = esquema.porId.get(id);
    const k = c && numeroDePeriodo(c);
    const p = k && cronogramaDe(c);
    if (!p) continue;
    const unidad = unidadDeTipo(tipoDe(p));
    for (const o of [...opciones]) {
      for (const f of [...o.fuentes]) {
        const nombrados = new Map();
        for (const [re, u] of UNIDAD_DE_PERIODO) for (const m of String(f.cita ?? '').matchAll(re)) nombrados.set(Number(m[1]), u);
        if (nombrados.size !== 1) continue;
        const [[m, u]] = nombrados;
        if (m === k || (u !== 'periodo' && u !== unidad)) continue;
        const destino = esquema.campos.find((x) => x.hoja === c.hoja && x.fila === c.fila && x.id !== id && numeroDePeriodo(x) === m && cronogramaDe(x) === p);
        if (!destino) continue;
        o.fuentes.splice(o.fuentes.indexOf(f), 1);
        if (!o.fuentes.length) opciones.splice(opciones.indexOf(o), 1);
        const suyas = porCampo.get(destino.id) ?? [];
        agregarOpcion(suyas, o.valor, f);
        porCampo.set(destino.id, suyas);
        avisos.push(`${c.seccion} «${corto(c.etiqueta || c.fila_texto || id, 60)}»: la cita dice el periodo ${m} («${corto(f.cita, 60)}»): se propone en ${destino.id}, no en ${id} (periodo ${k}).`);
      }
    }
    if (!opciones.length) porCampo.delete(id);
  }
  return avisos;
}

const corto = (t, n) => {
  const s = String(t ?? '').replace(/\s+/g, ' ').trim();
  return s.length > n ? `${s.slice(0, n - 1)}…` : s;
};

export function marcasOpuestas(esquema, porCampo) {
  const niveles = (c) => String(c?.columna ?? '').split(' · ').map((x) => clave(x.trim()));
  const lado = (c) => (niveles(c).includes('si') ? 'si' : niveles(c).includes('no') ? 'no' : null);
  // El resto del encabezado distingue dos preguntas Sí/No en la misma fila.
  const pregunta = (c) => niveles(c).filter((x) => x !== 'si' && x !== 'no').join('|');
  const conX = (id) => (porCampo.get(id) ?? []).find((o) => /^x$/i.test(String(o.valor ?? '').trim()));
  const nombra = (c, o) => {
    const palabras = palabrasDeRotulo(c);
    return Math.max(0, ...o.fuentes.map((f) => {
      const t = ` ${clave(f.cita ?? '').replace(/[^a-z0-9ñ]+/g, ' ')} `;
      return palabras.filter((w) => t.includes(` ${w}`)).length;
    }));
  };
  const filas = new Map(); // hoja|sección|fila → { si, no }
  for (const id of porCampo.keys()) {
    const c = esquema.porId.get(id);
    const l = c && Number.isInteger(c.fila) && lado(c);
    if (!l || !conX(id)) continue;
    const k = `${c.hoja}|${c.seccion}|${c.fila}|${pregunta(c)}`;
    if (!filas.has(k)) filas.set(k, {});
    filas.get(k)[l] = c;
  }
  const avisos = [];
  const quitarX = (c) => {
    const resto = (porCampo.get(c.id) ?? []).filter((o) => !/^x$/i.test(String(o.valor ?? '').trim()));
    if (resto.length) porCampo.set(c.id, resto);
    else porCampo.delete(c.id);
  };
  const cita = (o) => corto(o.fuentes.map((f) => `${f.nombre ?? ''}: «${f.cita ?? ''}»`).join('; '), 160);
  for (const { si, no } of filas.values()) {
    if (!si || !no) continue;
    const [a, b] = [nombra(si, conX(si.id)), nombra(no, conX(no.id))];
    const rotulo = corto(esquema.nombre(si).split(' · ')[0], 70);
    const dice = `un archivo marca «Sí» (${cita(conX(si.id))}) y otro «No» (${cita(conX(no.id))})`;
    if (a === b) {
      avisos.push(`${si.seccion} «${rotulo}»: ${dice}. No se marca ninguna: elige en la ficha.`);
      quitarX(si);
      quitarX(no);
    } else {
      const [queda, sale] = a > b ? [si, no] : [no, si];
      avisos.push(`${si.seccion} «${rotulo}»: ${dice}. Se propone «${queda === si ? 'Sí' : 'No'}», la que responde esa pregunta.`);
      quitarX(sale);
    }
  }
  return avisos;
}

const NO_APLICA = /^\s*(no\s+aplica|no\s+corresponde|no\s+se\s+plante[aó]|no\s+se\s+consider[aó]|n\s*\/\s*a)\b/i;
const CONDICIONAL = /\b(si\s+es\s+el\s+caso|de\s+ser\s+el\s+caso|si\s+corresponde|de\s+corresponder|alternativa\s+[23])\b/;

/**
 * «No aplica», «No se plantea una segunda alternativa…» en un campo que solo se llena si corresponde («18.5 Si
 * es el caso, nombre de la organización privada…») o que es de la alternativa 2 o 3: dejarlo vacío ya dice
 * eso, y un texto ahí hace creer al formato que hay algo (una segunda alternativa que evaluar). No se propone.
 */
export function noAplicaEnCondicional(campo, dato) {
  if (campo.validacion || typeof dato.valor !== 'string' || !NO_APLICA.test(dato.valor)) return false;
  // «(solo si no hay alternativa 2)» no hace del campo uno de la alternativa 2: ahí ese texto sí es el dato.
  return CONDICIONAL.test(sinAlternativaNegada(clave([campo.etiqueta, campo.fila_texto, campo.columna].filter(Boolean).join(' '))));
}

/**
 * Campos que el formato pide iguales (`llenado.mismos` de la plantilla: la periodicidad del cronograma físico es
 * «la misma del cronograma financiero»): si los archivos dan el dato de uno y nada del otro, el otro recibe el mismo,
 * con una nota que dice de dónde sale. Si los archivos dan datos a los dos, o dos valores distintos, no se toca.
 */
export function mismoDato(esquema, porCampo) {
  for (const grupo of esquema.mismos ?? []) {
    const ids = grupo.filter((id) => esquema.porId.has(id));
    const con = ids.filter((id) => (porCampo.get(id) ?? []).length);
    if (con.length !== 1 || ids.length < 2 || porCampo.get(con[0]).length !== 1) continue;
    const [origen] = con;
    const o = porCampo.get(origen)[0];
    const rotulo = esquema.porId.get(origen).etiqueta || esquema.porId.get(origen).fila_texto || origen;
    const nota = `El formato pide aquí el mismo dato que en «${String(rotulo).replace(/\s*\(.*$/, '').trim()}» (${esquema.porId.get(origen).celda}).`;
    for (const id of ids) {
      if (id === origen || !validar(esquema.porId.get(id), o.valor, o.fuentes[0]?.cita ?? '').ok) continue;
      porCampo.set(id, [{ valor: o.valor, fuentes: o.fuentes.map((f) => ({ ...f, nota: f.nota ? `${nota} ${f.nota}` : nota })) }]);
    }
  }
}

/**
 * Celdas de una sola opción que el formato pide marcar cuando se llena otra (`llenado.marcas`): la causa directa ya
 * escrita, si el documento reconoce una de sus causas indirectas; la causa indirecta, si trae su evidencia. En el orden
 * de la plantilla: una marca puede dar pie a la siguiente. Las de un cuadro que no toca (`soloSi` con `es`: en un programa,
 * las preguntas que son solo de un proyecto) no se marcan.
 */
export function marcasPorSustento(esquema, porCampo, actuales = new Map()) {
  const noToca = (c) =>
    (esquema.soloSi ?? []).some(({ campos, con, es }) => {
      if (es === undefined || !c || (c.hoja ?? esquema.hoja) !== esquema.hoja || !campos.some((t) => enRango(t, c.fila, c.col))) return false;
      const k = esquema.porId.get(con);
      const v = porCampo.get(con)?.[0]?.valor ?? actuales.get(k?.hoja ?? esquema.hoja)?.get(k?.celda ?? con);
      return String(v ?? '').trim() !== '' && clave(String(v)) !== clave(es);
    });
  for (const [id, de] of esquema.marcas ?? []) {
    const campo = esquema.porId.get(id);
    if (noToca(campo)) continue;
    const v = campo?.validacion;
    if (v?.tipo !== 'lista' || v.valores?.length !== 1 || (porCampo.get(id) ?? []).length) continue;
    const origen = de.find((x) => (porCampo.get(x) ?? []).length);
    if (!origen) continue;
    const rotulo = String(esquema.porId.get(origen)?.etiqueta ?? origen);
    porCampo.set(id, [{ valor: v.valores[0], fuentes: porCampo.get(origen)[0].fuentes.map((f) => ({ ...f, nota: `Se marca porque el documento da el dato de «${rotulo}».` })) }]);
  }
}

const NO_HAY = /^\s*(?:no\s+(?:hay|existen?|se\s+cuenta\s+con|cuentan?\s+con|se\s+tienen?|tienen?|se\s+dispone\s+de|disponen?\s+de)|sin|ningun[oa]?)\s+/;

/**
 * «No hay norma técnica específica para estos activos» en la columna «Norma técnica»: el documento dice que lo que
 * el campo pide no existe. No es el nombre de una norma: dejar la celda vacía ya dice eso. Se reconoce porque el
 * texto empieza negando («No hay», «No existe», «No se cuenta con», «Sin») justo lo que nombra el rótulo más
 * específico del campo (todas sus palabras, que son pocas). Un campo que pide describir algo no entra: ahí «No hay
 * servicio de internet» sí es la descripción.
 */
export function niegaLoPedido(campo, dato) {
  if (campo.validacion?.tipo === 'lista' || typeof dato.valor !== 'string' || dato.valor.length > 160) return false;
  const v = clave(dato.valor);
  // «Correo electrónico: no tiene», «Código: No definido»: la respuesta entera es que no hay dato.
  // «No tiene» sí responde «Bermas» o «Cunetas»: solo cuenta en un campo que identifica algo.
  if (/^(?:no\s+(?:esta\s+)?(?:definid|asignad)[oa]|sin\s+(?:definir|asignar))\s*\.?$/.test(v)) return true;
  if (/^(?:no\s+(?:tiene|cuenta)|sin\s+(?:codigo|correo|telefono))\s*\.?$/.test(v) && /\b(correo|e-?mail|telefono|celular|codigo|dni|ruc|cargo|nombres?|apellidos?|responsable|coordenadas?|latitud|longitud|ubigeo)\b/.test(clave([campo.etiqueta, campo.columna].filter(Boolean).join(' ')))) return true;
  if (!NO_HAY.test(v)) return false;
  const rotulo = String(campo.columna || campo.etiqueta || campo.fila_texto || '').split(' · ').at(-1);
  const pedido = [...new Set(clave(rotulo).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4))];
  if (!pedido.length || pedido.length > 3 || /\b(descri\w+|detall\w+|indicar|situacion|estado|observaci\w+|comentari\w+|sustent\w+|justific\w+)\b/.test(clave(rotulo))) return false;
  const inicio = ` ${v.replace(NO_HAY, '').replace(/[^a-z0-9ñ]+/g, ' ').split(' ').slice(0, pedido.length + 3).join(' ')} `;
  return pedido.every((w) => inicio.includes(` ${w}`));
}

/**
 * Un cero cuya cita («No se reportan beneficios adicionales por año.») no está en el documento y no trae ningún cero:
 * la IA redactó ella misma que no hay dato. Sin el texto del documento, o si la cita sí está escrita, no se toca.
 */
export function ceroInventado(dato, texto) {
  if (!texto || aNumero(dato.valor) !== 0 || /[1-9]/.test(String(dato.valor))) return false;
  const junto = (t) => clave(t).replace(/[^a-z0-9ñ]+/g, '');
  // La IA a veces añade de qué cuadro o columna es: «Antigüedad X (tabla Salas, columna Bajo)».
  const cita = String(dato.cita ?? '').replace(/\s*\([^()]*\b(?:columna|tabla|cuadro)\b[^()]*\)\s*$/i, '');
  if (junto(cita).length < 12 || /(?:^|[^\d.,])0(?:[.,]0+)?(?![\d.,]*\d)/.test(cita)) return false;
  const doc = junto(texto);
  return !cita.split(/…|\.\.\.|\||\t/).map(junto).filter((x) => x.length >= 6).some((x) => doc.includes(x));
}

/**
 * Un número suelto (1070, «650») en un campo que pide una explicación («factores empleados para elegir la
 * localización», «planteamiento técnico», «sustento»): la IA leyó una cifra de paso. No responde lo que se pide.
 */
export function cifraEnExplicacion(campo, dato) {
  if (campo.validacion && campo.validacion.tipo !== 'texto') return false;
  if (!/^\s*-?[\d.,\s]+%?\s*$/.test(String(dato.valor ?? ''))) return false;
  const rotulo = clave([campo.etiqueta, campo.columna].filter(Boolean).join(' '));
  return /\b(factores\s+empleados|planteamiento|sustent\w+|justific\w+|descri(?:pcion|bir|ba)\w*|explic\w+|analisis\s+de)\b/.test(rotulo) && !/\b(cantidad|numero|n[°º]|monto|costo|s\/|porcentaje|%)/.test(rotulo);
}

/**
 * El nombre de un archivo subido puesto como dato («04_Planteamiento_Tecnico_Costos.docx» en «Fuente de
 * información»): es de dónde lo leyó la IA, no algo que el documento diga. No se propone.
 */
export function esNombreDeArchivo(valor, nombres) {
  if (typeof valor !== 'string') return false;
  const plano = (t) => clave(t).replace(/\.[a-z0-9]{2,5}$/, '').replace(/[^a-z0-9ñ]+/g, ' ').trim();
  const v = plano(valor);
  return v.length >= 6 && nombres.some((n) => plano(n) === v);
}

/**
 * «-» en una casilla X / - es dejarla sin marcar: solo es un dato si la cita nombra esa opción y la descarta
 * («Bajo nivel del servicio educativo: No», una celda «-»). Si la cita habla de otra cosa, la IA lo dedujo; si
 * la nombra sin descartarla («Modalidad de ejecución del expediente técnico: Administración indirecta - Obras
 * por Impuestos»), la cita dice lo contrario.
 */
const DESCARTA = /(?:^|[^a-z0-9ñ])(?:no|ni|sin|ningun[oa]?|tampoco|descart\w*|nada)(?:[^a-z0-9ñ]|$)/;
const CELDA_GUION = /(?:^|[|\t;])\s*[-–—]\s*(?:$|[|\t;])/;
export function guionSinNombrar(campo, dato) {
  const valores = campo.validacion?.tipo === 'lista' ? campo.validacion.valores ?? [] : [];
  if (String(dato.valor ?? '').trim() !== '-' || !valores.includes('X') || !valores.includes('-')) return false;
  const palabras = palabrasDeRotulo(campo);
  if (!palabras.length) return false;
  const cita = ` ${clave(dato.cita ?? '').replace(/[^a-z0-9ñ]+/g, ' ')} `;
  // Un rótulo largo citado a medias («Factibilidad de servicios, emitido por las entidades … No») lo nombra igual.
  const nombradas = palabras.filter((w) => cita.includes(` ${w}`)).length;
  if (nombradas * 2 < palabras.length && nombradas < 4) return true;
  return !DESCARTA.test(clave(dato.cita ?? '')) && !CELDA_GUION.test(String(dato.cita ?? ''));
}

/**
 * «No» en una pregunta de si se adjunta un documento («¿Se adjunta Informe Técnico sobre el diagnóstico…?») cuya
 * cita no habla de adjuntar ni nombra ese documento («MINUTA DE DONACIÓN DE TERRENO»): la IA lo dedujo de que no
 * lo vio entre los archivos. Lo que se adjunta lo decide quien presenta la ficha; si los documentos no lo dicen,
 * queda vacío (como faltante). Un «No» citado («¿Se adjunta acta de compromiso con plazos? No») sí es un dato.
 */
export function adjuntoSinDecir(campo, dato) {
  if (!/^no$/i.test(String(dato.valor ?? '').trim()) || !/\bse\s+adjunt/.test(clave(campo.etiqueta || campo.fila_texto || ''))) return false;
  const cita = clave(dato.cita ?? '');
  if (/adjunt|anex/.test(cita)) return false;
  const t = ` ${cita.replace(/[^a-z0-9ñ]+/g, ' ')} `;
  return palabrasDeRotulo(campo).filter((w) => t.includes(` ${w}`)).length < 2;
}

export function palabrasDeRotulo(c) {
  const rotulo = String(c.etiqueta || c.fila_texto || c.columna || c.nombre || '').split(' · ')[0];
  return [...new Set(clave(rotulo).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 4 && !GENERICAS.has(w)))];
}

export function respaldo(o, opciones) {
  const n = typeof o.valor === 'string' ? numeroDe(o.valor) : null;
  if (n === null) return o.fuentes.length;
  return opciones.filter((x) => typeof x.valor === 'string' && numeroDe(x.valor) === n).reduce((s, x) => s + x.fuentes.length, 0);
}

const partesDe = (tabla, f, valorDe) => tabla.clave.map((c) => clave(valorDe(f, c) ?? ''));

/** Claves "clave#n" de una lista de filas: la n-ésima fila con la misma clave. */
function claves(tabla, filas, valorDe) {
  const vistas = new Map();
  return filas.map((f) => {
    const k = tabla.clave.map((c) => clave(valorDe(f, c) ?? '')).join('|');
    const n = (vistas.get(k) ?? 0) + 1;
    vistas.set(k, n);
    return `${k}#${n}`;
  });
}

/**
 * Un monto que la ficha pide y el documento da como porcentaje ("GG 10 %"): el campo declara en la plantilla
 * `porcentajeDe` (la celda base, p. ej. el costo directo "J745" o "Hoja!J745") y aquí se calcula el monto con
 * el valor que la ficha tiene en esa celda. Si la base aún está vacía (las tablas todavía no se llenan), el
 * dato se deja para la próxima vez, se avisa y el campo va a `esperan`: el panel, al terminar de escribir y
 * verificar, vuelve a pedir la propuesta y escribe esos montos en una segunda vuelta (fill.service.ts).
 * @returns {object|null} el dato (convertido si hacía falta) o null si no se puede usar todavía
 */
function enMonto(campo, d, actuales, avisos, esperan) {
  const m = campo?.porcentajeDe && /^\s*(-?[\d.]+)\s*%\s*$/.exec(String(d.valor));
  if (!m) return d;
  const [hojaBase, celdaBase] = campo.porcentajeDe.includes('!') ? campo.porcentajeDe.split('!') : [campo.hoja, campo.porcentajeDe];
  const base = actuales.get(hojaBase)?.get(celdaBase);
  const pct = Number(m[1]);
  if (typeof base !== 'number' || !base) {
    avisos.push(`${campo.etiqueta ?? campo.id}: el documento da ${pct} %; el monto se calcula con el costo base de la ficha (${celdaBase}), que aún está vacío. Al llenar las tablas se escribe solo, en una segunda vuelta.`);
    esperan?.add(campo.id);
    return null;
  }
  const monto = Math.round(base * pct) / 100;
  const soles = (n) => n.toLocaleString('es-PE', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const nota = `${pct} % de S/ ${soles(base)} (${celdaBase} de la ficha) = S/ ${soles(monto)}.`;
  return { ...d, valor: monto, nota: d.nota ? `${nota} ${d.nota}` : nota };
}

/**
 * Dónde empieza un bloque en la ficha, para llevar al usuario ahí: su primer campo con celda (en el orden
 * de la hoja) o, si solo tiene tablas, la primera celda de su primera tabla.
 * @returns {{ hoja?: string, celda?: string, fila?: number, col?: number, filaFin?: number, colFin?: number }}
 */
function lugarDeBloque(esquema, b) {
  const campos = (esquema.bloques.get(b) ?? []).filter((c) => c?.celda && !c.virtual);
  if (campos.length) {
    const c = campos.reduce((m, x) => (x.hoja === m.hoja && (x.fila < m.fila || (x.fila === m.fila && x.col < m.col)) ? x : m));
    return { hoja: c.hoja, celda: c.celda, fila: c.fila, col: c.col, filaFin: c.filaFin, colFin: c.colFin };
  }
  const t = esquema.tablasDe.get(b)?.[0];
  if (!t) return {};
  const ocultas = new Set(t.ocultas ?? []);
  let fila = t.filaIni;
  while (ocultas.has(fila) && fila < t.filaFin) fila++;
  return { hoja: t.hoja, celda: `${t.columnas?.[0]?.col ?? 'A'}${fila}` };
}

/**
 * @param {{
 *   esquema: import('./esquema.mjs').Esquema,
 *   adjuntos: Array<{ id: string, nombre: string, analisis?: any }>,
 *   datosDe: (id: string) => Promise<{ datos: any[], filas?: any[], version?: number } | null>,
 *   actuales: Map<string, Map<string, string|number>>,   hoja → (celda → valor)
 *   decisivas?: Map<string, number>,   "hoja!celda" → nivel de la decisión del formato que alimenta (mapa.mjs)
 *   calculan?: (hoja: string, fila: number, cols: string[]) => string[],   columnas con las que calcula una fila (mapa.mjs)
 *   origen?: string,   en un Formato 7A, el archivo del que sale (ver ficha-origen.mjs)
 * }} p
 */
export async function armarPropuesta({ esquema, adjuntos, datosDe, textoDe = null, actuales, decisivas = new Map(), calculan = null, origen = null }) {
  const porCampo = new Map(); // id → [{ valor, fuentes: [] }]
  const porTabla = new Map(); // id → [{ clave, valores: { col: opciones[] } }] en orden de aparición
  const porControl = new Map(); // id de control → opciones (totales que declaran los documentos)
  const archivos = [];
  const avisos = [];
  const esperan = new Set(); // montos en % de una base que la ficha aún no tiene (ver enMonto)
  const rechazados = []; // datos que no cumplen la regla deducida de las fórmulas (ver deducida())
  // Primero se leen todos los análisis (y el texto de cada archivo, si lo hay): algunas reglas comparan un
  // archivo con los demás (filasCorridas) o miran lo que dicen todos (una sola alternativa).
  const leidos = new Map();
  const exactos = [];
  if (origen) adjuntos = adjuntos.map((a) => (a.id === origen ? { ...a, deOrigen: true } : a));
  for (const a of adjuntos) {
    if ((a.analisis?.estado ?? null) !== 'listo') continue;
    let texto = null;
    try {
      texto = textoDe ? await textoDe(a) : null;
    } catch {
      texto = null;
    }
    const r = await datosDe(a.id);
    // Los datos que se leyeron sin IA de una ficha conocida ya son exactos: no pasan por las reglas de aquí abajo, que
    // corrigen lo que la IA lee mal.
    if (r?.exacto) exactos.push([a, r]);
    leidos.set(a.id, r?.exacto ? { r: { ...r, datos: [], totales: [] }, texto: null } : { r, texto });
  }
  // La línea del cuadro de un sistema puesta en el cuadro gemelo de otro, y las casillas marcadas de más.
  for (const [id, { r, texto }] of leidos) {
    const datos = separarGemelos(esquema, r?.datos, texto) ?? r?.datos;
    const limpios = sinMarcasDeMas(esquema, datos) ?? datos;
    if (limpios !== r?.datos) leidos.set(id, { r: { ...r, datos: limpios }, texto });
  }
  // La fila de un centro poblado puesta en el cuadro de otro.
  const enSuLugar = cadaUnoEnSuLugar(esquema, new Map([...leidos].map(([id, { r }]) => [id, r?.datos ?? []])), new Map([...leidos].map(([id, x]) => [id, x.texto])), actuales);
  for (const [id, datos] of enSuLugar) leidos.set(id, { ...leidos.get(id), r: { ...leidos.get(id).r, datos } });
  // Los cuadros leídos a medias (renglones.mjs): la lista que empezó más abajo, las celdas que faltan de un renglón y
  // las erratas que la IA no supo ubicar.
  const con = (id, datos) => leidos.set(id, { ...leidos.get(id), r: { ...leidos.get(id).r, datos } });
  for (const [id, { r, texto }] of leidos) {
    if (!r?.datos) continue;
    const va = listasDesdeArriba(esquema, r.datos);
    const datos = va.size ? r.datos.map((d) => (va.has(d) ? { ...d, campo: va.get(d) } : d)) : r.datos;
    const mas = completarRenglones(esquema, datos, texto, r.descartados);
    const porRotulo = completarPorRotulo(esquema, [...datos, ...mas], texto, r.descartados);
    if (va.size || mas.length || porRotulo.length) con(id, [...datos, ...mas, ...porRotulo]);
  }
  const corregidos = []; // qué dato de otro archivo corrige cada errata: si ese dato cambia de fila, la errata va con él
  for (const [id, { r, texto }] of leidos) {
    if (!r?.corrige) continue;
    const ajenos = [...leidos].filter(([otro, x]) => otro !== id && !x.r?.corrige).flatMap(([, x]) => x.r?.datos ?? []);
    const mas = erratasSinUbicar(esquema, texto, r.datos, ajenos);
    for (const x of mas) for (const d of ajenos) if (d.campo === x.campo && numeroSiEs(d.valor) === x.corrige) corregidos.push({ archivo: id, campo: x.campo, valor: d.valor, cita: d.cita });
    const sobran = erratasDeMas(r.datos, ajenos, mas);
    if (mas.length || sobran.size) con(id, [...(r.datos ?? []).filter((d) => !sobran.has(d)), ...mas]);
  }
  // El mismo elemento («Emisor») va en la misma fila de una tabla numerada («Activo 1», «Activo 2»…) en todos los archivos.
  // Después, los cronogramas sin nombres siguen las filas de su cuadro con nombres, y los cuadros cuyos nombres están
  // en otra parte de la ficha (los rendimientos de cada cultivo), las de esos nombres. Las acciones de un archivo que no
  // nombra los componentes van a su componente y los cronogramas se leen por el nombre de la acción (porCuadro.mjs).
  // En un formato con dos registros según el monto, los activos se ordenan juntos y al final va cada uno al suyo (porMonto.mjs).
  const nombreDe = (id) => adjuntos.find((a) => a.id === id)?.nombre ?? 'otro archivo';
  const conTexto = (f) => (e, datos, escrito) => f(e, datos, new Map([...leidos].map(([k, x]) => [k, x.texto])), escrito);
  const escrita = fichaJunta(esquema, actuales);
  for (const ordenar of [juntarRegistros, conTexto(sinDeducidos), alinearNumeradas, seguirNombres, accionesEnSuGrupo, accionesSinRepetir, conTexto(filasEnLasDos), filasPorNombre, conTexto(completarCronogramas), conTexto(activosEnSuProceso), filasConCifras, sinSuNombre, conTexto(montosEnSuPeriodo), enDosCeldas, conTexto(cronogramaPorNombre), hastaElNumero, ubigeosPorNombre, (e, datos) => erratasConSuDato(datos, corregidos), repartirPorMonto]) {
    const cambios = ordenar(esquema, new Map([...leidos].map(([k, { r }]) => [k, r?.datos ?? []])), ordenar === repartirPorMonto ? actuales : escrita);
    for (const [id, datos] of cambios) leidos.set(id, { ...leidos.get(id), r: { ...leidos.get(id).r, datos } });
    for (const x of cambios.avisos ?? [])
      avisos.push(`${nombreDe(x.archivo)} nombra «${x.nombre}» para el numeral ${x.seccion}, que no está en la lista de ${nombreDe(x.lista)}: no se propone; agrégalo si corresponde.`);
  }
  const valoresDe = new Map(); // campo → adjunto → valores (clave) que propone ese archivo
  for (const [id, { r }] of leidos)
    for (const d of r?.datos ?? []) {
      if (!valoresDe.has(d.campo)) valoresDe.set(d.campo, new Map());
      const m = valoresDe.get(d.campo);
      if (!m.has(id)) m.set(id, new Set());
      m.get(id).add(clave(String(d.valor ?? '')));
    }
  const todosLosDatos = [...leidos.values()].flatMap(({ r }) => r?.datos ?? []);
  const unaSola = dicenUnaSola(adjuntos.filter((a) => leidos.has(a.id)).map((a) => ({ nombre: a.nombre, texto: leidos.get(a.id).texto })));
  let deOtraAlternativa = 0;
  const nombresDeArchivos = adjuntos.map((x) => String(x.nombre ?? ''));
  for (const a of adjuntos) {
    const est = a.analisis?.estado ?? null;
    const { r = null, texto = null } = leidos.get(a.id) ?? {};
    archivos.push({
      id: a.id,
      nombre: a.nombre,
      estado: est,
      campos: a.analisis?.campos ?? 0,
      // Analizado antes de que se mapearan los anexos, un Word antes de que se leyeran sus imágenes (un cuadro
      // pegado como captura) o una hoja de cálculo leída con una celda por línea (las tablas anchas perdían
      // filas): hay que volver a analizarlo para sacar esos datos.
      desactualizado:
        !!r &&
        !r.exacto &&
        ((r.version ?? 1) < VERSION_ESQUEMA ||
          (!!Adjuntos.tipo(a.ext)?.imagenes && !!a.texto && !Array.isArray(a.imagenes)) ||
          (Adjuntos.tipo(a.ext)?.salida === 'html' && !!a.texto && (a.versionTexto ?? 1) < VERSION_TEXTO_HOJA)),
    });
    if (!r) continue;
    const copias = copiasEntreGrupos(esquema, r.datos ?? [], texto);
    const sinNombrar = marcasSinNombrar(esquema, r.datos ?? [], todosLosDatos);
    const dosFilas = lineaEnDosFilas(esquema, r.datos ?? [], texto);
    for (const i of lineaEnOtroCuadro(esquema, r.datos ?? [])) dosFilas.add(i);
    for (const i of gemelasDeOtraLinea(esquema, r.datos ?? [], texto)) dosFilas.add(i);
    for (const i of marcaEnOtraColumna(esquema, r.datos ?? [], texto)) dosFilas.add(i);
    for (const i of grupoSinTitulo(esquema, r.datos ?? [], texto)) dosFilas.add(i);
    for (const i of totalDeVariasFilas(esquema, r.datos ?? [])) dosFilas.add(i);
    for (const i of sumaDeOtrasFilas(esquema, r.datos ?? [])) dosFilas.add(i);
    for (const i of retoqueDeLaAlternativa1(esquema, r.datos ?? [])) dosFilas.add(i);
    for (const i of renglonRepetido(esquema, r.datos ?? [], texto)) dosFilas.add(i);
    const otraAlt = mismaLineaEnDosAlternativas(esquema, r.datos ?? [], texto);
    avisos.push(...otraAlt.avisos);
    const otros = (campo) => {
      const m = valoresDe.get(campo);
      if (!m) return null;
      const set = new Set([...m].filter(([id]) => id !== a.id).flatMap(([, v]) => [...v]));
      return set.size ? set : null;
    };
    const corridas = filasCorridas(esquema, r.datos ?? [], otros);
    if (corridas.aviso) avisos.push(`${a.nombre}: ${corridas.aviso}`);
    for (let [i, dato] of (r.datos ?? []).entries()) {
      if (!esquema.porId.has(dato.campo) || copias.has(i) || sinNombrar.has(i) || dosFilas.has(i) || otraAlt.fuera.has(i)) continue;
      if (corridas.destino.has(i)) dato = { ...dato, campo: corridas.destino.get(i) };
      const campo = esquema.porId.get(dato.campo);
      // Los archivos dicen que hay una sola alternativa: un dato de la alternativa 2 (o 3) es de la 1 mal puesto.
      if (unaSola && (alternativaDe(esquema, campo) ?? 1) >= 2) {
        deOtraAlternativa++;
        continue;
      }
      // El rótulo de la fila copiado como dato, o un valor que la propia IA dice que dedujo o que no está
      // explícito (análisis anteriores a esas reglas): no se propone. Tampoco un dato sin cita ni nota: no hay
      // de dónde sale (un «No» de un escaneado sin nada escrito al lado).
      const tras = textoTrasRotulo(campo, dato.valor, dato.cita, texto);
      if (tras) dato = { ...dato, valor: tras };
      if (campo.validacion?.tipo !== 'lista' && esRotulo(campo, dato.valor)) continue;
      if (!String(dato.cita ?? '').trim() && !String(dato.nota ?? '').trim()) continue;
      if (notaDudosa(dato.nota, campo) || negativoPorAusencia(dato.valor, dato.nota) || sinDato(String(dato.valor ?? '')) || sinDato(dato.cita) || (codigoSinCita(dato.valor, dato.cita, texto) && !citaNombraCodigo(campo, dato.valor, dato.cita)) || ceroPorRaya(dato.valor, dato.cita)) continue;
      if (socialSinRespaldo(campo, { texto, resumen: r.resumen ?? '', cita: dato.cita, nota: dato.nota })) continue;
      if (texto && typeof dato.valor === 'string') dato = { ...dato, valor: comoEnDocumento(dato.valor, texto) };
      const enUnidad = cantidadEnUnidad(campo, dato.valor);
      if (enUnidad !== null) dato = { ...dato, valor: enUnidad };
      if (guionSinNombrar(campo, dato) || noAplicaEnCondicional(campo, dato) || adjuntoSinDecir(campo, dato) || niegaLoPedido(campo, dato) || cifraEnExplicacion(campo, dato) || ceroInventado(dato, texto) || esNombreDeArchivo(dato.valor, nombresDeArchivos)) continue;
      // Regla deducida de las fórmulas (tipos.mjs): el archivo pudo analizarse antes de tenerla.
      const ok = deducida(campo, dato.valor, dato.cita, `${campo.celda}`, rechazados);
      if (!ok) continue;
      const d = enMonto(campo, ok === true ? dato : { ...dato, valor: ok.valor }, actuales, avisos, esperan);
      if (!d) continue;
      const opciones = porCampo.get(d.campo) ?? [];
      agregarOpcion(opciones, d.valor, fuenteDe(a, d, r.corrige));
      porCampo.set(d.campo, opciones);
    }
    for (const t of r.totales ?? []) {
      const opciones = porControl.get(t.control) ?? [];
      agregarOpcion(opciones, t.valor, fuenteDe(a, t, r.corrige));
      porControl.set(t.control, opciones);
    }
    // Filas de tablas de este archivo, agrupadas por tabla.
    const deTabla = new Map();
    for (const f of r.filas ?? []) {
      if (!esquema.tablas.has(f.tabla)) continue;
      if (!deTabla.has(f.tabla)) deTabla.set(f.tabla, []);
      deTabla.get(f.tabla).push(f);
    }
    for (const [id, filas] of deTabla) {
      const tabla = esquema.tablas.get(id);
      const lista = porTabla.get(id) ?? [];
      const ks = claves(tabla, filas, (f, c) => f.valores[c]);
      const usadas = new Set(); // filas ya emparejadas con otra de este mismo archivo
      filas.forEach((f, i) => {
        const partes = partesDe(tabla, f, (x, c) => x.valores[c]);
        let fila = lista.find((x) => x.clave === ks[i] && !usadas.has(x)) ?? masParecida(partes, lista, usadas);
        if (!fila) lista.push((fila = { clave: ks[i], partes, valores: {} }));
        usadas.add(fila);
        for (const [col, v] of Object.entries(f.valores)) {
          const c = tabla.columnas.find((x) => x.col === col);
          const ok = deducida(c, v, f.cita, `${tabla.titulo ?? tabla.id} · ${c?.nombre ?? col}`, rechazados);
          if (ok) agregarOpcion((fila.valores[col] ??= []), ok === true ? v : ok.valor, fuenteDe(a, f, r.corrige));
        }
      });
      porTabla.set(id, lista);
    }
  }

  for (const [a, r] of exactos)
    for (const d of r.datos) {
      if (!esquema.porId.has(d.campo)) continue;
      const opciones = porCampo.get(d.campo) ?? [];
      agregarOpcion(opciones, d.valor, fuenteDe(a, d));
      porCampo.set(d.campo, opciones);
    }

  if (deOtraAlternativa)
    avisos.push(
      `Los archivos dicen que el proyecto tiene una sola alternativa (${unaSola.nombre}: «${unaSola.cita}»): no se ${deOtraAlternativa === 1 ? 'propone 1 dato' : `proponen ${deOtraAlternativa} datos`} de la alternativa 2.`,
    );
  // Matrices con un establecimiento por columna: qué columna es de quién lo dicen otras celdas de la ficha.
  if (esquema.matrices?.length) {
    const codigoDe = (id) => {
      const c = esquema.porId.get(id);
      return porCampo.get(id)?.[0]?.valor ?? (c ? actuales.get(c.hoja ?? esquema.hoja)?.get(c.celda) : null);
    };
    for (const a of adjuntos) {
      const { r = null, texto = null } = leidos.get(a.id) ?? {};
      if (!r || !texto) continue;
      const { datos, cubiertos } = marcasPorCodigo(esquema, texto, codigoDe);
      for (const id of cubiertos) {
        const quedan = (porCampo.get(id) ?? []).map((o) => ({ ...o, fuentes: o.fuentes.filter((f) => f.adjunto !== a.id) })).filter((o) => o.fuentes.length);
        if (quedan.length) porCampo.set(id, quedan);
        else porCampo.delete(id);
      }
      for (const d of datos) {
        const opciones = porCampo.get(d.campo) ?? [];
        agregarOpcion(opciones, d.valor, fuenteDe(a, d, r.corrige));
        porCampo.set(d.campo, opciones);
      }
    }
  }
  avisos.push(...periodoNombrado(esquema, porCampo, actuales));
  mismoDato(esquema, porCampo);
  marcasPorSustento(esquema, porCampo, actuales);

  // Desempate: un número que también aparece en otros campos de la ficha está corroborado (ej. la población
  // afectada 325 coincide con la capacidad actual y los beneficiarios; 318 no aparece en otro lado).
  const camposDeNumero = new Map(); // número → ids de campos donde aparece
  for (const [id, opciones] of porCampo) {
    for (const o of opciones) {
      const n = numeroDe(o.valor);
      if (n === null || n < 10 || (n >= 1900 && n <= 2100)) continue; // ni conteos chicos ni años
      if (!camposDeNumero.has(n)) camposDeNumero.set(n, new Set());
      camposDeNumero.get(n).add(id);
    }
  }
  const eco = (id, o) => {
    const n = numeroDe(o.valor);
    const ids = n === null ? null : camposDeNumero.get(n);
    return ids ? ids.size - (ids.has(id) ? 1 : 0) : 0;
  };

  // Desempate: un valor que llega con el resto de su fila (el archivo trae la tabla: total, existentes, a
  // demoler) pesa más que una mención suelta ("2 aulas de madera inhabitables" no es el total de aulas).
  // Cuentan los pares valor-cita distintos: la misma frase copiada en dos celdas de la fila (alternativa 1 y 2)
  // no es una fila completa; dos marcas con su propia cita sí son dos datos.
  const porFila = new Map(); // "adjunto|hoja|fila" → pares valor|cita distintos que trae ese archivo para esa fila
  for (const [id, opciones] of porCampo) {
    const c = esquema.porId.get(id);
    if (!Number.isInteger(c?.fila)) continue;
    for (const o of opciones)
      for (const f of o.fuentes) {
        const k = `${f.adjunto}|${c.hoja}|${c.fila}`;
        if (!porFila.has(k)) porFila.set(k, new Set());
        porFila.get(k).add(`${clave(String(o.valor))}|${clave(String(f.cita ?? ''))}`);
      }
  }
  const conSuFila = (c, o) => Math.max(0, ...o.fuentes.map((f) => (porFila.get(`${f.adjunto}|${c.hoja}|${c.fila}`)?.size ?? 1) - 1));

  // Desempate: en un campo que pide un documento (acta, resolución, oficio…), el valor que lo identifica
  // (número o fecha) responde mejor que una mención genérica («según el documento de estructuración»). Lo que
  // pide el campo es su rótulo o el último nivel de su columna: «PARTIDA REGISTRAL · DOCUMENTO DE ARREGLO
  // INSTITUCIONAL · Pasos a seguir, cronograma…» pide los pasos, no un documento.
  const pide = (c) => String(c.etiqueta || String(c.columna ?? '').split(' · ').pop() || c.nombre || esquema.nombre(c) || '');
  const identifica = (c, o) =>
    typeof o.valor === 'string' && PIDE_DOCUMENTO.test(clave(pide(c))) && IDENTIFICA_DOCUMENTO.test(o.valor) ? 1 : 0;

  // Desempate: en un campo que pide una descripción («Descripción y características del terreno»), la que trae
  // más datos concretos (dirección, lote, área, códigos: lo que lleva cifras) responde mejor que una frase
  // general («Terreno nuevo en el distrito de Pachacámac…»). Solo textos libres largos.
  const DESCRIBE = /descripci|caracteristic|detall|explic|sustent|justific/;
  const detalla = (c, o) => {
    if (c.validacion || typeof o.valor !== 'string' || o.valor.length < 60) return 0;
    if (!DESCRIBE.test(clave([c.etiqueta, c.columna, c.fila_texto, esquema.nombre(c)].filter(Boolean).join(' ')))) return 0;
    return new Set(o.valor.match(/\S*\d\S*/g) ?? []).size;
  };

  // Desempate: la cita que nombra el campo lo responde de forma directa («número de periodos: 12»); un
  // valor sacado de otra frase («fase de ejecución de 23 meses») es una lectura indirecta.
  const nombra = (c, o) => {
    const palabras = palabrasDeRotulo(c);
    if (!palabras.length) return 0;
    return Math.max(0, ...o.fuentes.map((f) => {
      const cita = ` ${clave(sinSiglas(f.cita ?? '')).replace(/[^a-z0-9ñ]+/g, ' ')} `;
      return palabras.filter((w) => cita.includes(` ${w}`)).length;
    }));
  };

  // Desempate: en un texto libre, el valor que dice lo mismo que otro y algo más («Portada de Manchay» frente
  // a «Manchay») lo precisa: va primero. No en las listas: «MEJORAMIENTO Y AMPLIACIÓN» no precisa a
  // «AMPLIACIÓN», es otra opción.
  const palabrasDe = (v) => new Set(clave(String(v)).replace(/[^a-z0-9ñ]+/g, ' ').split(' ').filter((w) => w.length >= 3));
  const precisa = (c, o, opciones) => {
    if (c.validacion || typeof o.valor !== 'string') return 0;
    const mias = palabrasDe(o.valor);
    return opciones.filter((x) => {
      if (x === o || typeof x.valor !== 'string') return false;
      const otras = palabrasDe(x.valor);
      return otras.size > 0 && otras.size < mias.size && [...otras].every((w) => mias.has(w));
    }).length;
  };

  // Desempate: en un texto libre, el valor que dice lo que trae su cita (sus palabras, por su raíz, están en
  // ella) va antes que uno que la IA armó con más de lo que la cita dice: «Inscribir la transferencia del predio
  // a favor del MINSA; la partida aún figura a nombre de la municipalidad», citando solo «la partida aún figura a
  // nombre de la municipalidad», frente a «Inscribir la transferencia… ante SUNARP en 6 meses», con su cita. Se
  // cuenta en décimos, para que dos valores casi igual de respaldados no se desempaten por una palabra.
  const raices = (v) => new Set([...palabrasDe(v)].filter((w) => w.length >= 4).map((w) => w.slice(0, 6)));
  const apoyada = (c, o) => {
    if (c.validacion || typeof o.valor !== 'string' || o.valor.length < 20) return 0;
    const mias = [...raices(o.valor)];
    if (mias.length < 3) return 0;
    return Math.max(0, ...o.fuentes.map((f) => {
      const cita = raices(f.cita ?? '');
      return Math.floor((mias.filter((w) => cita.has(w)).length / mias.length) * 10);
    }));
  };

  // Un texto sin cifras de un archivo que corrige a otros (fe de erratas) solo pasa delante si ninguna otra opción
  // lo precisa: «Acta de Compromiso de O&M», nombrada de paso en el correo que corrige el monto anual, no
  // corrige el documento «Acta de Compromiso N° 027-2026-DIRIS-LS/DG».
  const contiene = (x, o) => {
    if (typeof x.valor !== 'string' || typeof o.valor !== 'string') return false;
    const mias = palabrasDe(o.valor);
    const suyas = palabrasDe(x.valor);
    return mias.size > 0 && mias.size < suyas.size && [...mias].every((w) => suyas.has(w));
  };
  const corrigeEste = (c, o, opciones) => {
    if (!corrigeAqui(o, opciones)) return 0;
    if (typeof o.valor !== 'string' || numeroDe(o.valor) !== null) return 1;
    const otra = opciones.some((x) => x !== o && !corrige(x) && ((identifica(c, x) && !identifica(c, o)) || contiene(x, o)));
    return otra ? 0 : 1;
  };

  // Desempate: en un campo de una alternativa, la opción cuya línea es de esa alternativa (la nombra o está bajo
  // su título: «Cronograma de la alternativa 2: inicio 01/04/2027») va antes que una que no dice de cuál es, y
  // esta antes que una de otra alternativa.
  const altDeFuente = new Map();
  const deSuAlternativa = (c, o) => {
    const n = alternativaDe(esquema, c);
    if (!n) return 0;
    let r = 0;
    for (const f of o.fuentes) {
      const k = `${f.adjunto}|${f.cita ?? ''}`;
      if (!altDeFuente.has(k)) altDeFuente.set(k, alternativaDeLinea(leidos.get(f.adjunto)?.texto ?? null, f.cita ?? ''));
      const a = altDeFuente.get(k);
      if (a === n) return 1;
      if (typeof a === 'number') r = -1;
    }
    return r;
  };

  const campos = [];
  let yaIguales = 0;

  /** Agrega una celda a la propuesta si su valor no está ya escrito. */
  function proponer(c, opciones, extra = {}, { ordenar = true } = {}) {
    // Celda de prosa con encabezado de fábrica (campo con «encabezado»: true; el encabezado es su «ejemplo»): el
    // texto va debajo del encabezado, en la misma celda, y el encabezado solo cuenta como celda vacía.
    if (c.encabezado && typeof c.ejemplo === 'string' && c.ejemplo.trim())
      for (const o of opciones) o.valor = conEncabezado(c.ejemplo, o.valor, c.nombre ?? esquema.nombre(c));
    // Primero la de un archivo que corrige a otros (fe de erratas); luego la de la alternativa del campo; luego la que identifica el documento
    // que se pide o precisa a otra (una mención genérica no la contradice: «Acta de compromiso (archivo 10)»
    // frente a «Acta de Compromiso N.° 018-2026…»); luego la más respaldada; a igual respaldo, la descripción
    // con más datos, el texto que dice lo que trae su cita, la que llega con el resto de su fila y después la
    // corroborada por otros campos.
    if (ordenar)
      opciones.sort(
        (x, y) =>
          corrigeEste(c, y, opciones) - corrigeEste(c, x, opciones) ||
          deLaFicha(y) - deLaFicha(x) ||
          deSuAlternativa(c, y) - deSuAlternativa(c, x) ||
          identifica(c, y) - identifica(c, x) ||
          precisa(c, y, opciones) - precisa(c, x, opciones) ||
          respaldo(y, opciones) - respaldo(x, opciones) ||
          detalla(c, y) - detalla(c, x) ||
          apoyada(c, y) - apoyada(c, x) ||
          conSuFila(c, y) - conSuFila(c, x) ||
          nombra(c, y) - nombra(c, x) ||
          eco(c.id, y) - eco(c.id, x),
      );
    const actual = actuales.get(c.hoja)?.get(c.celda);
    // Vacío también si conserva el valor que trae el formato en blanco (0, "-", un texto de ejemplo).
    const esVacia = vacia(actual) || (c.ejemplo && iguales(actual, c.ejemplo)) || (actual === 0 && !c.ejemplo);
    // La celda ya dice lo que trae alguna opción: está resuelta. Salvo que la primera sea de un archivo
    // que corrige a otros (fe de erratas) y la celda conserve el valor que ese archivo reemplaza, o que lo
    // que dice sea lo del formato en blanco ("SALUD" de ejemplo) y los archivos no coincidan: nadie eligió.
    const corregir = actual !== undefined && corrigeEste(c, opciones[0], opciones) && !iguales(opciones[0].valor, actual);
    // En un Formato 7A manda la ficha de la que sale: si ella dice otra cosa, que otro archivo coincida no basta.
    const contraLaFicha = !esVacia && opciones.some(deLaFicha) && !opciones.some((o) => deLaFicha(o) && iguales(o.valor, actual));
    if (actual !== undefined && !corregir && !contraLaFicha && opciones.some((o) => iguales(o.valor, actual)) && !(esVacia && opciones.length > 1)) {
      yaIguales++;
      return false;
    }
    campos.push({
      id: c.id,
      hoja: c.hoja,
      celda: c.celda,
      rango: c.rango,
      fila: c.fila,
      col: c.col,
      filaFin: c.filaFin,
      colFin: c.colFin,
      seccion: c.seccion,
      nombre: c.nombre ?? esquema.nombre(c),
      opciones,
      actual: esVacia ? null : actual,
      estado: esVacia ? 'nuevo' : 'distinto',
      conflicto: opciones.length > 1,
      ...extra,
    });
    return true;
  }

  // Fechas del cronograma, calculadas en código. Un dato "maestro" (no se escribe) muestra el
  // cronograma; si los archivos no coinciden en el inicio, se elige ahí y todas las fechas lo siguen
  // (la opción i de cada fecha corresponde al escenario i). La fecha de inicio de 16.2 también lo sigue.
  const cfg = esquema.cronograma;
  const d = cfg ? derivarCronograma({ cfg, porCampo, hoja: actuales.get(esquema.hoja) ?? new Map(), porId: esquema.porId }) : null;

  avisos.push(...marcasOpuestas(esquema, porCampo));

  for (const id of esquema.orden) {
    const opciones = porCampo.get(id);
    const c = esquema.porId.get(id);
    if (opciones && !c.virtual && !(d && id === cfg.inicio)) proponer(c, opciones);
  }

  if (d) {
    avisos.push(...d.avisos);
    let primera = null;
    let primeraEsInicio = false; // el dato maestro va junto a las fechas de 15.2 (o en 16.2 si no hay)
    for (const { campo, valores, inicio } of d.celdas) {
      const opciones = valores.map((valor, i) => ({ valor, fuentes: d.escenarios[i].fuentes }));
      const nombre = inicio ? esquema.nombre(campo) : `${esquema.nombre(campo)} (fila ${campo.fila})`;
      const ok = proponer({ ...campo, nombre }, opciones, { conflicto: false, sigue: MAESTRO }, { ordenar: false });
      if (ok && (!primera || (primeraEsInicio && !inicio))) [primera, primeraEsInicio] = [campo, !!inicio];
    }
    if (primera) {
      campos.push({
        id: MAESTRO,
        hoja: esquema.hoja,
        celda: primera.celda,
        rango: primera.celda,
        fila: primera.fila,
        col: 0,
        filaFin: primera.fila,
        colFin: 0,
        seccion: cfg.seccion,
        nombre: 'Cronograma del proyecto (de aquí salen las fechas de inicio y término de cada fila)',
        opciones: d.escenarios,
        actual: null,
        estado: 'nuevo',
        conflicto: d.escenarios.length > 1,
        virtual: true,
      });
    }
  }

  avisos.push(...partesDeOtraLinea(esquema, campos, actuales));
  avisos.push(...agruparPeriodos(esquema, campos, actuales, () => yaIguales++));
  avisos.push(...fueraDePeriodos(esquema, campos, actuales));

  for (const [id, filas] of porTabla) {
    const t = esquema.tablas.get(id);
    const hoja = actuales.get(t.hoja) ?? new Map();
    // Filas ya escritas en la hoja: conservan su lugar.
    // Las filas que la ficha oculta no se usan (nadie las vería).
    const ocultas = new Set(t.ocultas ?? []);
    const escritas = [];
    for (let r = t.filaIni; r <= t.filaFin; r++) {
      if (ocultas.has(r)) continue;
      if (t.columnas.some((c) => !vacia(hoja.get(`${c.col}${r}`)))) escritas.push(r);
    }
    const ks = claves(t, escritas, (r, c) => hoja.get(`${c}${r}`));
    const filaDe = new Map(escritas.map((r, i) => [ks[i], r]));
    const enHoja = escritas.map((r) => ({ r, partes: partesDe(t, r, (x, c) => hoja.get(`${c}${x}`)) }));
    const tomadas = new Set(); // filas de la hoja ya emparejadas
    for (const f of filas) {
      const r = filaDe.get(f.clave);
      if (r !== undefined) tomadas.add(enHoja.find((x) => x.r === r));
    }
    const ocupadas = new Set([...escritas, ...ocultas]);
    let libre = t.filaIni;
    let sinLugar = 0;
    // Columnas con las que el formato calcula cada fila (área × costo, cantidad × precio…): una fila sin
    // alguna de ellas queda en 0 y puede romper fórmulas de otras hojas, así que no se marca sola.
    const necesarias = calculan?.(t.hoja, t.filaIni, t.columnas.map((c) => c.col)) ?? [];
    const incompletas = [];
    for (const f of filas) {
      let r = filaDe.get(f.clave);
      if (r === undefined) {
        const parecida = masParecida(f.partes, enHoja, tomadas);
        if (parecida) {
          tomadas.add(parecida);
          r = parecida.r;
        }
      }
      if (r === undefined) {
        while (libre <= t.filaFin && ocupadas.has(libre)) libre++;
        if (libre > t.filaFin) {
          sinLugar++;
          continue;
        }
        r = libre;
        ocupadas.add(r);
      }
      const n = r - t.filaIni + 1;
      // Rótulo de la fila para la revisión: el primer texto de la clave (nombre del ambiente, artículo…).
      const etq = t.clave.map((c) => f.valores[c]?.[0]?.valor).find((v) => typeof v === 'string') ?? '';
      const desde = campos.length;
      for (const col of t.columnas) {
        const opciones = f.valores[col.col];
        if (!opciones) continue;
        const celda = `${col.col}${r}`;
        proponer(
          {
            id: `${t.codigo}!${celda}`,
            hoja: t.hoja,
            celda,
            rango: col.colFin !== col.col ? `${celda}:${col.colFin}${r}` : celda,
            fila: r,
            col: colNum(col.col),
            filaFin: r,
            colFin: colNum(col.colFin),
            seccion: t.id,
            nombre: `Fila ${n}${etq ? ` (${String(etq).slice(0, 50)})` : ''} · ${col.nombre}`,
            ejemplo: '',
          },
          opciones,
          { tabla: t.id, filaTabla: n },
        );
      }
      const faltan = necesarias.filter((col) => !f.valores[col] && vacia(hoja.get(`${col}${r}`)));
      if (faltan.length && campos.length > desde) {
        const nombres = faltan.map((col) => t.columnas.find((c) => c.col === col)?.nombre ?? col);
        for (const c of campos.slice(desde)) c.incompleta = nombres;
        incompletas.push(`fila ${n}${etq ? ` (${String(etq).slice(0, 50)})` : ''}: falta ${nombres.map((x) => `«${x}»`).join(', ')}`);
      }
    }
    if (incompletas.length)
      avisos.push(
        `${t.titulo}: ${incompletas.length === 1 ? 'una fila viene incompleta' : `${incompletas.length} filas vienen incompletas`} en tus archivos (${incompletas.slice(0, 4).join('; ')}${incompletas.length > 4 ? '…' : ''}). El formato calcula con ese dato: sin él la fila queda en 0 y puede dar errores en otras partes de la ficha, así que no se marca sola. Complétala o déjala sin llenar.`,
      );
    if (sinLugar) avisos.push(`${t.titulo}: ${sinLugar} filas no caben (la tabla admite ${t.filaFin - t.filaIni + 1 - ocultas.size}).`);
  }

  // Orden de escritura: primero las celdas que deciden el camino de la ficha (de la decisión más alta a la
  // más baja: si cambian, cambia lo demás), luego las de `primero`, la hoja principal y cada anexo, de
  // arriba a abajo.
  for (const c of campos) if (decisivas.has(`${c.hoja}!${c.celda}`)) c.decide = true;
  const pos = new Map(campos.map((c) => [c.id, [decisivas.get(`${c.hoja}!${c.celda}`) ?? 1e9, ...esquema.posicion(c)]]));
  campos.sort((a, b) => {
    const x = pos.get(a.id);
    const y = pos.get(b.id);
    return x[0] - y[0] || x[1] - y[1] || x[2] - y[2] || x[3] - y[3] || x[4] - y[4];
  });

  // Bloques con algún dato (propuesto o ya escrito igual): cada campo sabe su bloque (no basta cortar el
  // numeral en el primer punto: en otras fichas un bloque es "E1.1.3.4" o una hoja anexa).
  const conDatos = new Set();
  for (const c of campos) conDatos.add(c.tabla ? esquema.bloqueDe(c.tabla) : esquema.bloqueDe(c.id));
  for (const id of porCampo.keys()) conDatos.add(esquema.bloqueDe(id));
  const sinDatos = [...esquema.bloques.keys()]
    .filter((b) => esquema.tieneBloque(b) && !conDatos.has(b))
    .map((b) => ({ id: b, titulo: esquema.titulos.get(b) ?? '', ...lugarDeBloque(esquema, b) }));

  totalDeSuRegistro(esquema, porControl, campos, actuales);
  // Con una sola alternativa, el total que un archivo dio para la 2 es el de la 1 leído dos veces: no hay qué cuadrar.
  const cuadres = cuadrar(esquema, porControl, actuales, campos).filter((k) => !unaSola || (alternativaDeTexto(k.nombre) ?? 1) < 2);

  // Títulos de los grupos de los anexos (los de la hoja principal salen de la guía).
  const titulos = {};
  for (const c of campos) if (c.hoja !== esquema.hoja) titulos[c.seccion] = esquema.titulos.get(c.seccion) ?? c.seccion;

  return {
    hoja: esquema.hoja,
    hojas: esquema.hojas,
    titulos,
    archivos,
    campos,
    resumen: {
      propuestos: campos.length,
      nuevos: campos.filter((c) => c.estado === 'nuevo').length,
      distintos: campos.filter((c) => c.estado === 'distinto').length,
      conflictos: campos.filter((c) => c.conflicto).length,
      yaIguales,
      porHoja: Object.fromEntries(esquema.hojas.map((h) => [h, campos.filter((c) => c.hoja === h).length])),
    },
    sinDatos,
    avisos: rechazados.length
      ? [
          ...avisos,
          `${rechazados.length === 1 ? 'Un dato' : `${rechazados.length} datos`} de tus archivos no se ${rechazados.length === 1 ? 'propone' : 'proponen'} porque ${rechazados.length === 1 ? 'es' : 'son'} texto donde la ficha calcula con un número: ${rechazados.slice(0, 4).join('; ')}${rechazados.length > 4 ? '…' : ''}.`,
        ]
      : avisos,
    esperan: [...esperan],
    cuadres,
  };
}

const numeroDeCelda = (v) => (typeof v === 'number' ? v : typeof v === 'string' && v.trim() !== '' && Number.isFinite(Number(v)) ? Number(v) : null);
const lineaDe = (f) => `${f.adjunto ?? f.nombre}|${clave(f.cita ?? '').replace(/[^a-z0-9ñ]+/g, ' ').trim()}`;

/**
 * Filas con total y desglose (esquema.sumasDeFila, de los controles del formato): si con lo propuesto la fila
 * no cuadra y las partes que vienen de la misma línea del documento que el total sí cuadran con él, las otras
 * partes son de otra fila (la «única aula multiedad» que cayó en la fila de la dirección) y se quitan de la
 * propuesta. Si no queda claro cuáles sobran, no se toca nada: la revisión mostrará el control.
 * Quita de `campos` lo que sobra y devuelve los avisos.
 */
export function partesDeOtraLinea(esquema, campos, actuales) {
  const avisos = [];
  const propuesto = new Map(campos.map((c) => [c.id, c]));
  const quitar = new Set();
  for (const r of esquema.sumasDeFila ?? []) {
    const t = propuesto.get(r.total);
    const valorTotal = t ? numeroDeCelda(t.opciones[0]?.valor) : null;
    if (valorTotal === null) continue;
    const valor = (id) => {
      const c = propuesto.get(id);
      if (c) return numeroDeCelda(c.opciones[0]?.valor) ?? 0;
      const campo = esquema.porId.get(id);
      return numeroDeCelda(actuales.get(campo?.hoja ?? esquema.hoja)?.get(campo?.celda)) ?? 0;
    };
    const suma = r.partes.reduce((s, id) => s + valor(id), 0);
    if (Math.abs(suma - valorTotal) < 1e-6) continue;
    // Otra opción del total cuadra con el desglose y viene de la misma línea que las partes (la fila completa
    // del cuadro, «10 | 0 | 0 | 4 | 0 | 6»): esa es la del total; la primera era una mención suelta («4 SS.HH.
    // que se remodelan»). Va primero y no se quita ninguna parte.
    const lineasPartes = new Set(r.partes.flatMap((id) => (propuesto.get(id)?.opciones[0]?.fuentes ?? []).map(lineaDe)));
    const cuadra = t.opciones.findIndex(
      (o, i) => i > 0 && Math.abs((numeroDeCelda(o.valor) ?? NaN) - suma) < 1e-6 && o.fuentes.some((f) => lineasPartes.has(lineaDe(f))),
    );
    if (cuadra > 0) {
      const [o] = t.opciones.splice(cuadra, 1);
      t.opciones.unshift(o);
      const campo = esquema.porId.get(r.total);
      avisos.push(
        `${campo?.seccion ?? ''} «${String(campo?.etiqueta ?? r.total).slice(0, 60)}»: se propone primero ${r.total} = ${o.valor}, que cuadra con el desglose de su línea («${String(o.fuentes[0]?.cita ?? '').slice(0, 70)}»); ${valorTotal} queda como la otra opción.`,
      );
      continue;
    }
    const lineas = new Set((t.opciones[0]?.fuentes ?? []).map(lineaDe));
    const otras = r.partes.filter((id) => {
      const c = propuesto.get(id);
      return c && valor(id) !== 0 && !(c.opciones[0]?.fuentes ?? []).some((f) => lineas.has(lineaDe(f)));
    });
    if (!otras.length) continue;
    const sinOtras = r.partes.filter((id) => !otras.includes(id)).reduce((s, id) => s + valor(id), 0);
    if (Math.abs(sinOtras - valorTotal) >= 1e-6) continue;
    for (const id of otras) quitar.add(id);
    const campo = esquema.porId.get(r.total);
    const cita = String(propuesto.get(otras[0]).opciones[0]?.fuentes?.[0]?.cita ?? '').slice(0, 70);
    avisos.push(
      `${campo?.seccion ?? ''} «${String(campo?.etiqueta ?? r.total).slice(0, 60)}»: no se ${otras.length === 1 ? 'propone' : 'proponen'} ${otras.map((id) => `${id} = ${valor(id)}`).join(' y ')}. ${otras.length === 1 ? 'Viene' : 'Vienen'} de otra línea del documento${cita ? ` («${cita}»)` : ''} y con ${otras.length === 1 ? 'ese valor' : 'esos valores'} la fila no cuadra con su total (${r.total} = ${valorTotal}), que sí cuadra con lo demás de su línea.`,
    );
  }
  if (quitar.size)
    for (let i = campos.length - 1; i >= 0; i--) if (quitar.has(campos[i].id)) campos.splice(i, 1);
  return avisos;
}

const enRango = (rango, fila, col) => {
  const [a, b = a] = rango.split(':');
  const pa = /^([A-Z]+)(\d+)$/.exec(a);
  const pb = /^([A-Z]+)(\d+)$/.exec(b);
  return !!pa && !!pb && fila >= +pa[2] && fila <= +pb[2] && col >= colNum(pa[1]) && col <= colNum(pb[1]);
};

/**
 * Cronograma más largo que las columnas del formato (plantilla.json → llenado.periodos): el documento da 17
 * meses y el formato tiene 12 columnas de periodos. Se propone en la unidad mayor (trimestres: 6), que es lo
 * que pide el instructivo («tipo de periodo: mes o trimestre»), con la cuenta a la vista. No se agrupa si
 * también hay montos por periodo propuestos sin sumar de tres en tres (`montosAgrupados`): eso lo avisa la revisión.
 * Si, ya convertido, la ficha dice lo mismo (se llenó con esta misma regla), el dato no se propone: no hay
 * nada distinto (`alIgualar` se llama por cada uno). Cambia `campos` y devuelve los avisos.
 */
export function agruparPeriodos(esquema, campos, actuales, alIgualar = () => {}) {
  const avisos = [];
  const porId = new Map(campos.map((c) => [c.id, c]));
  for (const p of esquema.periodos ?? []) {
    const cn = porId.get(p.numero);
    const n = cn ? numeroDeCelda(cn.opciones[0]?.valor) : null;
    if (n === null || n <= p.max) continue;
    const campoTipo = esquema.porId.get(p.tipo);
    if (!campoTipo) continue;
    const ct = porId.get(p.tipo);
    const tipo = ct ? ct.opciones[0]?.valor : actuales.get(campoTipo.hoja ?? esquema.hoja)?.get(campoTipo.celda);
    const regla = p.agrupar?.[clave(String(tipo ?? '')).trim()];
    if (!regla?.en || !regla.de) continue;
    const m = Math.ceil(n / regla.de);
    if (m > p.max) continue;
    const hoja = esquema.porId.get(p.numero)?.hoja ?? esquema.hoja;
    const conMontos = campos.some((c) => !c.tabla && c.hoja === hoja && (p.montos ?? []).some((r) => enRango(r, c.fila, c.col)) && !c.opciones[0]?.fuentes.some((f) => f.agrupado));
    if (conMontos) continue;
    const nota = `El documento da ${n} ${tipo}, pero el cronograma del formato tiene ${p.max} columnas de periodos: se expresa en ${regla.en}, ${m} (${n} ÷ ${regla.de}, redondeado hacia arriba).`;
    const conNota = (fuentes) => fuentes.map((f) => (f.nota?.startsWith(nota) ? f : { ...f, nota: f.nota ? `${nota} ${f.nota}` : nota }));
    // Cada opción del número de periodos que no entra pasa a la unidad mayor (las que ya caben se quedan).
    const opciones = [];
    for (const o of cn.opciones) {
      const v = numeroDeCelda(o.valor);
      const nuevo = v !== null && v > p.max ? { valor: Math.ceil(v / regla.de), fuentes: conNota(o.fuentes) } : o;
      const igual = opciones.find((x) => iguales(x.valor, nuevo.valor));
      if (igual) igual.fuentes.push(...nuevo.fuentes);
      else opciones.push(nuevo);
    }
    cn.opciones = opciones;
    cn.conflicto = opciones.length > 1;
    const fuentes = conNota(cn.opciones[0].fuentes);
    if (ct) {
      ct.opciones = [{ valor: regla.en, fuentes }];
      ct.conflicto = false;
    } else {
      const actual = actuales.get(campoTipo.hoja ?? esquema.hoja)?.get(campoTipo.celda);
      campos.push({
        id: campoTipo.id,
        hoja: campoTipo.hoja ?? esquema.hoja,
        celda: campoTipo.celda,
        rango: campoTipo.rango,
        fila: campoTipo.fila,
        col: campoTipo.col,
        filaFin: campoTipo.filaFin,
        colFin: campoTipo.colFin,
        seccion: campoTipo.seccion,
        nombre: campoTipo.nombre ?? esquema.nombre(campoTipo),
        opciones: [{ valor: regla.en, fuentes }],
        actual: vacia(actual) ? null : actual,
        estado: vacia(actual) ? 'nuevo' : 'distinto',
        conflicto: false,
      });
    }
    avisos.push(`${campoTipo.seccion}: ${nota}`);
    // La ficha ya dice lo convertido: no es un dato distinto (antes se comparó con el valor sin convertir).
    for (const id of [p.numero, p.tipo]) {
      const i = campos.findIndex((c) => c.id === id);
      const c = campos[i];
      if (!c || c.conflicto || vacia(c.actual) || !iguales(c.actual, c.opciones[0]?.valor)) continue;
      campos.splice(i, 1);
      alIgualar();
    }
  }
  return avisos;
}

/**
 * Monto en un periodo que el cronograma no tiene (plantilla.json → llenado.periodos): el documento da 10
 * periodos y la IA puso un monto en la columna del periodo 12 (leyó mal la columna de una imagen o de un
 * cuadro). No se propone y se avisa. El periodo sale del rótulo de la columna («· 12», «· Periodo 12»); el
 * número de periodos, de la propuesta (el mayor si hay varias opciones) o de la ficha. Si es mayor que las
 * columnas del formato, de eso se ocupa agruparPeriodos. Cambia `campos` y devuelve los avisos.
 */
export function fueraDePeriodos(esquema, campos, actuales) {
  const avisos = [];
  const periodoDe = (campo) => {
    const m = /^(?:periodo\s*)?(\d{1,2})$/i.exec(String(campo?.columna ?? '').split(' · ').pop().trim());
    return m ? Number(m[1]) : null;
  };
  for (const p of esquema.periodos ?? []) {
    const campoN = esquema.porId.get(p.numero);
    if (!campoN) continue;
    const hoja = campoN.hoja ?? esquema.hoja;
    const cn = campos.find((c) => c.id === p.numero);
    const valores = cn ? cn.opciones.map((o) => numeroDeCelda(o.valor)) : [numeroDeCelda(actuales.get(hoja)?.get(campoN.celda))];
    if (!valores.length || valores.some((v) => v === null || v < 1 || !Number.isInteger(v))) continue;
    const n = Math.max(...valores);
    if (n >= p.max) continue;
    const fuera = [];
    for (let i = campos.length - 1; i >= 0; i--) {
      const c = campos[i];
      if (c.tabla || c.hoja !== hoja || !(p.montos ?? []).some((r) => enRango(r, c.fila, c.col))) continue;
      const k = periodoDe(esquema.porId.get(c.id));
      if (k === null || k <= n) continue;
      fuera.unshift(`${c.id} (periodo ${k})`);
      campos.splice(i, 1);
    }
    if (fuera.length)
      avisos.push(`${campoN.seccion}: el cronograma tiene ${n} periodos y los archivos dan montos en un periodo mayor (${fuera.join(', ')}). No se proponen: revisa en qué periodo van.`);
  }
  return avisos;
}

/**
 * «Encabezado\ntexto», sin repetir el encabezado si el texto ya lo trae. Si la IA puso como primera línea el nombre
 * del campo («Atributo 1 del proyecto\nMejoramiento del…»: el documento no lo dice), esa línea se quita.
 */
export function conEncabezado(encabezado, valor, nombre = '') {
  let texto = String(valor ?? '').trim();
  if (!texto) return valor;
  const corto = clave(String(nombre).replace(/\s*\([^)]*\)\s*$/, '')).replace(/[:.]$/, '');
  const [primera, ...resto] = texto.split('\n');
  if (corto.length >= 6 && resto.join('').trim() && clave(primera).replace(/[:.]$/, '') === corto) texto = resto.join('\n').trim();
  const cab = encabezado.trim();
  return clave(texto).startsWith(clave(cab)) ? texto : `${cab}\n${texto}`;
}

/**
 * Un dato frente a la regla deducida de las fórmulas (ver tipos.mjs), que el archivo pudo no tener cuando
 * se analizó: true si no hay regla deducida o ya la cumple tal cual; { valor } si se ajusta ("2,210,297.43"
 * → 2210297.43); null si no sirve (un texto donde va un número), y entonces se anota en `rechazados`.
 */
function deducida(campo, valor, cita, nombre, rechazados) {
  if (!campo?.validacion?.inferido) return true;
  const r = validar(campo, valor, cita);
  if (!r.ok) {
    rechazados.push(`${nombre} «${String(valor).slice(0, 40)}»`);
    return null;
  }
  return iguales(r.valor, valor) ? true : { valor: r.valor };
}

/**
 * Cuadre de totales (Esquema.controles): el total que declaran los documentos frente al que calcula la
 * ficha con lo que ya tiene escrito. Va primero el total de un archivo que corrige a otros (fe de
 * erratas), luego el más respaldado. Estados:
 *   ok         coinciden (con margen de redondeo: 1 unidad o 0.05 %)
 *   pendiente  aún hay datos propuestos de ese numeral sin llenar: el total cambiará al llenarlos
 *   distinto   no hay nada pendiente y no coinciden: falta ubicar un costo o hay un dato mal leído
 */
function cuadrar(esquema, porControl, actuales, campos) {
  const out = [];
  for (const k of esquema.controles) {
    const opciones = porControl.get(k.id);
    if (!opciones?.length) continue;
    opciones.sort((x, y) => corrige(y) - corrige(x) || y.fuentes.length - x.fuentes.length);
    const documento = Number(opciones[0].valor);
    const crudo = actuales.get(k.hoja)?.get(k.celda);
    const ficha = typeof crudo === 'number' ? crudo : crudo === undefined || crudo === '' ? null : Number(crudo);
    const pendientes = campos.filter((c) => (c.tabla ? esquema.bloqueDe(c.tabla) : esquema.bloqueDe(c.id)) === k.bloque).length;
    const ok = ficha !== null && Number.isFinite(ficha) && Math.abs(ficha - documento) <= Math.max(1, Math.abs(documento) * 5e-4);
    out.push({
      id: k.id,
      nombre: k.nombre,
      hoja: k.hoja,
      celda: k.ver ?? k.celda,
      bloque: k.bloque,
      documento,
      ficha: Number.isFinite(ficha) ? ficha : null,
      opciones,
      pendientes,
      estado: ok ? 'ok' : pendientes ? 'pendiente' : 'distinto',
    });
  }
  return out;
}
