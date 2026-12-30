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

- Local: http://localhost:5183 (sin código de acceso: `ACCESS_CODE` vacío en `.env`)
- Railway: https://app-production-29235ddb.up.railway.app (siempre encendido; se redespliega con cada push a `main`).
  **Ojo:** corre el commit `809e455` (mapa de condiciones, etapa 1). La versión 1 no está ahí.

## 3. Mensaje para retomar con Claude

Abre Claude Code en `D:\test-nuevoenfoque` y pega:

> Retomemos el proyecto Nuevo Enfoque. Lee RETOMAR.md (sección «Versión 1») y tu memoria. Ya reinicié: levanta el entorno local y comprueba que funcione.

## 4. Dónde lo dejamos

### Versión 1 (08/12/2026): lista para una prueba cerrada

**Decisión del usuario:** la versión 1 se publica como prueba cerrada, con pocos invitados que saben que es una prueba. No va a Railway ni a Rise: el usuario adaptará estas funciones a una plataforma que ya tiene en un servidor asignado, y las seguirá mejorando ahí.

**Qué trae la versión 1** (el detalle de cada parte está en las secciones de abajo, con su fecha):
- Varios tipos de ficha (FTE EBR y FTE Salud), cada uno con su plantilla. El código es genérico.
- Guía campo por campo y chat con IA sobre el instructivo y los archivos del usuario.
- Llenado desde archivos: PDF (también escaneados e imágenes), Word, Excel e imágenes. Se analizan en segundo plano, y cada dato propuesto trae su fuente, sus conflictos y sus avisos. **Nada se escribe en la ficha sin que el usuario lo acepte.**
- Revisión total de la ficha y de los archivos:
  - De la ficha: reglas de cada celda, fórmulas con error y la celda donde nace cada error, controles del formato, filas a medio llenar, tipos de dato deducidos de las fórmulas, mapa de condiciones y árbol de consecuencias.
  - De los archivos: análisis fallidos o a medias, con «Reintentar», y datos que traen que la ficha no tiene.
  - Corrección asistida: «Buscar en mis archivos» (busca también en las celdas de las que depende el dato), «Ajustar» y «Proponer con IA».
- Reintentos automáticos para que el análisis casi no falle:
  - Cada llamada a la IA se reintenta y, si la IA devuelve un JSON mal formado, se lee con tolerancia.
  - Las partes que fallan tienen una segunda vuelta, y el análisis completo se reintenta a los 30 s.
  - Si falla la lectura de un archivo, se vuelve a leer a los 5 s.
- Código de acceso compartido (`ACCESS_CODE`), con pantalla de entrada y botón «Salir».
- Probado en el navegador el 08/12: acceso, revisión, «Tus archivos», «Reintentar» y «Salir». Todas las pruebas de `run/` pasan.

**Sin commit:** todo lo posterior a `809e455` (41 archivos modificados y 7 nuevos). El usuario hace el commit; Claude no hace commit ni push sin que se lo pida. Mensaje sugerido:

```
feat: formula-aware review, file checks with retries and access code

Condition map, stages 2-3:
- Formula parser and dependency tracer: the "Por qué" panel lists the real
  cells each formula depends on, and "Buscar en mis archivos" also searches
  those cells (formula.mjs, dependencias.mjs).
- Find where a formula error starts and group all the errors it causes under
  that one cell (diagnostico.mjs).
- Show what changing a field does to its dependent cells (impacto.mjs).
- Flag half-filled table rows and format controls that no data can fix.

Cell data types:
- Work out which cells must hold numbers from the formulas that use them,
  plus the cell's number format, with shared formulas expanded (tipos.mjs,
  xlsx-celdas.mjs).
- Fill proposals no longer put text where the ficha calculates with a number.
  The review names the cell with the text as the cause of #VALUE! and lists
  the formulas affected by it.
- VERSION_ESQUEMA is now 13.

Resilient file analysis:
- Read malformed AI JSON leniently, and ask again once if it can't be read.
- Re-request failed document parts in a second pass, and retry a failed
  whole-file analysis once after 30 s.
- Retry a failed converter read after 5 s. A file that couldn't be read can
  now be read again from the UI.

Full review:
- "Volver a revisar" also reloads the attached files and the fill proposal.
- New "Tus archivos" section: files that couldn't be read or were analyzed
  only partly (with retry buttons), data from the files the ficha lacks or
  contradicts, and files analyzed with old rules.

Access code:
- Optional shared code (ACCESS_CODE): signed HttpOnly cookie, attempt
  limit, entry screen and "Salir" button. WOPI and /api/health stay open.

UI:
- Turn off Collabora's welcome tour for new users.
- Show the review time in 24 h format.
```

`run/` (pruebas), `.env` y `storage/` están en `.gitignore` y no entran en el commit. Si se quieren llevar las pruebas a la otra plataforma, hay que copiarlas aparte.

**Para publicarla en el servidor:**
1. Poner las variables de `.env.example`, en especial:
   - `ACCESS_CODE`: el código que se comparte con los invitados;
   - `TOKEN_SECRET`: fijo; firma también la cookie de acceso;
   - `OPENAI_API_KEY`;
   - `STORAGE_DIR`: en un disco con copia de seguridad.
2. Compilar con `npm run build` y arrancar con `node backend/server.mjs`. Collabora se arranca con `collabora/arrancar-collabora.sh`.
3. Probar allá:
   - `/api/health`: debe responder `collabora: true`;
   - la pantalla del código;
   - abrir una ficha;
   - subir un archivo y llenar con él;
   - «Revisar ahora».
4. Si la plataforma ya tiene usuarios y sesiones, reemplazar el código de acceso (`backend/acceso.mjs` y `frontend/src/app/core/access.ts`) por esas sesiones. Todo lo demás no depende de cómo se entra.

**Para decirles a los invitados:**
- Esta es una versión de prueba.
- Sus documentos se envían a OpenAI para analizarlos.
- Al abrir la FTE EBR aparece «Este documento tiene enlaces para contenido externo · Conceder»: hay que cerrarlo **sin** pulsar «Conceder». Viene del propio formato del MINEDU, que tiene vínculos a otros libros.

**Queda para después (no bloquea la prueba):**
- Lentitud del editor: desde Perú, cada acción tarda ~0,5 s si el servidor está en EE. UU. Depende de dónde esté el servidor asignado (ver abajo).
- No hay tope de gasto de IA. Hoy se gasta unos US$ 0,10–0,20 por ficha; el uso se anota en `storage/logs/ia.jsonl`.
- No hay copias de seguridad automáticas de `storage/`.
- Memoria: el servidor llega a ~510 MB con las dos plantillas cargadas (`run/prueba-memoria.mjs`), y Collabora usa ~1,2–1,5 GB por ficha EBR abierta.
- Las pruebas de `run/` usan archivos locales; falta tener pruebas automáticas que corran sin ellos.
- Un tipo de ficha nuevo necesita su plantilla. El mapa de condiciones todavía no se ha probado con un formato desconocido.
- Pendiente de la ficha de Cajaruro: ofrecí borrar «Infraestructura» de E830 y el monto de F830. En la revisión del 08/12 ya no salía el error de E829, así que parece que el usuario lo corrigió.

### Antes de la versión 1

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

### Bretaña cerrada (06/12/2026)
- Llenado final verificado en el Excel: U569 = 9 534 970, W569 = 8 024 853, Alt 2 U111 = 10 074 780 (los 3 controles "ok").
- Arreglos: bloque propio "Alt2 E2.4.4.2" (costos de la alternativa 2; antes la IA no los ubicaba y U111 daba 0), notas de
  O&M (solo años de funcionamiento; no repetir en la tabla "con proyecto"), `casiIgual` en valores.mjs (punto final, cifra
  con unidad, mismas cifras con otro formato / m² = m2; los códigos con ceros se comparan tal cual). VERSION_ESQUEMA = 11.
- Panel de revisión: pestañas Todos · Nuevos · Conflictos · Reemplazan datos · Análisis (los controles se llaman
  "Análisis": son comprobaciones, no se escriben). Reemplazos en tarjetas "Valor actual → Nuevo valor".
  Word/Excel siguen descargándose al pulsar la fuente (decisión del usuario); PDF, imágenes y .txt se abren en el visor.

**Mejoras pendientes (pedidas por el usuario el 06/12):**
1. Tablas con filas ya llenas: la IA reordena (riesgos de Alt 2: puso "Desastre" en la fila de "Legal" y repitió "Legal"
   dos filas abajo). La propuesta debe alinear sus filas con las que ya existen (mismo tipo/rótulo → misma fila) y avisar
   cuando un cambio es solo de orden.
2. Avisos en la tarjeta para que el usuario no dependa de explicaciones: "estas filas ya tienen otros datos; la IA los
   ordenó distinto", "el valor actual no es un número y el campo pide una cantidad" (T521/T525 tenían el rótulo).
3. Historial de llenado por ficha: de qué archivo vino cada valor escrito (hoy la tarjeta dice "En la ficha"), qué rechazó
   el usuario (para no volver a proponerlo igual), valor anterior y deshacer.

### Revisión de la ficha (07/12/2026)
- Pestaña "Revisión" en el panel (frontend `features/ai-assistant/review/`): guarda en Collabora y llama a
  `GET /api/files/:id/llenado/revision` (`backend/llenado/revision.mjs`). Sin IA, < 1 s.
- Capa 1 (sin llenar): numerales con campos de ingreso y ninguno lleno (se ignoran celdas con fórmula en la
  base y valores iguales a los de fábrica). Capa 2: valores fuera de su regla, fórmulas con error que la base
  no tenía (agrupadas), reglas de `plantilla.json` → `revision` (opcionales, condicionales, reglas
  unaMarca / siEntonces / formato) y los cuadres del último análisis (fill.mismatches).
- EBR tiene reglas; Salud aún no (funciona igual con lo genérico). Pendiente: reglas de Salud y capa 3 (IA).
- Hallazgo: la FTE EBR en blanco trae una X de fábrica en C1.3 "Mejoramiento" (G133); si la IA marca otra
  opción quedan dos. La regla unaMarca cuenta las X de fábrica.

### Filas ocultas (07/12/2026)
- Regla: lo que la ficha no muestra (filas, columnas u hojas ocultas en la ficha base) no se llena, no se
  revisa y no sale en la guía. Se calcula al cargar la plantilla (`Plantilla.quitarOcultos`,
  `backend/xlsx-filas.mjs`); en las tablas de anexos las filas ocultas se saltan (`t.ocultas`).
- Excepción: `plantilla.json` → `mostrarFilas` (hoja, filas, que, motivo) para partes que el formato oficial
  oculta por error y el instructivo pide. Se muestran en la base al arrancar y en cada ficha en el GetFile de
  WOPI (`ensureVisibleRows`, marca `filasVisibles`; se reinicia en cada guardado).
- FTE Salud: se muestran 530:551 (metas C y D, títulos E2.4.4/E2.4.4.2, costo de Infraestructura). Evidencia:
  instructivo págs. 47-50 y la FTE de Salud Mental Comunitaria (12/01/2026), que las tiene visibles. La
  versión que tenemos (04/08/2025) es la última publicada.
- FTE EBR: C1.3 (filas 128-137) y el 16.3 "aporte de beneficiarios" (851-858) siguen ocultos: el instructivo
  no los menciona. Se quitaron las reglas de revisión sobre C1.3.

## Revisión de Cajaruro EBR (07/12/2026)

- **DNI con cero (21.2):** el formato oficial guarda el DNI como número con formato "00000000"; en la ficha se ve
  06125489. `leerHojas` (xlsx-celdas.mjs) da `.mostrado(celda)` con el relleno de ceros del formato, y la regla
  "formato" de la revisión compara contra lo que se ve. Ya no sale el aviso falso.
- **GG % → monto:** un campo de monto puede declarar `"porcentajeDe": "J745"` (o "Hoja!J745") en anexos.json.
  Si el documento da "GG 10 %", la IA devuelve "10 %" y la propuesta (`enMonto` en propuesta.mjs) lo convierte
  con el valor de esa celda en la ficha, con una nota del cálculo. Si la base está vacía, avisa y espera.
  EBR: A2!J728 (base J745), A2!K728 (J760), A2!M728 (J776).
- **A2.otros** (intangibles) ahora trae nota con lo que va ahí.
- VERSION_ESQUEMA = 12: los análisis anteriores quedan desactualizados (hay que volver a analizar).
- **Cuadre K815 de Cajaruro (S/ 207,162.01 de diferencia), explicado:** GG faltante (186,805.80), intangibles
  sin llenar (18,644.00), demolición con naturaleza 5 en el Excel 09 del caso (la ficha cobra 20 %: 5,988.40;
  error del generador, línea 777) y utilidad 8 % aplicada al mobiliario en la ficha pero no en el Word del caso
  (-4,276.58). Los dos últimos son incoherencias del caso de prueba, no de la herramienta.
- Botón de celda en "Numerales sin datos en tus archivos" (sinDatos trae hoja/celda del inicio del bloque).

### Robustez del análisis (07/12/2026, tarde)
- `jsonDe` (extractor.mjs) escapa caracteres de control dentro de los textos del JSON de la IA ("Bad control character in string literal"), que dejaba partes enteras de un documento sin leer.
- Clasificación doble: se pregunta 2 veces (CLASIFICACIONES) qué numerales cubre el documento y se unen; la IA no siempre ve los mismos numerales.
- Repesca (`lineasSinUsar` + `repescar`): líneas del texto cuyas cifras o citas no aparecen en ningún dato extraído (en documentos ≤ 12 000 caracteres también líneas de texto con datos); la IA dice a qué numerales van y los que no se revisaron se extraen. Se guarda en `recuperados` y el log dice "repesca: …". Solo para documentos con texto.
- Descartado: revisar un documento corto contra todos los numerales (16 llamadas en EBR, 36 en Salud por archivo).
- Pista "A2" en plantilla EBR (qué cubre el Anexo 2, sin datos de ningún caso).
- Verificado con el Word 08 de Cajaruro: completo (antes incompleto), elige A2 y trae GG 10 % (J728 → S/ 155,718.02) e intangibles (A2.otros, S/ 18,644).

### Controles del formato en la revisión (07/12/2026)
- revision.mjs 2c `controlesDelFormato`: celdas con fórmula cuyo valor es un literal de la fórmula que suena a aviso (ALERTA: corregir, verificar, no coincide, eliminar/incrementar, no procede, adjuntar…; "X" solo si la fórmula también da "OK"), visibles y que la ficha en blanco no muestra. Detalle con los valores que compara la condición (sigue cadenas de avisos), agrupa celdas seguidas, y quita duplicados (un aviso que solo repite otro; dos que comparan las mismas celdas).
- Palabras extra por ficha: plantilla.json → revision.alertas (regex en texto).
- xlsx-celdas: `.formula(celda)` con el texto de la fórmula.
- Cajaruro: 10 controles (8.2.4 T289, 16.1 U797 = intangibles fuera de metas físicas, cronogramas 16.2/16.3 sin llenar, aulas N581/N582, GG R746/R777 por 1 céntimo). Ficha en blanco: 0. Salud: 0 (sus controles están en estado OK).

### Corrección asistida en la revisión (07/12/2026)
- Tipo 1 "Buscar en mis archivos" (puntos sin llenar y errores/avisos): POST /llenado/buscar → Analizador.buscar → Extractor.buscarBloques: vuelve a leer todos los archivos analizados solo para el bloque del punto (numeral, o fila más cercana en un anexo), con el aviso como MOTIVO en el prompt. Solo suma (no pisa datos ni tablas con filas). Lo nuevo aparece en el llenado ("Ver en el llenado" → filtro Nuevos). Cajaruro 16.2: 11 archivos en 54 s; 16.2 pide 112 montos por periodo que los documentos no traen.
- Tipo 2 "Ajustar" (controles del formato): GET /llenado/ajuste (backend/llenado/ajuste.mjs, sin IA). Sigue la cadena de avisos hasta una igualdad, evalúa los dos lados (refs, SUM, ROUND, + - * /): directo si un lado es celda de ingreso (G289 = SUM(I289:O289) → 6); probar si la diferencia ≤ 0.05 y los dos lados son fórmulas (celdas de ingreso ≥ 100 de las que dependen, por cercanía; ±0.01/±0.02); ninguno en lo demás (lo decide el formulador).
- "Probar el ajuste" corre en el navegador (review.service applyFix): escribe, guarda, GET /llenado/celda?desde= espera el guardado y lee el control; si sigue avisando prueba el siguiente; si nada sirve, vuelve al valor original.
- PENDIENTE: probar "Probar el ajuste" en el navegador (R746/R777 de Cajaruro).
- "Proponer con IA" (controles): POST /llenado/ajuste-ia → ajusteConIA (ajuste.mjs). Contexto: la igualdad del control, celdas calculadas de las que depende (valor, fórmula, rótulo de fila; ≤ 90) y celdas de ingreso alcanzables (≤ 60) con lo que dicen los archivos. La IA devuelve explicación + propuestas {celda, valor, razón}; solo celdas de ingreso de la lista y validadas. Cada propuesta con "Aplicar" y "Aplicar todo". ~US$ 0.0007 por consulta. En Cajaruro no inventa montos: explica (U797: T797 no incluye otros factores; N581: faltan demanda/secciones).
- Panel: cada punto guarda por separado buscar / ajustar / IA; usar uno no esconde los otros.

### Mapa de condiciones · etapa 1 (07/12/2026)
- backend/llenado/mapa.mjs: `mapaDe(plantilla, esquema)` lee las fórmulas del formato en blanco (una vez por plantilla, en caché). Nodos: control (puede escribir un aviso: ALERTA, o «X» frente a «OK») y decision (escribe un texto por el que otra fórmula pregunta, IF(I6="IOARR";…)). `salidasDe` separa lo que la fórmula escribe de lo que compara. Padres: nodos alcanzables por precedentes sin cruzar otro nodo (≤ 8 celdas calculadas); entradas: celdas de ingreso (campos + celdas de tablas). EBR: 47 nodos; Salud: 12 (cadena C6→I6→N6→F23→FTE C17/C19/L5 y ramas C10, C16).
- revision.mjs: con mapa, un aviso con otro aviso activo encima va como consecuencia de la causa (aviso activo más arriba); la causa trae decisiones (de arriba abajo) y entradas con su valor. Si la causa es «X», el titular es su consecuencia más clara. Sin mapa: el dedupe anterior. `decisiones`: cadenas que empiezan en una decisión sin decisión encima (no OK/X), con su valor actual.
- Panel: "Por qué" plegable en cada control (viene de / depende de / también provoca, con botón a cada celda; vacías en rojo) y sección "Decisiones de la ficha".
- Cajaruro: U766 «CORREGIR GG DE INFRA» ← J728…, provoca V765 y R746; U789 provoca V788, R777, R728; N581 depende de secciones de inicial vacías (E637…).
- Siguiente: etapa 2 (orden de llenado y guía campo por campo) y etapa 3 (la IA conoce las consecuencias; probar con un formato nuevo).

### Mapa de condiciones · etapa 2 (07/12/2026)
- Orden de llenado: `mapa.prioridad` (celda de ingreso → nivel de la decisión más alta que alimenta; `esDecisiva`: decisión con ≥ 2 textos y sin «OK»). La propuesta pone esas celdas primero (antes que `llenado.primero`) y las marca `decide`; el panel de llenado muestra la etiqueta "Decide". Salud: C6, C10, C16 (nivel 0) y K12, C20, I20 (nivel 2, alimentan F23). EBR no tiene decisiones: orden igual que antes.
- Guía campo por campo: `GET /api/files/:id/llenado/impacto?hoja&celda` (backend/llenado/impacto.mjs). Devuelve la cadena de decisiones que mueve el campo (con rótulo del formato: `mapa.rotulo`, el texto fijo encima o a la izquierda), los controles que mueve con su estado y, si es una lista, las opciones agrupadas por lo que provocan. Se calcula con `formula.mjs` (evaluador propio: IF/AND/OR/comparaciones/&/SUM/ROUND…; lo que no conoce sale como «?») recalculando solo las fórmulas que dependen del campo. Si con el valor actual la simulación no da lo que muestra la ficha, sale una nota.
- Pestaña Guía: tarjeta "Este campo decide el camino de la ficha" (escenarios plegables, el de la respuesta actual primero, rojo si lleva a un aviso, "también depende de" con las celdas vacías) y "Controles del formato que mueve". Botón Actualizar (guarda y recalcula).
- La guía ahora incluye los campos fijos de los anexos (con su hoja): se marcan en morado en la hoja que se está viendo, se pueden elegir y el chat los reconoce (`Plantilla.camposGuia`). Los bloques de los anexos van como numerales sin texto del instructivo. Guía de Salud: ~1.1 MB.
- Probado: Salud C6 → 2 caminos (6 opciones PI/CONTINUAR/ES PERTINENTE, 6 IOARR/NO PROCEDE), C16 → 5 caminos, C10 → 2; EBR J728 → 10 controles (U766, U789, U797 en «X»).

