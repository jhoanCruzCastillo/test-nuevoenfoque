// Cuadro de acciones de un formato que se resume desde una ficha o un perfil (7A, numeral 5.1). La ficha trae en un solo
// presupuesto las obras, los estudios y la supervisión, y la IA los copia todos al cuadro de acciones: como los estudios
// tienen su propio cuadro (5.2), el costo se contaría dos veces. Lo mismo las filas «Otras acciones de…», que son para lo
// que no cabe y la IA usa como subtotales. La plantilla dice en `llenado.acciones` dónde está cada cosa:
//   { "filas": "B210:N239", "nombre": ["C", "B"], "costo": "J", "cantidades": ["G", "I", "J"], "factor": "E",
//     "otras": { "240": "Infraestructura", … } }
import { aNumero, clave } from './valores.mjs';

// La celda dice solo eso: «Capacitación en gestión de terminales» o «Plan de gestión del riesgo» sí son acciones.
const DE_GESTION =
  /^(?:costos?\s+de\s+(?:la\s+|el\s+)?)?(?:elaboracion\s+(?:de\s+|del\s+)?(?:los\s+|el\s+)?)?(?:(?:expedientes?\s+tecnicos?|estudios?\s+definitivos?)(?:\s+(?:del?\s+(?:proyecto|obra)|o\s+documentos?\s+equivalentes?|y\s+estudios?\s+definitivos?))?|supervision(?:\s+(?:y\s+liquidacion|de\s+(?:la\s+)?obras?|del?\s+proyecto))?|liquidacion(?:\s+(?:de\s+(?:la\s+)?obras?|del?\s+proyecto|tecnica\s+(?:y\s+)?financiera))?|gestion(?:\s+(?:del?\s+)?proyecto)?|control\s+concurrente)\s*\.?$/;

const partes = (id) => /^([A-Z]+)(\d+)$/.exec(id);
const num = (v) => (v === undefined || v === null ? null : aNumero(v));
const igual = (a, b) => Math.abs(a - b) <= Math.max(1, Math.abs(a) * 1e-6);

/**
 * Quita del cuadro las filas que no son acciones de la alternativa (y sube las de abajo) y las «Otras acciones» que
 * repiten lo que ya está en él. Cambia `datos`; lo quitado va a `descartados`.
 */
export function soloAcciones(config, datos, descartados) {
  if (!config) return;
  const [ini, fin] = config.filas.match(/\d+/g).map(Number);
  const filas = new Map(); // fila → columna → dato
  for (const d of datos) {
    const m = partes(d.campo);
    if (m && +m[2] >= ini && +m[2] <= fin) (filas.get(+m[2]) ?? filas.set(+m[2], {}).get(+m[2]))[m[1]] = d;
  }
  const quitar = (motivo, cuales) => {
    for (const d of cuales) {
      datos.splice(datos.indexOf(d), 1);
      descartados.push({ campo: d.campo, valor: d.valor, motivo });
    }
  };
  const n = (f, col) => num(filas.get(f)?.[col]?.valor);
  const conCosto = [...filas.keys()].some((f) => n(f, config.costo) > 0);
  const fuera = [];
  for (const f of [...filas.keys()].sort((a, b) => a - b)) {
    const xs = filas.get(f);
    const deGestion = config.nombre.some((col) => xs[col] && DE_GESTION.test(clave(xs[col].valor)));
    const vacia = conCosto && !config.cantidades.some((col) => n(f, col) > 0);
    if (!deGestion && !vacia) continue;
    quitar(deGestion ? 'los estudios, la gestión, la supervisión y la liquidación van en su propio cuadro' : 'la fila de la acción no trae cantidad ni costo', Object.values(xs));
    filas.delete(f);
    fuera.push(f);
  }
  // «Mejoramiento de la carretera: 22 451 782», con la cita «Subtotal del costo directo»: ese costo es el de todas.
  if (filas.size > 1)
    for (const xs of filas.values()) {
      const d = xs[config.costo];
      if (!d || !/^(?:sub\s*total|total|costo\s+(?:total|directo))\b/.test(clave(d.cita ?? ''))) continue;
      quitar('es el subtotal de las acciones, no el costo de una', [d]);
      delete xs[config.costo];
    }
  if (fuera.length)
    for (const [f, xs] of filas) {
      const sube = fuera.filter((x) => x < f).length;
      if (sube) for (const [col, d] of Object.entries(xs)) d.campo = `${col}${f - sube}`;
    }

  for (const [fila, factor] of Object.entries(config.otras ?? {})) {
    const suyos = datos.filter((d) => partes(d.campo)?.[2] === fila);
    if (!suyos.length) continue;
    const costo = num(suyos.find((d) => d.campo === config.costo + fila)?.valor);
    const costos = [...filas].filter(([, xs]) => clave(xs[config.factor]?.valor ?? '') === clave(factor)).map(([f]) => n(f, config.costo) ?? 0);
    if (!costos.length && costo) continue;
    if (!costo || costos.some((x) => igual(x, costo)) || igual(costos.reduce((a, b) => a + b, 0), costo)) quitar('repite acciones que ya están en el cuadro', suyos);
  }
}
