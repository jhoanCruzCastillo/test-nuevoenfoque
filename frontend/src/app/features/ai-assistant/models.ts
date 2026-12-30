// Datos de /api/guia/ficha-ebr (generados desde el formato oficial y el instructivo del MINEDU).

export interface Validacion {
  tipo: 'lista' | 'numero' | 'fecha';
  valores?: string[];
  detalle?: string;
  ayuda?: string;
}

export interface Campo {
  id: string;
  /** Hoja del campo: la principal o un anexo. */
  hoja: string;
  celda: string;
  rango: string;
  fila: number; // 1 = fila 1 de Excel
  col: number; // 1 = columna A
  filaFin: number;
  colFin: number;
  seccion: string;
  etiqueta: string;
  columna: string;
  ejemplo: string;
  validacion: Validacion | null;
  predefinido?: boolean;
  /** Celda de una tabla de filas variables de un anexo: su id, la fila (1 = primera) y cómo se llena. */
  tabla?: string;
  filaTabla?: number;
  nota?: string;
}

/** Tabla de filas variables de un anexo, sin expandir (la guía arma un Campo por celda visible). */
export interface TablaGuia {
  hoja: string;
  codigo: string;
  id: string;
  titulo: string;
  seccion: string;
  nota: string;
  filaIni: number;
  filaFin: number;
  /** Filas que la ficha oculta: no se llenan ni se marcan. */
  ocultas: number[];
  columnas: { col: string; colFin: string; nombre: string; validacion: Validacion | null }[];
}

export interface Seccion {
  id: string;
  titulo: string;
  padre: string | null;
}

export interface Documento {
  id: string;
  titulo: string;
  emisor: string;
  norma: string;
  url: string | null;
  uso: string;
  secciones: string[];
}

/** Tipo de ficha (plantilla del backend). */
export interface PlantillaInfo {
  id: string;
  nombre: string;
  nombreCorto: string;
  sector?: string;
  emisor?: string;
  descripcion?: string;
}

export interface Guia extends PlantillaInfo {
  hoja: string; // hoja donde están los campos
  secciones: Seccion[];
  campos: Campo[];
  tablas?: TablaGuia[];
  documentos: Documento[];
  ia: { proveedor: string; modelo: string | null } | null;
}

/** Lo que la IA consultó para responder: un documento de referencia (instructivo, normas, guías) o un archivo del usuario. */
export interface Fuente {
  titulo: string;
  norma: string;
  doc?: string;
  /** Qué parte del documento (p. ej. "numeral 2"). */
  detalle?: string | null;
  pagina?: number | null;
  /** Frase del documento más relacionada con la pregunta: se resalta al abrirlo. */
  cita?: string;
  /** Cómo se ve en la app (null = no se puede ver) y de dónde se carga. */
  vista?: 'pdf' | 'txt' | null;
  url?: string | null;
  /**
   * Id del archivo del usuario, cuando la fuente es uno de los que él subió. En las fichas D1 (ProyectaFácil) son
   * las únicas fuentes que llegan: la biblioteca de la plataforma no se muestra ni se descarga.
   */
  adjunto?: string;
}

export interface Mensaje {
  id: number; // clave local
  rol: 'usuario' | 'asistente';
  texto: string;
  campo?: string; // celda sobre la que se preguntó
  fuentes?: Fuente[];
  error?: boolean;
  adjuntos?: AdjuntoRef[]; // archivos enviados en el mensaje
  tipo?: 'analisis'; // tarjeta con el análisis de los archivos enviados (la arma la app, no la IA)
}

/** Archivo enviado por el chat (id null mientras sube, o si falló). */
export interface AdjuntoRef {
  id: string | null;
  nombre: string;
  clase: Adjunto['clase'];
  error?: string;
}

/** Datos para la ficha extraídos de un adjunto (en segundo plano, una sola vez). */
export interface Analisis {
  estado: 'en-cola' | 'analizando' | 'listo' | 'error' | 'sin-plantilla';
  resumen?: string;
  numerales?: string[];
  campos?: number;
  error?: string;
  ms?: number;
  /** Bloques que no se pudieron leer (falló una llamada a la IA): el análisis quedó incompleto. */
  incompletos?: string[];
  /** Es una ficha conocida: sus datos se leyeron celda por celda, sin IA. */
  exacto?: boolean;
}

