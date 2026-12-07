// Biblioteca compartida de documentos normativos (conocimiento/catalogo.json + conocimiento/texto/).
// La comparten todas las plantillas: una norma del MEF sirve para varias fichas.
import fs from 'node:fs';
import path from 'node:path';
import { Indice, paginasDe, soloLetras } from './buscador.mjs';

const textosDe = (d) => d.textos ?? (d.texto ? [d.texto] : []);

export class Biblioteca {
  constructor(dir) {
    const catalogo = JSON.parse(fs.readFileSync(path.join(dir, 'catalogo.json'), 'utf8'));
    this.documentos = catalogo.documentos;
    this.pendientes = catalogo.pendientes ?? [];
    this.porId = new Map(this.documentos.map((d) => [d.id, d]));
    this.dir = dir;
    this.indice = new Indice();
    /** Páginas de cada texto, solo letras y números, para ubicar una cita: { doc, parte, pagina, letras } */
    this.paginas = [];
    for (const d of this.documentos) {
      textosDe(d).forEach((rel, parte) => {
        let texto;
        try {
          texto = fs.readFileSync(path.join(dir, rel), 'utf8');
        } catch {
          return; // documento sin texto extraído
        }
        this.indice.agregar(d.id, texto, parte);
        for (const { pagina, texto: pg } of paginasDe(texto)) this.paginas.push({ doc: d.id, parte, pagina, letras: soloLetras(pg) });
      });
    }
  }

  /**
   * Documento, texto y página donde aparece `cita` (comparando solo letras y números), entre los
   * documentos `permitidos`. Prueba con el inicio de la cita, que es lo que menos cambia entre extracciones.
   */
  ubicar(cita, permitidos = null) {
    const c = soloLetras(cita);
    for (const largo of [120, 60, 30]) {
      if (c.length < Math.min(largo, 30)) break;
      const aguja = c.slice(0, largo);
      const p = this.paginas.find((x) => (!permitidos || permitidos.has(x.doc)) && x.letras.includes(aguja));
      if (p) return { doc: p.doc, parte: p.parte, pagina: p.pagina };
    }
    return null;
  }

  /**
   * Cómo se muestra un documento en la app: el PDF original ('pdf') o, si el original no es un PDF
   * único (Word, Excel, varios archivos), el texto extraído ('txt'). null si no hay nada que mostrar.
   */
  vista(id, parte = 0) {
    const d = this.porId.get(id);
    if (!d) return null;
    if (/\.pdf$/i.test(d.archivo ?? '') && !/[*?]/.test(d.archivo) && textosDe(d).length <= 1) return 'pdf';
    return textosDe(d)[parte] ? 'txt' : null;
  }

  /** Ruta local del archivo que se muestra (vista de arriba), o null. */
  rutaVista(id, parte = 0) {
    const d = this.porId.get(id);
    const v = this.vista(id, parte);
    if (!d || !v) return null;
    return path.join(this.dir, v === 'pdf' ? d.archivo : textosDe(d)[parte]);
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
