// Cronograma con más periodos que las columnas del formato: el documento programa 15 meses y la ficha tiene 12
// columnas. `agruparPeriodos` (propuesta.mjs) cambia el tipo y el número de periodos («trimestres», 5); aquí se suman
// los montos de tres en tres, leyendo la línea del cuadro en el documento. Sin esto la IA llena los meses 1 a 12
// y los meses 13 a 15 se pierden.
import { aNumero, clave, validar } from './valores.mjs';

const UNIDADES = { ano: 'ano', mes: 'mes', trimestre: 'trimestre', semestre: 'semestre', bimestre: 'bimestre', cuatrimestre: 'cuatrimestre' };
const unidad = (x) => UNIDADES[clave(x).trim().replace(/(?<=mes|bre)(?:es|s)$|(?<=ano)s$/, '')] ?? null;
const plana = (x) => clave(String(x ?? '').replace(/[|\t]/g, ' ')).replace(/\s+/g, ' ').trim();
const colNum = (l) => [...l].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
const celdasDe = (l) => (l.includes('|') ? l.replace(/^\s*\|/, '').replace(/\|\s*$/, '') : l).split(l.includes('|') ? '|' : '\t').map((x) => x.trim());
/** «A. Infraestructura (m2)» → «infraestructura»; el rótulo del campo va tras la última coma o el último « · ». */
const rotulo = (x) => clave(String(x ?? '').replace(/\([^)]*\)/g, ' ')).replace(/^\s*[a-z](?:\.\d+)*\.?\s+(?=[a-zñ]{3})/, '').replace(/[^a-z0-9ñ]+/g, ' ').trim();
const nombreDeFila = (c) => rotulo(String(c.fila_texto || c.etiqueta || '').split(/, | · /).find((x, i, a) => (c.fila_texto ? i === 0 : i === a.length - 1)));

const VACIAS = new Set('de del la el los las y e o a en con para sobre que por'.split(' '));
const palabras = (x) => String(x).split(' ').filter((w) => w && !VACIAS.has(w));

const PEGADAS = /^(([^\W\d_]+)\s+\d{1,2})\s+(\2\s+\d{1,2})$/iu;
/** Los dos montos de una celda pegada: «8 360 8 360» por la mitad; uno solo no se sabe de cuál de las dos es (la fila se descarta). */
function separadas(x) {
  const ps = x.split(' ').filter(Boolean);
  if (!ps.length) return ['', ''];
  if (/^\d{1,3}(?: \d{3})*(?:[.,]\d+)?$/.test(x)) return [x];
  const cortes = ps.slice(1).map((_, i) => [ps.slice(0, i + 1), ps.slice(i + 1)]).filter((q) => q.every((y) => /^\d{1,3}(?: \d{3})*(?:[.,]\d+)?$|^\d+(?:[.,]\d+)?$/.test(y.join(' '))));
  if (cortes.length === 1) return cortes[0].map((y) => y.join(' '));
  const mitad = cortes.find(([a, b]) => a.join(' ') === b.join(' ')) ?? cortes.find(([a, b]) => a.length === b.length);
  return mitad ? mitad.map((y) => y.join(' ')) : [x];
}