### Mapa de condiciones · etapa 3 (08/12/2026, sin commit)
- La IA conoce las consecuencias de lo que toca (backend/llenado/impacto.mjs):
  - Extracción: `consecuenciasDePlantilla` (una vez por plantilla, en la ficha en blanco) agrega a cada campo decisivo "DECIDE el camino de la ficha: con «…» → … | con las demás opciones → … (la ficha NO PROCEDE / avisa)". El extractor añade la regla: elegir esa opción solo si el documento la respalda (con nota) y nunca para que la ficha "proceda".
  - Chat: si el usuario está en un campo, el contexto lleva "Consecuencias de este campo en la ficha abierta" (`textoDeImpacto`).
  - Ajustes: `efectos(ctx, cambios)` dice qué controles arregla, cuáles rompe y qué decisiones cambian (si no se puede calcular: `dudoso`, no se afirma nada). "Ajustar" prueba los céntimos con las fórmulas y, si uno cuadra sin romper nada, lo propone como directo ("Comprobado con las fórmulas…"). "Proponer con IA": la IA ve qué otros controles mueve cada celda y cada propuesta (y el conjunto) trae su efecto; la Revisión lo muestra (verde deja de avisar, rojo pasa a avisar, ámbar cambia una decisión).
  - Panel de llenado: cada opción de un campo "Decide" muestra lo que escribirá el formato (probada junto con los demás campos decisivos propuestos); en rojo si termina en un aviso.
- `formula.mjs` ahora calcula COUNTIF(S), SUMIF(S), AVERAGEIF, VLOOKUP/HLOOKUP (solo lee la columna buscada y la celda devuelta), INDEX, MATCH, MOD, INT, ROUNDUP/DOWN, TRUNC, AVERAGE, COUNTBLANK, SUBTOTAL, NPV, PMT, ROW/COLUMN, TRUE()/FALSE(). Evaluables: EBR 15 664 de 15 716 fórmulas (antes 15 315), Salud 3 884 de 3 939. Siguen sin calcularse (salen «?»): INDIRECT, NOW, TEXT, columnas enteras (Padron_web!C:M) y rangos de más de 60 000 celdas.
- Cajaruro: U766 → directo J728 = 155 718.04 (deja de avisar U766, V765, R746); U789 → directo M728 = 4 530.25 (U789, V788, R777). Antes eran "probar" porque T766 usa SUMIF.
- Guía en todas las hojas: `guia()` manda además `tablas` (descriptor compacto por tabla de anexo); el navegador arma un campo por celda visible con id "<código>!<celda>" (el mismo de la propuesta), se puede elegir, ver su guía e impacto, y el chat lo reconoce (`Plantilla.campoGuia`). Las marcas van por columna y tramo de filas visibles (no celda por celda). EBR: 7 tablas, ~7 500 celdas, guía de 629 KB.
- Formato desconocido: run/sintetica.py genera un libro de prueba (decisiones encadenadas, VLOOKUP a otra hoja, fila oculta, control con SUMIF y descuadre de céntimos; Excel lo recalcula por COM) y run/prueba-sintetica.mjs infiere las celdas de ingreso (vacías y leídas por fórmulas). Resultado correcto: 2 decisiones con su rótulo, la fila oculta no aparece, «REPOSICION»/«NO» → NO ES PERTINENTE, y efectos de cada cambio (F16 = 500 arregla el control; B5 = NO rompe D5 y B7).
- Revisión sin cambios frente a HEAD (Cajaruro: 9 errores + 1 aviso; Salud: 3 decisiones).

### Controles que ningún dato arregla (08/12/2026, sin commit)
- Antes "Ajustar" decía "no es un redondeo, revisa los datos". Ahora `backend/llenado/diagnostico.mjs` explica el porqué, sin conocer el formato:
  - `diagnosticarControl`: descompone ambos lados del control en sumas (SUM, ROUND, IFERROR, escalas por constantes), toma como iguales las celdas que otros controles en OK ya comparan, cancela lo que cuadra y busca qué monto de un solo lado suma exactamente la diferencia. Sigue hasta las celdas que llena el usuario y comprueba con las fórmulas que, con ese monto en 0, el control cuadra. Propone un texto para justificarlo en el campo de comentarios más cercano (rótulo "comentario/aclaración/observación/justificación/sustento").
  - `explicarPendientes`: si no hay monto que lo explique, lista las celdas de ingreso vacías (y visibles) de las que depende, agrupadas por rótulo, y a qué total debe llegar.
- Cajaruro: U797 → la diferencia (18 644) es K795 «Otros Factores Productivos» (sale de Anexo 2!H786), que el total suma y el cronograma (T797, subtotal 15.2) no tiene dónde poner; justificación en C749. U829/U833/U838/U864 → filas del cronograma vacías (E830…Q830, etc.). N581 → celdas de secciones y demanda vacías. N582 sigue con el mensaje genérico (no depende de celdas vacías).
- Revisión: debajo del ajuste se ve qué monto explica la diferencia, de dónde sale, qué ya cuadra entre sí (cada celda lleva a su lugar) y el texto de justificación con "Escribir en C749" (o "Agregar a…" si ya tiene texto; se agrega en la misma línea, Ctrl+Z lo deshace) y "Copiar". Si faltan datos, "Faltan llenar" con un botón por grupo.
- Formato desconocido: run/sintetica-diag.py + run/prueba-sintetica-diag.mjs (total que suma "Otros gastos" contra un cronograma sin esa fila, y una fila de cronograma vacía): ambos casos se explican bien. run/prueba-diagnostico.mjs [ruta] [plantilla] corre "Ajustar" sobre todos los controles en error.

### Filas a medio llenar y origen de las fórmulas con error (08/12/2026, sin commit)
- Caso: en Cajaruro se llenó la fila 13 de A2.amb («Aula de madera de inicial», sale de una frase sobre la demolición) sin área (H82). El formato deja «-» en Data!P15 → Anexo 4 K74 → FICHA T690, y O690 da #VALUE!; con eso T766 (SUMIF dentro de IFERROR) cae a 0 y U766/U797 no pueden cuadrar. El «-» NO lo escribe el llenado: lo pone el formato.
- `mapa.calculan(hoja, fila, cols)`: columnas con las que las fórmulas de la fila multiplican o dividen (`operandos`), leídas del formato en blanco. EBR: A2.amb E,H · A2.ext B,H,M · A2.prov H,M · A2.cont J,M · A3.det G,I,K. Salud no tiene tablas.
- Llenado (propuesta.mjs): si a una fila de tabla le falta una de esas columnas (ni en los archivos ni en la hoja), sus celdas llevan `incompleta` (etiqueta "Fila incompleta", no se marcan solas) y sale un aviso arriba. Probar: `node run/prueba-fila-incompleta.mjs` (810 campos, solo esa fila marcada).
- Revisión (revision.mjs):
  - tipo `fila`: fila de tabla con datos pero sin una columna de cálculo (lleva a la celda que falta).
  - Fórmulas con error: `origenDeError` sube por las celdas con error hasta la que lo produce y dice la causa: un texto usado como número (y quién lo pone: celda de ingreso o fórmula del formato, siguiendo copias =Hoja!K74 aunque la hoja no sea de llenado), un divisor vacío o en 0, o un promedio de un rango sin números.
  - Un control que lee una fórmula con error va como consecuencia de ese error (`errorSobre`), solo si el error le cambia el resultado (`leeElError`: recalcula con el error en 0 y compara con lo guardado; U789 lee el mismo rango pero no le afecta y queda aparte).
- Cajaruro ahora: O690 (provoca U766, V765, R746, U797), fila H82, U789, cronograma (U829…U864), N581/N582, K602. Salud: mismas cuentas; los #DIV/0! dicen "promedia F171:J171, sin números" o "divide entre H49".
- `node run/prueba-revision.mjs [ruta] [plantilla]` imprime la revisión. Pendiente en la ficha: completar H82 o borrar la fila 82 del Anexo 2.

### Dependencias reales y búsqueda por dependencias (08/12/2026, sin commit)
- Problema: el "Por qué" de una fórmula con error (O690) no decía de qué celdas dependía, y "Buscar en mis archivos" leía solo el numeral del encabezado (15.2), no donde estaba el dato que faltaba.
- `backend/llenado/dependencias.mjs` (nuevo, genérico): `trazar` sigue las fórmulas hacia arriba por todas las hojas (también Data) calculando cada una con los valores guardados para saber qué lee de verdad: en un IF solo la rama tomada, en un SUMIF solo las filas que cumplen, en un BUSCARV/INDEX solo la celda devuelta; las columnas de criterio o búsqueda no cuentan. No entra en filas vacías de tablas; en totales grandes sigue solo lo sospechoso (vacío, 0, error). `causasProbables` ordena las celdas de ingreso: vacías en una fila con otros datos, vacías sueltas, llenas. `camino` da el recorrido. `bloquesDeCeldas` da los bloques de la ficha de unas celdas.
- `formula.mjs`: `evaluarFormula(f, hoja, valor, traza)` avisa cada celda leída con su rol ('valor' / 'criterio'); SUMIF(S) e INDEX leen solo las celdas elegidas (mismo resultado, más rápido).
- `xlsx-celdas.mjs`: `abrirLibro(ruta)` abre el libro una vez y lee cada hoja a pedido; `leerHojas` lo usa.
- `mapa.ingreso`: las celdas de tablas llevan el nombre de su columna (`columna`, «Metrado (área en m2)») en lugar de la letra; también mejora los textos de "Ajustar".
- Revisión: cada fórmula con error (hasta 10) trae `entradas` (si hay vacías: esas y las llenas de su misma fila) y `camino` (de la causa a la celda). El mensaje dice la causa: O690 → «…y lo pone porque falta «Metrado (área en m2)» en Anexo 2!H82 (fila «Aula de madera de inicial»): sin ese dato la fila suma 0». Camino: H82 → O82 → Q82 → Data!N15 → Data!P15 «-» → Anexo 4!K74 → T690 → O690. Si una fila a medias ya explica una fórmula con error, no sale además como punto aparte (Cajaruro: 9 por corregir).
- Panel: "Por qué" muestra "Depende de" (con la hoja y la fila) y "Camino del error" (las hojas internas sin botón).
- Buscar: el panel manda las `entradas` del punto; el servidor busca primero en los bloques de las vacías y luego en el numeral del punto (máx. 4), y el motivo para la IA nombra los datos que faltan. Prueba O690: bloques A2 y 15, 11 archivos, 74 s; ningún documento trae el metrado del aula de madera (se demuele), así que hay que completarlo o borrar la fila.
- analizador.buscar: en una tabla que el archivo ya tenía, completa las celdas vacías de la misma fila (igual en su clave) en lugar de ignorarla; una fila que otro archivo ya trae igual no se guarda ni se cuenta.
- Pruebas: `node run/prueba-dependencias.mjs [hoja] [celda] [ruta] [plantilla]`, `node run/prueba-revision.mjs [ruta] [plantilla]`.

### "No se pudo leer" en la búsqueda (08/12/2026, sin commit)
- Caso: buscar para U829 falló en 09_Anexos_Costos_y_Programa_IE_16327.xlsx con "Unexpected non-whitespace character after JSON at position 10305": la IA devolvió un JSON válido y algo más detrás (respuesta de 3 930 tokens). No era el archivo ni la red: la respuesta varía de una vez a otra.
- extractor.mjs: `jsonDe` (ahora exportado) también lee dos objetos seguidos (junta sus listas), una llave de más, texto después y un objeto cerrado antes de tiempo. Si aun así no se puede leer, `pedir` vuelve a llamar una vez a la IA. Prueba: `node run/prueba-json.mjs` (7/7).
- Buscar con datos vacíos: solo en los bloques de las celdas vacías y en el numeral del punto (antes también en los de las llenas; U829 buscaba en A2 por J728). Reintento de U829: bloque 16, 11 archivos leídos sin fallas, 48 s, 0 datos (los montos por período del cronograma no están en los documentos).
- Panel: si un archivo falla, el mensaje dice que "Volver a buscar" lo reintenta (antes decía "tendrás que llenarlo tú").
- Estilo: las celdas vacías de "Depende de" y "Faltan llenar" usaban la clase `empty`, que en styles.css es el estado vacío de las listas (24 px arriba y abajo): por eso salían tan separadas. Ahora es `blank`.

### Tipo de dato de cada celda: texto donde va un número (08/12/2026, sin commit)
- Caso: la IA propuso «Infraestructura» en E830 (cronograma 16.2, monto del periodo 1) y E829 dio #VALUE! (y 10 fórmulas más). E830 no tenía regla en el formato, así que se trataba como «texto»: 412 campos de EBR y 1688 de Salud no tienen regla.
- xlsx-celdas.mjs:
  - Fórmulas compartidas de Excel: antes solo se leía el texto de la primera celda del grupo (299 de 12 086 en EBR); ahora se expanden con `trasladar()` (mueve las referencias relativas). Comprobado contra la ficha guardada por Calc: 15 716 fórmulas iguales en EBR y 3 939 en Salud (`node run/prueba-compartidas.mjs`). El mapa de EBR pasa de 47 a 565 nodos (503 son la clasificación por fila de la columna T del Anexo 2; salen 30 controles que antes no se veían, p. ej. T285 y U838).
  - `formatosDeCeldas()`: número / porcentaje / fecha / texto / general por celda (`celdasTexto` usa esto). Prueba: `node run/prueba-formatos.mjs`.
- tipos.mjs (nuevo): `celdasNumericas(libro)` recorre el árbol de cada fórmula: una celda sola en una cuenta (+ - * / ^, ROUND…) es número; un rango en SUM cuenta solo si no tiene celdas de lista o formato Texto (SUM(C75:L75)=0 solo mira si la fila está vacía); las celdas que solo copian a otra pasan el tipo. El formato de número solo dice porcentaje o fecha (por sí solo no basta: hay campos de texto con formato de número). `tiposDe()` pone `validacion: { tipo: 'numero', inferido: true }` en los campos sin regla (EBR 171, Salud 296; ninguna columna de tabla). `esquemaListo(plantilla)` se usa en las rutas, el servidor y el analizador. Prueba: `node run/prueba-tipos-deducidos.mjs [plantilla] [todo]`.
- Propuesta: lo ya extraído se vuelve a validar con la regla deducida; lo que no sirve no se propone y sale un aviso («Un dato … es texto donde la ficha calcula con un número: E830 «Infraestructura»»).
- Revisión: la regla deducida llega a 2a (mensaje «es un texto, pero aquí va un número»); también se revisan las celdas de tabla con regla de número; los errores de fórmula que nacen en la misma celda van en un solo punto con «provoca» (Cajaruro: E829 + 10 fórmulas, antes 11 puntos); si el texto está en una celda que llena el usuario, no se repite como «valor».
- IA: dos reglas nuevas en el pedido (en un campo de número no va el rótulo de la fila; en columnas por periodo no se pone un total ni se reparte). VERSION_ESQUEMA = 13: el panel de llenado ofrece volver a analizar los archivos.
- Pendiente en Cajaruro: el usuario debe borrar «Infraestructura» de E830; F830 = 2 210 297,43 en el periodo 2 también lo puso la IA sin cronograma en el documento (la nota lo dice).

### Revisión completa: ficha + archivos, y reintentos (08/12/2026, sin commit)
- Pregunta del usuario: «Volver a revisar» tardaba 1-2 s porque solo leía la ficha (reglas, fórmulas, controles); no miraba los archivos ni usaba IA.
- Ahora `ReviewService.run()` guarda la ficha y, a la vez, pide la revisión, la lista de archivos (`attachments.refresh()`, ahora devuelve promesa) y la propuesta de llenado (`fill.load()`, también promesa). La pestaña Revisión tiene la sección «Tus archivos» (en vivo):
  - archivos que se están analizando;
  - archivos con problemas y botón «Reintentar» (uno por uno o todos): no se pudo leer (nuevo tipo 'lectura' en `analysisProblem`), falló el análisis, quedó a medias (bloques), nunca se analizó;
  - datos que traen y la ficha no tiene, o que dicen otra cosa (números, opciones, fechas; los textos largos redactados distinto se cuentan aparte), con «Revisar y llenar»;
  - archivos analizados con reglas anteriores (VERSION_ESQUEMA) con «Volver a analizar».
  Cajaruro ahora: 8 nuevos, 4 distintos (G289 8→2, D421 No→Sí, J728, M728), 1 conflicto, 21 textos con otra redacción.
- Para que falle lo menos posible:
  - `extraerBloques`: las partes que fallan aun con sus reintentos tienen una segunda vuelta 20 s después.
  - `Analizador.procesar`: si falla el análisis entero, se intenta una vez más a los 30 s.
  - `Adjuntos.extraer`: si falla el conversor (Collabora), se lee otra vez a los 5 s.
  - `Adjuntos.releer()` + POST /adjuntos/:adj/analizar con el archivo en error: se vuelve a leer y, si sale, se analiza.
  - Prueba sin IA ni archivos del usuario: `node run/prueba-reintentos.mjs` (9/9, ~30 s).

### Mejora automática del llenado con 4 casos: 2 de EBR y 2 de Salud (08/12/2026, Rise, sin commit)
Pedido de dev-jhoan: mejorar el llenado solo, con auditoría de cada mejora y soluciones generales (vendrán más
fichas), casos armados según la ficha y las normas del MEF, llenar hasta que quede bien, al menos dos casos por
ficha, gastando menos de US$ 2.

**Casos** (cada uno con su generador, LEEME y esperado.json; LEEME y esperado.json no se suben):
- EBR: `pruebas/fte-ebr/caso-cajaruro` (ya estaba) y `caso-einstein` (nuevo: Lima urbana, Gobierno Nacional, PRONIED, primaria + secundaria + EBA, solo brecha de calidad, alternativa única, 10 archivos con escaneados, foto, CSV, PPTX y fe de erratas).
- Salud: `pruebas/fte-salud/caso-sabogal` (ya estaba) y `caso-manchay` (nuevo: I-3 de 12 h en Lima Sur, ampliación en terreno nuevo, RIS simulada, cronograma en trimestres, alternativa 2 sin precio social, 8 archivos).
- El esperado de Sabogal tenía G2.1.2 desde la fila 93 (igual que el error de la propuesta, por eso «pasaba»). El formato tiene el encabezado en la 91 y los datos desde la 92: se corrigió.

**Resultados** (proyecto nuevo por caso, análisis completo, llenado desde el navegador con «Todos»):
- Ronda 2 (VERSION 16): Cajaruro 99 % (MAL 0, FALSOS 0), Sabogal 99 % (MAL 0, FALSOS 1), Einstein 96 % (MAL 16: 14.2.3 corrido un año), Manchay 95 % (FALSOS 36).
- Con las reglas nuevas de la propuesta, sin volver a analizar: Manchay 99 % (FALSOS 0, FALTAN 46 → 12), Einstein sin FALSOS.
- Ronda 3 (VERSION 17, proyectos nuevos):
  - Einstein 100 % (MAL 0, FALSOS 0).
  - Cajaruro 99 % (MAL 2, FALSOS 3).
  - Manchay 99 % (MAL 1, FALSOS 11, casi todos de la segunda lectura de la foto de peligros).
  - Sabogal 95 %: la IA repitió una fila de G1.3 y se perdió la última, y faltó la vía de acceso de G2.1.
