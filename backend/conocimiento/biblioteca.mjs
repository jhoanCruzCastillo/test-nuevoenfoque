// Biblioteca compartida de documentos normativos (conocimiento/catalogo.json + conocimiento/texto/).
// La comparten todas las plantillas: una norma del MEF sirve para varias fichas.
import fs from 'node:fs';
import path from 'node:path';
import { Indice } from './buscador.mjs';

export class Biblioteca {
  constructor(dir) {
    const catalogo = JSON.parse(fs.readFileSync(path.join(dir, 'catalogo.json'), 'utf8'));
    this.documentos = catalogo.documentos;
    this.pendientes = catalogo.pendientes ?? [];
    this.porId = new Map(this.documentos.map((d) => [d.id, d]));
    this.indice = new Indice();
    for (const d of this.documentos) {
      for (const rel of d.textos ?? (d.texto ? [d.texto] : [])) {
        try {
          this.indice.agregar(d.id, fs.readFileSync(path.join(dir, rel), 'utf8'));
        } catch {
          /* documento sin texto extraído */
        }
      }
    }
  }

  get fragmentos() {
    return this.indice.frags.length;
  }

  documento(id) {
    return this.porId.get(id) ?? null;
  }

  /** Datos públicos de un documento (sin rutas locales). */
  static publico({ id, titulo, emisor, norma, url, uso, secciones }) {
    return { id, titulo, emisor, norma, url: url ?? null, uso, secciones: secciones ?? [] };
  }

  buscar(consulta, opciones) {
    return this.indice.buscar(consulta, opciones).map((r) => {
      const d = this.porId.get(r.doc);
      return { ...r, titulo: d?.titulo ?? r.doc, norma: d?.norma ?? '' };
    });
  }
}
