# Cómo retomar

## 1. Levantar el entorno local (después de reiniciar)

1. Abre **Docker Desktop** y espera a que diga que está corriendo.
2. En una terminal, dentro de `D:\test-nuevoenfoque`:

```bash
npm run collabora:local   # Collabora en Docker
npm start                 # app en http://localhost:5183
```

3. Comprueba: http://localhost:5183/api/health → `{"ok":true,"collabora":true}`
   (Collabora tarda unos 20–30 s en estar listo).

## 2. Direcciones

- Local: http://localhost:5183
- Railway: https://app-production-29235ddb.up.railway.app (siempre encendido; se redespliega con cada push a `main`)

## 3. Mensaje para retomar con Claude

Abre Claude Code en `D:\test-nuevoenfoque` y pega:

> Retomemos el proyecto Nuevo Enfoque. Lee RETOMAR.md y tu memoria. Ya reinicié: levanta el entorno local y comprueba que funcione. Luego seguimos con la decisión pendiente sobre la lentitud (opción 2: servidor en Sudamérica, u opción 3: editor que dibuja en el navegador).

## 4. Dónde lo dejamos

**Hecho:**
- Subida de Excel (.xlsx, .xlsm; .xls y .ods se convierten a .xlsx).
- Edición y coedición en tiempo real con guardado automático.
- Celdas con fórmula bloqueadas siempre.
- Desplegado en Railway (Virginia, Collabora con 4 vCPU / 4 GB).
- Interfaz compacta sin panel lateral, para reducir tráfico.

**Pendiente: decidir cómo resolver la lentitud.**
- La causa es la distancia Perú ↔ EE. UU. multiplicada por la forma de trabajar de Collabora, que dibuja en el servidor. No es la RAM.
- **Rise está en Phoenix, EE. UU.**, así que migrar ahí no lo soluciona.
- Opción 2: un servidor en Sudamérica (São Paulo o Lima).
- Opción 3: cambiar a un editor que dibuje en el navegador, como Google Sheets (por ejemplo Univer). Es un cambio grande.

**Para Rise:** pedir al administrador al menos 2 GB de RAM solo para Collabora (usa ~1.2–1.5 GB con el EBR abierto).

## Plataforma multificha (30/11/2026)
El servicio llenará **varios tipos de ficha** con IA (por ahora solo la FTE EBR). Lo específico de cada ficha vive en
su **plantilla**; el código es genérico. Detalle en `conocimiento/README.md`.

- `conocimiento/catalogo.json`, `fuentes/`, `texto/`: biblioteca de normas compartida por todas las fichas.
- `conocimiento/plantillas/<id>/`: una ficha (`plantilla.json` + `campos.json`, `secciones.json`, `instructivo/`).
  La FTE EBR es `fte-ebr`; se regenera con `python conocimiento/plantillas/fte-ebr/generar.py` (necesita openpyxl)
  y luego se reinicia el servidor.
- Al subir un Excel el servidor reconoce su tipo por los nombres de hoja (`reconocer.hojas`) y lo guarda en el
  archivo (`plantilla`). `PATCH /api/files/:id {"plantilla": "<id>"|null}` lo cambia a mano.
- Backend: `backend/conocimiento/` (buscador BM25, biblioteca, plantilla, registro), `backend/rutas/plantillas.mjs`,
  `backend/ia.mjs` (proveedores + instrucciones de sistema generales; las de cada ficha van en su plantilla.json).
- Rutas: `GET /api/plantillas`, `GET /api/plantillas/:id`, `GET /api/plantillas/:id/secciones/:sec`,
  `POST /api/plantillas/:id/chat` (SSE).
- Frontend (Angular): `core/`, `shared/` (split-pane, icon), `features/editor`, `features/files`,
  `features/ai-assistant` (panel, guide, chat, collabora). El editor divide la pantalla: IA a la izquierda,
  Excel a la derecha, frontera arrastrable.