- Ronda 3 con las reglas de la VERSION 18, sin volver a analizar:
  - Einstein 620/620.
  - Manchay 99 % (MAL 0, FALSOS 5, que salen de la foto analizada con el código anterior).
- Ronda 4 (VERSION 18, proyectos nuevos):
  - Einstein 98 % (MAL 15): la IA citó la demanda de 14.2.3 como «Demanda 2do Grado: 111 (año 1)» y el número salió corrido un año. Además, L203 conservó el área con el error que corrige la fe de erratas, porque la fe de erratas solo llegó al 9.1.
  - Manchay 100 % (1055/1060; FALTAN 5, FALSOS 5).
  - Cajaruro 99 % (MAL 0, FALSOS 0): G539 y K976 con la opción mala primero, y faltó la titularidad del 9.2.1.
  - Sabogal 100 % (856/857; MAL 1: «Lic líconga» por «Liclíconga»).
- Ronda 4 con las reglas de la VERSION 19, sin volver a analizar: Sabogal 857/857, Manchay 1056/1060 (FALSOS 1), Cajaruro 461/466 (K976 bien).
- Ronda 5 (VERSION 19, proyectos nuevos):
  - Einstein 620/620 (FALSOS 1: L107, la secundaria tomada como otra institución en 5.2).
  - Manchay 1048/1060 (99 %): G2.1 fila 44 con las UPSS del destino 2 en el destino 1 (el PDF parte la celda en varias líneas), metas de la alternativa 2 sin copiar («el resto de metas es igual a la alternativa 1»), W541 repetido de la fila vecina y la fecha de inicio de la alternativa 2 con la opción mala primero.
  - Cajaruro 466/466 (FALSOS 1: G435, la disponibilidad física deducida de «no inscrito»). La nota de 9.2.1 sacó toda la titularidad.
  - Sabogal 854/857: G!C62 descartado por la regla del código (la cita recortaba la fila), J!E14 con el número de la partida (el esperado pedía el texto «Partida») y la fecha de la alternativa 2.
- Ajustes tras la ronda 5, sin volver a analizar: Einstein 620/620, Cajaruro 466/466, Sabogal 856/857, Manchay 1049/1060 (W541 y la fecha de la alternativa 2 bien).
- Volviendo a analizar solo los archivos que tocaban las notas y reglas nuevas (Einstein 04, Cajaruro 07, Sabogal 03, Manchay 03 y 04): Einstein 620/620 y Cajaruro 466/466 sin FALSOS. Sabogal recuperó G!C62, pero dejó vacío «Celular del ES» en J50 y S50 (se amplió `opcionesSinUsar` a filas con datos). Manchay quedó en 1059/1060, pero copió la frase de las vías de acceso del destino 1 también en el destino 2 (S63, S64, W64), y se aclaró en las notas de G2.1/G2.2.
- Otra vez Sabogal 03 y Manchay 03, con notas de G2.1/G2.2 y `opcionesSinUsar` en filas con datos:
  - Manchay 1060/1060 (FALSOS 1: U187).
  - Sabogal perdió las vías de acceso de G2.1 (filas 49-50). La frase nueva de la nota de G2.1 confundía a la IA y se quitó; la de G2.2 se quedó.
  - Sabogal también puso las UPSS del destino 2 en el destino 1 (K44, N44). Para eso se agregó la regla `gemelasDeOtraLinea`.
- Ronda 6 (VERSION 20, proyectos nuevos):
  - Einstein 620/620 (FALSOS 0).
  - Manchay 1049/1060 (FALSOS 6).
  - Cajaruro 465/466 (FALSOS 1).
  - Sabogal 849/857 (MAL 1, FALSOS 1).
- Ronda 6 con las reglas de después, sin volver a analizar: Einstein 620/620, Cajaruro 465/466, Manchay 1055/1060 y Sabogal 849/857 (MAL 1). Ninguno con FALSOS.
- Ronda 6, volviendo a analizar Manchay 01 y Sabogal 02 (opción partida y fila por edades): Manchay 1056/1060 (A!C16 y J!B17 bien) y Sabogal 850/857 (G!V27 bien). Ninguno con MAL ni FALSOS. Faltan: en Manchay, ALT2!N29, ALT2!T71, ALT2!T72 y X602; en Sabogal, la fila 106 de H1, I!N52 y H!D19; en Cajaruro, O308.
- Ronda 6 llenada desde el navegador con «Todos» y evaluada sobre el Excel guardado (`--final`):
  - Einstein (O4JLGneQzy3L7NLi): 1389/1389 escritos y verificados; 620/620, nada distinto.
  - Manchay (UwhWU5IWQ8PEx4NA): 1088/1088; 1057/1060 (faltan X602, ALT2!T71 y ALT2!T72; ninguno mal).
  - Cajaruro (3LaT1w0T5v-zg5V1): 954/954; 465/466 (falta O308).
  - Sabogal (DYtsFelP6LVv9Mrb): 934/934; 850/857 (faltan O106-S106 de H1, I!N52 y H!D19).

**Cambios generales** (ninguno es propio de una ficha):
- Extracción (`extractor.mjs`, `valores.mjs`, `esquema.mjs`):
  - Se descarta lo que la IA dice que dedujo o que no está explícito (`notaDudosa`), y el prompt le pide omitirlo.
  - Las líneas sin usar cuentan una fila de tabla a medias; los valores rechazados por ser el rótulo de la fila se piden otra vez con la lista.
  - Un numeral largo partido en varias llamadas: cada parte sabe qué celdas van en las otras.
  - **«fila k de N»**: las filas sin rótulo de una misma columna dicen cuál son. G2.1.2 de Salud repetía «N°, causa, cantidad» ocho veces y la IA corría la tabla una fila.
  - **Cuadros anchos**: el número se toma de la columna cuyo encabezado trae el código de la columna del campo («I4 = …»), alineado por la derecha aunque el encabezado venga partido. La IA había tomado la I2 por la I4.
  - **Escaneados e imágenes**: la parte de un numeral que vino vacía se pide una vez más. La partida escaneada de Cajaruro dio 23 datos en un análisis y 2 en otro.
- Propuesta (`propuesta.mjs`):
  - Orden de las opciones en un conflicto:
    1. La fe de erratas, solo si corrige ese dato (su número está entre la mitad y el doble del de los demás). El correo «usen 18 para 3 años» ya no pasa delante del total de inicial (47) ni de la población afectada.
    2. El valor que identifica el documento pedido. Este desempate no funcionaba cuando el rótulo estaba en la columna (C964 «Documento»).
    3. En texto libre, el que precisa a otro: «Portada de Manchay» antes que «Manchay», y la descripción completa del anexo antes que la mención corta del resumen.
  - Marcas:
    - No se propone una «X» que una misma línea pone en tres filas o más sin nombrar ninguna («Cargas y gravámenes: ninguno.» marcaba siete variables del terreno).
    - Si una fila tiene «Sí» y «No» marcadas, se queda la que responde la pregunta. Si ninguna, no va ninguna y se avisa.
  - «No aplica» o «No se plantea…» no se propone en un campo condicional («Si es el caso…») ni de la alternativa 2 o 3.
  - Una misma línea del documento no llena dos subtablas iguales (`copiasEntreGrupos`).
  - **Totales de fila del formato** (`IF(G303=SUM(I303:O303),…)`, leídos solos en `tipos.mjs`): una parte que viene de otra línea y descuadra la fila no se propone.
  - **Periodos** (`llenado.periodos`): 17 meses con 12 columnas → 6 trimestres, con la cuenta en la nota.
- Plantillas:
  - EBR:
    - Generador: numerales lado a lado (`LADO_A_LADO`: L107 ya no se llama «Distrito», que es del 5.1).
    - Generador: cuadro «especificar» con su opción (F520, C357).
    - Campos de ajuste «Corrección por redondeo» (U765, U775, U788).
    - Recuadro de justificación de aulas del Anexo 2 (E588, opcional).
    - Notas de 5.2 y A2.4.
    - Control de costo total: dice que incluye el control concurrente.
  - Salud:
    - Subtablas con su grupo (H2) y periodos.
    - Notas de H1, H2, E2.4.3, G2.1 (causas desde la fila 92) y G2.3 (columna K, nombre en K103).
- Revisión y «Ajustar» (`revision.mjs`, `ajuste.mjs`, `diagnostico.mjs`):
  - #DIV/0! con un divisor calculado que da 0 con todos sus datos llenos: aviso que explica la fórmula, no «llena ese dato».
  - Aviso del formato con recuadro de justificación cerca: dice dónde justificarlo. Solo cuenta un recuadro de texto libre «Justificación…», no una pregunta «¿Se sustenta…?».
  - Redondeos de 16.1:
    - «Ajustar» propone la corrección (U788 = −0.01).
    - Si esa corrección mueve otro total, dice cuál sigue (U765 y luego U775).
    - U797 explica los 18,644 de «Otros factores productivos» aunque queden céntimos por corregir.
- Llenado (`cell-writer.ts`, `fill.service.ts`): 1.2 s de espera tras la última celda antes de guardar. Si la verificación encuentra celdas vacías o distintas, se guarda otra vez y se vuelve a verificar.
- Evaluador (`evaluar.mjs`): un «-» de una casilla sin marcar y una celda con fórmula cuentan como vacías.
- `VERSION_ESQUEMA` = 16 (luego 17 y 18, abajo): los archivos analizados antes salen con «volver a analizar».
- Pruebas sin IA:
  - `node pruebas/unidad/propuesta.mjs` (73/73; nuevas: desempates, erratas, filas sin rótulo, cuadro ancho, marcas, Sí/No, «No aplica»).
  - `analisis` 30/30, `formulas` 14/14, `hallazgos` 20/20, `texto-hojas` 7/7.

**Lo que el sistema dice y no puede llenar (no es un error del llenado):**
- U797 (EBR) no puede decir OK si hay «Otros factores productivos»: T797 no los suma. Hay que justificarlo.
- 16.2/16.3 de Cajaruro: los documentos no traen montos por periodo, y la revisión lo dice.
- Sabogal: los conflictos de población diseñada y de costo de infraestructura no tienen una celda propia en la ficha, así que no aparecen como conflicto de celda.

**Después de la ronda 2 (VERSION_ESQUEMA 17):**
- Extracción: columna de periodo en cuadros por años (`valorDePeriodo`); una línea repetida de otra alternativa ya no cuenta como usada; «46 000» cuenta como cifra; en imágenes y escaneados se completan una vez los campos vacíos de los numerales que dieron datos.
- Propuesta:
  - `alternativas.mjs`: «una sola alternativa» y misma línea en dos alternativas.
  - `filasCorridas` y `periodoNombrado` («T10» va al periodo 10).
  - `lineaEnDosFilas` y siglas (`sinSiglas`).
  - Desempates: descripción con más detalle; total de fila que cuadra con su línea.
  - Subtablas: una sola línea en común no es copia.
- Plantillas:
  - EBR: 8.3 con su cuadro lateral; «(Especificar)» de encabezado.
  - Salud: `periodos.montos` corregidos; notas de G2.1/G2.2 (filas por destino), J!B17 y J!E23.
  - Control de costo total de EBR con el control concurrente.
- Pruebas: `propuesta` 113/113, `analisis` 30/30, `formulas` 14/14, `hallazgos` 20/20, `texto-hojas` 7/7.
- Límites conocidos: la IA a veces se salta filas sueltas de tablas largas (H1 «Funcional con:») y lo que está solo en fotos o escaneados varía entre análisis.

**Después de la ronda 3 (VERSION_ESQUEMA 18):**
- Extracción (`extractor.mjs`, `valores.mjs`):
  - No cuentan «No especificada», «Sin información», «S/D»…, ni una cita que solo dice que el dato no se menciona (`sinDato`).
  - «10 años (120 meses)» en una columna «N° Meses» es 120 (`cantidadEnUnidad`).
  - La vuelta que completa no copia un texto que ya está en otra columna de la fila (la foto de Manchay ponía la medida también en «Características»).
  - Fila repetida de una tabla sin rótulos: se quita y las de abajo suben antes de completar (`correrFilasRepetidas`), así la última queda libre.
  - Línea ya citada con la opción de lista de un campo vacío (`opcionesSinUsar`: «Afirmado», «Celular del ES» en G2.1 de Sabogal): ese numeral se completa con esa línea.
  - `valorDePeriodo` también para columnas de un número solo (edades de G1.3) y reconociendo la línea por un tramo de sus celdas.
- Propuesta:
  - Un texto sin cifras de una fe de erratas no pasa delante de la opción que lo precisa o identifica el documento (T673).
  - `lineaEnDosFilas` solo quita copias: filas hermanas (mismas columnas en el formato) con algún valor igual. Antes quitaba las fechas del ET (Y538, AA538) y el tipo de periodo (ALT2!I118).
- Plantillas (con el instructivo y el formato del MEF):
  - EBR: notas de 4.2 (espacio geográfico del indicador), 9.1 (área registrada = la de la partida) y 18.2 («afecta al local» = está expuesto).
  - Salud: nota de J6 (las cuatro columnas de «Medidas de Mitigación», según las notas al pie del formato).
- Esperado de Manchay: J!E13 acepta también «… libre de ocupantes…», que es lo que dice el documento.
- Pruebas: `propuesta` 135/135, `analisis` 30/30, `formulas` 14/14, `hallazgos` 20/20, `texto-hojas` 7/7.

**Después de la ronda 4 (VERSION_ESQUEMA 19):**
- Extracción:
  - En una fe de erratas, todas sus líneas con cifras pasan por la repesca, aunque ya se hayan usado (`repescar(…, corrige)`). Así el área corregida llega también a 8.2 (L203) y no solo a 9.1.
  - Citas «rótulo: número (año k)» en los cuadros por años: el rótulo es lo que va antes de los dos puntos (`valorDePeriodo`).
  - Una palabra que la IA partió se escribe como en el documento (`comoEnDocumento`).
  - Un campo a precios sociales pide un documento que hable de precios sociales (`socialSinRespaldo`). De una imagen se miran el resumen, la cita y la nota.
- Propuesta:
  - Un código con ceros a la izquierda que no está en su cita no va (`codigoSinCita`, RENIPRESS de G2.2).
  - Una línea de un cuadro con rótulos no llena también una fila libre de otro numeral (`lineaEnOtroCuadro`: los impactos ambientales de E2.4.1 copiados en la gestión del riesgo de E2.4.2).
  - Un «-» cuya cita nombra la opción sin descartarla no va (`guionSinNombrar`, K976).
  - La misma línea bajo las dos alternativas es de las dos (`alternativaDeLinea` mira todas las líneas; ALT2!U103).
- Plantillas, con el instructivo:
  - EBR: 9.2.1 (predio no inscrito → MINEDU no es titular, no está saneado, hay problemas de titularidad) y 14.2.1-14.2.3 (los periodos son años proyectados, no la matrícula actual).
  - Salud: E1.1.1 (una localidad por fila; la zona sanitaria no es una localidad) y G2.2 (vías de acceso, comunicación y traslado dichos en una frase).
- Después de la ronda 5 (dentro de la VERSION 19):
  - `codigoSinCita` sale de `validar` y mira el texto: vale un tramo de celdas de la fila del cuadro que trae el código (G!C62 de Sabogal).
  - `lineaEnDosFilas` reconoce la línea por su rótulo, porque la IA la cita entera en una fila y recortada en otra (W541 de Manchay).
  - Desempate por alternativa: en un campo de la alternativa 2 va primero la opción cuya línea es de la alternativa 2 (ALT2!I117 de los dos casos de Salud).
  - Notas de EBR 5.2 (un nivel o código modular no es otra institución) y 9.2.3 (no inscrito no dice nada de la disponibilidad física).
  - Esperado de Sabogal: J!E14 pide el número de la partida (11028745), con o sin el texto delante, como el de Manchay.

**Después de la ronda 5 y con la ronda 6 (VERSION_ESQUEMA 20):**
- Extracción:
  - `opcionesSinUsar` también en filas con datos, si un dato de esa fila cita la línea con la opción («Celular del ES» junto a la modalidad de traslado ya llenada).
  - Una opción de lista copiada a medias porque el PDF parte la línea («… RESOLUCIÓN ADMINISTRATIVA DE» / «TRANSFERENCIA (…)») se completa con el texto, si una sola opción sigue entera (`opcionDelTexto`; A!C16 de Manchay).
  - En un cuadro por años o edades, la línea se reconoce también por su código y nombre aunque la IA haya copiado mal sus números (`valorDePeriodo`; edad 13 de Huagal en G1.3 de Sabogal).
- Propuesta (valen sin volver a analizar):
  - `gemelasDeOtraLinea`: la misma marca en dos columnas gemelas de una fila (la UPSS «Internamiento» del destino 1 y la del 2) va en el grupo cuyo dato de la izquierda es de la misma línea.
  - `marcaEnOtraColumna`: una línea de cuadro con una sola «X» marca una sola columna. Se queda la del encabezado marcado («Bajo»), y ninguna si no se sabe cuál (H2 de Manchay).
  - `grupoSinTitulo`: la misma cita en dos grupos de columnas (dos UPSS) se queda en los que nombra el título de esa parte del documento (H!U102).
  - `totalDeVariasFilas`: un número que la línea da para dos filas hermanas juntas («mobiliario clínico y administrativo | 412») no va en una sola (T525 de Sabogal).
  - `marcasSinNombrar`: las marcas de la alternativa 2 citadas con «iguales para las dos alternativas» se quedan si su gemelo de la alternativa 1 está marcado con una línea propia (`gemeloDeAlternativa`). La línea es propia si dice la mitad de las palabras del rótulo, o dos de un rótulo largo del formato: «Molestias por ruido de la obra» para «Molestía por ruido por acondicionamiento del terreno, empleo de maquinarias…» (ALT2!N29 de Manchay).
  - `fueraDePeriodos`: un monto en un periodo mayor que el número de periodos (10 periodos y un monto en el 12) no se propone y se avisa (AB602 de Manchay, leído de una imagen).
  - No se propone un dato sin cita ni nota (G435 de Cajaruro), ni uno cuya nota dice que lo del documento no está entre las opciones (X683 de Manchay, `notaDudosa`).
  - Desempates: `identifica` mira lo que pide el campo (su rótulo o el último nivel de su columna), no los encabezados de arriba. Además, en texto libre va primero la opción que dice lo que trae su cita (`apoyada`). En J!B17 de Manchay, «Inscribir la transferencia…» con la partida pasaba delante de los pasos, el plazo y el responsable que da el acuerdo de concejo.
- Plantillas:
  - Salud: notas de Alt2 E2.4.3 (metas «iguales a la alternativa 1» cuando el documento lo dice) y de G2.2 (cada frase de vías, comunicación y traslado llena solo el destino que nombra).
- Auditoría: cada regla de la propuesta se corrió sobre los 12 proyectos de prueba de las rondas 4, 5 y 6, sin IA, y se miró qué quita. La primera versión de `totalDeVariasFilas` quitaba filas buenas del cuadro de ambientes H1: contaba «1 | 11.0» como un solo número y tomaba la columna «Funcional con: Salud mental» como otra fila. Se corrigió para contar bien los números y pedir que las dos filas estén en la misma celda. Ahora solo quita los datos falsos.
- Pruebas: `propuesta` 202/202, `analisis` 30/30, `formulas` 14/14, `hallazgos` 20/20, `texto-hojas` 7/7.

**Gasto** (de `storage/logs/ia.jsonl`, desde el pedido):
- Hasta la ronda 3 incluida: US$ 0.82.
- Ronda 4: 0.25.
- Ronda 5: 0.26.
- Reanálisis de archivos sueltos: 0.06.
- Ronda 6 con sus reanálisis: 0.26.
- Auditoría y ronda 7 (09/12/2026): 0.03.
- Segunda vuelta, GG del mobiliario y ronda 8 (09/12/2026): 0.0319.
- Total: US$ 1.71 en 3551 llamadas (límite pedido: US$ 2). Los llenados desde el navegador y las evaluaciones no usan la IA.

