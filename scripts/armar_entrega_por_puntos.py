"""Arma entregables/ENTREGA_POR_PUNTOS/ con una carpeta por punto de la consigna.

Cada carpeta contiene el código, el notebook, los datos de salida, las tablas, las figuras y un README
con el resumen del punto. Las cifras se leen de reports/tables/. Antes de ejecutar este script hay que
haber corrido scripts/generar_informe.py (que genera el informe y la presentación).

Uso:  python scripts/armar_entrega_por_puntos.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "entregables/ENTREGA_POR_PUNTOS"
SEG = RAIZ / "entregables/segundoParcial"
TAB, FIG = RAIZ / "reports/tables", RAIZ / "reports/figures"

if DEST.exists():
    shutil.rmtree(DEST)
DEST.mkdir(parents=True)

r1 = json.loads((TAB / "01_resumen.json").read_text())
r2 = json.loads((TAB / "02_resumen.json").read_text())
sel = json.loads((TAB / "03_seleccion.json").read_text())
mt = pd.read_csv(TAB / "04_metricas_test.csv", index_col=0)["valor"]
boot = pd.read_csv(TAB / "04_bootstrap_test.csv", index_col=0)
cv = pd.read_csv(TAB / "04_cv_repetida_resumen.csv")
m2 = cv[(cv.modelo == "M2") & (cv.metrica == "f1_macro")].iloc[0]
sem = pd.read_csv(TAB / "04_variacion_semillas_validation.csv")
comp = pd.read_csv(TAB / "04_comparacion_modelos.csv", index_col=0)
N1, N2, W = r1["nivel1"], r1["nivel2"], r1["winsorizacion"]
dist = pd.read_csv(TAB / "01_distribucion_clases.csv", index_col=0)


def copiar(origen: Path, destino: Path):
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origen, destino)


def copiar_prefijos(carpeta: Path, patron: str, destino: Path):
    for f in sorted(carpeta.glob(patron)):
        if f.is_file():
            copiar(f, destino / f.name)


def readme(carpeta: Path, texto: str):
    (carpeta / "README.md").write_text(texto.strip() + "\n", encoding="utf-8")


EQUIPO = ("Equipo: Gabriel Pérez Aguilar (202364686), José Eduardo García Rojas (202361892), "
          "Stefano Mijangos Martínez (202363738), Luis Ángel Martínez González (202363322). Profesor: Ivan Olmos Pineda.")

# ------------------------------------------------------------------ 01
c = DEST / "01_Preprocesamiento"
copiar(RAIZ / "src/preprocesameinto.py", c / "preprocesameinto.py")
copiar(RAIZ / "src/preprocesamiento.py", c / "preprocesamiento.py")
copiar(RAIZ / "notebooks/00_eda.ipynb", c / "00_eda.ipynb")
copiar(RAIZ / "notebooks/01_preprocesamiento.ipynb", c / "01_preprocesamiento.ipynb")
copiar(RAIZ / "reports/eda_raw.html", c / "eda_raw.html")
copiar(RAIZ / "data/processed/dataset_limpio.csv", c / "datos/dataset_limpio.csv")
copiar_prefijos(TAB, "00_*", c / "tablas"); copiar_prefijos(TAB, "01_*", c / "tablas")
copiar_prefijos(FIG, "00_*", c / "figuras"); copiar_prefijos(FIG, "01_*", c / "figuras")
readme(c, f"""
# Punto 1 · Preprocesamiento con DBSCAN (2.5 pts)
{EQUIPO}

**Consigna.** Preprocesar la base para eliminar problemas como ruido y desviaciones; usar DBSCAN para detectar ruido global, ajustándolo al dataset y eligiendo métricas para medir la calidad de los grupos; documentar cómo se aplicó; asignar una clase a los grupos generados. Archivo: `preprocesameinto.py` (la consigna escribe así el nombre; `preprocesamiento.py` es el módulo que ejecuta).

