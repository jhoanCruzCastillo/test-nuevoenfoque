// Pasa la revisión de la plataforma (backend/llenado/revision.mjs) a fichas ya llenas del Formato N° 05-A. Sin IA.
// Uso: node pruebas/fmt-5a/revisar.mjs <ficha.xlsx> …   → JSON { archivo: { faltan: [numeral…], errores: [{ id, nivel, celda, mensaje }…] } }
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Registro } from '../../backend/conocimiento/registro.mjs';
import { esquemaListo } from '../../backend/llenado/tipos.mjs';
import { revisarFicha } from '../../backend/llenado/revision.mjs';

const registro = Registro.cargar(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../conocimiento'));
const plantilla = registro.get('fmt-5a');
const esquema = await esquemaListo(plantilla);
const out = {};
for (const ruta of process.argv.slice(2)) {
  const r = await revisarFicha({ plantilla, esquema, ruta });
  out[path.basename(ruta)] = { faltan: r.faltan.map((x) => x.numeral), errores: r.errores.map((x) => ({ id: x.regla ?? x.tipo, nivel: x.nivel, celda: x.celda, mensaje: x.mensaje })) };
}
console.log(JSON.stringify(out));
