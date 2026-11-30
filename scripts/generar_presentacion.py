# Se ejecuta con exec() desde generar_informe.py y comparte sus variables y funciones.
import re

PRE = r"""\documentclass[aspectratio=169,11pt,xcolor=table]{beamer}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[spanish,es-nodecimaldot]{babel}
\usepackage{lmodern}
\usepackage{amsmath,graphicx,tabularx,array}
\definecolor{negro}{HTML}{161616}
\definecolor{grisclaro}{HTML}{EEEEEE}
\definecolor{grismedio}{HTML}{D4D4D4}
\newcommand{\NombreEquipo}{Gabriel Pérez Aguilar, José Eduardo García Rojas, Stefano Mijangos Martínez y Luis Ángel Martínez González}
\newcommand{\Matriculas}{202364686, 202361892, 202363738 y 202363322}
\newcommand{\Asignatura}{Minería de datos}
\newcommand{\Profesor}{Ivan Olmos Pineda}
\newcommand{\FechaEntrega}{29 de noviembre de 2026}
\newcommand{\EnlaceVideo}{Pendiente de agregar}
\usetheme{default}\usefonttheme{professionalfonts}
\setbeamercolor{normal text}{fg=black,bg=white}
\setbeamercolor{structure}{fg=black}
\setbeamercolor{frametitle}{fg=black,bg=white}
\setbeamercolor{title}{fg=black}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}[frame number]
\setbeamerfont{frametitle}{size=\Large,series=\bfseries}
\setbeamersize{text margin left=8mm,text margin right=8mm}
% Para ensayar con las notas de narración, descomenta la línea siguiente:
% \setbeameroption{show notes}
\title{Clasificación con RNA de los grupos de DBSCAN}
\author{Gabriel Pérez Aguilar \and José Eduardo García Rojas \and Stefano Mijangos Martínez \and Luis Ángel Martínez González}
\institute{BUAP\quad\Asignatura}
\date{\FechaEntrega}
\begin{document}
"""

# (título, cuerpo LaTeX, narración, tiempo)
S = []


def slide(titulo, cuerpo, narracion, tiempo):
    S.append((titulo, cuerpo, narracion, tiempo))


slide("Clasificación con RNA de los grupos de DBSCAN",
      r"""\vspace{3mm}
{\huge\bfseries Una red neuronal que reproduce\\[2mm]los grupos que encuentra DBSCAN}\par\vspace{5mm}
Base de """ + n(N_RAW) + r""" granos, 16 variables geométricas.\par\vspace{3mm}
\small Preprocesamiento \quad Muestreo \quad Hiperparámetros \quad Experimentos
\vfill\footnotesize Gabriel Pérez Aguilar (202364686)\quad José Eduardo García Rojas (202361892)\\Stefano Mijangos Martínez (202363738)\quad Luis Ángel Martínez González (202363322)\\BUAP\quad\FechaEntrega""",
      "Hola, somos Gabriel Pérez, José Eduardo García, Stefano Mijangos y Luis Ángel Martínez. Presentamos una red neuronal que clasifica los grupos que encuentra DBSCAN en una base de granos.",
      "0:00 a 0:08")

slide("Los datos y el análisis exploratorio",
      tabla(["Hallazgo del EDA", "Qué se hizo"],
            [[n(N_RAW) + " granos, 16 variables, sin clase", "Las clases las genera DBSCAN"],
             [n(N_DUP) + " filas duplicadas", "Se eliminan antes de dividir"],
             ["Escalas de $10^{-3}$ a $10^{5}$", "Estandarización"],
             [str(corr_n) + " pares con $|r|>0.95$", "PCA, 4 componentes"],
             ["22\\% de filas con atípicos (IQR)", "Winsorización y ruido con DBSCAN"]], pequena=False),
      "Exploramos los datos con ydata-profiling. Son trece mil seiscientos once granos con dieciséis medidas y sin clase. Encontramos sesenta y ocho duplicados, escalas muy distintas, variables casi idénticas entre sí y valores extremos.",
      "0:08 a 0:25")

slide("Preprocesamiento",
      tabla(["Paso", "Resultado"],
            [["Duplicados exactos", n(N_DUP) + " eliminados (quedan " + n(N_SD) + ")"],
             ["Winsorización IQR 1.5", n(W['filas_con_algun_recorte']) + " filas con recortes, 0 eliminadas"],
             ["Espacio de DBSCAN", "Yeo-Johnson, estandarización y PCA (4 componentes, 96.6\\%)"]], pequena=False)
      + r"\vspace{2mm}\small Se recortan los valores extremos en lugar de borrar filas: borrar habría quitado el 22\% de la base.",
      "Quitamos los duplicados y recortamos los valores extremos con la regla del rango intercuartil, sin borrar ninguna fila. Después transformamos los datos con Yeo-Johnson, estandarizamos y reducimos a cuatro componentes principales.",
      "0:25 a 0:45")

