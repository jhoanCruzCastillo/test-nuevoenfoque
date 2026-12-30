// Cola de análisis: cuando un adjunto queda listo, se extraen sus datos para la ficha en segundo
// plano (pocos a la vez, porque cada análisis lanza la IA). El estado va en el registro del adjunto
// (`analisis`) y el resultado en <id>.datos.json, así no se vuelve a pedir a la IA.
//
//   analisis: { estado: 'en-cola' | 'analizando' | 'listo' | 'error' | 'sin-plantilla',
//               resumen?, numerales?, campos?, descartados?, ms?, error? }
import fsp from 'node:fs/promises';
import { Extractor } from './extractor.mjs';
import { clave } from './valores.mjs';
import { consecuenciasDePlantilla } from './impacto.mjs';
import { esquemaListo } from './tipos.mjs';

/**
 * Esquema de la plantilla con las reglas deducidas de las fórmulas (ver tipos.mjs) y lo que decide cada
 * campo decisivo (la IA lo ve al extraer).
 */
async function esquemaConConsecuencias(plantilla) {
  const esquema = await esquemaListo(plantilla);
  esquema.consecuencias ??= await consecuenciasDePlantilla(plantilla, esquema);
  return esquema;
}


const vacio = (v) => v === undefined || v === null || String(v).trim() === '';

/** ¿Dos filas leídas de una tabla son la misma? Coinciden en todas las columnas de su clave que ambas traen. */
function mismaFila(tabla, a, b) {
  const cols = (tabla?.clave ?? []).filter((c) => !vacio(a.valores?.[c]) && !vacio(b.valores?.[c]));
  return cols.length > 0 && cols.every((c) => clave(a.valores[c]) === clave(b.valores[c]));
}

export class Analizador {
  /**
   * @param {{
   *   adjuntos: import('../adjuntos.mjs').Adjuntos,
   *   proveedor: any,
   *   modelo?: string,
   *   plantillaDe: (idExcel: string) => import('../conocimiento/plantilla.mjs').Plantilla | null,
   *   simultaneos?: number,
   *   fichaConocida?: (idExcel: string, rec: any) => Promise<{ ficha: object, datos: object | null } | null>,
   * }} deps
   *   fichaConocida: en un Formato 7A, si el archivo es el Excel de una ficha técnica conocida y, cuando se puede, sus
   *   datos exactos (sin IA); ver ficha-origen.mjs
   */
  constructor({ adjuntos, proveedor, modelo, plantillaDe, simultaneos = 2, fichaConocida = null }) {
    this.fichaConocida = fichaConocida;
    this.adjuntos = adjuntos;
    this.proveedor = proveedor;
    this.modelo = modelo;
    this.plantillaDe = plantillaDe;
    this.simultaneos = simultaneos;
    this.cola = [];
    this.activos = 0;
  }

  /**
   * Con qué estado de análisis queda un archivo recién leído, antes de que encolar() lo tome: el mismo
   * que encolar() le va a poner. null si no hay IA (entonces no se analiza, salvo el Excel de la ficha de un 7A).
   */
  estadoInicial(idExcel, rec) {
    if (!this.proveedor) return rec?.clase === 'hoja' && this.plantillaDe(idExcel)?.manifiesto.origen ? { estado: 'en-cola' } : null;
    return { estado: this.plantillaDe(idExcel) ? 'en-cola' : 'sin-plantilla' };
  }

  /** Pone un adjunto en la cola (si ya está, no lo duplica). */
  async encolar(idExcel, rec) {
    if (await this.leerFicha(idExcel, rec)) return;
    if (!this.proveedor) {
      if (rec.analisis) await this.adjuntos.actualizar(idExcel, rec.id, { analisis: null });
      return;
    }
    if (!this.plantillaDe(idExcel)) {
      await this.adjuntos.actualizar(idExcel, rec.id, { analisis: { estado: 'sin-plantilla' } });
      return;
    }
    if (this.cola.some((t) => t.idExcel === idExcel && t.id === rec.id)) return;
    await this.adjuntos.actualizar(idExcel, rec.id, { analisis: { estado: 'en-cola' } });
    this.cola.push({ idExcel, id: rec.id });
    this.siguiente();
  }

  /** Un Formato 7A y el Excel de su ficha técnica: se anota cuál es y, si se puede leer sin IA, sus datos. true = ya está. */
  async leerFicha(idExcel, rec) {
    if (!this.fichaConocida || !this.plantillaDe(idExcel)?.manifiesto.origen) return false;
    try {
      const r = await this.fichaConocida(idExcel, rec);
      if (!r) return false;
      await this.adjuntos.actualizar(idExcel, rec.id, (a) => ({ ficha: { ...r.ficha, ...(a.ficha ?? {}), plantilla: r.ficha.plantilla } }));
      if (!r.datos) return false;
      await this.guardar(idExcel, rec.id, this.plantillaDe(idExcel), r.datos);
      console.log(`[llenado] ${rec.nombre}: ${r.datos.datos.length} datos leídos de la ficha, sin IA (${r.datos.ms} ms)`);
      return true;
    } catch (e) {
      console.warn(`[llenado] ${rec.nombre}: no se pudo leer como ficha técnica:`, e.message);
      return false;
    }
  }

