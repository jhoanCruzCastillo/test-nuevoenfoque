// Cola de análisis: cuando un adjunto queda listo, se extraen sus datos para la ficha en segundo
// plano (pocos a la vez, porque cada análisis lanza la IA). El estado va en el registro del adjunto
// (`analisis`) y el resultado en <id>.datos.json, así no se vuelve a pedir a la IA.
//
//   analisis: { estado: 'en-cola' | 'analizando' | 'listo' | 'error' | 'sin-plantilla',
//               resumen?, numerales?, campos?, descartados?, ms?, error? }
import fsp from 'node:fs/promises';
import { esquemaDe } from './esquema.mjs';
import { Extractor } from './extractor.mjs';


export class Analizador {
  /**
   * @param {{
   *   adjuntos: import('../adjuntos.mjs').Adjuntos,
   *   proveedor: any,
   *   modelo?: string,
   *   plantillaDe: (idExcel: string) => import('../conocimiento/plantilla.mjs').Plantilla | null,
   *   simultaneos?: number,
   * }} deps
   */
  constructor({ adjuntos, proveedor, modelo, plantillaDe, simultaneos = 2 }) {
    this.adjuntos = adjuntos;
    this.proveedor = proveedor;
    this.modelo = modelo;
    this.plantillaDe = plantillaDe;
    this.simultaneos = simultaneos;
    this.cola = [];
    this.activos = 0;
  }

  /** Pone un adjunto en la cola (si ya está, no lo duplica). */
  async encolar(idExcel, rec) {
    if (!this.proveedor) return;
    if (!this.plantillaDe(idExcel)) {
      await this.adjuntos.actualizar(idExcel, rec.id, { analisis: { estado: 'sin-plantilla' } });
      return;
    }
    if (this.cola.some((t) => t.idExcel === idExcel && t.id === rec.id)) return;
    await this.adjuntos.actualizar(idExcel, rec.id, { analisis: { estado: 'en-cola' } });
    this.cola.push({ idExcel, id: rec.id });
    this.siguiente();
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
      const extractor = new Extractor({ proveedor: this.proveedor, modelo: this.modelo, ficha: plantilla.manifiesto.nombre });
      // Cada llamada a la IA reintenta sola sus fallas pasajeras (ver reintentos.mjs).
      const r = await extractor.analizar(esquemaDe(plantilla), doc);
      if (!(await this.adjuntos.buscar(idExcel, id))) return; // se borró mientras se analizaba
      await fsp.writeFile(this.adjuntos.rutaDatos(idExcel, id), JSON.stringify({ plantilla: plantilla.id, ...r }, null, 1));
      await this.adjuntos.actualizar(idExcel, id, {
        analisis: {
          estado: 'listo',
          resumen: r.resumen,
          numerales: r.numerales,
          campos: r.datos.length + r.filas.reduce((n, f) => n + Object.keys(f.valores).length, 0),
          filas: r.filas.length,
          descartados: r.descartados.length,
          ms: r.ms,
          // Bloques que no se pudieron leer (una llamada a la IA falló): conviene volver a analizar.
          ...(r.incompletos ? { incompletos: r.incompletos, error: r.errorParcial } : {}),
        },
      });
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
   * ya tenía dato lo conserva, y una tabla que ya tenía filas no se toca. Devuelve qué se encontró.
   */
  async buscar(idExcel, bloques, foco) {
    const plantilla = this.plantillaDe(idExcel);
    if (!plantilla) throw new Error('No se reconoció el tipo de ficha de este Excel');
    if (!this.proveedor) throw new Error('No hay un proveedor de IA configurado');
    const esquema = esquemaDe(plantilla);
    const extractor = new Extractor({ proveedor: this.proveedor, modelo: this.modelo, ficha: plantilla.manifiesto.nombre });
    const lista = (await this.adjuntos.listar(idExcel)).filter((a) => a.estado === 'listo' && a.analisis?.estado === 'listo');
    const resultado = { bloques, archivos: lista.length, datos: 0, filas: 0, conDatos: [], fallas: [] };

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
          const conFilas = new Set((previo.filas ?? []).map((f) => f.tabla));
          const filas = r.filas.filter((f) => !conFilas.has(f.tabla));
          const conTotal = new Set((previo.totales ?? []).map((t) => t.control));
          const totales = (r.totales ?? []).filter((t) => !conTotal.has(t.control));
          if (!nuevos.length && !filas.length && !totales.length) continue;
          previo.datos.push(...nuevos);
          previo.filas = [...(previo.filas ?? []), ...filas];
          previo.totales = [...(previo.totales ?? []), ...totales];
          previo.numerales = [...new Set([...(previo.numerales ?? []), ...bloques])];
          await fsp.writeFile(this.adjuntos.rutaDatos(idExcel, a.id), JSON.stringify(previo, null, 1));
          resultado.datos += nuevos.length;
          resultado.filas += filas.length;
          resultado.conDatos.push(a.nombre);
        } catch (e) {
          console.warn(`[llenado] búsqueda en ${a.nombre}:`, e.message);
          resultado.fallas.push(a.nombre);
        }
      }
    };
    await Promise.all(Array.from({ length: Math.min(3, lista.length) }, trabajador));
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
