import { HttpClient, HttpEvent } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

// URLs SIEMPRE relativas: el mismo build sirve en local, Railway y Rise.
export interface FileItem {
  id: string;
  name: string;
  size: number;
  created: string;
  modified: string;
  /** Tipo de ficha reconocido por el servidor (id de plantilla), o null si no es una ficha conocida. */
  plantilla: string | null;
}

/** Tipo de ficha (plantilla) disponible en el servidor. */
export interface PlantillaInfo {
  id: string;
  nombre: string;
  nombreCorto: string;
  sector?: string;
  emisor?: string;
  descripcion?: string;
  /** Tiene formato base en blanco: se pueden crear proyectos nuevos con ella. */
  tieneBase: boolean;
}

export interface EditSession {
  actionUrl: string;
  accessToken: string;
  accessTokenTtl: number;
  userId: string;
  userName: string;
}

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  health() {
    return this.http.get<{ ok: boolean; collabora: boolean; discoLleno?: boolean; mensaje?: string }>('/api/health');
  }

  /** ¿Pide código el servidor, y este navegador ya lo dio? */
  access() {
    return this.http.get<{ requerido: boolean; ok: boolean }>('/api/acceso');
  }

  enter(codigo: string) {
    return this.http.post<{ ok: true }>('/api/acceso', { codigo });
  }

  leave() {
    return this.http.delete<{ ok: true }>('/api/acceso');
  }

  list() {
    return this.http.get<{ files: FileItem[]; maxMb: number }>('/api/files');
  }

  get(id: string) {
    return this.http.get<FileItem>(`/api/files/${encodeURIComponent(id)}`);
  }

  upload(file: File): Observable<HttpEvent<FileItem>> {
    const fd = new FormData();
    fd.append('file', file, file.name);
    return this.http.post<FileItem>('/api/files', fd, { reportProgress: true, observe: 'events' });
  }

  plantillas() {
    return this.http.get<{ plantillas: PlantillaInfo[] }>('/api/plantillas');
  }

  /** Proyecto nuevo: copia en blanco del formato de la plantilla (el conocimiento se reutiliza, no se copia). */
  nuevoProyecto(plantilla: string, nombre: string) {
    return this.http.post<FileItem>('/api/files', { plantilla, nombre });
  }

  remove(id: string) {
    return this.http.delete<{ ok: boolean }>(`/api/files/${encodeURIComponent(id)}`);
  }

  downloadUrl(id: string) {
    return `/api/files/${encodeURIComponent(id)}/download`;
  }

  session(id: string, userName: string, userId: string | null) {
    return this.http.post<EditSession>(`/api/files/${encodeURIComponent(id)}/session`, {
      userName,
      userId,
      origin: window.location.origin,
    });
  }
}
