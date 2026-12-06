// Un tipo de ficha: su manifiesto (plantilla.json), sus campos, sus numerales y el texto de su
// instructivo. Ver conocimiento/README.md.
import fs from 'node:fs';
import path from 'node:path';
import { Biblioteca } from './biblioteca.mjs';

/** Numeral y sus padres: "8.2.1" → ["8.2.1", "8.2", "8"]. */
function cadenaDe(id) {
  const out = [];
  for (let x = id; x; x = x.includes('.') ? x.slice(0, x.lastIndexOf('.')) : null) out.push(x);
  return out;
}

export class Plantilla {
  /**
   * @param {string} dir carpeta de la plantilla
   * @param {Biblioteca} biblioteca documentos compartidos
   */
  constructor(dir, biblioteca) {
    const leer = (rel) => JSON.parse(fs.readFileSync(path.join(dir, rel), 'utf8'));
    const m = leer('plantilla.json');
    if (!m.id || !m.hojaPrincipal) throw new Error(`${dir}: plantilla.json necesita "id" y "hojaPrincipal"`);
    this.manifiesto = m;
    this.id = m.id;
    // Ficha en blanco de la que se copia cada proyecto nuevo (el conocimiento no se copia: se reutiliza).
    this.rutaBase = m.base && fs.existsSync(path.join(dir, m.base)) ? path.join(dir, m.base) : null;
    this.biblioteca = biblioteca;
    this.campos = leer(m.datos?.campos ?? 'campos.json');
    this.secciones = leer(m.datos?.secciones ?? 'secciones.json');
    // Hojas que se llenan además de la principal (campos fijos y tablas de filas variables).
    this.anexos = m.datos?.anexos ? leer(m.datos.anexos) : { hojas: [] };
    this.campoPorId = new Map(this.campos.map((c) => [c.id, c]));
    this.seccionPorId = new Map(this.secciones.map((s) => [s.id, s]));
    this.textos = new Map(
      this.secciones.map((s) => {
        try {
          return [s.id, fs.readFileSync(path.join(dir, s.archivo), 'utf8')];
        } catch {
          return [s.id, ''];
        }
      }),
    );
    // Documentos de la biblioteca que usa esta ficha.
    const ids = m.documentos === '*' || !m.documentos ? null : new Set(m.documentos);
    this.documentos = biblioteca.documentos.filter((d) => !ids || ids.has(d.id));
    this.idsDocumentos = new Set(this.documentos.map((d) => d.id));
  }

  /** Cuántas de las hojas pedidas por `reconocer.hojas` tiene el libro (0 si falta alguna). */
  coincidencia(hojas) {
    const pedidas = this.manifiesto.reconocer?.hojas ?? [this.manifiesto.hojaPrincipal];
    const tiene = new Set(hojas.map((h) => h.trim().toLowerCase()));
    return pedidas.every((h) => tiene.has(h.trim().toLowerCase())) ? pedidas.length : 0;
  }

  /** Ficha corta para listas (sin campos). */
  info() {
    const { id, nombre, nombreCorto, sector, emisor, descripcion } = this.manifiesto;
    return { id, nombre, nombreCorto: nombreCorto ?? nombre, sector, emisor, descripcion, tieneBase: !!this.rutaBase };
  }

  /** Lo que necesita el navegador para marcar campos y mostrar la guía. */
  guia() {
    return {
      ...this.info(),
      hoja: this.manifiesto.hojaPrincipal,
      secciones: this.secciones.map(({ id, titulo, padre, filaIni, filaFin }) => ({ id, titulo, padre, filaIni, filaFin })),
      campos: this.campos,
      documentos: this.documentos.map(Biblioteca.publico),
      pendientes: this.biblioteca.pendientes,
    };
  }

