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

export interface Fuente {
  titulo: string;
  norma: string;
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
  sinDatos: { id: string; titulo: string }[];
  avisos?: string[];
  /** Totales que declaran los documentos frente a los que calcula la ficha. */
  cuadres?: Cuadre[];
}

export type Pestana = 'guia' | 'chat' | 'archivos';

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