## Qué se hizo
1. **EDA** (`00_eda.ipynb`, `eda_raw.html`): 13,611 granos y 16 variables, sin clase. Hallazgos: {r1['duplicados_eliminados']} duplicados, escalas muy distintas, 15 pares con |r| > 0.95, asimetría y valores extremos (22% de filas con algún atípico por IQR).
2. **Duplicados:** se eliminan {r1['duplicados_eliminados']} (quedan {r1['filas_sin_duplicados']:,}).
3. **Winsorización IQR 1.5:** recorta cada variable a [Q1 − 1.5·IQR, Q3 + 1.5·IQR]; {W['filas_con_algun_recorte']:,} filas con algún recorte, ninguna eliminada.
4. **Espacio de DBSCAN:** Yeo-Johnson + estandarización + PCA al 95% (4 componentes).
5. **Nivel 1, ruido global:** rejilla de ε y MinPts; criterio: ruido entre 2% y 6% y MinPts alto. Elegido ε = {N1['eps']}, MinPts = {int(N1['min_samples'])}: **{r1['ruido_global_eliminado']} puntos ({N1['ruido_pct']}%) eliminados**.
6. **Nivel 2, clases:** rejilla con ε menor sobre los datos limpios; métricas silhouette, Davies-Bouldin y Calinski-Harabasz. Elegido ε = {N2['eps']}, MinPts = {int(N2['min_samples'])}: 3 clusters, silhouette {N2['silhouette']}, Davies-Bouldin {N2['davies_bouldin']}, Calinski-Harabasz {N2['calinski_harabasz']}. Cada cluster es una clase; los puntos de baja densidad ({N2['ruido_pct']}%) se asignan al núcleo más cercano (`es_nucleo` = 0).

## Resultado
`datos/dataset_limpio.csv`: {r1['filas_finales']:,} filas, 16 variables + `clase` (0: {dist.loc[0, 'porcentaje']}%, 1: {dist.loc[1, 'porcentaje']}%, 2: {dist.loc[2, 'porcentaje']}%) + `es_nucleo` (auditoría; no es predictor).

## Archivos
- `preprocesameinto.py`, `preprocesamiento.py` · `01_preprocesamiento.ipynb` (explicación y gráficas) · `00_eda.ipynb`, `eda_raw.html`
- `datos/dataset_limpio.csv` · `tablas/` (rejillas, winsorización, perfil de clases) · `figuras/`

Para ejecutar el código, usar el proyecto completo (ZIP general o repositorio): los scripts usan rutas relativas a la raíz del proyecto (`python src/preprocesameinto.py`).
""")

# ------------------------------------------------------------------ 02
c = DEST / "02_Muestreo"
copiar(RAIZ / "src/muestreo.py", c / "muestreo.py")
copiar(RAIZ / "notebooks/02_muestreo.ipynb", c / "02_muestreo.ipynb")
for n in ("train", "validation", "test"):
    copiar(RAIZ / f"data/processed/{n}.csv", c / f"datos/{n}.csv")
copiar_prefijos(TAB, "02_*", c / "tablas"); copiar_prefijos(FIG, "02_*", c / "figuras")
readme(c, f"""
# Punto 2 · Muestreo (2.0 pts)
{EQUIPO}

**Consigna.** Definir la técnica de muestreo para la muestra libre de inconsistencias, presentar en detalle los aspectos considerados y generar train, validation y test; se recomienda estratificar con los grupos de la etapa 1. Archivo: `muestreo.py`.

## Qué se hizo
- **Técnica:** muestreo aleatorio estratificado sin reemplazo, estrato = `clase` (DBSCAN). Con clases de 63%, 26% y 11%, estratificar evita que la clase menor varíe por azar entre particiones.
- **Proporciones:** 70% train, 15% validation, 15% test, en dos cortes estratificados. Semilla {r2['semilla']}.
- **Tamaños:** train {r2['tamanos']['train']:,}, validation {r2['tamanos']['validation']:,}, test {r2['tamanos']['test']:,}.
- **Verificaciones:** chi-cuadrada de homogeneidad de clases p = {r2['chi2']['p_valor']}; Kolmogorov-Smirnov por variable (32 pruebas) sin ninguna p < 0.05; 0 filas compartidas entre particiones.
- **Uso:** train ajusta, validation comprueba, test es solo para el reporte final.

