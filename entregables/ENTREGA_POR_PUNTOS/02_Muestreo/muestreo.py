"""Etapa 2: muestreo estratificado.

Recibe la muestra corregida de la etapa 1 (data/processed/dataset_limpio.csv, con la columna
`clase` generada por DBSCAN) y genera tres archivos disjuntos:
    data/processed/train.csv, validation.csv, test.csv

Técnica: muestreo aleatorio estratificado sin reemplazo, con estrato = `clase`. Se hace en dos
cortes consecutivos (primero test, luego validation sobre el resto) para que cada partición
conserve la proporción de clases del conjunto original.

Verificaciones (reports/tables/02_*.csv):
  - tamaños y proporción de cada clase por partición;
  - ausencia de filas compartidas entre particiones (sin fuga);
  - prueba chi-cuadrada de homogeneidad de clases entre particiones;
  - prueba de Kolmogorov-Smirnov por variable (train vs validation, train vs test).

Uso:  python src/muestreo.py [--entrada ...] [--train 0.70 --validation 0.15 --test 0.15]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, ks_2samp
from sklearn.model_selection import train_test_split

RAIZ = Path(__file__).resolve().parent.parent
NEGRO, GRIS_M = "#161616", "#D4D4D4"
SEMILLA = 67
COLUMNA_CLASE = "clase"
COLUMNAS_AUX = ["clase", "es_nucleo"]  # no son predictores


def dividir(df: pd.DataFrame, p_train: float, p_val: float, p_test: float, seed: int):
    """Muestreo estratificado por `clase` en tres particiones disjuntas."""
    if abs(p_train + p_val + p_test - 1) > 1e-9:
        raise ValueError("Las proporciones deben sumar 1.")
    resto, test = train_test_split(df, test_size=p_test, stratify=df[COLUMNA_CLASE], random_state=seed)
    train, val = train_test_split(resto, test_size=p_val / (p_train + p_val),
                                  stratify=resto[COLUMNA_CLASE], random_state=seed)
    return train.sort_index(), val.sort_index(), test.sort_index()


def verificar(df, train, val, test, tablas: Path, figs: Path):
    partes = {"original": df, "train": train, "validation": val, "test": test}

    # Tamaños y proporciones por clase
    cuentas = pd.DataFrame({k: v[COLUMNA_CLASE].value_counts().sort_index() for k, v in partes.items()})
    props = (100 * cuentas / cuentas.sum()).round(2)
    resumen = pd.concat({"n": cuentas, "%": props}, axis=1)
    resumen.loc["total"] = list(cuentas.sum()) + [100.0] * 4
    resumen.to_csv(tablas / "02_distribucion_particiones.csv")

    # Fuga: filas idénticas entre particiones (se comparan solo predictores)
    X = [p.drop(columns=COLUMNAS_AUX).round(9).apply(tuple, axis=1) for p in (train, val, test)]
    fuga = {"train_validation": len(set(X[0]) & set(X[1])), "train_test": len(set(X[0]) & set(X[2])),
            "validation_test": len(set(X[1]) & set(X[2]))}
    indices = [set(p.index) for p in (train, val, test)]
    solapes_idx = {"train_validation": len(indices[0] & indices[1]), "train_test": len(indices[0] & indices[2]),
                   "validation_test": len(indices[1] & indices[2])}

    # Chi-cuadrada de homogeneidad de clases entre particiones
    chi2, p_chi, gl, _ = chi2_contingency(cuentas[["train", "validation", "test"]].values)

    # KS por variable
    pred = [c for c in df.columns if c not in COLUMNAS_AUX]
    filas = []
    for v in pred:
        a = ks_2samp(train[v], val[v]); b = ks_2samp(train[v], test[v])
        filas.append(dict(variable=v, ks_train_val=round(a.statistic, 4), p_train_val=round(a.pvalue, 4),
                          ks_train_test=round(b.statistic, 4), p_train_test=round(b.pvalue, 4)))
    ks = pd.DataFrame(filas)
    ks.to_csv(tablas / "02_pruebas_ks.csv", index=False)

    # Figura de proporciones
    fig, ax = plt.subplots(figsize=(7, 4))
    ancho, x = 0.2, np.arange(len(props))
    tonos = [NEGRO, "#6b6b6b", "#a0a0a0", GRIS_M]
    for i, (k, t) in enumerate(zip(partes, tonos)):
        ax.bar(x + (i - 1.5) * ancho, props[k], ancho, label=k, color=t, edgecolor=NEGRO, linewidth=.4)
    ax.set(xticks=x, xticklabels=[f"Clase {c}" for c in props.index], ylabel="% de la partición",
           title="Proporción de clases por partición")
    ax.grid(axis="y", color=GRIS_M); ax.legend()
    fig.tight_layout(); fig.savefig(figs / "02_proporcion_clases.png", dpi=130); plt.close(fig)

    return dict(
        tamanos={k: len(v) for k, v in partes.items() if k != "original"},
        filas_predictores_compartidas=fuga, indices_compartidos=solapes_idx,
        chi2={"estadistico": round(float(chi2), 4), "gl": int(gl), "p_valor": round(float(p_chi), 4)},
        ks_p_min={"train_val": float(ks.p_train_val.min()), "train_test": float(ks.p_train_test.min())},
        ks_max_estadistico=float(max(ks.ks_train_val.max(), ks.ks_train_test.max())),
    ), resumen, ks


def main(args):
    entrada = Path(args.entrada)
    proc = Path(args.salida)
    tablas, figs = RAIZ / "reports/tables", RAIZ / "reports/figures"
    for p in (proc, tablas, figs):
        p.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(entrada)
    if COLUMNA_CLASE not in df:
        raise ValueError(f"{entrada} no tiene la columna '{COLUMNA_CLASE}'.")
    train, val, test = dividir(df, args.train, args.validation, args.test, args.seed)
    for nombre, parte in (("train", train), ("validation", val), ("test", test)):
        parte.to_csv(proc / f"{nombre}.csv", index=False)

    info, resumen, _ = verificar(df, train, val, test, tablas, figs)
    info.update(semilla=args.seed, proporciones=dict(train=args.train, validation=args.validation, test=args.test),
                entrada=str(entrada))
    (tablas / "02_resumen.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))
    print(resumen.to_string())
    print(json.dumps(info, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", default=str(RAIZ / "data/processed/dataset_limpio.csv"))
    ap.add_argument("--salida", default=str(RAIZ / "data/processed"))
    ap.add_argument("--train", type=float, default=0.70)
    ap.add_argument("--validation", type=float, default=0.15)
    ap.add_argument("--test", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=SEMILLA)
    main(ap.parse_args())
