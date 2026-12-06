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
    return this.http.get<{ ok: boolean; collabora: boolean }>('/api/health');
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