  /** Guarda lo que se sacó de un archivo y cómo quedó su análisis. */
  async guardar(idExcel, id, plantilla, r) {
    await fsp.writeFile(this.adjuntos.rutaDatos(idExcel, id), JSON.stringify({ plantilla: plantilla.id, ...r }, null, 1));
    await this.adjuntos.actualizar(idExcel, id, (a) => ({
      ...(r.ficha && !a.ficha ? { ficha: { ...r.ficha, como: 'ia' } } : {}),
      analisis: {
        estado: 'listo',
        resumen: r.resumen,
        numerales: r.numerales,
        campos: r.datos.length + r.filas.reduce((n, f) => n + Object.keys(f.valores).length, 0),
        filas: r.filas.length,
        descartados: r.descartados.length,
        ms: r.ms,
        ...(r.exacto ? { exacto: true } : {}),
        // Bloques que no se pudieron leer (una llamada a la IA falló): conviene volver a analizar.
        ...(r.incompletos ? { incompletos: r.incompletos, error: r.errorParcial } : {}),
      },
    }));
  }

  /**
   * Al arrancar: retomar los análisis que quedaron a medias y los que nunca se encolaron (archivo listo
   * sin análisis: p. ej. si falló la escritura del índice al encolarlo).
   */
  async reanudar(idsExcel) {
    for (const idExcel of idsExcel) {
      for (const a of await this.adjuntos.listar(idExcel)) {
        if (a.estado === 'listo' && (!a.analisis || ['en-cola', 'analizando'].includes(a.analisis.estado))) await this.encolar(idExcel, a);
      }
    }
  }

  siguiente() {
    while (this.activos < this.simultaneos && this.cola.length) {
      const t = this.cola.shift();
      this.activos++;
      this.procesar(t)
        .catch((e) => console.error('[llenado] análisis:', e))
        .finally(() => {
          this.activos--;
          this.siguiente();
        });
    }
  }

  async procesar({ idExcel, id }) {
    const a = await this.adjuntos.buscar(idExcel, id);
    const plantilla = this.plantillaDe(idExcel);
    if (!a || !plantilla) return; // se borró mientras esperaba
    await this.adjuntos.actualizar(idExcel, id, { analisis: { estado: 'analizando' } });
    try {
      const doc = await this.adjuntos.contenido(idExcel, a);
      const extractor = new Extractor({ proveedor: this.proveedor, modelo: this.modelo, ficha: plantilla.manifiesto.nombre, conOrigen: !!plantilla.manifiesto.origen });
      const esquema = await esquemaConConsecuencias(plantilla);
      // Cada llamada a la IA reintenta sola sus fallas pasajeras (ver reintentos.mjs) y las partes que fallan
      // tienen una segunda vuelta (extraerBloques). Si aun así falla el análisis entero, se intenta una vez
      // más antes de darlo por fallido.
      let r;
      try {
        r = await extractor.analizar(esquema, doc);
      } catch (e) {
        if (!(await this.adjuntos.buscar(idExcel, id))) return;
        console.warn(`[llenado] ${a.nombre}: ${e.message}; se vuelve a analizar en 30 s`);
        await new Promise((ok) => setTimeout(ok, 30_000));
        if (!(await this.adjuntos.buscar(idExcel, id))) return;
        r = await extractor.analizar(esquema, doc);
      }
      if (!(await this.adjuntos.buscar(idExcel, id))) return; // se borró mientras se analizaba
      await this.guardar(idExcel, id, plantilla, r);
      console.log(
        `[llenado] ${a.nombre}: ${r.datos.length} datos y ${r.filas.length} filas de tablas (bloques ${r.numerales.join(', ') || '—'}) en ${r.ms} ms` +
          (r.recuperados ? ` · repesca: ${r.recuperados.join(', ')}` : '') +
          (r.incompletos ? ` · INCOMPLETO, fallaron los bloques ${r.incompletos.join(', ')}: ${r.errorParcial}` : ''),
      );
    } catch (e) {
      console.warn(`[llenado] ${a.nombre}:`, e.message);
      await this.adjuntos.actualizar(idExcel, id, { analisis: { estado: 'error', error: e.message.slice(0, 300) } });
    }
  }

