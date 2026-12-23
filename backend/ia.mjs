// Proveedores de IA del asistente (chat y extracción de datos de los archivos). Se elige con IA_PROVEEDOR;
// si no se indica, se usa el que tenga API key (primero OpenAI, luego Anthropic):
//
//   openai      API de OpenAI con OPENAI_API_KEY. Por defecto gpt-6-luna ($0.10 / $0.50 por millón de tokens;
//               la extracción en segundo plano va en el nivel "flex", a mitad de precio).
//   anthropic   API de Anthropic (Claude) con ANTHROPIC_API_KEY. Por defecto claude-haiku-5-5 ($0.10 / $0.50).
//   claude-cli  Claude Code instalado en esta máquina con la cuenta Pro/Max del usuario. Ya no se usa por
//               defecto: solo si se pide explícitamente con IA_PROVEEDOR=claude-cli.
//
// Para gastar lo mínimo: modelos baratos, esfuerzo de razonamiento bajo (IA_ESFUERZO=low), el documento va
// primero y se repite igual en las dos llamadas de la extracción (así la segunda lo lee de la caché, al
// 10 % del precio) y se anota en el log cuántos tokens usa cada llamada.
//
// Cada proveedor expone `responder({ sistema, contexto, mensajes, adjuntos, documento, modelo, segundoPlano, signal })`,
// un generador asíncrono que entrega trozos de texto a medida que llegan:
//   adjuntos     archivos que el usuario le pasó a la IA: [{ nombre, clase, mime, ruta }] (ruta = archivo que se
//                lee: el texto extraído para PDF/Word/Excel, el original para imágenes y PDF escaneados);
//   documento    texto largo que se repite entre llamadas (va primero, para aprovechar la caché);
//   modelo       reemplaza al modelo por defecto en esa llamada;
//   segundoPlano la respuesta puede tardar (extracción): OpenAI usa el nivel flex, más barato.
// `completar(opciones)` es lo mismo pero devuelve el texto completo de una vez.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import Anthropic from '@anthropic-ai/sdk';
import OpenAI from 'openai';

const MAX_SALIDA = 16_000; // tokens de respuesta (la extracción de muchos campos devuelve un JSON largo)

// Ajustes propios de Claude para la extracción (ver Extractor). Las instrucciones, plantillas y validaciones son
// las mismas para todos los proveedores; aquí va solo lo que Claude necesita además. OpenAI no tiene ajustes:
// sus llamadas no cambian.
const AJUSTES_CLAUDE = {
  maxSalida: 64_000, // un Excel grande no cabe en MAX_SALIDA: la respuesta se cortaba y se perdían tablas enteras
  camposPorParte: 60, // con 120 devolvía a medias las partes con muchos datos (no corta cuadros: ver Esquema.partes)
  releerVacias: true, // a veces se salta un numeral que el documento sí trae (el marco lógico, las conclusiones)
  esfuerzo: 'medium', // con 'low' se saltaba cuadros enteros (IA_ESFUERZO_EXTRACCION lo cambia)
  reglas: [
    'La "cita" es la línea o fila del documento donde está escrito el valor, y tiene que contenerlo junto con el rótulo de su fila. No cites el título del cuadro, el encabezado ni una frase general. Si un mismo valor va en varias celdas, repite la cita de su fila en cada una.',
    'Sé exhaustivo: recorre la lista de campos de principio a fin, uno por uno, y compárala con todas las filas y columnas de cada cuadro del documento. Devuelve cada celda que el documento responde, también las cortas (X, Sí/No, una opción de lista, un número suelto). No dejes un cuadro a medias ni resumas varias filas en una.',
    'Un cuadro que el documento da para el proyecto, sin decir que es de una sola alternativa, vale para cada alternativa que la ficha pide: llénalo también en las celdas de la otra. Lo que el documento da para una alternativa va solo en esa.',
    'El rótulo de la fila manda: en una fila que es para algo concreto (una medida de riesgo, un rubro, una etapa) va solo lo que el documento presenta como eso. Que el valor esté en la lista de opciones o se le parezca no basta; si el documento no trae nada para esa fila, déjala vacía.',
  ],
};
const MAX_TEXTO_ADJUNTO = 120_000; // caracteres por archivo en el chat (≈30 000 tokens)

// ---------------------------------------------------------------- armado común (APIs)

