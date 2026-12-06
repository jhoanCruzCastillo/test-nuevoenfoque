import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  computed,
  afterRenderEffect,
  inject,
  viewChild,
} from '@angular/core';
import { DomSanitizer } from '@angular/platform-browser';
import { Icon } from '../../../shared/icon/icon';
import { FilePreviewService } from './file-preview.service';
import { TextView } from './text-view';

/**
 * Modal que muestra una imagen, un PDF o un texto (.txt, .md) de los archivos del Excel. Se cierra con Esc, con la X o
 * haciendo clic fuera; las flechas pasan al archivo anterior o siguiente.
 */
@Component({
  selector: 'app-file-preview',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, TextView],
  host: { '(document:keydown)': 'onKey($event)' },
  templateUrl: './file-preview.html',
  styleUrl: './file-preview.css',
})
export class FilePreview {
  protected readonly preview = inject(FilePreviewService);
  private readonly sanitizer = inject(DomSanitizer);
  private readonly dialog = viewChild<ElementRef<HTMLElement>>('dialog');

  /** El visor de PDF del navegador necesita una URL de recurso confiable (es nuestro servidor). */
  protected readonly pdfUrl = computed(() => {
    const a = this.preview.current();
    return a?.clase === 'pdf'
      ? this.sanitizer.bypassSecurityTrustResourceUrl(this.preview.url(a) + '#view=FitH')
      : null;
  });

  /** Dónde estaba el foco antes de abrir, para devolverlo al cerrar. */
  private previous: HTMLElement | null = null;

  constructor() {
    // Llevar el foco al modal (ya pintado) para que Esc y las flechas no se vayan a la hoja de
    // Collabora: las teclas dentro de su iframe no llegan a este documento.
    afterRenderEffect(() => {
      const el = this.dialog()?.nativeElement;
      if (el) {
        if (!el.contains(document.activeElement)) {
          if (!this.previous) this.previous = document.activeElement as HTMLElement | null;
          el.focus();
        }
      } else if (this.previous) {
        this.previous.focus?.();
        this.previous = null;
      }
    });
  }

  protected onKey(e: KeyboardEvent) {
    if (!this.preview.current()) return;
    if (e.key === 'Escape') this.preview.close();
    else if (e.key === 'ArrowLeft') this.preview.step(-1);
    else if (e.key === 'ArrowRight') this.preview.step(1);
    else return;
    e.preventDefault();
  }
}