/** Cuadros del texto con un encabezado de periodos corridos («Mes 1 | Mes 2 | … | Mes 15») y sus filas. */
export function cuadrosPorPeriodos(texto) {
  const lineas = String(texto ?? '').split('\n');
  const cuadros = [];
  lineas.forEach((l, i) => {
    if (!/[|\t]/.test(l)) return;
    const crudo = celdasDe(l);
    const pegadas = crudo.map((x) => PEGADAS.exec(x)); // «Mes 6 Mes 7»: dos columnas angostas que el PDF juntó
    const enc = crudo.flatMap((x, k) => (pegadas[k] ? [pegadas[k][1], pegadas[k][3]] : [x]));
    const ps = enc.map((x) => {
      const m = /^([a-zñ]+)\s+(\d{1,2})$/.exec(clave(x).trim());
      return m && unidad(m[1]) ? { u: unidad(m[1]), n: +m[2] } : null;
    });
    const con = ps.flatMap((p, k) => (p ? [k] : []));
    if (con.length < 3 || ps[con[0]].n !== 1 || con.some((k, j) => ps[k].u !== ps[con[0]].u || ps[k].n !== j + 1)) return;
    const filas = [];
    const sueltas = [];
    const cortas = [];
    let sinCeldas = 0;
    for (let j = i + 1; j < lineas.length && j < i + 60; j++) {
      if (!lineas[j].trim()) break;
      // Un rótulo en varias líneas sale suelto en medio del cuadro; más de tres líneas así ya son otro texto.
      if (!/[|\t]/.test(lineas[j])) {
        if (++sinCeldas > 3) break;
        continue;
      }
      sinCeldas = 0;
      const f = celdasDe(lineas[j]).flatMap((x, k) => (pegadas[k] ? separadas(x) : [x]));
      if (f.filter((x) => /\d/.test(x) && unidad(x.split(' ')[0])).length > 2) break; // otro encabezado
      if (f.length !== enc.length) {
        // Fila a la que el texto le perdió las celdas vacías: no se sabe de qué periodo es cada monto.
        sueltas.push(plana(lineas[j]));
        // En una hoja de cálculo solo se pierden las vacías del final: la usa quien sabe que el texto es de una.
        if (f.length < enc.length && lineas[j].includes('\t')) cortas.push({ linea: lineas[j], plana: plana(lineas[j]), nombre: rotulo(f[0]), montos: con.map((k) => aNumero(f[k])) });
        continue;
      }
      filas.push({ linea: lineas[j], plana: plana(lineas[j]), nombre: rotulo(f[0]), montos: con.map((k) => aNumero(f[k])) });
    }
    // La segunda parte de un cuadro partido por un salto de página repite el encabezado y trae otras filas.
    const antes = cuadros.at(-1);
    if (antes?.enc === plana(l) && !filas.some((f) => antes.filas.some((g) => g.nombre === f.nombre))) {
      antes.filas.push(...filas);
      antes.sueltas.push(...sueltas);
      antes.cortas.push(...cortas);
    } else cuadros.push({ enc: plana(l), unidad: ps[con[0]].u, ultimo: con.length, filas, sueltas, cortas });
  });
  return cuadros;
}

/**
 * Montos por periodo agrupados en la unidad mayor (plantilla.json → llenado.periodos[].agrupar) cuando el cuadro del
 * documento tiene más periodos que la ficha. Solo se toca una fila si su línea se ubica sin dudas por la cita, y sus
 * celdas en blanco cuentan como cero. Las filas del mismo cuadro que la IA no dio (todos sus montos están en periodos
 * que la ficha no tiene) se completan si el nombre es el mismo. Cambia `datos`; devuelve los campos escritos.
 */
