// Datos de /api/guia/ficha-ebr (generados desde el formato oficial y el instructivo del MINEDU).

export interface Validacion {
  tipo: 'lista' | 'numero' | 'fecha';
  valores?: string[];
  detalle?: string;
  ayuda?: string;
}

export interface Campo {
  id: string;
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
  documentos: Documento[];
  ia: { proveedor: string; modelo: string | null } | null;
}

/** Documento de referencia que la IA consultó para responder (instructivo, normas, guías). */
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
  /** Documento que no es un adjunto (p. ej. una norma de la biblioteca): se carga de aquí y se ve así. */
  url?: string;
  vista?: 'pdf' | 'imagen' | 'md' | 'txt';
}

export interface OpcionDato {
  valor: string | number;
  fuentes: FuenteDato[];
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
  /** Totales que declaran los documentos frente a los que calcula la ficha. */
  cuadres?: Cuadre[];
}

export type Pestana = 'guia' | 'chat' | 'archivos' | 'revision';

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
  tipo: 'valor' | 'formula' | 'regla' | 'control';
  regla?: string | null;
  mensaje: string;
  valor?: string | number;
  /** Controles del formato: avisos que provoca esta misma causa (van debajo, plegados). */
  consecuencias?: CeldaMapa[];
  /** Decisiones del formato de las que depende, de la más lejana a la más cercana. */
  decisiones?: CeldaMapa[];
  /** Celdas que llena el usuario y que mueven este control. */
  entradas?: (CeldaMapa & { nombre: string })[];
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
}

/** Ajuste propuesto para un control del formato (GET /api/files/:id/llenado/ajuste). */
export type Ajuste =
  | { tipo: 'directo'; hoja: string; celda: string; nombre: string; actual: string | number | null; valor: number; motivo: string }
  | {
      tipo: 'probar';
      control: { hoja: string; celda: string; alerta: string | number | null };
      diferencia: number;
      candidatos: { hoja: string; celda: string; nombre: string; actual: number; pruebas: number[] }[];
      motivo: string;
    }
  | { tipo: 'ninguno'; motivo: string };

/** Propuesta de la IA para un control (POST /api/files/:id/llenado/ajuste-ia). */
export interface AjusteIA {
  explicacion: string;
  propuestas: { hoja: string; celda: string; nombre: string; actual: string | number | null; valor: string | number; razon: string }[];
}

/** Estado de una acción de corrección (buscar, ajustar o proponer con IA) de un punto de la revisión. */
export interface Arreglo {
  estado: 'trabajando' | 'listo' | 'error';
  texto: string;
  /** Ajuste calculado listo para aplicar. */
  ajuste?: Extract<Ajuste, { tipo: 'directo' | 'probar' }>;
  /** La búsqueda trajo datos: se pueden ver en el llenado. */
  verLlenado?: boolean;
  /** Propuesta de la IA, con las celdas ya aplicadas. */
  ia?: AjusteIA;
  aplicadas?: string[];
}

export type AccionArreglo = 'buscar' | 'ajustar' | 'ia';
