import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { signal } from '@angular/core';
import { catchError, throwError } from 'rxjs';

/**
 * Código de acceso de la app. El servidor responde 401 con `acceso: true` cuando falta (o se cambió) el
 * código; entonces la app muestra la pantalla para escribirlo.
 * null = comprobando · true = puede entrar · false = falta el código.
 */
export const accessGranted = signal<boolean | null>(null);
/** El servidor pide código (para mostrar "Salir"). */
export const accessRequired = signal(false);

export function accessLost() {
  accessGranted.set(false);
}

/** Peticiones con HttpClient. */
export const accessInterceptor: HttpInterceptorFn = (req, next) =>
  next(req).pipe(
    catchError((e) => {
      if (e instanceof HttpErrorResponse && e.status === 401 && e.error?.acceso) accessLost();
      return throwError(() => e);
    }),
  );

/** Peticiones con fetch (chat, guía): si el servidor pide el código, se vuelve a la pantalla de acceso. */
export function checkAccess(r: Response) {
  if (r.status === 401) accessLost();
  return r;
}
