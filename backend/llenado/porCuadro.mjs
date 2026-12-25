// Lo que solo se puede ubicar o descartar cuando ya se leyeron todos los archivos. Cada caso tiene su configuración en la
// plantilla (`llenado`); sin ella no se hace nada:
//
// - `filasDe[].juegos[].grupo` y `.filas`: el cuadro de acciones está dividido por componentes («COST!B10» es el nombre
//   del componente 1 y «COST!B11:N20» sus acciones). Un archivo que no nombra los componentes (un cronograma) deja todas
//   sus acciones en el primero; aquí pasan a la fila que esa acción tiene en el archivo que sí los nombra.
// - `filasDe[].totales`: por cada cuadro, las columnas del cuadro de acciones con las que suma una fila del cronograma
//   ([["N"], ["J", "L"]]: el financiero suma el costo total; el físico, la cantidad o el metrado). Con eso se sabe qué
//   cuadro del documento es cuál y cada fila se lee por el nombre de su acción, con sus celdas vacías y agrupada en la
//   unidad mayor si el documento tiene más periodos que la ficha (`periodos[].agrupar`).
// - `cronogramas`: [{ "nombres": ["Expediente técnico", "Supervisión"], "totales": "COST!E59:E60", "cuadro":
//   "COST!D153:O154" }]: lo mismo para un cronograma cuyas filas tienen el nombre fijo en la ficha.
// - `ubigeos`: [{ "ubigeo": "AREA!S10:S19", "nombres": ["K", "G", "C"] }]: el código sale del distrito, la provincia y
//   el departamento de la misma fila cuando ningún archivo lo da.
// - `fechas`: ["GEST!B6:H42"]: cuadros de actividades con fechas. Una fila citada de un cronograma de montos por periodo
//   («Demolición | | | 27 200») no trae fechas: la IA las dedujo del mes de la columna y no se proponen.
// - `soloSi`: [{ "campos": ["HORI!L7:L11"], "con": "PROB!B101", "nombre": "alternativa 3" }]: datos de un elemento que
//   ningún archivo describe (`con` queda vacío), salvo que la cita lo nombre.
// - `deOtroCuadro`: [{ "campos": ["COST!B44:N47"], "cuadros": ["SOST!B18:O22", "AMBI!B9:I20"] }]: una fila del cuadro de
//   riesgos o de impactos no es además una acción del cuadro de costos (se sumaría dos veces). Se reconoce por la cita
//   y porque solo trae el nombre y el monto.
// - `conCifras`: [{ "filas": "BREC!B29:E34", "cifras": "BREC!F29:O34" }]: un archivo que no da ninguna cifra de ese cuadro
//   (solo menciona el servicio) no agrega filas que nadie más tiene.
// - `literales`: ["BREC!B9"]: textos largos. Si un archivo trae la frase y otro solo da pie a que la IA arme una, se
//   propone la del documento.
import { cuadrosPorPeriodos } from './agrupar.mjs';
import { filasNombradas } from './porNombre.mjs';
import { aNumero, clave, validar } from './valores.mjs';

const columna = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const letras = (n) => (n > 0 ? letras(Math.floor((n - 1) / 26)) + String.fromCharCode(65 + ((n - 1) % 26)) : '');
function rango(t) {
  const m = /^(?:([^!]+)!)?([A-Z]+)(\d+):([A-Z]+)(\d+)$/.exec(t);
  return { cod: m[1] ? `${m[1]}!` : '', c1: columna(m[2]), f1: +m[3], c2: columna(m[4]), f2: +m[5] };
}
const vacio = (v) => v === undefined || v === null || String(v).trim() === '';
const redondo = (x) => Math.round(x * 1e6) / 1e6;
const UNIDAD = { meses: 'mes', bimestres: 'bimestre', trimestres: 'trimestre', semestres: 'semestre', anos: 'ano', cuatrimestres: 'cuatrimestre' };

