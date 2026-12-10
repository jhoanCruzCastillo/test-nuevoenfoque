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

En Rise (poca RAM y el servidor corriendo) conviene correr los generadores en una copia de `conocimiento/`
fuera del repo, comparar el resultado con lo instalado y copiar solo lo que cambió. `generar.py` de Salud lee
`base.xlsm` completo (unos 250 MB de RAM). `fte-ebr/generar_anexos.py` produce `anexos.json`: si algo de ese
archivo se ajusta a mano, va en el propio generador (`EXTRA_CAMPOS`, la `nota` de cada tabla) para que no se
pierda al regenerar.

## Qué deduce el generador del formato (vale para cualquier ficha)

- **Campos**: celdas desbloqueadas sin fórmula, agrupadas por celda combinada y por tramos de la misma fila.
- **Campos de ajuste** (`"ajuste": true`): una celda libre fuera de las columnas de la ficha que una fórmula
  suma, como la «Corrección por redondeo» de 16.1 (U765, U775, U788), que K765 suma al IGV. No se le piden a la
  IA, porque ningún documento los trae, pero la revisión y el «Ajustar» los proponen para cuadrar un control
  de céntimos.
- **Subtablas y grupos** (`grupo`, `grupoCelda`): hay numerales que repiten las mismas filas en varios bloques.
  Por ejemplo, H2 de Salud tiene una evaluación por UPSS y 8.2.4 de EBR, «AMBIENTES BÁSICOS DEL NIVEL INICIAL /
  PRIMARIA…». En esos casos la columna o la fila de cada campo lleva delante el título de su bloque. El motor
  no deja que una misma línea del documento llene dos bloques.
- **Columnas heredadas** (`heredar_columnas`, Salud): una columna sin encabezado propio toma el de su vecina.
- **Numerales lado a lado** (`LADO_A_LADO`, EBR): dos numerales que comparten filas, como 4.2 | 4.3 y 5.1 | 5.2.
  Cada uno es dueño de sus columnas. Si las filas no son las mismas (5.1 | 5.2), el rótulo de un campo no se
  busca en el bloque del otro numeral: L107 no es «Distrito», que es del 5.1. También sirve para un cuadro
  lateral del mismo numeral: en 8.3 las «Zona(s) afectada(s)» y «¿El local fue afectado por el Fenómeno del
  Niño?» (columnas N a Q) no son de la fila del peligro que tienen a la izquierda (Q349 no es «Deslizamientos»).
- **Cuadro «especificar»**: un cuadro de texto sin rótulo propio debajo de una fila «Otros… (Especificar)» toma
  ese rótulo (14.1 F520, 8.3 C357). No cuenta un «(Especificar)» de la fila de encabezados de la tabla (fila con
  varios textos, como el de la columna «año de ocurrencia» de 8.3).

El esquema (`esquema.mjs`) agrega solo, para cualquier ficha, **«fila k de N»** en los campos de filas sin rótulo
de una misma columna. Por ejemplo, G2.1.2 de Salud repite «N°, causa, cantidad» ocho veces: sin el número de
fila, la IA corría la tabla una fila.

## Configuración del llenado (`plantilla.json` → `llenado`)

| Clave | Para qué |
|---|---|
| `primero` | Campos que se escriben antes que los demás (deciden el camino de la ficha). |
| `omitir` | Numerales que no se llenan desde documentos. |
| `bloques` | Cómo se agrupan los numerales en las llamadas a la IA. |
| `pistas`, `notas` | Lo que la IA debe saber de un campo (por id). |
| `notasNumeral` | Lo que la IA debe saber de un numeral entero (qué es «existente» y qué «del proyecto», qué bloque usar…). |
| `controles` | Totales que declaran los documentos y se cuadran contra lo que suma la ficha. |
| `cronograma` | Fechas del cronograma que se calculan en código (EBR 15.2). |
| `periodos` | Tipo y número de periodos, con las columnas que admite el formato. Si el documento da 17 meses y caben 12, se propone en trimestres (6), con la cuenta a la vista. No se agrupa si también hay montos por mes. `montos`: los rangos de TODAS las celdas por periodo del cronograma (Salud: el físico L582:W592 y el financiero I597:AB607, de columnas salteadas). |

