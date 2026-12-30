// Esquema de llenado de un tipo de ficha: qué se llena en cada hoja, agrupado en bloques, cómo se
// describe a la IA y en qué orden se escribe. Se arma una vez al cargar la plantilla (no gasta IA) a
// partir de campos.json y secciones.json (hoja principal) y de anexos.json (las demás hojas visibles).
//
//   bloques de la hoja principal: numerales de primer nivel ("1", "2", … "24")
//   bloques de los anexos:        una hoja cada uno ("A1", "A2", …), con campos fijos y tablas
//
// Una tabla es una lista de filas de largo variable (ambientes, mobiliario…): la IA devuelve filas y la
// propuesta las ubica en las primeras filas libres (ver propuesta.mjs).
//
// Opciones de la plantilla (plantilla.json → "llenado"):
//   porLugar: cuadros que la ficha repite por centro poblado y las celdas con sus nombres (ver lugares.mjs)
//   gemelas: el cuadro de la alternativa 1 y el de la 2, para las filas iguales en las dos (ver alternativas.mjs)
//   cronogramasDe: cronogramas cuyas filas vacías se completan leyendo el cuadro del documento (ver porNombre.mjs)
//   sinRepetir: cuadros donde no se repiten las acciones de otro (ver porNombre.mjs)
//   filasDe: cuadros cuyas filas son los elementos de otro cuadro y las celdas con sus nombres (ver porNombre.mjs y porCuadro.mjs)
//   cronogramas: cronogramas de filas con nombre fijo que se leen por ese nombre (ver porCuadro.mjs)
//   porMonto: activos que van en un registro o en otro según su monto (ver porMonto.mjs)
//   ubigeos: códigos de ubigeo que salen del distrito, la provincia y el departamento de su fila (ver porCuadro.mjs)
//   fechas, soloSi, porCodigo, menosSi, sinRotulo, deOtroCuadro, conCifras, enSuPeriodo, enDos, porProceso, conNombre, hastaNumero, literales: datos deducidos que no se proponen o que cambian de celda (ver porCuadro.mjs)
//   persona:  celdas que decide una persona (VIABLE / NO VIABLE) o quedan vacías al formular: la IA nunca las propone
//   acciones: cuadro de acciones donde no van los estudios ni la supervisión, ni subtotales (ver acciones.mjs)
//   repite:   celdas (rangos) donde el mismo nombre puede ir en varias filas aunque el documento lo escriba una vez (ver renglonRepetido)
//   omitir:   numerales que no se extraen de documentos (ej. firmas); también el código de una hoja anexa
//             entera (ej. un protocolo que llena quien evalúa la ficha)
//   primero:  celdas que se escriben antes que el resto porque otras celdas dependen de ellas
//             (ej. el código de local, que alimenta las fórmulas del padrón)
//   marcas:   celdas con una sola opción que se marcan si hay dato en otras ({ "PROB!B12": ["PROB!F12", …] }): la
//             causa directa ya escrita en el formato, cuando el documento da una de sus causas indirectas
//   notas:    aclaraciones por celda para la IA ({ "H100": "código de local de 6 dígitos…" })
//   notasNumeral: aclaraciones para todo un numeral (cómo está armada una tabla, qué es cada columna),
//             se dan una vez al inicio del numeral ({ "G2.1": "las filas 44-48 son…" })
//   pistas:   qué datos concretos cubre cada bloque, en palabras de los documentos ({ "15": "aulas…" }); van
//             en el índice con el que la IA decide qué bloques trae un documento
//   bloques:  prefijos de numeral que forman un bloque propio cuando el numeral de primer nivel es muy
//             grande (["E1.1.3.4", "G1.3"…]); cada campo va al bloque del prefijo más largo que lo contiene
//             (también en las hojas anexas); sin prefijo, al numeral de primer nivel o a su hoja anexa
//   controles: totales que el formato calcula con fórmulas y que los documentos también declaran
//             ([{ "id", "hoja", "celda", "nombre", "bloque" }]). La IA lee el total que dice cada documento
//             (sin escribirlo) y la propuesta lo compara con lo que suma la ficha: así se ve un costo que
//             no se ubicó o un dato mal leído (ver propuesta.mjs, cuadres). Si el total está en una celda
//             auxiliar, "ver" es la celda de la ficha a la que lleva el aviso
//   cronograma: fechas que se calculan en código a partir del cronograma (ver cronograma.mjs); la IA
//             no ve esas celdas, sino 4 datos "virtuales" (inicio y meses de cada fase)