- Pestaña **Archivos** del asistente: lo que el usuario le pasa a la IA (PDF, imágenes, Excel, Word, texto), por cada
  Excel, en `storage/adjuntos/<idExcel>/`. Word/Excel/presentaciones se pasan a texto con Collabora al subirlos.
  Rutas `GET|POST /api/files/:id/adjuntos`, `GET|DELETE /api/files/:id/adjuntos/:adj` (`backend/adjuntos.mjs`,
  `backend/rutas/adjuntos.mjs`). Con claude-cli la IA los abre con la herramienta Read, limitada a esa carpeta.
- IA con API keys (30/11/2026; ya no se usa la cuenta Claude Pro): `IA_PROVEEDOR=openai` (gpt-6-luna) o `anthropic` (claude-haiku-5-5), keys `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` en `.env` (Railway: variables del servicio app). Ahorro: modelos de $0.10/$0.50 por millón, `IA_ESFUERZO=low`, el documento va primero e igual en las dos llamadas de la extracción (caché), extracción de OpenAI en nivel flex (mitad de precio; si no hay capacidad pasa al normal). Cada llamada anota sus tokens en el log (`[ia] …`). SDK oficiales `openai` y `@anthropic-ai/sdk` (versiones fijas). `claude-cli` sigue disponible solo con `IA_PROVEEDOR=claude-cli`.
  Pendiente: proveedores `anthropic` y `openai` con API key (stubs en `ia.mjs`).
- Pendientes de descarga manual (bloquean bots): R.V.M. 068-2025-MINEDU (gob.pe) y Directiva 001-2019-EF/63.01 consolidada (MEF).
- Más adelante: botones de Visual Basic (macros) de los formatos, cuentas de usuario del servicio.