/** La ficha técnica o el perfil del que sale un Formato 7A. */
export interface FichaOrigen {
  /** Archivo que la contiene. */
  id: string;
  tipo: 'ficha' | 'perfil';
  nombre: string;
  /** Quién la identificó: la plataforma (proyecto asociado), su propio formato, la IA o la persona. */
  como: 'plataforma' | 'formato' | 'ia' | 'persona';
  /** La ficha asociada se guardó después de llenar este formato. */
  cambio: boolean;
}

/** Archivo que el usuario le pasó a la IA. */
export interface Adjunto {
  id: string;
  nombre: string;
  ext: string;
  tamano: number;
  creado: string;
  clase: 'pdf' | 'imagen' | 'hoja' | 'documento' | 'texto';
  lectura: 'directo' | 'texto'; // la IA lo lee tal cual, o su texto extraído
  estado: 'procesando' | 'listo' | 'error';
  error: string | null;
  origen: 'chat' | 'archivos';
  analisis: Analisis | null;
}

// ---- Llenado de la ficha con los datos de los adjuntos (GET /api/files/:id/llenado)

export interface FuenteDato {
  adjunto: string;
  nombre: string;
  pagina: number | null;
  cita: string;
  nota: string | null;
  /** El archivo dice que corrige o reemplaza datos de otro (fe de erratas, adenda). */
  corrige?: boolean;
  /** Es la ficha o el perfil del que sale este formato. */
  origen?: boolean;
  /** Documento que no es un adjunto (p. ej. una norma de la biblioteca): se carga de aquí y se ve así. */
  url?: string;
  vista?: 'pdf' | 'imagen' | 'md' | 'txt';
}

export interface OpcionDato {
  valor: string | number;
  fuentes: FuenteDato[];
  /** Campo que decide el camino: lo que escribe el formato con esta opción y si termina en un aviso. */
  consecuencia?: { texto: string; avisa: boolean };
}

/** Posición de un campo en su hoja (1 = fila 1 / columna A). */
export interface CeldaGeo {
  fila: number;
  col: number;
  filaFin: number;
  colFin: number;
}

export interface CampoPropuesto extends CeldaGeo {
  id: string;
  /** Hoja donde se escribe: la principal (FICHA) o un anexo. */
  hoja: string;
  celda: string;
  rango: string;
  seccion: string;
  /** Si viene de una tabla de filas variables (ambientes, mobiliario…): su id y la fila (1 = primera). */
  tabla?: string;
  filaTabla?: number;
  nombre: string;
  opciones: OpcionDato[]; // la primera es la que más archivos respaldan
  actual: string | number | null;
  estado: 'nuevo' | 'distinto';
  conflicto: boolean;
  /** Dato de control que no se escribe en una celda (ej. el cronograma del que salen las fechas). */
  virtual?: boolean;
  /** Id del dato de control que decide la opción de esta celda (la opción i sigue al escenario i). */
  sigue?: string;
  /** La celda tiene formato Texto: se teclea tal cual (sin el apóstrofo que conserva los ceros). */
  texto?: boolean;
  /** Alimenta una decisión del formato (el camino de la ficha): se propone y se escribe primero. */
  decide?: boolean;
  /** Fila de tabla a la que le falta un dato con el que el formato calcula (nombres de las columnas): no se marca sola. */
  incompleta?: string[];
}