/** Cómo va cada adjunto en la API: texto en el mensaje, o imagen / PDF en base64. */
async function piezasDe(adjuntos) {
  const piezas = [];
  for (const a of adjuntos) {
    const ext = path.extname(a.ruta).toLowerCase();
    const mime = ext === '.txt' ? 'text/plain' : a.mime || '';
    if (mime.startsWith('image/')) {
      piezas.push({ tipo: 'imagen', nombre: a.nombre, mime: mime.split(';')[0], base64: (await fsp.readFile(a.ruta)).toString('base64') });
    } else if (ext === '.pdf') {
      piezas.push({ tipo: 'pdf', nombre: a.nombre, base64: (await fsp.readFile(a.ruta)).toString('base64') });
    } else {
      let texto = await fsp.readFile(a.ruta, 'utf8');
      if (texto.length > MAX_TEXTO_ADJUNTO) {
        texto = `${texto.slice(0, MAX_TEXTO_ADJUNTO)}\n[… archivo recortado: solo se envían los primeros ${MAX_TEXTO_ADJUNTO.toLocaleString('es-PE')} caracteres …]`;
      }
      piezas.push({ tipo: 'texto', texto: `<archivo nombre="${a.nombre}">\n${texto}\n</archivo>` });
    }
  }
  return piezas;
}

/**
 * Conversación neutral: `prefijo` (documento y archivos, lo que se repite entre llamadas y se cachea),
 * el historial y el último mensaje (contexto de la guía + pregunta).
 */
async function conversacion({ contexto, mensajes, adjuntos = [], documento }) {
  const prefijo = [];
  if (documento) prefijo.push({ tipo: 'texto', texto: documento });
  if (adjuntos.length) {
    prefijo.push(...(await piezasDe(adjuntos)));
    prefijo.push({
      tipo: 'texto',
      texto: 'Estos son los archivos que adjuntó la persona. Úsalos cuando sirvan para responder. Al citar, usa el nombre del archivo tal como aparece.',
    });
  }
  const ultimo = mensajes[mensajes.length - 1];
  return {
    prefijo,
    historial: mensajes.slice(0, -1),
    final: contexto ? `<contexto>\n${contexto}\n</contexto>\n\n${ultimo.texto}` : ultimo.texto,
  };
}

// Registro de gasto: una línea JSON por llamada en storage/logs/ia.jsonl (lo activa el servidor con
// `registrarUsoEn`). El costo es una estimación con los precios por millón de tokens de IA_PRECIO_ENTRADA /
// IA_PRECIO_SALIDA (por defecto los de gpt-6-luna y claude-haiku-5-5: $0.10 / $0.50); lo leído de la caché
// cuesta el 10 % y el nivel flex la mitad. La cifra exacta está en el panel del proveedor.
let archivoUso = null;
let precios = { entrada: 0.1, salida: 0.5 };

export function registrarUsoEn(ruta, env = {}) {
  archivoUso = ruta;
  fs.mkdirSync(path.dirname(ruta), { recursive: true });
  precios = { entrada: Number(env.IA_PRECIO_ENTRADA) || 0.1, salida: Number(env.IA_PRECIO_SALIDA) || 0.5 };
}

function registrarUso(proveedor, modelo, u, tarea) {
  if (!u) return;
  const cache = u.cache ?? 0;
  const escrita = u.cacheEscrita ?? 0; // Anthropic cobra 1,25 veces lo que se guarda en la caché
  const flex = /flex/.test(modelo) ? 0.5 : 1;
  const usd = (((u.entrada - cache) * precios.entrada + cache * precios.entrada * 0.1 + escrita * precios.entrada * 0.25 + u.salida * precios.salida) / 1e6) * flex;
  console.log(
    `[ia] ${proveedor} ${modelo} (${tarea}): entrada ${u.entrada}${cache ? ` (${cache} de caché)` : ''}, salida ${u.salida} tokens ≈ US$ ${usd.toFixed(5)}`,
  );
  if (archivoUso) {
    const linea = { t: new Date().toISOString(), proveedor, modelo, tarea, entrada: u.entrada, cache, salida: u.salida, usd: +usd.toFixed(6) };
    fsp.appendFile(archivoUso, JSON.stringify(linea) + '\n').catch((e) => console.warn('[ia] no se pudo anotar el uso:', e.message));
  }
}

// ---------------------------------------------------------------- OpenAI