## Archivos
- `muestreo.py` (recibe `dataset_limpio.csv` y genera los tres CSV) · `02_muestreo.ipynb` · `datos/train.csv`, `validation.csv`, `test.csv` · `tablas/` · `figuras/`
""")

# ------------------------------------------------------------------ 03
c = DEST / "03_Optimizacion_Hiperparametros"
copiar(RAIZ / "src/entrenamiento.py", c / "entrenamiento.py")
copiar(RAIZ / "notebooks/03_entrenamiento.ipynb", c / "03_entrenamiento.ipynb")
copiar_prefijos(TAB, "03_*", c / "tablas"); copiar_prefijos(FIG, "03_*", c / "figuras")
for n in ("mlp_seleccionado", "mlp_mejor_cv"):
    copiar(RAIZ / f"models/{n}.joblib", c / f"modelos/{n}.joblib")
s_ = sel["seleccionado"]; m_ = sel["mejor_cv"]
readme(c, f"""
# Punto 3 · Optimización de hiperparámetros (2.0 pts)
{EQUIPO}

**Consigna.** Establecer el proceso de optimización por rejilla de la red (neuronas, capas ocultas, épocas, LR, momentum, etc.) con scikit-learn (`MLPClassifier`), indicar otros parámetros propios de la herramienta y buscar modelos que generalicen. Archivo: `entrenamiento.py`.

## Qué se hizo
- **Modelo:** `Pipeline(StandardScaler, MLPClassifier)`; el escalador se ajusta solo con el entrenamiento de cada fold.
- **Rejilla (576 configuraciones × 5 folds = 2,880 ajustes):** 8 arquitecturas (1 a 3 capas, 8 a 64 neuronas), LR 0.001/0.01/0.05, momentum 0/0.5/0.9, épocas máximas 50/300, α 1e-4/1e-2, activación relu/tanh.
- **Otros parámetros de scikit-learn:** `solver='sgd'` (único con momentum), `nesterovs_momentum`, `learning_rate='constant'`, `batch_size='auto'`, `early_stopping=True` (validation_fraction 0.1, `n_iter_no_change` 10, `tol` 1e-4), `shuffle`, `random_state`.
- **Métrica principal:** F1 macro (clases desbalanceadas); también accuracy y balanced accuracy.
- **Selección anti-sobreajuste:** regla de una desviación estándar con desempate por menor brecha entrenamiento–validación y menos parámetros.

## Resultado
- Mejor por F1 de validación cruzada: {m_['hidden_layer_sizes']}, LR {m_['learning_rate_init']}, momentum {m_['momentum']}, {m_['activation']}: F1 macro {m_['cv_f1_macro']:.4f}.
- Seleccionada por la regla: {s_['hidden_layer_sizes']}, LR {s_['learning_rate_init']}, momentum {s_['momentum']}, {s_['activation']}: F1 macro {s_['cv_f1_macro']:.4f}.
- 224 de 576 configuraciones superan 0.98; la brecha entrenamiento–validación es muy pequeña en toda la rejilla. La LR y el momentum son lo que más importa.

## Archivos
- `entrenamiento.py` · `03_entrenamiento.ipynb` · `tablas/03_rejilla_resultados.csv` (576 filas), `03_seleccion.json` · `figuras/` · `modelos/`

La búsqueda completa tarda unos 45 minutos con 8 núcleos (`python src/entrenamiento.py --rejilla reducida` para una prueba rápida).
""")

# ------------------------------------------------------------------ 04
c = DEST / "04_Experimentos"
copiar(RAIZ / "notebooks/04_experimentos.ipynb", c / "04_experimentos.ipynb")
copiar_prefijos(TAB, "04_*", c / "tablas"); copiar_prefijos(FIG, "04_*", c / "figuras")
copiar(RAIZ / "models/mlp_final.joblib", c / "modelos/mlp_final.joblib")
readme(c, f"""
# Punto 4 · Experimentos y variación estadística (2.5 pts)
{EQUIPO}

**Consigna.** Realizar los experimentos para determinar el mejor modelo sin sobreajuste, con las métricas pertinentes; documentar con tablas y gráficas la evolución de los resultados y calcular la variación estadística estimada.