export interface Propuesta {
  /** Hoja principal. */
  hoja: string;
  /** Todas las hojas que se llenan, en el orden del libro. */
  hojas: string[];
  /** Títulos de los grupos de los anexos (los de la hoja principal salen de la guía). */
  titulos: Record<string, string>;
  archivos: {
    id: string;
    nombre: string;
    estado: Analisis['estado'] | null;
    campos: number;
    /** Se analizó antes de que se mapearan los anexos: volver a analizarlo los llena también. */
    desactualizado?: boolean;
  }[];
  campos: CampoPropuesto[];
  resumen: {
    propuestos: number;
    nuevos: number;
    distintos: number;
    conflictos: number;
    yaIguales: number;
    porHoja?: Record<string, number>;
  };
  /** Numerales sin datos en los archivos, con la celda donde empiezan (para ir a ella). */
  sinDatos: ({ id: string; titulo: string; hoja?: string; celda?: string } & Partial<CeldaGeo>)[];
  avisos?: string[];
  /** Montos que el documento da en % de una base que la ficha aún no tiene: se escriben en una segunda vuelta. */
  esperan?: string[];
  /** Totales que declaran los documentos frente a los que calcula la ficha. */
  cuadres?: Cuadre[];
}

export type Pestana = 'guia' | 'chat' | 'archivos' | 'revision' | 'analisis';

// ---- Revisión del estado de la ficha (GET /api/files/:id/llenado/revision)

/** Lugar de la ficha al que lleva un punto de la revisión. */
export interface LugarRevision extends Partial<CeldaGeo> {
  numeral: string;
  titulo: string;
  hoja: string;
  celda: string;
  rango?: string;
}

/** Numeral con campos de ingreso y ninguno lleno. */
export interface Faltante extends LugarRevision {
  campos?: number;
  tabla?: boolean;
}

/** Error (hay que corregirlo) o aviso (conviene revisarlo). */
export interface Observacion extends LugarRevision {
  nivel: 'error' | 'aviso';
  tipo: 'valor' | 'formula' | 'regla' | 'control' | 'fila';
  regla?: string | null;
  mensaje: string;
  valor?: string | number;
  /** Controles del formato: avisos que provoca esta misma causa (van debajo, plegados). */
  consecuencias?: CeldaMapa[];
  /** Decisiones del formato de las que depende, de la más lejana a la más cercana. */
  decisiones?: CeldaMapa[];
  /** Celdas que llena el usuario de las que depende (las vacías primero: la causa probable). */
  entradas?: EntradaRevision[];
  /** Fórmulas con error: de la causa hasta la celda, paso a paso (`enFicha`: hoja que se ve; `mas`: pasos omitidos). */
  camino?: (CeldaMapa & { enFicha?: boolean; mas?: number })[];
}

/** Celda de ingreso de la que depende un punto de la revisión. */
export interface EntradaRevision extends CeldaMapa {
  nombre: string;
  /** Si es de una tabla: el rótulo de su fila («Aula de madera de inicial»). */
  filaRotulo?: string | null;
  falta?: boolean;
}

/** Una celda del mapa de condiciones con su valor actual. */
export interface CeldaMapa {
  hoja: string;
  celda: string;
  fila?: number;
  col?: number;
  valor: string | number | null;
}

/** Cadena de decisiones del formato (I6 «PROYECTO DE INVERSIÓN» según C6 → N6 → F23…). */
export interface DecisionFicha extends CeldaMapa {
  numeral: string;
  titulo: string;
  opciones: string[];
  avisa: boolean;
  entradas: (CeldaMapa & { nombre: string })[];
  cadena: (CeldaMapa & { nivel: number; avisa: boolean })[];
}

/** Celda del formato que mueve un campo, con su rótulo y valor actual. */
export interface CeldaImpacto extends CeldaMapa {
  rotulo: string;
  avisa: boolean;
}

/** Qué mueve un campo (GET /api/files/:id/llenado/impacto): ver backend/llenado/impacto.mjs. */
export interface Impacto {
  hoja: string;
  celda: string;
  /** Valor guardado del campo. */
  valor: string | number | null;
  /** Alimenta una decisión del formato (cambia el camino de la ficha). */
  decide: boolean;
  /** Decisiones que dependen del campo y lo que habilitan, de la más cercana a la más lejana. */
  cadena: (CeldaImpacto & { nivel: number; faltan: { hoja: string; celda: string; nombre: string }[] })[];
  /** Controles del formato que el campo mueve. */
  controles: CeldaImpacto[];
  /** Campo de lista: opciones agrupadas por lo que provocan; `resultados` va en el orden de `cadena`. */
  escenarios:
    | {
        opciones: string[];
        actual: boolean;
        resultados: (string | number | boolean | null)[];
        /** Qué resultados son avisos del formato («NO PROCEDE…»), en el mismo orden. */
        avisan: boolean[];
      }[]
    | null;
  nota: string | null;
}