import { VIRTUALES, celdasDerivadas } from './cronograma.mjs';
import { tablasNumeradas } from './numeradas.mjs';

/** Sube cuando cambia lo que se extrae (los análisis anteriores quedan desactualizados). */
// 14 (08/12/2026): sumas revisadas en código, reglas de situación actual / total y parte / Sí-No sin deducir /
// listas sin firmantes, y la repesca vuelve sobre los bloques sin datos y completa los que quedaron a medias.
// 15 (08/12/2026): se descarta lo que la IA dice que dedujo o que no está explícito (notaDudosa); las líneas sin
// usar cuentan las filas de tabla a medias; se reintentan los valores rechazados por ser el rótulo; cada parte de
// un numeral largo sabe qué celdas van en otras llamadas; subtablas con su grupo (H2 de Salud, 8.2.4 de EBR);
// notas por numeral nuevas (H1, H2, E2.4.3, A2.4) y el recuadro de justificación de aulas del Anexo 2.
// 16 (08/12/2026): «fila k de N» en las filas sin rótulo (G2.1.2, G2.2, 5.2); rótulos de fila que no cruzan a
// un numeral vecino (EBR 5.1 | 5.2) y el cuadro «especificar» con su opción (F520); notas de G2.1, G2.3 y 5.2;
// en escaneados se relee la parte que vino vacía; el número de un cuadro ancho sale de la columna con su código.
// 17 (08/12/2026): el número de un cuadro por años sale de la columna de su periodo («Periodo 1» ⇄ «1»); una
// línea repetida en otra alternativa ya no cuenta como usada; en escaneados e imágenes se completan una vez los
// campos vacíos de los numerales que dieron datos; rótulos del cuadro lateral de 8.3 (EBR) y notas de las vías
// de acceso de G2.1/G2.2, J2 y J3 (Salud).
// 18 (09/12/2026): «No especificada» y citas que dicen que el dato no está no cuentan; «10 años (120 meses)» en
// «N° Meses» es 120; la vuelta que completa no copia un texto en otra columna de la fila y llena la opción de una
// lista que quedó en una línea ya citada; una fila repetida sube las de abajo antes de completar; el número de
// una columna de edad sale de su columna; notas de EBR 4.2, 9.1 y 18.2 y de Salud J6.
// 19 (09/12/2026): en una fe de erratas todas sus líneas con cifras pasan por la repesca (un valor corregido puede
// ir en varios numerales); citas «rótulo: número (año k)» en los cuadros por años; una palabra que la IA partió
// se escribe como en el documento; un campo a precios sociales pide un documento que hable de precios sociales;
// un código con ceros a la izquierda que no está en su cita (ni en la fila del cuadro que la cita recorta) no va;
// notas de EBR 5.2, 9.2.1, 9.2.3 y 14.2.x y de Salud E1.1.1 y G2.2.
// 20 (09/12/2026): la vuelta que completa llena también la opción de una lista en una fila que ya tiene datos, si
// un dato de esa fila cita la línea que la trae; una opción de lista copiada a medias porque el documento parte la
// línea se completa con el texto; en un cuadro por años o edades la línea se reconoce por su código y nombre;
// notas de Salud Alt2 E2.4.3 (metas «iguales a la alternativa 1» cuando el documento lo dice) y G2.2 (cada frase
// de vías, comunicación y traslado llena solo el destino que nombra).
// 21 (09/12/2026): un «No» que la IA explica por lo que el documento no nombra no cuenta; la columna «(Sí/No)» del
// cuadro lateral de 8.3 (EBR) lleva su pregunta («Zona(s) afectada(s) en el local educativo»); notas de EBR 8.3
// (afectada no es existir ni reemplazarse) y A3.1 (solo los kits del cuadro de kits del proyecto), y de EBR 3 (la UEP
// no es la unidad que asume la operación y el mantenimiento).
export const VERSION_ESQUEMA = 21;