En `notasNumeral` va también cómo está armada una tabla cuando sus columnas o filas no tienen rótulo propio.
Por ejemplo, en G2.3 de Salud las columnas son establecimientos: el nombre lo pone el formato, y el de K se
escribe en K103. En 5.2 de EBR, cada fila es una institución del local.

Las notas al pie del formato (`*`, `**`) que explican una columna van en `notasNumeral`: en J6 de Salud,
«Caracteristicas*» es la intensidad o magnitud del peligro y la medida va en «Medidas de Reducción del Riesgo».
También lo que el instructivo del MEF aclara de una columna: en 18.2 de EBR, «¿Este peligro afecta al local
educativo?» es si el local está expuesto al peligro, no si un evento pasado lo dañó. Y cómo se responde una
pregunta según el instructivo: en 9.2.1 de EBR el saneamiento es estar inscrito en SUNARP a favor del MINEDU, así
que un predio no inscrito no tiene al MINEDU de titular, no está saneado y sí tiene problemas de titularidad (y
eso no dice nada de su disponibilidad física, 9.2.3); en 5.2 de EBR un nivel o un código modular de la misma
institución no es otra institución (va en 5.3); en E1.1.1 de Salud cada fila es una localidad con sus coordenadas (el nombre de la zona sanitaria no es una
localidad). Los ejemplos de una nota no copian el texto de un caso de prueba: se escriben con otras palabras.

Un monto que el documento da como porcentaje («GG 10 %») se declara en `anexos.json` con `"porcentajeDe": "<celda
base>"` (EBR: A2!J728 de J745, K728 de J760, M728 de J776). La propuesta lo pasa a soles con el valor de la base
en la ficha. Si la base todavía está vacía (en una ficha en blanco, el costo directo sale de las tablas que se
están llenando), el campo va en `esperan`. El panel, al terminar de escribir y verificar, vuelve a pedir la
propuesta y escribe esos montos en una segunda vuelta, con un solo resultado para las dos. Sin esto, «Llenar»
deja los GG vacíos y el costo total (K815) no cuadra con el documento.

Cuando el rótulo que arma el generador engaña, va una nota por celda (`notas`). En G2.1/G2.2 de Salud, las filas
49-50 y 63-64 son una por destino (vía de acceso, medio de comunicación, modalidad de traslado), aunque la
columna diga «Consulta Medicina General» o «Internamiento». En J2, J!B17 son los pasos del saneamiento (plazo,
responsable), no el documento de arreglo institucional que tiene encima.

## Reglas generales de la propuesta (`propuesta.mjs`, sin IA)

Qué opción va primero en un conflicto, en este orden:
1. La de un archivo que corrige a otros (fe de erratas), solo si corrige ese dato: su número se parece al de los
   demás (entre la mitad y el doble). El correo «usen 18 para 3 años» no pasa delante del total de inicial (47).
   Un texto sin cifras de la fe de erratas no pasa delante de otra opción que lo precisa o que identifica el
   documento: «Acta de Compromiso de O&M», nombrada de paso en el correo, va detrás de «Acta de Compromiso N°
   027-2026-DIRIS-LS/DG».
2. En un campo de una alternativa, la opción cuya línea es de esa alternativa (la nombra o está bajo su título:
   «Cronograma de la alternativa 2: inicio 01/04/2027»), antes que una que no dice de cuál es; y esta, antes que
   una de otra alternativa.
3. La que identifica el documento que pide el campo (con número o fecha), antes que una mención genérica. Lo que
   pide el campo es su rótulo o el último nivel de su columna: «PARTIDA REGISTRAL · DOCUMENTO DE ARREGLO
   INSTITUCIONAL · Pasos a seguir, cronograma…» pide los pasos, no un documento.
