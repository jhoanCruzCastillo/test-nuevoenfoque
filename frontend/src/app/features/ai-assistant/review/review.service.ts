import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { saveAndWait, writeCells } from '../collabora/cell-writer';
import { EditorBridge } from '../collabora/editor-bridge';
import { AttachmentsService } from '../files/attachments.service';
import { FillService } from '../fill/fill.service';
import { AccionArreglo, Ajuste, AjusteIA, Arreglo, Busqueda, EntradaRevision, LugarRevision, Observacion, Revision } from '../models';

/**
 * Revisión del estado de la ficha abierta: qué numerales faltan y qué errores u observaciones hay, y cómo
 * están los archivos (análisis fallidos o a medias, datos que traen y la ficha no tiene). La de la ficha se
 * hace en el servidor sobre el Excel guardado, así que antes se pide a Collabora que guarde.
 */
@Injectable()
export class ReviewService {
  private readonly http = inject(HttpClient);
  private readonly bridge = inject(EditorBridge);
  private readonly attachments = inject(AttachmentsService);
  private readonly fill = inject(FillService);

  readonly result = signal<Revision | null>(null);
  readonly running = signal(false);
  readonly error = signal<string | null>(null);
  readonly current = this.result.asReadonly();
  readonly errores = computed(() => this.current()?.errores.filter((e) => e.nivel === 'error') ?? []);
  readonly avisos = computed(() => this.current()?.errores.filter((e) => e.nivel !== 'error') ?? []);

  /** Correcciones de cada punto (clave: ver key()), una por acción: buscar, ajustar, proponer con IA. */
  readonly fixes = signal<Record<string, Partial<Record<AccionArreglo, Arreglo>>>>({});

  /** Al abrir otro Excel, el resultado anterior ya no vale. */
  reset() {
    this.result.set(null);
    this.error.set(null);
    this.fixes.set({});
  }

  key(p: LugarRevision) {
    return `${p.hoja}!${p.celda}|${p.numeral}`;
  }

  fix(p: LugarRevision, accion: AccionArreglo): Arreglo | undefined {
    return this.fixes()[this.key(p)]?.[accion];
  }

  private setFix(p: LugarRevision, accion: AccionArreglo, a: Arreglo) {
    const k = this.key(p);
    this.fixes.update((m) => ({ ...m, [k]: { ...m[k], [accion]: a } }));
  }

  private url(sufijo: string) {
    return `/api/files/${encodeURIComponent(this.attachments.excelId ?? '')}/llenado/${sufijo}`;
  }

  /**
   * Tipo 1: vuelve a leer los archivos solo para el numeral de este punto, con lo que marca la revisión
   * como motivo. Lo nuevo entra en la propuesta de llenado (nada se escribe en la ficha).
   */
  async search(p: LugarRevision & { mensaje?: string; entradas?: EntradaRevision[] }) {
    if (!this.attachments.excelId) return;
    this.setFix(p, 'buscar', { estado: 'trabajando', texto: 'Buscando en tus archivos… (puede tardar un minuto)' });
    try {
      const r = await firstValueFrom(
        this.http.post<Busqueda>(this.url('buscar'), {
          numeral: p.numeral,
          titulo: p.titulo,
          hoja: p.hoja,
          celda: p.celda,
          fila: p.fila,
          mensaje: p.mensaje ?? 'falta llenar',
          // Lo que muestra "Por qué": se busca también donde están esos datos (otro numeral, un anexo).
          entradas: (p.entradas ?? []).map((e) => ({ hoja: e.hoja, celda: e.celda, nombre: e.nombre, filaRotulo: e.filaRotulo ?? null, valor: e.valor, falta: !!e.falta })),
        }),
      );
      const n = r.datos + r.filas;
      // Un archivo que falla (la IA respondió algo ilegible o se cortó) no es definitivo: volver a buscar lo
      // reintenta, y lo que ya se encontró se conserva.
      const fallas = r.fallas.length
        ? ` No se pudo leer ${r.fallas.join(', ')} esta vez: pulsa "Volver a buscar" para intentarlo de nuevo.`
        : '';
      if (!r.archivos) this.setFix(p, 'buscar', { estado: 'listo', texto: 'No hay archivos analizados. Súbelos en la pestaña Archivos.' });
      else if (!n)
        this.setFix(p, 'buscar', {
          estado: 'listo',
          texto:
            `Revisé ${r.archivos} archivo(s) en ${this.donde(r.bloques)} y no encontré datos nuevos para esto` +
            (r.fallas.length ? '.' + fallas : ': tendrás que llenarlo tú.'),
        });
      else
        this.setFix(p, 'buscar', {
          estado: 'listo',
          texto:
            `Busqué en ${this.donde(r.bloques)}. Encontré ${r.datos ? `${r.datos} dato(s)` : ''}${r.datos && r.filas ? ' y ' : ''}${r.filas ? `${r.filas} fila(s) de tabla` : ''} en ${r.conDatos.join(', ')}.` +
            fallas,
          verLlenado: true,
        });
    } catch (e: any) {
      this.setFix(p, 'buscar', { estado: 'error', texto: e?.error?.error ?? 'No se pudo buscar en los archivos.' });
    }
  }