export interface Revision {
  generado: string;
  resumen: { faltan: number; errores: number; avisos: number; campos: number; llenos: number };
  faltan: Faltante[];
  errores: Observacion[];
  /** Cadenas de decisiones del formato con su valor actual (ver backend/llenado/mapa.mjs). */
  decisiones?: DecisionFicha[];
  /** Por numeral principal (o anexo): cuántos de sus subnumerales exigidos tienen datos. */
  avance: { id: string; hoja: string; titulo: string; total: number; llenos: number }[];
}

/**
 * Cuadre de un total: lo que dice el documento frente a lo que suma la ficha.
 *   ok: coinciden · pendiente: faltan llenar datos de ese numeral · distinto: no cuadra y no hay nada pendiente.
 */
export interface Cuadre {
  id: string;
  nombre: string;
  hoja: string;
  celda: string;
  bloque: string;
  documento: number;
  ficha: number | null;
  opciones: OpcionDato[];
  pendientes: number;
  estado: 'ok' | 'pendiente' | 'distinto';
}

// ---- Corrección asistida de la revisión

/** Resultado de POST /api/files/:id/llenado/buscar (búsqueda dirigida en los archivos). */
export interface Busqueda {
  bloques: string[];
  archivos: number;
  datos: number;
  filas: number;
  conDatos: string[];
  fallas: string[];
  /**
   * Qué quedó por llenar tras la búsqueda, según la propuesta de llenado (lo que la IA leyó puede estar ya
   * escrito en la ficha): ver backend/llenado/hallazgos.mjs.
   */
  pendientes?: {
    /** Datos por llenar del punto que se buscó. */
    punto: number;
    /** Datos por llenar que la búsqueda trajo para otros lugares de la ficha. */
    otros: number;
    nuevos: number;
    distintos: number;
    /** Grupos de la pantalla de llenado donde están (primero los del punto). */
    secciones: string[];
    /** Campos que la búsqueda leyó y la ficha ya tiene con ese valor. */
    yaEscritos: number;
  };
}

type LugarEfecto = { hoja: string; celda: string; rotulo: string };

/** Qué provoca un cambio, calculado con las fórmulas de la ficha (backend/llenado/impacto.mjs: efectos). */
export interface Efecto {
  /** Controles que dejan de avisar. */
  arregla: LugarEfecto[];
  /** Controles que hoy cuadran y pasarían a avisar. */
  rompe: LugarEfecto[];
  /** Decisiones del formato que cambian de valor. */
  cambia: (LugarEfecto & { despues: string | number | boolean | null })[];
  /** Alguna fórmula no se pudo calcular: no se afirma nada. */
  dudoso: boolean;
}

/** Ajuste propuesto para un control del formato (GET /api/files/:id/llenado/ajuste). */
export type Ajuste =
  | { tipo: 'directo'; hoja: string; celda: string; nombre: string; actual: string | number | null; valor: number; motivo: string; efecto?: Efecto }
  | {
      tipo: 'probar';
      control: { hoja: string; celda: string; alerta: string | number | null };
      diferencia: number;
      candidatos: { hoja: string; celda: string; nombre: string; actual: number; pruebas: number[] }[];
      motivo: string;
    }
  | { tipo: 'ninguno'; motivo: string; diagnostico?: Diagnostico; pendientes?: Pendiente[] };

/**
 * Por qué no cuadra un control que ningún dato arregla (backend/llenado/diagnostico.mjs): el monto que un
 * lado suma y el otro no, lo que ya cuadra entre sí y un texto para justificarlo.
 */
