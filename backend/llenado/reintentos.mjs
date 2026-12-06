// Reintentos ante fallas pasajeras del proveedor de IA.

/**
 * Fallas pasajeras del proveedor de IA: error del servidor (5xx), saturación (429), corte de red o del
 * stream a mitad de respuesta. El SDK reintenta solo las que ocurren antes de empezar a recibir; las que
 * cortan el stream o se repiten llegan hasta aquí.
 */
export function esPasajero(e) {
  const s = e?.status ?? e?.statusCode;
  if (s === 429 || s >= 500) return true;
  return /ECONNRESET|ETIMEDOUT|EAI_AGAIN|socket hang up|terminated|timed? ?out|connection error|overloaded|server had an error/i.test(
    String(e?.message ?? ''),
  );
}

const ESPERAS = [15_000, 60_000]; // dos reintentos: a los 15 s y al minuto

export async function conReintentos(fn, nombre) {
  for (let intento = 0; ; intento++) {
    try {
      return await fn();
    } catch (e) {
      if (intento >= ESPERAS.length || !esPasajero(e)) throw e;
      console.warn(`[llenado] ${nombre}: falla pasajera (${String(e.message).slice(0, 120)}); reintento ${intento + 1} en ${ESPERAS[intento] / 1000} s`);
      await new Promise((r) => setTimeout(r, ESPERAS[intento]));
    }
  }
}
