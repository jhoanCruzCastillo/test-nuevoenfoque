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
import { MAESTRO, derivarCronograma } from './cronograma.mjs';
import { VERSION_ESQUEMA } from './esquema.mjs';
import { clave, iguales, validar } from './valores.mjs';

// `corrige`: el archivo dice que corrige o reemplaza datos de otro (fe de erratas, adenda).
const fuenteDe = (a, d, corrige = false) => ({
  adjunto: a.id,
  nombre: a.nombre,
  pagina: d.pagina ?? null,
  cita: d.cita ?? '',
  nota: d.nota ?? null,
  ...(corrige ? { corrige: true } : {}),
});
const corrige = (o) => (o.fuentes.some((f) => f.corrige) ? 1 : 0);

function agregarOpcion(opciones, valor, fuente) {
  const igual = opciones.find((o) => iguales(o.valor, valor));
  if (igual) igual.fuentes.push(fuente);
  else opciones.push({ valor, fuentes: [fuente] });
}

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
 * dato se deja para la próxima vez y se avisa.
 * @returns {object|null} el dato (convertido si hacía falta) o null si no se puede usar todavía
 */
function enMonto(campo, d, actuales, avisos) {
  const m = campo?.porcentajeDe && /^\s*(-?[\d.]+)\s*%\s*$/.exec(String(d.valor));
  if (!m) return d;
  const [hojaBase, celdaBase] = campo.porcentajeDe.includes('!') ? campo.porcentajeDe.split('!') : [campo.hoja, campo.porcentajeDe];
  const base = actuales.get(hojaBase)?.get(celdaBase);
  const pct = Number(m[1]);
  if (typeof base !== 'number' || !base) {
    avisos.push(`${campo.etiqueta ?? campo.id}: el documento da ${pct} %; se calculará el monto cuando la ficha tenga el costo base (${celdaBase}). Llena primero las tablas y vuelve a abrir el llenado.`);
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
 * }} p
 */
export async function armarPropuesta({ esquema, adjuntos, datosDe, actuales, decisivas = new Map(), calculan = null }) {
  const porCampo = new Map(); // id → [{ valor, fuentes: [] }]
  const porTabla = new Map(); // id → [{ clave, valores: { col: opciones[] } }] en orden de aparición
  const porControl = new Map(); // id de control → opciones (totales que declaran los documentos)
  const archivos = [];
  const avisos = [];
  const rechazados = []; // datos que no cumplen la regla deducida de las fórmulas (ver deducida())
  for (const a of adjuntos) {
    const est = a.analisis?.estado ?? null;
    const r = est === 'listo' ? await datosDe(a.id) : null;
    archivos.push({
      id: a.id,
      nombre: a.nombre,
      estado: est,
      campos: a.analisis?.campos ?? 0,
      // Analizado antes de que se mapearan los anexos: hay que volver a analizarlo para llenarlos.
      desactualizado: !!r && (r.version ?? 1) < VERSION_ESQUEMA,
    });
    if (!r) continue;
    for (const dato of r.datos ?? []) {
      if (!esquema.porId.has(dato.campo)) continue;
      const campo = esquema.porId.get(dato.campo);
      // Regla deducida de las fórmulas (tipos.mjs): el archivo pudo analizarse antes de tenerla.
      const ok = deducida(campo, dato.valor, dato.cita, `${campo.celda}`, rechazados);
      if (!ok) continue;
      const d = enMonto(campo, ok === true ? dato : { ...dato, valor: ok.valor }, actuales, avisos);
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

  const campos = [];
  let yaIguales = 0;

  /** Agrega una celda a la propuesta si su valor no está ya escrito. */
  function proponer(c, opciones, extra = {}, { ordenar = true } = {}) {
    // Primero la de un archivo que corrige a otros (fe de erratas), luego la más respaldada; a igual
    // respaldo, la corroborada por otros campos.
    if (ordenar)
      opciones.sort(
        (x, y) =>
          corrige(y) - corrige(x) || respaldo(y, opciones) - respaldo(x, opciones) || eco(c.id, y) - eco(c.id, x),
      );
    const actual = actuales.get(c.hoja)?.get(c.celda);
    // La celda ya dice lo que trae alguna opción: está resuelta. Salvo que la primera sea de un archivo
    // que corrige a otros (fe de erratas) y la celda conserve el valor que ese archivo reemplaza.
    const corregir = actual !== undefined && corrige(opciones[0]) && !iguales(opciones[0].valor, actual);
    if (actual !== undefined && !corregir && opciones.some((o) => iguales(o.valor, actual))) {
      yaIguales++;
      return false;
    }
    // Vacío también si conserva el valor que trae el formato en blanco (0, "-", un texto de ejemplo).
    const esVacia = vacia(actual) || (c.ejemplo && iguales(actual, c.ejemplo)) || (actual === 0 && !c.ejemplo);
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

  const cuadres = cuadrar(esquema, porControl, actuales, campos);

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
    cuadres,
  };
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
      celda: k.celda,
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