## Llenado con IA desde archivos (30/11/2026, sin commit)
- Los archivos se suben por el chat (clip, arrastrar o pegar, como en WhatsApp) o por la pestaña Archivos. Todos quedan en Archivos con su estado de análisis.
- El servidor lee cada archivo y extrae datos para la ficha en dos pasos con haiku (`IA_MODELO_EXTRACCION`): 1) elige los numerales relevantes con un catálogo corto; 2) extrae solo esos campos. El resultado se guarda en `<id>.datos.json`, así que cada archivo se analiza una sola vez. Código: `backend/llenado/`.
- La propuesta se arma en código, sin IA (`GET /api/files/:id/llenado`): junta lo de todos los archivos, valida contra listas y reglas numéricas, detecta conflictos entre archivos y omite lo que ya está en la celda. H100 (código de local) va primero porque alimenta los ubigeos y los datos del padrón.
- La IA nunca llena sola: "Revisar y llenar" muestra cada dato con su fuente y su cita; el usuario elige y pulsa el botón. Se escribe con comandos UNO (como si se tecleara; Ctrl+Z deshace).
- Caso de prueba: `pruebas/fte-ebr/caso-tinta/` (I.E. 56042 Tinta). Excel de prueba `?doc=oigQyW9dFZvd54ac`: ya lleno con 229 campos.
- Visor modal de imágenes y PDF (`frontend/.../files/file-preview.*`): se abre desde Archivos y desde las fichas/miniaturas del chat; flechas ← → recorren los archivos, Esc cierra y devuelve el foco. Ctrl+clic o el botón ↗ abre en otra pestaña. Ojo: `styles.css` tiene una clase global `.bar` (barra de progreso), no reutilizar ese nombre en componentes.
- Animación del llenado (`collabora/fill-animation-layer.ts`, estado en `fill/fill-run.ts`): sección propia del canvas de Collabora; los campos en cola laten (onda en el orden de llenado), el que se escribe brilla con un barrido y los escritos dejan un destello que se apaga. Botón "Detener" durante el llenado.
- Registro del llenado: el navegador anota cada celda (hora, texto tecleado), los mensajes de Collabora y los diálogos que abra; al terminar hace `POST /api/files/:id/llenado/registro` y el servidor espera el guardado, relee las celdas y marca las que quedaron distintas o vacías. Queda en `storage/logs/llenado/<idExcel>/<fecha>.json` + una línea en `storage/logs/llenado.log`; también en la consola del navegador (`[llenado]`) y en la del servidor. Prueba: 224 campos en 16 s, 224 verificados.
- Segundo caso de prueba: `pruebas/fte-ebr/generar_caso_quinua.py` → `caso-quinua/` (I.E. 38037 Quinua, local 076047; PDF, Word, Excel, foto JPG y PDF escaneado; conflictos a propósito en LEEME.txt). Excel en blanco en la app: `?doc=rBthfk6ex6viQwSy`. Copia en `Downloads/fichas/documentos-ebr-quinua/`.
- **Anexos (todas las hojas visibles)**: `conocimiento/plantillas/fte-ebr/generar_anexos.py` → `anexos.json` (Anexos 1, 2, 3 y 5; el 4 es solo fórmulas). Hay dos tipos: *campos fijos* (ids `A1!F25`, con su hoja) y *tablas* de filas variables (`A2.edif`, `A2.amb`, `A2.ext`, `A2.prov`, `A2.cont`, `A2.otros`, `A3.det`). La IA devuelve las filas y la propuesta las coloca en las primeras filas libres; las filas ya escritas mantienen su lugar porque se emparejan por la clave de la tabla. La especificación de celdas está escrita a mano en el generador. Rótulos, combinaciones y celdas bloqueadas se leen del formato; las listas x14, que openpyxl no ve, se leen de sus rangos de origen.
- `VERSION_ESQUEMA` (esquema.mjs) sube cuando cambia lo que se extrae. Los archivos analizados con una versión anterior salen en la revisión con un botón "Volver a analizar".
- La verificación del registro espera el guardado pedido al final (`Action_Save_Resp`), no el primero que llega. Antes un autoguardado a mitad del llenado producía falsas "vacías"; las 108 del primer llenado de Quinua lo eran (el archivo tenía las 194). Si algo no coincide, espera un guardado más y vuelve a leer.
- Quinua tiene ahora el doc `08_Anexos_...pdf` (costos unitarios, edificaciones, kits, mobiliario, factores del Anexo 5) y el Excel de anexos trae las hojas Edificaciones, Programa_Arquitectonico y Obras_Exteriores.
- Tercer caso de prueba: `pruebas/fte-ebr/generar_caso_soritor.py` → `caso-soritor/` (I.E.I. N° 310 Soritor, Moyobamba, San Martín; local real 470779, solo inicial). Recorre otras ramas: gobierno nacional (MINEDU/PRONIED), mejoramiento y ampliación con brecha de cobertura, por contrata con consultora (21.3), recursos ordinarios, predio saneado MINEDU, desagüe por pozo percolador, peligros de selva. Formatos: PDF, CSV del SIAGIE, 2 Word, Excel, JPG y PDF escaneado; 3 conflictos en LEEME.txt. Copia en `Downloads/fichas/documentos-ebr-soritor/`.
- Lista de proyectos: http://localhost:5183/ con el botón **Nuevo proyecto** (tipo de ficha + nombre). Copia la ficha en blanco de la plantilla (`"base"` en plantilla.json; la FTE EBR usa `conocimiento/plantillas/fte-ebr/base.xlsx`, el formato oficial del MINEDU), bloquea fórmulas y la abre. El conocimiento, la guía y las instrucciones de la IA no se copian: el proyecto los usa desde su plantilla. Ruta: `POST /api/files` con JSON `{plantilla, nombre}` (la subida sigue siendo multipart en la misma ruta). Subir un Excel propio sigue disponible debajo de la lista.
- Falta: probar en el navegador la miniatura del chat (requiere enviar un archivo nuevo), marcar en la hoja los campos de los anexos (por ahora solo se marcan los de FICHA), usar los datos extraídos en el chat libre y probar con escaneos reales.
- Visor de fuentes (30/11/2026): en la revisión, cada fuente abre una ventanita flotante (arrastrable, redimensionable, solo se cierra con la X) con la página del PDF renderizada con pdf.js (`frontend/.../files/pdf-page-view.ts`) y la cita resaltada, o el .txt/.md con el párrafo resaltado (`text-view.ts`); imágenes se ven sin resaltado; Word/Excel/otros = enlace de descarga con aviso al pasar el mouse (`fill/source-link.ts`). La cita se ubica en `source-match.ts` (tolera tildes, espacios y tablas intercaladas). El visor de Archivos ahora también muestra .txt y .md. Proyecto de prueba "PRUEBA VISOR FUENTES" (zA0fb0Mog3Xr9j7L) = copia de los adjuntos analizados de PROYECTO NUEVO 001. Ojo: styles.css tiene clases globales (.page, .bar, .btn…) que pisan las de los componentes.
- Fechas del 15.2 (30/11/2026): el generador juntaba P:Q y no veía R:S; ahora cada fila tiene 4 campos tipo `fecha` (expediente/ejecución × inicio/término) y las celdas con formato de fecha son tipo `fecha` (H822, I872, N1011; "mayo de 2027" → 01/05/2027). La IA no ve esas 248 celdas: extrae 4 datos virtuales (CRON_INICIO, CRON_EXPEDIENTE, CRON_OBRA, CRON_MOBILIARIO) y `backend/llenado/cronograma.mjs` calcula las fechas por fila según el tipo (col. H) y si tiene costo (col. O): día 1 del primer mes → último día del último mes. En la revisión sale un dato "Cronograma del proyecto" (no se escribe) con un escenario por cada inicio distinto; todas las fechas siguen esa elección. Config en plantilla.json → llenado.cronograma. VERSION_ESQUEMA = 3: hay que volver a analizar los archivos para que extraigan el cronograma.
- Revisión total del mapa de campos (30/11/2026): el generador unía celdas libres contiguas aunque fueran columnas distintas. Ahora: (1) un borde vertical entre dos celdas = campos separados (verificado contra la ficha de ejemplo del MINEDU: 47 casos con un valor distinto por columna); (2) se omiten las columnas ocultas del formato (B y J: 168 campos que nadie ve); (3) el nombre de columna junta todos los niveles del encabezado ("¿Cuál es nivel de vulnerabilidad? · (Bajo, Medio…)"), con "Periodo N" en las columnas numéricas. Resultado: 1841 campos (antes 1051), ninguno cruza bordes. Auditoría: anexos.json no tenía el problema.
- Segunda pasada (01/12/2026): (4) un campo tiene que estar enmarcado (borde o campo vecino en cada lado); se quitaron 38 celdas libres de relleno (filas en blanco entre tablas, filas de "Notas:", a la derecha de cuadros: D114, E126, 327-328, 397, 401-415 sobrantes, 620, 630, 856, 893-897, 912, 1016, 1037, 1043…); (5) una celda sin validación pegada sin borde se une a la de al lado (H948:I948, al MINEDU le faltó la lista en I948); (6) ningún campo termina en la columna oculta J. Resultado: 1802 campos, todos enmarcados. Sin nombre solo quedan C1034 (23.3) y C1040 (23.4), cuadros de texto libre bajo su título. Ojo: los comentarios B2/C2 del 9.2.2/9.2.3 (F421:P421, F428:P428) vienen BLOQUEADOS en el formato del MINEDU con la hoja protegida, así que no se pueden llenar.
- Prueba Soritor con API key (01/12/2026, proyecto "the second" `GfdrB1ZHlMU3HaDt`): corrió con el servidor viejo (sin cronograma ni mapa nuevo). 528/528 verificadas. Correcciones: (1) 4.1 son dos listas independientes (servicios / brechas): notas en plantilla.json para P70/P72; (2) notas del 14.4 (H/I/L/M 614-618) y la regla de extracción permite sumar valores explícitos cuando el campo pide un total; (3) generar.py: el encabezado de un campo no sube más allá del título de su numeral (C1028 se llamaba "NO VIABLE", ahora es el cuadro del 23.2; también F510, C893, C921); los cuadros sin nombre se describen a la IA con el título del numeral; (4) reintento automático ante fallas pasajeras de la IA (5xx, 429, red: a los 15 s y al minuto) en `analizador.mjs`; (5) gasto: cada llamada anota tokens y costo estimado en `storage/logs/ia.jsonl` (tarea extraccion/chat; precios IA_PRECIO_ENTRADA/IA_PRECIO_SALIDA). VERSION_ESQUEMA = 4.
- Para ver la salida del servidor: arrancarlo con `node --env-file-if-exists=.env backend/server.mjs >> storage/logs/servidor-<fecha>.log 2>&1`.
- Segunda prueba (01/12/2026, misma ficha, 9 archivos reanalizados): gasto medido US$ 0.012 (17 llamadas flex, 255k tokens de entrada, 146k de caché, 24k de salida). Bien: P72, 14.4 (1/25/6/25), H822 como fecha, 8.2.4 G285=4. Correcciones: (1) filas de tablas duplicadas (A2.ext "Cerco con portada" vs "Cerco perimétrico… con portada"): propuesta.mjs empareja por parecido de palabras si no hay clave exacta, entre archivos y con lo ya escrito (`parecido()`); (2) el cronograma no se extraía: el índice de bloques menciona el CRONOGRAMA en el bloque 15 y los datos virtuales explican cómo encadenar duraciones; sin meses de mobiliario se usan los de la obra; (3) notas del 6.1 (filas 147-148 solo para otro distrito) y del 16.4 (sin/con proyecto). VERSION_ESQUEMA = 5. En la ficha "the second" quedaron filas duplicadas 615-619 del Anexo 2 y repetidas 147-148 del 6.1: borrarlas a mano o usar ficha nueva.