  /** "el numeral 15.2 y el anexo A2" */
  private donde(bloques: string[]) {
    const nombre = (b: string) => (/^A\d/.test(b) ? `el anexo ${b}` : `el numeral ${b}`);
    const xs = (bloques ?? []).map(nombre);
    return xs.length > 1 ? `${xs.slice(0, -1).join(', ')} y ${xs.at(-1)}` : (xs[0] ?? 'tus archivos');
  }

  /** Tipo 2: pide al servidor el ajuste que haría cuadrar este control del formato. */
  async proposeFix(o: Observacion) {
    this.setFix(o, 'ajustar', { estado: 'trabajando', texto: 'Calculando el ajuste…' });
    try {
      const a = await firstValueFrom(this.http.get<Ajuste>(this.url(`ajuste?hoja=${encodeURIComponent(o.hoja)}&celda=${encodeURIComponent(o.celda)}`)));
      if (a.tipo === 'ninguno') this.setFix(o, 'ajustar', { estado: 'listo', texto: a.motivo, diagnostico: a.diagnostico, pendientes: a.pendientes });
      else if (a.tipo === 'directo')
        this.setFix(o, 'ajustar', { estado: 'listo', texto: `${a.motivo} Propuesta: poner ${a.valor.toLocaleString('es-PE')} en ${a.celda}.`, ajuste: a });
      else
        this.setFix(o, 'ajustar', {
          estado: 'listo',
          texto: `${a.motivo} Puedo probar a mover un céntimo ${a.candidatos.map((c) => `${c.celda}${c.nombre ? ` (${c.nombre})` : ''}`).join(' o ')} hasta que cuadre.`,
          ajuste: a,
        });
    } catch (e: any) {
      this.setFix(o, 'ajustar', { estado: 'error', texto: e?.error?.error ?? 'No se pudo calcular el ajuste.' });
    }
  }

  /** Pide a la IA que explique el control y proponga cambios con su razón (no escribe nada). */
  async proposeWithAI(o: Observacion) {
    this.setFix(o, 'ia', { estado: 'trabajando', texto: 'La IA está revisando de qué depende este control…' });
    try {
      const r = await firstValueFrom(this.http.post<AjusteIA>(this.url('ajuste-ia'), { hoja: o.hoja, celda: o.celda, mensaje: o.mensaje }));
      this.setFix(o, 'ia', {
        estado: 'listo',
        texto: r.explicacion || 'La IA no dio una explicación.',
        ia: r,
        aplicadas: [],
      });
    } catch (e: any) {
      this.setFix(o, 'ia', { estado: 'error', texto: e?.error?.error ?? 'La IA no pudo proponer un ajuste.' });
    }
  }

  /** Escribe en la ficha abierta los cambios elegidos de la propuesta de la IA (Ctrl+Z los deshace). */
  async applyAI(o: Observacion, celdas?: string[]) {
    const f = this.fix(o, 'ia');
    if (!f?.ia || !this.bridge.ready()) return;
    const hechas = new Set(f.aplicadas ?? []);
    const items = f.ia.propuestas.filter((p) => !hechas.has(`${p.hoja}!${p.celda}`) && (!celdas || celdas.includes(`${p.hoja}!${p.celda}`)));
    if (!items.length) return;
    this.setFix(o, 'ia', { ...f, estado: 'trabajando' });
    await writeCells(
      this.bridge,
      items.map((p) => ({ hoja: p.hoja, celda: p.celda, valor: p.valor })),
    );
    this.setFix(o, 'ia', { ...f, estado: 'listo', aplicadas: [...hechas, ...items.map((p) => `${p.hoja}!${p.celda}`)] });
    await this.run();
  }

