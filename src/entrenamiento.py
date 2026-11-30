"""Etapa 3: optimización de hiperparámetros del MLP (rejilla) con scikit-learn.

Modelo: Pipeline(StandardScaler -> MLPClassifier).
  - El escalado se ajusta SOLO con las filas de entrenamiento de cada fold (sin fuga).
  - Predictores: las 16 variables geométricas. `clase` es la etiqueta; `es_nucleo` es auditoría
    de DBSCAN y se excluye.

Rejilla (GridSearchCV, validación cruzada estratificada de 5 folds SOLO sobre train):
  hidden_layer_sizes   número de capas ocultas y de neuronas por capa
  learning_rate_init   tasa de aprendizaje (LR)
  momentum             momento del descenso por gradiente (solo existe con solver='sgd')
  max_iter             número máximo de épocas
  alpha                regularización L2 (control de sobreajuste)
  activation           función de activación de las capas ocultas

Parámetros propios de scikit-learn que se fijan y por qué:
  solver='sgd'             único solver con `momentum` y `learning_rate`
  nesterovs_momentum=True  momento de Nesterov (convergencia más estable)
  learning_rate='constant' la LR es un hiperparámetro de la rejilla, no un calendario
  batch_size='auto'        min(200, n)
  early_stopping=True      reserva validation_fraction=0.1 del fold y detiene si no mejora
  n_iter_no_change=10, tol=1e-4   criterio de paro (evita sobreajuste y épocas inútiles)
  shuffle=True             baraja cada época
  random_state=67          reproducibilidad

Métricas: f1_macro (principal, clases desbalanceadas), accuracy y balanced_accuracy.

Selección (anti-sobreajuste): de las configuraciones cuyo F1 macro de validación cruzada está a
menos de una desviación estándar de la mejor, se elige la de menor brecha entre el F1 de
entrenamiento y el de validación; a igualdad, la de menos parámetros.

Salidas: reports/tables/03_rejilla_resultados.csv, 03_seleccion.json,
         models/mlp_seleccionado.joblib, models/mlp_mejor_cv.joblib

Uso:  python src/entrenamiento.py [--rejilla completa|reducida] [--n-jobs -1]
"""
from __future__ import annotations

import argparse
import json
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

RAIZ = Path(__file__).resolve().parent.parent
SEMILLA = 67
COLUMNA_CLASE = "clase"
COLUMNAS_AUX = ["clase", "es_nucleo"]
N_FOLDS = 5
SCORING = {"f1_macro": "f1_macro", "accuracy": "accuracy", "balanced_accuracy": "balanced_accuracy"}

REJILLAS = {
    "completa": {
        "mlp__hidden_layer_sizes": [(8,), (16,), (32,), (64,), (16, 8), (32, 16), (64, 32), (32, 16, 8)],
        "mlp__learning_rate_init": [0.001, 0.01, 0.05],
        "mlp__momentum": [0.0, 0.5, 0.9],
        "mlp__max_iter": [50, 300],
        "mlp__alpha": [1e-4, 1e-2],
        "mlp__activation": ["relu", "tanh"],
    },
    "reducida": {
        "mlp__hidden_layer_sizes": [(16,), (32, 16)],
        "mlp__learning_rate_init": [0.01],
        "mlp__momentum": [0.0, 0.9],
        "mlp__max_iter": [100],
        "mlp__alpha": [1e-4],
        "mlp__activation": ["relu"],
    },
}


def cargar_particion(nombre: str, directorio: Path | None = None):
    """Devuelve (X, y) de data/processed/<nombre>.csv sin las columnas auxiliares."""
    d = pd.read_csv((directorio or RAIZ / "data/processed") / f"{nombre}.csv")
    return d.drop(columns=COLUMNAS_AUX), d[COLUMNA_CLASE]


def construir_pipeline(seed: int = SEMILLA) -> Pipeline:
    return Pipeline([
        ("escala", StandardScaler()),
        ("mlp", MLPClassifier(solver="sgd", nesterovs_momentum=True, learning_rate="constant",
                              batch_size="auto", early_stopping=True, validation_fraction=0.1,
                              n_iter_no_change=10, tol=1e-4, shuffle=True, random_state=seed)),
    ])


def n_parametros(capas: tuple, n_entradas: int, n_salidas: int) -> int:
    """Pesos + sesgos de la red."""
    tam = [n_entradas, *capas, n_salidas]
    return int(sum(a * b + b for a, b in zip(tam[:-1], tam[1:])))


