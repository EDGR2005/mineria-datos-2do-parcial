"""Etapa 1: preprocesamiento con DBSCAN.

Flujo (cada paso queda registrado en reports/tables/01_*.csv y 01_resumen.json):
  1. Carga del CSV crudo y descarte de la columna vacía final.
  2. Eliminación de duplicados exactos.
  2b. Winsorización por IQR (factor 1.5): los valores fuera de [Q1-1.5·IQR, Q3+1.5·IQR] se
     recortan al límite. No se eliminan filas; se acota la influencia de los valores extremos
     sobre la distancia euclídea, que es muy sensible a ellos.
  3. Espacio de trabajo para DBSCAN: Yeo-Johnson (reduce asimetría) + estandarización
     + PCA (elimina la colinealidad medida en el EDA, 95 % de varianza).
  4. Nivel 1, ruido global: rejilla (eps, min_samples). Se conservan las configuraciones
     cuya proporción de ruido cae en un rango pequeño y se elige la de mayor silhouette.
     Los puntos ruido se eliminan.
  5. Nivel 2, grupos: el espacio se reajusta con la muestra ya limpia y se repite la rejilla
     con eps menor. Cada cluster resultante es una clase. Los puntos de baja densidad que
     DBSCAN deja como ruido en este nivel se asignan al cluster de su núcleo más cercano
     (columna `es_nucleo` = 0), para no perder datos válidos.

Las transformaciones solo sirven para calcular el agrupamiento. El CSV de salida conserva
las 16 variables originales y añade `clase`.

Uso:  python src/preprocesamiento.py
"""
from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.neighbors import KNeighborsClassifier, NearestNeighbors
from sklearn.preprocessing import PowerTransformer

warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parent.parent
NEGRO, GRIS_C, GRIS_M = "#161616", "#EEEEEE", "#D4D4D4"
TONOS = ["#161616", "#6b6b6b", "#a0a0a0", "#c8c8c8", "#3d3d3d", "#858585"]

# Criterios de selección (se documentan en el reporte)
NIVEL1_RUIDO = (2.0, 6.0)      # % de ruido global admitido
NIVEL2_MIN_K = 3               # al menos 3 clases
NIVEL2_MIN_FRAC = 0.02         # cada clase >= 2 % de los puntos núcleo
NIVEL2_MAX_RUIDO = 35.0        # % máximo de puntos de baja densidad
SEMILLA = 67
VARIANZA_PCA = 0.95
FACTOR_IQR = 1.5


def cargar(ruta: Path) -> pd.DataFrame:
    df = pd.read_csv(ruta, index_col=False)
    return df.loc[:, ~df.columns.str.startswith("Unnamed")].copy()


def winsorizar(df: pd.DataFrame, factor: float = FACTOR_IQR):
    """Recorta cada variable a [Q1 - factor·IQR, Q3 + factor·IQR]. Devuelve (df, tabla)."""
    q1, q3 = df.quantile(.25), df.quantile(.75)
    iqr = q3 - q1
    inf, sup = q1 - factor * iqr, q3 + factor * iqr
    bajo, alto = (df < inf), (df > sup)
    tabla = pd.DataFrame({"limite_inferior": inf, "limite_superior": sup,
                          "recortados_inf": bajo.sum(), "recortados_sup": alto.sum(),
                          "pct_recortado": (100 * (bajo | alto).mean()).round(2)})
    return df.clip(lower=inf, upper=sup, axis=1), tabla, int((bajo | alto).any(axis=1).sum())


def espacio_dbscan(X: pd.DataFrame):
    """Yeo-Johnson + estandarización + PCA. Devuelve (Z, transformadores)."""
    pt = PowerTransformer(method="yeo-johnson", standardize=True)
    pca = PCA(n_components=VARIANZA_PCA, random_state=SEMILLA)
    Z = pca.fit_transform(pt.fit_transform(X))
    return Z, pt, pca


def evaluar(Z, eps, min_samples, rng, n_muestra=5000):
    """Ajusta DBSCAN y calcula métricas de calidad sobre los puntos no ruido."""
    etiquetas = DBSCAN(eps=eps, min_samples=min_samples, n_jobs=-1).fit_predict(Z)
    nucleo = etiquetas != -1
    tam = np.bincount(etiquetas[nucleo]) if nucleo.any() else np.array([])
    fila = dict(eps=round(float(eps), 3), min_samples=min_samples, n_clusters=len(tam),
                ruido_pct=round(100 * (~nucleo).mean(), 2),
                frac_max=round(float(tam.max() / nucleo.sum()), 3) if len(tam) else np.nan,
                frac_min=round(float(tam.min() / nucleo.sum()), 4) if len(tam) else np.nan,
                silhouette=np.nan, davies_bouldin=np.nan, calinski_harabasz=np.nan)
    if len(tam) >= 2:
        idx = rng.choice(np.where(nucleo)[0], min(n_muestra, nucleo.sum()), replace=False)
        fila["silhouette"] = round(float(silhouette_score(Z[idx], etiquetas[idx])), 4)
        fila["davies_bouldin"] = round(float(davies_bouldin_score(Z[nucleo], etiquetas[nucleo])), 4)
        fila["calinski_harabasz"] = round(float(calinski_harabasz_score(Z[nucleo], etiquetas[nucleo])), 1)
    return fila, etiquetas


