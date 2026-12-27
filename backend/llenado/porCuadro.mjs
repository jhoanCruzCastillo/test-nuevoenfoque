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
//   el departamento de la misma fila (o de las celdas que se nombran enteras, «E65») cuando ningún archivo lo da.
// - `fechas`: ["GEST!B6:H42"]: cuadros de actividades con fechas. Una fila citada de un cronograma de montos por periodo
//   («Demolición | | | 27 200») no trae fechas: la IA las dedujo del mes de la columna y no se proponen.
// - `soloSi`: [{ "campos": ["HORI!L7:L11"], "con": "PROB!B101", "nombre": "alternativa 3" }]: datos de un elemento que
//   ningún archivo describe (`con` queda vacío), salvo que la cita lo nombre.
// - `deOtroCuadro`: [{ "campos": ["COST!B44:N47"], "cuadros": ["SOST!B18:O22", "AMBI!B9:I20"] }]: una fila del cuadro de
//   riesgos o de impactos no es además una acción del cuadro de costos (se sumaría dos veces). Se reconoce por la cita
//   y porque solo trae el nombre y el monto.
// - `conCifras`: [{ "filas": "BREC!B29:E34", "cifras": "BREC!F29:O34" }]: un archivo que no da ninguna cifra de ese cuadro
//   (solo menciona el servicio) no agrega filas que nadie más tiene. `min`: cuántas cifras hacen falta para que valga como
//   el cuadro; `manda`: además, lo que da el archivo con el cuadro va antes que lo que otro menciona, y su orden es el de las
//   filas; `discuten`: { "celdas", "unidad" }: las celdas en que, aun así, un número distinto para la misma fila se muestra como
//   conflicto (la cantidad), si está en la misma unidad: «cuatro diques» no discute con «3 360 m3».
// - `enSuPeriodo`: [{ "nombres": "COST!B73:B78", "montos": "COST!F73:O78" }]: cuadros con pocos montos y muchos años vacíos;
//   el año de cada monto se lee del encabezado del documento.
// - `porProceso`: [{ "nombres": "TECN!E46:E61", "clave": "TECN!G46:G61", "datos": "TECN!G46:L61", "inicios": [46],
//   "tipos": { "infraestructura": [[0, 1], [2]], "equip": [[5, 6]] } }]: activos por proceso y tipo de factor, con sus
//   opciones. La fila de cada uno sale del cuadro del documento («Proceso | Tipo | Activo | …»).
// - `conNombre`: [{ "nombres": "AMBI!B8:B12", "datos": "AMBI!F8:I12" }]: lo que un archivo da sin el nombre de la fila no se
//   propone si otro archivo sí nombra esa fila. Con `porCita`, el nombre se busca en la cita: «Costo anual de mantenimiento |
//   S/ 21 700» no dice de qué activo es, y el cuadro de otro archivo («Cobertura | 21 700») sí.
// - `enDos`: [["BREC!I49", "BREC!I50"]]: dos celdas para dos acciones que el documento escribe en una.
// - `hastaNumero`: [{ "numero": "G577", "montos": "E581:N592" }]: el número de años lo da un archivo («cinco años») y otro, que
//   solo trae un monto anual («S/ 8 900 al año»), llenó todas las columnas: las que pasan de ese número no se proponen.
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
        const partes = nombres.map((n) => datos.find((d) => d.campo === `${r.cod}${/\d$/.test(n) ? n : `${n}${fila}`}`));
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

