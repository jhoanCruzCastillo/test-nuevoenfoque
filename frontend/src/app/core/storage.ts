// localStorage puede fallar (modo privado, almacenamiento bloqueado): siempre con try/catch.

export function readStorage(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

export function writeStorage(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* sin almacenamiento: el valor vive solo en memoria */
  }
}