def rejilla(Z, epsilons, minpts, rng):
    filas = []
    for ms in minpts:
        for eps in epsilons:
            fila, _ = evaluar(Z, eps, ms, rng)
            filas.append(fila)
    return pd.DataFrame(filas)


def elegir_nivel1(tabla: pd.DataFrame) -> pd.Series:
    """Ruido global. Con un solo cluster el silhouette no existe, así que el criterio es:
    ruido en el rango admitido, un cluster dominante (>= 90 % de los puntos núcleo), el MinPts
    más alto (estimación de densidad más estable) y, a igualdad, el ruido más cercano al centro
    del rango."""
    lo, hi = NIVEL1_RUIDO
    cand = tabla[tabla.ruido_pct.between(lo, hi) & (tabla.n_clusters >= 1) & (tabla.frac_max >= 0.90)].copy()
    if cand.empty:
        raise RuntimeError("Ninguna configuración del nivel 1 cumple el rango de ruido; ampliar la rejilla.")
    cand["dist_centro"] = (cand.ruido_pct - (lo + hi) / 2).abs()
    return cand.sort_values(["min_samples", "dist_centro"], ascending=[False, True]).iloc[0].drop("dist_centro")


def elegir_nivel2(tabla: pd.DataFrame) -> pd.Series:
    cand = tabla[(tabla.n_clusters >= NIVEL2_MIN_K) & (tabla.frac_min >= NIVEL2_MIN_FRAC)
                 & (tabla.ruido_pct <= NIVEL2_MAX_RUIDO) & tabla.silhouette.notna()]
    if cand.empty:
        raise RuntimeError("Ninguna configuración del nivel 2 cumple los criterios; ampliar la rejilla.")
    return cand.sort_values(["silhouette", "davies_bouldin"], ascending=[False, True]).iloc[0]


def grafica_kdistancia(Z, min_samples, eps_elegido, ruta):
    d = np.sort(NearestNeighbors(n_neighbors=min_samples).fit(Z).kneighbors(Z)[0][:, -1])[::-1]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(d, color=NEGRO)
    ax.axhline(eps_elegido, ls="--", color="#6b6b6b", label=f"eps elegido = {eps_elegido:.2f}")
    ax.set(xlabel="Puntos ordenados", ylabel=f"Distancia al vecino {min_samples}",
           title="Gráfica k-distancia (nivel 1)")
    ax.grid(color=GRIS_M); ax.legend()
    fig.tight_layout(); fig.savefig(ruta, dpi=130); plt.close(fig)


def grafica_ruido(Z, ruido, ruta):
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(Z[~ruido, 0], Z[~ruido, 1], s=3, color=TONOS[2], alpha=.5, label=f"Conservados ({(~ruido).sum()})")
    ax.scatter(Z[ruido, 0], Z[ruido, 1], s=10, color=NEGRO, marker="x", label=f"Ruido global ({ruido.sum()})")
    ax.set(xlabel="PC1", ylabel="PC2", title="Ruido global detectado por DBSCAN")
    ax.grid(color=GRIS_M); ax.legend(markerscale=2)
    fig.tight_layout(); fig.savefig(ruta, dpi=130); plt.close(fig)


def grafica_clases(Z, clase, nucleo, ruta):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharex=True, sharey=True)
    marcas = ["o", "s", "^", "D", "v", "P"]
    tonos = ["#161616", "#7a7a7a", "#b5b5b5"] + TONOS[3:]
    for ax, titulo, filtro in ((axes[0], "Puntos núcleo (densidad suficiente)", nucleo),
                               (axes[1], "Todos los puntos (núcleo + asignados por cercanía)",
                                np.ones_like(nucleo))):
        for c in np.unique(clase):
            m = (clase == c) & filtro
            ax.scatter(Z[m, 0], Z[m, 1], s=5, alpha=.65, color=tonos[c % len(tonos)],
                       marker=marcas[c % 6], label=f"Clase {c} (n={m.sum()})")
        ax.set(xlabel="PC1", title=titulo); ax.grid(color=GRIS_M); ax.legend(markerscale=2, fontsize=8)
    axes[0].set_ylabel("PC2")
    fig.suptitle("Clases obtenidas con DBSCAN (nivel 2)")
    fig.tight_layout(); fig.savefig(ruta, dpi=130); plt.close(fig)


