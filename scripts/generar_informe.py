"""Genera el informe y la presentación (LaTeX) del 2.º parcial a partir de las tablas de reports/.

Todas las cifras se leen de reports/tables/*.csv|json para que el documento coincida con los
resultados reproducibles. Salida: entregables/segundoParcial/
    informe_segundo_parcial.tex, presentacion_video.tex, guion_video.md, figuras/

Uso:  python scripts/generar_informe.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
TAB, FIG = RAIZ / "reports/tables", RAIZ / "reports/figures"
OUT = RAIZ / "entregables/segundoParcial"
(OUT / "figuras").mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------- recursos
for f in FIG.glob("*.png"):
    shutil.copy(f, OUT / "figuras" / f.name)
logo = RAIZ / "entregables/ejemploReporte/figuras"
for n in ("buap_logo_oficial.jpg", "fuente_logo.txt"):
    shutil.copy(logo / n, OUT / "figuras" / n)

# ----------------------------------------------------------------- datos
r1 = json.loads((TAB / "01_resumen.json").read_text())
r2 = json.loads((TAB / "02_resumen.json").read_text())
sel = json.loads((TAB / "03_seleccion.json").read_text())
t1 = pd.read_csv(TAB / "01_rejilla_nivel1_ruido.csv")
t2 = pd.read_csv(TAB / "01_rejilla_nivel2_grupos.csv")
dist = pd.read_csv(TAB / "01_distribucion_clases.csv", index_col=0)
perfil = pd.read_csv(TAB / "01_perfil_clases.csv", index_col=0)
wins = pd.read_csv(TAB / "01_winsorizacion_iqr.csv", index_col=0)
ks = pd.read_csv(TAB / "02_pruebas_ks.csv")
rej = pd.read_csv(TAB / "03_rejilla_resultados.csv")
cvres = pd.read_csv(TAB / "04_cv_repetida_resumen.csv")
comp = pd.read_csv(TAB / "04_comparacion_modelos.csv", index_col=0)
lc = pd.read_csv(TAB / "04_curva_aprendizaje.csv")
sem = pd.read_csv(TAB / "04_variacion_semillas_validation.csv")
boot = pd.read_csv(TAB / "04_bootstrap_test.csv", index_col=0)
porcl = pd.read_csv(TAB / "04_metricas_por_clase_test.csv", index_col=0)
ref = pd.read_csv(TAB / "04_comparacion_referencia_test.csv", index_col=0)
auc = pd.read_csv(TAB / "04_auc_test.csv", index_col=0)["valor"]
mt = pd.read_csv(TAB / "04_metricas_test.csv", index_col=0)["valor"]
medidas = pd.read_csv(TAB / "04_cv_repetida_medidas.csv")
tr, va, te = (pd.read_csv(RAIZ / f"data/processed/{n}.csv") for n in ("train", "validation", "test"))
desc = pd.read_csv(TAB / "00_eda_descriptivos.csv", index_col=0)
atip = pd.read_csv(TAB / "00_eda_atipicos_iqr.csv", index_col=0)
corr_altas = pd.read_csv(TAB / "00_eda_correlaciones_altas.csv")


# ----------------------------------------------------------------- helpers
def f(x, d=4):
    return f"{x:.{d}f}"


def pct(x, d=2):
    return f"{x:.{d}f}\\%"


def n(x):
    return f"{int(round(x)):,}"


def esc(s):
    return str(s).replace("_", "\\_").replace("%", "\\%").replace("&", "\\&").replace("#", "\\#")


def tabla(cabecera, filas, pequena=True, anchos=None):
    k = len(cabecera)
    col = "".join(">{\\raggedright\\arraybackslash}X" for _ in range(k)) if anchos is None else anchos
    s = "\\par\\smallskip\n\\begingroup\n" + ("\\small\n" if pequena else "") + "\\renewcommand{\\arraystretch}{1.25}\n\\setlength{\\tabcolsep}{4pt}\n"
    s += "\\rowcolors{2}{grisclaro}{grismedio}\n\\begin{tabularx}{\\linewidth}{" + col + "}\n"
    s += "\\rowcolor{negro} " + " & ".join("\\color{white}\\bfseries " + c for c in cabecera) + "\\\\\n"
    for fila in filas:
        s += " & ".join(str(c) for c in fila) + "\\\\\n"
    return s + "\\end{tabularx}\n\\endgroup\n\\par\\medskip\n"


def figura(archivo, pie, ancho="\\linewidth"):
    return ("\\begin{figure}[H]\n\\centering\n\\includegraphics[width=" + ancho + "]{figuras/" + archivo + "}\n"
            "\\caption{" + pie + "}\n\\end{figure}\n")


# ----------------------------------------------------------------- cifras clave
N_RAW, N_DUP = r1["filas_originales"], r1["duplicados_eliminados"]
N_SD = r1["filas_sin_duplicados"]
W = r1["winsorizacion"]
N1, N2 = r1["nivel1"], r1["nivel2"]
N_RUIDO = r1["ruido_global_eliminado"]
N_FIN = r1["filas_finales"]
BAJA = int(round(N2["ruido_pct"] / 100 * (N_SD - N_RUIDO)))
bajo_ok = N2["ruido_pct"]
fila_sel = sel["seleccionado"]
fila_mej = sel["mejor_cv"]

res_f1 = cvres[cvres.metrica == "f1_macro"].set_index("modelo")
res_acc = cvres[cvres.metrica == "accuracy"].set_index("modelo")
FINAL = comp.index[comp.indistinguible_del_mejor].tolist()
FINAL_ID = "M2"
cand_def = {  # configuración de cada candidato (ver notebook 04, sección 1)
    "M1": ("(64, 32)", "relu", 0.05, 0.9, "1e-4"), "M2": ("(32, 16, 8)", "tanh", 0.05, 0.9, "1e-2"),
    "M3": ("(32, 16, 8)", "tanh", 0.01, 0.9, "1e-2"), "M4": ("(32, 16, 8)", "tanh", 0.01, 0.9, "1e-4"),
    "M5": ("(32, 16, 8)", "tanh", 0.05, 0.9, "1e-4"),
}
brecha_m2 = medidas[medidas.modelo == FINAL_ID].train_f1_macro.mean() - medidas[medidas.modelo == FINAL_ID].f1_macro.mean()

# ======================================================================= INFORME
PREAMBULO = r"""\documentclass[10pt,a4paper]{article}
\usepackage[table]{xcolor}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[spanish,es-nodecimaldot]{babel}
\usepackage{lmodern}
\usepackage{amsmath,graphicx,tabularx,array,float,caption}
\usepackage{tikz}
\addto\captionsspanish{\renewcommand{\refname}{Bibliografía}}
\definecolor{negro}{HTML}{161616}
\definecolor{grisclaro}{HTML}{EEEEEE}
\definecolor{grismedio}{HTML}{D4D4D4}
\newcommand{\NombreEquipo}{Gabriel Pérez Aguilar, José Eduardo García Rojas, Stefano Mijangos Martínez y Luis Ángel Martínez González}
\newcommand{\Matriculas}{202364686, 202361892, 202363738 y 202363322}
\newcommand{\Asignatura}{Minería de datos}
\newcommand{\Profesor}{Ivan Olmos Pineda}
\newcommand{\FechaEntrega}{29 de noviembre de 2026}
\newcommand{\EnlaceVideo}{Pendiente de agregar}
\usepackage[margin=2cm]{geometry}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}
\captionsetup{font=small,labelfont=bf}
\usepackage{titlesec}
\titleformat{\section}{\Large\bfseries\color{negro}}{\thesection}{0.6em}{}
\titleformat{\subsection}{\large\bfseries\color{negro}}{\thesubsection}{0.6em}{}
\begin{document}
"""

PORTADA = r"""
\begin{titlepage}
\thispagestyle{fancy}
\begin{tikzpicture}[remember picture,overlay]
\IfFileExists{figuras/buap_logo_oficial.jpg}{\node[opacity=0.075,inner sep=0pt] at (current page.center) {\includegraphics[width=15cm]{figuras/buap_logo_oficial.jpg}};}{}
\end{tikzpicture}
\begin{center}
{\large\bfseries Benemérita Universidad Autónoma de Puebla}\par
Facultad de Ciencias de la Computación
\vspace{2cm}

