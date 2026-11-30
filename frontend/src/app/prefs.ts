// Preferencias por navegador (nombre visible e id de usuario devuelto por el backend).
// localStorage puede fallar (modo privado, almacenamiento bloqueado): siempre con try/catch.
function read(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function write(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* sin almacenamiento: se usa solo en memoria */
  }
}

export const prefs = {
  get userName() {
    return read('ne.userName') ?? '';
  },
  set userName(v: string) {
    write('ne.userName', v);
  },
  get userId() {
    return read('ne.userId');
  },
  set userId(v: string | null) {
    if (v) write('ne.userId', v);
  },
};
