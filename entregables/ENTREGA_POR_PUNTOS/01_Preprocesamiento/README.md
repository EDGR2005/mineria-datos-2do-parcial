# Punto 1 · Preprocesamiento con DBSCAN (2.5 pts)
Equipo: Gabriel Pérez Aguilar (202364686), José Eduardo García Rojas (202361892), Stefano Mijangos Martínez (202363738), Luis Ángel Martínez González (202363322). Profesor: Ivan Olmos Pineda.

**Consigna.** Preprocesar la base para eliminar problemas como ruido y desviaciones; usar DBSCAN para detectar ruido global, ajustándolo al dataset y eligiendo métricas para medir la calidad de los grupos; documentar cómo se aplicó; asignar una clase a los grupos generados. Archivo: `preprocesameinto.py` (la consigna escribe así el nombre; `preprocesamiento.py` es el módulo que ejecuta).

## Qué se hizo
1. **EDA** (`00_eda.ipynb`, `eda_raw.html`): 13,611 granos y 16 variables, sin clase. Hallazgos: 68 duplicados, escalas muy distintas, 15 pares con |r| > 0.95, asimetría y valores extremos (22% de filas con algún atípico por IQR).
2. **Duplicados:** se eliminan 68 (quedan 13,543).
3. **Winsorización IQR 1.5:** recorta cada variable a [Q1 − 1.5·IQR, Q3 + 1.5·IQR]; 3,004 filas con algún recorte, ninguna eliminada.
4. **Espacio de DBSCAN:** Yeo-Johnson + estandarización + PCA al 95% (4 componentes).
5. **Nivel 1, ruido global:** rejilla de ε y MinPts; criterio: ruido entre 2% y 6% y MinPts alto. Elegido ε = 1.1, MinPts = 60: **654 puntos (4.83%) eliminados**.
6. **Nivel 2, clases:** rejilla con ε menor sobre los datos limpios; métricas silhouette, Davies-Bouldin y Calinski-Harabasz. Elegido ε = 0.8, MinPts = 60: 3 clusters, silhouette 0.4642, Davies-Bouldin 0.6655, Calinski-Harabasz 5493.7. Cada cluster es una clase; los puntos de baja densidad (32.9%) se asignan al núcleo más cercano (`es_nucleo` = 0).

## Resultado
`datos/dataset_limpio.csv`: 12,889 filas, 16 variables + `clase` (0: 63.18%, 1: 25.56%, 2: 11.26%) + `es_nucleo` (auditoría; no es predictor).

## Archivos
- `preprocesameinto.py`, `preprocesamiento.py` · `01_preprocesamiento.ipynb` (explicación y gráficas) · `00_eda.ipynb`, `eda_raw.html`
- `datos/dataset_limpio.csv` · `tablas/` (rejillas, winsorización, perfil de clases) · `figuras/`

Para ejecutar el código, usar el proyecto completo (ZIP general o repositorio): los scripts usan rutas relativas a la raíz del proyecto (`python src/preprocesameinto.py`).