export interface Diagnostico {
  terminos: { hoja: string; celda: string; rotulo: string; valor: number }[];
  lado: 'izq' | 'der';
  cuadran: { hoja: string; celda: string; rotulo: string; valor: number; control: string | null }[][];
  /** Celdas que llena el usuario de las que sale ese monto. */
  ingresos: { hoja: string; celda: string; nombre: string; valor: number }[];
  /** Con esos montos en 0 el control cuadra (según las fórmulas de la ficha). */
  comprobado: boolean;
  rompe: { hoja: string; celda: string; rotulo: string }[];
  justificacion: { hoja: string; celda: string; nombre: string; actual: string | number | null; texto: string } | null;
}

/** Celdas vacías de las que depende un control (agrupadas por su rótulo). */
export interface Pendiente {
  hoja: string;
  nombre: string;
  celdas: string[];
}

/** Propuesta de la IA para un control (POST /api/files/:id/llenado/ajuste-ia). */
export interface AjusteIA {
  explicacion: string;
  propuestas: { hoja: string; celda: string; nombre: string; actual: string | number | null; valor: string | number; razon: string; efecto?: Efecto }[];
  /** Efecto de aplicar todas las propuestas juntas (si son varias). */
  conjunto?: Efecto;
}

/** Estado de una acción de corrección (buscar, ajustar o proponer con IA) de un punto de la revisión. */
export interface Arreglo {
  estado: 'trabajando' | 'listo' | 'error';
  texto: string;
  /** Ajuste calculado listo para aplicar. */
  ajuste?: Extract<Ajuste, { tipo: 'directo' | 'probar' }>;
  /** La búsqueda dejó datos por llenar: en qué pestaña y en qué grupos del llenado están. */
  llenado?: { filtro: 'todos' | 'nuevos' | 'reemplazos'; secciones: string[] };
  /** Propuesta de la IA, con las celdas ya aplicadas. */
  ia?: AjusteIA;
  aplicadas?: string[];
  /** Ningún dato lo arregla: por qué, y si ya se escribió la justificación. */
  diagnostico?: Diagnostico;
  justificada?: boolean;
  /** Faltan datos: celdas vacías de las que depende. */
  pendientes?: Pendiente[];
}

export type AccionArreglo = 'buscar' | 'ajustar' | 'ia';

// ---- Análisis de la ficha (GET/POST /api/files/:id/llenado/analisis): ver backend/llenado/analisis.mjs

/** Guía de la IA para resolver una observación, hecha con el instructivo, los documentos y los archivos. */
export interface GuiaAnalisis {
  resumen: string;
  pasos: string[];
  /** Dónde se consigue el dato si no está en la ficha ni en los archivos. */
  fuente: string;
  /** Documentos de la biblioteca que se le dieron a la IA (se pueden abrir). */
  fuentes: Fuente[];
}

/**
 * Algo que hay que resolver en la ficha. Las de la revisión (falta, error, aviso) traen además sus campos
 * (entradas, decisiones, tipo…) y usan sus mismas correcciones.
 *   archivo: un archivo no se pudo leer o analizar · falta: numeral sin llenar · error / aviso: de la revisión
 *   cuadre: un total no cuadra con el documento · distinto: la ficha y un archivo dicen cosas distintas
 */
