// Fechas del cronograma de la ficha (FTE EBR, numeral 15.2): expediente técnico y ejecución física,
// inicio y término, en cada fila de producto / activo.
//
// Los documentos casi nunca dan esas fechas fila por fila: dicen "inicio: mayo de 2027; expediente
// técnico meses 1 a 3, obra meses 4 a 12, mobiliario y equipo mes 13". La IA solo extrae eso, tal
// como está escrito (4 datos "virtuales", sin celda), y aquí, en código, se calculan las fechas:
//
//   mes k del cronograma = (mes de inicio + k − 1)
//   fecha de inicio de una fase  = día 1 de su primer mes
//   fecha de término de una fase = último día de su último mes
//
// Cada fila toma la fase según su tipo (columna H: Infraestructura → obra; Mobiliario / Equipo →
// mobiliario y equipo) y solo si tiene costo. Si los archivos no coinciden en el inicio (mayo vs abril),
// hay un "escenario" por cada inicio: la revisión muestra un solo dato a elegir (el cronograma) y todas
// las fechas siguen esa elección.
//
// Configuración (plantilla.json → llenado.cronograma):
//   seccion      numeral de las fechas ("15.2")
//   bloque       bloque donde la IA busca el cronograma ("15")
//   filas        rangos de filas ["678-735", "740-742"]
//   tipo, costo  columnas con el tipo de la fila y su costo (H, O)
//   expediente   columnas inicio/término del expediente técnico (["P", "Q"])
//   ejecucion    columnas inicio/término de la ejecución física (["R", "S"])
//   fases        tipo de fila → fase de ejecución ({ "Infraestructura": "obra", "Mobiliario": "mobiliario", … })
//   inicio       celda de la fecha de inicio de la ejecución (16.2, "H822"): es el mes 1 del cronograma, así
//                que lo que la IA lea ahí también cuenta como inicio, y se escribe con el escenario elegido
import { aNumero, clave } from './valores.mjs';

export const MAESTRO = 'CRONOGRAMA';

const ENCADENAR =
  'si el documento da las duraciones de las etapas en orden (contratación del expediente 2, elaboración 3, revisión 1, contratación de la obra 2, ejecución 7…), súmalas para ubicar cada una (en ese ejemplo: expediente "3-6", obra "9-15")';

/** Datos que la IA extrae del cronograma (no tienen celda propia). */
export const VIRTUALES = [
  {
    id: 'CRON_INICIO',
    etiqueta:
      'CRONOGRAMA – fecha prevista de inicio de la ejecución del proyecto, que es el mes 1 del cronograma (la misma de 16.2), tal como la dice el documento (ej. "mayo de 2027"; si da el día, "01/05/2027")',
  },
  {
    id: 'CRON_EXPEDIENTE',
    etiqueta: `CRONOGRAMA – meses del cronograma del expediente técnico (desde el inicio de su elaboración hasta el fin de su revisión y aprobación), como "desde-hasta" (ej. "3-6"); ${ENCADENAR}`,
  },
  {
    id: 'CRON_OBRA',
    etiqueta: `CRONOGRAMA – meses de la ejecución física de la obra / infraestructura, como "desde-hasta" (ej. "9-15"); ${ENCADENAR}`,
  },
  {
    id: 'CRON_MOBILIARIO',
    etiqueta:
      'CRONOGRAMA – meses de la adquisición o instalación de mobiliario y equipo, como "desde-hasta" (ej. "15-15"); si el documento no le da meses propios, omítelo (se usan los de la obra)',
  },
];

const FASES = { expediente: 'CRON_EXPEDIENTE', obra: 'CRON_OBRA', mobiliario: 'CRON_MOBILIARIO' };
const NOMBRE_FASE = { expediente: 'Expediente técnico', obra: 'Obra', mobiliario: 'Mobiliario y equipo' };

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];