### Auditoría de lo que el llenado escribe y los casos no revisan (09/12/2026, Rise, sin commit)
- Qué se hizo: de cada llenado de la ronda 6 se tomaron las celdas escritas que el caso no revisa (Einstein 773, Cajaruro 489, Sabogal 84, Manchay 28). Cada valor se comparó con su cita, se leyeron a mano los que no salen tal cual de ella y se buscaron los hechos en los documentos y en los generadores de los casos. Script: `auditoria/auditar-escritos.mjs` en el scratchpad de la sesión (arma la propuesta sin IA).
- Falsos encontrados, todos corregidos con reglas generales:
  - Cajaruro L107 y L108 = «No» (filas de 5.2 sin institución). La nota de la IA decía «no se nombra una tercera institución». Regla nueva `negativoPorAusencia`, en la extracción y en la propuesta: un «No» o «-» que la nota explica por lo que el documento no nombra no es un dato.
  - Cajaruro K323 = X (construcción de «Espacios Deportivos - sin cobertura») con la cita «Losa deportiva multiusos con cobertura metálica». `lineaEnDosFilas` no decidía porque los dos rótulos solo se distinguen por «sin» y «con», que son palabras cortas. Ahora, si ninguna palabra larga distingue las filas, cuentan los pares de palabras seguidas («con cobertura»).
  - Cajaruro Q343 y Q344 = «Sí» (zonas afectadas) con citas que decían que el cerco y las redes existen y se reemplazan. La IA veía la columna solo como «(Sí/No)». `generar.py` de EBR: en un cuadro lateral, una columna cuyo encabezado es solo «(…)» lleva delante el encabezado de la columna de rótulos («Zona(s) afectada(s) en el local educativo · (Sí/No)»), en Q339-Q346 (los demás 1797 campos salen iguales). Además hay nota de 8.3 y se volvió a analizar el 04 de Cajaruro.
  - Cajaruro H364 = «No» («¿Se adjunta Informe Técnico…?») con la cita «MINUTA DE DONACIÓN DE TERRENO». Regla nueva `adjuntoSinDecir`: un «No» a «¿Se adjunta…?» cuya cita no habla de adjuntar ni nombra el documento no va.
  - Sabogal AB185 («Clasificación de Acciones» de la alternativa 2) decía «…en concreto armado, sistema no convencional», citando «estructura metálica liviana con paneles termoacústicos». Regla nueva `retoqueDeLaAlternativa1` (`alternativas.mjs`): un texto de la alternativa 2 que repite el de su par de la 1 con una palabra cambiada y no dice nada de su cita no va. `parDeLaAlternativa1` busca el par también en la misma fila («ALTERNATIVA 2 · …» → «ALTERNATIVA 1 · …»).
  - Einstein A3!I50 y A3!I69 = 1 (kits de tópico) por la línea «2 AIP, biblioteca, administración y tópico (pabellón C)». El cuadro de kits del caso no trae kit de tópico. Se agregó una nota A3.1 en la plantilla EBR (solo los kits del cuadro de kits del proyecto) y se volvió a analizar el 04 de Einstein.
- Medición de cada regla en los 27 proyectos de prueba guardados, sin IA (`medir/propuestas.mjs` en el scratchpad: propuesta antes y después contra cada `esperado.json`). Las cuatro reglas solo quitan los datos falsos. Además, `lineaEnDosFilas` quitó en dos rondas viejas de Einstein la copia de «SS.HH. y/o vestidores (SS.HH.)» en la fila «SS.HH. y/o vestidores» (A1!F46), que también estaba mal. Se descartaron otras reglas que tumbaban datos buenos:
  - «texto que no comparte palabras con su cita»: quitaba «Gobierno Local» sacado de «Municipalidad Provincial…» y los nombres de los responsables;
  - «No cuya cita no nombra la pregunta»: 128 casos, casi todos bien;
  - `negativoPorAusencia` sin limitarse a respuestas negativas: quitaba la altitud 520, que estaba bien.
- Revisado y correcto, aunque no salga tal cual de la cita:
  - paráfrasis de descripciones;
  - «IP» y «PS» de «I/P» y «P/S»;
  - marcas de peligros, de intervenciones y de anexos (F3.1.4 acepta «Documento emitido por la DIRESA», que es el oficio de Sabogal);
  - datos del escaneado de Cajaruro (los donantes y el N° de búsqueda catastral están en la minuta);
  - el monto de «Servicios generales y administración» de Sabogal en la fila de ambientes administrativos. El formato no tiene una fila que junte los dos; queda como aproximación de la IA, con su nota.