function openaiApi(env) {
  if (!env.OPENAI_API_KEY) throw new Error('Falta OPENAI_API_KEY en .env');
  const cliente = new OpenAI({ apiKey: env.OPENAI_API_KEY, baseURL: env.OPENAI_BASE_URL || undefined, maxRetries: 3 });
  const modelo = env.IA_MODELO || 'gpt-6-luna';
  const esfuerzo = env.IA_ESFUERZO || 'low';
  const flex = env.OPENAI_FLEX !== '0';

  const parte = (p) =>
    p.tipo === 'imagen'
      ? { type: 'image_url', image_url: { url: `data:${p.mime};base64,${p.base64}` } }
      : p.tipo === 'pdf'
        ? { type: 'file', file: { filename: p.nombre, file_data: `data:application/pdf;base64,${p.base64}` } }
        : { type: 'text', text: p.texto };

  return {
    nombre: 'openai',
    modelo,
    modeloExtraccion: env.IA_MODELO_EXTRACCION || modelo,
    adjuntaArchivos: true,
    async *responder({ sistema, contexto, mensajes, adjuntos, documento, modelo: elegido, segundoPlano, esfuerzo: pedido, signal }) {
      const c = await conversacion({ contexto, mensajes, adjuntos, documento });
      const messages = [
        { role: 'system', content: sistema },
        ...(c.prefijo.length ? [{ role: 'user', content: c.prefijo.map(parte) }] : []),
        ...c.historial.map((m) => ({ role: m.rol === 'usuario' ? 'user' : 'assistant', content: m.texto })),
        { role: 'user', content: c.final },
      ];
      const usado = elegido || modelo;
      const cuerpo = {
        model: usado,
        messages,
        stream: true,
        stream_options: { include_usage: true },
        max_completion_tokens: MAX_SALIDA,
        reasoning_effort: pedido || esfuerzo, // `esfuerzo` por llamada: el análisis profundo pide más
        ...(segundoPlano && flex ? { service_tier: 'flex' } : {}),
      };
      // Reintentos antes del primer trozo: flex sin capacidad (429) → nivel normal; modelo que no acepta
      // ese esfuerzo de razonamiento (400) → sin el parámetro.
      let stream;
      for (let intento = 0; ; intento++) {
        try {
          stream = await cliente.chat.completions.create(cuerpo, { signal, timeout: (segundoPlano ? 900 : 180) * 1000 });
          break;
        } catch (e) {
          if (intento < 2 && e instanceof OpenAI.RateLimitError && cuerpo.service_tier === 'flex') delete cuerpo.service_tier;
          else if (intento < 2 && e instanceof OpenAI.BadRequestError && cuerpo.reasoning_effort && /reasoning/i.test(e.message)) delete cuerpo.reasoning_effort;
          else throw e;
        }
      }
      let uso = null;
      for await (const trozo of stream) {
        const t = trozo.choices?.[0]?.delta?.content;
        if (t) yield t;
        if (trozo.usage) uso = trozo.usage;
      }
      if (uso) {
        registrarUso('openai', `${usado}${cuerpo.service_tier ? ' (flex)' : ''}`, {
          entrada: uso.prompt_tokens,
          cache: uso.prompt_tokens_details?.cached_tokens,
          salida: uso.completion_tokens,
        }, segundoPlano ? 'extraccion' : 'chat');
      }
    },
  };
}

// ---------------------------------------------------------------- Anthropic (Claude API)