## Prueba 3 (01/12/2026, proyecto nuevo ZvAH9lCbVDmU-70X)
- Gasto: US$ 0.0215, 22 llamadas (348k tokens de entrada, 99k de caché, 34k de salida). El 07 falló 2 veces con un 500 de OpenAI y se recuperó solo con el reintento automático.
- 783 celdas escritas y verificadas, sin diferencias. Anexos 2 y 3 coinciden con el LEEME (sin duplicados). El 15.2 tiene fechas: expediente jul–dic 2027, obra mar–sep 2028.
- Corregido después: la fecha de inicio de 16.2 (H822) ahora va junto con el cronograma (`cronograma.inicio` en plantilla.json), así que el conflicto julio/agosto se elige una sola vez y las fechas del 15.2 lo siguen. Antes el Excel no aportaba CRON_INICIO y el escenario de agosto no salía. Nota en F161 (7.1): la población afectada son los estudiantes de la I.E., no la población del área de influencia (el usuario había elegido 162). VERSION_ESQUEMA=6.

## Caso 4: Catacaos (secundaria, PDF con imágenes), generado el 01/12/2026
- `pruebas/fte-ebr/generar_caso_catacaos.py` → `caso-catacaos/` (copia en Downloads/fichas/documentos-ebr-catacaos). Lo esperado y los conflictos están en su LEEME.
- Prueba del 01/12 (proyecto qn-S14da6HodASvG): US$ 0.02, 762 celdas. Bien en todo lo que es texto; fallaron las imágenes dentro de PDF con texto, el clasificador (descartó el oficio 07 y el SIAGIE 02), la población (318 ganó por empate) y el DNI (perdió el cero).
- Lo de Soritor (A1 IGV, A5 tasa) NO era falla: la plantilla ya trae 0.18 y 0.08 y la IA leyó lo mismo, así que no hay nada que escribir.