- Casos: `esperado_caso_cajaruro.py` y `esperado_caso_einstein.py` revisan ahora lo encontrado. Cajaruro: L107, L108, K323, H364 y Q340-Q346 vacías; K324 = X; Q339 = Sí; sus 8 kits y los demás kits vacíos. Einstein: los kits que su cuadro no trae, vacíos. Los LEEME lo dicen.
- VERSION_ESQUEMA 21.
- Pruebas: `propuesta` 215/215, `analisis` 30/30, `formulas` 14/14, `hallazgos` 20/20, `texto-hojas` 7/7.
- Notas: EBR 3 («Nombre de la UEP» no es la unidad que asume la O&M, que va en 18.4). Al volver a analizar el 04 de Einstein, la línea «UGEL 05 … (operación)» del PPTX se metía también en I63 y pasaba delante de «1253 - ME - PRONIED» por tener dos fuentes. Con la nota, el 04 y el 10 dejan la UGEL 05 solo en 18.4.
- Ronda 7: copias de las fichas de la ronda 6 con sus análisis (`evaluar.mjs --copiar-de`, sin IA), llenadas desde el navegador con «Todos» y evaluadas sobre el Excel guardado (`--final`):
  - Einstein (48BLebQWbo0U-oDS): 1387/1387 escritos y verificados; 620/620, nada distinto.
  - Manchay (Uvp68RpEFNLCt8sg): 1088/1088; 1057/1060 (faltan X602, ALT2!T71 y ALT2!T72, como antes).
  - Cajaruro (AyGWCXTYSOdyB5fz): 950/950; 476/476 con las celdas nuevas del caso (antes faltaba O308; volvió con el reanálisis del 04).
  - Sabogal (_047wm3uCoMNFJcK): 933/933; 850/857 (faltan la fila 106 de H1, I!N52 y H!D19, como antes).
  - Ninguna celda mal. Los falsos de la auditoría ya no se escriben. Los demás valores sin revisar son los mismos de la ronda 6, salvo tres textos de 18.x en Einstein (C921, G965, G966), que dicen lo de sus citas.
  - La revisión de la ficha sigue marcando lo ya conocido: céntimos en U766, U789 y U797 (se corrigen con el ajuste asistido); 16.2 y 16.3, porque los documentos no dan los montos por mes; N582 en Cajaruro (falta justificar la variación de aulas); y K171 en Salud (#DIV/0!, porque ningún documento da F171:J171).
- Gasto de esta parte: US$ 0.03 (tres reanálisis: Einstein 04 dos veces y 10, Cajaruro 04). Total desde el pedido: US$ 1.67 en 3485 llamadas.
- **Segunda vuelta del llenado (montos en % de una base):** el control del costo total de Cajaruro seguía «pendiente»: la ficha daba S/ 2,357,611.78 y el Word 08, S/ 2,546,129.79. La diferencia, S/ 188,518.01, es la que ya estaba explicada (GG faltante, demolición con naturaleza 5 y utilidad del mobiliario del generador del caso), sin los 18,644 de intangibles, que ya se llenan. El GG sí se leía («GG 10 %» en A2!J728, K728 y M728, dos fuentes), pero es un monto en % de una base (J745/J760/J776) que en la ficha en blanco está vacía, así que el primer «Llenar» no lo escribía. Con la ficha ya llena, la propuesta sí lo da (155,718.02; 2,592; 4,530.27). El caso no lo notaba porque no revisa ninguna celda de A2.
  - Arreglo general: `armarPropuesta` devuelve `esperan` (los campos que `enMonto` dejó por falta de base) y `fill.service.ts`, tras verificar, vuelve a pedir la propuesta y escribe esos montos en una segunda vuelta (una sola vez; el resultado suma las dos, función `sumar`). El aviso ya no dice «vuelve a abrir el llenado».
  - `llenar2.mjs` del scratchpad espera a que el panel quede quieto 20 s, para ver la segunda vuelta.
  - Prueba (Cajaruro gbNtIDTvmMISfxeM): 950 en la primera vuelta y 3 GG en la segunda, 953/953 verificados; el costo total pasó a S/ 2,549,763.33.
- **Falso del GG y la utilidad del mobiliario (Cajaruro):** la ficha quedó S/ 3,633.54 por encima del Word 08. El Word da «Infraestructura (GG 10 %, utilidad 8 %, IGV)» y «Mobiliario (inc. IGV)», y el 10 % / 8 % del Excel 09 son de su hoja de costos unitarios de obra (S/ por m²). La IA los copiaba también a A2!M728 y M730 (mobiliario y equipamiento). Esto antes se atribuyó al caso («utilidad 8 % aplicada al mobiliario»), pero era un falso positivo de la herramienta.
  - Notas por campo en la plantilla EBR: A2!M728 y M730 solo si el documento da GG o utilidad del mobiliario; A2!K728 y K730 (obras de contingencia) llevan el % de las obras si el documento no da uno propio. Esta última hacía falta porque la nota del mobiliario hizo que la IA soltara también la contingencia.
  - Nota de 8.2.5: una obra exterior nueva se marca en «Construcción» de la fila de su tipo de activo; si reemplaza a otro, en la fila del nuevo. En un reanálisis el 09 dejó de dar K324.
  - Caso: A2!M728 y A2!M730 vacías en `esperado_caso_cajaruro.py` (476 celdas, 74 vacías).
  - Reanálisis del 09 de Cajaruro: J728/K728 = 10 %, J730/K730 = 0.08, sin M728/M730; K321, K324, K325 y K326 = X (el 09 da naturaleza 1 y el tipo de activo de cada obra exterior), sin K323. Einstein, con el 04 y el 08 reanalizados, sigue dando los seis valores de GG y utilidad (el mobiliario sí está en sus documentos) y queda en 620/620.
  - Lo que queda en el control de Cajaruro es la demolición: el formato, con naturaleza 5, cobra solo una parte (5,376 × 1.18² × 0.8 = 5,988.40), y el generador del caso la cuenta entera en el Word. Es del caso, no de la herramienta.
  - Ronda 8 (copias en blanco con los análisis nuevos, llenadas desde el navegador):
    - Cajaruro (Q-PxqwIiASGsFZZ_): 951 en la primera vuelta y 2 en la segunda (J728 y K728), 953/953 verificados; 476/476. Costo total S/ 2,540,141.03 frente a 2,546,129.79: la diferencia (5,988.76) es la demolición del caso.
    - Einstein (vVAM-p-l6zyiZZ4E): una sola vuelta (sus GG vienen en soles), 1387/1387; 620/620; costo total «ok» (13,460,415.20, igual al documento).
  - Gasto de esta parte: US$ 0.0319 (cuatro reanálisis: Cajaruro 09 tres veces, Einstein 04 y 08). Total desde el pedido: US$ 1.7065 en 3551 llamadas.
- **Limpieza (09/12/2026, a pedido de dev-jhoan):** se borraron por la API (DELETE /api/files/<id>) los 32 proyectos «PRUEBA caso-…» de las rondas anteriores. Quedan los cuatro finales: Einstein vVAM-p-l6zyiZZ4E, Cajaruro Q-PxqwIiASGsFZZ_, Manchay Uvp68RpEFNLCt8sg y Sabogal _047wm3uCoMNFJcK. Los demás ids de esta sección ya no existen; sus registros siguen en storage/logs.

### La hoja «dormida» descartaba todo el llenado (09/12/2026, Rise, sin commit)
- Síntoma: al pulsar «Llenar» después de revisar más de 5 minutos en el panel salía «1389 de 1389 escritos · 0 verificados · 1389 con observación (quedó vacía)» y «Collabora no confirmó el guardado en 30 s». Collabora no llamó ni una vez a PutFile, porque el documento nunca cambió.
- Causa: Collabora 26.04 (`app.idleHandler`) «atenúa» la hoja a los 5 minutos de perder el foco (`per_view.out_of_focus_timeout_secs` = 300) o a los 15 sin actividad en ella (`per_view.idle_timeout_secs` = 900). Desde entonces descarta en silencio lo que se le manda («Ignore outgoing message due to inactivity»): celdas, cambios de hoja y el guardado. El panel está fuera del iframe, así que lo que se hace en él no cuenta como actividad. Medido justo antes de pulsar «Llenar»: `activa: false, atenuada: true, sinActividad_s: 351`.
- Solo pasa si la hoja tuvo el foco y lo perdió (el usuario hace clic en la hoja y luego trabaja en el panel). Por eso una prueba que nunca toca la hoja no la duerme.
- Arreglo (`editor-bridge.ts`, `cell-writer.ts`):
  - Cada comando del asistente (`uno`, `save`) llama a `app.idleHandler.notifyActive()`, lo mismo que hace Collabora con una tecla o el ratón en la hoja.
  - `writeCells` despierta la hoja antes de escribir (`ensureActive`). Si no se puede porque el servidor cerró el documento tras una hora sin uso, no escribe nada y avisa que hay que pasar el ratón por la hoja para recargarla. Si eso pasa a mitad del llenado, se detiene y lo dice en las observaciones.
  - Si el iframe no se alcanza (otro origen u otra versión de Collabora), queda el mensaje oficial `Grab_Focus`.
  - `saveAndWait` no espera 30 s si la hoja sigue dormida, y la pestaña Revisión muestra el error en vez de quedarse en «trabajando».
- Prueba: Einstein (ronda 6) con 7 minutos en el panel antes de llenar. Quedaron 1389/1389 escritos, guardados y verificados.
- Evaluador (`evaluar.mjs --final`): una celda que el caso espera vacía también cuenta como vacía si tiene lo que trae el formato en blanco (I902 = 0 en la base de EBR).

### I867 (16.3) «falta llenar»: fórmulas que el formato no traía, imágenes de los Word, periodos y un dato mal leído (08/12/2026, Rise, sin commit)
- Pregunta del usuario: en «FTE EBR - caso racuay» (m5yQ9lNxP06aq3K3), «Buscar en mis archivos» para I867 decía que ningún archivo trae el dato. Leí los 21 archivos con Claude: es cierto (ningún archivo da montos por mes del 16.2 ni metas físicas del 16.3; OpenAI sacó lo mismo). Pero el punto no debía pedirse: el 16.3 se calcula del 16.2 y el formato oficial del MINEDU (también `conocimiento/fuentes/minedu/…`) no trae la fórmula en I867, K867 y L867 (periodos 5-7 de Intangibles).
- **Fórmulas que el formato olvidó** (`backend/xlsx-formulas.mjs`, general para cualquier ficha): un hueco es una celda vacía entre dos celdas de la misma línea con la misma fórmula copiada, cuando la línea vecina de la misma tabla (con la misma fórmula copiada también entre líneas) sí la lleva en esa posición. Filas y columnas. `Plantilla.ponerFormulasFaltantes()` la pone en la ficha en blanco al cargar (solo en celdas que son campos) y quita esos campos; `formulasFaltantes` + `firmaFormulas` guardan la lista (campos de campos.json cuya celda ya tiene fórmula en la base). `server.mjs → ensureFormulas(f)` la pone en cada ficha en GetFile (como `ensureVisibleRows`), solo si la celda sigue vacía, y marca `needsLock`; se reinicia en PutFile. Calc calcula al abrir una fórmula sin resultado guardado (probado con Collabora); `fullCalcOnLoad` es para Excel. En la FTE EBR encuentra solo I867, K867, L867; en Salud, nada. `base.xlsx` queda modificado por esto (igual que con `mostrarFilas`). Arranque: ~1 s más (lee la base).
- **Imágenes dentro de Word/ODT/RTF/DOC** (`adjuntos.mjs`, `imagenes: true` en TIPOS): el texto sigue saliendo de Collabora en txt y, aparte, Collabora pasa el documento a PDF, se sacan sus imágenes grandes con `imagenesPdf` y se borra el PDF (`imagenesDeDocumento`). Los ya subidos se sacan al analizarlos (`contenido`) y la propuesta los marca `desactualizado` (aviso «Volver a analizar») si no tienen `imagenes`. Caso: el archivo 05 trae el balance y el tamaño de secundaria solo como capturas; ahora salen la demanda por grado y año (14.2.3) y las secciones del turno mañana (2, 1, 1, 1, 1).
- **Regla `rango`** en la revisión (`revision.mjs`, con `{valor}`, `{min}`, `{max}`) y regla `periodos` (1 a 12) en las dos plantillas (EBR H824, Salud I577; Salud no tenía sección `revision`). En el caso racuay: «el número de periodos es 19, pero el cronograma del formato tiene 12 columnas…».
- **Dato mal leído por OpenAI**: en 15.1 «Oferta optimizada de aulas» de primaria había puesto 30 (estudiantes) en G647, I647, L647; el documento dice aulas optimizadas 1, 1, 1, 1, 0, 0. Se agregó una regla general en el prompt de extracción (tomar la fila que mide lo mismo: fíjate en la unidad) y `llenado.notasNumeral["15.1"]` en la plantilla EBR. Al volver a analizar el 05 sale 1. Corregí G647, I647, L647 = 1 en la ficha del usuario con el llenado de la app (solo esas tres, v26 «Prueba Claude»); la brecha de aulas de primaria queda 0, 0, 0, 0, -1, -1.
- Volví a analizar en racuay los archivos 05, 14, 06 y 17 (respaldo de sus .datos.json anteriores en el scratchpad de la sesión). En «FTE EBR - Test» (h40KeXtlWkXxddJT) quedan 2 Word con el aviso «Volver a analizar» (no los toqué).
- Pruebas: `pruebas/unidad/formulas.mjs` (14/14), más analisis 30/30 y hallazgos 20/20.

### Tras «Buscar en mis archivos», los datos encontrados no aparecían hasta recargar la página (08/12/2026, Rise, sin commit)
- Caso: la búsqueda decía «Hay N datos por llenar aquí» y «Ver en el llenado», pero en la ventana del Análisis la pestaña Nuevos seguía con la cuenta de antes (0 si no había nada) y sin esos datos; el resumen «Tus archivos» de Revisión tampoco cambiaba. Recargando, aparecían.
- Causa: la búsqueda agrega los datos a la propuesta en el servidor, pero la pantalla seguía con la propuesta que había cargado. Desde Revisión, «Ver en el llenado» abre el llenado y este recarga al abrirse (por eso ahí sí se veían); en el Análisis, el botón solo cambia a la pestaña Nuevos y mostraba la propuesta vieja.
- Arreglo (en la búsqueda, para cualquier pantalla): `ReviewService.search` recarga la propuesta (`fill.load()`) antes de mostrar el resultado, y cuenta las búsquedas en `searches`; con la ventana del Análisis abierta, `AnalysisService` vuelve a comprobar las observaciones sin volver a cargar la propuesta (`refresh(false, false)`). La pestaña Nuevos del Análisis dice «Cargando los datos de tus archivos…» mientras carga, en lugar de «no traen datos nuevos».
- Probado en el navegador (copia del caso racuay, sin los datos del numeral 19 para que la búsqueda los vuelva a encontrar): en el Análisis, Nuevos pasa de 828 a 831 y la lista baja al numeral 19; en Revisión, «Tus archivos» pasa de 827 a 829.

### Presentaciones (.pptx, .ppt, .odp) se leían con error (08/12/2026, Rise, sin commit)
- Caso: en «FTE EBR - caso racuay» (m5yQ9lNxP06aq3K3), `13_Presentacion_Alternativas_Riesgo_Cronograma.pptx` quedaba en «No se pudo leer el contenido: Collabora respondió 500». Causa: Impress no tiene exportación a texto (`convert-to/txt` da `saveas … savefailed`); Writer y Calc sí, por eso Word y Excel funcionaban.
- Arreglo (`backend/adjuntos.mjs`): las presentaciones llevan `aPdf: true` en TIPOS. Collabora las pasa a PDF (`<id>.pdf`, campo `pdf` del adjunto) y se leen con el mismo camino de los PDF: texto por página (una página = una diapositiva, se avisa al inicio del texto), tablas en columnas e imágenes grandes de cada diapositiva aparte. Si casi no tienen texto, la IA abre la copia en PDF (`rutaDirecta`). `rutaPdf` sirve para el texto, las imágenes y la relectura por `VERSION_TEXTO_PDF`; `quitar` borra la copia. Se agregó `.ppt`.
- Resultado: la presentación del caso dio 7 diapositivas, 2 imágenes (pág. 4 y 6) y 86 datos; el cronograma, que solo está como imagen en la diapositiva 6, salió (inicio marzo 2027, obra 8-17, mobiliario 16-17). Probado también con .odp. La vista previa de presentaciones sigue sin estar (igual que Word).

### Pestaña «Análisis»: todo lo que hay que resolver, en orden y con guía de la IA (08/12/2026, Rise, sin commit)
- Qué es: quinta pestaña del asistente. «Analizar ahora» revisa la ficha, los archivos del usuario, el instructivo y los documentos de la plataforma, y abre una ventana (sobre el panel, con la hoja a la vista) con tres pestañas: **Observaciones** (lo que hay que resolver, numerado en el orden en que conviene, obligatorio), **Nuevos** (datos de los archivos que la ficha no tiene) y **Todos**. «Terminar» con observaciones pendientes pregunta «¿Estás seguro de continuar?» con la lista (cada una lleva a su observación).
- No repite lógica: las observaciones salen de `revisarFicha` (sin llenar, errores, avisos, controles) y de `armarPropuesta` (datos que la ficha tiene distintos, totales que no cuadran) más el estado de los archivos; las correcciones son las de la revisión y «Nuevos» es la pantalla de llenado incrustada.
- Servidor:
  - `backend/llenado/analisis.mjs`: `observacionesDe` (una por cosa que resolver, con `id` estable y `firma`; `enArchivos` dice si la propuesta de llenado trae datos para el punto, con `delPunto` de hallazgos.mjs), `ordenar` (topológico: un control va después del «falta llenar» del que depende; un total, después de su numeral; archivos primero; lo demás en el orden de la ficha) y `guiar` (IA: una llamada por numeral con `plantilla.contextoChat` —instructivo y biblioteca, igual que el chat—, `instruccionesSistema` de la plataforma y la ficha, valores actuales y lo que dicen los archivos; responde JSON con resumen, pasos y dónde conseguir el dato).
  - La IA aquí guía, no propone valores a ciegas: lo dice su instrucción (`REGLAS_ANALISIS`) y los valores que se ofrecen salen de la propuesta de llenado (con cita), del ajuste con fórmulas (`proponerAjuste`, se calcula para cada control en el análisis) o de «Proponer con IA» (se comprueba con las fórmulas).
  - `backend/rutas/analisis.mjs`: GET `/llenado/analisis` (estado de ahora, sin IA, con lo guardado), POST (análisis completo en segundo plano; el avance se lee con GET) y POST `/descartar` («la ficha está bien» en un dato que no concuerda). Guarda guías y ajustes en `storage/adjuntos/<id>/analisis.json` por id de observación y firma: lo que no cambió no se vuelve a pedir a la IA.
- Navegador:
  - `analysis/analysis.service.ts` (estado, sondeo del avance, comprobar de nuevo, terminar), `analysis-tab` (pestaña) y `analysis-review` (ventana). Con la ventana abierta, aplicar un ajuste o llenar datos vuelve a comprobar la lista sola; lo resuelto pasa a «Resueltas».
  - `review/review-point` (nuevo): «Por qué» y la corrección asistida de un punto salieron de review-tab a un componente que usan la revisión y el análisis (su CSS, a `review-point.css`). El estado de cada corrección sigue en ReviewService: es el mismo en las dos pantallas. `ReviewService.setAdjust` muestra un ajuste ya calculado.
  - `fill-review` acepta `[embedded]`: solo la lista y el botón de llenar (que incrustado llena solo lo que se ve). Las pestañas del panel se compactan en un panel angosto (sin iconos) y nunca lo ensanchan.
- Medidas (proyecto «FTE EBR - Test»): 22 observaciones, 15 guías en 9 llamadas, 10 ajustes, 40 s. Ficha vacía: 74 observaciones, 74 guías en 56 llamadas, 104 s. «Comprobar de nuevo» (sin IA) ~9 s.
- Pruebas: `node pruebas/unidad/analisis.mjs` (30/30) y `node pruebas/unidad/hallazgos.mjs` (20/20), sobre todas las plantillas. En el navegador: análisis completo, las tres pestañas, «Verlos en Nuevos» (lleva al grupo), llenar y ver bajar las observaciones solas (74 → 64, 11 resueltas), «la ficha está bien» y deshacer, aviso al terminar, preguntar a la IA; la pestaña Revisión sigue igual.
- Pendiente / a decidir: el bundle inicial pasó el aviso de 500 kB (549 kB; el error es a 1 MB); la guía de «no concuerda» es fija (comparar y elegir), sin IA.

### «Buscar en mis archivos» decía que encontró datos y el llenado salía vacío (08/12/2026, Rise, sin commit)
- Caso (proyecto «FTE EBR - Test», h40KeXtlWkXxddJT): la revisión marca 4.3 (O80) sin llenar; «Buscar en mis archivos» respondía «Encontré 2 dato(s)…» y «Ver en el llenado» abría la pestaña «Nuevos» vacía.
- Causa: la búsqueda se hace por bloque (el 4) y `analizador.buscar` cuenta lo que suma al análisis de cada archivo (campos que ese archivo no tenía). Eran casillas de 4.1 (K70, K71, P70…) que la ficha ya tenía marcadas: la propuesta no las muestra («ya coinciden»). Ningún documento trae los porcentajes de 4.3. El panel hablaba de lo que leyó la IA, no de lo que quedaba por llenar.
- Arreglo (genérico, sin nada propio de una ficha):
  - `backend/llenado/hallazgos.mjs` (nuevo): `resumirBusqueda` compara la propuesta de antes con la de después de buscar y devuelve `pendientes` = { punto, otros, nuevos, distintos, secciones, yaEscritos }. `delPunto` decide si un campo propuesto es del punto: por sus celdas (la del punto y las `entradas` de «Por qué»), por su numeral o subnumeral, o por una tabla de ese numeral (`seccion` o `id` de la tabla).
  - `rutas/llenado.mjs`: `armar()` es la única forma de armar la propuesta (la usa GET /llenado y la búsqueda), así nunca dicen cosas distintas. POST /buscar responde además `pendientes`.
  - `analizador.buscar` devuelve `hallazgos` (ids de campos y tablas que sumó) para contar los que ya estaban escritos.
  - Panel (`review.service.search`): el mensaje sale de `pendientes`. Tres casos: hay datos por llenar (del punto o de otras partes) → «Ver en el llenado»; la IA leyó datos pero ya están en la ficha → lo dice y no ofrece el botón; no leyó nada → como antes.
  - `fill.openReview(pestaña, secciones)`: abre en la pestaña que corresponde (Nuevos / Reemplazan datos / Todos), lleva la lista al grupo del punto y lo resalta; con la propuesta ya al día, si la pestaña pedida está vacía y hay datos en otra pasa a «Todos» (vale para todos los que abren el llenado). `fill.count()` es el único conteo por pestaña.
  - Llenado vacío: si todo lo de los archivos ya está en la ficha, lo dice («N datos coinciden») en lugar de pedir que se suban archivos.
- Pruebas: `node pruebas/unidad/hallazgos.mjs` (20/20, corre sobre todas las plantillas de conocimiento/plantillas). En el navegador, con el caso real: «Revisé 11 archivo(s) en el numeral 4. Lo que traen de ahí ya está escrito en la ficha (4 datos coinciden), y ninguno trae lo que falta aquí: tendrás que llenarlo tú.», sin botón. Con un dato para O80: «Hay 1 dato por llenar aquí: revísalo en el llenado.» y el llenado abre en «Nuevos» con 4.3 a la vista.
- Rise: el servidor corre con `bash arrancar.sh`; Collabora usa la instalación sin root de `../collabora-rise` (lanzador `coolwsd-rise.sh`, rutas en `.env`).

### Código de acceso y prueba en el navegador (08/12/2026, sin commit)
- Variable `ACCESS_CODE` (ver .env.example). Vacía = sin código (local sigue abierto). Con valor: toda la API pide una cookie firmada `ne_acceso` (HttpOnly, SameSite=Lax, Secure en https), que dura `ACCESS_DIAS` (30) días y se renueva sola. Si cambias el código, se cierran todas las sesiones. Hay 8 intentos fallidos por dirección cada 15 min, y cada fallo tarda 0,6 s en responder. Quedan abiertos `/api/health`, `/api/acceso`, WOPI (que usa su propio token por archivo) y los archivos de la página.
  - Backend: `backend/acceso.mjs` y su uso en `handleApi` de server.mjs.
  - Frontend: `core/access.ts` (interceptor y `checkAccess` para los fetch del chat y la guía) y la pantalla de acceso con «Salir» en app.ts.
  - Prueba: `node run/prueba-acceso.mjs` (18/18).
- Probado en Chrome, en un contexto aislado y con ACCESS_CODE=prueba-v1: pantalla de acceso, código mal, código bien, el enlace ?doc= abre la ficha, Collabora funciona con el proxy, Revisión con «Tus archivos», «Reintentar» con un PDF dañado (proyecto de prueba ya borrado), «Salir», y la vuelta a la pantalla de acceso cuando se pierde la sesión.
- Arreglos de la prueba:
  - Collabora 26.04 mostraba a cada usuario nuevo un recorrido de bienvenida, en parte en inglés. `ui_defaults` no lo apaga; editor.ts marca `spreadsheet.onboardingTourSeen` en localStorage, que se comparte porque es el mismo dominio por el proxy.
  - La hora de la revisión sale en 24 h (antes aparecía «a. m..»).
  - Se corrigió la frase de conflictos.
  - Un archivo que no se pudo leer ahora dice qué hacer si vuelve a fallar.
  - popstate ya no deja errores sin atrapar.
- Visto y NO cambiado: la FTE EBR muestra «Este documento tiene enlaces para contenido externo · Conceder» (vínculos a otros libros dentro del formato del MINEDU). Conviene que los usuarios no pulsen «Conceder».

## Integración con ProyectaFácil (Plantillas D1, 2026-12-09)

- `backend/pf.mjs`: con `PF_SECRET` en el .env, ProyectaFácil crea y borra fichas por `/api/pf/fichas` (cabecera `X-PF-Secret`)
  y abre el editor en un iframe con `/api/pf/entrar?t=<token>`; queda una cookie `ne_pf_<id>` (12 h) que solo deja usar
  ese archivo, la guía y el chat de su tipo de ficha. Sin el código de acceso, no ve la lista ni otros archivos.
- `GET /api/files/:id/llenado/avance`: campos llenos / campos (el de la revisión), con caché por mtime.
- Modo incrustado (`frontend/src/app/core/embed.ts`, `features/editor/d1-marco.ts`): sin pantallas de código ni nombre,
  asistente en ventana flotante (arrastrar, agrandar por la esquina, pegar a la izquierda, cerrar), sin la pestaña
  Revisión; mensajes con ProyectaFácil documentados en embed.ts.

### Aviso rojo falso al subir archivos (2026-12-09)
Al subir, la pestaña Archivos mostraba «N archivos no se analizaron por completo» antes de que empezara el
análisis: el archivo quedaba «listo» (leído) en una escritura del índice y recién en otra pasaba a «en cola»,
y la pantalla toma «leído sin análisis» como fallido. Ahora `Adjuntos.analisisInicial` (lo pone server.mjs con
`analizador.estadoInicial`) deja el «en cola» (o «sin-plantilla») en la misma escritura que el «listo», también
en la respuesta de la subida de imágenes. Solo backend; el aviso sigue saliendo para fallas reales.

### Bordes que cambiaban al guardar (2026-12-09)
Las fichas descargadas tenían bordes distintos al formato (grueso→delgado, lados que faltan o sobran). No era
el llenado: Collabora (LibreOffice) reescribe los estilos en cada guardado y cambia bordes aunque no se escriba
nada (convertir la plantilla dos veces con /cool/convert-to/xlsx ya da ~8.400 celdas distintas). Ahora
`backend/xlsx-bordes.mjs` (`restaurarBordes`) devuelve a cada celda el borde del libro de referencia después
de cada PutFile (en segundo plano, en la cola del archivo `enCola`), y la descarga y el GetFile esperan esa cola
(`sinTrabajos`, que además restaura las versiones que aún no lo tuvieron: `f.bordesVersion`).
Referencia: `f.bordesDe = 'plantilla'` (creadas desde el tipo de ficha, y las de ProyectaFácil por `f.pf`) →
formato base; `'original'` (subidas) → copia en `storage/originales/<id>.<ext>`. Registros anteriores sin
ninguna de las dos no se tocan. Solo cambia el borde (se clona el xf con otro borderId): datos, fórmulas,
rellenos, letras y protección quedan como los guardó Collabora. Hoja con otras celdas combinadas → se omite.
Prueba: `diferenciasDeBordes(archivo, base)` debe dar 0 por hoja.

### Análisis general y análisis profundo (2026-12-09)
La pestaña Análisis tiene dos botones:
- **General** (antes «rápido»; el modo interno sigue siendo `rapido`): es el análisis de siempre: observaciones, ajustes y guías.
- **Profundo** (`POST …/llenado/analisis {modo:'profundo'}`, `backend/llenado/profundo.mjs`):
  1. **Alcance:** una llamada a la IA con esfuerzo medio decide, por cada pregunta de `plantilla.json → profundo.alcance`
     (EBR: niveles educativos que interviene el proyecto, K70–K73), si/no/sin-datos con archivo y cita. La cita se
     verifica contra el texto del archivo o las citas de sus datos leídos; si no está, queda «sin-datos» y no se
     deja fuera nada.
  2. **Efectos, sin IA** (`efectosDelAlcance`, se recalculan en cada GET con los valores actuales):
     - observación `clase:'alcance'` si la marca de la ficha contradice el alcance, con `accion` quitar/marcar,
       que el botón escribe con `writeCells`; un texto vacío borra la celda, probado;
     - `fueraDeAlcance` en las faltas de los `numerales` y en los avisos de las `reglas` de lo que no interviene.
       No cuentan como pendientes; se muestran aparte en «No aplican a tu proyecto».
  3. **Veredicto:** una llamada con las observaciones pendientes y sus guías, el avance por numeral, lo escrito, los
     resúmenes de los archivos y la biblioteca (`profundo.consulta`). Devuelve:
     - `estado` lista/casi/no-lista. Queda forzado a no-lista si queda algo duro: falta, error, archivo o alcance;
     - `bloqueantes`;
     - `hallazgos`, siempre con fuente;
     - `noAplican`, que solo cuentan con `completa:true` y fuente, y son una sugerencia que decide el usuario.
       Se exige `completa:true` para que una observación con una parte que sí aplica no salga de los pendientes.
  - Los id internos se limpian de los textos (`sinIds`).
  - Se guarda en `analisis.json → profundo`, con su `firma` de pendientes, para avisar «veredicto de antes de tus
    cambios».
Caso de prueba: _V7pkb5K6j4ils0O («Prueba de servicio nuevo caso de prueba»).
- K70 = X salió de `02_RER…` (un programa con otra I.E. de inicial).
- El profundo dice inicial: no, con la cita de `01_Datos_Generales…`, propone quitar la X y deja fuera 14.2.1 y el
  aviso `benef-inicial`.
- Costo ≈ US$ 0.002 por corrida.
Pendiente: configurar `profundo` en fte-salud.

### Disco lleno: «No se pudo establecer la conexión con el socket…» (2026-12-10)
- **Causa:** el disco compartido de Rise llegó al 100 % (≈970 MB libres). El shim de disco
  (`collabora-rise/shim/espacio-disco.c`) solo engaña a Collabora mientras quedan más de 1 GB libres de verdad; por
  debajo de eso, Collabora rechaza abrir con «Low disk space / Disk-Full» y corta el socket. El navegador lo muestra
  como «proxy mal configurado». Pasó el 10-dic entre 11:45–12:14 y a las 19:37.
- **Restos:** en nuestra instalación sin root, Collabora no borra la carpeta de cada documento cerrado. Había 315
  carpetas en `collabora-rise/run/jails/<instancia>/<16 letras>/` (1,6 GB, ~140 por día). Se borran a mano: las que
  llevan más de 30 min sin cambios. Al reiniciar Collabora también se van.
- **Mensaje claro:**
  - `POST /api/files/:id/session` responde 507 `{codigo:'disco-lleno'}` con la misma regla que Collabora
    (`discoLleno()` en server.mjs);
  - `/api/health` trae `discoLleno`; el editor lo revisa cada minuto y, con la ficha abierta, muestra el aviso
    «Tus cambios podrían no guardarse»;
  - en modo incrustado avisa a ProyectaFácil con `{tipo:'error', mensaje}`, y D1FichaPage lo muestra con «Reintentar».
- **De fondo:** el disco lo llenan otros usuarios o el sistema (~60 GB que no vemos); hay que pedírselo al admin.

## Estado «Solucionado» por observación, «Corregidos» y veredicto según lo marcado (2026-12-10)

Pedido: probar el análisis profundo (5 pruebas) y poner un estado a cada observación: al marcarla
«Solucionado» sale de «Observaciones» y pasa a «Corregidos»; cuando no queda nada pendiente, la herramienta
dice que la ficha estaría lista *según lo marcado*. Vale para el análisis general y el profundo.

**Cómo quedó**
- `analisis.json` guarda `marcadas` (id → firma, igual que `descartadas`: la marca vale mientras la
  observación diga lo mismo) y `corregidas` (historial de observaciones que salieron en un análisis y ya no
  están). Ruta `POST …/llenado/analisis/marcar { id, firma, quitar? }` (409 con un análisis en curso).
- `componer`: cada observación lleva `marcada`; pendientes = sin `descartada`, `marcada` ni `fueraDeAlcance`.
  `resueltas` = `vistas` + `corregidas` que ya no están.
- Pantalla (`analysis-review`): pestañas Observaciones | Corregidos | Nuevos | Todos. Cada observación tiene
  abajo «Estado: Pendiente | Solucionado». «Corregidos» separa «Marcadas por ti» (no comprobadas, se pueden
  devolver a «Pendiente») de «Corregidas en la ficha» (comprobadas). Sin pendientes y con marcadas: caja
  «Todo bien según lo que marcaste» con los números (también en la pestaña Análisis).
- Profundo: las observaciones apartadas se le entregan a la IA como «ya apartadas» (no las cuenta ni las
  menciona); el veredicto guarda `apartadas` y, si queda «lista», el título lo pone la plataforma: «Según lo
  que marcaste, la ficha estaría lista». Un veredicto de antes de los últimos cambios se ve en gris
  («Veredicto anterior»).
- Los hallazgos del veredicto son ahora observaciones (clase `hallazgo`, `hallazgosComoObs`): tienen estado
  y cuentan como pendientes. Con hallazgos el veredicto no pasa de «casi».

**Falsos positivos que destaparon las pruebas (corregidos)**
- `agruparPeriodos` (propuesta.mjs): tras convertir «17 meses» a «6 trimestres» no volvía a comparar con la
  ficha → salían dos «no concuerda» con valores iguales, que además tapaban un descuadre real (el cuadre
  quedaba «pendiente»). Ahora, si la ficha ya dice lo convertido, el dato no se propone.
- «Sus N campos están vacíos» en numerales que tienen los valores de fábrica del formato (p. ej. A5.1,
  factores de conversión): la revisión devuelve `deFabrica` y la observación dice la verdad («tienen los
  valores que trae el formato… confirma»), con `porConfirmar: true` (no es «dura» para el veredicto).
- La IA afirmaba por su cuenta campos vacíos (C13, que el formato calcula; L16, numeral opcional).
  `sostenida()` (profundo.mjs) solo deja pasar esas afirmaciones si la revisión las confirma
  (`revision.vacias`, propiedad no enumerable: campos de ingreso exigidos y vacíos). Un bloqueante que no es
  una observación de la lista pasa a hallazgo (o se descarta si la revisión lo desmiente).
- El resumen ya no dice «dejando de lado…» por cuenta de la IA: eso lo dice la plataforma con sus números.

**Pruebas del 2026-12-10** (fichas de prueba, no las del cliente): Cajaruro y Einstein (EBR, casi llenas),
ficha vacía con los archivos de Cajaruro (creada y borrada), Manchay (salud, sin config de alcance) y el
flujo de marcas en Einstein (14 marcadas → general las conserva → profundo: «lista» con 14 apartadas).
Einstein quedó con sus 14 observaciones marcadas, como muestra. Unitarias: `pruebas/unidad/analisis.mjs`
(48) y `propuesta.mjs` (218). Pendiente: un hallazgo de la IA es una opinión con fuente, no un hecho
comprobado (p. ej. Manchay: «AMPLIACIÓN» frente a terreno nuevo); se muestra como «Hallazgo de la IA».

**Hallazgos de la IA con su celda y sus archivos (2026-12-10, noche)**
- Pedido: que cada «Hallazgo de la IA» cite la celda de la ficha y los archivos que menciona.
- `hallazgosComoObs(hallazgos, { esquema, archivos })` → `ubicar()` (profundo.mjs): celdas que la IA da en
  `celdas` o nombra en su texto, comprobadas contra el esquema (hoja existente; sin hoja, solo campos
  conocidos, resueltos por numeral; un código de numeral como «F2» no es celda) y archivos del usuario que
  nombra (por `archivos` o por nombre en el texto). La cita de un archivo solo se guarda si está de verdad
  en él. Sirve también para veredictos ya guardados (se calcula al mostrar, sin IA).
- La observación del hallazgo lleva `hoja`/`celda` (botón de celda de la cabecera) y `hallazgo.celdas` /
  `hallazgo.archivos`; en pantalla, caja «En la ficha» (botones que llevan a la celda) y «En tus archivos»
  (abre el archivo). Los hallazgos van siempre al final de la lista.
- Probado en una instancia temporal (:5198) con Manchay: I5 y `01_Resumen_Ejecutivo…pdf`.

## Plantillas nuevas (agro, carreteras, saneamiento) y «solo mis archivos» en D1 (2026-12-14)
**Solo archivos propios.** En una sesión que entra desde ProyectaFácil (`req.soloPropios`, server.mjs) la biblioteca no
se lista, no se abre ni se descarga (`/api/plantillas/:id/documentos/…` → 403). El chat cita solo archivos del usuario que
la respuesta nombra (`backend/conocimiento/propios.mjs`) y el análisis va sin fuentes de la biblioteca. El NE suelto con
código de acceso sigue igual. La Guía sí muestra el texto «Qué dice el instructivo».

**Casos de prueba** (`pruebas/<plantilla>/caso-*`, dos por plantilla): carreteras Namora y Lamas; agro Luricocha y
Chontabamba; saneamiento Celendín y Santiago. Se miden con `node pruebas/llenado/evaluar.mjs <caso> [--proyecto id]`.

**Reglas generales nuevas** (todas en `pruebas/unidad/propuesta.mjs`; se aplican al armar la propuesta, así que sirven
también para análisis ya guardados, sin IA):
- `llenado/renglones.mjs`: completa celdas de un renglón leído a medias con el texto del documento (dos filas seguidas
  ancladas como mínimo); una lista (1), (2)… que empezó más abajo va desde la primera fila; una errata «DICE / DEBE DECIR»
  sin ubicar va al único campo con el valor errado.
- `numeradas.mjs`: las listas sin número (8.03, 4.03, 10.02 de agro) ponen el mismo elemento en la misma fila en todos los
  archivos; manda el que trae el cuadro con más columnas y una mención de paso no abre fila (sale un aviso). Un cronograma
  copiado en el sistema hermano que no tiene componentes no se propone.
- `valores.mjs`: «0.5» vale por la opción «0.50» (Excel quita el cero final; antes el factor se perdía sin aviso);
  «Dos carriles» = 2; «(cargo por designar)» no es un dato; una raya no es un 0.
- `propuesta.mjs`: no se proponen «No hay norma técnica…» en «Norma técnica», «no tiene» en un correo o código, una cifra
  suelta en un campo que pide una explicación, un 0 cuya cita no está en el documento, ni el nombre del archivo como dato.
- `alternativas.mjs`: «(solo si no hay alternativa 2)» no convierte al campo en uno de la alternativa 2.
- Plantillas: `llenado.mismos` (campos que el formato pide iguales) y reglas `falta-<celda>` de la institucionalidad.

## Plantilla nueva: saneamiento rural, `fte-saneamiento-rural` (2026-12-22)
Formato e instructivo del MVCS (Oficio 47-2026); fuentes en `conocimiento/fuentes/mvcs/`. Otro formato que el urbano: 18 hojas.
**Fórmulas del formato corregidas** (motivo de cada una en `preparar_base.py`, dict FORMULAS). La que más pesa: con costo sin
proyecto cero (creación, o sin mantenimiento hoy) el formato dejaba celdas vacías y el VAN y la TIR salían mal.
**Casos**: `pruebas/fte-saneamiento-rural/caso-{alonso,paccha,tallan}` (selva por gravedad, sierra con los cuatro sistemas,
costa por bombeo). Se regeneran con `python generar_casos.py`; los totales esperados se calcularon con la propia ficha.
**Resultado con Claude** (haiku; la última vuelta releyó solo los documentos afectados por cada ajuste): alonso 683/683, paccha 1226/1232, tallan 758/764,
sin valores equivocados en lo esperado, pero con celdas de más (8 en tallan, 13 en paccha: una PTAR repetida y cantidades en una fila sin meta, INVE L136:N136); el resto son conflictos entre documentos y la tasa de descuento, que no leyó en paccha. «Revisar y
llenar» escribió y verificó todas las celdas; VAN y TIR iguales a los recalculados aparte en alonso y tallan; en paccha solo la TIR (sin la tasa no hay VAN). Regla `sin-factor-*`: un costo sin su
factor de corrección vale cero en la ficha oficial, sin aviso.
**Probada solo con Claude** (haiku). Con OpenAI usa la misma plantilla y el mismo camino que las demás, pero falta probarla.

**Reglas generales nuevas** (con pruebas en `pruebas/unidad/propuesta.mjs`):
- `llenado/lugares.mjs` + `llenado.porLugar` en la plantilla: cuadros que se repiten por centro poblado; la fila que cita (o
  cuyo título nombra) otro centro poblado va a su cuadro.
- `adjuntos.rutaLectura`: el texto de los adjuntos .txt y .csv no llegaba a las reglas de la propuesta (erratas incluidas).
- `renglones.mjs`: erratas en una sola línea («dice 3.8 l/s; debe decir 3.1 l/s»).
- `numeradas.mjs`: un cuadro con un solo activo también guía su cronograma; una única fecha para todos los intangibles vale
  para cada fila; un activo de otro sistema puesto en un cronograma se quita.
- `extractor.mjs`: dos filas iguales no son repetidas si su rótulo las distingue (supervisión de obra y del componente social).
- `renglones.mjs`: no se completa un renglón que el análisis ya puso en otro cuadro de la hoja. `corregirSuma`: si la nota da la
  suma como comprobación y el valor es un sumando, no se cambia; lee miles con espacio («1 310 + 1 300»).
- En un numeral con muchas filas el pedido va por partes: cada rótulo y cada nota tienen que entenderse sin ver los otros
  cuadros («2.º centro poblado con letrinas», no «la UP 2 de 2.2.3 A»).

## Plantilla nueva: infraestructura de riego, `fte-riego` (2026-12-22, afinada con Claude; con OpenAI falta probarla)
Formato, instructivo y RM 0044-2021-MIDAGRI en `conocimiento/fuentes/midagri/`. Solo mejoramiento de riego por gravedad, entre
750 y 1 860 UIT y con canal de hasta 1 m3/s. 31 hojas visibles; 4 257 campos.
**Lo que hacían las macros ahora son fórmulas** (`preparar_base.py`, cada una con su motivo): balance hídrico (ETo, precipitación
efectiva, Kc), metas, costos, cronogramas y evaluación social. También se corrigen fallas del formato: provincias con un espacio
al final y búsqueda de ubigeo cortada en la fila 200, oferta 0 sin optimización, O&M vacío en la cobertura de 10.01, montos en
«$», compuertas fuera de las listas de 5.02 y con costo 0, imágenes de ejemplo y un botón encima de las metas.
**Comprobaciones sin IA** (Collabora local; máximo 2 conversiones a la vez):
- `pruebas/fte-riego/probar_formulas.py` (contra un cálculo aparte de las macros), `probar_lugares.py` (los 1 873 distritos dan ubigeo).
- `generar_casos.py` y `verificar_casos.py`: casos vicus (costa), zurite (sierra) y shimbillo (selva, una alternativa). Escribe lo
  esperado en la ficha y compara los totales; en zurite y shimbillo difieren por la fe de erratas, a propósito.
**Reglas generales nuevas**: `llenado/porNombre.mjs` + `llenado.filasDe` (la fila de un cuadro se elige por el nombre, p. ej. del
cultivo; con `dentroDe`, por peligro y activo juntos; con `paso`, por bloques); `validacion.catalogo` + `anexos.json → catalogos` (el distrito se escribe como en la lista del formato); en la revisión,
0.8 vale por la opción «0.80»; `formula.mjs` entiende VALUE, FIND, LEFT y MID; erratas «es de X, no de Y» y «no es X sino Y»; `corregirSuma` no toca un
porcentaje cuando la nota solo comprueba que suman 100.
**Llenado con Claude Haiku 5.5** (US$ 2,73 en total, todas las vueltas): shimbillo 610/615, vicus 1 161/1 199, zurite 1 029/1 035.
Lección: una nota que dice «si el documento no dice…» hace que la IA lo repita en su nota y el dato se descarta por «no explícito».
**Límite resuelto el 2026-12-25**: en un PDF, un cuadro cuyo rótulo ocupa dos líneas perdía las columnas vacías (12.02 de vicus, 32
celdas). `pdf-texto.mjs` ya las conserva; el texto sale bien, pero vicus no se ha vuelto a llenar con IA.
En la plataforma: migración `2026-12-22-000117` (código `FTE-INFRA-RIEGO-D1`, nace archivada).

## Plantilla nueva: centros infantiles de atención integral (CIAI, cuidado diurno), `fte-ciai` (2026-12-23, afinada con Claude; con OpenAI falta probarla)
Formato, instructivo e informe de aprobación del MIDIS (agosto de 2024), lineamientos de IOARR y RM de brechas en
`conocimiento/fuentes/midis/`. Solo CIAI existentes y hasta S/ 5 000 000 (instructivo 7.6; su nota 19 dice S/ 3 450 000). 1 736 campos.
**Fallas del formato corregidas** (motivo de cada una en `preparar_base.py`): años de calendario, metros lineales sumados a m2, O&M sin
proyecto que no se restaba, alternativas sin costo con ahorro, alternativa 3 una fila más arriba, área mínima de la sala de usos
múltiples vacía, listas de otra columna, fechas y cantidades sin su formato, valor de la brecha como «###».
**Ubigeo**: `anexos.json → catalogos.ubigeo` («código | distrito | provincia | departamento»); se acepta el código o los tres nombres en
cualquier orden y se escribe el código (`valores.mjs`: `codigosPorNombre`, `citaNombraCodigo`). Solo el distrito no basta: hay homónimos.
**Comprobaciones sin IA** (Collabora local; máximo 2 conversiones a la vez): `probar_formulas.py` (ejemplo resuelto oficial: 0 diferencias
sin explicar), `generar_casos.py` y `verificar_casos.py` (catacaos, costa; challhuahuacho, sierra; yarinacocha, selva: totales, VAC y costo
por beneficiario iguales a un cálculo aparte). Las peticiones a OpenAI de las otras siete fichas no cambian ni un byte.
**Reglas generales nuevas** (valen para todas las fichas; ninguna cambia lo que ya proponían los 21 análisis guardados de las otras):
- `renglones.mjs`, `completarPorRotulo`: filas que la IA se saltó en un cuadro de rótulos fijos o en la hoja gemela de otra alternativa.
- `valores.mjs`: `opcionAbreviada` (opción larga cortada, solo su código o marcada con «X»), `respuestaDeLaNota` y `respuestaDeLaCita`
  (puso «Sí» y el renglón citado dice «No»), `textoTrasRotulo`, `lineaQueNombra`. En `propuesta.mjs`, una fecha corregida va primero.
- `llenado.marcas` (plantilla.json): celdas de una sola opción que se marcan si hay dato en otra (causa directa por la indirecta).
- Solo Claude (`AJUSTES_CLAUDE.releerVacias`): los numerales que quedan sin ningún dato se piden otra vez, sin los totales de control.
**Llenado con Claude Haiku 5.5** (≈ US$ 3,1 en total; unos US$ 0,40 por ficha analizada), vuelta final con el código definitivo: catacaos
568/568, challhuahuacho 385/385, yarinacocha 630/632. La vuelta anterior se escribió en el Excel desde la web (1 593 datos verificados) y
los totales difieren de los documentos justo en las erratas y en el equipo de cocina
recotizado de yarinacocha. De una vuelta a otra Haiku varía: revisar siempre los faltantes.
Lecciones: la IA ve las opciones cortadas a 60 caracteres (si dos se distinguen más adelante, la nota debe decirlo); una nota «copia
todas las filas» en un cuadro repetido por fases las copia en todas.
**Límite conocido**: el cronograma del formato es trimestral; uno mensual no se reagrupa (su plantilla.json no declara `periodos.montos`; ver `agrupar.mjs`). Si dos archivos traen las etapas del proyecto,
el calendario general puede colarse como filas de más en 12.01.
En la plataforma: migración `2026-12-23-000118` (código `FTE-CUIDADO-DIURNO-D1`, nace archivada).

## Plantilla nueva: centros de salud mental comunitaria (CSMC), `fte-salud-mental` (2026-12-25, afinada con Claude; con OpenAI falta probarla)
Formato, instructivo, informe de aprobación (D000011-2026-OGPPM-OPMI-MINSA, 12/01/2026) y sustento en `conocimiento/fuentes/minsa/`.
CSMC existentes o nuevos hasta S/ 10 000 000, horizonte de 13 años. 3 036 campos en 7 hojas. Normas: NTS 138, 110 y 113, RM 686-2024,
637-2024 y 176-2014, Leyes 30947 y 30885. El Programa Médico Funcional aprobado es obligatorio.
No se pudo comprobar que el formato sea idéntico al publicado hoy por el MEF (su web pide captcha); podría haber una NTS más nueva.
**Formato** (motivo de cada arreglo en `preparar_base.py`): el oficial viene lleno con un CSMC real (nombres y mapas: vaciados).
El cronograma físico muestra dos decimales (0.2 se veía «0»). Se dejan como están: la doble cuenta de PDE R37–R39, el «2024»
fijo de PDE C10 y los `#REF!` de fábrica, que solo están en las hojas ocultas DEM y DE*.
**Comprobaciones sin IA** (Collabora local; máximo 2 conversiones a la vez): `probar_formulas.py`, `generar_casos.py` y
`verificar_casos.py` (sunampe, costa, 12 meses; huanta, sierra, 9 trimestres; moyobamba, selva, 15 meses → 5 trimestres).
**Reglas generales nuevas** (los 29 análisis guardados de otras fichas proponen lo mismo que antes):
- `pdf-texto.mjs`: tablas con bordes leídas por sus líneas dibujadas (celdas de varios renglones, casillas vacías). 116 PDF: ni una
  letra perdida. `VERSION_TEXTO_PDF` = 3: un PDF ya subido se vuelve a leer al reanalizarlo. Sin bordes, como antes.
- `llenado/agrupar.mjs`: si el cronograma del documento tiene más periodos que columnas la ficha, suma los montos (`periodos.montos`).
- `llenado/matriz.mjs` + `llenado.matrices`: cuadros «servicio × establecimiento» cuya columna depende de un código escrito en otra
  celda, quizá de otro archivo. La IA no puede saberlo; se resuelve por código, sin gasto. Solo si el encabezado trae los códigos.
- `alternativas.mjs`: una línea vale para las dos alternativas si el cuadro tiene una columna por cada una o si la frase que sigue dice
  que son los mismos. Un número con la nota «de la alternativa 2» no va en la 1.
- `propuesta.mjs`: `copiasEntreGrupos` mira cuántos cuadros iguales trae el documento; `sumaDeOtrasFilas` quita la suma de montos que
  ya tienen su fila; un lugar (`validacion.catalogo`) puede repetirse en dos filas; menos ceros y guiones descartados de más.
**Llenado con Claude Haiku 5.5** (US$ 2,09 en total, tres vueltas; unos US$ 0,23 por ficha): la 3.ª, con las reglas finales aplicadas a
ese mismo análisis: moyobamba 783/783, huanta 1 213/1 226, sunampe 1 296/1 305. Sunampe se escribió desde la web: 1 310 datos
verificados, revisión sin errores. Lo que falta varía de una vuelta a otra (a Haiku se le salta un cuadro): revisar los faltantes.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas y del tamaño de las otras fichas); sin gasto.
En la plataforma: migración `2026-12-25-000119` (código `FTE-CSMC-D1`, nace archivada).