/** Valor de una celda: lo escrito en la ficha o, si no hay, lo que más archivos dicen (de `deEstos`, si se da). */
function lector(esquema, porArchivo, actuales, deEstos = null) {
  const votos = new Map();
  for (const [id, datos] of porArchivo)
    if (!deEstos || deEstos.has(id))
      for (const d of datos) {
        if (vacio(d.valor)) continue;
        if (!votos.has(d.campo)) votos.set(d.campo, new Map());
        const m = votos.get(d.campo);
        m.set(d.valor, (m.get(d.valor) ?? 0) + 1);
      }
  return (id) => {
    const c = esquema.porId.get(id);
    const escrito = c ? actuales.get(c.hoja)?.get(c.celda) : undefined;
    if (!vacio(escrito)) return escrito;
    return [...(votos.get(id) ?? [])].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
  };
}

/** Las filas de todos los juegos, en orden: { juego, fila, id del nombre }. */
const filasDeJuegos = (juegos) =>
  juegos.flatMap((j, n) => {
    const r = rango(j.nombres);
    return Array.from({ length: r.f2 - r.f1 + 1 }, (_, i) => ({ n, i, fila: r.f1 + i, id: `${r.cod}${letras(r.c1)}${r.f1 + i}` }));
  });

/** Las acciones de un archivo que no nombra los componentes, en el componente que les da el que sí los nombra. */
export function accionesEnSuGrupo(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  for (const { juegos, secundarias = [] } of esquema.filasDe ?? []) {
    if (!juegos.every((j) => j.filas) || !juegos.some((j) => j.grupo)) continue;
    const grupos = new Set(juegos.flatMap((j) => j.grupo ?? [])); // el último grupo puede tener el nombre fijo
    const nombra = (datos) => datos.some((d) => grupos.has(d.campo) && !vacio(d.valor));
    const conGrupos = new Set([...porArchivo].filter(([, datos]) => nombra(datos)).map(([id]) => id));
    const escritos = [...grupos].some((g) => !vacio(actuales.get(esquema.porId.get(g)?.hoja)?.get(esquema.porId.get(g)?.celda)));
    if (!conGrupos.size && !escritos) continue;
    const valor = lector(esquema, porArchivo, actuales, conGrupos);
    const filas = filasDeJuegos(juegos);
    const nombres = filas.map((f) => valor(f.id));
    if (!nombres.some(Boolean)) continue;
    for (const [id, original] of porArchivo) {
      if (conGrupos.has(id)) continue;
      const datos = cambian.get(id) ?? original;
      const va = new Map(); // fila que usó el archivo → la suya
      for (const f of filas) {
        const suyo = datos.find((d) => d.campo === f.id);
        const k = suyo ? filasNombradas(suyo.valor, nombres, secundarias) : null;
        if (k?.length === 1) va.set(f.fila, filas[k[0]]);
      }
      if (!va.size) continue;
      const rs = juegos.map((j) => rango(j.filas));
      let cambio = false;
      const nuevos = datos.flatMap((d) => {
        const c = esquema.porId.get(d.campo);
        const r = c && rs.find((x) => d.campo.startsWith(x.cod) && c.col >= x.c1 && c.col <= x.c2 && c.fila >= x.f1 && c.fila <= x.f2);
        const f = r ? va.get(c.fila) : null;
        if (!f) return [d];
        const campo = `${r.cod}${letras(c.col)}${f.fila}`;
        if (!esquema.porId.has(campo)) return [d];
        // El metrado del cronograma físico («236 m2») puesto en la cantidad: ese valor ya está en otra celda de la fila.
        const dicho = valor(campo);
        if (dicho !== null && dicho !== d.valor) {
          const iguales = (a, b) => (typeof a === 'number' && typeof b === 'number' ? Math.abs(a - b) < 1e-6 : clave(String(a)) === clave(String(b)));
          for (let x = r.c1; x <= r.c2; x++)
            if (x !== c.col && !iguales(dicho, d.valor) && valor(`${r.cod}${letras(x)}${f.fila}`) !== null && iguales(valor(`${r.cod}${letras(x)}${f.fila}`), d.valor)) {
              cambio = true;
              return [];
            }
        }
        if (campo === d.campo) return [d];
        cambio = true;
        return [{ ...d, campo }];
      });
      if (cambio) cambian.set(id, nuevos);
    }
  }
  return cambian;
}

