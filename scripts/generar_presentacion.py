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
\usepackage{url}
\urldef{\EnlaceVideo}\url{https://drive.google.com/drive/folders/1V8KA3fb3Uox4wGAbj0ObNuDGY2T3KbIB?usp=drive_link}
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

# (título, cuerpo LaTeX, narración, tiempo, quién habla)
S = []
HABLA = {
    "G": "Gabriel Pérez Aguilar",
    "J": "José Eduardo García Rojas",
    "S": "Stefano Mijangos Martínez",
    "L": "Luis Ángel Martínez González",
}


def slide(titulo, cuerpo, narracion, tiempo, quien):
    S.append((titulo, cuerpo, narracion, tiempo, quien))


def cols(izq, der, w=0.5):
    return (r"\begin{columns}[T]\begin{column}{" + f"{w}" + r"\textwidth}" + izq +
            r"\end{column}\begin{column}{" + f"{1 - w}" + r"\textwidth}" + der + r"\end{column}\end{columns}")


def img(nombre, alto="0.60"):
    return r"\centering\includegraphics[width=\linewidth,height=" + alto + r"\textheight,keepaspectratio]{figuras/" + nombre + "}"


# ---------------------------------------------------------------- 1
slide("Clasificación con RNA de los grupos de DBSCAN",
      r"""\vspace{3mm}
{\huge\bfseries Una red neuronal que reproduce\\[2mm]los grupos que encuentra DBSCAN}\par
\vfill\footnotesize Gabriel Pérez Aguilar (202364686)\quad José Eduardo García Rojas (202361892)\\Stefano Mijangos Martínez (202363738)\quad Luis Ángel Martínez González (202363322)\\BUAP\quad\FechaEntrega""",
      "Hola, somos Gabriel Pérez, José Eduardo García, Stefano Mijangos y Luis Ángel Martínez. Presentamos una red neuronal que clasifica los grupos que encuentra DBSCAN en una base de granos.",
      "0:00 a 0:08", "G")

# ---------------------------------------------------------------- 2
slide("Los datos y el análisis exploratorio",
      cols(tabla(["Hallazgo del EDA", "Qué se hizo"],
                 [[n(N_RAW) + " granos, 16 variables, sin clase", "Las clases las genera DBSCAN"],
                  [n(N_DUP) + " filas duplicadas", "Se eliminan antes de dividir"],
                  ["Escalas de $10^{-3}$ a $10^{5}$", "Estandarización"],
                  [str(corr_n) + " pares con $|r|>0.95$", "PCA, 4 componentes"],
                  ["22\\% de filas con atípicos (IQR)", "Winsorización y ruido con DBSCAN"]])
           + r"\small Sin nulos ni ceros; las fórmulas geométricas son coherentes. Herramientas: \texttt{ydata-profiling}, histogramas, boxplots y correlación.",
           img("00_correlacion.png", "0.66") + r"\par\footnotesize Correlación de Pearson entre las 16 variables.", 0.52),
      "Exploramos los datos con ydata-profiling. Son trece mil seiscientos once granos con dieciséis medidas y sin clase. Encontramos sesenta y ocho duplicados, escalas muy distintas, variables casi idénticas entre sí y valores extremos.",
      "0:08 a 0:25", "G")

# ---------------------------------------------------------------- 3
slide("Preprocesamiento",
      cols(tabla(["Paso", "Resultado"],
                 [["Duplicados exactos", n(N_DUP) + " eliminados (quedan " + n(N_SD) + ")"],
                  ["Winsorización IQR 1.5", n(W['filas_con_algun_recorte']) + " filas con recortes, 0 eliminadas"],
                  ["Espacio de DBSCAN", "Yeo-Johnson, estandarización y PCA (4 componentes, 96.6\\%)"]])
           + r"\small Cada variable se recorta a $[Q_1-1.5\,\mathrm{IQR},\;Q_3+1.5\,\mathrm{IQR}]$. Se recortan los extremos en lugar de borrar filas: borrar habría quitado el 22\% de la base.",
           img("01_winsorizacion.png", "0.62") + r"\par\footnotesize Cuatro variables antes y después de recortar.", 0.5),
      "Quitamos los duplicados y recortamos los valores extremos con la regla del rango intercuartil, sin borrar ninguna fila. Después transformamos los datos con Yeo-Johnson, estandarizamos y reducimos a cuatro componentes principales.",
      "0:25 a 0:45", "G")

# ---------------------------------------------------------------- 4
slide("DBSCAN nivel 1: ruido global",
      cols(r"""\small
\begin{itemize}
\item Rejilla de 48 combinaciones de $\varepsilon$ y MinPts; en cada una se mide el \% de ruido y el número de clusters.
\item Criterio: ruido entre 2\% y 6\% y MinPts alto. Con un solo cluster no hay silhouette, así que las métricas de calidad deciden en el nivel 2.
\item Elegido: $\varepsilon=""" + f(N1['eps'], 1) + r"""$, MinPts $=""" + str(int(N1['min_samples'])) + r"""$.
\item \textbf{""" + n(N_RUIDO) + r""" puntos (""" + pct(N1['ruido_pct']) + r""") eliminados.}
\end{itemize}""",
           img("01_ruido_global.png", "0.64"), 0.45),
      "Con DBSCAN buscamos el ruido global con una rejilla de épsilon y puntos mínimos. Elegimos épsilon uno punto uno y sesenta puntos. Eliminamos seiscientos cincuenta y cuatro puntos, el cuatro punto ocho por ciento.",
      "0:45 a 1:05", "J")

# ---------------------------------------------------------------- 5
slide("DBSCAN nivel 2: grupos y clases",
      img("01_clases_dbscan.png", "0.34") + r"\par\vspace{1mm}\raggedright"
      + tabla(["Clase", "Granos", "\\%", "Área media", "Razón de aspecto", "Interpretación"],
              [[f"Clase {c}", n(dist.loc[c, 'n']), f(dist.loc[c, 'porcentaje'], 1), n(perfil.loc[c, 'Area']), f(perfil.loc[c, 'AspectRation'], 2), t]
               for c, t in ((0, "Pequeños, redondeados"), (1, "Grandes"), (2, "Alargados"))])
      + r"\footnotesize $\varepsilon=" + f(N2['eps'], 1) + r"$, MinPts $=" + str(int(N2['min_samples'])) + r"$: 3 grupos; silhouette " + f(N2['silhouette'], 3) +
      r", Davies-Bouldin " + f(N2['davies_bouldin'], 3) + r", Calinski-Harabasz " + f(N2['calinski_harabasz'], 0) + r". " + pct(bajo_ok, 0) +
      r" de los puntos son de baja densidad y se asignan al núcleo más cercano.",
      "Con los datos limpios, DBSCAN con épsilon cero punto ocho encontró tres grupos, con silhouette de cero punto cuarenta y seis. Cada grupo es una clase: granos pequeños, grandes y alargados.",
      "1:05 a 1:25", "J")

# ---------------------------------------------------------------- 6
slide("Muestreo estratificado",
      cols(tabla(["Partición", "Filas", "Clase 0", "Clase 1", "Clase 2"],
                 [[nom, n(len(d))] + [pct(100 * (d.clase == c).mean(), 1) for c in (0, 1, 2)] for nom, d in (("Train", tr), ("Valid.", va), ("Test", te))])
           + r"""\small
\begin{itemize}
\item Aleatorio estratificado sin reemplazo; estrato: clase de DBSCAN; semilla 67; 0 filas compartidas.
\item Chi-cuadrada $p=""" + f(r2['chi2']['p_valor'], 1) + r"""$ y Kolmogorov-Smirnov (32 pruebas, ninguna con $p<0.05$): particiones equivalentes.
\end{itemize}""",
           img("02_proporcion_clases.png", "0.55"), 0.55),
      "Dividimos con muestreo aleatorio estratificado por clase: setenta por ciento para entrenar y quince y quince para validación y prueba. Cada partición conserva la proporción de clases y no comparten filas.",
      "1:25 a 1:40", "S")

# ---------------------------------------------------------------- 7
slide("Optimización de hiperparámetros",
      cols(tabla(["Hiperparámetro", "Valores"],
                 [["Capas y neuronas", "8 arquitecturas, de (8) a (64,32) y (32,16,8)"],
                  ["LR / momentum", "0.001, 0.01, 0.05 / 0, 0.5, 0.9"],
                  ["Épocas máx. / $\\alpha$ / activación", "50, 300 / $10^{-4}$, $10^{-2}$ / relu, tanh"]])
           + r"\small 576 configuraciones, validación cruzada de 5 folds sobre train (2{,}880 ajustes). SGD con momentum de Nesterov y paro temprano. Métrica principal: F1 macro. La LR y el momentum son lo que más pesa.",
           img("03_lr_momentum.png", "0.62") + r"\par\footnotesize F1 macro medio según LR y momentum.", 0.55),
      "Para la red probamos una rejilla de quinientas setenta y seis configuraciones con validación cruzada de cinco folds: capas, neuronas, tasa de aprendizaje, momentum, épocas y regularización. Usamos descenso por gradiente con paro temprano y el F1 macro como métrica principal.",
      "1:40 a 2:00", "S")

# ---------------------------------------------------------------- 8
slide("Experimentos y variación estadística",
      cols(tabla(["Evidencia", "Resultado"],
                 [["CV repetida 5$\\times$5, M2", f(res_f1.loc['M2', 'media']) + " $\\pm$ " + f(res_f1.loc['M2', 'desv_est'])],
                  ["5 candidatos comparados", "Sin diferencias significativas ($p\\geq" + f(comp.p_valor.min(), 2) + "$)"],
                  ["10 semillas (validation)", f(sem.f1_macro.mean()) + " $\\pm$ " + f(sem.f1_macro.std())],
                  ["Brecha entrenamiento--validación", f(brecha_m2, 4)]])
           + r"\small Modelo elegido: MLP (32, 16, 8), tanh, LR 0.05, momentum 0.9, 1{,}235 parámetros. La variación del F1 macro es de unas 0.004.",
           img("04_curva_aprendizaje.png", "0.62") + r"\par\footnotesize Curva de aprendizaje: la brecha se cierra al crecer los datos.", 0.52),
      "Repetimos la validación cruzada cinco veces. Los cinco mejores candidatos no difieren de forma significativa, así que elegimos el más pequeño: tres capas de treinta y dos, dieciséis y ocho neuronas. El F1 macro varía unas cuatro milésimas y la brecha con entrenamiento es mínima, así que no hay sobreajuste.",
      "2:00 a 2:25", "S")

# ---------------------------------------------------------------- 9
slide("Resultados en test",
      img("04_matriz_confusion_roc_test.png", "0.33") + r"\par\vspace{1mm}\raggedright"
      + tabla(["Clase", "Precisión", "Recall", "F1"],
              [[f"Clase {c}", f(porcl.loc[f'Clase {c}', 'precision']), f(porcl.loc[f'Clase {c}', 'recall']), f(porcl.loc[f'Clase {c}', 'f1-score'])] for c in (0, 1, 2)])
      + r"\small F1 macro \textbf{" + f(mt['f1_macro'], 4) + r"} (IC 95\% [" + f(boot.loc['f1_macro', 'ic95_inf'], 3) + ", " + f(boot.loc['f1_macro', 'ic95_sup'], 3) +
      r"])\quad Accuracy \textbf{" + f(mt['accuracy'], 4) + r"}\quad AUC macro " + f(mt['auc_roc_macro_ovr'], 5) + r"\quad 6 errores en 1{,}934 granos\quad Referencia (clase mayoritaria): F1 macro " +
      f(ref.loc['F1 macro', 'Clase mayoritaria'], 3) + ".",
      "En prueba, la red obtiene F1 macro de cero punto novecientos noventa y cuatro, con seis errores en mil novecientos treinta y cuatro granos. Un modelo que siempre predice la clase mayoritaria obtiene cero punto veintiséis.",
      "2:25 a 2:40", "L")

# ---------------------------------------------------------------- 10
slide("Ventajas y áreas de mejora",
      r"""\begin{columns}[T]\begin{column}{0.5\textwidth}
\textbf{Ventajas}
\small\begin{itemize}
\item Flujo reproducible con semilla 67.
\item Ruido y extremos tratados sin perder filas.
\item Selección sin usar test y con variación estimada.
\item Intervalos de confianza y comparación estadística entre candidatos.
\end{itemize}
\end{column}\begin{column}{0.5\textwidth}
\textbf{Áreas de mejora}
\small\begin{itemize}
\item Las clases salen de DBSCAN con las mismas variables: un modelo lineal casi iguala a la red (F1 0.988).
\item Validar con una etiqueta externa.
\item El 33\% de los puntos se etiquetó por cercanía.
\item Probar otros valores de $\varepsilon$ y MinPts y medir la estabilidad de los grupos.
\end{itemize}
\end{column}\end{columns}""",
      "Las ventajas son un flujo reproducible y una selección sin usar la prueba. La principal área de mejora es que las clases salen de DBSCAN con las mismas variables, por eso un modelo lineal casi iguala a la red. Falta validar con una etiqueta externa.",
      "2:40 a 2:55", "L")

cuerpo = PRE
for titulo, body, nota, t, quien in S:
    cuerpo += ("\\begin{frame}{" + titulo + "}\n" + body + "\n\\vfill\\raggedleft{\\tiny Presenta: " + HABLA[quien] + "}\n"
               "\\note{" + t + " (" + HABLA[quien] + "). " + nota.replace("%", "\\%") + "}\n\\end{frame}\n")
cuerpo += ("\\begin{frame}{Entregables y equipo}\n\\small\n\\begin{itemize}\n"
           "\\item Informe en PDF y código en el ZIP: \\texttt{preprocesameinto.py}, \\texttt{muestreo.py}, \\texttt{entrenamiento.py}, notebooks 00 a 04.\n"
           "\\item Repositorio: \\url{https://github.com/EDGR2005/mineria-datos-2do-parcial}\n"
           "\\item Video: \\EnlaceVideo\n\\end{itemize}\n\\vspace{2mm}\n"
           + tabla(["Integrante", "Matrícula", "Presenta"],
                   [["Gabriel Pérez Aguilar", "202364686", "Datos y preprocesamiento"], ["José Eduardo García Rojas", "202361892", "DBSCAN: ruido y clases"],
                    ["Stefano Mijangos Martínez", "202363738", "Muestreo, hiperparámetros y experimentos"], ["Luis Ángel Martínez González", "202363322", "Resultados y conclusiones"]])
           + "\\note{Cierre. Gracias.}\n\\end{frame}\n\\end{document}\n")
(OUT / "presentacion_video.tex").write_text(cuerpo, encoding="utf-8")

# guion en markdown + conteo de palabras
palabras = 0
g = ("# Guion del video (máx. 3 minutos)\n\nEnlace del video: <https://drive.google.com/drive/folders/1V8KA3fb3Uox4wGAbj0ObNuDGY2T3KbIB?usp=drive_link>\n\n"
     "Narración a ritmo natural (≈ 150 palabras por minuto). Las diapositivas están en `presentacion_video.tex`. "
     "El reparto es una propuesta y se puede cambiar en `scripts/generar_presentacion.py` (diccionario `HABLA` y el último parámetro de cada `slide`).\n\n")
for titulo, _, nota, t, quien in S:
    palabras += len(nota.split())
    g += f"## {titulo}  ({t}) · Habla: {HABLA[quien]}\n{nota}\n\n"
g += f"**Total:** {palabras} palabras ≈ {palabras / 150:.1f} min a 150 palabras por minuto.\n"
(OUT / "guion_video.md").write_text(g, encoding="utf-8")
print("presentación:", len(S) + 1, "diapositivas; guion:", palabras, "palabras ≈", round(palabras / 150 * 60), "s")