## Arreglos del 01/12 tras Catacaos (VERSION_ESQUEMA = 7)
- Imágenes en PDF con texto: `pdf-texto.mjs` → `imagenesPdf()` saca con pdf.js las imágenes que ocupan ≥ 5 % de la página (y ≥ 200 px), las guarda como `<id>.p<N>-<k>.png` (PNG hecho con zlib, sin dependencias) y `adjuntos.mjs` las anota en `rec.imagenes`. El extractor manda el texto + esas imágenes (con su página). PDF viejos: se sacan al analizarlos. El chat también las recibe.
- Clasificador (extractor.mjs): incluye un bloque si el documento trae aunque sea un valor o datos de los que sale (tablas a sumar, oficios); ante la duda, incluir.
- Conflictos de texto (propuesta.mjs, `respaldo()`): las opciones que dicen el mismo número suman su respaldo (325 en dos frases distintas gana a 318).
- DNI (G1001:G1005): formato `00000000` en base.xlsx (editado el XML; openpyxl borraría validaciones). Solo para proyectos nuevos.
- 15.1: inicial/primaria/secundaria tenían rótulos idénticos y la IA escribió secundaria en el bloque de PRIMARIA (filas 647-651). generar.py ahora antepone "NIVEL PRIMARIA/SECUNDARIA…" y se regeneró campos.json (solo cambió 15.1). Notas en E647 y E661.

