import { ChangeDetectionStrategy, Component, HostListener, computed, inject, signal } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon, IconName } from '../../../shared/icon/icon';
import { Adjunto } from '../models';
import { FillService } from '../fill/fill.service';
import { AttachmentsService, analysisProblem } from './attachments.service';
import { OriginCard } from './origin-card';
import { FilePreviewService } from './file-preview.service';

const ICONS: Record<Adjunto['clase'], IconName> = {
  pdf: 'file-text',
  imagen: 'image',
  hoja: 'sheet',
  documento: 'file-text',
  texto: 'file',
};

/** Pestaña "Archivos": lo que se le pasa a la IA (PDF, imágenes, Excel, Word, texto…) para este Excel. */
@Component({
  selector: 'app-files-tab',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere, OriginCard],
  templateUrl: './files-tab.html',
  host: { '[class.con-origen]': 'files.origin() !== undefined' },
  styleUrl: './files-tab.css',
})
export class FilesTab {
  protected readonly files = inject(AttachmentsService);
  protected readonly fill = inject(FillService);
  private readonly preview = inject(FilePreviewService);
  protected readonly over = signal(false);
  /** Archivos que no se pudieron leer (al volver a analizarlos se leen primero). */
  protected readonly unread = computed(() => this.files.reanalyzable().filter((a) => a.estado === 'error').length);
  /** Ventana de confirmación de «Volver a analizar todos». */
  protected readonly askAll = signal(false);

  protected confirmAll() {
    this.askAll.set(false);
    this.files.reanalyzeAll();
  }

  @HostListener('document:keydown.escape')
  protected cancelAll() {
    this.askAll.set(false);
  }

  protected icon(a: Adjunto): IconName {
    return ICONS[a.clase] ?? 'file';
  }

  protected money(n: number) {
    return n.toLocaleString('es-PE', { maximumFractionDigits: 2 });
  }

  protected size(bytes: number) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  }

  protected readonly problem = analysisProblem;

  protected status(a: Adjunto) {
    if (a.estado === 'procesando') return 'Leyendo contenido…';
    if (a.estado === 'error') return a.error ?? 'No se pudo leer';
    if (analysisProblem(a) === 'sin-analizar') return 'No se analizó: vuelve a analizarlo';
    if (analysisProblem(a) === 'incompleto') {
      const n = a.analisis!.campos ?? 0;
      const b = a.analisis!.incompletos!;
      return `${n} dato${n === 1 ? '' : 's'} · incompleto: faltó leer ${b.length === 1 ? 'el numeral' : 'los numerales'} ${b.join(', ')}`;
    }
    switch (a.analisis?.estado) {
      case 'en-cola':
        return 'En espera para buscar datos…';
      case 'analizando':
        return `Buscando datos para ${this.files.target()}…`;
      case 'listo': {
        const n = a.analisis.campos ?? 0;
        return `${n ? `${n} dato${n === 1 ? '' : 's'}` : 'Sin datos'} para ${this.files.target()}`;
      }
      case 'error':
        return 'No se pudo analizar: vuelve a intentarlo';
    }
    return a.lectura === 'texto' ? 'La IA lee su texto' : 'La IA lo lee completo';
  }

  /** Imágenes, PDF, .txt y .md se ven en el visor; lo demás (o Ctrl+clic) se abre en otra pestaña. */
  protected open(e: MouseEvent, a: Adjunto) {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
    if (this.preview.open(a.id)) e.preventDefault();
  }

  protected busy(a: Adjunto) {
    return (
      a.estado === 'procesando' ||
      a.analisis?.estado === 'en-cola' ||
      a.analisis?.estado === 'analizando'
    );
  }

  protected onDrop(e: DragEvent) {
    e.preventDefault();
    this.over.set(false);
    if (e.dataTransfer?.files.length) this.files.upload(e.dataTransfer.files);
  }

  protected onDragOver(e: DragEvent) {
    e.preventDefault();
    this.over.set(true);
  }

  /** Dentro de ProyectaFácil, el clic abre su ventana (computadora o «Documentos de trabajo»), no el selector. */
  protected onDropClick(e: Event) {
    if (!this.files.hasPfPicker()) return;
    e.preventDefault();
    this.files.openPfPicker();
  }

  protected onPick(input: HTMLInputElement) {
    if (input.files?.length) this.files.upload(input.files);
    input.value = '';
  }
}