## Plantilla nueva: Formato N° 06-A, ficha técnica general simplificada, `ftg-6a` (2026-12-25, afinada con Claude; con OpenAI falta probarla)
Primera ficha GENERAL: vale para cualquier sector que no tenga ficha propia, hasta 750 UIT (S/ 4 125 000 con la UIT 2026 de S/ 5 500).
Formato oficial y Directiva 001-2019-EF/63.01 en `conocimiento/fuentes/mef/`. 1 990 campos en 14 hojas, 149 reglas de revisión.
No se encontró un 06-A más nuevo ni su instructivo oficial; la web del MEF pide captcha, así que no se comprobó que el archivo sea idéntico
al publicado hoy. Las indicaciones por numeral (`indicaciones.md`) son propias y citan la Directiva y la Guía General.
**Formato** (motivo de cada arreglo en `preparar_base.py`): sin macros ni hojas auxiliares, cuadros ampliados (10 localidades, 5 causas,
5 componentes, 12 periodos), celdas combinadas donde el texto no cabía, columnas de montos más anchas.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA**: `probar_formulas.py` (12 errores a propósito, cada uno hace saltar su regla), `generar_casos.py` y
`verificar_casos.py`: nasca (costa, 10 meses, 13 archivos, fe de erratas), quillabamba (sierra, 8 bimestres, costo-beneficio), pucallpa
(selva, 18 meses → 6 trimestres, datos que faltan) y moquegua (control: se llenó cuando el resto ya estaba afinado; 5 cuatrimestres).
**Motor** (`llenado/porCuadro.mjs`, solo si la plantilla lo pide; las 32 fichas guardadas de otras plantillas proponen lo mismo):
- `filasDe[].juegos[].grupo/filas`: las acciones de un archivo que no nombra los componentes van a su componente.
- `filasDe[].totales`: el cronograma se lee por el nombre de la acción y se comprueba con su costo o su meta; agrupa meses en trimestres.
- `cronogramas`: lo mismo para filas con nombre fijo (gestión, expediente, supervisión, liquidación).
- `deOtroCuadro`: una medida del cuadro de riesgos o de impactos no se suma además como acción de 8.01.
- `conCifras`: un archivo que solo menciona el servicio no agrega una fila sin cifras a demanda, oferta o brecha.
- `ubigeos`: el código sale de los nombres de la fila. `fechas`: un cronograma de montos no da fechas de actividades.
- `soloSi`: nada para la alternativa 3 si nadie la describe. `literales`: gana la frase del documento a la que arma la IA.
- `valores.mjs`: «Nasca» y «Echarati» se reconocen como el catálogo los escribe (Nazca, Echarate).
**Con Claude** (US$ 1,22 de un tope de 5, cuatro casos). Con el motor final y sin valores falsos: pucallpa 318/318 y moquegua 403/403 en una
vuelta limpia; nasca 518/519 y quillabamba 566/567 (lo que falta es un conflicto entre dos frases que sí están en los documentos).
Nasca se llenó también desde la web: 519 escritos y verificados, totales iguales a los del documento. Entre vueltas Haiku varía un poco
(en una pasada dejó pucallpa en 315/318): revisar los conflictos y los faltantes.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas); sin gasto.
En la plataforma: migración `2026-12-25-000120` (código `6A-D1`, nace archivada).