/** Código de partida al inicio de un renglón («03.02.01.05 …»). */
const codigoDe = (x) => /^\s*(\d{1,2}(?:\.\d{1,2})+)\.?(?=[\s|]|$)/.exec(String(x ?? ''))?.[1] ?? null;
const plana = (x) => clave(String(x ?? '').replace(/[|\t]/g, ' ')).replace(/\s+/g, ' ').trim();
export const enRango = (id, c, t) => {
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
        // «Reservorio de 40 m3 ... 121 575 (Mes 3)»: el nombre de la fila y uno de sus montos.
        const [c, ...resto] = plana(cita).split(/\s*(?:\.\.\.|…)\s*/).map((x) => x.replace(/\s*\(?\bmes \d+\)?$/, '')).filter(Boolean);
        return c?.length >= 10 && lineas.some((l) => (l.startsWith(c) || c.startsWith(l)) && resto.every((x) => l.includes(x)));
      };
      quitar(id, (d, c) => c && esquema.fechas.some((t) => enRango(d.campo, c, t)) && deMontos(d.cita));
    }
  if (esquema.fechas?.length) {
    // «La ejecución se inicia en febrero de 2027», puesta en cada fila como 01/02/2027: no compite con la fecha de la fila que da otro archivo.
    const conDia = (d) => /\b\d{1,2}\s*[/.-]\s*\d{1,2}\s*[/.-]\s*\d{2,4}\b|\b\d{1,2}\s+de\s+[a-z]{4,}/.test(plana(d.cita));
    const suya = (d) => { const c = esquema.porId.get(d.campo); return c && /^\d{1,2}\/\d{1,2}\/\d{4}$/.test(String(d.valor ?? '')) && esquema.fechas.some((t) => enRango(d.campo, c, t)); };
    const dadas = new Set([...porArchivo.values()].flat().filter((d) => suya(d) && conDia(d)).map((d) => d.campo));
    for (const [id, datos] of porArchivo) {
      const filas = new Map();
      for (const d of datos) if (suya(d) && !conDia(d)) filas.set(plana(d.cita), (filas.get(plana(d.cita)) ?? new Set()).add(esquema.porId.get(d.campo).fila));
      quitar(id, (d) => suya(d) && dadas.has(d.campo) && filas.get(plana(d.cita))?.size > 1);
    }
  }
  // Con `es`, el cuadro solo se deja de llenar si `con` tiene otro valor (el tipo de planta elegido es otro), salvo que `propia` esté marcada.
  for (const { campos, con, nombre, es, propia } of esquema.soloSi ?? []) {
    const leer = lector(esquema, porArchivo, actuales);
    const v = leer(con);
    if (es === undefined ? !vacio(v) : vacio(v) || clave(v) === clave(es) || (propia && !vacio(leer(propia)))) continue;
    for (const id of porArchivo.keys()) quitar(id, (d, c) => c && campos.some((t) => enRango(d.campo, c, t)) && !(nombre && plana(d.cita).includes(clave(nombre))));
  }
  // Dos partidas del formato con el mismo nombre en capítulos distintos: el renglón del documento es de la que tiene su
  // código. Sin esto, el mismo metrado y precio entran dos veces al presupuesto.
  if (esquema.porCodigo?.length)
    for (const [id, datos] of porArchivo) {
      const lineas = String(textos?.get(id) ?? '').split('\n').map((t) => ({ t: plana(t), k: codigoDe(t) })).filter((x) => x.k);
      const deCita = new Map();
      const codigos = (d) => {
        const c = plana(d.cita);
        if (!deCita.has(c)) deCita.set(c, new Set([codigoDe(d.cita), ...(c.length >= 10 ? lineas.filter((x) => x.t.includes(c)).map((x) => x.k) : [])].filter(Boolean)));
        return deCita.get(c);
      };
      for (const t of esquema.porCodigo) {
        const suyos = datos.map((d) => ({ d, c: esquema.porId.get(d.campo) })).filter((x) => x.c && enRango(x.d.campo, x.c, t)).map((x) => ({ ...x, k: codigoDe(x.c.etiqueta) }));
        const clavesDe = (x) => `${x.c.col}|${x.d.valor}`;
        const conSuCodigo = new Set(suyos.filter((x) => x.k && codigos(x.d).has(x.k)).map((x) => `${clavesDe(x)}|${x.k}`));
        const sobran = new Set(suyos.filter((x) => x.k && !codigos(x.d).has(x.k) && [...codigos(x.d)].some((k) => conSuCodigo.has(`${clavesDe(x)}|${k}`))).map((x) => x.d));
        if (sobran.size) quitar(id, (d) => sobran.has(d));
      }
    }
  // El precio de reponer un equipo no compite con el de comprarlo, si otro archivo da este.
  for (const { campos, cita } of esquema.menosSi ?? []) {
    const re = new RegExp(cita);
    const suya = (d) => { const c = esquema.porId.get(d.campo); return c && campos.some((t) => enRango(d.campo, c, t)); };
    const firmes = new Set([...porArchivo.values()].flat().filter((d) => suya(d) && !vacio(d.valor) && !re.test(plana(d.cita))).map((d) => d.campo));
    for (const id of porArchivo.keys()) quitar(id, (d) => firmes.has(d.campo) && re.test(plana(d.cita)));
  }
  // «Otros (especifique)» con el nombre de una fila que el formato ya tiene, en ese cuadro o en otro.
  for (const { campos, filas } of esquema.sinRotulo ?? []) {
    const rotulos = esquema.campos
      .filter((c) => filas.some((t) => enRango(c.id, c, t)))
      .map((c) => String(c.etiqueta ?? '').replace(/^Acción: /, '').split(' · ')[0])
      .flatMap((r) => [r, r.replace(/^(?:Elaboración|Formación|Adquisición|Realización) de /, '')])
      .map((r) => plana(r).slice(0, 45))
      .filter((r) => r.length >= 20);
    for (const id of porArchivo.keys()) quitar(id, (d, c) => c && campos.some((t) => enRango(d.campo, c, t)) && rotulos.some((r) => plana(d.cita).includes(r)));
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
    // Una lista armada con varias citas («M.1 Drenaje; M.2 Muro») empieza igual que la primera, pero no está en el texto.
    const esta = (id, v) => !textos?.get(id) || plana(textos.get(id)).replace(/ /g, '').includes(plana(v).replace(/ /g, '').slice(0, 50));
    const literal = (d, id) => plana(d.cita).length >= 20 && plana(d.valor).startsWith(plana(d.cita).slice(0, 20)) && esta(id, d.valor);
    const suyos = [...porArchivo].flatMap(([id, datos]) => datos.filter((d) => d.campo === campo).map((d) => ({ id, d })));
    if (suyos.length < 2 || !suyos.some((x) => literal(x.d, x.id))) continue;
    for (const { id, d } of suyos) if (!literal(d, id)) quitar(id, (x) => x === d);
  }
  return cambian;
}