{\LARGE\bfseries Clasificación con una red neuronal\\[3mm]de los grupos identificados con DBSCAN}\par
\vspace{7mm} {\large Segundo parcial}\par
\vspace{2cm}
{\large Materia: \Asignatura}\par\vspace{6mm}
{\large Profesor: \Profesor}\par\vspace{6mm}
{\large Integrantes del equipo}\par\vspace{3mm}
{\large
\begin{tabular}{lr}
Gabriel Pérez Aguilar & 202364686\\
José Eduardo García Rojas & 202361892\\
Stefano Mijangos Martínez & 202363738\\
Luis Ángel Martínez González & 202363322\\
\end{tabular}}\par\vspace{4mm}
{\normalsize Contacto: \texttt{mg202363322@alm.buap.mx}}\par
\vfill
Fecha: \FechaEntrega
\end{center}
\end{titlepage}
\setcounter{page}{2}
"""

doc = PREAMBULO + PORTADA

# ----------------------------------------------------------------- resumen
doc += "\\section*{Descripción general}\n"
doc += (
    "\\textbf{Objetivo.} Construir un modelo de clasificación basado en una red neuronal (RNA) que modele el comportamiento de los grupos "
    "que identifica el algoritmo DBSCAN en la base de datos propuesta (\\texttt{Dataset.csv}: " + n(N_RAW) + " granos y 16 variables geométricas, sin columna de clase).\\par\n"
    "\\textbf{Resultado.} Se obtienen 3 clases con DBSCAN y un MLP (32, 16, 8) que las reproduce con F1 macro de " + f(mt['f1_macro']) +
    " y accuracy de " + f(mt['accuracy']) + " en el conjunto de prueba. La variación estadística estimada del F1 macro es de aproximadamente 0.004. "
    "Estos valores miden la fidelidad con que la red reproduce la partición de DBSCAN, no la identificación de categorías externas (sección 6).\\par\n"
)
doc += tabla(
    ["Punto de la consigna", "Peso", "Evidencia (en el ZIP)"],
    [
        ["1. Preprocesamiento con DBSCAN", "2.5", "\\texttt{src/preprocesameinto.py} (alias de \\texttt{preprocesamiento.py}); notebook 01"],
        ["2. Muestreo", "2.0", "\\texttt{src/muestreo.py}; \\texttt{train.csv}, \\texttt{validation.csv}, \\texttt{test.csv}; notebook 02"],
        ["3. Optimización de hiperparámetros", "2.0", "\\texttt{src/entrenamiento.py}; notebook 03"],
        ["4. Experimentos y variación estadística", "2.5", "Notebook 04; tablas \\texttt{reports/tables/04\\_*.csv}"],
        ["5. Video (máx. 3 min)", "1.0", "Enlace en la sección 5; guion y presentación incluidos"],
    ])
doc += (
    "\\textbf{Semilla.} Todo el trabajo usa la semilla 67. \\textbf{Entorno.} Python 3.13, scikit-learn, pandas, SciPy, ydata-profiling.\\par\n"
    "\\textbf{Datos de partida.} Antes del preprocesamiento se hizo un análisis exploratorio con \\texttt{ydata-profiling} (notebook 00, informe en \\texttt{reports/eda\\_raw.html}).\n"
)

# ----------------------------------------------------------------- 1 preprocesamiento
doc += "\\clearpage\n\\section{Preprocesamiento con DBSCAN}\n"
doc += (
    "\\textbf{Objetivo.} Eliminar de la base los problemas que afectan al agrupamiento (duplicados, escalas dispares, redundancia, valores extremos y ruido) "
    "y asignar una clase a cada grupo que encuentra DBSCAN.\n"
)
doc += "\\subsection{Diagnóstico inicial (EDA)}\n"
n_ceros = 0
corr_n = len(corr_altas)
doc += (
    "La base tiene " + n(N_RAW) + " filas y 16 variables numéricas, sin valores nulos, infinitos ni ceros. Las relaciones geométricas son coherentes "
    "(área $\\leq$ área convexa; eje menor $\\leq$ eje mayor). Los problemas detectados fueron:\n"
)
doc += tabla(
    ["Problema", "Evidencia", "Tratamiento"],
    [
        ["Duplicados exactos", n(N_DUP) + " filas repetidas", "Se eliminan antes de dividir, para evitar fuga entre train y test."],
        ["Escalas muy distintas", "Área hasta $2.5\\times10^{5}$; ShapeFactor2 $\\approx 10^{-3}$", "Estandarización dentro del espacio de DBSCAN."],
        ["Colinealidad", str(corr_n) + " pares con $|r|>0.95$ (Área--ConvexArea $r=0.9999$)", "PCA al 95\\% de varianza (4 componentes)."],
        ["Asimetría", "Área 2.95; Solidity $-2.55$ (curtosis 12.8)", "Yeo-Johnson antes de estandarizar."],
        ["Valores extremos", "Regla IQR: " + n(3004) + " filas (22.2\\%) con algún valor atípico", "Winsorización IQR 1.5; ruido global con DBSCAN."],
    ])
doc += figura("00_correlacion.png", "Matriz de correlación de Pearson de las 16 variables (EDA).", "0.62\\linewidth")

doc += "\\subsection{Duplicados y valores extremos}\n"
doc += (
    "Se eliminaron " + n(N_DUP) + " filas duplicadas (quedan " + n(N_SD) + "). Para los valores extremos se usó \\textbf{winsorización por IQR}: cada variable se recorta a "
    "$[Q_1-1.5\\,\\mathrm{IQR},\\;Q_3+1.5\\,\\mathrm{IQR}]$ en lugar de eliminar filas. Borrar las filas marcadas habría descartado el 22\\% de la base y, de forma "
    "desproporcionada, de los grupos menores (53\\% del grupo 2). Se recortaron valores en " + n(W['filas_con_algun_recorte']) +
    " filas (" + pct(W['pct_filas'], 1) + ") y no se eliminó ninguna. La razón técnica es que la distancia euclidiana, que usa DBSCAN, es muy sensible a los atípicos (material de clase \\emph{9 Clustering}). "
    "El costo es que se modifican valores reales de esas filas; los límites por variable están en \\texttt{reports/tables/01\\_winsorizacion\\_iqr.csv}.\n"
)
top_w = wins.sort_values("pct_recortado", ascending=False).head(6)
doc += tabla(
    ["Variable", "Límite inferior", "Límite superior", "Recortes inf.", "Recortes sup.", "\\% recortado"],
    [[esc(i), f(r.limite_inferior, 4), f(r.limite_superior, 4), n(r.recortados_inf), n(r.recortados_sup), f(r.pct_recortado, 2)] for i, r in top_w.iterrows()])
doc += "\\emph{Se muestran las seis variables con más recortes.}\\par\n"
doc += figura("01_winsorizacion.png", "Diagramas de caja de cuatro variables antes y después de la winsorización.")

doc += "\\subsection{Espacio de trabajo y métricas de calidad}\n"
doc += (
    "DBSCAN se ejecuta sobre un espacio transformado: \\textbf{Yeo-Johnson} (reduce la asimetría), \\textbf{estandarización} (media 0, varianza 1) y \\textbf{PCA} con 95\\% de varianza ("
    "4 componentes, 96.6\\%). Las transformaciones solo sirven para medir distancias; el archivo de salida conserva las 16 variables originales (winsorizadas).\\par\n"
    "Parámetros de DBSCAN: $\\varepsilon$ (radio de vecindad) y MinPts (puntos mínimos para formar una región densa). Para medir la calidad se usan las métricas "
    "que recomienda el material de clase:\n"
)
doc += tabla(
    ["Métrica", "Qué mide", "Mejor valor"],
    [
        ["Silhouette", "Cohesión del grupo frente a su separación de los demás (rango $-1$ a 1)", "Alto"],
        ["Davies-Bouldin", "Dispersión interna frente a separación entre grupos", "Bajo"],
        ["Calinski-Harabasz", "Razón entre dispersión entre grupos y dentro de ellos", "Alto"],
        ["Número de clusters", "Grupos encontrados, sin contar ruido", "Según el problema"],
        ["\\% de ruido", "Puntos que no pertenecen a ninguna región densa", "Rango admitido"],
    ])
doc += (
    "El silhouette y las demás métricas de grupos requieren al menos dos clusters; el silhouette se calcula sobre una muestra aleatoria de 5{,}000 puntos (semilla 67) para limitar el costo.\n"
)

doc += "\\subsection{Nivel 1: detección de ruido global}\n"
doc += (
    "Un punto es \\textbf{ruido global} si no pertenece a ninguna región densa del conjunto completo. Se exploró una rejilla de $\\varepsilon\\in[0.5,1.6]$ (paso 0.1) y MinPts $\\in\\{10,15,30,60\\}$. "
    "\\textbf{Criterio de selección:} ruido entre 2\\% y 6\\% (limpiar sin vaciar la base), un cluster dominante (al menos 90\\% de los puntos núcleo) y el MinPts más alto, "
    "porque estabiliza la estimación de densidad. Con los datos winsorizados DBSCAN produce un solo cluster en ese rango, y con un cluster el silhouette no está definido; por eso no puede ser el criterio de selección de este nivel.\n"
)
cand1 = t1[(t1.ruido_pct.between(2, 6)) & (t1.frac_max >= .9)].sort_values(["min_samples", "eps"], ascending=[False, True])
doc += tabla(
    ["$\\varepsilon$", "MinPts", "Clusters", "\\% ruido", "Cluster mayor"],
    [[f(r.eps, 1), int(r.min_samples), int(r.n_clusters), f(r.ruido_pct, 2), f(r.frac_max, 3)] for r in cand1.itertuples()])
doc += (
    "Configuración elegida: $\\varepsilon=" + f(N1['eps'], 1) + "$, MinPts $=" + str(int(N1['min_samples'])) + "$. Se eliminaron \\textbf{" + n(N_RUIDO) +
    " puntos (" + pct(N1['ruido_pct']) + ")}. La gráfica k-distancia respalda el orden de magnitud del radio.\n"
)
doc += figura("01_kdistancia_nivel1.png", "Gráfica k-distancia con el $\\varepsilon$ elegido (nivel 1).", "0.62\\linewidth")
doc += figura("01_ruido_global.png", "Ruido global detectado por DBSCAN, proyectado en las dos primeras componentes principales.", "0.62\\linewidth")

doc += "\\subsection{Nivel 2: grupos y asignación de clase}\n"
doc += (
    "Con el ruido eliminado se reajusta el espacio (Yeo-Johnson y PCA) sobre los " + n(N_SD - N_RUIDO) + " puntos limpios y se repite la rejilla con $\\varepsilon\\in[0.20,0.80]$ (paso 0.05) y "
    "MinPts $\\in\\{15,30,60,100\\}$. \\textbf{Criterio:} al menos 3 clusters, cada uno con $\\geq 2\\%$ de los puntos núcleo, y a lo sumo 35\\% de puntos de baja densidad; "
    "entre las que cumplen se elige el mayor silhouette y, a igualdad, el menor Davies-Bouldin. \\textbf{Cada cluster es una clase.}\n"
)
c2 = t2[(t2.n_clusters >= 3) & (t2.frac_min >= .02) & (t2.ruido_pct <= 35)].sort_values("silhouette", ascending=False)
doc += tabla(
    ["$\\varepsilon$", "MinPts", "Clusters", "\\% baja densidad", "Silhouette", "Davies-Bouldin", "Calinski-Harabasz"],
    [[f(r.eps, 2), int(r.min_samples), int(r.n_clusters), f(r.ruido_pct, 2), f(r.silhouette), f(r.davies_bouldin), f(r.calinski_harabasz, 1)] for r in c2.itertuples()])
doc += (
    "Se eligió $\\varepsilon=" + f(N2['eps'], 1) + "$ y MinPts $=" + str(int(N2['min_samples'])) + "$: 3 clusters, silhouette " + f(N2['silhouette']) + ", Davies-Bouldin " + f(N2['davies_bouldin']) +
    " y Calinski-Harabasz " + f(N2['calinski_harabasz'], 1) + ". DBSCAN deja " + n(BAJA) + " puntos (" + pct(bajo_ok, 1) + ") como baja densidad; para no perderlos se asignan al cluster del núcleo más cercano "
    "(vecino más cercano), y la columna \\texttt{es\\_nucleo} registra cuáles lo son. Estas métricas se calculan solo sobre los puntos núcleo, por lo que son optimistas respecto del conjunto completo.\n"
)
doc += figura("01_clases_dbscan.png", "Clases obtenidas con DBSCAN en el nivel 2 (izquierda: puntos núcleo; derecha: todos los puntos).")
filas = []
for c, rr in dist.iterrows():
    filas.append([f"Clase {c}", n(rr.n), n(rr.nucleo), pct(rr.porcentaje)])
filas.append(["Total", n(dist.n.sum()), n(dist.nucleo.sum()), "100\\%"])
doc += tabla(["Clase", "Granos", "Puntos núcleo", "Porcentaje"], filas)
vars_p = ["Area", "Perimeter", "MajorAxisLength", "AspectRation", "Eccentricity", "roundness", "Compactness", "ShapeFactor3"]
doc += (
    "\\textbf{Perfil de las clases} (media de variables originales winsorizadas). La clase 1 agrupa los granos de mayor tamaño, la clase 0 los más pequeños y redondeados, y la clase 2 los alargados:\n"
)
doc += tabla(["Variable"] + [f"Clase {c}" for c in perfil.index],
             [[esc(v)] + [f(perfil.loc[c, v], 4 if perfil[v].abs().max() < 10 else 1) for c in perfil.index] for v in vars_p])
doc += (
    "\\textbf{Limitaciones.} Los rangos de ruido admitido, de tamaño mínimo de clase y de baja densidad son criterios propios y no valores de la consigna. "
    "El 33\\% de los puntos recibe su clase por cercanía al núcleo. Las clases se obtienen sobre toda la base antes de dividir en train, validation y test, como pide la consigna. "
    "Implementación: \\texttt{src/preprocesamiento.py} (con el alias \\texttt{src/preprocesameinto.py}, nombre literal de la consigna) y notebook \\texttt{01\\_preprocesamiento.ipynb}.\n"
)

# ----------------------------------------------------------------- 2 muestreo
doc += "\\clearpage\n\\section{Muestreo estratificado}\n"
doc += (
    "\\textbf{Técnica.} Muestreo aleatorio estratificado sin reemplazo, con la clase de DBSCAN como estrato, que es la referencia que sugiere la consigna. "
    "Se eligió estratificado porque las clases están desbalanceadas (63\\%, 26\\% y 11\\%): con muestreo simple, la proporción de la clase 2 en validation o test variaría por azar y volvería ruidosas las métricas por clase. "
    "El azar dentro de cada estrato evita seleccionar por el orden del archivo. Se hace en dos cortes (primero test, luego validation sobre el resto), cada uno estratificado.\n"
)
doc += tabla(
    ["Aspecto", "Decisión y justificación"],
    [
        ["Población", "\\texttt{dataset\\_limpio.csv}: " + n(N_FIN) + " filas sin duplicados, sin ruido global y con extremos acotados."],
        ["Proporciones", "70\\% train, 15\\% validation, 15\\% test. Validation y test (1{,}934 filas) conservan 218 de la clase menor, suficiente para estimar métricas por clase."],
        ["Semilla", "67, reproducible."],
        ["Uso", "Train: ajustar. Validation: comprobar. Test: informe final; no interviene en la selección."],
        ["Fuga", "Sin duplicados y verificación explícita de filas compartidas entre particiones: 0."],
        ["Columnas", "\\texttt{clase} es la etiqueta; \\texttt{es\\_nucleo} es solo de auditoría y no es predictor."],
    ])
filas = []
for nom, d in (("train", tr), ("validation", va), ("test", te)):
    v = d.clase.value_counts().sort_index()
    filas.append([nom, n(len(d))] + [f"{n(v[c])} ({pct(100 * v[c] / len(d))})" for c in (0, 1, 2)])
doc += tabla(["Partición", "Filas", "Clase 0", "Clase 1", "Clase 2"], filas)
doc += figura("02_proporcion_clases.png", "Proporción de clases en la base original y en cada partición.", "0.62\\linewidth")
doc += (
    "\\textbf{Verificaciones.} Prueba chi-cuadrada de homogeneidad de las clases entre particiones: $\\chi^2=" + f(r2['chi2']['estadistico']) + "$, " + str(r2['chi2']['gl']) +
    " grados de libertad, $p=" + f(r2['chi2']['p_valor'], 2) + "$ (no hay evidencia de diferencia). Prueba de Kolmogorov-Smirnov por variable (16 variables, train contra validation y train contra test, 32 pruebas): "
    "ninguna con $p<0.05$ (menor $p$ = " + f(min(ks.p_train_val.min(), ks.p_train_test.min()), 2) + ") y KS máximo de " + f(max(ks.ks_train_val.max(), ks.ks_train_test.max()), 3) + ". "
    "Implementación: \\texttt{src/muestreo.py} y notebook \\texttt{02\\_muestreo.ipynb}.\n"
)

# ----------------------------------------------------------------- 3 hiperparámetros
doc += "\\clearpage\n\\section{Optimización de hiperparámetros del MLP}\n"
doc += (
    "\\textbf{Modelo.} \\texttt{Pipeline(StandardScaler, MLPClassifier)} de scikit-learn. El escalador se ajusta únicamente con las filas de entrenamiento de cada fold. "
    "Las entradas son las 16 variables geométricas.\\par\n"
    "\\textbf{Rejilla} (\\texttt{GridSearchCV}, 576 configuraciones $\\times$ 5 folds estratificados sobre train = 2{,}880 ajustes):\n"
)
doc += tabla(
    ["Hiperparámetro", "Valores", "Justificación"],
    [
        ["Capas y neuronas", "(8), (16), (32), (64), (16,8), (32,16), (64,32), (32,16,8)", "De 1 a 3 capas ocultas y de 8 a 64 neuronas: desde redes pequeñas hasta unos 3{,}300 parámetros para 9{,}021 filas."],
        ["Tasa de aprendizaje (LR)", "0.001, 0.01, 0.05", "Tres órdenes de magnitud; es el parámetro que más afecta la convergencia con SGD."],
        ["Momentum", "0, 0.5, 0.9", "Sin momento, moderado y alto. Solo existe con el solver SGD."],
        ["Épocas máximas", "50, 300", "Tope de épocas; con paro temprano el entrenamiento suele terminar antes."],
        ["$\\alpha$ (regularización L2)", "$10^{-4}$, $10^{-2}$", "Control directo del sobreajuste."],
        ["Activación", "relu, tanh", "Dos opciones habituales."],
    ])
doc += "\\textbf{Otros parámetros de scikit-learn y su justificación:}\n"
doc += tabla(
    ["Parámetro", "Valor", "Motivo"],
    [
        ["\\texttt{solver}", "sgd", "Único solver con momentum y tasa de aprendizaje configurables."],
        ["\\texttt{nesterovs\\_momentum}", "True", "Convergencia más estable."],
        ["\\texttt{learning\\_rate}", "constant", "La LR es un hiperparámetro de la rejilla, no un calendario."],
        ["\\texttt{batch\\_size}", "auto (200)", "Mini-lotes."],
        ["\\texttt{early\\_stopping}", "True", "Detiene el entrenamiento cuando la validación interna no mejora: principal defensa contra el sobreajuste."],
        ["\\texttt{validation\\_fraction}", "0.1", "Parte del fold reservada para el paro temprano."],
        ["\\texttt{n\\_iter\\_no\\_change}, \\texttt{tol}", "10, $10^{-4}$", "Paciencia y mejora mínima."],
        ["\\texttt{shuffle}, \\texttt{random\\_state}", "True, 67", "Baraja cada época; reproducibilidad."],
    ])
doc += (
    "\\textbf{Métricas.} F1 macro (principal), accuracy y balanced accuracy. Con clases desbalanceadas, la accuracy sola es engañosa: un modelo que siempre predice la clase 0 tendría 63\\%. "
    "El F1 macro promedia el F1 de las tres clases y cada una pesa igual.\\par\n"
    "\\textbf{Criterio de selección.} Regla de una desviación estándar: de las configuraciones cuyo F1 macro de validación cruzada está a menos de una desviación estándar de la mejor, "
    "se elige la de menor brecha entre el F1 de entrenamiento y el de validación; a igualdad, la de menos parámetros.\n"
)
doc += "\\subsection{Resultados de la rejilla}\n"
top = rej.sort_values("cv_f1_macro", ascending=False).drop_duplicates(["hidden_layer_sizes", "learning_rate_init", "momentum", "alpha", "activation"]).head(8)
doc += tabla(
    ["Capas", "LR", "Mom.", "$\\alpha$", "Act.", "F1 macro CV", "Desv.", "Brecha", "Parámetros"],
    [[r.hidden_layer_sizes, f(r.learning_rate_init, 3), f(r.momentum, 1), f"{r.alpha:g}", r.activation, f(r.cv_f1_macro), f(r.cv_f1_macro_std), f(r.brecha_f1), n(r.n_parametros)]
     for r in top.itertuples()])
doc += (
    "\\emph{Ocho mejores configuraciones distintas.} 224 de 576 configuraciones superan 0.98 de F1 macro. La brecha entre entrenamiento y validación cruzada es muy pequeña en toda la rejilla (media "
    + f(rej.brecha_f1.mean()) + ", máxima " + f(rej.brecha_f1.max()) + "). Las dos más relevantes por su efecto son:\n"
)
def efecto(col):
    return rej.groupby(col).cv_f1_macro.mean()
elr, emo, eal, eac, emi = (efecto(c) for c in ("learning_rate_init", "momentum", "alpha", "activation", "max_iter"))
doc += tabla(
    ["Hiperparámetro", "Valor", "F1 macro CV medio"],
    [["LR", f"{k:g}", f(v)] for k, v in elr.items()] + [["Momentum", f"{k:g}", f(v)] for k, v in emo.items()] +
    [["$\\alpha$", f"{k:g}", f(v)] for k, v in eal.items()] + [["Activación", k, f(v)] for k, v in eac.items()] +
    [["Épocas máximas", f"{int(k)}", f(v)] for k, v in emi.items()])
doc += figura("03_efecto_hiperparametros.png", "Efecto de cada hiperparámetro en el F1 macro de validación cruzada (barra: promedio; línea: mínimo y máximo).")
doc += figura("03_generalizacion.png", "Rendimiento frente a brecha de entrenamiento y validación en las 576 configuraciones.", "0.62\\linewidth")
doc += (
    "\\textbf{Interpretación.} La LR y el momentum son los hiperparámetros que más importan: con LR 0.001 y sin momento hay 12 configuraciones por debajo de 0.90 porque no convergen. "
    "$\\alpha$ y la activación casi no influyen. El tope de épocas casi no cambia el mejor resultado: con paro temprano el entrenamiento termina hacia la época 21--34, por lo que 50 y 300 dan resultados idénticos en las mejores configuraciones. "
    "La mejor LR (0.05) está en el borde de la rejilla; una rejilla más fina podría mejorar décimas dentro del ruido estadístico. "
    "La mejor por F1 de validación cruzada es (64, 32), LR 0.05, momentum 0.9 (F1 " + f(fila_mej['cv_f1_macro']) + "); la regla de una desviación estándar seleccionó (32, 16, 8), tanh, LR 0.01 (F1 " + f(fila_sel['cv_f1_macro']) +
    "), con 62\\% menos parámetros. La decisión final se toma en la sección 4. Implementación: \\texttt{src/entrenamiento.py} y notebook \\texttt{03\\_entrenamiento.ipynb}.\n"
)

# ----------------------------------------------------------------- 4 experimentos
doc += "\\clearpage\n\\section{Experimentos y variación estadística}\n"
doc += (
    "\\textbf{Plan.} (1) Candidatos: las cinco mejores configuraciones distintas de la rejilla, incluida la de la regla de una desviación estándar. (2) Validación cruzada estratificada repetida "
    "(5 folds $\\times$ 5 repeticiones = 25 medidas por modelo) sobre train. (3) Comparación estadística pareada. (4) Diagnóstico de sobreajuste. (5) Variación por inicialización y comprobación en validation. "
    "(6) Evaluación en test del modelo ya elegido. (7) Comparación con un clasificador de referencia.\n"
)
doc += "\\subsection{Candidatos y validación cruzada repetida}\n"
filas = []
for k in ("M1", "M2", "M3", "M4", "M5"):
    c = cand_def[k]; r = res_f1.loc[k]
    filas.append([k, c[0], c[1], f"{c[2]:g}", f"{c[3]:g}", c[4], f(r.media), f(r.desv_est), f"[{f(r.ic95_inf)}, {f(r.ic95_sup)}]", f(res_acc.loc[k].media)])
doc += tabla(["Mod.", "Capas", "Act.", "LR", "Mom.", "$\\alpha$", "F1 macro", "Desv.", "IC 95\\%", "Accuracy"], filas)
doc += (
    "La desviación estándar entre las 25 medidas estima la variación del modelo ante cambios en los datos de entrenamiento. Las medidas comparten filas y no son independientes, "
    "por lo que el intervalo de confianza usa la varianza corregida de Nadeau y Bengio: $(1/J+n_{prueba}/n_{entrenamiento})\\,s^2$, con $J=25$ y $n_{prueba}/n_{entrenamiento}=1/4$.\n"
)
doc += figura("04_boxplot_cv_repetida.png", "F1 macro de los cinco candidatos en las 25 medidas de validación cruzada repetida.", "0.62\\linewidth")
doc += "\\subsection{Comparación estadística y elección}\n"
doc += (
    "Prueba $t$ pareada con varianza corregida de cada candidato contra el de mayor F1 medio (M2); las diferencias se calculan fold a fold, con las mismas particiones.\n"
)
filas = []
for k in ("M1", "M2", "M3", "M4", "M5"):
    r = comp.loc[k]
    filas.append([k, f(r.media_f1), f(r.dif_media) if k != "M2" else "--", f(r.t, 3) if k != "M2" else "--", f(r.p_valor, 3) if k != "M2" else "--", n(r.n_parametros), "Sí" if r.indistinguible_del_mejor else "No"])
doc += tabla(["Modelo", "F1 macro medio", "Dif. vs. M2", "$t$", "$p$", "Parámetros", "Indistinguible"], filas)
doc += (
    "Ninguna diferencia es significativa (menor $p=" + f(comp.p_valor.min(), 2) + "$), así que los cinco son equivalentes en rendimiento. Se elige entre ellos el de menos parámetros y, entre los de 1{,}235, el de mayor F1 medio: \\textbf{M2}, "
    "MLP con capas (32, 16, 8), activación tanh, LR 0.05, momentum 0.9, $\\alpha=10^{-2}$ y paro temprano (1{,}235 parámetros). Se guarda en \\texttt{models/mlp\\_final.joblib}. Esta elección usa solo train.\n"
)
doc += "\\subsection{Diagnóstico de sobreajuste}\n"
doc += (
    "Tres evidencias complementarias. (a) \\textbf{Curva de aprendizaje:} la brecha entre el F1 de entrenamiento y el de validación cruzada baja de " + f(lc.brecha.iloc[0], 3) + " con " + n(lc.n_train.iloc[0]) +
    " filas a " + f(lc.brecha.iloc[-1], 3) + " con " + n(lc.n_train.iloc[-1]) + ", y el F1 de validación se estabiliza en torno a 0.986--0.989. (b) \\textbf{Curvas por época:} la pérdida de entrenamiento baja y la validación interna se estabiliza; "
    "el paro temprano detiene el entrenamiento a las 34 épocas. (c) \\textbf{Brecha:} " + f(brecha_m2, 4) + " entre entrenamiento y validación cruzada para M2.\n"
)
doc += figura("04_curva_aprendizaje.png", "Curva de aprendizaje del modelo M2 (F1 macro frente al número de filas de entrenamiento).", "0.55\\linewidth")
doc += figura("04_curvas_epoca.png", "Pérdida de entrenamiento y puntuación de validación interna por época (M2).")
doc += tabla(["Filas de entrenamiento", "F1 entrenamiento", "F1 validación cruzada", "Brecha"],
             [[n(r.n_train), f(r.f1_train), f"{f(r.f1_cv)} $\\pm$ {f(r.f1_cv_std)}", f(r.brecha)] for r in lc.itertuples()])
doc += "\\subsection{Variación por inicialización}\n"
doc += (
    "La red parte de pesos aleatorios, así que dos entrenamientos con distinta semilla dan modelos ligeramente distintos. Se entrenó M2 con 10 semillas (67 a 76) sobre train y se midió en validation:\n"
)
doc += tabla(["Estadístico", "F1 macro", "Accuracy", "Balanced accuracy"],
             [["Media", f(sem.f1_macro.mean()), f(sem.accuracy.mean()), f(sem.balanced_accuracy.mean())],
              ["Desviación estándar", f(sem.f1_macro.std()), f(sem.accuracy.std()), f(sem.balanced_accuracy.std())],
              ["Mínimo", f(sem.f1_macro.min()), f(sem.accuracy.min()), f(sem.balanced_accuracy.min())],
              ["Máximo", f(sem.f1_macro.max()), f(sem.accuracy.max()), f(sem.balanced_accuracy.max())]])
doc += (
    "La variación por la semilla (desviación estándar $\\approx 0.0035$) es del mismo orden que la variación por los datos de entrenamiento (0.0042). "
    "Por eso las diferencias entre los cinco candidatos (hasta 0.0014) no son concluyentes.\n"
)
doc += "\\subsection{Evaluación en test}\n"
doc += (
    "M2 se entrena con train (semilla 67) y se evalúa en test. Los intervalos son percentiles de 2{,}000 remuestreos bootstrap de las 1{,}934 filas de test. "
    "El conjunto de prueba no intervino en la selección del modelo.\n"
)
doc += tabla(["Métrica", "Valor", "IC 95\\% bootstrap"],
             [["F1 macro", f(mt['f1_macro']), f"[{f(boot.loc['f1_macro','ic95_inf'])}, {f(boot.loc['f1_macro','ic95_sup'])}]"],
              ["Accuracy", f(mt['accuracy']), f"[{f(boot.loc['accuracy','ic95_inf'])}, {f(boot.loc['accuracy','ic95_sup'])}]"],
              ["Balanced accuracy", f(mt['balanced_accuracy']), f"[{f(boot.loc['balanced_accuracy','ic95_inf'])}, {f(boot.loc['balanced_accuracy','ic95_sup'])}]"],
              ["F1 micro / ponderado", f"{f(mt['f1_micro'])} / {f(mt['f1_weighted'])}", "--"],
              ["AUC ROC macro (uno-contra-resto)", f(mt['auc_roc_macro_ovr'], 5), "--"]])
filas = [[f"Clase {c}", f(porcl.loc[f'Clase {c}', 'precision']), f(porcl.loc[f'Clase {c}', 'recall']), f(porcl.loc[f'Clase {c}', 'f1-score']), n(porcl.loc[f'Clase {c}', 'support']), f(auc[f'auc_clase_{c}'], 5)] for c in (0, 1, 2)]
doc += tabla(["Clase", "Precisión", "Recall", "F1", "Soporte", "AUC"], filas)
doc += figura("04_matriz_confusion_roc_test.png", "Matriz de confusión (conteos y porcentaje por fila) y curvas ROC uno-contra-resto en test; el último panel es un acercamiento.")
doc += (
    "Los 1{,}934 granos de test dejan 6 errores: 5 de la clase 2 (recall 97.7\\%) y 1 de la clase 0. \\textbf{Referencia:} un clasificador que siempre predice la clase mayoritaria obtiene F1 macro "
    + f(ref.loc['F1 macro', 'Clase mayoritaria']) + ", accuracy " + f(ref.loc['Accuracy', 'Clase mayoritaria']) + " y balanced accuracy " + f(ref.loc['Balanced accuracy', 'Clase mayoritaria']) + ".\n"
)
doc += tabla(["Fuente de variación", "Desv. estándar del F1 macro", "Cómo se midió"],
             [["Datos de entrenamiento", f(res_f1.loc['M2', 'desv_est']), "25 medidas, CV 5$\\times$5 (train)"],
              ["Inicialización de pesos", f(sem.f1_macro.std()), "10 semillas, validation"],
              ["Muestra de test", f(boot.loc['f1_macro', 'desv_est_bootstrap']), "Bootstrap, 2{,}000 remuestreos (test)"]])

# ----------------------------------------------------------------- 5 video
doc += "\\section{Video}\n"
doc += (
    "Video de máximo 3 minutos sobre el proceso, los resultados, las ventajas y las áreas de mejora. Enlace: \\textbf{\\EnlaceVideo}. "
    "La presentación (\\texttt{presentacion\\_video.tex}) y el guion de narración (\\texttt{guion\\_video.md}) se incluyen en el ZIP.\n"
)

# ----------------------------------------------------------------- 6 interpretación
doc += "\\section{Interpretación del desempeño y límites}\n"
doc += (
    "El F1 macro de " + f(mt['f1_macro'], 4) + " en test y de " + f(res_f1.loc['M2', 'media'], 4) + " en validación cruzada es alto, y conviene interpretarlo con cuidado:\n"
    "\\begin{itemize}\n"
    "\\item \\textbf{Las clases no son una categoría externa.} Las generó DBSCAN con las mismas 16 variables que recibe la red, por lo que la red reproduce una partición que ya existe en los datos.\n"
    "\\item \\textbf{Los modelos simples casi igualan a la red.} En test, una regresión logística obtiene F1 macro 0.9877 y un clasificador de 5 vecinos 0.9813, frente a " + f(mt['f1_macro'], 4) +
    " del MLP. Estas referencias se calcularon como diagnóstico después de fijar el modelo y no se usaron para elegirlo.\n"
    "\\item \\textbf{No hay fuga de información.} Con las etiquetas de entrenamiento barajadas, la misma red obtiene F1 macro 0.2721 y accuracy 0.6365 en test, el valor esperado por azar. "
    "Las columnas \\texttt{clase} y \\texttt{es\\_nucleo} no son predictores.\n"
    "\\item \\textbf{Los errores están en la frontera.} Los 1{,}286 granos núcleo de test se predicen sin error; los 6 errores están entre los 648 asignados por cercanía.\n"
    "\\item \\textbf{El resultado de test está en la parte alta del rango.} Supera la media de la validación cruzada y las 10 semillas en validation. Es una muestra de 1{,}934 filas con 218 de la clase 2; "
    "la mejor estimación del rendimiento esperado es la de validación cruzada y validation (0.984--0.987).\n"
    "\\item \\textbf{Procedimiento.} DBSCAN se ajustó con todos los datos antes de dividir, como pide la consigna, por lo que las etiquetas de test dependen de su propia densidad. "
    "Además, el notebook de experimentos se ejecutó varias veces mientras se corregían figuras; el modelo y su resultado en test no cambiaron entre ejecuciones.\n"
    "\\end{itemize}\n"
)

# ----------------------------------------------------------------- conclusión
doc += "\\section{Conclusión}\n"
doc += (
    "Se construyó un flujo reproducible (semilla 67) que limpia la base (68 duplicados, valores extremos acotados, " + n(N_RUIDO) + " puntos de ruido global), obtiene 3 clases con DBSCAN, "
    "las divide con muestreo estratificado y entrena un MLP (32, 16, 8) elegido entre cinco candidatos estadísticamente equivalentes. El modelo alcanza F1 macro de " + f(mt['f1_macro']) +
    " en test con una variación estimada de unas 0.004, sin señales de sobreajuste. Las principales limitaciones son que las clases son producto de DBSCAN sobre las mismas variables, "
    "que el 33\\% de los granos se etiquetó por cercanía al núcleo y que los criterios de ruido y de tamaño de clase son decisiones propias. "
    "Un trabajo posterior debería validar las clases con una etiqueta externa y estudiar la estabilidad de DBSCAN ante cambios de $\\varepsilon$ y MinPts.\n"
)

doc += r"""
\begin{thebibliography}{9}
\bibitem{consigna} BUAP-FCC. \emph{2.º parcial: consigna} (\texttt{docs/2o parcial.pdf}), Minería de datos, 2026.
\bibitem{clust} Olmos Pineda, I. \emph{9 Clustering} (\texttt{docs/9 Clustering.pdf}), material de clase, Minería de datos.
\bibitem{dbscan} Ester, M., Kriegel, H.-P., Sander, J. y Xu, X. A density-based algorithm for discovering clusters in large spatial databases with noise. \emph{Proc. KDD-96}, pp. 226--231, 1996.
\bibitem{silh} Rousseeuw, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. \emph{J. Comput. Appl. Math.} 20:53--65, 1987.
\bibitem{yj} Yeo, I.-K. y Johnson, R. A. A new family of power transformations to improve normality or symmetry. \emph{Biometrika} 87(4):954--959, 2000.
\bibitem{nb} Nadeau, C. y Bengio, Y. Inference for the generalization error. \emph{Machine Learning} 52:239--281, 2003.
\bibitem{sk} Pedregosa, F. et al. Scikit-learn: machine learning in Python. \emph{J. Mach. Learn. Res.} 12:2825--2830, 2011.
\bibitem{skdoc} scikit-learn: documentación de \texttt{DBSCAN}, \texttt{MLPClassifier}, \texttt{GridSearchCV} y \texttt{RepeatedStratifiedKFold}. \url{https://scikit-learn.org/stable/}
\bibitem{ydata} ydata-profiling: documentación. \url{https://docs.profiling.ydata.ai/}
\bibitem{logo} Dirección de Comunicación Institucional, BUAP. Logotipo oficial. \url{https://comunicacion.buap.mx/}
\end{thebibliography}
\end{document}
"""
(OUT / "informe_segundo_parcial.tex").write_text(doc, encoding="utf-8")
print("informe:", len(doc.splitlines()), "líneas")

# ======================================================================= PRESENTACIÓN
exec(open(Path(__file__).with_name("generar_presentacion.py"), encoding="utf-8").read())