slide("DBSCAN nivel 1: ruido global",
      r"""\begin{columns}[T]\begin{column}{0.45\textwidth}
\small
\begin{itemize}
\item Rejilla de $\varepsilon$ y MinPts, con silhouette, Davies-Bouldin, Calinski-Harabasz y \% de ruido.
\item Criterio: ruido entre 2\% y 6\% y MinPts alto.
\item Elegido: $\varepsilon=""" + f(N1['eps'], 1) + r"""$, MinPts $=""" + str(int(N1['min_samples'])) + r"""$.
\item \textbf{""" + n(N_RUIDO) + r""" puntos (""" + pct(N1['ruido_pct']) + r""") eliminados.}
\end{itemize}
\end{column}\begin{column}{0.55\textwidth}
\centering\includegraphics[height=0.62\textheight]{figuras/01_ruido_global.png}
\end{column}\end{columns}""",
      "Con DBSCAN buscamos el ruido global con una rejilla de épsilon y puntos mínimos. Elegimos épsilon uno punto uno y sesenta puntos. Eliminamos seiscientos cincuenta y cuatro puntos, el cuatro punto ocho por ciento.",
      "0:45 a 1:05")

slide("DBSCAN nivel 2: grupos y clases",
      r"""\centering\includegraphics[width=\linewidth,height=0.58\textheight,keepaspectratio]{figuras/01_clases_dbscan.png}\par\vspace{2mm}
\raggedright
$\varepsilon=""" + f(N2['eps'], 1) + r"""$, MinPts $=""" + str(int(N2['min_samples'])) + r"""$: \textbf{3 grupos}. Silhouette """ + f(N2['silhouette'], 3) + r""", Davies-Bouldin """ + f(N2['davies_bouldin'], 3) + r""".\\
Clase 0: pequeños y redondeados \quad Clase 1: grandes \quad Clase 2: alargados.\\
\small """ + pct(bajo_ok, 0) + r""" de los puntos son de baja densidad y se asignan al núcleo más cercano.""",
      "Con los datos limpios, DBSCAN con épsilon cero punto ocho encontró tres grupos, con silhouette de cero punto cuarenta y seis. Cada grupo es una clase: granos pequeños, grandes y alargados.",
      "1:05 a 1:25")

slide("Muestreo estratificado",
      tabla(["Partición", "Filas", "Clase 0", "Clase 1", "Clase 2"],
            [[nom, n(len(d))] + [pct(100 * (d.clase == c).mean()) for c in (0, 1, 2)] for nom, d in (("Train 70\\%", tr), ("Validation 15\\%", va), ("Test 15\\%", te))], pequena=False)
      + r"\small Estrato: clase de DBSCAN. Semilla 67. Sin filas compartidas entre particiones; chi-cuadrada $p=" + f(r2['chi2']['p_valor'], 1) + r"$.",
      "Dividimos con muestreo aleatorio estratificado por clase: setenta por ciento para entrenar y quince y quince para validación y prueba. Cada partición conserva la proporción de clases y no comparten filas.",
      "1:25 a 1:40")

slide("Optimización de hiperparámetros",
      tabla(["Hiperparámetro", "Valores"],
            [["Capas y neuronas", "8 arquitecturas, de (8) a (64,32) y (32,16,8)"],
             ["LR / momentum", "0.001, 0.01, 0.05 / 0, 0.5, 0.9"],
             ["Épocas máximas / $\\alpha$ / activación", "50, 300 / $10^{-4}$, $10^{-2}$ / relu, tanh"]], pequena=False)
      + r"\small Rejilla de 576 configuraciones con validación cruzada de 5 folds sobre train. SGD con momentum de Nesterov y paro temprano. Métrica principal: F1 macro.",
      "Para la red probamos una rejilla de quinientas setenta y seis configuraciones con validación cruzada de cinco folds: capas, neuronas, tasa de aprendizaje, momentum, épocas y regularización. Usamos descenso por gradiente con paro temprano y el F1 macro como métrica principal.",
      "1:40 a 2:00")

