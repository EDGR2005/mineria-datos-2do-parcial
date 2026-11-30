# Punto 2 · Muestreo (2.0 pts)
Equipo: Gabriel Pérez Aguilar (202364686), José Eduardo García Rojas (202361892), Stefano Mijangos Martínez (202363738), Luis Ángel Martínez González (202363322). Profesor: Ivan Olmos Pineda.

**Consigna.** Definir la técnica de muestreo para la muestra libre de inconsistencias, presentar en detalle los aspectos considerados y generar train, validation y test; se recomienda estratificar con los grupos de la etapa 1. Archivo: `muestreo.py`.

## Qué se hizo
- **Técnica:** muestreo aleatorio estratificado sin reemplazo, estrato = `clase` (DBSCAN). Con clases de 63%, 26% y 11%, estratificar evita que la clase menor varíe por azar entre particiones.
- **Proporciones:** 70% train, 15% validation, 15% test, en dos cortes estratificados. Semilla 67.
- **Tamaños:** train 9,021, validation 1,934, test 1,934.
- **Verificaciones:** chi-cuadrada de homogeneidad de clases p = 1.0; Kolmogorov-Smirnov por variable (32 pruebas) sin ninguna p < 0.05; 0 filas compartidas entre particiones.
- **Uso:** train ajusta, validation comprueba, test es solo para el reporte final.

## Archivos
- `muestreo.py` (recibe `dataset_limpio.csv` y genera los tres CSV) · `02_muestreo.ipynb` · `datos/train.csv`, `validation.csv`, `test.csv` · `tablas/` · `figuras/`