4. En texto libre, la que precisa a otra: «Portada de Manchay» va antes que «Manchay». No se aplica a listas.
5. La más respaldada.
6. En un campo que pide una descripción (descripción, características, justificación), la que trae más datos
   concretos: la dirección, el lote y el área antes que «Terreno nuevo en el distrito de Pachacámac».
7. En texto libre, la que dice lo que trae su cita (sus palabras están en ella, contadas en décimos) antes que
   una que la IA armó con más de lo que su cita dice.
8. La que llega con el resto de su fila; luego la cita que nombra el campo. Las siglas de uso común (ET, PI,
   O&M, I.E., ES, UF, UEI, UPSS, SS.HH.; en mayúsculas) se leen completas: «Contratación del ET 2» nombra
   «Contratación del Expediente Técnico» mejor que «expediente técnico 7 meses».

Un total de fila del formato (`IF(G303=SUM(…))`) con dos opciones: va primero la que cuadra con el desglose de su
misma línea («10 | 0 | 0 | 4 | 0 | 6» antes que «Remodelación de 4 SS.HH.»).

Se mueven solos:
- en una tabla de filas sin rótulo («fila k de N»), las filas van seguidas: si un archivo llenó las filas 1, 2,
  3 y 5, lo de la 5 va en la 4 (la IA contó una fila del documento que la tabla no lleva). Solo si el archivo
  empieza en la fila 1 y en la fila de destino ningún otro archivo dice otra cosa;
- el monto de un cronograma cuya cita nombra su periodo («D. Campañas de difusión: T10 28 500») va en la columna
  de ese periodo, si la unidad es la del tipo de periodo (trimestres con «T10»).

No se proponen:
- un valor que dice que el documento no trae el dato («No especificada», «Sin información», «No se indica»,
  «S/D»), ni uno cuya cita solo dice que el dato no se menciona. «No», «Ninguno» y «No aplica» sí son respuestas
  (el último tiene su propia regla, abajo);
- un «-» cuya cita no nombra la fila, o que la nombra sin descartarla («Modalidad de ejecución del expediente
  técnico: Administración indirecta - Obras por Impuestos» afirma esa fila). Sí va si la cita dice «No», «sin»,
  «ninguno» o trae una celda «-»;
- un código de cifras con ceros a la izquierda (RENIPRESS, código modular) que no está en su cita: la IA lo tomó
  de otra línea («el C.S. referirá a su vez a la zona sanitaria» no dice qué establecimiento va en esa fila). Vale
  si la cita lo escribe sin los ceros, o si es un tramo de celdas de la fila del cuadro que trae el código en otra
  celda (la IA cita «Puesto de Salud Matibamba | I-1 | 21.4 | 75» y deja fuera «5 | 00004499»). Una cita recortada
  («…») no se compara, y de una imagen un tramo de celdas se deja pasar;
- un monto en un campo «a precios sociales» de un documento que no habla de precios sociales (ni de factores de
  corrección ni de precios de cuenta): es a precios de mercado y es de otro campo. De una imagen, sin texto, se
  mira el resumen del documento, la cita y la nota;
- una línea de un cuadro que llenó su fila con rótulo (los impactos ambientales, fila «Deterioro del suelo») en
  una fila libre («fila k de N») de otro numeral (la gestión del riesgo). La fila con rótulo cuenta si comparte
  con la línea al menos la mitad de sus palabras, por su raíz («Molestias por ruido de la obra» nombra
  «Molestía por ruido por acondicionamiento…»);
- una «X» que una misma línea pone en tres filas o más sin nombrar ninguna («Cargas y gravámenes: ninguno.» no
  dice nada de volcanes ni de estaciones de servicio);
- las dos marcas de una fila con columnas «Sí» y «No». Se queda la que responde la pregunta de la fila; si
  ninguna la responde mejor, no se marca ninguna y se avisa;
