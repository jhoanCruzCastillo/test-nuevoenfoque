import { Injectable, computed, inject, signal } from '@angular/core';
import { ChatSession } from './chat/chat-session';
import { EditorBridge } from './collabora/editor-bridge';
import { FillService } from './fill/fill.service';
import { FilePreviewService } from './files/file-preview.service';
import { SourceViewerService } from './files/source-viewer';
import { AttachmentsService } from './files/attachments.service';
import { GuideService } from './guide.service';
import { AnalysisService } from './analysis/analysis.service';
import { ReviewService } from './review/review.service';
import { Campo, Pestana } from './models';

/**
 * Estado del asistente de un editor abierto: campo elegido en la hoja y pestaña visible.
 * Lo comparten el panel lateral y las marcas dentro de Collabora.
 */
@Injectable()
export class AssistantStore {
  private readonly guide = inject(GuideService);
  private readonly chat = inject(ChatSession);
  private readonly attachments = inject(AttachmentsService);
  private readonly review = inject(ReviewService);
  private readonly analysis = inject(AnalysisService);

  readonly selectedId = signal<string | null>(null);
  readonly tab = signal<Pestana>('guia');

  /** Tipo de ficha abierto (null si el archivo no es una ficha conocida o aún carga). */
  readonly template = this.guide.guide;
  readonly field = computed(() => this.guide.field(this.selectedId()));
  readonly section = computed(() => {
    const f = this.field();
    return f ? this.guide.section(f.seccion) : null;
  });

  /**
   * Excel abierto: carga la guía de su tipo de ficha y sus archivos adjuntos. Al cambiar de Excel o
   * de tipo se pierden la selección y la conversación anteriores.
   */
  useDocument(doc: { id: string; plantilla: string | null }) {
    if (doc.id === this.attachments.excelId && doc.plantilla === this.guide.templateId) return;
    this.selectedId.set(null);
    this.chat.reset(true);
    this.review.reset();
    this.analysis.reset();
    this.guide.use(doc.plantilla);
    this.attachments.use(doc.id);
  }

  select(c: Campo) {
    this.selectedId.set(c.id);
  }

  clear() {
    this.selectedId.set(null);
  }

  /** Pregunta a la IA sobre el campo elegido y muestra el chat. */
  ask(texto: string) {
    this.tab.set('chat');
    this.chat.ask(texto, this.field());
  }
}

/** Proveedores del asistente, uno por editor abierto. */
export const ASSISTANT_PROVIDERS = [
  EditorBridge,
  GuideService,
  AttachmentsService,
  FilePreviewService,
  SourceViewerService,
  FillService,
  ReviewService,
  AnalysisService,
  ChatSession,
  AssistantStore,
];
