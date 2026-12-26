// Un tipo de ficha: su manifiesto (plantilla.json), sus campos, sus numerales y el texto de su
// instructivo. Ver conocimiento/README.md.
import fs from 'node:fs';
import path from 'node:path';
import { Biblioteca } from './biblioteca.mjs';
import { mejorCita } from './buscador.mjs';
import { codigosPorNombre, opcionesPorClave } from '../llenado/valores.mjs';
import { libroDe } from '../xlsx-celdas.mjs';
import { mostrarFilasEnSync, ocultasDe } from '../xlsx-filas.mjs';
import { huecosDeFormula, ponerFormulasEnSync } from '../xlsx-formulas.mjs';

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
    // Listas muy largas (distritos, provincias): a la IA no se le muestran, pero lo que escriba se ajusta a su opción.
    // Un catálogo «código | nombre | …» (el ubigeo) convierte los nombres en su código.
    const catalogos = new Map(Object.entries(this.anexos.catalogos ?? {}).map(([n, valores]) => [n, / \| /.test(valores[0] ?? '') ? codigosPorNombre(valores) : opcionesPorClave(valores)]));
    for (const c of [...this.campos, ...this.anexos.hojas.flatMap((h) => h.campos)]) {
      const opciones = catalogos.get(c.validacion?.catalogo);
      if (opciones) Object.defineProperty(c.validacion, 'opciones', { value: opciones }); // no viaja al navegador
    }
    // Filas que el formato oficial oculta por error y el instructivo pide llenar (se muestran); lo que
    // siga oculto no se llena, no se revisa y no sale en la guía.
    this.mostrarFilas = m.mostrarFilas ?? [];
    this.firmaVisibles = this.mostrarFilas.length ? JSON.stringify(this.mostrarFilas.map(({ hoja, filas }) => [hoja, filas])) : null;
    this.omitidos = this.quitarOcultos();
    // Fórmulas que el formato oficial olvidó (ver xlsx-formulas.mjs): van en la ficha en blanco y en cada
    // ficha antes de abrirla; sus celdas dejan de ser campos.
    this.formulasFaltantes = this.ponerFormulasFaltantes();
    this.firmaFormulas = this.formulasFaltantes.length
      ? JSON.stringify(this.formulasFaltantes.map(({ hoja, celda, formula }) => [hoja, celda, formula]))
      : null;
    // Campos de la guía: los de la hoja principal y los fijos de los anexos, cada uno con su hoja.
    this.camposGuia = [
      ...this.campos.map((c) => ({ ...c, hoja: m.hojaPrincipal })),
      ...this.anexos.hojas.flatMap((h) => h.campos.map((c) => ({ ...c, hoja: h.hoja }))),
    ];
    this.campoPorId = new Map(this.camposGuia.map((c) => [c.id, c]));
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

  /**
   * Muestra en la ficha en blanco las filas de `mostrarFilas` y quita de los campos (y de las filas de las
   * tablas de los anexos) lo que la ficha no muestra: filas, columnas u hojas ocultas.
   * @returns {{ campos: number, filasTabla: number, mostradas: number }}
   */
  quitarOcultos() {
    const r = { campos: 0, filasTabla: 0, mostradas: 0 };
    if (!this.rutaBase) return r;
    try {
      r.mostradas = mostrarFilasEnSync(this.rutaBase, this.mostrarFilas);
      const principal = this.manifiesto.hojaPrincipal;
      const hojas = [principal, ...this.anexos.hojas.map((h) => h.hoja)];
      const oc = ocultasDe(fs.readFileSync(this.rutaBase), hojas);
      const visible = (hoja, c) => !oc.get(hoja)?.oculta(c.fila, c.col);
      const antes = this.campos.length;
      this.campos = this.campos.filter((c) => visible(principal, c));
      r.campos += antes - this.campos.length;
      for (const h of this.anexos.hojas) {
        const n = h.campos.length;
        h.campos = h.campos.filter((c) => visible(h.hoja, c));
        r.campos += n - h.campos.length;
        const o = oc.get(h.hoja);
        for (const t of h.tablas ?? []) {
          t.ocultas = [];
          for (let f = t.filaIni; f <= t.filaFin; f++) if (o?.filas.has(f)) t.ocultas.push(f);
          r.filasTabla += t.ocultas.length;
        }
      }
    } catch (e) {
      console.warn(`[plantillas] ${this.id}: no se pudo leer qué está oculto en la ficha base: ${e.message}`);
    }
    return r;
  }

  /**
   * Pone en la ficha en blanco las fórmulas que el formato oficial olvidó en celdas que son campos (lo que el
   * formato bloquea nadie lo llena a mano, así que no se toca) y quita esos campos: con su fórmula, la ficha
   * los calcula. Devuelve las fórmulas de todos los campos quitados así, puestas ahora o en una carga
   * anterior, para ponerlas también en cada ficha.
   * @returns {{ hoja: string, celda: string, formula: string }[]}
   */
  ponerFormulasFaltantes() {
    if (!this.rutaBase) return [];
    try {
      const principal = this.manifiesto.hojaPrincipal;
      const grupos = [{ hoja: principal, lista: () => this.campos, poner: (l) => (this.campos = l) }];
      for (const h of this.anexos.hojas) grupos.push({ hoja: h.hoja, lista: () => h.campos, poner: (l) => (h.campos = l) });
      const libro = libroDe(fs.readFileSync(this.rutaBase));
      const pedidos = [];
      const puestas = [];
      for (const g of grupos) {
        const m = libro.hoja(g.hoja);
        if (!m) continue;
        const celdas = new Set(g.lista().map((c) => c.celda));
        for (const x of huecosDeFormula(m)) if (celdas.has(x.celda)) pedidos.push({ hoja: g.hoja, celda: x.celda, formula: x.formula });
        // Campos que ya tienen fórmula en la ficha en blanco (puesta en una carga anterior) o que la tendrán.
        const nuevas = new Set(pedidos.filter((p) => p.hoja === g.hoja).map((p) => p.celda));
        g.poner(
          g.lista().filter((c) => {
            const f = m.formulas.has(c.celda) ? m.formula(c.celda) : null;
            if (f) puestas.push({ hoja: g.hoja, celda: c.celda, formula: f });
            return !f && !nuevas.has(c.celda);
          }),
        );
      }
      if (pedidos.length) {
        const escritas = ponerFormulasEnSync(this.rutaBase, pedidos);
        console.log(`[plantillas] ${this.id}: el formato no traía la fórmula de ${escritas.join(', ')}; se puso en la ficha en blanco`);
      }
      return [...puestas, ...pedidos].sort((a, b) => a.hoja.localeCompare(b.hoja) || a.celda.localeCompare(b.celda, 'en', { numeric: true }));
    } catch (e) {
      console.warn(`[plantillas] ${this.id}: no se pudieron revisar las fórmulas de la ficha base: ${e.message}`);
      return [];
    }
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
    // Los bloques de los anexos van como numerales (sin texto del instructivo) para titular sus campos.
    const ids = new Set(this.secciones.map((s) => s.id));
    const deAnexos = [];
    for (const h of this.anexos.hojas)
      for (const b of [{ id: h.codigo, titulo: h.titulo }, ...(h.bloques ?? [])]) {
        if (!b.id || ids.has(b.id)) continue;
        ids.add(b.id);
        const padre = b.id.includes('.') ? b.id.slice(0, b.id.lastIndexOf('.')) : null;
        deAnexos.push({ id: b.id, titulo: b.titulo, padre: padre && ids.has(padre) ? padre : null });
      }
    return {
      ...this.info(),
      hoja: this.manifiesto.hojaPrincipal,
      secciones: [...this.secciones.map(({ id, titulo, padre, filaIni, filaFin }) => ({ id, titulo, padre, filaIni, filaFin })), ...deAnexos],
      campos: this.camposGuia,
      // Tablas de filas variables de los anexos, sin expandir (miles de celdas): el navegador arma un
      // campo por celda visible con id "<código>!<celda>", el mismo de la propuesta de llenado.
      tablas: this.anexos.hojas.flatMap((h) =>
        (h.tablas ?? []).map((t) => ({
          hoja: h.hoja,
          codigo: h.codigo,
          id: t.id,
          titulo: t.titulo,
          seccion: t.seccion ?? t.id,
          nota: t.nota ?? '',
          filaIni: t.filaIni,
          filaFin: t.filaFin,
          ocultas: t.ocultas ?? [],
          columnas: t.columnas.map(({ col, colFin, nombre, validacion }) => ({ col, colFin: colFin ?? col, nombre, validacion: validacion ?? null })),
        })),
      ),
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
    const hoja = c.hoja ?? this.manifiesto.hojaPrincipal;
    const lineas = [`- Celda: ${c.rango} (hoja ${hoja}), numeral ${c.seccion}`];
    if (c.etiqueta) lineas.push(`- Etiqueta en la fila: ${c.etiqueta}`);
    if (c.columna) lineas.push(`- Encabezado de la columna: ${c.columna}`);
    if (c.predefinido) lineas.push(`- Valor predefinido en el formato: ${c.ejemplo}`);
    if (c.validacion?.tipo === 'lista') lineas.push(`- Valores permitidos (lista desplegable): ${c.validacion.valores.join(' | ')}`);
    if (c.validacion?.tipo === 'catalogo') lineas.push(`- Qué se escribe: ${c.validacion.detalle}`);
    if (c.validacion?.tipo === 'numero') lineas.push(`- Regla de validación: ${c.validacion.detalle}`);
    if (c.validacion?.tipo === 'fecha') lineas.push('- Tipo de dato: fecha calendario (dd/mm/aaaa), no un número de periodo');
    if (c.validacion?.ayuda) lineas.push(`- Mensaje de ayuda del formato: ${c.validacion.ayuda}`);
    if (c.nota) lineas.push(`- Cómo se llena la tabla: ${c.nota}`);
    return lineas.join('\n');
  }

  /** Campo de la guía por id: un campo fijo o la celda "<código>!<celda>" de una tabla de un anexo. */
  campoGuia(id) {
    const fijo = this.campoPorId.get(id);
    if (fijo) return fijo;
    const m = /^(.+)!([A-Z]+)(\d+)$/.exec(String(id ?? ''));
    const h = m && this.anexos.hojas.find((x) => x.codigo === m[1]);
    if (!h) return null;
    const fila = Number(m[3]);
    for (const t of h.tablas ?? []) {
      const k = t.columnas.find((x) => x.col === m[2]);
      if (!k || fila < t.filaIni || fila > t.filaFin || t.ocultas?.includes(fila)) continue;
      const celda = `${m[2]}${fila}`;
      return {
        id,
        hoja: h.hoja,
        celda,
        rango: k.colFin && k.colFin !== k.col ? `${celda}:${k.colFin}${fila}` : celda,
        seccion: t.seccion ?? t.id,
        etiqueta: `${t.titulo} · fila ${fila - t.filaIni + 1}`,
        columna: k.nombre,
        ejemplo: '',
        validacion: k.validacion ?? null,
        nota: t.nota ?? '',
      };
    }
    return null;
  }

  /**
   * Contexto para la IA: el campo donde está el usuario, el texto literal del instructivo de ese
   * numeral y fragmentos de normas relevantes a la pregunta.
   */
  contextoChat({ campoId, seccionId, pregunta, soloPropios = false }) {
    const campo = campoId ? this.campoGuia(campoId) : null;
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
    // En una ficha D1 no se enumera la biblioteca: el usuario no puede abrirla (propios.mjs).
    if (!soloPropios) partes.push(`## Documentos disponibles en la plataforma\n${this.documentos.map((d) => `- ${d.titulo} (${d.norma})`).join('\n')}`);

    // Fuentes que la app deja abrir, cada una en su página y con la frase más relevante resaltada:
    // primero el numeral del instructivo (si se ubica en un documento), luego los fragmentos.
    const fuentes = [];
    if (sec) {
      const cuerpo = (this.textoSeccion(sec) ?? '').replace(/^##.*$/gm, '').trim();
      const cita = cuerpo && mejorCita(cuerpo, consulta);
      const donde = cita && this.biblioteca.ubicar(cita, this.idsDocumentos);
      if (donde) fuentes.push(this.fuente(donde.doc, donde.parte, donde.pagina, cita, `numeral ${sec}`));
    }
    for (const f of frags) fuentes.push(this.fuente(f.doc, f.parte, f.pagina, mejorCita(f.texto, consulta)));
    const vistas = new Set();
    const unicas = fuentes.filter((f) => {
      const k = `${f.doc}|${f.pagina}|${f.cita}`;
      return !vistas.has(k) && vistas.add(k);
    });
    return { texto: partes.join('\n\n'), fuentes: soloPropios ? [] : unicas };
  }

  /** Una fuente del chat: documento, dónde está la cita y la URL para verlo (null si no se puede ver). */
  fuente(doc, parte, pagina, cita, detalle = null) {
    const d = this.biblioteca.documento(doc);
    const vista = this.biblioteca.vista(doc, parte);
    const base = `/api/plantillas/${encodeURIComponent(this.id)}/documentos/${encodeURIComponent(doc)}`;
    return {
      doc,
      titulo: d?.titulo ?? doc,
      norma: d?.norma ?? '',
      detalle,
      pagina: pagina ?? null,
      cita,
      vista,
      url: vista ? (vista === 'pdf' ? base : `${base}/texto/${parte}`) : null,
    };
  }
}