- «No aplica» o «No se plantea…» en un campo condicional («Si es el caso…») o de la alternativa 2 o 3;
- una línea del documento puesta en dos filas hermanas (las mismas columnas en el formato) con algún valor igual,
  cuando la línea nombra solo una («… patología clínica | 92 m2» no es también la fila de anatomía patológica).
  No cuenta para filas de otro cuadro («Expediente técnico: 01/07/2027 a 31/12/2027» va en el cronograma físico
  y en el resumen financiero) ni si la línea da datos distintos a cada fila («11 periodos trimestrales»: el tipo
  de periodo y el número). La línea se reconoce por su rótulo (lo que va antes de la primera cifra), porque la IA
  a veces la cita entera en una fila y recortada en otra («Construcción Patología Clínica | 768 310 | 638 619» y
  «Construcción Patología Clínica 638 619» en la fila de anatomía patológica). Si los rótulos solo se distinguen
  por una palabra corta, cuentan los pares de palabras seguidas: «Losa deportiva multiusos con cobertura
  metálica» es de «Espacios Deportivos - con cobertura», no de «… - sin cobertura»;
- la misma marca con la misma cita en dos columnas gemelas de una fila (mismo rótulo de columna: la UPSS
  «Internamiento» del destino 1 y la del destino 2 en las referencias de Salud): se queda la del grupo de
  columnas que empieza con un dato de la misma línea que la cita (el tiempo y la distancia al destino 2 salen de
  la línea del destino 2). Sin texto, si la cita está en varias líneas o si ninguna gemela cae en el grupo de su
  línea, se quedan todas;
- dos columnas hermanas de una fila llenadas con una línea de cuadro que trae una sola marca («Materiales
  constructivos | X |  |» bajo «Criterio | Bajo | Medio | Alto»): se queda la del encabezado marcado (Bajo) y,
  si el encabezado no está o no nombra ninguna, no se queda ninguna (`marcaEnOtraColumna`);
- la misma cita en columnas gemelas que solo cambian en el grupo (la UPSS) cuando el título de esa parte del
  documento nombra unos grupos y no otros («bloque de Urgencias y Emergencias»): salen los no nombrados
  (`grupoSinTitulo`);
- un número que la línea da para dos filas hermanas juntas («mobiliario clínico y administrativo | 412») puesto
  en una sola de ellas (`totalDeVariasFilas`). Si la línea da un número por fila o llenó las dos, se queda;
- marcas de la alternativa 2 cuya cita dice «iguales para las dos alternativas»: no cuentan como marcas sin
  nombrar si su gemelo de la alternativa 1 (misma fila y columna) está marcado con una línea propia, que dice
  al menos la mitad de las palabras de su rótulo o dos de un rótulo largo («Molestias por ruido de la obra»
  frente a «Molestía por ruido por acondicionamiento del terreno, empleo de maquinarias…»);
- un monto en un periodo mayor que el número de periodos del cronograma (10 periodos y un monto en el 12): no
  se propone y se avisa (`fueraDePeriodos`);
- un dato sin cita ni nota, y uno cuya nota dice que lo del documento no está entre las opciones de la lista;
- un «No» (o «-») que la nota explica por lo que el documento no nombra («no se nombra una tercera institución»,
  «solo se menciona la I.E. N° 16327»): es una ausencia, no un dato (`negativoPorAusencia`, también en la
  extracción). Solo las respuestas negativas: una altitud con la nota «no se indica altitud por nivel» se queda;
- un «No» a «¿Se adjunta…?» cuya cita no habla de adjuntar ni nombra el documento («MINUTA DE DONACIÓN DE
  TERRENO» para «¿Se adjunta Informe Técnico…?»): lo que se adjunta lo decide quien presenta la ficha
  (`adjuntoSinDecir`);
