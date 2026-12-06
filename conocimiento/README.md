# Base de conocimiento

Todo lo que la plataforma sabe sobre las fichas que ayuda a llenar.

```
conocimiento/
  catalogo.json      biblioteca compartida: documentos normativos (qué es cada uno, para qué numerales sirve)
  fuentes/           copias originales (PDF, Excel, Word). No se despliegan: solo sirven para regenerar.
  texto/             texto extraído de cada documento (lo que usa el buscador de la IA)
  herramientas/      scripts para extraer texto de los documentos
  plantillas/
    <id>/            un tipo de ficha
      plantilla.json manifiesto: nombre, cómo reconocer el Excel, datos, documentos, reglas para la IA
      generar.py     regenera campos.json, secciones.json e instructivo/ desde el formato oficial
      campos.json    cada campo a llenar: celda(s), etiqueta, numeral, valores permitidos
      secciones.json numerales de la ficha y filas que ocupan
      instructivo/   texto literal del instructivo por numeral (Markdown)
```

## Agregar un tipo de ficha nuevo

1. Copia el formato oficial y su instructivo en `fuentes/` y su texto en `texto/`; regístralos en `catalogo.json`.
2. Crea `plantillas/<id>/plantilla.json` (usa `fte-ebr` como modelo):
   - `reconocer.hojas`: nombres de hojas que deben existir para que un Excel subido se reconozca como esta ficha.
   - `hojaPrincipal`: hoja donde se marcan los campos.
   - `documentos`: `"*"` (toda la biblioteca) o una lista de ids de `catalogo.json`.
   - `asistente.dominio` y `asistente.reglas`: lo que la IA debe saber de esta ficha en particular.
3. Escribe `plantillas/<id>/generar.py` para producir `campos.json`, `secciones.json` e `instructivo/`.
4. Reinicia el servidor: las plantillas se cargan al arrancar. Los Excel ya subidos se vuelven a reconocer solos.

## Regenerar la FTE EBR

```bash
python conocimiento/plantillas/fte-ebr/generar.py   # requiere openpyxl
```
