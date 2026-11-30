# Guion del video (máx. 3 minutos)

Enlace del video: <https://drive.google.com/drive/folders/1V8KA3fb3Uox4wGAbj0ObNuDGY2T3KbIB?usp=drive_link>

Narración a ritmo natural (≈ 150 palabras por minuto). Las diapositivas están en `presentacion_video.tex`. El reparto es una propuesta y se puede cambiar en `scripts/generar_presentacion.py` (diccionario `HABLA` y el último parámetro de cada `slide`).

## Clasificación con RNA de los grupos de DBSCAN  (0:00 a 0:08) · Habla: Gabriel Pérez Aguilar
Hola, somos Gabriel Pérez, José Eduardo García, Stefano Mijangos y Luis Ángel Martínez. Presentamos una red neuronal que clasifica los grupos que encuentra DBSCAN en una base de granos.

## Los datos y el análisis exploratorio  (0:08 a 0:25) · Habla: Gabriel Pérez Aguilar
Exploramos los datos con ydata-profiling. Son trece mil seiscientos once granos con dieciséis medidas y sin clase. Encontramos sesenta y ocho duplicados, escalas muy distintas, variables casi idénticas entre sí y valores extremos.

## Preprocesamiento  (0:25 a 0:45) · Habla: Gabriel Pérez Aguilar
Quitamos los duplicados y recortamos los valores extremos con la regla del rango intercuartil, sin borrar ninguna fila. Después transformamos los datos con Yeo-Johnson, estandarizamos y reducimos a cuatro componentes principales.

## DBSCAN nivel 1: ruido global  (0:45 a 1:05) · Habla: José Eduardo García Rojas
Con DBSCAN buscamos el ruido global con una rejilla de épsilon y puntos mínimos. Elegimos épsilon uno punto uno y sesenta puntos. Eliminamos seiscientos cincuenta y cuatro puntos, el cuatro punto ocho por ciento.

## DBSCAN nivel 2: grupos y clases  (1:05 a 1:25) · Habla: José Eduardo García Rojas
Con los datos limpios, DBSCAN con épsilon cero punto ocho encontró tres grupos, con silhouette de cero punto cuarenta y seis. Cada grupo es una clase: granos pequeños, grandes y alargados.

## Muestreo estratificado  (1:25 a 1:40) · Habla: Stefano Mijangos Martínez
Dividimos con muestreo aleatorio estratificado por clase: setenta por ciento para entrenar y quince y quince para validación y prueba. Cada partición conserva la proporción de clases y no comparten filas.

## Optimización de hiperparámetros  (1:40 a 2:00) · Habla: Stefano Mijangos Martínez
Para la red probamos una rejilla de quinientas setenta y seis configuraciones con validación cruzada de cinco folds: capas, neuronas, tasa de aprendizaje, momentum, épocas y regularización. Usamos descenso por gradiente con paro temprano y el F1 macro como métrica principal.

## Experimentos y variación estadística  (2:00 a 2:25) · Habla: Stefano Mijangos Martínez
Repetimos la validación cruzada cinco veces. Los cinco mejores candidatos no difieren de forma significativa, así que elegimos el más pequeño: tres capas de treinta y dos, dieciséis y ocho neuronas. El F1 macro varía unas cuatro milésimas y la brecha con entrenamiento es mínima, así que no hay sobreajuste.

## Resultados en test  (2:25 a 2:40) · Habla: Luis Ángel Martínez González
En prueba, la red obtiene F1 macro de cero punto novecientos noventa y cuatro, con seis errores en mil novecientos treinta y cuatro granos. Un modelo que siempre predice la clase mayoritaria obtiene cero punto veintiséis.

## Ventajas y áreas de mejora  (2:40 a 2:55) · Habla: Luis Ángel Martínez González
Las ventajas son un flujo reproducible y una selección sin usar la prueba. La principal área de mejora es que las clases salen de DBSCAN con las mismas variables, por eso un modelo lineal casi iguala a la red. Falta validar con una etiqueta externa.

**Total:** 361 palabras ≈ 2.4 min a 150 palabras por minuto.
