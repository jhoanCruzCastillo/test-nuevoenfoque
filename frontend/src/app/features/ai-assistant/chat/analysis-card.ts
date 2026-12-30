import { ChangeDetectionStrategy, Component, computed, inject, input } from '@angular/core';
import { DotSphere } from '../../../shared/dot-sphere/dot-sphere';
import { Icon } from '../../../shared/icon/icon';
import { FillService } from '../fill/fill.service';
import { AttachmentsService } from '../files/attachments.service';
import { Adjunto, AdjuntoRef } from '../models';

type Paso = 'leyendo' | 'analizando' | 'listo' | 'error' | 'sin-plantilla' | 'borrado';

/**
 * Respuesta del asistente a archivos enviados por el chat: cómo va la lectura de cada uno y, al
 * terminar, cuántos datos encontró para la ficha con el botón para revisarlos y llenarla.
 * No la escribe la IA: se arma con el estado de los adjuntos (sin gastar tokens).
 */
@Component({
  selector: 'app-analysis-card',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [Icon, DotSphere],
  template: `
    <p class="lead">
      @if (enCurso()) {
        <app-dot-sphere class="ia" [size]="22" [count]="110" label="La IA está leyendo tus archivos" /> Estoy leyendo
        {{ refs().length === 1 ? 'tu archivo' : 'tus ' + refs().length + ' archivos' }}
        para buscar datos {{ files.w().de }}…
      } @else if (datos()) {
        Encontré <b>{{ datos() }} dato{{ datos() === 1 ? '' : 's' }}</b> para {{ files.w().la }}
        {{ refs().length === 1 ? 'en tu archivo' : 'en tus ' + refs().length + ' archivos' }}.
      } @else {
        No encontré datos para {{ files.w().la }} en
        {{ refs().length === 1 ? 'este archivo' : 'estos archivos' }}, pero puedes preguntarme sobre
        {{ refs().length === 1 ? 'él' : 'ellos' }}.
      }
    </p>
    <ul>
      @for (f of filas(); track f.ref.nombre) {
        <li [attr.data-paso]="f.paso">
          <span class="st">
            @switch (f.paso) {
              @case ('listo') {
                <app-icon name="check" />
              }
              @case ('error') {
                <app-icon name="close" />
              }
              @default {
                <app-dot-sphere class="ia" [size]="16" [count]="60" label="Leyendo" />
              }
            }
          </span>
          <div>
            <span class="fname">{{ f.ref.nombre }}</span>
            <span class="fmeta">{{ f.texto }}</span>
          </div>
        </li>
      }
    </ul>
    @if (!enCurso() && fill.pending().length) {
      <div class="actions">
        <button class="primary" (click)="fill.openReview()">
          <app-icon name="sparkle" [filled]="true" /> Revisar y llenar {{ files.w().la }}
        </button>
        @if (fill.conflicts()) {
          <span class="warn"
            >{{ fill.conflicts() }} dato{{ fill.conflicts() === 1 ? '' : 's' }} no coinciden entre
            archivos</span
          >
        }
      </div>
    } @else if (!enCurso() && !fill.loading() && fill.proposal()?.resumen?.yaIguales) {
      <p class="done">
        <app-icon name="check" /> Esos datos ya están en {{ files.w().la }}; no hay nada nuevo que llenar.
      </p>
    }
  `,
  styleUrl: './analysis-card.css',
})
export class AnalysisCard {
  readonly refs = input.required<AdjuntoRef[]>();
  protected readonly files = inject(AttachmentsService);
  protected readonly fill = inject(FillService);

  protected readonly filas = computed(() =>
    this.refs().map((ref) => {
      const a = this.files.find(ref.id);
      const paso = pasoDe(ref, a);
      return { ref, paso, texto: textoDe(paso, a, ref, this.files.w().la) };
    }),
  );
  protected readonly enCurso = computed(() =>
    this.filas().some((f) => f.paso === 'leyendo' || f.paso === 'analizando'),
  );
  protected readonly datos = computed(() =>
    this.filas().reduce((n, f) => n + (this.files.find(f.ref.id)?.analisis?.campos ?? 0), 0),
  );
}

function pasoDe(ref: AdjuntoRef, a: Adjunto | null): Paso {
  if (ref.error) return 'error';
  if (!ref.id) return 'leyendo';
  if (!a) return 'borrado';
  if (a.estado === 'procesando') return 'leyendo';
  if (a.estado === 'error') return 'error';
  const e = a.analisis?.estado;
  if (e === 'listo') return 'listo';
  if (e === 'error') return 'error';
  if (e === 'sin-plantilla') return 'sin-plantilla';
  return 'analizando';
}

function textoDe(paso: Paso, a: Adjunto | null, ref: AdjuntoRef, la: string): string {
  switch (paso) {
    case 'leyendo':
      return ref.id ? 'Leyendo el contenido…' : 'Subiendo…';
    case 'analizando':
      return a?.analisis?.estado === 'en-cola' ? 'En espera…' : `Buscando datos para ${la}…`;
    case 'listo': {
      const n = a?.analisis?.campos ?? 0;
      const nums = a?.analisis?.numerales?.length
        ? ` · numerales ${a.analisis.numerales.join(', ')}`
        : '';
      return n ? `${n} dato${n === 1 ? '' : 's'}${nums}` : `Sin datos para ${la}`;
    }
    case 'error':
      return ref.error ?? a?.analisis?.error ?? a?.error ?? 'No se pudo leer';
    case 'sin-plantilla':
      return 'Guardado (el Excel no es una ficha conocida)';
    case 'borrado':
      return 'Quitado de Archivos';
  }
}