/** Cada fila de un cronograma del documento en la de su acción, comprobada con el total de esa acción. */
export function cronogramaPorNombre(esquema, porArchivo, textos, actuales = new Map()) {
  const cambian = new Map();
  const valor = lector(esquema, porArchivo, actuales);
  const totalDe = (id) => [aNumero(valor(id))].filter((x) => x !== null && x !== 0);
  // Los dos tipos de cronograma, de la misma forma: filas con su nombre, sus totales por cuadro y los rangos de cada cuadro.
  const cronogramas = [
    ...(esquema.filasDe ?? []).flatMap(({ juegos, totales, secundarias = [] }) => {
      if (!totales) return [];
      const filas = filasDeJuegos(juegos);
      const { cod } = rango(juegos[0].nombres);
      return [{ cod, filas, secundarias, nombres: filas.map((f) => valor(f.id)), totalesDe: filas.map((f) => totales.map((cols) => cols.flatMap((c) => totalDe(`${cod}${c}${f.fila}`)))), rangos: totales.map((_, q) => juegos.map((j) => rango(j.cuadros[q]))) }];
    }),
    ...(esquema.cronogramas ?? []).map(({ nombres, totales, cuadro }) => {
      const t = rango(totales);
      return { cod: t.cod, filas: nombres.map((_, i) => ({ n: 0, i })), secundarias: [], nombres, totalesDe: nombres.map((_, i) => [totalDe(`${t.cod}${letras(t.c1)}${t.f1 + i}`)]), rangos: [[rango(cuadro)]] };
    }),
  ];
  for (const { cod, filas, nombres, secundarias, totalesDe, rangos } of cronogramas) {
    if (nombres.filter(Boolean).length < 2) continue;
    for (const [id, original] of porArchivo) {
      const texto = textos.get(id);
      if (!texto) continue;
      let datos = cambian.get(id) ?? original;
      let cambio = false;
      for (const cuadro of cuadrosPorPeriodos(texto)) {
        const van = new Map(); // fila → líneas del cuadro que la nombran
        for (const f of cuadro.filas) {
          const montos = f.montos.map((x) => (typeof x === 'number' ? x : 0));
          const suma = redondo(montos.reduce((a, b) => a + b, 0));
          const k = suma ? filasNombradas(f.nombre, nombres, secundarias) : null;
          if (k?.length === 1) van.set(k[0], [...(van.get(k[0]) ?? []), { linea: f.linea, montos, suma }]);
        }
        const unicas = [...van].filter(([, xs]) => xs.length === 1).map(([k, [x]]) => ({ k, ...x }));
        const cuadra = (x, q) => totalesDe[x.k][q].some((t) => Math.abs(t - x.suma) <= Math.max(1, Math.abs(t) * 1e-4) && (Math.abs(t) > 100 || Math.abs(t - x.suma) < 0.02));
        const votos = rangos.map((_, q) => unicas.filter((x) => cuadra(x, q)).length);
        const mas = Math.max(...votos);
        if (mas * 2 <= unicas.length || votos.filter((v) => v === mas).length > 1) continue;
        const q = votos.indexOf(mas);
        const rs = rangos[q];
        const p = (esquema.periodos ?? []).find((x) => x.tipo.startsWith(cod));
        const ancho = rs[0].c2 - rs[0].c1 + 1;
        const regla = Object.entries(p?.agrupar ?? {}).find(([t]) => UNIDAD[clave(t)] === cuadro.unidad)?.[1];
        const de = cuadro.ultimo <= ancho ? 1 : (regla?.de ?? 0);
        if (!de || Math.ceil(cuadro.ultimo / de) > ancho) continue;
        // El tipo de periodo que quedará en la ficha es el del cuadro (o el que lo agrupa, que pone agruparPeriodos).
        const tipo = p ? valor(p.tipo) : null;
        if (tipo && UNIDAD[clave(String(tipo)).trim()] !== cuadro.unidad && !(de > 1 && clave(String(tipo)) === clave(regla.en))) continue;
        for (const x of unicas) {
          const f = filas[x.k];
          const r = rs[f.n];
          const campos = Array.from({ length: ancho }, (_, j) => `${r.cod}${letras(r.c1 + j)}${r.f1 + f.i}`);
          const suyos = datos.filter((d) => campos.includes(d.campo));
          // Si no suma lo que dice el cuadro de acciones (una errata), solo se completa lo que la IA no dio.
          if (!cuadra(x, q) && suyos.length && de === 1) continue;
          const montos = campos.map((_, j) => redondo(x.montos.slice(j * de, j * de + de).reduce((a, b) => a + b, 0)));
          if (montos.some((v, j) => v && !validar(esquema.porId.get(campos[j]) ?? {}, v).ok)) continue;
          const quiere = new Map(montos.flatMap((v, j) => (v ? [[campos[j], v]] : [])));
          if (suyos.length === quiere.size && suyos.every((d) => quiere.get(d.campo) === d.valor)) continue;
          const pagina = [...texto.slice(0, texto.indexOf(x.linea)).matchAll(/--- Página (\d+) ---/g)].at(-1)?.[1];
          const nuevos = [...quiere].map(([campo, v]) => {
            const j = campos.indexOf(campo);
            const nota = de > 1 ? `(suma de los periodos ${j * de + 1} a ${Math.min((j + 1) * de, x.montos.length)} de esa línea del cuadro)` : `Periodo ${j + 1} de esa línea del cuadro.`;
            return { campo, valor: v, pagina: pagina ? +pagina : null, cita: x.linea.trim().slice(0, 300), nota, ...(de > 1 ? { agrupado: true } : {}) };
          });
          datos = [...datos.filter((d) => !campos.includes(d.campo)), ...nuevos];
          cambio = true;
        }
      }
      if (cambio) cambian.set(id, datos);
    }
  }
  return cambian;
}