## Plantilla nueva: Formato N° 06-B, ficha técnica general de baja y mediana complejidad, `ftg-6b` (2026-12-25, afinada con Claude; con OpenAI falta probarla)
Para cualquier sector sin ficha propia, cuando el proyecto pasa de 750 UIT (S/ 4 125 000 con la UIT 2026) y el Anexo 10 lo clasifica
como de baja o mediana complejidad; desde 407 000 UIT corresponde perfil. Formato, instructivo oficial y Anexo 10 en
`conocimiento/fuentes/mef/`. 4 012 campos, 124 numerales, 195 reglas de revisión: es la ficha más grande hasta ahora.
La web del MEF bloquea la descarga automática del Excel: no se comprobó que sea idéntico al publicado hoy.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA**: `probar_formulas.py` (cada error a propósito hace saltar su regla), `generar_casos.py`, `verificar_casos.py`:
ayaviri (camal), tarapoto (centro cultural nuevo: sección 3 vacía, fe de erratas), ica (seguridad ciudadana), huaraz (terminal terrestre).
**Motor** (`llenado/porCuadro.mjs`, solo si la plantilla lo pide; las 42 fichas guardadas de otras plantillas proponen lo mismo):
- `porProceso`: los activos de 8.03 van en la fila de su proceso, su tipo de factor y su opción, leídos del cuadro del documento.
- `conCifras[].min/manda`: el archivo que trae el cuadro completo va antes que el que solo menciona una cifra suelta.
- `enSuPeriodo`: el año de cada reposición sale del encabezado (la IA cuenta mal las celdas vacías).
- `conNombre`: una medida o un monto sin el nombre de su fila no compite con el archivo que sí la nombra.
- `enDos`: «acción / acción» se reparte en las dos celdas de la ficha.
- `renglones.mjs`: una línea ya ubicada en una fila no se copia a la de al lado; «es Alta, no Media» se entiende como fe de erratas.
**Con Claude** (US$ 2,18 de un tope de 5, cuatro casos y dos vueltas limpias). La primera dio 96–99 %; la segunda, reevaluada con un último ajuste (8.03) y sin
valores falsos: ayaviri 1195/1196, tarapoto 961/961, ica 1151/1151 y huaraz 1314/1314. Quedan dos cosas menores: un «No» que se deja en
blanco (11.02, ayaviri) y una contradicción que solo aparece en una frase suelta del pptx y no se avisa (impacto de un riesgo, ica).
Huaraz se llenó también desde la web: 1355 campos escritos y verificados en 98 s, fórmulas iguales a las del documento y revisión sin
errores ni avisos. Entre vueltas Haiku varía un poco: revisar los conflictos y los faltantes.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas); sin gasto.
En la plataforma: migración `2026-12-25-000121` (código `6B-D1`, nace archivada).

## Plantilla nueva: Formato N° 07-C, registro de IOARR, `ioarr-7c` (2026-12-25, afinada con Claude; con OpenAI falta probarla)
Inversiones de optimización, ampliación marginal, reposición y rehabilitación, de cualquier sector. Un activo de más de 75 UIT
(S/ 412 500 con la UIT 2026) va en el registro completo (D, E y F); los de 75 UIT o menos, en el simplificado (G); la inversión masiva,
siempre en el completo. Formato y Lineamientos en `conocimiento/fuentes/mef/`; guía de mercados en `fuentes/produce/`.
1 332 campos, 39 numerales, 89 reglas de revisión.
**Por comprobar**: la web del MEF bloquea la descarga automática (no se comprobó que el Excel sea idéntico al publicado hoy) y los
Lineamientos usados son los de junio de 2020: el sitio anuncia cambios de junio de 2025. Cada año cambia la UIT: actualizar los montos
de 75 y 750 UIT en `plantilla.json` (`porMonto.tope`, reglas y notas) y en las indicaciones.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA**: `probar_formulas.py` (cada error a propósito hace saltar su regla), `generar_casos.py`, `verificar_casos.py`. Nueve casos:
tarma, abancay, loreto (masiva, 16 escuelas), ayabaca (solo simplificado), ilo (terreno e interferencias), chota, salaverry (equipo mayor),
chincha y juliaca (control: se llenó cuando el resto ya estaba afinado).
**Motor** (solo si la plantilla lo pide; las 50 fichas guardadas de otras plantillas proponen lo mismo):
- `porMonto.mjs` (nuevo, `llenado.porMonto`): los documentos traen todos los activos juntos y cada archivo no conoce los costos de los otros.
  Se juntan en el registro completo, se ordenan por su nombre y al final cada uno pasa al suyo según su costo, con sus cronogramas y su
  mantenimiento. También quita las partes de un tipo de IOARR que no hay. Con la ficha ya escrita se ordena sobre los dos registros juntos.
- `porCuadro.mjs`: `hastaNumero` (años de más) y `conNombre[].porCita` (un monto anual sin decir de qué activo es).
- Generales: columnas que el PDF juntó («Mes 6 Mes 7»), errata que nombra el mes, segunda hoja de una lista escaneada, frase cortada en
  la cita y la misma frase escrita para dos activos.
**Con Claude** (US$ 0,80 de un tope de 5). Con el motor final, los nueve casos al 100 % (1 295 celdas) y sin valores falsos; juliaca salió
163/163 a la primera. Chincha dio 89 % en su primera lectura y sirvió para corregir tres fallas. Tarma y chincha se llenaron también desde
la web: 152 y 202 campos escritos y verificados en 12 y 15 s, fórmulas iguales a las de los documentos. La revisión solo pide marcar si hay
decreto supremo, que esos documentos no dicen. Entre vueltas Haiku varía un poco: revisar los conflictos y los faltantes.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas); sin gasto.
En la plataforma: migración `2026-12-25-000122` (código `7C-D1`, nace archivada).

## Plantilla nueva: Formato N° 07-D, registro de IOARR en estado de emergencia, `ioarr-7d` (2026-12-26, afinada con Claude; con OpenAI falta probarla)
Las mismas inversiones del 07-C, para una emergencia del artículo 137 de la Constitución (orden interno, catástrofe, graves circunstancias).
Por peligro inminente o desastres va el 07-E (`ioarr-7e`). Pide el decreto que declara la emergencia y, si se registra hasta 30 días
después de vencida, el sustento. Se ejecuta en un año, prorrogable otro. No pide brecha ni mantenimiento por año.
1 009 campos, 33 numerales, 69 reglas de revisión. Formato y R.D. 0002-2023-EF/63.01 en `conocimiento/fuentes/mef/`.
**Por comprobar**: la web del MEF bloquea la descarga automática (no se comprobó que el Excel sea idéntico al publicado hoy). El
D.S. 199-2026-EF (22/09/2026) anuncia nuevas disposiciones de la DGPMI para inversiones en emergencia; no se encontraron publicadas.
Cada año cambia la UIT: actualizar 75 y 750 UIT en `plantilla.json` (`porMonto.tope`, reglas y notas) y en las indicaciones.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` (usa el del 7C, con sus propias filas) y `generar.py`.
**Comprobaciones sin IA**: `probar_formulas.py` (cada error a propósito hace saltar su regla), `generar_casos.py`, `verificar_casos.py`.
El motor de casos carga el del 7C. Ocho casos: callao, trujillo, juanjui (masiva, 14 establecimientos), ilave (JASS, registro fuera de plazo),
kimbiri (solo simplificado), estrecho (equipo mayor), y de control tambopata y pataz (masiva).
**Motor** (las 50 fichas guardadas de otras plantillas y las 19 del 7C proponen lo mismo):
- Erratas: «no es X sino Y, y ese es también su monto en el mes 6» corrige el costo y el mes; la errata sigue al dato que corrige cuando
  las filas se ordenan por su nombre (con la ficha ya llena caía en otro activo).
- Fechas de `fechas`: no compiten las deducidas de un cronograma citado con «…» ni el inicio general de la obra puesto en cada fila.
- Dos marcas de una frase que el PDF partió en dos renglones.
**Con Claude** (US$ 0,64 de un tope de 5). Con el motor final, los ocho casos al 100 % (867 celdas) y sin valores falsos; en su primera
lectura los de control dieron 98 % (tambopata) y 100 % (pataz). Callao y tambopata se llenaron también desde la web: 113 y 123 campos
escritos y verificados, fórmulas iguales a las de los documentos y revisión sin errores ni avisos. Queda una cosa menor: en tambopata, una
capacidad distinta que solo aparece en una frase suelta de un escaneado no se avisa como conflicto (se propone la del cuadro).
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas); sin gasto.
En la plataforma: migración `2026-12-25-000123` (código `7D-D1`, nace archivada).

## Plantilla nueva: Formato N° 07-E, IOARR por peligro inminente u ocurrencia de desastres, `ioarr-7e` (2026-12-26, afinada con Claude; con OpenAI falta probarla)
El último de los formatos generales. Por peligro inminente: ampliación marginal de la edificación u obra civil y rehabilitación. Por desastres:
rehabilitación (solo infraestructura) y reposición. Se aprueba durante la emergencia o hasta 30 días después con sustento; se ejecuta en un año,
prorrogable otro. Una sola hoja (`Formato 02 IOARR`), 753 campos, 16 numerales, 42 reglas; sin brecha, financiamiento ni registro simplificado.
La ficha amplía los cuadros a 15 activos, 18 meses y 4 localizaciones, y agrega la fila del sustento fuera de plazo.
**Normas**: R.D. 0002-2023-EF/63.01 (manda sobre la nota del Excel, que aún dice 6 meses), D.S. 199-2026-EF y Lineamientos del Minedu para el
FONDES (marzo de 2026; su límite de 40 % de la unidad productora es solo para educación: está en las reglas del asistente, no en la revisión).
**Por comprobar**: la web del MEF bloquea la descarga automática (no se comprobó que el Excel sea idéntico al publicado hoy ni se leyeron sus
instructivos de 2019). El D.S. 199-2026-EF anuncia nuevas disposiciones de la DGPMI; no se encontraron publicadas.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` (usa el del 7C) y `generar.py`.
**Comprobaciones sin IA**: `probar_formulas.py`, `generar_casos.py`, `verificar_casos.py`. El motor de casos usa las ayudas del del 7C.
Ocho casos: piura (colegio inundado), chosica (peligro inminente), oyon (carretera, más de 10 millones), acobamba (JASS, fuera de plazo, núcleo
ejecutor), moquegua (hospital, 13 activos), camana (riego, tres localizaciones), y de control lambayeque (obras por impuestos) y tarata.
**Motor** (119 fichas guardadas de otras 11 plantillas proponen lo mismo que antes):
- `conCifras.manda`: el archivo con los costos también pone el orden de las filas. Una memoria que describía «topes» y «estribos» daba más filas,
  tapaba dos activos y corría sus cronogramas.
- `conCifras.discuten` (nuevo, solo en el 7E): otra cantidad para el mismo activo, en la misma unidad, sale como conflicto en vez de descartarse.
  6A, 6B, 7C y 7D siguen descartándola sin aviso; se puede activar igual en sus `plantilla.json`, probando antes.
- Erratas: dos correcciones en una línea («… no es A sino B; por eso su monto en el mes 5 no es C sino D»); antes se perdía la primera.
**Base**: el Excel oficial trae letra blanca en el código y las localizaciones de la unidad productora (lo escrito no se veía); `preparar_base.py`
la quita. Se buscó lo mismo en las demás plantillas: solo en la agropecuaria (`fte-adp`), H584 y H658 de «COSTO TOTAL»: son las celdas enlazadas a una
casilla, no un dato (corregido el 2026-12-26, ver «Arreglos en riego y agropecuaria»).
**Con Claude** (US$ 0,85 de un tope de 5). Con la versión final, los ocho casos al 100 % (849 celdas) y sin valores falsos. En su primera
lectura los de control dieron 99 % (lambayeque: la errata de arriba) y 100 % (tarata). Lambayeque y moquegua se llenaron también desde la web:
113 y 163 campos escritos y verificados, totales iguales a los de los documentos y revisión sin errores ni avisos. En lambayeque el análisis
señala que el total del documento (4 742 100) no es el de la ficha (4 755 100): es correcto, la errata cambia un costo y no el total.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas; las de otras seis plantillas no cambian); sin gasto.
En la plataforma: migración `2026-12-26-000124` (código `7E-D1`, nace archivada).

## Plantilla nueva: defensas ribereñas, `fte-defensa-riberena` (2026-12-26, afinada con Claude; con OpenAI falta probarla)
FTE «Protección en riberas de río» v1.2 (Minagri): creación o recuperación del servicio, dos alternativas, hasta 20 unidades productoras en riesgo y
costos evitados. 3696 campos, 82 numerales, 18 reglas del asistente. Fuentes en `conocimiento/fuentes/midagri/` (formato, instructivo y R.M.).
**Normas**: R.M. 0115-2020-MINAGRI (reemplaza a la R.M. 436-2018), para los tres niveles de gobierno. El Clasificador vigente (Anexo 02,
R.D. 0003-2022) pone la tipología 257 «Defensas ribereñas» y el indicador 384 en el sector **PCM**; el Excel trae de fábrica el sector Agricultura
y el nombre antiguo del indicador. No se cambió el Excel: lo avisa el asistente.
**Base**: `preparar_base.py` corrige errores del Excel oficial (todos en su lista FORMULAS, con el motivo); los principales: la numeración de las acciones excluyentes (PROBLEMA-OBJETIVO U y AD, filas 104
a 133: en una alternativa sin acciones excluyentes, ninguna acción pasaba a metas ni a costos), INGRESOS CT F584 y F658, y EVALUACION SOCIAL H32. El de las excluyentes
estaba también en `fte-riego` y `fte-adp`: corregido (sección siguiente). Los `#DIV/0!` de GESTIÓN vienen de fábrica, en filas ocultas.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA**: `probar_formulas.py`, `probar_lugares.py`, `generar_casos.py`, `verificar_casos.py` (en `pruebas/fte-defensa-riberena/`).
Cuatro casos inventados: morropon (12 documentos, dos alternativas, agrícola), ambo (urbano, una alternativa, foto y escaneado), lamay (3 documentos,
dos alternativas) y, de control, juanjui (recuperación). En una foto las frases largas se cortan por la derecha: van en tabla.
**Motor** (en 135 fichas guardadas de las demás plantillas solo cambian el orden de un conflicto en una de riego y citas en cuatro del 6A):
- `gemelas`: la fila idéntica en los cuadros de las dos alternativas se copia a su pareja vacía.
- `sinRepetir`: una obra que ya es acción de la alternativa no va además como medida de reducción del riesgo.
- `cronogramasDe`: la fila del cronograma que la IA se saltó se lee del cuadro del documento, por el nombre de la acción, solo si las demás filas
  del cuadro coinciden con lo que ella dio.
- `filasPorNombre`: junta la fila partida en dos; `notaDudosa`: ya no descarta por notas que solo hablan del orden de las filas.
- `validar`: una columna de códigos de acción solo acepta códigos. «Ninguna» en las excluyentes contaba como acción y corría una fila las
  metas, los costos y los cronogramas (vale también para riego y agropecuaria).
**Con Claude** (US$ 4,01 de un tope de 5). Juanjui (control) dio 96 % en su primera lectura, antes de los ajustes. Con lo guardado de las últimas
lecturas y la versión final: juanjui 474/474, lamay 472/472, ambo 412/412 y morropon 907/910, sin valores falsos. Las dos últimas lecturas desde cero
destaparon tres fallos ya corregidos (el «Ninguna» de arriba, un costo de sostenibilidad tomado como costo evitado y una cantera repetida); tras
corregirlos solo se releyeron los documentos afectados. Lo que falta en morropon: los porcentajes de una acción de la alternativa 2 en 12.02 (la IA
a veces se salta una fila). Conflicto conocido en ambo: una cota dicha en una frase suelta no se lee.
Lamay y morropon se llenaron desde la web: 565 y 931 campos escritos y verificados, sin errores en la revisión; el único aviso es el VAN social
negativo, que en esos casos es cierto.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas; las de riego, 6B y 7C no cambian); sin gasto.
En la plataforma: migración `2026-12-26-000125` (código `FTE-DEFENSA-RIBERENA-D1`, nace archivada).

## Plantilla nueva: riego tecnificado (riego parcelario), `fts-riego-tecnificado` (2026-12-26, afinada con Claude; con OpenAI falta probarla)
Ficha Técnica Específica Simplificada «Mejoramiento del Sistema de Riego Parcelario» (hasta 750 UIT). 848 campos, 71 reglas del asistente y nueve
totales que se cotejan con los documentos. Fuentes en `conocimiento/fuentes/midagri/` (formato, instructivo, R.M., ley y reglamento nuevos).
**Normas**: R.M. 0044-2018-MINAGRI. La Ley 28585 que citan el formato y el instructivo quedó derogada por la Ley 32437 (11/09/2025); su reglamento es
el D.S. 002-2026-MIDAGRI: obras comunes hasta 100 %, parcelarias hasta 80 % (hasta 100 % con 2 ha o menos) y tope de 20 UIT por productor. El
formato no se cambió: lo dicen la guía y las reglas del asistente.
**Base**: `preparar_base.py` corrige el Excel oficial (lista FORMULAS, con el motivo): vínculos a otros libros y `#REF!`, la reposición siempre en el
año 5, la meta de módulos que no contaba, cultivos que no sumaban y áreas que había que escribir dos veces. Las hojas del cálculo hídrico (Oferta, Kc,
Demanda, Balance), que el formato oculta, quedan a la vista. El rojo de las celdas es del formato: «datos que deberá ingresar el profesional».
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA** (en `pruebas/fts-riego-tecnificado/`): `probar_formulas.py`, `generar_casos.py`, `verificar_casos.py`. Cuatro casos inventados:
tarma (12 documentos, aspersión y goteo, fe de erratas), chao (goteo con bombeo eléctrico, dos alternativas), zurite (multicompuertas, un
escaneado) y, de control, bagua (cacao, cultivo permanente, 3 documentos).
**Motor** (149 fichas guardadas de las demás plantillas, 972 documentos: ninguna cambia):
- `plantilla.mjs`: el catálogo de distritos también vale para un campo de la hoja principal (antes, solo en las anexas).
- `ubigeosPorNombre`: los nombres del lugar pueden estar uno debajo de otro (celdas completas, no solo columnas).
- `deSuFila` (`extractor.mjs`): una celda sin prefijo («G23» = 128) que sale de la línea que ya llenó su fila en el anexo es del anexo.
- `completarPorRotulo`: el encabezado de un cuadro («Organización | Nombre») no es un dato.
**Con Claude** (US$ 1,20 de un tope de 5; unos US$ 0,08 por caso). Última lectura desde cero de los cuatro casos: 1 747 de 1 748 celdas bien, ninguna mal ni inventada; la
restante es un conflicto con la opción buena en segundo lugar (método de riego actual, chao). Bagua dio 417/418 en su primera lectura, con un dato
falso; de ahí salieron la regla del encabezado y dos notas (25.2 y 23.2). De una lectura a otra varían uno a tres campos de texto. `conCifras` (nombres de
los cultivos) se añadió después y se comprobó con lo ya leído.
Tarma y chao se llenaron desde la web: 443 y 459 campos escritos y verificados; iguales a los documentos, totales incluidos, sin avisos en la revisión.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas; las de ribereñas, 6B, riego y salud mental no cambian); sin gasto.
En la plataforma: migración `2026-12-26-000126` (código `FS-RIEGO-TEC-D1`, nace archivada).

