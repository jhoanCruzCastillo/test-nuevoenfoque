import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { avisarPf, embebido } from '../../../core/embed';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { Adjunto, FichaOrigen } from '../models';
import { AttachmentsService, analysisProblem } from './attachments.service';
import { FilePreviewService } from './file-preview.service';

const COMO: Record<FichaOrigen['como'], { texto: string; ayuda: string }> = {
  plataforma: { texto: 'De tu proyecto', ayuda: 'Es la ficha del proyecto que elegiste al crear el formato' },
  formato: { texto: 'Identificada', ayuda: 'Se reconoció por su formato oficial' },
  ia: { texto: 'Identificada por la IA', ayuda: 'La IA la reconoció al leer tus archivos. Si no es esta, cámbiala.' },
  persona: { texto: 'Elegida por ti', ayuda: 'Indicaste que el formato sale de este archivo' },
};

/** Ficha técnica o perfil del que sale un Formato 7A: va arriba de los demás archivos, porque de ella salen sus datos. */
@Component({
  selector: 'app-origin-card',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere],
  templateUrl: './origin-card.html',
  styleUrl: './origin-card.css',
})
export class OriginCard {
  protected readonly files = inject(AttachmentsService);
  private readonly preview = inject(FilePreviewService);
  /** Eligiendo otro archivo como ficha de origen. */
  protected readonly choosing = signal(false);
  protected readonly error = signal('');
  protected readonly how = computed(() => {
    const o = this.files.origin();
    const c = COMO[o?.como ?? 'persona'];
    // «Perfil» es masculino.
    return o?.tipo === 'perfil' ? { texto: c.texto.replace('Identificada', 'Identificado').replace('Elegida', 'Elegido'), ayuda: c.ayuda.replace('la reconoció', 'lo reconoció').replace('no es esta, cámbiala', 'no es este, cámbialo') } : c;
  });
  protected readonly linked = computed(() => this.files.origin()?.como === 'plataforma');
  protected readonly canUpdate = computed(() => embebido && !!this.files.origin()?.cambio);

  protected busy(a: Adjunto) {
    return a.estado === 'procesando' || a.analisis?.estado === 'en-cola' || a.analisis?.estado === 'analizando';
  }

  protected status(a: Adjunto) {
    if (this.busy(a)) return 'Leyendo la ficha…';
    if (a.estado === 'error') return a.error ?? 'No se pudo leer';
    const p = analysisProblem(a);
    if (p === 'incompleto') return `${a.analisis?.campos ?? 0} datos · lectura incompleta`;
    if (p) return 'No se pudo leer: vuelve a intentarlo';
    const n = a.analisis?.campos ?? 0;
    if (!n) return 'Sin datos para el formato';
    return `${n} dato${n === 1 ? '' : 's'} para el formato${a.analisis?.exacto ? ' · leída celda por celda' : ''}`;
  }

  protected readonly problem = analysisProblem;

  protected open(e: MouseEvent, a: Adjunto) {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
    if (this.preview.open(a.id)) e.preventDefault();
  }

  protected async choose(a: Adjunto) {
    this.error.set(await this.files.setOrigin(a));
    if (!this.error()) this.choosing.set(false);
  }

  /** Lo pasa ProyectaFácil: guarda lo escrito, vuelve a llenar y recarga el formato. */
  protected update() {
    avisarPf({ tipo: 'actualizar-ficha' });
  }
}