/** El ubigeo de una fila que ningún archivo da, por los nombres del distrito, la provincia y el departamento. */
export function ubigeosPorNombre(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  for (const { ubigeo, nombres } of esquema.ubigeos ?? []) {
    const r = rango(ubigeo);
    for (let fila = r.f1; fila <= r.f2; fila++) {
      const id = `${r.cod}${letras(r.c1)}${fila}`;
      const c = esquema.porId.get(id);
      if (!c || !vacio(actuales.get(c.hoja)?.get(c.celda)) || [...porArchivo.values()].some((ds) => ds.some((d) => d.campo === id))) continue;
      for (const [archivo, original] of porArchivo) {
        const datos = cambian.get(archivo) ?? original;
        const partes = nombres.map((n) => datos.find((d) => d.campo === `${r.cod}${n}${fila}`));
        if (partes.some((d) => !d || vacio(d.valor))) continue;
        const v = validar(c, partes.map((d) => d.valor).join(', '));
        if (!v.ok) continue;
        const { pagina = null, cita } = partes[0];
        cambian.set(archivo, [...datos, { campo: id, valor: v.valor, pagina, cita, nota: 'Código del INEI para ese distrito, provincia y departamento.' }]);
      }
    }
  }
  return cambian;
}

const plana = (x) => clave(String(x ?? '').replace(/[|\t]/g, ' ')).replace(/\s+/g, ' ').trim();
const enRango = (id, c, t) => {
  const r = rango(t);
  return id.startsWith(r.cod) && (r.cod || !id.includes('!')) && c.col >= r.c1 && c.col <= r.c2 && c.fila >= r.f1 && c.fila <= r.f2;
};

