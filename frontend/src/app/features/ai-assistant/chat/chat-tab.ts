import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  effect,
  inject,
  signal,
  viewChild,
} from '@angular/core';
import { markdown } from '../../../core/markdown';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon, IconName } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { FillService } from '../fill/fill.service';
import { AttachmentsService } from '../files/attachments.service';
import { FilePreviewService, canPreview } from '../files/file-preview.service';
import { GuideService } from '../guide.service';
import { SourceViewerService } from '../files/source-viewer';
import { SourceLink } from '../fill/source-link';
import { AdjuntoRef, Fuente, FuenteDato } from '../models';
import { AnalysisCard } from './analysis-card';
import { ChatSession } from './chat-session';

const SUGGESTIONS = [
  '¿Qué debo poner en este campo?',
  '¿De dónde saco este dato?',
  'Dame un ejemplo de cómo llenarlo',
];

const ICONS: Record<AdjuntoRef['clase'], IconName> = {
  pdf: 'file-text',
  imagen: 'image',
  hoja: 'sheet',
  documento: 'file-text',
  texto: 'file',
};

/**
 * Pestaña "Chat", estilo mensajería: preguntas a la IA con el contexto del campo elegido (respuesta en
 * streaming) y archivos adjuntos (clip, arrastrar o pegar) que la IA analiza para llenar la ficha.
 */
@Component({
  selector: 'app-chat-tab',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, AnalysisCard, DotSphere, SourceLink],
  templateUrl: './chat-tab.html',
  styleUrl: './chat-tab.css',
})
export class ChatTab {
  protected readonly store = inject(AssistantStore);
  protected readonly chat = inject(ChatSession);
  protected readonly guide = inject(GuideService);
  protected readonly files = inject(AttachmentsService);
  protected readonly fill = inject(FillService);
  protected readonly preview = inject(FilePreviewService);
  private readonly viewer = inject(SourceViewerService);
  protected readonly suggestions = SUGGESTIONS;
  protected readonly over = signal(false);

  private readonly list = viewChild<ElementRef<HTMLElement>>('msgs');

  constructor() {
    // Bajar al último mensaje mientras llega la respuesta o cambia el avance de los archivos.
    effect(() => {
      this.chat.messages();
      this.files.items();
      const el = this.list()?.nativeElement;
      if (el) queueMicrotask(() => (el.scrollTop = el.scrollHeight));
    });
  }

  /** Fuente que es un archivo del usuario: se abre (o se descarga) como cualquier otro dato de sus archivos. */
  protected own(x: Fuente): FuenteDato {
    return { adjunto: x.adjunto ?? '', nombre: x.titulo, pagina: x.pagina ?? null, cita: x.cita ?? '', nota: null };
  }

  /** Abre el documento consultado en la ventanita, en su página y con la frase resaltada. */
  protected openSource(x: Fuente) {
    if (!x.url || !x.vista) return;
    this.viewer.open({
      adjunto: '',
      nombre: x.detalle ? `${x.titulo} · ${x.detalle}` : x.titulo,
      pagina: x.pagina ?? null,
      cita: x.cita ?? '',
      nota: x.norma || null,
      url: x.url,
      vista: x.vista,
    });
  }

  protected md(t: string) {
    return markdown(t);
  }

  /** Ya subido, sigue en Archivos y es imagen o PDF. */
  protected viewable(a: AdjuntoRef) {
    return !!a.id && !a.error && canPreview(a) && !!this.files.find(a.id);
  }

  protected iconOf(a: AdjuntoRef): IconName {
    return ICONS[a.clase] ?? 'file';
  }

  protected onEnter(e: Event, box: HTMLTextAreaElement) {
    if ((e as KeyboardEvent).shiftKey) return;
    e.preventDefault();
    this.send(box);
  }

  protected send(box: HTMLTextAreaElement) {
    const t = box.value.trim();
    if (!t || this.chat.thinking()) return;
    box.value = '';
    this.store.ask(t);
  }

  protected onPick(input: HTMLInputElement) {
    if (input.files?.length) void this.chat.sendFiles([...input.files]);
    input.value = '';
  }

  protected onDragOver(e: DragEvent) {
    if (!this.store.template() || !e.dataTransfer?.types.includes('Files')) return;
    e.preventDefault();
    this.over.set(true);
  }

  protected onDrop(e: DragEvent) {
    this.over.set(false);
    if (!this.store.template() || !e.dataTransfer?.files.length) return;
    e.preventDefault();
    void this.chat.sendFiles([...e.dataTransfer.files]);
  }

  /** Pegar una captura o un archivo en el cuadro de texto lo envía como adjunto. */
  protected onPaste(e: ClipboardEvent) {
    const archivos = [...(e.clipboardData?.files ?? [])];
    if (!archivos.length) return;
    e.preventDefault();
    void this.chat.sendFiles(archivos);
  }
}