- una subtabla que repite casi solo las líneas de otra (la evaluación de una UPSS copiada en otra). No es copia
  si comparten una sola línea ni si la subtabla tiene una línea que la nombra («Aula de Educación Secundaria»);
- alternativas (`alternativas.mjs`, para cualquier ficha). La alternativa de un campo sale de su rótulo o del
  título de su numeral («· alternativa 2», «METAS FISICAS (Alternativa 2)»); un numeral con gemelo de la
  alternativa 2 es de la 1. Con el texto de los archivos:
  - si algún archivo dice que hay una sola alternativa («Alternativa única», «No hay alternativa 2», «No se
    plantea una segunda alternativa»), no se propone nada de la alternativa 2 y se avisa;
  - si una misma línea llenó un campo de la alternativa 1 y su par de la 2, se queda la que nombra la línea o el
    título encima («Metas de infraestructura de la alternativa 2 (…): … Plan de contingencia: 420 m2» → solo la 2).
    Bajo un título «iguales para las dos alternativas» se quedan las dos, y también si el documento trae la línea
    bajo cada alternativa (el mismo plan de mantenimiento con el mismo costo en los costos de la 1 y en los de la 2);
  - un texto de la alternativa 2 que repite el de su par de la 1 con alguna palabra cambiada y no dice nada de su
    propia cita («…en concreto armado, sistema no convencional», citando «estructura metálica liviana con paneles
    termoacústicos») no va: la IA copió la 1 y la retocó. Una copia exacta se queda («mismas acciones» la
    respalda), y también un texto que dice su cita (`retoqueDeLaAlternativa1`).

Se convierte solo: una cantidad con su unidad en una columna que ya la dice (`N° Meses`, `N° Años`, `N° Días`):
«10 años (120 meses)» → 120, si el texto da un único número con esa unidad. Y una palabra que la IA partió al
copiarla («Puesto de Salud Lic líconga») se escribe como en el documento («Liclíconga»), si el documento la trae
junta y nunca separada (también en la extracción, en el valor y en la cita).

En la extracción (`extractor.mjs`):
- el número de un cuadro ancho del documento se toma de la columna cuyo encabezado trae el código de la columna
  del campo («I4 = …»);
- en un cuadro por años o periodos, de la columna del encabezado con el número del periodo («Periodo 1» ⇄ «1» en
  «Grado / Año | 0 | 1 | 2 …»), en la línea con el mismo rótulo de fila. Solo si la cita de la IA no es esa línea
  tal cual, o si la unidad es la misma («Año 2» ⇄ «Año 2»); nunca con meses frente a periodos ni en los montos
  de un cronograma cuyo tipo de periodo elige la ficha (`llenado.periodos[].montos`). Si dos cuadros tienen el
  mismo rótulo de fila (primaria y secundaria), decide el título del cuadro con la palabra propia del numeral.
  Vale también para una columna de un número solo (la edad «13» en la población por edades de G1.3), y la línea
  se reconoce también porque la cita copia un tramo de sus celdas aunque no empiece por su rótulo («Puesto de
  Salud Huagal | Vinculado | 20 | 21 …» sin el código de la primera celda). En una cita «rótulo: número (año k)»
  («Demanda 2do Grado: 111 (año 1)»), el rótulo es lo que va antes de los dos puntos y el «(año k)» es de la IA;
- en un archivo que corrige a otros (fe de erratas), todas sus líneas con cifras pasan por la repesca, aunque ya
  se hayan usado: un mismo valor corregido puede ir en varios numerales (el área del terreno en el diagnóstico,
  8.2, y en el saneamiento, 9.1). Sin eso, el valor corregido quedaba solo en uno y el otro conservaba el error;
- una línea que repite el rótulo y el monto de otra (la alternativa 2 copia la línea de la 1) no cuenta como usada
  por la cita de la otra, y «46 000» (miles con espacio) cuenta como cifra que importa;
