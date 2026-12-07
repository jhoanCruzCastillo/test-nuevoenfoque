import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Icon } from '../../../shared/icon/icon';
import { AssistantStore } from '../assistant.store';
import { ChatSession } from '../chat/chat-session';
import { ChatTab } from '../chat/chat-tab';
import { FillReview } from '../fill/fill-review';
import { FillService } from '../fill/fill.service';
import { AttachmentsService } from '../files/attachments.service';
import { FilePreview } from '../files/file-preview';
import { FilesTab } from '../files/files-tab';
import { ReviewTab } from '../review/review-tab';
import { ReviewService } from '../review/review.service';
import { SourceViewer } from '../files/source-viewer';
import { GuideTab } from '../guide/guide-tab';
import { FieldCard } from './field-card';

/** Panel lateral del asistente: encabezado, pestañas, campo elegido y contenido de la pestaña. */
@Component({
  selector: 'app-ai-panel',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, FieldCard, GuideTab, ChatTab, FilesTab, ReviewTab, FillReview, FilePreview, SourceViewer],
  templateUrl: './ai-panel.html',
  styleUrl: './ai-panel.css',
  host: { role: 'complementary', 'aria-label': 'Asistente con IA' },
})
export class AiPanel {
  protected readonly store = inject(AssistantStore);
  protected readonly chat = inject(ChatSession);
  protected readonly files = inject(AttachmentsService);
  protected readonly fill = inject(FillService);
  protected readonly review = inject(ReviewService);
}
