// Código de acceso compartido (prueba cerrada): sin él no se ve ni se cambia nada por la API.
//
// - ACCESS_CODE vacío = sin código (uso local): todo queda abierto como antes.
// - Al escribir el código bien, el navegador recibe una cookie firmada (HttpOnly) que dura ACCESS_DIAS días
//   y se renueva sola con el uso. Cambiar el código cierra todas las sesiones (la firma lo incluye).
// - Contra intentos a ciegas: tras MAX_FALLOS errores desde una misma dirección en VENTANA_MS, esa dirección
//   espera hasta que pase la ventana; cada error además tarda un poco en responder (lo hace la ruta).
// - WOPI (Collabora llama con su propio token por archivo, que solo se obtiene por la API) y los archivos de
//   la página no lo piden: la página sin la API no muestra nada.
import crypto from 'node:crypto';

const COOKIE = 'ne_acceso';
export const MAX_FALLOS = 8;
const VENTANA_MS = 15 * 60_000;

const sha = (s) => crypto.createHash('sha256').update(s).digest();
function iguales(a, b) {
  const x = Buffer.from(a);
  const y = Buffer.from(b);
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

function leerCookie(req, nombre) {
  for (const p of String(req.headers.cookie ?? '').split(';')) {
    const i = p.indexOf('=');
    if (i > 0 && p.slice(0, i).trim() === nombre) return p.slice(i + 1).trim();
  }
  return null;
}

/**
 * Dirección del cliente para contar los intentos. Detrás de un proxy (Railway, Rise) es la última de
 * X-Forwarded-For: la que agregó el proxy y el cliente no puede falsear.
 */
function direccion(req) {
  const xff = String(req.headers['x-forwarded-for'] ?? '')
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);
  return xff.at(-1) || req.socket?.remoteAddress || '?';
}

export function crearAcceso({ codigo, secreto, dias = 30 }) {
  const clave = String(codigo ?? '').trim();
  const duracion = Math.max(1, dias) * 86_400_000;
  /** dirección -> { n, desde } */
  const fallos = new Map();

  const firma = (exp) => crypto.createHmac('sha256', secreto).update(`acceso:${exp}:${clave}`).digest('base64url');

  /** Vencimiento de la cookie válida del pedido, o null. */
  function vigente(req) {
    const v = leerCookie(req, COOKIE);
    if (!v) return null;
    const [exp, mac] = v.split('.');
    const n = Number(exp);
    if (!Number.isFinite(n) || n < Date.now() || !mac) return null;
    return iguales(mac, firma(exp)) ? n : null;
  }

  function emitir(req, res) {
    const exp = Date.now() + duracion;
    const seguro = !!req.socket?.encrypted || /^https/i.test(String(req.headers['x-forwarded-proto'] ?? ''));
    res.setHeader(
      'Set-Cookie',
      `${COOKIE}=${exp}.${firma(String(exp))}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${Math.floor(duracion / 1000)}${seguro ? '; Secure' : ''}`,
    );
  }

  function limpiar(ahora) {
    if (fallos.size < 500) return;
    for (const [k, f] of fallos) if (ahora - f.desde > VENTANA_MS) fallos.delete(k);
  }

  return {
    requerido: !!clave,

    /** ¿Puede usar la API? Si la cookie pasó la mitad de su vida, se renueva. */
    permite(req, res) {
      if (!clave) return true;
      const exp = vigente(req);
      if (!exp) return false;
      if (exp - Date.now() < duracion / 2) emitir(req, res);
      return true;
    },

    estado(req) {
      return { requerido: !!clave, ok: !clave || !!vigente(req) };
    },

    /** Comprueba el código escrito. Devuelve { status, body } para la respuesta. */
    entrar(req, res, intento) {
      if (!clave) return { status: 200, body: { ok: true } };
      const ip = direccion(req);
      const ahora = Date.now();
      let f = fallos.get(ip);
      if (f && ahora - f.desde > VENTANA_MS) {
        fallos.delete(ip);
        f = undefined;
      }
      if (f && f.n >= MAX_FALLOS) {
        const min = Math.max(1, Math.ceil((f.desde + VENTANA_MS - ahora) / 60_000));
        return { status: 429, body: { error: `Demasiados intentos. Vuelve a probar en ${min} min.` } };
      }
      const dado = String(intento ?? '').trim();
      // Se comparan los resúmenes (mismo largo) para no revelar nada del código por el tiempo de respuesta.
      if (dado && iguales(sha(dado), sha(clave))) {
        fallos.delete(ip);
        emitir(req, res);
        return { status: 200, body: { ok: true } };
      }
      const n = (f?.n ?? 0) + 1;
      fallos.set(ip, { n, desde: f?.desde ?? ahora });
      limpiar(ahora);
      return { status: 401, body: { error: 'El código no es correcto.', quedan: Math.max(0, MAX_FALLOS - n) } };
    },

    salir(res) {
      res.setHeader('Set-Cookie', `${COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0`);
    },
  };
}