export function montosAgrupados(esquema, datos, texto, descartados = []) {
  const escritos = [];
  let cuadros = null;
  for (const p of esquema.periodos ?? []) {
    const reglas = Object.entries(p.agrupar ?? {}).filter(([, r]) => r?.en && r.de);
    if (!reglas.length || !texto) continue;
    cuadros ??= cuadrosPorPeriodos(texto);
    const prefijo = String(p.tipo).includes('!') ? String(p.tipo).split('!')[0] : '';
    let regla = null;
    let total = 0;
    for (const r of p.montos ?? []) {
      const m = /^([A-Z]+)(\d+):([A-Z]+)(\d+)$/.exec(r);
      if (!m) continue;
      const deRango = esquema.campos.filter((c) => (String(c.id).includes('!') ? c.id.split('!')[0] : '') === prefijo && c.fila >= +m[2] && c.fila <= +m[4] && c.col >= colNum(m[1]) && c.col <= colNum(m[3]));
      const filas = new Map(); // fila de la ficha → sus campos, en el orden de los periodos
      for (const c of deRango) filas.set(c.fila, [...(filas.get(c.fila) ?? []), c]);
      const hechas = new Set();
      let suyo = null; // el cuadro del documento que llena este rango
      let modelo = null;
      const pon = (fila, campos, linea, base) => {
        const de = regla.de;
        const sumas = campos.map((_, k) => {
          const xs = linea.montos.slice(k * de, k * de + de).filter((x) => typeof x === 'number' && x !== 0);
          return xs.length ? Math.round(xs.reduce((a, b) => a + b, 0) * 1e6) / 1e6 : null;
        });
        if (sumas.some((v, k) => v !== null && !validar(campos[k], v).ok)) return;
        const nuevos = sumas.flatMap((v, k) => {
          if (v === null) return [];
          escritos.push(campos[k].id);
          const nota = `(suma de los periodos ${k * de + 1} a ${Math.min((k + 1) * de, linea.montos.length)} de esa línea del cuadro)`;
          const { crudo, ...resto } = base;
          return [{ ...resto, campo: campos[k].id, valor: v, cita: linea.linea.trim().slice(0, 300), nota, agrupado: true, ...(crudo ? { crudo: { ...crudo, c: campos[k].id, v } } : {}) }];
        });
        const ids = new Set(campos.map((c) => c.id));
        const en = datos.findIndex((d) => ids.has(d.campo));
        const quedan = datos.filter((d) => !ids.has(d.campo));
        quedan.splice(en < 0 ? quedan.length : en, 0, ...nuevos);
        datos.splice(0, datos.length, ...quedan);
        hechas.add(fila);
      };
      for (const [fila, campos] of filas) {
        const ids = new Set(campos.map((c) => c.id));
        const suyos = datos.filter((d) => ids.has(d.campo) && typeof d.valor === 'number');
        if (!suyos.length) continue;
        const cita = plana(suyos[0].cita).replace(/(?:\s*(?:\.\.\.|…))+$/, '');
        if (cita.length < 10) continue;
        const halladas = cuadros.flatMap((q) => q.filas.filter((f) => `${f.plana} `.startsWith(cita) || cita.startsWith(f.plana)).map((f) => ({ q, f })));
        const unica = new Set(halladas.map((h) => h.f.plana)).size === 1 ? halladas[0] : null;
        if (!unica) continue;
        const r1 = reglas.find(([t]) => unidad(t) === unica.q.unidad)?.[1];
        if (unica.q.ultimo <= p.max || !r1 || Math.ceil(unica.q.ultimo / r1.de) > Math.min(p.max, campos.length)) continue;
        regla = r1;
        total = unica.q.ultimo;
        if (halladas.length === 1) suyo ??= unica.q;
        modelo = suyos[0];
        pon(fila, campos, unica.f, suyos[0]);
      }
      if (suyo) {
        // «Plan de mantenimiento» es la fila «Elaboración del plan de mantenimiento de infraestructura…» si todas sus
        // palabras están en esa fila y en ninguna otra.
        const nombres = new Map([...filas].map(([fila, campos]) => [fila, nombreDeFila(campos[0])]));
        const filaDe = (f) => {
          const ws = palabras(f.nombre);
          const ks = [...nombres.keys()];
          const igual = ks.filter((k) => nombres.get(k) === f.nombre);
          const dentro = igual.length ? igual : ws.length ? ks.filter((k) => ws.every((w) => palabras(nombres.get(k)).includes(w))) : [];
          return dentro.length === 1 ? dentro[0] : null;
        };
        for (const [fila, campos] of filas) {
          if (hechas.has(fila)) continue;
          const f = suyo.filas.filter((x) => filaDe(x) === fila);
          const suyos = datos.filter((d) => campos.some((c) => c.id === d.campo));
          if (!suyos.length && f.length === 1) pon(fila, campos, f[0], modelo);
          // Los montos de una fila sin celdas vacías quedarían en periodos de otra unidad: no se proponen.
          else if (suyos.length && suyos.every((d) => suyo.sueltas.some((x) => x.startsWith(plana(d.cita)) || plana(d.cita).startsWith(x))))
            for (const d of suyos) {
              datos.splice(datos.indexOf(d), 1);
              descartados.push({ campo: d.campo, valor: d.valor, motivo: 'monto de un cuadro por periodos sin su columna', cita: d.cita });
            }
        }
      }
    }
    if (!regla) continue;
    // El tipo y el número de periodos que da este mismo archivo pasan a la unidad mayor.
    const nota = `El documento programa ${total} periodos y el cronograma del formato tiene ${p.max} columnas: se expresa en ${regla.en} (${total} ÷ ${regla.de}).`;
    for (const d of datos) {
      if (d.campo === p.tipo) Object.assign(d, { valor: regla.en, nota });
      if (d.campo === p.numero && aNumero(d.valor) === total) Object.assign(d, { valor: Math.ceil(total / regla.de), nota });
    }
  }
  return escritos;
}