/** Datos que no se proponen: fechas deducidas de un cronograma de montos, elementos sin describir y frases armadas. */
export function sinDeducidos(esquema, porArchivo, textos, actuales = new Map()) {
  const cambian = new Map();
  const quitar = (id, sobra) => {
    const datos = cambian.get(id) ?? porArchivo.get(id);
    const quedan = datos.filter((d) => !sobra(d, esquema.porId.get(d.campo)));
    if (quedan.length < datos.length) cambian.set(id, quedan);
  };
  if (esquema.fechas?.length)
    for (const id of porArchivo.keys()) {
      const lineas = cuadrosPorPeriodos(textos.get(id)).flatMap((q) => q.filas.map((f) => f.plana));
      if (!lineas.length) continue;
      const deMontos = (cita) => {
        const c = plana(cita).replace(/(?:\s*(?:\.\.\.|…))+$/, '');
        return c.length >= 10 && lineas.some((l) => l.startsWith(c) || c.startsWith(l));
      };
      quitar(id, (d, c) => c && esquema.fechas.some((t) => enRango(d.campo, c, t)) && deMontos(d.cita));
    }
  for (const { campos, con, nombre } of esquema.soloSi ?? []) {
    if (!vacio(lector(esquema, porArchivo, actuales)(con))) continue;
    for (const id of porArchivo.keys()) quitar(id, (d, c) => c && campos.some((t) => enRango(d.campo, c, t)) && !plana(d.cita).includes(clave(nombre)));
  }
  for (const { campos, cuadros } of esquema.deOtroCuadro ?? [])
    for (const [id, datos] of porArchivo) {
      const en = (d, rangos) => { const c = esquema.porId.get(d.campo); return c && rangos.some((t) => enRango(d.campo, c, t)); };
      const suyas = datos.filter((d) => en(d, cuadros)).map((d) => plana(d.cita)).filter((c) => c.length >= 10);
      if (!suyas.length) continue;
      // Con unidad, cantidad o costo unitario, la fila sí es del cuadro de costos (y es el otro cuadro el que la copió).
      const orilla = (c) => campos.map(rango).some((r) => c.col === r.c1 || c.col === r.c2);
      const conDetalle = new Set(datos.filter((d) => en(d, campos) && !vacio(d.valor)).map((d) => esquema.porId.get(d.campo)).filter((c) => !orilla(c)).map((c) => c.fila));
      quitar(id, (d, c) => en(d, campos) && !conDetalle.has(c.fila) && suyas.includes(plana(d.cita)));
    }
  for (const campo of esquema.literales ?? []) {
    const literal = (d) => plana(d.cita).length >= 20 && plana(d.valor).startsWith(plana(d.cita).slice(0, 20));
    const suyos = [...porArchivo].flatMap(([id, datos]) => datos.filter((d) => d.campo === campo).map((d) => ({ id, d })));
    if (suyos.length < 2 || !suyos.some((x) => literal(x.d))) continue;
    for (const { id, d } of suyos) if (!literal(d)) quitar(id, (x) => x === d);
  }
  return cambian;
}

/** Filas que un archivo sin cifras agregaría a un cuadro que otro sí llena (después de ubicar cada fila por su nombre). */
export function filasConCifras(esquema, porArchivo) {
  const cambian = new Map();
  const en = (d, t) => esquema.porId.has(d.campo) && enRango(d.campo, esquema.porId.get(d.campo), t);
  for (const { filas, cifras } of esquema.conCifras ?? []) {
    const conCifra = (datos) => datos.filter((d) => en(d, cifras) && !vacio(d.valor)).map((d) => esquema.porId.get(d.campo).fila);
    const llenas = new Set([...porArchivo.values()].flatMap(conCifra));
    if (!llenas.size) continue; // nadie da cifras: lo que se mencione es lo único que hay
    for (const [id, original] of porArchivo) {
      if (conCifra(original).length) continue;
      const datos = cambian.get(id) ?? original;
      const quedan = datos.filter((d) => !en(d, filas) || llenas.has(esquema.porId.get(d.campo).fila));
      if (quedan.length < datos.length) cambian.set(id, quedan);
    }
  }
  return cambian;
}