export interface PuntoAnalisis extends LugarRevision, Partial<Pick<Observacion, 'tipo' | 'entradas' | 'decisiones' | 'consecuencias' | 'camino'>> {
  id: string;
  clase: 'archivo' | 'falta' | 'error' | 'aviso' | 'cuadre' | 'distinto' | 'alcance' | 'hallazgo';
  mensaje: string;
  /** Cambia si cambia lo que dice la observación (para guardar una decisión sobre ella). */
  firma: string;
  /** Orden en que conviene resolverla (1 = primero) y las que conviene resolver antes. */
  paso: number;
  antes: string[];
  /** Datos de los archivos listos para llenar en este punto, según la propuesta de llenado. */
  enArchivos?: { datos: number; nuevos: number; distintos: number; secciones: string[] };
  guia: GuiaAnalisis | null;
  /** La observación cambió desde que la IA escribió la guía. */
  guiaAnterior: boolean;
  /** Ajuste calculado con las fórmulas (controles del formato). */
  ajuste: Ajuste | null;
  /** El usuario decidió dejar la ficha como está. */
  descartada: boolean;
  /** falta: todos sus campos tienen el valor que trae el formato (no están vacíos): está por confirmar. */
  porConfirmar?: boolean;
  /** El usuario la marcó como solucionada: sale de las pendientes y va a «Corregidos» (no se comprueba). */
  marcada: boolean;
  /**
   * hallazgo: lo encontró la IA en el análisis profundo (qué hacer y de dónde sale), con las celdas de la
   * ficha y los archivos del usuario que cita (comprobados: existen), para ir a ellos con un clic.
   */
  hallazgo?: {
    accion: string;
    fuente: string;
    celdas?: ({ hoja: string; celda: string; principal: boolean; rango?: string } & Partial<CeldaGeo>)[];
    archivos?: FuenteDato[];
  };
  /** archivo: id del adjunto · distinto: id del campo propuesto · cuadre: de dónde sale el total. */
  archivo?: string;
  campo?: string;
  fuente?: FuenteDato | null;
  campos?: number;
  tabla?: boolean;
  /** alcance: lo que hay que escribir en la ficha para que concuerde con el proyecto, y de dónde sale. */
  accion?: { tipo: 'quitar' | 'marcar'; hoja: string; celda: string; valor: string };
  alcance?: { opcion: string; archivo: string | null; adjunto: string | null; cita: string; motivo: string };
  /** No aplica al proyecto según su alcance (análisis profundo): no cuenta como pendiente. */
  fueraDeAlcance?: { opcion: string; motivo: string; por: string | null } | null;
  /** La IA sugiere (análisis profundo) que no aplica al proyecto: decide el usuario. */
  noAplica?: { motivo: string; fuente: string } | null;
}

export interface OpcionAlcance {
  id: string;
  nombre: string;
  atiende: 'si' | 'no' | 'sin-datos';
  archivo: string | null;
  adjunto: string | null;
  cita: string;
  motivo: string;
}

export interface VeredictoFicha {
  estado: 'lista' | 'casi' | 'no-lista';
  titulo: string;
  resumen: string;
  bloqueantes: { id: string | null; numeral: string; motivo: string }[];
  hallazgos: { numeral: string; titulo: string; detalle: string; accion: string; fuente: string }[];
  recomendaciones: string[];
  fuentes: Fuente[];
  duras: number;
  /** Observaciones que el usuario había apartado (marcadas solucionadas) cuando se dio este veredicto. */
  apartadas?: number;
}

/** Último análisis profundo: el alcance del proyecto y el veredicto de la IA. */
export interface AnalisisProfundo {
  generado: string | null;
  alcance: { id: string; numeral: string; resumen: string; opciones: OpcionAlcance[] }[];
  veredicto: VeredictoFicha | null;
  /** false: la ficha cambió desde el veredicto (otras observaciones pendientes). */
  vigente: boolean;
  archivosCambiaron: boolean;
  error: string | null;
}

export interface AnalisisFicha {
  estado: 'nunca' | 'analizando' | 'listo';
  progreso?: { paso: string; hechos: number; total: number };
  modo?: 'rapido' | 'profundo';
  error?: string;
  /** Cuándo se hizo el último análisis completo (con IA) y cuándo se comprobó la ficha. */
  generado: string | null;
  revisado: string;
  ia: boolean;
  observaciones: PuntoAnalisis[];
  /** Estuvieron en algún análisis y ya no están: se corrigieron en la ficha (comprobado). */
  resueltas: { id: string; clase: PuntoAnalisis['clase']; numeral: string; titulo: string; mensaje: string; fecha?: string }[];
  resumen: { pendientes: number; descartadas: number; marcadas?: number; fueraDeAlcance?: number; sinGuia: number; nuevos: number; archivos: number; campos: number; llenos: number };
  profundo?: AnalisisProfundo | null;
  /** Solo en un Formato 7A: la ficha de la que sale y cuánto coincide con ella. */
  origen?: { tipo: 'ficha' | 'perfil'; nombre: string; datos: number; iguales: number; distintos: number; porLlenar: number };
}
