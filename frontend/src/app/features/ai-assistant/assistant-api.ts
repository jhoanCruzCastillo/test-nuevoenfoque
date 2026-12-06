// URLs del asistente en el backend. Todo cuelga del tipo de ficha (plantilla) abierto.
const base = (plantilla: string) => `/api/plantillas/${encodeURIComponent(plantilla)}`;

export const assistantApi = {
  guide: (plantilla: string) => base(plantilla),
  section: (plantilla: string, seccion: string) =>
    `${base(plantilla)}/secciones/${encodeURIComponent(seccion)}`,
  chat: (plantilla: string) => `${base(plantilla)}/chat`,
};