## Qué se hizo (`04_experimentos.ipynb`)
1. **Candidatos:** las 5 mejores configuraciones distintas de la rejilla (M1 a M5).
2. **Validación cruzada repetida 5×5** (25 medidas por modelo) sobre train, con intervalo de confianza corregido de Nadeau-Bengio.
3. **Comparación pareada (prueba t):** ninguna diferencia significativa (p mínimo {comp.p_valor.min():.2f}); se elige el modelo más pequeño de mayor F1 medio: **M2**, MLP (32, 16, 8), tanh, LR 0.05, momentum 0.9, 1,235 parámetros.
4. **Sobreajuste:** curva de aprendizaje, curvas por época, brecha entrenamiento–validación.
5. **Variación por inicialización:** 10 semillas evaluadas en validation.
6. **Evaluación en test** del modelo ya elegido, con bootstrap (2,000 remuestreos), matriz de confusión y ROC.
7. **Referencia:** clasificador de clase mayoritaria.

## Resultados
| Evidencia | Valor |
|---|---|
| CV repetida 5×5, F1 macro de M2 | {m2['media']:.4f} ± {m2['desv_est']:.4f} (IC 95% [{m2['ic95_inf']:.4f}, {m2['ic95_sup']:.4f}]) |
| 10 semillas, validation, F1 macro | {sem.f1_macro.mean():.4f} ± {sem.f1_macro.std():.4f} |
| Test: F1 macro | {mt['f1_macro']:.4f} (IC 95% [{boot.loc['f1_macro', 'ic95_inf']:.4f}, {boot.loc['f1_macro', 'ic95_sup']:.4f}]) |
| Test: accuracy / balanced accuracy | {mt['accuracy']:.4f} / {mt['balanced_accuracy']:.4f} |
| Test: AUC ROC macro | {mt['auc_roc_macro_ovr']:.5f} |

**Interpretación.** La variación estimada del F1 macro es de unas 0.004. El resultado alto se debe a que las clases las generó DBSCAN con las mismas variables que recibe la red: un modelo lineal casi la iguala (F1 0.9877 en test). Con etiquetas barajadas la red cae a F1 0.27, así que no hay fuga de información. Detalle en la sección 6 del informe.

## Archivos
- `04_experimentos.ipynb` · `tablas/04_*.csv` · `figuras/04_*.png` · `modelos/mlp_final.joblib`
""")

# ------------------------------------------------------------------ 05
c = DEST / "05_Video"
for n in ("presentacion_video.pdf", "presentacion_video.tex", "guion_video.md"):
    copiar(SEG / n, c / n)
for n in ("01_clases_dbscan.png", "00_correlacion.png", "01_winsorizacion.png", "01_ruido_global.png", "02_proporcion_clases.png",
          "03_lr_momentum.png", "04_curva_aprendizaje.png", "04_matriz_confusion_roc_test.png"):
    copiar(FIG / n, c / "figuras" / n)
readme(c, f"""
# Punto 5 · Video de máximo 3 minutos (1.0 pt)
{EQUIPO}

**Consigna.** Video de no más de 3 minutos que explique el proceso general, los resultados, las ventajas y las áreas de mejora, con un enlace para verlo.

**Enlace del video:** <https://drive.google.com/drive/folders/1V8KA3fb3Uox4wGAbj0ObNuDGY2T3KbIB?usp=drive_link>

## Archivos
- `presentacion_video.pdf` (11 diapositivas; fuente en `presentacion_video.tex`, con `figuras/`).
- `guion_video.md`: narración por diapositiva con el tiempo orientativo y quién habla. La narración suma 361 palabras (≈ 2:25 a ritmo normal). El reparto entre los cuatro integrantes es una propuesta y se puede cambiar.

Para ensayar con las notas de narración, descomentar `\\setbeameroption{{show notes}}` en el `.tex`.
""")

# ------------------------------------------------------------------ raíz
for n in ("informe_segundo_parcial.pdf", "informe_segundo_parcial.tex"):
    copiar(SEG / n, DEST / n)
for f in (SEG / "figuras").glob("*"):
    copiar(f, DEST / "figuras" / f.name)
copiar(RAIZ / "requirements.txt", DEST / "requirements.txt")
readme(DEST, f"""
# Entrega por puntos · 2.º parcial · Minería de datos (BUAP-FCC)
{EQUIPO}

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
""")

total = sum(f.stat().st_size for f in DEST.rglob("*") if f.is_file())
print(sum(1 for f in DEST.rglob("*") if f.is_file()), "archivos;", round(total / 1e6, 1), "MB")
for d in sorted(p for p in DEST.iterdir() if p.is_dir() and p.name != "figuras"):
    print(" ", d.name, sorted(x.name for x in d.iterdir()))