const corto = (s, n) => (s && s.length > n ? s.slice(0, n - 1) + '…' : s || '');

/** Regla de un campo o columna en pocas palabras, para la IA. */
function regla(v) {
  if (v?.tipo === 'lista') {
    const vals = v.valores.map((x) => corto(x, 60)).join(' / ');
    return `lista: ${vals}${v.ayuda ? ` (${v.ayuda})` : ''}`;
  }
  if (v?.tipo === 'numero') return `${v.detalle}${v.ayuda ? ` (${v.ayuda})` : ''}`;
  if (v?.tipo === 'catalogo') return v.detalle;
  if (v?.tipo === 'fecha') return 'fecha dd/mm/aaaa (si el documento solo da mes y año, escribe "mes de año")';
  return 'texto';
}

const cache = new WeakMap();
/** Esquema de una plantilla (se arma una sola vez). */
export function esquemaDe(plantilla) {
  if (!cache.has(plantilla)) cache.set(plantilla, new Esquema(plantilla));
  return cache.get(plantilla);
}

export class Esquema {
  /** @param {import('../conocimiento/plantilla.mjs').Plantilla} plantilla */
  constructor(plantilla) {
    const op = plantilla.manifiesto.llenado ?? {};
    this.hoja = plantilla.manifiesto.hojaPrincipal;
    this.notas = op.notas ?? {};
    this.notasNumeral = op.notasNumeral ?? {};
    this.porLugar = op.porLugar ?? []; // cuadros que se repiten por centro poblado (lugares.mjs)
    this.filasDe = op.filasDe ?? []; // cuadros cuyas filas nombra otro cuadro (porNombre.mjs y porCuadro.mjs)
    this.cronogramas = op.cronogramas ?? []; // cronogramas de filas con nombre fijo (porCuadro.mjs)
    this.ubigeos = op.ubigeos ?? []; // códigos que salen de los nombres de su fila (porCuadro.mjs)
    // Lo que la IA deduce y no se propone (porCuadro.mjs, sinDeducidos).
    this.fechas = op.fechas ?? [];
    this.soloSi = op.soloSi ?? [];
    this.menosSi = op.menosSi ?? []; // datos con esa palabra en la cita que ceden ante los de otro archivo (porCuadro.mjs)
    this.sinRotulo = op.sinRotulo ?? []; // filas «Otros» que no llevan lo que ya tiene fila propia (porCuadro.mjs)
    this.porCodigo = op.porCodigo ?? []; // presupuestos con partidas de igual nombre: el renglón va en la de su código (porCuadro.mjs)
    this.gemelas = op.gemelas ?? []; // los cuadros de la alternativa 1 y los de la 2 (alternativas.mjs)
    this.cronogramasDe = op.cronogramasDe ?? []; // cronogramas cuyas filas se completan por el nombre de la acción (porNombre.mjs)
    this.repite = op.repite ?? [];
    this.sinRepetir = op.sinRepetir ?? []; // cuadros donde no van las acciones de la alternativa (porNombre.mjs)
    this.deOtroCuadro = op.deOtroCuadro ?? [];
    this.conCifras = op.conCifras ?? [];
    this.enSuPeriodo = op.enSuPeriodo ?? [];
    this.enDos = op.enDos ?? [];
    this.porProceso = op.porProceso ?? [];
    this.conNombre = op.conNombre ?? [];
    this.hastaNumero = op.hastaNumero ?? [];
    this.literales = op.literales ?? [];
    this.porMonto = op.porMonto ?? null; // dos registros según el monto de cada activo (porMonto.mjs)
    this.persona = new Set(op.persona ?? []); // celdas que decide una persona o quedan vacías al formular: nunca se proponen
    this.acciones = op.acciones ?? null; // el cuadro de acciones y lo que no va en él (acciones.mjs)
    this.matrices = op.matrices ?? []; // cuadros cuyas columnas son códigos de otras celdas (matriz.mjs)
    this.pistas = op.pistas ?? {};
    /** Tipo y número de periodos del cronograma, con las columnas que admite el formato (ver agruparPeriodos). */
    this.periodos = (op.periodos ?? []).filter((p) => p?.tipo && p.numero && p.max);
    // Campos que el formato pide iguales («periodicidad del cronograma físico: la misma del financiero»): grupos de ids.
    this.marcas = Object.entries(op.marcas ?? {}).filter(([, de]) => Array.isArray(de) && de.length);
    this.mismos = (op.mismos ?? []).filter((g) => Array.isArray(g) && g.length >= 2);
    /** Totales que se cuadran contra los documentos (ver "controles" arriba). */
    this.controles = (op.controles ?? []).filter((k) => k?.id && k.hoja && k.celda && k.bloque);
    const omitir = op.omitir ?? [];
    /** ¿El numeral está omitido (él o uno que lo contiene)? "23" omite "23.1"; "E3" omite "E3.2". */
    const omitido = (sec) => omitir.some((o) => sec === o || sec.startsWith(o + '.'));
    const prefijos = [...(op.bloques ?? [])].sort((a, b) => b.length - a.length);
    /** Bloque de un numeral: el prefijo configurado más largo que lo contiene, o `porDefecto`. */
    const bloqueDe = (sec, porDefecto) =>
      prefijos.find((p) => sec === p || sec.startsWith(p + '.')) ?? porDefecto;
    const primero = op.primero ?? [];

    this.titulos = new Map(plantilla.secciones.map((s) => [s.id, s.titulo]));
    /** Bloque → campos fijos; bloque → tablas. */
    this.bloques = new Map();
    this.tablasDe = new Map();
    /** Id de campo → su bloque. */
    this._bloqueDe = new Map();
    const agregar = (b, c) => {
      if (!this.bloques.has(b)) this.bloques.set(b, []);
      if (c) {
        this.bloques.get(b).push(c);
        this._bloqueDe.set(c.id, b);
      }
    };

    // Hoja principal: campos que se llenan con datos de documentos (ni predefinidos ni omitidos).
    const principal = plantilla.campos
      .filter((c) => !c.predefinido && !omitido(c.seccion))
      .map((c) => ({ ...c, hoja: this.hoja }));
    // Fechas del cronograma: se calculan en código (no se le piden a la IA); en su lugar la IA extrae
    // los datos virtuales del cronograma.
    this.cronograma = op.cronograma ?? null;
    const derivadas = this.cronograma ? celdasDerivadas(this.cronograma) : new Set();
    // Los campos de ajuste (una «Corrección por redondeo» que suma una fórmula) no se le piden a la IA: ningún
    // documento los trae. Quedan en el esquema para que la revisión y el ajuste asistido los usen.
    for (const c of principal) if (!derivadas.has(c.id) && !c.ajuste) agregar(bloqueDe(c.seccion, c.seccion.split('.')[0]), c);
    const virtuales = this.cronograma
      ? VIRTUALES.map((v) => ({
          ...v,
          celda: '',
          rango: '',
          hoja: this.hoja,
          seccion: this.cronograma.seccion,
          fila: 0,
          col: 0,
          columna: '',
          fila_texto: '',
          ejemplo: '',
          validacion: null,
          virtual: true,
        }))
      : [];
    for (const v of virtuales) agregar(this.cronograma.bloque, v);

    // Anexos: campos fijos y tablas, una hoja por bloque.
    this.hojas = [this.hoja];
    this.tablas = new Map();
    const anexos = [];
    for (const h of plantilla.anexos?.hojas ?? []) {
      this.hojas.push(h.hoja);
      this.titulos.set(h.codigo, h.titulo);
      for (const b of h.bloques) this.titulos.set(b.id, b.titulo);
      // Una hoja omitida (o un numeral suyo) no entra al llenado: ni se le pide a la IA ni se propone.
      if (omitido(h.codigo)) continue;
      agregar(h.codigo, null);
      for (const c of h.campos) {
        if (omitido(c.seccion)) continue;
        agregar(bloqueDe(c.seccion, h.codigo), c);
        anexos.push(c);
      }
      for (const t of h.tablas) {
        const tabla = { ...t, hoja: h.hoja, codigo: h.codigo };
        this.tablas.set(t.id, tabla);
        if (!this.tablasDe.has(h.codigo)) this.tablasDe.set(h.codigo, []);
        this.tablasDe.get(h.codigo).push(tabla);
      }
    }

    this.campos = [...principal, ...virtuales, ...anexos];
    this.porId = new Map(this.campos.map((c) => [c.id, c]));

    // Filas sin rótulo de una misma columna (G2.1.2: «N°», «Principales referencias», «Cantidad» ocho veces;
    // 5.2: una fila por institución del local): sin su número de fila la IA no sabe en cuál va cada dato y
    // corría la tabla una fila. «fila k de N» cuenta las filas de esa columna en el numeral, de arriba abajo.
    this.ordinal = new Map();
    const sinRotulo = new Map();
    for (const c of this.campos) {
      if (c.virtual || c.etiqueta || c.fila_texto || !Number.isInteger(c.fila)) continue;
      const k = `${c.hoja}|${c.seccion}|${c.col}|${c.columna ?? ''}|${c.grupoCelda ?? ''}`;
      if (!sinRotulo.has(k)) sinRotulo.set(k, []);
      sinRotulo.get(k).push(c);
    }
    for (const lista of sinRotulo.values()) {
      if (lista.length < 2) continue;
      lista.sort((a, b) => a.fila - b.fila);
      lista.forEach((c, i) => this.ordinal.set(c.id, `fila ${i + 1} de ${lista.length}`));
    }

    // Orden de escritura: primero las celdas de las que dependen fórmulas; luego la hoja principal de
    // arriba a abajo y después cada anexo en el orden del libro. Las filas de las tablas se ordenan al
    // armar la propuesta (ver posicion()).
    const prioridad = new Map(primero.map((id, i) => [id, i]));
    const hojaIdx = new Map(this.hojas.map((h, i) => [h, i]));
    this.orden = [...this.campos]
      .sort(
        (a, b) =>
          (prioridad.get(a.id) ?? 1e9) - (prioridad.get(b.id) ?? 1e9) ||
          hojaIdx.get(a.hoja) - hojaIdx.get(b.hoja) ||
          a.fila - b.fila ||
          a.col - b.col,
      )
      .map((c) => c.id);
    this.prioridad = prioridad;
    this.hojaIdx = hojaIdx;
  }