  /**
   * Búsqueda dirigida en todos los archivos ya analizados: se vuelven a leer solo para `bloques`, con el
   * motivo (`foco`). Lo nuevo se suma al análisis guardado de cada archivo, sin borrar nada: un campo que
   * ya tenía dato lo conserva; en una tabla que ya tenía filas solo se completan las celdas vacías de una fila
   * ya leída (la misma clave), y una fila que otro archivo ya trae igual no se agrega. Devuelve qué se encontró:
   * `datos` y `filas` cuentan lo que se sumó a los análisis (no lo que queda por llenar: eso lo dice la
   * propuesta, ver hallazgos.mjs) y `hallazgos` dice qué campos y tablas fueron.
   */
  async buscar(idExcel, bloques, foco) {
    const plantilla = this.plantillaDe(idExcel);
    if (!plantilla) throw new Error('No se reconoció el tipo de ficha de este Excel');
    if (!this.proveedor) throw new Error('No hay un proveedor de IA configurado');
    const esquema = await esquemaConConsecuencias(plantilla);
    const extractor = new Extractor({ proveedor: this.proveedor, modelo: this.modelo, ficha: plantilla.manifiesto.nombre });
    const lista = (await this.adjuntos.listar(idExcel)).filter((a) => a.estado === 'listo' && a.analisis?.estado === 'listo' && !a.analisis.exacto); // de una ficha leída sin IA ya se sacó todo
    const resultado = { bloques, archivos: lista.length, datos: 0, filas: 0, conDatos: [], fallas: [], hallazgos: { campos: [], tablas: [] } };
    const camposHallados = new Set();
    const tablasHalladas = new Set();
    // Filas de tablas que ya leyó algún archivo (antes de buscar): una fila igual que no trae nada nuevo no se
    // guarda ni se cuenta (sería la misma fila leída de otro documento).
    const leidas = new Map();
    for (const a of lista)
      for (const f of (await this.datos(idExcel, a.id))?.filas ?? []) leidas.set(f.tabla, [...(leidas.get(f.tabla) ?? []), f]);
    const aporta = (f) => {
      const otra = (leidas.get(f.tabla) ?? []).find((p) => mismaFila(esquema.tablas.get(f.tabla), p, f));
      return !otra || Object.entries(f.valores ?? {}).some(([col, v]) => !vacio(v) && vacio(otra.valores?.[col]));
    };

    let sig = 0;
    const trabajador = async () => {
      while (sig < lista.length) {
        const a = lista[sig++];
        try {
          const previo = await this.datos(idExcel, a.id);
          if (!previo) continue;
          const doc = await this.adjuntos.contenido(idExcel, a);
          const r = await extractor.buscarBloques(esquema, doc, bloques, foco);
          const tiene = new Set(previo.datos.map((d) => d.campo));
          const nuevos = r.datos.filter((d) => !tiene.has(d.campo));
          // Tablas: si el archivo ya tenía filas de esa tabla, no se agregan filas (serían repetidas), pero sí
          // se completan las celdas que le faltaban a una fila ya leída (la misma fila: igual en su clave).
          const previas = new Map();
          for (const f of previo.filas ?? []) previas.set(f.tabla, [...(previas.get(f.tabla) ?? []), f]);
          const filas = [];
          let completadas = 0;
          for (const f of r.filas) {
            const ya = previas.get(f.tabla);
            if (!ya?.length) {
              if (aporta(f)) {
                filas.push(f);
                tablasHalladas.add(f.tabla);
              }
              continue;
            }
            const igual = ya.find((p) => mismaFila(esquema.tablas.get(f.tabla), p, f));
            if (!igual) continue;
            let n = 0;
            for (const [col, v] of Object.entries(f.valores ?? {})) {
              if (vacio(v) || !vacio(igual.valores?.[col])) continue;
              (igual.valores ??= {})[col] = v;
              n++;
            }
            if (n && f.cita && !String(igual.cita ?? '').includes(f.cita)) igual.cita = [igual.cita, f.cita].filter(Boolean).join(' | ').slice(0, 1200);
            if (n) tablasHalladas.add(f.tabla);
            completadas += n;
          }
          const conTotal = new Set((previo.totales ?? []).map((t) => t.control));
          const totales = (r.totales ?? []).filter((t) => !conTotal.has(t.control));
          if (!nuevos.length && !filas.length && !totales.length && !completadas) continue;
          previo.datos.push(...nuevos);
          for (const d of nuevos) camposHallados.add(d.campo);
          previo.filas = [...(previo.filas ?? []), ...filas];
          previo.totales = [...(previo.totales ?? []), ...totales];
          previo.numerales = [...new Set([...(previo.numerales ?? []), ...bloques])];
          await fsp.writeFile(this.adjuntos.rutaDatos(idExcel, a.id), JSON.stringify(previo, null, 1));
          resultado.datos += nuevos.length + completadas;
          resultado.filas += filas.length;
          resultado.conDatos.push(a.nombre);
        } catch (e) {
          console.warn(`[llenado] búsqueda en ${a.nombre}:`, e.message);
          resultado.fallas.push(a.nombre);
        }
      }
    };
    await Promise.all(Array.from({ length: Math.min(3, lista.length) }, trabajador));
    resultado.hallazgos = { campos: [...camposHallados], tablas: [...tablasHalladas] };
    console.log(
      `[llenado] búsqueda (bloques ${bloques.join(', ')}) en ${lista.length} archivos: ${resultado.datos} datos y ${resultado.filas} filas nuevas` +
        (resultado.fallas.length ? ` · fallaron ${resultado.fallas.join(', ')}` : ''),
    );
    return resultado;
  }

  /** Datos extraídos de un adjunto (o null si no se analizó). */
  async datos(idExcel, id) {
    try {
      return JSON.parse(await fsp.readFile(this.adjuntos.rutaDatos(idExcel, id), 'utf8'));
    } catch {
      return null;
    }
  }
}
