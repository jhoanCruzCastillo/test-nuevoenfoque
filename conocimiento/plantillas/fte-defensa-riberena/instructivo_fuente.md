Síntesis del «Instructivo de la Ficha Técnica Estándar para la formulación y evaluación de proyectos de inversión de
Protección en riberas de río» v1.2 (R.M. N° 0115-2020-MINAGRI, conocimiento/fuentes/midagri/2_INSTRUCTIVO_FTE_DEFENSA_RIBERENA_MINAGRI.pdf).
Redactado limpio, con la numeración del formato, y completado con lo que hacen las fórmulas del propio Excel oficial.
generar.py lo reparte en instructivo/*.md.

## 1
La ficha es para proyectos de la tipología «Defensas ribereñas»: servicio de protección en riberas de ríos vulnerables ante el peligro de inundación o socavación, en tramos que la Autoridad Nacional del Agua (ANA) identifica como puntos críticos. Es para proyectos de mediana escala: inversión mayor de 750 UIT y hasta 15 000 UIT. Naturalezas: «Creación» (no hay una defensa que hoy preste el servicio) y «Recuperación» (hay una defensa dañada que se recupera). La ingeniería se presenta a nivel conceptual y el saneamiento físico legal exige, como mínimo, un acta de donación suscrita. Las visitas de campo son obligatorias.

## 1.01
Datos de la Unidad Formuladora (UF): nivel de gobierno, entidad, nombre de la UF (la unidad orgánica) y su responsable.

## 1.02
Viene definido en el formato: función 05 Orden y Seguridad, división funcional 016 Gestión de riesgos y emergencias, grupo funcional 0035 Prevención de desastres, sector responsable 013 Agricultura, tipología Defensas ribereñas. No se llena nada.

## 1.03
Se elige la naturaleza de la intervención: Creación o Recuperación. El objeto («Servicio de Protección en riberas de ríos vulnerables ante el peligro») ya está definido y la localización se arma con el área de influencia de 2.02.

## 1.04
El servicio con brecha es la protección en riberas de río y el indicador «Puntos críticos en riberas de ríos no protegida ante peligros» (unidad: punto crítico). El formulador consigna la contribución al cierre de la brecha: el número de puntos críticos que el proyecto protege. Punto crítico es el tramo de ribera que la ANA identifica como muy expuesto a inundación o erosión, con riesgo para unidades productoras de bienes y servicios públicos.

## 2
Identifica el área de estudio y de influencia, sus características, los peligros que podrían ocurrir y las unidades productoras de bienes y servicios públicos que están en el área inundable.

## 2.01
Localización del área de estudio: departamento, provincia, distrito y localidad o centro poblado. El ubigeo sale solo. Una fila por localización.

## 2.02
Localización del área de influencia: el área inundable para la avenida máxima con periodo de retorno de 50 años (cauces junto a terrenos agrícolas) o de 100 años (cauces junto a centros poblados). La primera fila da el nombre del proyecto.

## 2.03
Croquis del área inundable, de los beneficiarios y de las unidades productoras en riesgo. En D1 se llena la fuente de información.

## 2.04
Características del área que influyen en el diseño, los costos y la demanda: tipo de suelo y su área, clima (altitud, temperatura, humedad, precipitación), condiciones de accesibilidad, servicios públicos existentes y recursos o insumos de la zona para la obra (canteras de roca, agregados, agua).

## 2.05
Peligros que pueden ocurrir en el área de estudio: antecedentes (¿ocurrieron?, sus características) y estudios que los pronostican (IGP, SENAMHI, INGEMMET, CENEPRED, SINPAD, INDECI, ANA). Después, de cada peligro, si existe en el área de estudio, su frecuencia, su intensidad (Bajo, Medio, Alto o Muy Alto) y la fuente de información. Al final, seis preguntas sobre los efectos que tendría un desastre (vidas, heridos, recuperación del proyecto, interrupción del servicio y sus impactos).

## 2.06
Número de unidades productoras de bienes y servicios públicos que están en el área inundable y por eso en riesgo. En zona rural: carreteras, establecimientos de salud, instituciones educativas, agua potable y alcantarillado, infraestructura de riego. En zona urbana, además: residuos sólidos e infraestructura urbana (pistas, veredas, parques). Se identifican con la simulación hidráulica del río (secciones cada 50 m en zona urbana y cada 100 m en zona rural). Por cada una se llena una ficha en la hoja «Identificación UP».

## IUP
Una ficha por cada unidad productora en riesgo (hasta 20), en el orden en que el estudio las presenta.

## IUP.1
Fichas 1 a 5. De cada unidad productora: nombre, coordenadas UTM y cota, año de construcción, entidad que la ejecutó, descripción, sección del río analizada y cota del pelo de agua en esa sección (si la cota del agua supera la de la unidad, se inunda). Luego el análisis de vulnerabilidad: exposición, fragilidad y resiliencia, cada una con su descripción y su grado (Alto, Medio o Bajo), el daño probable, y el resultado: vulnerabilidad y riesgo.

## IUP.2
Fichas 6 a 10, con los mismos datos de las fichas 1 a 5.

## IUP.3
Fichas 11 a 15, con los mismos datos de las fichas 1 a 5.

## IUP.4
Fichas 16 a 20, con los mismos datos de las fichas 1 a 5.

## 3
Diagnóstico de la unidad productora que hoy da el servicio de protección: la defensa ribereña existente y la organización que la opera. Solo se llena si esa defensa existe (naturaleza Recuperación). En un proyecto de Creación, sin defensa previa, esta sección queda vacía.

## 3.01
Nombre de la defensa ribereña existente.

## 3.02
Localización de la defensa existente, con sus coordenadas Este y Norte (inicio y fin del tramo, o por margen).

## 3.03
El servicio tiene un solo proceso: «Protección de Unidades Productoras de Bienes y Servicios frente a inundaciones/socavación». Se describe su situación actual: qué protege hoy, en qué estado está y si se interrumpió.

## 3.04
Diagnóstico de los activos: estructuras de protección (muro de protección, dique, muro de encauzamiento, espigón, cobertura vegetal) y la organización responsable de la operación y mantenimiento. De cada uno: norma técnica de la lista, si la cumple, estado situacional y acciones correctivas.

## 3.05
Prácticas de mantenimiento: si hay un plan operativo aprobado y con qué documento; de cada activo, tipo de mantenimiento (rutinario, periódico, correctivo), fecha del último, acciones, costo, disponibilidad de fondos y de recursos, restricciones y órgano responsable.

## 3.06
Evolución histórica del servicio: número de unidades productoras de bienes y servicios protegidas en cada uno de los últimos cinco años.

## 3.07
Nivel de exposición de la defensa existente a cada peligro: bajo, medio, alto o muy alto.

## 3.08
Grado de vulnerabilidad de la defensa existente por factores de fragilidad (tipo de construcción, normas) y de resiliencia (experiencia, organización, recursos): bajo, medio, alto o muy alto.

## 3.09
Mapa de peligros de la defensa y su área de influencia: fuente de información y los tres activos más importantes expuestos, con sus coordenadas.

## 4
Identifica a la población afectada y a los otros involucrados: cómo perciben el problema, sus intereses y su disposición a participar.

## 4.01
Población afectada por el problema (los futuros beneficiarios): total de habitantes, tipo de población (urbana o rural) y fuente de información.

## 4.02
Otros involucrados: población distinta de la afectada que se vincula al proyecto (servidumbres, expropiaciones, impactos durante la obra). Total, tipo de población y fuente.

## 4.03
Matriz de involucrados: agente, posición (cooperante, beneficiario, oponente o perjudicado), problemas percibidos, intereses o expectativas y contribución. Cooperante es quien apoya, financia, autoriza u opera; beneficiario, quien recibe los beneficios; oponente o perjudicado, quien resulta afectado en su patrimonio o puede obstaculizar.

## 5
El problema central, sus causas y efectos y el objetivo ya están estandarizados en listas; se eligen los que correspondan y se sustentan con evidencias del diagnóstico.

## 5.01
Problema central (dos opciones): «Unidades Productoras en riesgo frente a inundaciones» cuando no hay defensa (Creación) y «Unidades Productoras en riesgo acceden a servicios de protección inadecuados frente a inundaciones» cuando la defensa existe pero no cumple (Recuperación). Causas directas: desbordes del agua del río, ineficiente gestión del servicio, baja resiliencia de las unidades productoras; cada una con sus causas indirectas. Efectos directos e indirectos de la lista. Cada causa directa y cada efecto lleva su sustento (evidencias).

## 5.02
El objetivo central, los medios y los fines se arman solos, en positivo. Se definen las acciones de cada medio fundamental (hasta tres): naturaleza de la acción y activo. Las estructuras (muro, dique, espigón, cobertura vegetal) llevan Construcción, Reparación, Remodelación, Reforzamiento Estructural o Adecuación; las capacidades, planes, manuales y regulaciones llevan Implementación. El formato clasifica cada acción como excluyente, independiente o complementaria.

## 5.03
Alternativas de solución: grupos de acciones que logran el objetivo. Las estructuras son mutuamente excluyentes (una alternativa u otra); las capacidades son complementarias o independientes y van en todas las alternativas. Si solo hay una alternativa, se sustenta.

## 6
Fija el periodo de análisis de costos y beneficios.

## 6.01
El sector estableció 10 años de evaluación para la fase de Funcionamiento. Se registran, por alternativa, los años de ejecución (con los estudios definitivos), la vida útil de diseño de la infraestructura y el tiempo que durará la demanda.

## 7
La brecha es la diferencia entre la demanda con proyecto y la oferta optimizada, medidas en unidades productoras de bienes y servicios.

## 7.01
El servicio es la protección en riberas de río y su unidad de medida, la unidad productora de bienes y servicios. No se llena nada.

## 7.02
La demanda son las unidades productoras sin protección analizadas en el diagnóstico (2.06). El formato la toma sola.

## 7.03
Demanda proyectada: se mantiene constante en el horizonte. Puede ser menor que el número de unidades productoras analizadas si no todas se van a proteger.

## 7.04
Oferta optimizada sin proyecto: activo, capacidad actual (unidades productoras que protege hoy), acciones de optimización sin inversión importante y capacidad optimizada. Si la oferta no se puede optimizar, la capacidad optimizada es igual a la actual. En un proyecto de Creación la oferta es cero.

## 7.05
Proyección de la oferta: la misma en todo el horizonte. No se llena nada.

## 7.06
Brecha del servicio: la calcula el formato.

## 8
Analiza el tamaño, la localización y la tecnología de cada alternativa y fija las metas físicas.

## 8.01
Factores del tamaño: número de unidades productoras que se van a proteger, longitud del punto crítico fijada por la ANA y caudal de diseño según el periodo de retorno (50 años junto a terrenos agrícolas, 100 años junto a centros poblados). El texto ya viene en el formato.

## 8.02
Las obras se ubican en la faja marginal del río, donde protegen a los centros poblados y a los bienes y servicios públicos en riesgo; depende de la ubicación del punto crítico. El texto ya viene en el formato.

## 8.03
Tecnología de cada estructura: activo, tipo de tecnología (material propio o de préstamo, concreto armado o ciclópeo, enrocado, gaviones, colchón tipo Reno, bolsacreto, geobolsas, geoceldas, plantación…), hasta tres factores que condicionan la elección y su sustento.

## 8.04
Medidas de reducción del riesgo de desastres propuestas para las alternativas, según el análisis de exposición, fragilidad y resiliencia.

## 8.05
Resumen de cada alternativa: tamaño, localización, tecnología, resultado final, características relevantes del diseño técnico preliminar y documentos que lo respaldan.

## 8.06
Metas físicas: naturaleza, activo y unidades salen solos de 5.03. Se escribe la cantidad de la unidad física (número de estructuras o de actividades) y, en las estructuras, la dimensión física: metros lineales (muro, dique, espigón) o metros cuadrados (cobertura vegetal).

## 9
Planifica la ejecución y define quién se encargará de la operación y mantenimiento.

## 9.01
Plan de implementación por alternativa: duración total y, por cada etapa (expediente técnico, supervisión, ejecución, equipos, liquidación), las fechas de inicio y fin y el órgano responsable. Los plazos deben ser realistas: contrataciones, permisos, CIRA, certificación ambiental, autorización de la ANA para obras en la faja marginal y la época de estiaje para trabajar en el cauce.

## 9.02
Modalidad de ejecución: administración directa, por contrata, APP, núcleo ejecutor u Obras por Impuestos.

## 9.03
Condiciones previas relevantes en la fase de Formulación y Evaluación y en la de Ejecución: saneamiento, factibilidad de servicios, CIRA, licencias, certificación ambiental, autorizaciones. Se marca la que aplica y se describe su estado situacional.

## 9.04
Entidad u organización que se hará cargo de la operación y mantenimiento de la defensa.

## 9.05
Fuente de financiamiento de cada alternativa: recursos ordinarios, directamente recaudados, por operaciones oficiales de crédito, donaciones y transferencias o recursos determinados.

## 10
Sustenta que el servicio de protección se mantendrá durante la vida del proyecto.

## 10.01
Capacidad institucional: órgano técnico responsable de la operación y mantenimiento, disponibilidad oportuna de recursos, arreglos institucionales y capacidad de gestión del operador, cada uno con los documentos que lo sustentan.

## 10.02
Gestión integral de los riesgos: tipo de riesgo, descripción, probabilidad de ocurrencia (Baja, Media, Alta), impacto (Bajo, Medio, Alto) y medidas de mitigación.

## 11
Costos a precios de mercado, con sus fuentes y fechas. No se incluyen imprevistos ni reajustes de precios.

## 11.01
Costo de cada acción = costo unitario por meta física. Luego, las medidas de reducción del riesgo y ambientales, los gastos generales, la utilidad y el IGV (por separado para la infraestructura y para los intangibles) y los otros costos: gestión del proyecto, expediente técnico, supervisión y liquidación. El total no debe pasar de 15 000 UIT.

## 11.02
Para la tipología Defensas ribereñas solo se estiman costos de MANTENIMIENTO, sin proyecto y con proyecto, por año, y se deja en blanco la operación. En un proyecto de Creación, sin defensa previa, el costo sin proyecto es cero. Hay que evidenciar el compromiso de la entidad que hará el mantenimiento.

## 11.03
Cronograma de inversión: fecha de inicio, tipo de periodo (mes, bimestre, trimestre, semestre o año), número de periodos y monto de cada acción y rubro en cada periodo. El total debe coincidir con el costo de inversión.

## 11.04
Cronograma de metas físicas: porcentaje de avance de cada acción en cada periodo; cada acción suma 100 %.

## CEV
Los beneficios de la protección son los costos y pérdidas que se evitan cuando ocurre la inundación. Esta hoja los calcula y los pasa a la evaluación social. No se debe contar dos veces el mismo beneficio.

## CEV.1
Pérdida de la producción agrícola: área perdida por sector de riego o predio, área afectada por cultivo, rendimiento, precio en chacra, costo de producción a precios privados y sociales, factor de daños (de 0 a 1) y factor del precio social de la divisa.

## CEV.2
Pérdida de terrenos agrícolas por erosión: por cada sector, el porcentaje de la superficie que se pierde y el valor neto de la producción por hectárea, a precios privados y sociales. El formato lo lleva a valor de la tierra con la tasa social de descuento (8 %).

## CEV.3
Costos de recuperación (reconstrucción) que se evitan, por cada unidad productora de la hoja «Identificación UP».

## CEV.4
Costos de rehabilitación que se evitan, por cada unidad productora.

## CEV.5
Costos de atención de la emergencia que se evitan, por cada unidad productora.

## CEV.6
Otros costos evitados: atención de enfermedades, daños a viviendas y propiedad privada, interrupción del tránsito, otros.

## 12
Evaluación social con la metodología costo-beneficio.

## 12.01
Beneficios sociales: se eligen de la lista y el formato completa su tipo, descripción, procedimiento de cálculo y fuentes. Los montos vienen de la hoja «Costos Evitados».

## 12.02
Costos sociales: el costo de cada acción se descompone en porcentajes por tipo de insumo (no transable, transable, mano de obra calificada, semicalificada y no calificada, combustibles) y se corrige con los factores del Anexo de parámetros de evaluación social.

## 12.03
Flujo de beneficios y costos a precios sociales: lo calcula el formato.

## 12.04
VAN social, tasa interna de retorno social y ratio beneficio/costo: los calcula el formato con la tasa social de descuento. El proyecto es rentable si el VAN social es mayor que cero.

## 12.05
Análisis de sensibilidad de la alternativa 1 ante cambios del costo de inversión y de los beneficios: lo calcula el formato.

## 13
Matriz de marco lógico: la arma el formato con los fines, el propósito, los componentes y las acciones.

## 14
Conclusiones y recomendaciones de la evaluación.

## 14.01
Conclusiones: cumplimiento de los tres atributos de un proyecto de inversión (cierre de brechas, contribución al bienestar y sostenibilidad) y juicio técnico sobre la calidad de la información empleada.

## 14.02
Recomendaciones: siguiente nivel de estudio, aprobación, variables críticas del costo de inversión, condiciones que podrían afectar la sostenibilidad y otros aspectos.