  /** Clave para ordenar cualquier celda (fija o de tabla) en el orden de escritura. */
  posicion({ id, hoja, fila, col }) {
    return [this.prioridad.get(id) ?? 1e9, this.hojaIdx.get(hoja) ?? 99, fila, col];
  }

  /** Nombre legible de un campo para la pantalla de revisión. */
  nombre(c) {
    const partes = [c.etiqueta, c.columna && c.columna !== c.etiqueta ? c.columna : ''].filter(Boolean);
    if (!partes.length && c.fila_texto) partes.push(c.fila_texto);
    const n = corto(partes.join(' · ') || this.titulos.get(c.seccion) || c.celda, 140);
    return this.ordinal?.has(c.id) ? `${n} (${this.ordinal.get(c.id)})` : n;
  }

  /** Índice de bloques para que la IA diga qué cubre un documento (pocas líneas). */
  catalogo() {
    return [...this.bloques.keys()]
      .filter((b) => this.tieneBloque(b))
      .map((b) => {
        const secs = [...new Set(this.bloques.get(b).map((c) => c.seccion))];
        for (const t of this.tablasDe.get(b) ?? []) secs.push(t.id);
        const subs = secs.map((s) => `${s} ${corto(this.titulos.get(s), 70)}`).join('; ');
        const crono =
          this.cronograma?.bloque === b
            ? '; CRONOGRAMA del proyecto: fecha de inicio y meses o duración de expediente técnico, obra y mobiliario (inclúyelo si el documento trae un cronograma o plazos por etapa)'
            : '';
        const pista = this.pistas[b] ? ` (trae: ${this.pistas[b]})` : '';
        return `${b}. ${this.titulos.get(b) ?? ''} — ${subs}${pista}${crono}`;
      })
      .join('\n');
  }