/** "mayo de 2027", "05/2027", "2027-05", "01/05/2027" → { anio, mes } (mes 1–12), o null. */
export function leerInicio(v) {
  const s = clave(v).replace('setiembre', 'septiembre');
  let m;
  const i = MESES.findIndex((x) => s.includes(x));
  if (i >= 0 && (m = s.match(/\b(20\d{2})\b/))) return { anio: +m[1], mes: i + 1 };
  if ((m = s.match(/^(\d{1,2})\/(\d{1,2})\/(20\d{2})$/))) return { anio: +m[3], mes: +m[2] };
  if ((m = s.match(/^(\d{1,2})[/-](20\d{2})$/))) return { anio: +m[2], mes: +m[1] };
  if ((m = s.match(/^(20\d{2})-(\d{1,2})(-\d{1,2})?$/))) return { anio: +m[1], mes: +m[2] };
  return null;
}

/** "1-3", "meses 1 a 3", "4–12", "13", "mes 13" → { desde, hasta }; "duración 3" → { duracion: 3 }. */
export function leerFase(v) {
  const s = clave(v);
  let m;
  if (/duraci/.test(s) && (m = s.match(/(\d+)/))) return { duracion: +m[1] };
  if ((m = s.match(/(\d+)\s*(?:-|–|a|al|hasta)\s*(?:el\s*)?(?:mes\s*)?(\d+)/))) {
    const desde = +m[1];
    const hasta = +m[2];
    return hasta >= desde && desde >= 1 ? { desde, hasta } : null;
  }
  const n = aNumero(s);
  return n && Number.isInteger(n) && n >= 1 ? { desde: n, hasta: n } : null;
}

const dosDig = (n) => String(n).padStart(2, '0');
/** Mes k del cronograma (1 = mes de inicio) → { anio, mes }. */
const mesK = (ini, k) => {
  const t = ini.anio * 12 + (ini.mes - 1) + (k - 1);
  return { anio: Math.floor(t / 12), mes: (t % 12) + 1 };
};
const primerDia = ({ anio, mes }) => `01/${dosDig(mes)}/${anio}`;
const ultimoDia = ({ anio, mes }) => `${dosDig(new Date(Date.UTC(anio, mes, 0)).getUTCDate())}/${dosDig(mes)}/${anio}`;

/** Rangos de meses de cada fase; las que solo traen duración van una tras otra. */
function rangos(fases) {
  const r = {};
  let fin = 0;
  for (const f of ['expediente', 'obra', 'mobiliario']) {
    const x = fases[f];
    if (!x) continue;
    if (x.duracion) r[f] = { desde: fin + 1, hasta: fin + x.duracion };
    else r[f] = { desde: x.desde, hasta: x.hasta };
    fin = Math.max(fin, r[f].hasta);
  }
  return r;
}

const filasDe = (cfg) =>
  cfg.filas.flatMap((t) => {
    const [a, b] = String(t).split('-').map(Number);
    return Array.from({ length: (b ?? a) - a + 1 }, (_, i) => a + i);
  });

/** Celdas de fechas que se calculan (la IA no las ve: se derivan del cronograma). */
export function celdasDerivadas(cfg) {
  const out = new Set();
  for (const r of filasDe(cfg)) for (const c of [...cfg.expediente, ...cfg.ejecucion]) out.add(`${c}${r}`);
  return out;
}

/**
 * Escenarios del cronograma y las fechas de cada celda.
 * @param {{ cfg: any, porCampo: Map<string, {valor:any, fuentes:any[]}[]>, hoja: Map<string, any>, porId: Map<string, any> }} p
 * @returns {{ escenarios: {valor:string, fuentes:any[]}[], celdas: {campo:any, valores:string[]}[], avisos: string[] } | null}
 */
