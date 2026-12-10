// Integración con ProyectaFácil (plantillas D1).
//
// ProyectaFácil (PHP) y esta app comparten un secreto, PF_SECRET (en los dos .env):
//
// - De servidor a servidor, ProyectaFácil crea y borra las fichas por /api/pf/fichas con la cabecera
//   `X-PF-Secret`. Nadie más puede crear fichas por ese camino.
// - Para abrir una ficha, el backend de ProyectaFácil (que ya comprobó que el usuario es su dueño y tiene el
//   permiso «Plantillas D1») firma un token corto con el id del archivo, el usuario y el vencimiento. La página
//   de ProyectaFácil abre en un iframe /api/pf/entrar?t=<token>: aquí se comprueba la firma, se deja una
//   cookie para ESE archivo (ne_pf_<id>) y se pasa al editor. Con esa cookie la API solo deja tocar ese
//   archivo (y la guía y el chat de su tipo de ficha); no ve la lista de los demás ni puede crear o borrar.
//
// Token (y valor de la cookie): base64url(JSON {f, u, n, e}) + "." + base64url(HMAC-SHA256(cuerpo, PF_SECRET)).
//   f = id del archivo aquí, u = id del usuario en ProyectaFácil, n = nombre visible, e = vence (ms epoch).
// Sin PF_SECRET la integración queda apagada (todo responde 404).
import crypto from 'node:crypto';

const PREFIJO = 'ne_pf_';

function iguales(a, b) {
  const x = Buffer.from(String(a));
  const y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

function cookies(req) {
  const out = new Map();
  for (const p of String(req.headers.cookie ?? '').split(';')) {
    const i = p.indexOf('=');
    if (i > 0) out.set(p.slice(0, i).trim(), p.slice(i + 1).trim());
  }
  return out;
}

export function crearPf({ secreto, horas = 12 }) {
  const clave = String(secreto ?? '').trim();
  const activo = clave.length >= 16;

  const firma = (cuerpo) => crypto.createHmac('sha256', clave).update(cuerpo).digest('base64url');

  /** Datos del token si la firma es buena y no venció; si no, null. */
  function leer(token) {
    if (!activo || typeof token !== 'string') return null;
    const [cuerpo, mac] = token.split('.');
    if (!cuerpo || !mac || !iguales(mac, firma(cuerpo))) return null;
    try {
      const d = JSON.parse(Buffer.from(cuerpo, 'base64url').toString('utf8'));
      if (typeof d?.f !== 'string' || !/^[\w-]{8,40}$/.test(d.f) || !(Number(d.e) > Date.now())) return null;
      return { f: d.f, u: String(d.u ?? ''), n: String(d.n ?? '').slice(0, 60), e: Number(d.e) };
    } catch {
      return null;
    }
  }

  return {
    activo,

    /** ¿El pedido viene del backend de ProyectaFácil? */
    esServidor(req) {
      return activo && iguales(req.headers['x-pf-secret'] ?? '', clave);
    },

    leer,

    /**
     * Deja la cookie de un archivo (la que el token permite) y devuelve sus datos, o null. El token del enlace
     * dura minutos; la cookie lleva su propia firma y dura `horas` (volver a abrir la ficha la renueva).
     */
    entrar(req, res, token) {
      const d0 = leer(token);
      if (!d0) return null;
      const d = { ...d0, e: Date.now() + horas * 3600_000 };
      const cuerpo = Buffer.from(JSON.stringify(d)).toString('base64url');
      const valor = `${cuerpo}.${firma(cuerpo)}`;
      const seguro = !!req.socket?.encrypted || /^https/i.test(String(req.headers['x-forwarded-proto'] ?? ''));
      const segundos = horas * 3600;
      // SameSite=Lax: ProyectaFácil y esta app son el mismo sitio (mismo host, otro puerto), así que la cookie
      // viaja también dentro del iframe.
      res.setHeader(
        'Set-Cookie',
        `${PREFIJO}${d.f}=${valor}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${segundos}${seguro ? '; Secure' : ''}`,
      );
      return d;
    },

    /** Archivos que este navegador puede usar por ProyectaFácil: id → datos del token. */
    archivos(req) {
      const out = new Map();
      if (!activo) return out;
      for (const [nombre, valor] of cookies(req)) {
        if (!nombre.startsWith(PREFIJO)) continue;
        const d = leer(valor);
        if (d && d.f === nombre.slice(PREFIJO.length)) out.set(d.f, d);
      }
      return out;
    },
  };
}