  /** Una línea por campo: celda | numeral | qué es | regla. Compacto para gastar pocos tokens. */
  linea(c) {
    const que = [
      c.etiqueta,
      c.columna && c.columna !== c.etiqueta ? `[col: ${c.columna}]` : '',
      c.fila_texto ? `(fila: ${corto(c.fila_texto, 120)})` : '',
      this.ordinal.has(c.id) ? `(${this.ordinal.get(c.id)})` : '',
    ]
      .filter(Boolean)
      .join(' ') || `cuadro de texto: ${this.titulos.get(c.seccion) ?? c.seccion}`;
    let nota = this.notas[c.id] ? ` NOTA: ${this.notas[c.id]}` : '';
    if (c.porcentajeDe)
      nota += ' NOTA: si el documento da el porcentaje y no el monto (p. ej. «GG 10 %»), escribe el porcentaje con su signo ("10 %"): el monto se calcula con la ficha.';
    // Campos que deciden el camino de la ficha (ver impacto.mjs → consecuenciasDePlantilla).
    if (this.consecuencias?.has(c.id)) nota += ` ${this.consecuencias.get(c.id)}`;
    return `${c.id} | ${c.seccion} | ${corto(que, 260)} | ${regla(c.validacion)}${nota}`;
  }

  /** Descripción de una tabla para la IA: columnas con su regla. */
  lineaTabla(t) {
    const filas = t.filaFin - t.filaIni + 1 - (t.ocultas?.length ?? 0);
    const cols = t.columnas.map((c) => `  ${c.col} = ${c.nombre} | ${regla(c.validacion)}`).join('\n');
    return `TABLA ${t.id} (hoja ${t.hoja}): ${t.titulo}. Hasta ${filas} filas.${t.nota ? ' ' + t.nota : ''}\n${cols}`;
  }