// Unidades que miden (m, m2, km, ha, l/s, kg…), no que cuentan cosas (unidad, módulo, juego, punto).
const MEDIDA = /^(?:[ck]?m[23²³]?l?|ml|metros?\b.*|kilometros?|ha|hectareas?|l|lts?|litros?|l\/s|kg|kilos?|t|tn|toneladas?|gl|glb|global|%)$/;

/** Filas que un archivo sin cifras agregaría a un cuadro que otro sí llena (después de ubicar cada fila por su nombre). */
export function filasConCifras(esquema, porArchivo) {
  const cambian = new Map();
  const en = (d, t) => esquema.porId.has(d.campo) && enRango(d.campo, esquema.porId.get(d.campo), t);
  for (const { filas, cifras, min = 1, manda = false, discuten = null } of esquema.conCifras ?? []) {
    const conCifra = (datos) => {
      const xs = datos.filter((d) => en(d, cifras) && !vacio(d.valor)).map((d) => esquema.porId.get(d.campo).fila);
      return xs.length >= min ? xs : [];
    };
    const suyos = [...porArchivo.values()].filter((datos) => conCifra(datos).length);
    if (!suyos.length) continue; // nadie da cifras: lo que se mencione es lo único que hay
    const llenas = new Set(suyos.flatMap(conCifra));
    const dados = new Set(suyos.flat().filter((d) => !vacio(d.valor)).map((d) => d.campo));
    const unidadDe = (datos, fila, t) => clave(datos.find((x) => en(x, t) && esquema.porId.get(x.campo).fila === fila && !vacio(x.valor))?.valor ?? '');
    const mismaUnidad = (d, datos, t) => {
      const { fila } = esquema.porId.get(d.campo);
      const suya = unidadDe(datos, fila, t);
      const buena = unidadDe(suyos.flat(), fila, t);
      return suya ? suya === buena : !MEDIDA.test(buena); // sin unidad es una cuenta de cosas: «20 computadoras»
    };
    for (const [id, original] of porArchivo) {
      if (conCifra(original).length) continue;
      const datos = cambian.get(id) ?? original;
      const sobra = (d) => {
        if (!en(d, filas) && !(manda && en(d, cifras))) return false;
        if (!llenas.has(esquema.porId.get(d.campo).fila)) return true;
        if (discuten && en(d, discuten.celdas) && aNumero(d.valor) !== null && mismaUnidad(d, original, discuten.unidad)) return false;
        return manda && (dados.has(d.campo) || en(d, cifras));
      };
      const quedan = datos.filter((d) => !sobra(d));
      if (quedan.length < datos.length) cambian.set(id, quedan);
    }
  }
  return cambian;
}

