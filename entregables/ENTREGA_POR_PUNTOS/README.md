# Entrega por puntos · 2.º parcial · Minería de datos (BUAP-FCC)
Equipo: Gabriel Pérez Aguilar (202364686), José Eduardo García Rojas (202361892), Stefano Mijangos Martínez (202363738), Luis Ángel Martínez González (202363322). Profesor: Ivan Olmos Pineda.

Clasificación con una red neuronal (MLP de scikit-learn) de los grupos que identifica DBSCAN en `Dataset.csv` (13,611 granos, 16 variables). Semilla de todo el trabajo: 67.

| Carpeta | Punto de la consigna | Peso |
|---|---|---|
| `01_Preprocesamiento/` | Preprocesamiento con DBSCAN y asignación de clases | 2.5 |
| `02_Muestreo/` | Muestreo estratificado; train, validation y test | 2.0 |
| `03_Optimizacion_Hiperparametros/` | Rejilla de hiperparámetros del MLP | 2.0 |
| `04_Experimentos/` | Mejor modelo, sobreajuste y variación estadística | 2.5 |
| `05_Video/` | Presentación, guion y enlace del video | 1.0 |

En la raíz: `informe_segundo_parcial.pdf` (informe, una sección por punto; fuente `.tex` con `figuras/`) y `requirements.txt`.

Cada carpeta tiene su propio `README.md` con el resumen del punto y la lista de archivos. Los scripts de `src/` usan rutas relativas a la raíz del proyecto; para ejecutarlos se usa el proyecto completo (ZIP general `entrega_segundo_parcial.zip` o el repositorio https://github.com/EDGR2005/mineria-datos-2do-parcial).