  /**
   * Escribe en la ficha abierta el texto que justifica un control que no puede cuadrar. Si el comentario ya
   * tiene texto, se agrega al final (Ctrl+Z lo deshace).
   */
  async applyJustification(o: Observacion) {
    const f = this.fix(o, 'ajustar');
    const j = f?.diagnostico?.justificacion;
    if (!f || !j || f.justificada || !this.bridge.ready()) return;
    const previo = String(j.actual ?? '').trim();
    if (previo.includes(j.texto)) {
      this.setFix(o, 'ajustar', { ...f, justificada: true });
      return;
    }
    this.setFix(o, 'ajustar', { ...f, estado: 'trabajando' });
    await writeCells(this.bridge, [{ hoja: j.hoja, celda: j.celda, valor: previo ? `${previo} ${j.texto}` : j.texto }]);
    this.setFix(o, 'ajustar', { ...f, estado: 'listo', justificada: true });
  }

  /** Aplica el ajuste propuesto en la ficha abierta (se escribe como si se tecleara: Ctrl+Z lo deshace). */
  async applyFix(o: Observacion) {
    const a = this.fix(o, 'ajustar')?.ajuste;
    if (!a || !this.bridge.ready()) return;
    if (a.tipo === 'directo') {
      this.setFix(o, 'ajustar', { estado: 'trabajando', texto: `Escribiendo ${a.valor.toLocaleString('es-PE')} en ${a.celda}…` });
      await writeCells(this.bridge, [{ hoja: a.hoja, celda: a.celda, valor: a.valor }]);
      this.setFix(o, 'ajustar', { estado: 'listo', texto: `Listo: ${a.celda} = ${a.valor.toLocaleString('es-PE')}. Puedes deshacerlo con Ctrl+Z.` });
      await this.run();
      return;
    }
    // probar: cada valor se escribe, se guarda y se mira si el control dejó de avisar.
    const leerControl = (desde: number) =>
      firstValueFrom(
        this.http.get<{ guardado: boolean; valor: string | number | null }>(
          this.url(`celda?hoja=${encodeURIComponent(a.control.hoja)}&celda=${encodeURIComponent(a.control.celda)}&desde=${desde}`),
        ),
      );
    const escribirYGuardar = async (hoja: string, celda: string, valor: number) => {
      await writeCells(this.bridge, [{ hoja, celda, valor }]);
      const desde = Date.now();
      await saveAndWait(this.bridge, 20_000);
      return leerControl(desde);
    };
    for (const c of a.candidatos) {
      for (const v of c.pruebas) {
        this.setFix(o, 'ajustar', { estado: 'trabajando', texto: `Probando ${c.celda} = ${v.toLocaleString('es-PE')}…` });
        const r = await escribirYGuardar(c.hoja, c.celda, v);
        if (r.guardado && String(r.valor ?? '').trim() !== String(a.control.alerta ?? '').trim()) {
          this.setFix(o, 'ajustar', {
            estado: 'listo',
            texto: `Cuadró: ${c.celda} pasó de ${c.actual.toLocaleString('es-PE')} a ${v.toLocaleString('es-PE')} y el control ahora dice «${r.valor ?? 'OK'}». Puedes deshacerlo con Ctrl+Z.`,
          });
          await this.run();
          return;
        }
      }
      // Ese candidato no sirvió: vuelve a su valor original antes de probar el siguiente.
      await escribirYGuardar(c.hoja, c.celda, c.actual);
    }
    this.setFix(o, 'ajustar', {
      estado: 'listo',
      texto: 'Ningún ajuste de céntimos hizo cuadrar el control; dejé los valores como estaban. Revisa los montos de los que depende.',
    });
  }

  async run() {
    const id = this.attachments.excelId;
    if (!id || this.running()) return;
    this.running.set(true);
    this.error.set(null);
    try {
      // Lo que se acaba de teclear todavía no está en el archivo: primero se guarda.
      if (this.bridge.ready()) await saveAndWait(this.bridge, 15_000);
      // La revisión es de todo: la ficha (reglas, fórmulas y controles del formato) y los archivos (cómo
      // quedó su análisis y qué datos traen que la ficha todavía no tiene o tiene distinto).
      const [r] = await Promise.all([
        firstValueFrom(this.http.get<Revision>(`/api/files/${encodeURIComponent(id)}/llenado/revision`)),
        this.attachments.refresh(),
        this.fill.load(),
      ]);
      if (this.attachments.excelId !== id) return; // se cambió de Excel mientras se revisaba
      this.result.set(r);
    } catch (e: any) {
      this.error.set(e?.error?.error ?? 'No se pudo revisar la ficha. Intenta de nuevo.');
    } finally {
      this.running.set(false);
    }
  }
}