function anthropicApi(env) {
  if (!env.ANTHROPIC_API_KEY) throw new Error('Falta ANTHROPIC_API_KEY en .env');
  const cliente = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, baseURL: env.ANTHROPIC_BASE_URL || undefined, maxRetries: 3 });
  const modelo = env.IA_MODELO || 'claude-haiku-5-5';
  const esfuerzo = env.IA_ESFUERZO || 'low';

  const bloque = (p) =>
    p.tipo === 'imagen'
      ? { type: 'image', source: { type: 'base64', media_type: p.mime, data: p.base64 } }
      : p.tipo === 'pdf'
        ? { type: 'document', source: { type: 'base64', media_type: 'application/pdf', data: p.base64 }, title: p.nombre }
        : { type: 'text', text: p.texto };

  return {
    nombre: 'anthropic',
    modelo,
    ajustes: { ...AJUSTES_CLAUDE, esfuerzo: env.IA_ESFUERZO_EXTRACCION || AJUSTES_CLAUDE.esfuerzo },
    modeloExtraccion: env.IA_MODELO_EXTRACCION || modelo,
    adjuntaArchivos: true,
    async *responder({ sistema, contexto, mensajes, adjuntos, documento, modelo: elegido, segundoPlano, esfuerzo: pedido, signal }) {
      const c = await conversacion({ contexto, mensajes, adjuntos, documento });
      const prefijo = c.prefijo.map(bloque);
      // Caché del prefijo (documento / archivos): se repite en la segunda llamada de la extracción y en
      // cada pregunta del chat. Si es más corto que el mínimo cacheable, la API simplemente no lo cachea.
      if (prefijo.length) prefijo[prefijo.length - 1].cache_control = { type: 'ephemeral' };
      const messages = [
        ...(prefijo.length ? [{ role: 'user', content: prefijo }] : []),
        ...c.historial.map((m) => ({ role: m.rol === 'usuario' ? 'user' : 'assistant', content: m.texto })),
        { role: 'user', content: c.final },
      ];
      const usado = elegido || modelo;
      const stream = cliente.messages.stream(
        { model: usado, max_tokens: AJUSTES_CLAUDE.maxSalida, system: sistema, output_config: { effort: pedido || esfuerzo }, messages },
        { signal },
      );
      for await (const ev of stream) {
        if (ev.type === 'content_block_delta' && ev.delta.type === 'text_delta') yield ev.delta.text;
      }
      const final = await stream.finalMessage();
      const u = final.usage;
      registrarUso('anthropic', usado, {
        entrada: (u.input_tokens ?? 0) + (u.cache_read_input_tokens ?? 0) + (u.cache_creation_input_tokens ?? 0),
        cache: u.cache_read_input_tokens,
        cacheEscrita: u.cache_creation_input_tokens,
        salida: u.output_tokens,
      }, segundoPlano ? 'extraccion' : 'chat');
      if (final.stop_reason === 'refusal') {
        throw new Error(`Claude no respondió esta consulta${final.stop_details?.explanation ? `: ${final.stop_details.explanation}` : ''}`);
      }
    },
  };
}

// ---------------------------------------------------------------- Claude Code (cuenta Pro; solo si se pide)

function binarioClaude(env) {
  if (env.CLAUDE_BIN) return env.CLAUDE_BIN;
  if (process.platform === 'win32' && env.APPDATA) {
    // claude.cmd de npm solo lanza este .exe; llamarlo directo evita pasar por cmd.exe.
    const exe = path.join(env.APPDATA, 'npm', 'node_modules', '@anthropic-ai', 'claude-code', 'bin', 'claude.exe');
    if (fs.existsSync(exe)) return exe;
  }
  return 'claude';
}

// La conversación va completa en cada llamada (Claude Code no guarda sesión: --no-session-persistence).
// El contexto va por stdin y no como argumento: en Windows la línea de comandos admite ~32 000 caracteres.
function armarPrompt(contexto, mensajes, adjuntos = [], documento = null) {
  const historial = mensajes.slice(0, -1);
  const ultimo = mensajes[mensajes.length - 1];
  const partes = [];
  if (documento) partes.push(documento);
  if (contexto) partes.push(`<contexto>\n${contexto}\n</contexto>`);
  if (adjuntos.length) {
    partes.push(
      '<archivos_adjuntos>\nLa persona adjuntó estos archivos. Ábrelos con la herramienta Read cuando sirvan para responder ' +
        '(lee solo los pertinentes). Al citar, usa siempre el nombre del archivo tal como aparece aquí, nunca la ruta.\n' +
        adjuntos.map((a) => `- "${a.nombre}" (${a.clase}) → se lee en: ${a.ruta}`).join('\n') +
        '\n</archivos_adjuntos>',
    );
  }
  if (historial.length) {
    partes.push(
      '<conversacion_previa>\n' +
        historial.map((m) => `${m.rol === 'usuario' ? 'Usuario' : 'Asistente'}: ${m.texto}`).join('\n\n') +
        '\n</conversacion_previa>',
    );
  }
  partes.push(ultimo.texto);
  return partes.join('\n\n');
}

