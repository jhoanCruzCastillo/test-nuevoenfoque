import { Injectable, computed, inject, signal } from '@angular/core';
import { Adjunto } from '../models';
import { AttachmentsService } from './attachments.service';
import { vistaDe } from './source-viewer';

/** Archivos que se ven dentro de la app: PDF, imágenes, .txt y .md (el resto se abre en otra pestaña). */
export function canPreview(a: Pick<Adjunto, 'clase' | 'nombre'> | null | undefined) {
  return !!vistaDe(a);
}

/** Visor modal de imágenes, PDF y textos (.txt, .md) de los archivos del Excel abierto. Uno por editor. */
@Injectable()
export class FilePreviewService {
  private readonly files = inject(AttachmentsService);
  private readonly currentId = signal<string | null>(null);

  /** Archivos que se pueden recorrer con las flechas. */
  readonly visibles = computed(() =>
    this.files.items().filter((a) => a.estado !== 'error' && canPreview(a)),
  );
  /** Archivo abierto; si lo borran mientras se ve, el visor se cierra solo. */
  readonly current = computed(() => this.files.find(this.currentId()));
  readonly vista = computed(() => vistaDe(this.current()));
  readonly position = computed(() => {
    const id = this.currentId();
    return this.visibles().findIndex((a) => a.id === id);
  });

  /** Abre el visor; devuelve false si el archivo no se puede ver aquí. */
  open(id: string | null): boolean {
    const a = this.files.find(id);
    if (!a || !canPreview(a)) return false;
    this.currentId.set(a.id);
    return true;
  }

  close() {
    this.currentId.set(null);
  }

  step(delta: number) {
    const l = this.visibles();
    if (l.length < 2) return;
    const i = (this.position() + delta + l.length) % l.length;
    this.currentId.set(l[i]!.id);
  }

  url(a: Adjunto) {
    return this.files.url(a);
  }
}
