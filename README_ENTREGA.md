# 2.º parcial · Minería de datos · BUAP-FCC

Profesor: Ivan Olmos Pineda

Equipo:
- Gabriel Pérez Aguilar (202364686)
- José Eduardo García Rojas (202361892)
- Stefano Mijangos Martínez (202363738)
- Luis Ángel Martínez González (202363322), mg202363322@alm.buap.mx

Clasificación con una red neuronal (MLP de scikit-learn) de los grupos que identifica DBSCAN en `Dataset.csv` (13,611 granos, 16 variables). Semilla de todo el trabajo: **67**.

## Contenido
| Ruta | Qué es |
|---|---|
| `informe_segundo_parcial.pdf` (+ `.tex`) | Informe: una sección por punto de la consigna |
| `presentacion_video.pdf` (+ `.tex`), `guion_video.md` | Diapositivas y guion del video (máx. 3 min) |
| `src/preprocesameinto.py` | Punto 1 (nombre literal de la consigna). Alias de `src/preprocesamiento.py` |
| `src/muestreo.py` | Punto 2: genera `train.csv`, `validation.csv`, `test.csv` |
| `src/entrenamiento.py` | Punto 3: rejilla de hiperparámetros del MLP |
| `notebooks/00_eda.ipynb` … `04_experimentos.ipynb` | Un notebook por etapa (EDA, 1, 2, 3, 4), con salidas guardadas |
| `data/raw/` | Base original (`datos.rar`, `Dataset.csv`, `Dataset.txt`) |
| `data/processed/` | **Base trabajada**: `dataset_limpio.csv` (con `clase`), `train.csv`, `validation.csv`, `test.csv` |
| `reports/tables`, `reports/figures` | Tablas y figuras de todos los experimentos; `reports/eda_raw.html` es el reporte de ydata-profiling |
| `models/` | Modelos guardados; el final es `mlp_final.joblib` |
| `scripts/generar_informe.py` | Regenera el informe y la presentación (.tex) a partir de `reports/tables` |

## Reproducir (desde la raíz del proyecto)
```bash
pip install -r requirements.txt
python src/preprocesameinto.py     # data/processed/dataset_limpio.csv
python src/muestreo.py             # train/validation/test.csv
python src/entrenamiento.py        # rejilla de 576 configuraciones (~45 min con 8 núcleos)
# python src/entrenamiento.py --rejilla reducida   # prueba rápida
```
Los experimentos de la etapa 4 están en `notebooks/04_experimentos.ipynb` (se ejecuta después de `entrenamiento.py`).
Para compilar el informe y la presentación: `pdflatex` (o `tectonic`) sobre los `.tex` de esta carpeta, con la carpeta `figuras/` al lado.

## Pendiente
- Enlace del video: **pendiente de agregar** (en `informe_segundo_parcial.tex` y `presentacion_video.tex`, macro `\EnlaceVideo`).