/** Los montos de los periodos que pasan del número que da otro archivo. El archivo que da el número sabe lo que dice. */
export function hastaElNumero(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  for (const { numero, montos } of esquema.hastaNumero ?? []) {
    const n = aNumero(lector(esquema, porArchivo, actuales)(numero));
    if (typeof n !== 'number' || n < 1) continue;
    const tope = rango(montos).c1 + n;
    for (const [id, original] of porArchivo) {
      const datos = cambian.get(id) ?? original;
      if (datos.some((d) => d.campo === numero)) continue;
      const quedan = datos.filter((d) => {
        const c = esquema.porId.get(d.campo);
        return !c || !enRango(d.campo, c, montos) || c.col < tope;
      });
      if (quedan.length < datos.length) cambian.set(id, quedan);
    }
  }
  return cambian;
}

/**
 * Montos puestos en el año de al lado: en «Equipos de sonido | Conjunto | 1 | | | | | | | 206400 | | |» la IA cuenta mal las
 * celdas vacías. La fila del documento con ese nombre, bajo un encabezado de años, dice en cuál va cada monto.
 */
export function montosEnSuPeriodo(esquema, porArchivo, textos) {
  const cambian = new Map();
  const NUM = /^(?:a[ñn]o|periodo|mes|bimestre|trimestre|cuatrimestre|semestre)?\s*(\d{1,2})$/i;
  const celdas = (l) => l.split(/\t|\|/).map((x) => x.trim());
  for (const { nombres, montos } of esquema.enSuPeriodo ?? []) {
    const m = rango(montos);
    for (const [id, original] of porArchivo) {
      const lineas = String(textos.get(id) ?? '').split(/\r?\n/);
      let datos = cambian.get(id) ?? original;
      const campo = (d) => esquema.porId.get(d.campo);
      for (const nombre of datos.filter((d) => campo(d) && enRango(d.campo, campo(d), nombres) && !vacio(d.valor))) {
        const f = campo(nombre).fila;
        const suyos = datos.filter((d) => campo(d)?.fila === f && enRango(d.campo, campo(d), montos) && aNumero(d.valor) !== null);
        if (!suyos.length) continue;
        const verdades = [];
        lineas.forEach((l, i) => {
          const fila = celdas(l);
          if (fila.length < 4 || clave(fila[0]) !== clave(nombre.valor)) return;
          for (let j = i - 1; j >= Math.max(0, i - 40); j--) {
            const enc = celdas(lineas[j]).map((x) => NUM.exec(x)?.[1]);
            if (enc.filter(Boolean).length < 3) continue;
            if (fila.length > enc.length || (l.includes('|') && fila.length !== enc.length)) return;
            verdades.push(enc.flatMap((k, p) => (k && !vacio(fila[p]) && aNumero(fila[p]) !== null ? [[+k, aNumero(fila[p])]] : [])));
            return;
          }
        });
        if (verdades.length !== 1) continue;
        const [verdad] = verdades;
        const mal = suyos.some((d) => !verdad.some(([k, v]) => m.c1 + k - 1 === campo(d).col && v === aNumero(d.valor)));
        if (!mal || !suyos.every((d) => verdad.some(([, v]) => v === aNumero(d.valor)))) continue;
        const nuevos = verdad.map(([k, valor]) => ({ ...suyos[0], campo: `${m.cod}${letras(m.c1 + k - 1)}${f}`, valor, nota: `Va en el año ${k} según el encabezado del cuadro.` }));
        if (!nuevos.every((d) => esquema.porId.has(d.campo))) continue;
        datos = [...datos.filter((d) => !suyos.includes(d)), ...nuevos];
        cambian.set(id, datos);
      }
    }
  }
  return cambian;
}

