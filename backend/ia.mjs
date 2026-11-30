// Proveedores de IA para el chat del asistente. Se elige con IA_PROVEEDOR:
//
//   claude-cli  (por defecto) usa Claude Code instalado en esta máquina, con la sesión de la cuenta
//               Claude Pro/Max del usuario (`claude login`). No necesita API key, pero:
//               - solo funciona donde Claude Code está instalado y con sesión iniciada (uso local);
//               - consume el límite de uso de esa suscripción.
//   anthropic   API de Anthropic con ANTHROPIC_API_KEY (pendiente).
//   openai      API de OpenAI con OPENAI_API_KEY (pendiente).
//
// Cada proveedor expone `responder({ sistema, contexto, mensajes, signal })`, un generador asíncrono que va
// entregando trozos de texto a medida que llegan.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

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
function armarPrompt(contexto, mensajes) {
  const historial = mensajes.slice(0, -1);
  const ultimo = mensajes[mensajes.length - 1];
  const partes = [];
  if (contexto) partes.push(`<contexto>\n${contexto}\n</contexto>`);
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
    async *responder({ sistema, contexto, mensajes, signal }) {
      const args = [
        '-p',
        '--model', modelo,
        '--tools', '',
        '--strict-mcp-config',
        '--setting-sources', '',
        '--no-session-persistence',
        '--output-format', 'stream-json',
        '--include-partial-messages',
        '--verbose',
        '--system-prompt', sistema,
      ];
      const hijo = spawn(bin, args, { stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true });
      const matar = () => hijo.kill();
      signal?.addEventListener('abort', matar, { once: true });
      const reloj = setTimeout(matar, limiteMs);
      let error = '';
      hijo.stderr.on('data', (d) => (error += d));
      const fin = new Promise((resolve) => hijo.on('close', resolve));
      const fallo = new Promise((_, reject) => hijo.on('error', reject));
      hijo.stdin.end(armarPrompt(contexto, mensajes));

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

function pendiente(nombre, variable) {
  return {
    nombre,
    modelo: null,
    async *responder() {
      throw new Error(`El proveedor "${nombre}" todavía no está implementado. Configura ${variable} y su integración, o usa IA_PROVEEDOR=claude-cli.`);
    },
  };
}

export function crearProveedor(env) {
  const p = (env.IA_PROVEEDOR || 'claude-cli').toLowerCase();
  if (p === 'claude-cli') return claudeCli(env);
  if (p === 'anthropic') return pendiente('anthropic', 'ANTHROPIC_API_KEY');
  if (p === 'openai') return pendiente('openai', 'OPENAI_API_KEY');
  throw new Error(`IA_PROVEEDOR desconocido: ${p}`);
}

export const SISTEMA = `Eres el asistente de la plataforma Nuevo Enfoque para llenar la Ficha Técnica Estándar (FTE) de proyectos de inversión de Educación Básica Regular (EBR) del MINEDU, en el marco de Invierte.pe (Perú).

Tu trabajo es ayudar a la persona a llenar la ficha a mano, campo por campo: qué debe ir, qué valores se permiten, de dónde sacar el dato, cómo calcularlo y qué norma lo respalda. No llenas la ficha por ella.

Reglas:
- Básate en el contexto que se te entrega (campo seleccionado, texto literal del instructivo, fragmentos de normas). Cita el numeral del instructivo o la norma de donde sale cada indicación (por ejemplo: "Instructivo, numeral 4.2" o "R.M. N° 387-2026-MINEDU").
- Si el contexto no alcanza para responder, dilo y sugiere qué documento revisar. No inventes valores, códigos ni normas.
- Si un campo tiene lista desplegable, la respuesta debe usar exactamente esos valores.
- Ten en cuenta que el instructivo cita normas que ya cambiaron: el Reglamento del D. Leg. 1252 vigente es el D.S. N° 140-2026-EF (antes D.S. 284-2018-EF) y los indicadores de brecha vigentes son los de la R.M. N° 387-2026-MINEDU (antes R.M. 417-2023 y 312-2025-MINEDU). Avísalo cuando sea pertinente.
- Responde en español, breve y práctico, con Markdown: negritas, listas y tablas cuando ayuden.`;