## Caso 5: Utco (primaria, sierra, gobierno regional), generado el 01/12/2026
- `pruebas/fte-ebr/generar_caso_utco.py` → `caso-utco/` (copia en Downloads/fichas/documentos-ebr-utco). Local real 104333 (I.E. 82987, Utco, Celendín). Ampliación y mejoramiento, todo por contrata, FTE por consultora, predio MINEDU, DNI con cero, servicios y activos SOLO en imágenes (05), partida escaneada (07), acta de O&M totalmente escaneada (10). LEEME con lo esperado.
- Probado con la IA real antes de entregarlo: 05, 07 y 10 dan sus datos de imagen.

## Prueba del 01/12 (proyecto m4tVvqClmcC16Vxi "EBR-DUCTO") — OJO: se cargaron los archivos de CATACAOS, no los de Utco
- Funcionó: imágenes de PDF (8.2.4 desde la imagen del 05; partida 11098765, oficina y 4,850 m² desde la imagen del 07), 9.2.1 completo, DNI con formato 00000000.
- Falló y se arregló (VERSION_ESQUEMA = 8):
  - 19 celdas del Anexo 2 (filas 80-82) se perdieron porque Collabora abrió un aviso modal de "archivo externo no se pudo cargar". base.xlsx traía 6 vínculos externos a archivos de otra persona: se quitaron (Y678:Y703 de FICHA quedaron como valores fijos; columnas auxiliares fuera del área de impresión) y 42 nombres ocultos rotos.
  - 15.1 vacía y 7.1 sin la fuente del 03: el clasificador no asoció "tamaño" con el bloque 15. Nuevo `llenado.pistas` en plantilla.json (qué trae cada bloque, va en el índice). Probado: el 03 ahora da 7, 14 y 15, y 15.1 cae en el bloque de SECUNDARIA (661-665).
  - Población 318 vs 325 empatados (1 fuente cada uno): desempate por eco (el número que aparece en otros campos de la ficha gana), en `armarPropuesta`.
- El laboratorio (G298/O298) de la imagen del 05 no salió esta vez (en la prueba previa sí): variación de la IA.

## FTE Salud (Puerta de Entrada), 01–02/12/2026
- Plantilla `conocimiento/plantillas/fte-salud/` (hojas B-F + anexos A, ALT2, G, H, I, J; 53 numerales, 1269 campos).
  Caso ficticio: `pruebas/fte-salud/generar_caso_sabogal.py` → `caso-sabogal/` (C.S. José Sabogal, RENIPRESS 00004500).