/** Dos acciones escritas en una celda del documento («Cambio de cadena / Segundo operario») cuando la ficha tiene dos. */
export function enDosCeldas(esquema, porArchivo) {
  const cambian = new Map();
  for (const [primera, segunda] of esquema.enDos ?? [])
    for (const [id, original] of porArchivo) {
      const datos = cambian.get(id) ?? original;
      const d = datos.find((x) => x.campo === primera);
      const partes = String(d?.valor ?? '').split(/\s+\/\s+|\s*;\s*|\s*\n\s*/).map((x) => x.trim()).filter(Boolean);
      const otra = datos.find((x) => x.campo === segunda);
      if (partes.length !== 2 || (otra && clave(otra.valor) !== clave(partes[1]))) continue;
      cambian.set(id, [...datos.filter((x) => x !== d && x !== otra), { ...d, valor: partes[0] }, { ...d, campo: segunda, valor: partes[1] }]);
    }
  return cambian;
}

/** Lo que un archivo da de una fila sin decir su nombre, cuando otro archivo sí la nombra (`conNombre`). */
export function sinSuNombre(esquema, porArchivo, actuales = new Map()) {
  const cambian = new Map();
  for (const { nombres, datos: rangoDatos, porCita } of esquema.conNombre ?? []) {
    if (porCita) {
      const leer = lector(esquema, porArchivo, actuales);
      const suyos = filasDeJuegos([{ nombres }]).map((f) => leer(f.id)).filter((v) => !vacio(v)).map(String);
      const en = (d) => esquema.porId.has(d.campo) && enRango(d.campo, esquema.porId.get(d.campo), rangoDatos);
      const nombra = (d) => !!filasNombradas(d.cita ?? '', suyos)?.length;
      const conNombre = new Set([...porArchivo].filter(([, datos]) => datos.some((d) => en(d) && nombra(d))).map(([id]) => id));
      if (!conNombre.size) continue;
      for (const [id, original] of porArchivo) {
        const datos = cambian.get(id) ?? original;
        if (conNombre.has(id)) continue;
        const quedan = datos.filter((d) => !en(d) || nombra(d));
        if (quedan.length < datos.length) cambian.set(id, quedan);
      }
      continue;
    }
    const filasDe = (datos) => new Set(datos.filter((d) => esquema.porId.has(d.campo) && enRango(d.campo, esquema.porId.get(d.campo), nombres) && !vacio(d.valor)).map((d) => esquema.porId.get(d.campo).fila));
    const suyas = new Map([...porArchivo].map(([id, datos]) => [id, filasDe(datos)]));
    for (const [id, original] of porArchivo) {
      const datos = cambian.get(id) ?? original;
      const sobra = (d) => {
        const c = esquema.porId.get(d.campo);
        return c && enRango(d.campo, c, rangoDatos) && !suyas.get(id).has(c.fila) && [...suyas].some(([otro, f]) => otro !== id && f.has(c.fila));
      };
      const quedan = datos.filter((d) => !sobra(d));
      if (quedan.length < datos.length) cambian.set(id, quedan);
    }
  }
  return cambian;
}

const junta = (x) => plana(x).replace(/ /g, ''); // en un PDF las palabras salen cortadas («Opció n 1»)