  /** Texto del instructivo de un numeral; si el numeral solo es un título, junta el de sus hijos. */
  textoSeccion(id) {
    const propio = this.textos.get(id);
    if (propio === undefined) return null;
    const cuerpo = propio.replace(/^##.*\n/, '').trim();
    if (cuerpo.length > 60) return propio;
    const hijos = this.secciones.filter((s) => s.padre === id).map((s) => this.textos.get(s.id) || '');
    return [propio, ...hijos].join('\n\n');
  }

  /** Documentos que aplican a un numeral (por el numeral o cualquiera de sus padres). */
  documentosDe(id) {
    const cadena = cadenaDe(id);
    return this.documentos.filter((d) => d.secciones?.some((s) => s === '*' || cadena.includes(s)));
  }

  /** Instrucciones propias de esta ficha para la IA (se suman a las generales de la plataforma). */
  instruccionesIa() {
    const a = this.manifiesto.asistente ?? {};
    return { dominio: a.dominio ?? this.manifiesto.nombre, reglas: a.reglas ?? [] };
  }

  describirCampo(c) {
    const hoja = this.manifiesto.hojaPrincipal;
    const lineas = [`- Celda: ${c.rango} (hoja ${hoja}), numeral ${c.seccion}`];
    if (c.etiqueta) lineas.push(`- Etiqueta en la fila: ${c.etiqueta}`);
    if (c.columna) lineas.push(`- Encabezado de la columna: ${c.columna}`);
    if (c.predefinido) lineas.push(`- Valor predefinido en el formato: ${c.ejemplo}`);
    if (c.validacion?.tipo === 'lista') lineas.push(`- Valores permitidos (lista desplegable): ${c.validacion.valores.join(' | ')}`);
    if (c.validacion?.tipo === 'numero') lineas.push(`- Regla de validación: ${c.validacion.detalle}`);
    if (c.validacion?.tipo === 'fecha') lineas.push('- Tipo de dato: fecha calendario (dd/mm/aaaa), no un número de periodo');
    if (c.validacion?.ayuda) lineas.push(`- Mensaje de ayuda del formato: ${c.validacion.ayuda}`);
    return lineas.join('\n');
  }

  /**
   * Contexto para la IA: el campo donde está el usuario, el texto literal del instructivo de ese
   * numeral y fragmentos de normas relevantes a la pregunta.
   */
  contextoChat({ campoId, seccionId, pregunta }) {
    const campo = campoId ? this.campoPorId.get(campoId) : null;
    const sec = campo?.seccion ?? seccionId ?? null;
    const s = sec ? this.seccionPorId.get(sec) : null;
    const partes = [`## Ficha\n${this.manifiesto.nombre}`];
    if (campo) partes.push(`## Campo seleccionado\n${this.describirCampo(campo)}`);
    if (sec) {
      const txt = this.textoSeccion(sec) ?? '';
      partes.push(`## Instructivo, numeral ${sec}${s ? ` (${s.titulo})` : ''}\n${txt.slice(0, 14000)}`);
      if (s?.padre) {
        const padre = this.textoSeccion(s.padre);
        if (padre && padre.length < 4000) partes.push(`## Instructivo, numeral ${s.padre} (contexto)\n${padre}`);
      }
    }
    const consulta = [pregunta, campo?.etiqueta, campo?.columna, s?.titulo].filter(Boolean).join(' ');
    const frags = this.biblioteca.buscar(consulta, {
      k: 5,
      permitidos: this.idsDocumentos,
      preferidos: sec ? new Set(this.documentosDe(sec).map((d) => d.id)) : null,
    });
    if (frags.length) {
      partes.push('## Fragmentos de documentos de referencia\n' + frags.map((f) => `### ${f.titulo} — ${f.norma}\n${f.texto}`).join('\n\n'));
    }
    partes.push(`## Documentos disponibles en la plataforma\n${this.documentos.map((d) => `- ${d.titulo} (${d.norma})`).join('\n')}`);
    return { texto: partes.join('\n\n'), fuentes: frags.map(({ doc, titulo, norma }) => ({ doc, titulo, norma })) };
  }
}