- Prueba en la app del 02/12 (proyecto `ilOnjph4KKl7jThd` "NUEVA FICHA-SABOGAL"): 646 escritos, 20 "con observación".
  Arreglos (todos genéricos, sirven para cualquier ficha):
  1. **Celdas con formato Texto**: el escritor ponía `'` delante de los códigos con cero ("'00004500") y en una celda
     con formato Texto Calc guarda el apóstrofo como parte del valor (rompe los BUSCARV de RENIPRESS). Ahora el
     servidor lee el formato de cada celda del Excel real (`celdasTexto` en `backend/xlsx-celdas.mjs`) y marca
     `texto: true` en la propuesta; el navegador las teclea sin apóstrofo. Las 20 celdas de esa ficha salen ahora en
     "Reemplazan datos": pulsar Llenar las corrige.
  2. **"Numerales sin datos" falso (32)**: se calculaba cortando el numeral en el primer punto (solo vale en EBR).
     Ahora cada campo conoce su bloque (`esquema.bloqueDe(id)`). `omitir` también se compara por prefijo.
  3. **Tablas de PDF sin columnas**: "Medicina general | X | X" no decía en qué columnas iban las X. `pdf-texto.mjs`
     ahora alinea cada celda bajo su encabezado y deja las vacías ("X |  |  | X") si calzan con los encabezados;
     si no calzan, la fila queda igual (otra tabla). `VERSION_TEXTO_PDF = 2`: los PDF ya subidos se releen solos al
     analizarlos. Revisado en los 33 PDF de prueba: no se pierde ni se agrega texto.
  4. **Pedidos grandes**: con cientos de campos en una respuesta la IA se saltaba datos (población por edad de G1.2/G1.3).
     `Esquema.partes()` reparte en llamadas de ≤120 campos (sin cortar filas), 3 a la vez. Cada llamada reintenta
     sola las fallas pasajeras (`backend/llenado/reintentos.mjs`).
  5. Opciones largas de lista copiadas del índice con "…": se aceptan si solo una opción empieza así.
  6. Nota H2 (grado de seguridad = puntaje 0 / 0.5 / 1 en la columna del nivel) en plantilla.json de Salud.
  VERSION_ESQUEMA = 9: hay que "Volver a analizar" los archivos.
- Resultado con la IA real (7 documentos, US$ 0.027): población 213/213, cartera G2.3 y grado de seguridad H2
  iguales a lo plantado, hoja I con el PMF.

### Caso Bretaña (pruebas/fte-salud/caso-bretana, 02/12/2026)
Extracción e2e: 22 de 23 campos clave bien (US$0.0245). Arreglos genéricos:
- Porcentaje sin signo: si la IA da "-0.42" pero la cita trae "-0,42 %", se guarda -0.0042 (valores.mjs, `validar(campo, valor, cita)`).
- Filas repetidas: si la IA copia una fila para llenar filas sobrantes (G1.3 con 3 vinculados en 5 filas), se descarta
  la copia (extractor.mjs `sinFilasRepetidas`): solo filas de ≥3 celdas, con un identificador escrito y del mismo rótulo
  del formato (no toca matrices de "X" ni ambientes compartidos). Probado sin cambios en las corridas EBR y Sabogal.

### Prueba Bretaña en la app y arreglos (04/12/2026)
- Clic en la celda de un dato (panel de revisión): la hoja centra el campo y lo hace parpadear (collabora/spotlight-layer.ts).
- Correcciones: la IA marca `corrige` si el documento dice que corrige/reemplaza otro (fe de erratas, adenda). En un
  conflicto su opción va primera, marcada, con etiqueta "Corrección"; y se propone aunque la celda tenga el valor viejo.
- Plantilla salud: pista F3 + nota O747 (fecha en palabras), nota E2.4.4.2 (cada costo a la fila más afín; intangibles 561/562).
- Cuadre de totales: plantilla.json → llenado.controles [{id,hoja,celda,nombre,bloque}] (salud U569/W569/Alt2 U111;
  EBR K815). La IA lee el total que declara el documento ("totales"); propuesta.cuadres lo compara con lo que suma la
  ficha (ok / pendiente / distinto). Aviso en revisión y en la pestaña de archivos.
- Pendiente acordado: historial de llenado por ficha (estados, decisiones, valor anterior, deshacer).