  /** Algunos ids de bloque, para el ejemplo del formato de respuesta. */
  ejemplosBloques() {
    const ids = [...this.bloques.keys()].filter((b) => this.tieneBloque(b));
    return [...new Set([...ids.slice(0, 3), ...ids.slice(-2)])].join(', ');
  }

  /**
   * Bloques que nombra la IA → ids de bloque reales. Acepta el id exacto (sin importar mayúsculas); un
   * numeral que no es bloque propio va a los bloques de sus campos ("J2" → "J"; "E1" → "E1.1.1", "E1.1.2"…);
   * un subnumeral más fino que sus campos sube de nivel ("14.2.9" → "14"). [] si no corresponde a ninguno.
   * Con `conHijos` (lo que dice la clasificación de un documento), un bloque propio que tiene subnumerales en
   * bloques aparte ("18" y "18.3" en la FTE de carreteras) trae también esos: la IA nombra "18" para la foto
   * del «Cuadro 18.3 Peligros» y, sin ellos, el cuadro no se extraía.
   */
  resolverBloques(n, conHijos = false) {
    if (!this._bloquesMayus) {
      const conDatos = [...this.bloques.keys()].filter((b) => this.tieneBloque(b));
      this._bloquesMayus = new Map(conDatos.map((b) => [b.toUpperCase(), b]));
      /** numeral (mayúsculas) → bloques que tienen campos de ese numeral o de sus subnumerales */
      this._porNumeral = new Map();
      for (const b of conDatos) {
        for (const c of this.bloques.get(b)) {
          const partes = String(c.seccion).toUpperCase().split('.');
          for (let i = 1; i <= partes.length; i++) {
            const k = partes.slice(0, i).join('.');
            if (!this._porNumeral.has(k)) this._porNumeral.set(k, new Set());
            this._porNumeral.get(k).add(b);
          }
        }
      }
    }
    let k = String(n ?? '').trim().toUpperCase().replace(/[.:)]+$/, '');
    while (k) {
      if (this._bloquesMayus.has(k)) {
        const propio = this._bloquesMayus.get(k);
        return conHijos ? [propio, ...[...(this._porNumeral.get(k) ?? [])].filter((b) => b !== propio)] : [propio];
      }
      if (this._porNumeral.has(k)) return [...this._porNumeral.get(k)];
      const i = k.lastIndexOf('.');
      if (i < 0) break;
      k = k.slice(0, i);
    }
    return [];
  }

  /** Bloque al que pertenece un campo (por su id) o una tabla (su hoja anexa). */
  /** Controles (totales) de los bloques pedidos. */
  controlesDe(bloques) {
    const set = new Set([...bloques].map(String));
    return this.controles.filter((k) => set.has(k.bloque));
  }

  bloqueDe(id) {
    return this._bloqueDe.get(id) ?? this.tablas.get(id)?.codigo ?? null;
  }

  /** ¿El bloque tiene algo que pedirle a la IA? */
  tieneBloque(b) {
    return (this.bloques.get(b)?.length ?? 0) > 0 || (this.tablasDe.get(b)?.length ?? 0) > 0;
  }

  /**
   * Reparte los bloques pedidos en partes de a lo más `max` campos, para pedirlos en llamadas separadas:
   * con cientos de campos en una sola respuesta la IA tiende a omitir datos (devuelve los primeros de cada
   * tabla y se salta el resto). Un bloque grande se parte entre filas, nunca en medio de una fila; las
   * tablas de un bloque van en la primera parte que lo incluye (cuentan una vez por columna). Una tabla de
   * filas numeradas («Componente 1», «Componente 2»…) que cabe en una parte no se corta: con la lista partida,
   * la IA empezaba de nuevo por el primer elemento en la primera fila que veía. Si no cabe, la parte lleva en
   * `cortadas` qué filas de la tabla le tocan.
   * Con `objetivo` (menor que `max`) las partes se cierran antes, pero solo entre secciones: un cuadro que cabe
   * en `max` sigue entero.
   * @returns {{ bloques: string[], ids: Set<string>, tablas: Set<string> }[]}
   */
  partes(bloques, max = 120, objetivo = max) {
    const out = [];
    const numeradas = tablasNumeradas(this);
    let actual = null;
    let n = 0;
    const nueva = () => {
      actual = { bloques: [], ids: new Set(), tablas: new Set() };
      out.push(actual);
      n = 0;
    };
    for (const b of bloques.map(String)) {
      const lista = this.bloques.get(b) ?? [];
      const tablas = this.tablasDe.get(b) ?? [];
      const peso = tablas.reduce((a, t) => a + (t.columnas?.length ?? 1), 0);
      if (!actual || (n > 0 && n + Math.min(lista.length, max) + peso > objetivo)) nueva();
      actual.bloques.push(b);
      if (tablas.length) actual.tablas.add(b);
      n += peso;
      let fila = null;
      // ¿En esta fila empieza una tabla numerada que cabe en una parte, pero ya no en la actual?
      const empiezan = new Map();
      for (const c of lista) {
        const t = numeradas.deCampo.get(c.id)?.tabla;
        if (t && c.fila === t.filas[0]) empiezan.set(`${c.hoja}|${c.fila}`, t.campo.size);
      }
      const noCabe = (f) => empiezan.has(f) && empiezan.get(f) <= max && n + empiezan.get(f) > max;
      // Con `objetivo`: ¿empieza otra sección que ya no cabe en él?
      const seccionDe = (c) => `${c.hoja}|${c.seccion}`;
      const porSeccion = new Map();
      if (objetivo < max) for (const c of lista) porSeccion.set(seccionDe(c), (porSeccion.get(seccionDe(c)) ?? 0) + 1);
      let seccion = null;
      const otraSeccion = (c) => objetivo < max && seccion !== null && seccionDe(c) !== seccion && n + porSeccion.get(seccionDe(c)) > objetivo;
      for (const c of lista) {
        const filaC = `${c.hoja}|${c.fila}`;
        if (filaC !== fila && (n >= max || (n > 0 && (noCabe(filaC) || otraSeccion(c))))) {
          nueva();
          actual.bloques.push(b);
        }
        actual.ids.add(c.id);
        seccion = seccionDe(c);
        fila = filaC;
        n++;
      }
    }
    // Un bloque partido en varias llamadas: cada parte dice qué trae ella y qué traen las otras, para que la IA
    // no ponga en las celdas que ve un dato que va en otras que no ve (la evaluación de la 1ª UPSS en la 3ª).
    const describir = (p, b) => {
      const cs = (this.bloques.get(b) ?? []).filter((c) => p.ids.has(c.id));
      const rango = (lista) => {
        const filas = lista.map((c) => c.fila).filter(Number.isInteger);
        return filas.length ? `filas ${Math.min(...filas)} a ${Math.max(...filas)}` : '';
      };
      const grupos = new Map();
      for (const c of cs) if (c.grupo) grupos.set(`${c.grupo}|${c.grupoCelda ?? ''}`, [...(grupos.get(`${c.grupo}|${c.grupoCelda ?? ''}`) ?? []), c]);
      if (grupos.size) return [...grupos.values()].map((g) => `${g[0].grupo} (${rango(g)})`).join(', ');
      const hoja = cs[0]?.hoja && cs[0].hoja !== this.hoja ? ` de la hoja ${cs[0].hoja}` : '';
      return cs.length ? `${rango(cs)}${hoja}` : '';
    };
    for (const p of out)
      for (const b of p.bloques) {
        const otras = out.filter((q) => q !== p && q.bloques.includes(b)).map((q) => describir(q, b)).filter(Boolean);
        if (otras.length) (p.partido ??= []).push({ bloque: b, aqui: describir(p, b), otras });
      }
    // Tablas de filas numeradas repartidas entre varias partes: qué filas lleva cada una.
    for (const p of out) {
      const ks = new Map();
      for (const id of p.ids) {
        const l = numeradas.deCampo.get(id);
        if (l) ks.set(l.tabla, (ks.get(l.tabla) ?? new Set()).add(l.k));
      }
      for (const [t, set] of ks) if (set.size < t.filas.length) (p.cortadas ??= []).push({ seccion: t.seccion, rotulo: t.rotulo, de: Math.min(...set), a: Math.max(...set), total: t.filas.length });
    }
    return out;
  }

  /**
   * Campos y tablas de los bloques pedidos, agrupados por numeral. Con `parte` (de partes()) solo van
   * sus campos y sus tablas.
   */
  texto(bloques, parte = null) {
    const out = [];
    for (const b of bloques) {
      const lista = (this.bloques.get(String(b)) ?? []).filter((c) => !parte || parte.ids.has(c.id));
      if (!lista.length && !(this.tablasDe.get(String(b))?.length && (!parte || parte.tablas.has(String(b))))) continue;
      let sec = null;
      for (const c of lista) {
        if (c.seccion !== sec) {
          sec = c.seccion;
          const hoja = c.hoja !== this.hoja ? ` (hoja ${c.hoja})` : '';
          out.push(`\n## ${sec} ${this.titulos.get(sec) ?? ''}${hoja}`);
          const notaSec = this.notasNumeral[sec];
          if (notaSec) out.push(`NOTA del numeral ${sec}: ${notaSec}`);
        }
        out.push(this.linea(c));
      }
      if (!parte || parte.tablas.has(String(b))) for (const t of this.tablasDe.get(String(b)) ?? []) out.push('', this.lineaTabla(t));
    }
    return out.join('\n').trim();
  }

  /** ¿Los bloques pedidos incluyen alguna tabla? */
  conTablas(bloques) {
    return bloques.some((b) => (this.tablasDe.get(String(b))?.length ?? 0) > 0);
  }
}
