import { readStorage, writeStorage } from './storage';

// Preferencias por navegador (nombre visible e id de usuario devuelto por el backend).
export const prefs = {
  get userName() {
    return readStorage('ne.userName') ?? '';
  },
  set userName(v: string) {
    writeStorage('ne.userName', v);
  },
  get userId() {
    return readStorage('ne.userId');
  },
  set userId(v: string | null) {
    if (v) writeStorage('ne.userId', v);
  },
};
