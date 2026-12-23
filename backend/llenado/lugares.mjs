// Cuadros por lugar: la ficha pide el mismo cuadro una vez por centro poblado («Centro poblado 1», «Centro poblado 2»…)
// y el documento trae uno solo con todos, o uno por lugar con su nombre en el título. La IA a veces pone el del segundo
// también (o solo) en el cuadro del primero. La plantilla dice en `llenado.porLugar` qué cuadros son y en qué celdas
// están los nombres de los lugares, en orden:
//   [{ "cuadros": ["3.5.2.B"], "nombres": ["N39", "N40"] }]   → 3.5.2.B.1 es del lugar de N39; 3.5.2.B.2, del de N40
import { clave } from './valores.mjs';

const texto = (v) => ` ${clave(String(v ?? '')).replace(/[^a-z0-9ñ]+/g, ' ').trim()} `;

/** Los nombres de los lugares de un juego: lo ya escrito en la ficha o, si no, lo que más archivos dicen. */
function nombresDe(esquema, juego, porArchivo, actuales) {
  return juego.nombres.map((id) => {
    const c = esquema.porId.get(id);
    const escrito = c ? actuales.get(c.hoja)?.get(c.celda) : undefined;
    if (escrito !== undefined && texto(escrito).trim().length >= 4) return texto(escrito);
    const votos = new Map();
    for (const datos of porArchivo.values())
      for (const d of datos) if (d.campo === id && texto(d.valor).trim().length >= 4) votos.set(texto(d.valor), (votos.get(texto(d.valor)) ?? 0) + 1);
    return [...votos].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
  });
}

/** El lugar (posición en `nombres`) que nombra un texto; null si ninguno o varios. «Belén» no cuenta dentro de «Alto Belén». */
function lugarEn(t, nombres) {
  let resto = texto(t);
  const van = new Set();
  for (const [n, nombre] of [...nombres.entries()].filter(([, x]) => x).sort((a, b) => b[1].length - a[1].length))
    if (resto.includes(nombre)) {
      van.add(n);
      resto = resto.split(nombre).join('  ');
    }
  return van.size === 1 ? [...van][0] : null;
}

/** El lugar que nombra el título de encima de la línea citada; null si no se sabe o si la cita está en cuadros de varios. */
function lugarPorTitulo(cita, lineas, nombres) {
  const c = texto(cita).trim();
  if (c.length < 12 || !/\d/.test(c)) return null;
  const van = new Set();
  // La extracción de un PDF puede partir la fila en varias líneas: se busca la cita desde cada línea.
  lineas.forEach((_, i) => {
    let junto = '';
    for (let j = i; j < Math.min(lineas.length, i + 16) && junto.length < c.length; j++) junto = `${junto} ${lineas[j].t.trim()}`.trim();
    if (!lineas[i].t.trim() || !junto.startsWith(c)) return;
    for (let j = i - 1; j >= Math.max(0, i - 60); j--) {
      const l = lineas[j];
      if (l.cuadro || !l.t.trim() || l.t.length > 120) continue;
      const n = lugarEn(l.t, nombres);
      if (n !== null) return van.add(n);
    }
    van.add(null);
  });
  return van.size === 1 ? [...van][0] : null;
}

/**
 * Pone en el cuadro de su lugar las filas que citan otro. Si el mismo archivo ya llenó el cuadro de ese lugar, la fila
 * puesta de más solo se quita.
 * @param {object} esquema
 * @param {Map<string, object[]>} porArchivo archivo → datos ({ campo, valor, cita })
 * @param {Map<string, string|null>} textos archivo → su texto
 * @param {Map<string, Map<string, string|number>>} actuales lo escrito en la ficha: hoja → celda → valor
 * @returns {Map<string, object[]>} solo los archivos que cambian
 */
export function cadaUnoEnSuLugar(esquema, porArchivo, textos = new Map(), actuales = new Map()) {
  const cambian = new Map();
  for (const juego of esquema.porLugar ?? []) {
    const nombres = nombresDe(esquema, juego, porArchivo, actuales);
    if (nombres.filter(Boolean).length < 2) continue;
    for (const cuadro of juego.cuadros) {
      const filas = nombres.map((_, n) => [...new Set((esquema.campos ?? []).filter((c) => c.seccion === `${cuadro}.${n + 1}` && Number.isInteger(c.fila)).map((c) => c.fila))].sort((a, b) => a - b));
      const enCelda = new Map((esquema.campos ?? []).filter((c) => String(c.seccion).startsWith(`${cuadro}.`)).map((c) => [`${c.seccion}|${c.fila}|${c.col}`, c]));
      const puestoDe = (campo) => {
        const c = esquema.porId.get(campo);
        const n = c && String(c.seccion).startsWith(`${cuadro}.`) ? +String(c.seccion).slice(cuadro.length + 1) - 1 : NaN;
        return Number.isInteger(n) && filas[n]?.includes(c.fila) ? { n, k: filas[n].indexOf(c.fila), c } : null;
      };
      // Fila por fila: el lugar que nombran sus citas, si es uno solo.
      const grupos = []; // { id, n, k, datos, lugar }
      for (const [id, original] of porArchivo) {
        const datos = cambian.get(id) ?? original;
        const lineas = String(textos.get(id) ?? '').split(/\r?\n/).map((l) => ({ t: texto(l), cuadro: /[|\t]/.test(l) }));
        const de = new Map();
        for (const d of datos) {
          const p = puestoDe(d.campo);
          if (!p) continue;
          const g = `${p.n}|${p.k}`;
          if (!de.has(g)) de.set(g, { id, n: p.n, k: p.k, datos: [], lugares: new Set() });
          de.get(g).datos.push(d);
          const lugar = lugarEn(d.cita, nombres) ?? lugarPorTitulo(d.cita, lineas, nombres);
          if (lugar !== null) de.get(g).lugares.add(lugar);
        }
        for (const g of de.values()) grupos.push({ ...g, lugar: g.lugares.size === 1 ? [...g.lugares][0] : null });
      }
      const mal = grupos.filter((g) => g.lugar !== null && g.lugar !== g.n);
      if (!mal.length) continue;
      const conDatos = new Set(grupos.filter((g) => !mal.includes(g)).map((g) => `${g.id}|${g.n}`));
      const destino = new Map(); // dato → campo nuevo, o null si sobra
      const usadas = new Map(); // «archivo|lugar» → filas ya puestas
      for (const g of mal.sort((a, b) => a.k - b.k)) {
        const u = `${g.id}|${g.lugar}`;
        const k = usadas.get(u) ?? 0;
        usadas.set(u, k + 1);
        for (const d of g.datos) {
          const c = esquema.porId.get(d.campo);
          destino.set(d, conDatos.has(u) ? null : (enCelda.get(`${cuadro}.${g.lugar + 1}|${filas[g.lugar][k]}|${c.col}`)?.id ?? null));
        }
      }
      for (const id of new Set(mal.map((g) => g.id)))
        cambian.set(id, (cambian.get(id) ?? porArchivo.get(id)).flatMap((d) => (!destino.has(d) ? [d] : destino.get(d) ? [{ ...d, campo: destino.get(d) }] : [])));
    }
  }
  return cambian;
}