def seleccionar(res: pd.DataFrame, n_entradas: int, n_salidas: int) -> tuple[int, int, pd.DataFrame]:
    """Regla de una desviación estándar con desempate por brecha y simplicidad."""
    res = res.copy()
    res["brecha_f1"] = res["train_f1_macro"] - res["cv_f1_macro"]
    res["n_parametros"] = [n_parametros(h, n_entradas, n_salidas) for h in res["hidden_layer_sizes"]]
    mejor = res["cv_f1_macro"].idxmax()
    umbral = res.loc[mejor, "cv_f1_macro"] - res.loc[mejor, "cv_f1_macro_std"]
    cand = res[res["cv_f1_macro"] >= umbral]
    elegido = cand.sort_values(["brecha_f1", "n_parametros", "cv_f1_macro"], ascending=[True, True, False]).index[0]
    return int(mejor), int(elegido), res


def tabla_resultados(gs: GridSearchCV) -> pd.DataFrame:
    r = pd.DataFrame(gs.cv_results_)
    out = pd.DataFrame({k.replace("param_mlp__", ""): r[k] for k in r.columns if k.startswith("param_mlp__")})
    for m in SCORING:
        out[f"cv_{m}"] = r[f"mean_test_{m}"]
        out[f"cv_{m}_std"] = r[f"std_test_{m}"]
        out[f"train_{m}"] = r[f"mean_train_{m}"]
    out["tiempo_ajuste_s"] = r["mean_fit_time"]
    return out


def main(args):
    warnings.filterwarnings("ignore", category=ConvergenceWarning)
    tablas, modelos = RAIZ / "reports/tables", RAIZ / "models"
    tablas.mkdir(parents=True, exist_ok=True); modelos.mkdir(parents=True, exist_ok=True)

    X, y = cargar_particion("train")
    Xv, yv = cargar_particion("validation")
    print(f"Train: {X.shape} | clases: {y.value_counts().sort_index().to_dict()}")

    rejilla = REJILLAS[args.rejilla]
    n_conf = int(np.prod([len(v) for v in rejilla.values()]))
    print(f"Rejilla '{args.rejilla}': {n_conf} configuraciones x {N_FOLDS} folds = {n_conf * N_FOLDS} ajustes")

    cv = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=args.seed)
    gs = GridSearchCV(construir_pipeline(args.seed), rejilla, scoring=SCORING, refit="f1_macro", cv=cv,
                      n_jobs=args.n_jobs, return_train_score=True, verbose=1, error_score="raise")
    t0 = time.time()
    gs.fit(X, y)
    print(f"Búsqueda terminada en {time.time() - t0:.0f} s")

    res = tabla_resultados(gs)
    i_mejor, i_sel, res = seleccionar(res, X.shape[1], y.nunique())
    res.sort_values("cv_f1_macro", ascending=False).to_csv(tablas / "03_rejilla_resultados.csv", index=False)

    # Reajuste sobre todo train de la mejor por CV y de la seleccionada
    mejor_cv = gs.best_estimator_
    params_sel = {f"mlp__{k}": v for k, v in res.loc[i_sel, list(rejilla_keys(rejilla))].to_dict().items()}
    seleccionado = construir_pipeline(args.seed).set_params(**params_sel).fit(X, y)
    joblib.dump(mejor_cv, modelos / "mlp_mejor_cv.joblib")
    joblib.dump(seleccionado, modelos / "mlp_seleccionado.joblib")

    from sklearn.metrics import f1_score
    info = dict(
        semilla=args.seed, rejilla=args.rejilla, configuraciones=n_conf, folds=N_FOLDS,
        mejor_cv=_fila(res.loc[i_mejor]), seleccionado=_fila(res.loc[i_sel]),
        validacion_seleccionado_f1_macro=round(float(f1_score(yv, seleccionado.predict(Xv), average="macro")), 4),
    )
    (tablas / "03_seleccion.json").write_text(json.dumps(info, indent=2, ensure_ascii=False, default=str))
    print(json.dumps(info, indent=2, ensure_ascii=False, default=str))


def rejilla_keys(rejilla):
    return [k.replace("mlp__", "") for k in rejilla]


def _fila(s: pd.Series) -> dict:
    return {k: (list(v) if isinstance(v, tuple) else (v.item() if hasattr(v, "item") else v)) for k, v in s.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rejilla", choices=list(REJILLAS), default="completa")
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--seed", type=int, default=SEMILLA)
    main(ap.parse_args())