function claudeCli(env) {
  const bin = binarioClaude(env);
  const modelo = env.IA_MODELO || 'sonnet';
  const limiteMs = (Number(env.IA_TIMEOUT_S) || 180) * 1000;

  return {
    nombre: 'claude-cli',
    modelo,
    modeloExtraccion: env.IA_MODELO_EXTRACCION || 'haiku',
    adjuntaArchivos: false, // abre los archivos con su herramienta Read
    async *responder({ sistema, contexto, mensajes, adjuntos = [], documento, modelo: elegido, signal }) {
      // Con adjuntos, Claude solo puede usar Read y solo dentro de las carpetas de esos archivos.
      const carpetas = [...new Set(adjuntos.map((a) => path.dirname(a.ruta)))];
      const herramientas = carpetas.length ? ['--tools', 'Read', '--allowedTools', 'Read', '--add-dir', ...carpetas] : ['--tools', ''];
      const args = [
        '-p',
        '--model', elegido || modelo,
        ...herramientas,
        '--strict-mcp-config',
        '--setting-sources', '',
        '--no-session-persistence',
        '--output-format', 'stream-json',
        '--include-partial-messages',
        '--verbose',
        '--system-prompt', sistema,
      ];
      const hijo = spawn(bin, args, { stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true, cwd: carpetas[0] });
      const matar = () => hijo.kill();
      signal?.addEventListener('abort', matar, { once: true });
      const reloj = setTimeout(matar, limiteMs);
      let error = '';
      hijo.stderr.on('data', (d) => (error += d));
      const fin = new Promise((resolve) => hijo.on('close', resolve));
      const fallo = new Promise((_, reject) => hijo.on('error', reject));
      hijo.stdin.end(armarPrompt(contexto, mensajes, adjuntos, documento));

      let resto = '';
      let enviado = false;
      let resultado = null;
      try {
        const lector = (async function* () {
          for await (const trozo of hijo.stdout) yield trozo;
        })();
        while (true) {
          const r = await Promise.race([lector.next(), fallo]);
          if (r.done) break;
          resto += r.value;
          let i;
          while ((i = resto.indexOf('\n')) >= 0) {
            const linea = resto.slice(0, i).trim();
            resto = resto.slice(i + 1);
            if (!linea) continue;
            let ev;
            try {
              ev = JSON.parse(linea);
            } catch {
              continue;
            }
            if (ev.type === 'stream_event' && ev.event?.type === 'content_block_delta' && ev.event.delta?.type === 'text_delta') {
              enviado = true;
              yield ev.event.delta.text;
            } else if (ev.type === 'result') {
              resultado = ev;
            }
          }
        }
        await fin;
      } finally {
        clearTimeout(reloj);
        signal?.removeEventListener('abort', matar);
        if (hijo.exitCode === null) hijo.kill();
      }
      if (signal?.aborted) return;
      if (resultado?.is_error || (!enviado && !resultado?.result)) {
        const msg = resultado?.result || error.trim().split('\n').pop() || `Claude Code terminó con código ${hijo.exitCode}`;
        throw new Error(msg);
      }
      // Sin deltas parciales (versiones antiguas): mandar el texto final completo.
      if (!enviado && resultado?.result) yield resultado.result;
    },
  };
}


/** Agrega `completar` a un proveedor: junta todo el texto de `responder`. */
function conCompletar(p) {
  p.completar = async (opciones) => {
    let texto = '';
    for await (const t of p.responder(opciones)) texto += t;
    return texto;
  };
  return p;
}

export function crearProveedor(env) {
  const p = (env.IA_PROVEEDOR || (env.OPENAI_API_KEY ? 'openai' : env.ANTHROPIC_API_KEY ? 'anthropic' : '')).toLowerCase();
  if (!p) throw new Error('IA sin configurar: pon OPENAI_API_KEY o ANTHROPIC_API_KEY en el archivo .env y reinicia.');
  if (p === 'openai') return conCompletar(openaiApi(env));
  if (p === 'anthropic') return conCompletar(anthropicApi(env));
  if (p === 'claude-cli') return conCompletar(claudeCli(env));
  throw new Error(`IA_PROVEEDOR desconocido: ${p} (usa openai o anthropic)`);
}

/**
 * Instrucciones de sistema: las reglas generales de la plataforma más lo propio de cada ficha
 * (`dominio` y `reglas` vienen del plantilla.json de la ficha abierta).
 */
export function instruccionesSistema({ dominio, reglas = [] } = {}) {
  const sobre = dominio ? ` para llenar ${dominio}` : ' para llenar fichas técnicas';
  return [
    `Eres el asistente de la plataforma Nuevo Enfoque${sobre}.`,
    '',
    'Tu trabajo es ayudar a la persona a llenar la ficha a mano, campo por campo: qué debe ir, qué valores se permiten, de dónde sacar el dato, cómo calcularlo y qué norma lo respalda. No llenas la ficha por ella.',
    '',
    'Reglas:',
    '- Básate en el contexto que se te entrega (campo seleccionado, texto literal del instructivo, fragmentos de normas).',
    '- Si el contexto no alcanza para responder, dilo y sugiere qué documento revisar. No inventes valores, códigos ni normas.',
    '- Si un campo tiene lista desplegable, la respuesta debe usar exactamente esos valores.',
    ...reglas.map((r) => `- ${r}`),
    '- Responde en español, breve y práctico, con Markdown: negritas, listas y tablas cuando ayuden.',
  ].join('\n');
}