export function derivarCronograma({ cfg, porCampo, hoja, porId }) {
  const avisos = [];
  // Inicios distintos y válidos (cada uno con sus fuentes), del más respaldado al menos.
  const inicios = [];
  const leidos = [...(porCampo.get('CRON_INICIO') ?? []), ...(cfg.inicio ? (porCampo.get(cfg.inicio) ?? []) : [])];
  for (const o of leidos.sort((x, y) => y.fuentes.length - x.fuentes.length)) {
    const ini = leerInicio(o.valor);
    if (!ini) continue;
    const igual = inicios.find((x) => x.ini.anio === ini.anio && x.ini.mes === ini.mes);
    if (igual) igual.fuentes.push(...o.fuentes.filter((f) => !igual.fuentes.includes(f)));
    else inicios.push({ ini, texto: String(o.valor), fuentes: [...o.fuentes] });
  }
  if (!inicios.length) return null;

  // Fases: la opción más respaldada (si los archivos no coinciden, se avisa).
  const fases = {};
  const fuentesFase = [];
  for (const [f, id] of Object.entries(FASES)) {
    const ops = [...(porCampo.get(id) ?? [])].sort((x, y) => y.fuentes.length - x.fuentes.length);
    const validas = ops.map((o) => ({ o, r: leerFase(o.valor) })).filter((x) => x.r);
    if (!validas.length) continue;
    fases[f] = validas[0].r;
    fuentesFase.push(...validas[0].o.fuentes);
    if (validas.length > 1) {
      avisos.push(
        `Cronograma: los archivos no coinciden en los meses de ${NOMBRE_FASE[f].toLowerCase()} (${validas.map((x) => x.o.valor).join(' / ')}); se usó «${validas[0].o.valor}».`,
      );
    }
  }
  const meses = rangos(fases);
  // Sin meses propios, el mobiliario y equipo va con la obra.
  if (!meses.mobiliario && meses.obra) meses.mobiliario = meses.obra;
  if (!Object.keys(meses).length) return null;

  const escenarios = inicios.map(({ ini, texto, fuentes }) => {
    const partes = [`Inicio: ${texto}`];
    for (const f of ['expediente', 'obra', 'mobiliario']) {
      const m = meses[f];
      if (!m) continue;
      const rango = m.desde === m.hasta ? `mes ${m.desde}` : `meses ${m.desde}–${m.hasta}`;
      partes.push(`${NOMBRE_FASE[f]}: ${rango} (${primerDia(mesK(ini, m.desde))} – ${ultimoDia(mesK(ini, m.hasta))})`);
    }
    return { valor: partes.join(' · '), fuentes: [...fuentes, ...fuentesFase], ini };
  });

  const fechas = (ini, fase) => {
    const m = meses[fase];
    return m ? [primerDia(mesK(ini, m.desde)), ultimoDia(mesK(ini, m.hasta))] : null;
  };

  const celdas = [];
  const campoInicio = cfg.inicio && porId.get(cfg.inicio);
  if (campoInicio) celdas.push({ campo: campoInicio, valores: escenarios.map((e) => primerDia(e.ini)), inicio: true });
  const faseDe = new Map(Object.entries(cfg.fases).map(([k, v]) => [clave(k), v]));
  for (const r of filasDe(cfg)) {
    const tipo = clave(hoja.get(`${cfg.tipo}${r}`) ?? '');
    const costo = aNumero(hoja.get(`${cfg.costo}${r}`));
    if (!tipo || !faseDe.has(tipo) || !costo || costo <= 0) continue;
    const pares = [
      [cfg.expediente, 'expediente'],
      [cfg.ejecucion, faseDe.get(tipo)],
    ];
    for (const [cols, fase] of pares) {
      if (!meses[fase]) continue;
      cols.forEach((col, k) => {
        const campo = porId.get(`${col}${r}`);
        if (campo) celdas.push({ campo, valores: escenarios.map((e) => fechas(e.ini, fase)[k]) });
      });
    }
  }
  return { escenarios: escenarios.map(({ valor, fuentes }) => ({ valor, fuentes })), celdas, avisos };
}