/** Los activos de un cuadro por procesos, en la fila de su proceso, su tipo de factor y su opción (`porProceso`). */
export function activosEnSuProceso(esquema, porArchivo, textos) {
  const cambian = new Map();
  for (const { nombres, clave: rangoClave, datos: rangoDatos, inicios, tipos } of esquema.porProceso ?? []) {
    const [nom, cla] = [rango(nombres), rango(rangoClave)];
    const tipoDe = (t) => Object.keys(tipos).find((k) => junta(t).startsWith(k));
    for (const [id, original] of porArchivo) {
      const datos = cambian.get(id) ?? original;
      const en = (d, t) => esquema.porId.has(d.campo) && enRango(d.campo, esquema.porId.get(d.campo), t);
      const claves = datos.filter((d) => en(d, rangoClave) && !vacio(d.valor));
      if (!claves.length) continue;
      // Los cuadros «Proceso | Tipo de factor | Activo | …» del documento; el de la ficha es el que trae estos valores.
      const cuadros = [];
      let ultima = -9;
      String(textos.get(id) ?? '').split(/\r?\n/).forEach((l, i) => {
        const x = l.split(/\t|\|/).map((y) => y.trim());
        if (x.length < 4 || !x[0] || !x[2] || !tipoDe(x[1])) return;
        if (i - ultima > 4) cuadros.push([]);
        cuadros.at(-1).push({ proceso: junta(x[0]), tipo: tipoDe(x[1]), activo: x[2], plano: junta(l) });
        ultima = i;
      });
      const lineaDe = (q, d) => q.filter((l) => l.plano.includes(junta(d.valor)));
      const lineas = cuadros.find((q) => claves.every((d) => lineaDe(q, d).length === 1));
      if (!lineas) continue;
      const procesos = [...new Set(lineas.map((l) => l.proceso))];
      const vistos = new Map(); // proceso|tipo → activo → opciones ya vistas
      let cabe = true;
      for (const l of lineas) {
        const k = `${l.proceso}|${l.tipo}`;
        if (!vistos.has(k)) vistos.set(k, new Map());
        const activos = vistos.get(k);
        const a = junta(l.activo);
        if (!activos.has(a)) activos.set(a, 0);
        const filas = tipos[l.tipo][[...activos.keys()].indexOf(a)];
        const n = activos.get(a);
        activos.set(a, n + 1);
        const inicio = inicios[procesos.indexOf(l.proceso)];
        if (inicio === undefined || filas?.[n] === undefined) { cabe = false; break; }
        l.fila = inicio + filas[n];
        l.primera = inicio + filas[0];
      }
      if (!cabe) continue;
      const destino = new Map(claves.map((d) => [esquema.porId.get(d.campo).fila, lineaDe(lineas, d)[0]]));
      const suelto = (d) => (en(d, rangoDatos) && !destino.has(esquema.porId.get(d.campo).fila)) ||
        (en(d, nombres) && !/^activo/.test(junta(d.valor)) && !lineas.some((l) => junta(l.activo) === junta(d.valor)));
      if (datos.some(suelto)) continue; // hay algo que no se sabe a qué línea corresponde
      const cod = nom.cod;
      const col = letras(nom.c1);
      const conNombre = new Map(datos.filter((d) => en(d, nombres)).map((d) => [junta(d.valor), d]));
      const nuevos = datos.filter((d) => !en(d, rangoDatos) && !en(d, nombres));
      for (const d of datos.filter((x) => en(x, rangoDatos))) {
        const c = esquema.porId.get(d.campo);
        const campo = `${cla.cod}${letras(c.col)}${destino.get(c.fila).fila}`;
        if (esquema.porId.has(campo)) nuevos.push(campo === d.campo ? d : { ...d, campo });
      }
      const puestos = new Set();
      for (const l of destino.values()) {
        const campo = `${cod}${col}${l.primera}`;
        if (puestos.has(campo) || !esquema.porId.has(campo)) continue;
        puestos.add(campo);
        const deClave = claves.find((d) => destino.get(esquema.porId.get(d.campo).fila) === l);
        const entero = datos.flatMap((d) => String(d.cita ?? '').split('|')).find((x) => junta(x) === junta(l.activo) && plana(x).length < plana(l.activo).length);
        const suyo = conNombre.get(junta(l.activo)) ?? { ...deClave, valor: entero?.trim() ?? l.activo };
        nuevos.push({ ...suyo, campo });
      }
      const firma = (xs) => xs.map((d) => `${d.campo}=${d.valor}`).sort().join('\n');
      if (firma(nuevos) !== firma(datos)) cambian.set(id, nuevos);
    }
  }
  return cambian;
}
