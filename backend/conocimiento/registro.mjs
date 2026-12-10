// Registro de plantillas: carga todas las de conocimiento/plantillas/* al arrancar y reconoce a cuál
// corresponde un Excel subido.
import fs from 'node:fs';
import path from 'node:path';
import { sheetNames } from '../xlsx-info.mjs';
import { Biblioteca } from './biblioteca.mjs';
import { Plantilla } from './plantilla.mjs';

export class Registro {
  /** @type {Map<string, Plantilla>} */
  plantillas = new Map();
  biblioteca = null;

  /** Carga la biblioteca y cada plantilla. Una plantilla con errores se omite sin tumbar las demás. */
  static cargar(dir) {
    const r = new Registro();
    const t0 = Date.now();
    r.biblioteca = new Biblioteca(dir);
    const raiz = path.join(dir, 'plantillas');
    for (const nombre of fs.existsSync(raiz) ? fs.readdirSync(raiz) : []) {
      const carpeta = path.join(raiz, nombre);
      if (!fs.existsSync(path.join(carpeta, 'plantilla.json'))) continue;
      try {
        const p = new Plantilla(carpeta, r.biblioteca);
        r.plantillas.set(p.id, p);
        const o = p.omitidos;
        const ocultos = o.campos || o.filasTabla ? `, sin contar lo oculto (${o.campos} campos, ${o.filasTabla} filas de tablas)` : '';
        const mostradas = o.mostradas ? `; se mostraron ${o.mostradas} filas en la ficha base` : '';
        const formulas = p.formulasFaltantes.length
          ? `; ${p.formulasFaltantes.length} celdas con la fórmula que el formato no traía (${p.formulasFaltantes.map((f) => f.celda).join(', ')})`
          : '';
        console.log(
          `[plantillas] ${p.id}: ${p.secciones.length} numerales, ${p.campos.length} campos${ocultos}, ${p.documentos.length} documentos${mostradas}${formulas}`,
        );
      } catch (e) {
        console.warn(`[plantillas] se omite ${nombre}: ${e.message}`);
      }
    }
    console.log(
      `[plantillas] ${r.plantillas.size} plantilla(s); biblioteca de ${r.biblioteca.documentos.length} documentos, ` +
        `${r.biblioteca.fragmentos} fragmentos indexados en ${Date.now() - t0} ms`,
    );
    return r;
  }

  get(id) {
    return (id && this.plantillas.get(id)) || null;
  }

  lista() {
    return [...this.plantillas.values()].map((p) => p.info());
  }

  /** Id de la plantilla que corresponde al libro, o null si no es ninguna conocida. */
  async reconocer(filePath) {
    let hojas;
    try {
      hojas = await sheetNames(filePath);
    } catch {
      return null;
    }
    let mejor = null;
    let puntaje = 0;
    for (const p of this.plantillas.values()) {
      const s = p.coincidencia(hojas);
      if (s > puntaje) [mejor, puntaje] = [p, s];
    }
    return mejor?.id ?? null;
  }
}