slide("Experimentos y variación estadística",
      tabla(["Evidencia", "Resultado"],
            [["CV repetida 5$\\times$5, M2", f(res_f1.loc['M2', 'media']) + " $\\pm$ " + f(res_f1.loc['M2', 'desv_est'])],
             ["5 candidatos comparados", "Sin diferencias significativas ($p\\geq" + f(comp.p_valor.min(), 2) + "$)"],
             ["10 semillas (validation)", f(sem.f1_macro.mean()) + " $\\pm$ " + f(sem.f1_macro.std())],
             ["Brecha entrenamiento--validación", f(brecha_m2, 4)]], pequena=False)
      + r"\small Modelo elegido: MLP (32, 16, 8), tanh, LR 0.05, momentum 0.9. La variación del F1 macro es de unas 0.004.",
      "Repetimos la validación cruzada cinco veces. Los cinco mejores candidatos no difieren de forma significativa, así que elegimos el más pequeño: tres capas de treinta y dos, dieciséis y ocho neuronas. El F1 macro varía unas cuatro milésimas y la brecha con entrenamiento es mínima, así que no hay sobreajuste.",
      "2:00 a 2:25")

slide("Resultados en test",
      r"""\centering\includegraphics[width=\linewidth,height=0.45\textheight,keepaspectratio]{figuras/04_matriz_confusion_roc_test.png}\par\vspace{3mm}
\raggedright
F1 macro \textbf{""" + f(mt['f1_macro'], 4) + r"""}\quad Accuracy \textbf{""" + f(mt['accuracy'], 4) + r"""}\quad AUC macro """ + f(mt['auc_roc_macro_ovr'], 5) + r"""\\
6 errores en 1{,}934 granos\quad Referencia (clase mayoritaria): F1 macro """ + f(ref.loc['F1 macro', 'Clase mayoritaria'], 3) + r""".""",
      "En prueba, la red obtiene F1 macro de cero punto novecientos noventa y cuatro, con seis errores en mil novecientos treinta y cuatro granos. Un modelo que siempre predice la clase mayoritaria obtiene cero punto veintiséis.",
      "2:25 a 2:40")

slide("Ventajas y áreas de mejora",
      r"""\begin{columns}[T]\begin{column}{0.5\textwidth}
\textbf{Ventajas}
\small\begin{itemize}
\item Flujo reproducible con semilla 67.
\item Ruido y extremos tratados sin perder filas.
\item Selección sin usar test y con variación estimada.
\end{itemize}
\end{column}\begin{column}{0.5\textwidth}
\textbf{Áreas de mejora}
\small\begin{itemize}
\item Las clases salen de DBSCAN con las mismas variables: un modelo lineal casi iguala a la red (F1 0.988).
\item Validar con una etiqueta externa.
\item El 33\% de los puntos se etiquetó por cercanía.
\end{itemize}
\end{column}\end{columns}""",
      "Las ventajas son un flujo reproducible y una selección sin usar la prueba. La principal área de mejora es que las clases salen de DBSCAN con las mismas variables, por eso un modelo lineal casi iguala a la red. Falta validar con una etiqueta externa.",
      "2:40 a 2:55")

cuerpo = PRE
for i, (titulo, body, nota, t) in enumerate(S):
    if i == 0:
        cuerpo += "\\begin{frame}{" + titulo + "}\n" + body + "\n\\note{" + t + ". " + nota.replace("%", "\\%") + "}\n\\end{frame}\n"
    else:
        cuerpo += "\\begin{frame}{" + titulo + "}\n" + body + "\n\\note{" + t + ". " + nota.replace("%", "\\%") + "}\n\\end{frame}\n"
cuerpo += "\\begin{frame}{Entregables}\n\\small\n\\begin{itemize}\n\\item Informe en PDF y código en el ZIP: \\texttt{preprocesameinto.py}, \\texttt{muestreo.py}, \\texttt{entrenamiento.py}, notebooks 00 a 04.\n\\item Video: \\EnlaceVideo\n\\end{itemize}\n\\note{Cierre. Gracias.}\n\\end{frame}\n\\end{document}\n"
(OUT / "presentacion_video.tex").write_text(cuerpo, encoding="utf-8")

# guion en markdown + conteo de palabras
palabras = 0
g = "# Guion del video (máx. 3 minutos)\n\nEnlace del video: *pendiente de agregar*.\n\nNarración a ritmo natural (≈ 150 palabras por minuto). Las diapositivas están en `presentacion_video.tex`.\n\n"
for titulo, _, nota, t in S:
    palabras += len(nota.split())
    g += f"## {titulo}  ({t})\n{nota}\n\n"
g += f"**Total:** {palabras} palabras ≈ {palabras / 150:.1f} min a 150 palabras por minuto.\n"
(OUT / "guion_video.md").write_text(g, encoding="utf-8")
print("presentación:", len(S) + 1, "diapositivas; guion:", palabras, "palabras ≈", round(palabras / 150 * 60), "s")