## Plantilla nueva: limpieza pública, `fte-limpieza-publica` (2026-12-26, afinada con Claude; con OpenAI falta probarla)
Ficha Técnica Estándar y/o Simplificada «Servicio de limpieza pública» (MINAM, hasta 15 000 UIT). 5 244 campos en nueve hojas, 67 reglas del asistente y
catorce totales que se cotejan con los documentos. Fuentes en `conocimiento/fuentes/minam/` (formato, instructivo, dos R.M. y Formato 04-A).
**Normas**: R.M. 101-2018-MINAM aprueba la ficha y el instructivo. La R.M. 00213-2024-MINAM cambió los indicadores de brecha: el que trae escrito el
formato (U12) ya no está vigente; no se cambió, lo dicen la guía y las reglas del asistente. La Ley 32212 (2024) modificó el D.Leg. 1278.
**Base**: `preparar_base.py` corrige unas 550 fórmulas del Excel oficial, con el motivo de cada una: tasa social de descuento vacía (8 %), viáticos de los dos
tipos de barrido cobrados a la vez, años corridos, precios de otra fila, partidas que no sumaban y la lista perdida de la impermeabilización (P. Relleno
Sanitario, B178). Solo se avisa, sin cambiarlo: el cierre parcial (fila 651) no entra al total de operación, y el personal de O&M se multiplica por personas
sin los 12 meses, por eso su costo unitario tiene que ser ANUAL (campo, guía y regla `personal-anual` lo dicen).
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA** (en `pruebas/fte-limpieza-publica/`): `probar_formulas.py` (cuatro situaciones llenadas al azar contra una cuenta aparte),
`generar_casos.py` (de dos en dos: usa Collabora) y `verificar_casos.py`. Cuatro casos inventados: coracora (manual, 9 documentos, fe de erratas), chulucanas
(más de 10 mil habitantes, barrido mixto, plantas semimecanizadas, 9 documentos), nauta (solo recolección, gestión y educación) y, de control, chuquibamba.
`esperado.json` anota como vacías todas las cantidades y precios que el caso no trae: sin eso no se veía que un presupuesto se inflaba.
**Motor** (136 fichas guardadas de las demás plantillas: ninguna cambia). Opciones nuevas de `plantilla.json` → `llenado`, en `sinDeducidos` (`porCuadro.mjs`):
- `porCodigo`: dos partidas de igual nombre; el renglón va en la que tiene su código (se repetían y sumaban S/ 258 246 de más en coracora).
- `soloSi` con `es` y `propia`: el cuadro de un tipo de planta, relleno o barrido no se llena si el elegido es otro.
- `sinRotulo`: «Otros (especifique)» no lleva lo que ya tiene fila propia. `menosSi`: el precio de reposición cede ante el de compra.
- `rutas/llenado.mjs` lee también las hojas de cálculo donde están los totales de control (antes decía «la ficha suma 0»).
**Con Claude** (US$ 4,46 de un tope de 5; entre US$ 0,15 y 0,40 por caso). Última lectura de cada caso con el motor final: 3 931 de 3 932 celdas bien, ninguna ausente ni
inventada; la restante es un conflicto con la opción buena en segundo lugar (termómetro, coracora). Solo nauta se leyó desde cero con las notas
finales (369/369). De una lectura a otra varían hasta media docena de marcas de acciones (2.6 y 3.4).
Coracora, chulucanas y chuquibamba se llenaron desde la web: totales iguales a los documentos en coracora (10) y chuquibamba (12, sin un solo aviso).
La fila repetida del «sistema contable» (2.º renglón = sistema de costeo) se corrigió después y se comprobó solo con lo ya leído.
**OpenAI**: probado solo contra un servidor simulado (peticiones bien formadas); sin gasto.
En la plataforma: migración `2026-12-26-000127` (código `FTE-LIMPIEZA-PUBLICA-D1`, nace archivada).

## Nombres de personas en las fichas en blanco (2026-12-26)
Los formatos oficiales traen nombres de quienes los editaron. `conocimiento/plantillas/quitar_nombres.py <base> <ENTIDAD>` pone la entidad en los autores de
los comentarios y en las propiedades del archivo, y quita la carpeta de guardado (llevaba el usuario de Windows) y un correo oculto; no toca las demás partes.
Las 17 bases quedaron limpias. Es un paso de `preparar_base.py` en fte-adp, fte-ciai, fte-defensa-riberena, fte-mtc-carreteras, fte-riego y los dos
saneamientos; fte-ebr (MINEDU) y fte-salud (MINSA) no tienen ese script: correr la herramienta a mano si se reemplaza su base. Solo vale para fichas nuevas.
Los formatos oficiales de `fuentes/` se guardan tal como los publica cada entidad.

## Arreglos en riego y agropecuaria (2026-12-26, sin IA)
**Riego** (`fte-riego`): en una alternativa sin acciones excluyentes, ninguna acción pasaba de 5.03 a las metas (8.06) ni a los costos (11.01).
Corregido en `preparar_base.py` (`M_ORD`: PROBLEMA-OBJETIVO U y AD, filas 104 a 133). `anexos.json` y `campos.json` no cambian.
**Agropecuaria** (`fte-adp`): la misma numeración (filas 99 a 128), pero ahí no afectaba a los costos: las metas de 8.06 se llenan a mano. Además:
- El aporte de los beneficiarios (11.03) pasa de H584/H658 a **F584/F658**. H es la celda oculta de la casilla «¿El proyecto tiene aporte de los
  beneficiarios?» (por eso su letra es blanca) y «Financiado con fondos públicos» resta F: el monto no se veía ni se restaba.
- 354 celdas de la base guardaban textos del ejemplo oficial («Vivero comunal forestal»…), 339 de ellas con el valor repetido: el generador no
  quitaba los `<v xml:space="preserve">`.
**Alcance**: solo las fichas que se creen desde ahora; cada ficha guarda su copia de la base. En una agropecuaria ya creada, F584 está bloqueada.
**Comprobaciones** (Collabora, sin IA): `pruebas/fte-riego/probar_acciones.py` y `pruebas/fte-adp/probar_formulas.py` (seis combinaciones de acciones
en dos alternativas). Vicus, Zurite, Luricocha y Chontabamba llenados con y sin excluyentes: 0 celdas distintas (en Vicus, antes, 1 063).
**Probado con IA y desde la web** (2026-12-26, Claude, US$ 0,55, caso Chontabamba): F584, H25 y K25 bien leídos; 742 campos escritos desde la web en 61 s;
706 celdas bien de 712 y los 48 totales con fórmula (`final_sin_verificar`) iguales al documento. Salieron tres defectos anteriores, corregidos el mismo día sin IA:
(1) **Código de la UP en #N/A** (`fte-adp`, 3.01, F16): 179 agencias agrarias de «Base de datos» llevaban un espacio al final (y 51 celdas de municipalidades, al borde); O14 y T14
son listas que dependen de otra celda, así que la IA escribe el nombre del documento. `preparar_base.py` (k) recorta 388 celdas de la lista desplegable (AS) y de las tablas de
códigos (BM, BJ) a la vez; «MIDAGRI » no se toca. Solo vale para fichas nuevas. Se prueba en `pruebas/fte-adp/probar_formulas.py`.
(2) **Elementos repetidos al volver a llenar** (`numeradas.mjs`, todas las plantillas): con la ficha ya llena, lo que un archivo nombra de paso se mide contra la lista del archivo
que la da completa, igual que la primera vez; antes se proponía al final de la lista (en Chontabamba, 3 agentes de 4.03).
(3) **Falsa alarma con alternativa única** (`propuesta.mjs`, todas las plantillas): los controles de la alternativa 2 no se muestran si los documentos dicen que hay una sola.
Sin corregir: los nombres largos de archivo se salen del recuadro de avisos de «Llenar la ficha».

## Plantilla nueva: Formato N° 05-A, registro de idea de proyecto o programa, `fmt-5a` (2026-12-28)
Ideas de proyectos (PI, PRED o PMP) y de programas de inversión, de cualquier sector. Tres hojas: el formato, la verificación de la OPMI
(no la llena la UF) y el test de riesgo del Anexo N° 10, que solo toca cuando no hay ficha simplificada ni estándar. 515 campos,
47 numerales, 155 reglas de revisión. El Excel lo descargó la persona de la página del MEF (`conocimiento/fuentes/mef/`).
**Se corrigió del Excel oficial** (detalle en `preparar_base.py`): el test repetía textos («Sí.», «No.») y una pregunta podía tomar el
puntaje de otra; la pregunta 1 tenía los puntajes al revés; 407 000 UIT exactas es monto alto; con el test incompleto no hay resultado.
Los puntajes salen del Anexo N° 10. Además: casillas con X en vez de botones, PGG del D.S. N° 127-2026-PCM y numeración 6.1 y 6.2.
**Cada año cambia la UIT**: está en la hoja TEST (S/ 5 500, D.S. N° 301-2025-EF, año 2026); revisar también las reglas y notas de
`plantilla.json` y las indicaciones que hablan de 750, 15 000 y 407 000 UIT.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA** (`pruebas/fmt-5a/`): `generar_casos.py`; `verificar_casos.py` (totales y la revisión de la plataforma, con
`revisar.mjs`); `probar_formulas.py` (24 respuestas del test contra el Anexo N° 10 y 40 errores a propósito, cada uno con su regla).
Siete casos: lircay (ficha simplificada), moyobamba (vía, convenio, ANP y test), tumbes (PRED con endeudamiento externo), ica (programa),
pisco (PMP con dispositivo legal), cajabamba (canal de riego) y huarmey (comisaría con test). Los dos últimos están en prosa, sin los
cuadros de los otros y con datos engañosos: son los que de verdad miden el llenado.
**Con Claude** (claude-haiku-5-5, US$ 1,28 en total de un tope de 5; unos US$ 0,03 por caso): 901 de 906 celdas bien y una de más.
En la primera lectura, pisco 163/163, huarmey 107/112 y cajabamba 76/90. Lo que queda: en cajabamba no propone de qué entidad es la OPMI,
porque el documento no lo dice junto a ella; en huarmey marcó dos naturalezas y le faltó la modalidad de financiamiento (la Revisión
señala las dos cosas); en pisco faltó la marca del dispositivo legal. De una lectura a otra puede variar alguna casilla.
Llenado desde el editor en moyobamba, tumbes y huarmey: todo lo propuesto quedó escrito y las fórmulas dan lo esperado.
**Cambios del motor** (218 fichas guardadas de otras plantillas: ninguna cambia):
- `llenado.repite`: celdas que sí pueden repetir el texto de otra fila (la misma entidad en OPMI, UF, UEI y UE; la misma UP en dos peligros).
- `llenado.marcas` respeta `soloSi`: en un programa no marca las preguntas que son solo de un proyecto.
- Una marca cuya frase sigue en el renglón siguiente del PDF ya no se descarta.
- «No.» vale por «No» cuando la lista del formato no lleva el punto (y al revés).
**Falta**: probar con OpenAI.
En la plataforma: migración `2026-12-28-000129` (código `5A-D1`, nace archivada); todavía no se aplicó en ninguna base.

## Plantilla nueva: Formato N° 05-B, registro agregado de ideas de IOARR, `fmt-5b` (2026-12-28)
Una sola hoja: 102 campos, 12 numerales, 76 reglas de revisión. Usa los scripts del 05-A (`fmt-5a/preparar_base.py` admite ahora filas ocultas,
aumento, papel y anchos propios; la ficha del 05-A sale idéntica). El Excel lo descargó la persona de la página del MEF (`conocimiento/fuentes/mef/`).
**Cambia respecto del Excel oficial** (detalle en `preparar_base.py`): tres servicios con su indicador, ocho localizaciones y ocho tipos de IOARR; lista de
tipos (los del Formato 07-C); un cuadro de seis Unidades Formuladoras en 10.2, que el formato pide y no trae; la nota del numeral 1 remite al 7 y al 8 (decía 6
y 7); se quitaron dos «699» invisibles. El formato no tiene total del costo: se calcula en una celda auxiliar, solo para compararlo con los documentos.
Orden para regenerar: `preparar_base.py --collabora http://localhost:9980` y `generar.py`.
**Comprobaciones sin IA** (`pruebas/fmt-5b/`): `generar_casos.py`, `verificar_casos.py` y `probar_formulas.py` (29 pruebas; admite partes: `1/3`).
Ocho casos: belen (el más corriente), espinar (ministerio, provincias completas), puno (transferencias a municipalidades), tayacaja (endeudamiento y fe de
erratas), huaral, satipo, tacna y camana (en prosa, con datos engañosos o que
faltan: memo, acta, hoja de cálculo por local, correo, presentación, resolución; camana es de control: no se usa para afinar).
**Motor**: `llenado.controles` admite `ver`, la celda a la que lleva el aviso cuando el total está en una celda auxiliar.
La fe de erratas en prosa («se consignó por error X…: el correcto es de Y», también partida en dos renglones de un PDF) se ubica en el dato que corrige, y la
corrección que la IA puso en otra fila ya no se propone allí (`renglones.mjs`). En una frase con dos casillas, el plural también nombra la suya («núcleos ejecutores»).
Comparadas 260 fichas guardadas de las otras plantillas: los valores propuestos no cambian.
**Afinado con Claude** (Haiku 5.5, 2026-12-28; US$ 0,30 de 5). Primera lectura: 212 de 216 celdas (cinco casos); satipo y tacna, 80 de 85. Con las notas y el motor
de ahora, en dos lecturas completas: los siete casos, 300 de 300 en las dos (la primera dio 297: una se arregló en el motor y dos
eran la unidad de medida en plural, como la dice el documento, que el caso ahora acepta); camana, 38 y
39 de 40 (la entidad y la gerencia de Provías; el nombre genérico de las unidades, que desde entonces avisa la revisión). Llenadas desde el editor: tayacaja 53 de 53 y camana 39 de 39.
**Falta**: probarlo con OpenAI.
En la plataforma: migración `2026-12-28-000130` (código `5B-D1`, nace archivada); todavía no se aplicó en ninguna base.

## Plantilla nueva: Formato N° 07-A, registro de proyecto de inversión, `fmt-7a` (2026-12-29)

El 7A no se llena desde cero: nace lleno con los datos de la ficha técnica del mismo proyecto, sin IA. Lo llenan riego (`fte-riego`), agropecuaria (`fte-adp`) y, desde el 2026-12-30, EBR (`fte-ebr`), salud (`fte-salud`), salud mental (`fte-salud-mental`) y el Formato 6A (`ftg-6a`).

- `backend/formato7a-fichas.mjs`: un lector por ficha (`FICHAS`) que lleva sus celdas a un proyecto neutro. Una ficha nueva = un lector más.
- `backend/formato7a.mjs`: `componer` pasa ese proyecto a las celdas de `conocimiento/plantillas/fmt-7a/mapa.json` y dice qué calculó, qué falta y qué no cuadra. No inventa datos ni marca «viable».
- `backend/xlsx-valores.mjs`: escribe las celdas sin abrir el libro entero y sube el alto de la fila si el texto no cabe.
- Actualizar: lo generado se guarda en `origen7a/<id>.json`; solo cambian las celdas que siguen como se generaron, y lo escrito a mano se respeta y se informa. Cada actualización cambia la dirección WOPI (`<id>~<tanda>`) para que Collabora no muestre ni guarde su copia vieja.
- Collabora contesta `success: false` con `result: "unmodified"` si no había nada que guardar: usar `guardadoOk` (`cell-writer.ts`).
- API para la plataforma: `POST /api/pf/fichas` con `desde`, `GET /api/pf/formato7a`, `GET|POST /api/pf/fichas/<id>/origen`.
- EBR (`leerEducacion`): la ficha trae más que las del MIDAGRI (programa, OPMI, UEI, UEP, beneficiarios proyectados, costos con indirectos, control concurrente, VAC y CAE). Se avisa lo que no cabe (3 servicios, 4 códigos modulares, 30 acciones, 9 periodos: un cronograma más largo se junta en periodos mayores) y las modalidades que el 7A no tiene.
- La ficha EBR oficial cruza en 16.3 las filas de equipo y mobiliario y no suma las acciones desde la fila 706: las metas físicas del 7A se calculan, no se copian. Las filas del aporte (851 a 858) están ocultas y vienen con «NO» de fábrica.
- Formato 6A (`leerGeneralSimplificada`): sirve para cualquier sector, así que trae menos que las demás. Quedan pendientes, con su sitio: programa, OPMI, UEI, UEP, beneficiarios, costo social y capacidad actual. Lo que se decidió:
  - 4: la capacidad optimizada es la oferta del año 1; la «con proyecto» le suma la contribución solo si hay un servicio.
  - 2.1: la ficha repite en el objetivo el valor actual del indicador; no se copia como meta y se avisa.
  - 5.1: las fechas salen de la etapa (sección 11), iguales para todas las acciones, y se informa. «Otros (línea de base)» se suma a la gestión del proyecto.
  - 8.2: solo pasan los riesgos de desastres y de cambio climático. La ficha da probabilidad e impacto, no el nivel: se avisa.
  - Coordenadas en una sola celda: `coordenadas` entiende decimales, grados y UTM, y las pasa a UTM.
- Al probar, no escribir en una ficha con `ponerValores` y leerla enseguida: vacía los resultados de las fórmulas. Hay que pasarla antes por Collabora.
- Prueba: `node pruebas/unidad/formato7a.mjs`.

En la plataforma: migración `2026-12-29-000133` (código `7A-D1`, nace archivada). Faltan los lectores de 6B, defensas ribereñas, carreteras, saneamiento, CIAI, riego tecnificado y limpieza pública. Esas fichas y los perfiles los lee la IA (ver abajo).

### Ficha de origen: 7A desde archivos propios (2026-12-30)

El 7A también se crea subiendo archivos («Subir archivos» → «Crear y empezar a llenar»). La plataforma los manda al editor, que los analiza, identifica la ficha o el perfil y llena el formato.

- `backend/ficha-origen.mjs`: qué archivo es la ficha de origen (`origenDe`), en este orden: lo que eligió la persona, la del proyecto asociado, un Excel oficial reconocido por sus hojas, y lo que reconoce la IA (debe citar un título que esté en el documento).
- Si la ficha tiene lector y el Excel es el oficial, sus datos salen celda por celda, sin IA. Si no, la lee la IA como a cualquier archivo.
- La ficha asociada se guarda como un archivo más del 7A y no se puede quitar; al cambiar la ficha se vuelve a leer.
- Si dos archivos no coinciden, manda la ficha de origen, también cuando otro archivo dice lo mismo que el formato (`propuesta.mjs`).
- Análisis general y profundo: comparan el formato con la ficha («Falta: … La ficha técnica de la que se origina lo tiene vacío (…). Complétalo ahí y aquí.»). Un texto largo distinto se avisa si la ficha se leyó con lector, o si es otro texto y no otra redacción. En estos textos «el formato» es el 7A y «la ficha técnica» o «el perfil», el origen (`files.w()` en la web).
- Control concurrente: no se copia de la ficha; se registra en la Ejecución si lo pide la Contraloría (Directiva 003-2025-CG/GMPL).
- `indicaciones.md` y los instructivos se rehicieron con la investigación de la norma y del manual del Banco de Inversiones.
- El texto de un Excel conserva el sitio de las celdas vacías: en un cronograma, cada monto queda en su periodo (`enColumnas` en `xlsx-texto.mjs`). Se saltan las filas y columnas ocultas y las partidas de presupuesto sin usar.
- `llenado/acciones.mjs` (opción `acciones` de la plantilla): el expediente, la supervisión, la gestión, la liquidación y los subtotales no entran en el cuadro 5.1.
- Opción `persona`: celdas que la IA nunca propone (VIABLE, NO VIABLE y control concurrente).
- Un monto partido en dos renglones de un PDF se vuelve a unir (`cifrasEnteras` en `pdf-texto.mjs`).
- Pruebas: `node pruebas/unidad/ficha-origen.mjs`.
- Afinado con Claude el 2026-12-30 (US$ 3,41 de 5; `claude-haiku-5-5`). Última lectura de los perfiles de prueba: 121/121, 130/131 y 66/69. El origen se identificó bien en todos los casos. Las mismas fichas con lector, leídas por la IA como si fueran externas: 218/328 (salud), 308/369 (salud mental) y 408/474 (EBR); por eso conviene subir el Excel oficial. Fichas sin lector, revisadas a mano: 6B, riego tecnificado, defensas ribereñas, CIAI, saneamiento rural y urbano, carreteras y limpieza pública.
- Falta: OpenAI, archivos escaneados. En carreteras la ficha da las acciones a costo directo: el total no cuadra con el cronograma y el análisis lo avisa.
- Una petición de más de 100 000 tokens cuesta 5 veces más y `ia.jsonl` no lo cuenta: leer la ficha grande de limpieza pública costó cerca de US$ 0,83.