def main(args):
    raw = Path(args.entrada)
    proc, tablas, figs, modelos = (RAIZ / p for p in
                                   ("data/processed", "reports/tables", "reports/figures", "models"))
    for p in (proc, tablas, figs, modelos):
        p.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    resumen: dict = {"semilla": args.seed}

    # 1-2. Carga y duplicados
    df = cargar(raw)
    resumen["filas_originales"] = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    resumen["duplicados_eliminados"] = resumen["filas_originales"] - len(df)
    resumen["filas_sin_duplicados"] = len(df)
    print(f"Filas originales: {resumen['filas_originales']} | duplicados eliminados: "
          f"{resumen['duplicados_eliminados']}")

    # 2b. Winsorización IQR
    df, tabla_w, filas_afectadas = winsorizar(df)
    tabla_w.round(4).to_csv(tablas / "01_winsorizacion_iqr.csv")
    resumen["winsorizacion"] = {"factor_iqr": FACTOR_IQR, "filas_con_algun_recorte": filas_afectadas,
                                "pct_filas": round(100 * filas_afectadas / len(df), 2)}
    print(f"Winsorización IQR {FACTOR_IQR}: {filas_afectadas} filas con algún valor recortado")

    # 3-4. Nivel 1: ruido global
    Z1, pt1, pca1 = espacio_dbscan(df)
    resumen["nivel1_componentes_pca"] = int(pca1.n_components_)
    t1 = rejilla(Z1, np.round(np.arange(0.5, 1.61, 0.1), 2), [10, 15, 30, 60], rng)
    t1.to_csv(tablas / "01_rejilla_nivel1_ruido.csv", index=False)
    mejor1 = elegir_nivel1(t1)
    _, lab1 = evaluar(Z1, mejor1.eps, int(mejor1.min_samples), rng)
    ruido = lab1 == -1
    resumen["nivel1"] = {k: (v.item() if hasattr(v, "item") else v) for k, v in mejor1.to_dict().items()}
    resumen["ruido_global_eliminado"] = int(ruido.sum())
    print(f"Nivel 1: eps={mejor1.eps}, min_samples={int(mejor1.min_samples)}, "
          f"ruido={ruido.sum()} ({mejor1.ruido_pct}%)")
    grafica_kdistancia(Z1, int(mejor1.min_samples), mejor1.eps, figs / "01_kdistancia_nivel1.png")
    grafica_ruido(Z1, ruido, figs / "01_ruido_global.png")

    limpio = df.loc[~ruido].reset_index(drop=True)

    # 5. Nivel 2: grupos sobre la muestra limpia
    Z2, pt2, pca2 = espacio_dbscan(limpio)
    resumen["nivel2_componentes_pca"] = int(pca2.n_components_)
    t2 = rejilla(Z2, np.round(np.arange(0.20, 0.81, 0.05), 2), [15, 30, 60, 100], rng)
    t2.to_csv(tablas / "01_rejilla_nivel2_grupos.csv", index=False)
    mejor2 = elegir_nivel2(t2)
    _, lab2 = evaluar(Z2, mejor2.eps, int(mejor2.min_samples), rng)
    resumen["nivel2"] = {k: (v.item() if hasattr(v, "item") else v) for k, v in mejor2.to_dict().items()}
    nucleo = lab2 != -1
    print(f"Nivel 2: eps={mejor2.eps}, min_samples={int(mejor2.min_samples)}, "
          f"clusters={int(mejor2.n_clusters)}, baja densidad={(~nucleo).sum()}")

    # Puntos de baja densidad -> cluster del núcleo más cercano
    clase = lab2.copy()
    knn = KNeighborsClassifier(n_neighbors=1).fit(Z2[nucleo], lab2[nucleo])
    clase[~nucleo] = knn.predict(Z2[~nucleo])
    grafica_clases(Z2, clase, nucleo, figs / "01_clases_dbscan.png")

    salida = limpio.copy()
    salida["clase"] = clase
    salida["es_nucleo"] = nucleo.astype(int)
    salida.to_csv(proc / "dataset_limpio.csv", index=False)

    dist = salida.groupby("clase").agg(n=("clase", "size"), nucleo=("es_nucleo", "sum"))
    dist["porcentaje"] = (100 * dist.n / len(salida)).round(2)
    dist.to_csv(tablas / "01_distribucion_clases.csv")
    perfil = salida.drop(columns="es_nucleo").groupby("clase").mean().round(4)
    perfil.to_csv(tablas / "01_perfil_clases.csv")
    resumen["filas_finales"] = len(salida)
    resumen["distribucion_clases"] = dist.to_dict(orient="index")
    print("\nDistribución de clases:\n", dist)

    joblib.dump({"nivel1": (pt1, pca1), "nivel2": (pt2, pca2)}, modelos / "preprocesamiento_espacios.joblib")
    (tablas / "01_resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False, default=str))
    print(f"\nGuardado: {proc / 'dataset_limpio.csv'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", default=str(RAIZ / "data/raw/Dataset.csv"))
    ap.add_argument("--seed", type=int, default=SEMILLA)
    main(ap.parse_args())
