// Fichas D1: solo se citan y se entregan los archivos del usuario (backend/conocimiento/propios.mjs).
//   node pruebas/unidad/propios.mjs
import { REGLAS_SOLO_PROPIOS, archivosCitados, sinBiblioteca } from '../../backend/conocimiento/propios.mjs';

let ok = 0;
let mal = 0;
const igual = (nombre, a, b) => {
  const bien = JSON.stringify(a) === JSON.stringify(b);
  bien ? ok++ : mal++;
  console.log(`  ${bien ? 'ok ' : 'MAL'} ${nombre}${bien ? '' : `\n      obtenido: ${JSON.stringify(a)}\n      esperado: ${JSON.stringify(b)}`}`);
};

const archivos = [
  { id: 'a1', nombre: '01_Resumen_Ejecutivo_FTE_Camino_Vecinal.pdf' },
  { id: 'a2', nombre: '02_Estudio_de_Tráfico.xlsx' },
  { id: 'a1', nombre: '01_Resumen_Ejecutivo_FTE_Camino_Vecinal.pdf (imagen de la página 2)' },
  { id: 'a3', nombre: 'acta.pdf' },
];
igual(
  'cita los archivos del usuario que la respuesta nombra, en su orden',
  archivosCitados('El IMD sale de **02_Estudio_de_Trafico.xlsx** y la población del `01_Resumen_Ejecutivo_FTE_Camino_Vecinal.pdf`.', archivos),
  [
    { adjunto: 'a2', titulo: '02_Estudio_de_Tráfico.xlsx', norma: '' },
    { adjunto: 'a1', titulo: '01_Resumen_Ejecutivo_FTE_Camino_Vecinal.pdf', norma: '' },
  ],
);
igual('también sin la extensión', archivosCitados('Según el 01 Resumen Ejecutivo FTE Camino Vecinal, son 14.2 km.', archivos).map((f) => f.adjunto), ['a1']);
igual('un nombre corto solo cuenta completo, con su extensión', archivosCitados('Revisa el acta de concejo.', archivos), []);
igual('con su extensión sí', archivosCitados('Está en acta.pdf.', archivos).map((f) => f.adjunto), ['a3']);
igual('si no nombra ninguno, no hay fuentes', archivosCitados('El instructivo pide el nombre completo del responsable.', archivos), []);
igual('sin archivos no falla', archivosCitados('texto', undefined), []);

const analisis = {
  estado: 'listo',
  observaciones: [
    { id: 'o1', guia: { resumen: 'r', pasos: ['p'], fuente: 'Padrón', fuentes: [{ titulo: 'Instructivo', url: '/api/plantillas/x/documentos/d1' }] } },
    { id: 'o2', guia: null },
    { id: 'o3', hallazgo: { archivos: [{ adjunto: 'a1', nombre: 'mío.pdf' }] } },
  ],
  profundo: { veredicto: { estado: 'casi', fuentes: [{ titulo: 'Directiva' }] }, alcance: [{ archivo: 'mío.pdf' }] },
};
const limpio = sinBiblioteca(analisis);
igual('las guías quedan sin documentos de la biblioteca', limpio.observaciones[0].guia, { resumen: 'r', pasos: ['p'], fuente: 'Padrón', fuentes: [] });
igual('el veredicto también', limpio.profundo.veredicto.fuentes, []);
igual('los archivos del usuario se conservan', [limpio.observaciones[2].hallazgo.archivos.length, limpio.profundo.alcance[0].archivo], [1, 'mío.pdf']);
igual('no cambia el análisis guardado', analisis.observaciones[0].guia.fuentes.length, 1);
igual('no hay enlaces a la biblioteca en lo que se entrega', /\/documentos\//.test(JSON.stringify(limpio)), false);
igual('las reglas del chat piden citar solo archivos del usuario', /archivos que subió el usuario/.test(REGLAS_SOLO_PROPIOS) && /no ofrezcas abrirlos/.test(REGLAS_SOLO_PROPIOS), true);

console.log(`\n${ok}/${ok + mal}`);
if (mal) process.exitCode = 1;
