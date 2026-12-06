import { Marked } from 'marked';

// Markdown con el estilo de GitHub: tablas, **negritas**, `código`, bloques ``` ```, listas, citas…
// El HTML resultante se muestra con [innerHTML], que Angular limpia (quita scripts y atributos
// peligrosos), así que el texto que venga de la IA no puede inyectar código en la página.
const md = new Marked({ gfm: true, breaks: true, async: false });

// Los enlaces se abren en otra pestaña para no sacar al usuario del editor.
md.use({
  renderer: {
    link({ href, title, tokens }) {
      const text = this.parser.parseInline(tokens);
      const t = title ? ` title="${title}"` : '';
      return `<a href="${href}"${t} target="_blank" rel="noopener noreferrer">${text}</a>`;
    },
  },
});

export function markdown(src: string): string {
  return md.parse(src) as string;
}