- en escaneados e imágenes, la parte de un numeral que vino vacía se pide una vez más, y los numerales que dieron
  datos se completan una vez (solo sus campos vacíos, mirando también el texto fuera de los cuadros);
- la vuelta que completa no copia un texto que ya está en otra columna de la misma fila (la medida de mitigación
  de una foto de peligros también en «Características»): ese valor no entra;
- si la IA repite una fila de una tabla sin rótulos y corre las de abajo (el ES 4 en la fila 5 y el 5 fuera), se
  quita la repetida y las de abajo suben antes de completar, así la última fila queda libre para la línea que
  faltó;
- en un documento con texto, una línea ya citada que trae la opción de la lista de un campo que quedó vacío, en
  una fila sin ningún dato del mismo numeral («Afirmado», «Celular del ES» y «Ambulancia ES» en la línea del ES
  de referencia, citada para el tiempo y la distancia), hace que ese numeral se complete con esa línea. Solo
  opciones de 4 letras o más (no Sí, No ni X) y solo para el numeral cuyos datos citan la línea. Vale también en
  una fila que ya tiene datos si un dato de esa misma fila cita la línea («Celular del ES | Ambulancia ES» citado
  para la modalidad de traslado, con el medio de comunicación vacío al lado);
- una opción de lista que la IA copió a medias porque el documento parte la línea («… RESOLUCIÓN ADMINISTRATIVA
  DE» / «TRANSFERENCIA (…)») se completa con el texto si una sola opción sigue entera (`opcionDelTexto`);
- en un cuadro por años o edades, la línea se reconoce también por sus primeras celdas (código y nombre), aunque
  la IA haya copiado mal sus números (`valorDePeriodo`: se saltó un «19» y la edad 13 salía con el de la 14).

Los controles del propio formato se leen solos: avisos como «CORREGIR GG», «no coincide» o «Incrementar N
Aula(s)», y totales de fila del tipo `IF(G303=SUM(I303:O303),…)`. Con estos últimos, si una parte de la fila
viene de otra línea del documento y sin ella la fila cuadra con su total, esa parte no se propone. Si el formato
tiene un recuadro de justificación cerca del aviso (por ejemplo, Anexo 2 Paso 4, E588), la revisión lo indica;
cuando ese recuadro ya está escrito, el aviso queda como aviso y no como error.

## Probar una ficha con casos (pruebas/)

```
pruebas/<ficha>/generar_caso_<nombre>.py    arma los documentos del caso (PDF, Word, Excel, PPTX, fotos, escaneados)
pruebas/<ficha>/esperado_caso_<nombre>.py   arma caso-<nombre>/esperado.json: lo que debe quedar en la ficha
pruebas/<ficha>/caso-<nombre>/              documentos + LEEME.txt (no se suben) + esperado.json
```

`esperado.json` tiene estas claves:

| Clave | Contenido |
|---|---|
| `celdas` | Valor esperado por id. |
| `conflictos` | Ids con dos valores en los documentos. |
| `vacias` | Lo que no debe proponerse. Las celdas con fórmula y el «-» de una casilla sin marcar cuentan como vacías. |
| `prohibidos` | Trampas: valores que no deben salir. |
| `tablas` | Filas esperadas de las tablas de los anexos. |
| `controles` | Totales que deben cuadrar. |

```bash
node pruebas/llenado/evaluar.mjs pruebas/fte-ebr/caso-cajaruro                   # ficha nueva: sube y analiza (gasta IA)
node pruebas/llenado/evaluar.mjs <caso> --proyecto <id> --reanalizar 04,07       # vuelve a analizar solo esos archivos
node pruebas/llenado/evaluar.mjs <caso> --copiar-de <id> --sin-espera            # ficha nueva con los análisis de otra (sin IA)
node pruebas/llenado/evaluar.mjs <caso> --proyecto <id> --final --sin-espera     # después de llenar: lo escrito + la revisión
node pruebas/unidad/propuesta.mjs                                                # reglas generales, sin IA
```
