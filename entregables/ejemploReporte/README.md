# Fuentes editables en LaTeX

- informe_primer_parcial.tex: contenido completo del informe, con tablas y figuras editables.
- presentacion_video.tex: quince diapositivas Beamer 16:9 y notas para narrar en aproximadamente 2:55.

En ambos archivos edita al principio NombreEquipo, Matriculas, Asignatura,
Profesor y FechaEntrega. El informe también tiene EnlaceVideo.
Los archivos son autónomos: no requieren archivos externos para compilar.
Se incluyen los PNG originales en figuras/ como referencia, pero las fuentes
utilizan figuras TikZ/PGFPlots con los mismos datos. La ROC usa 201 puntos
originales por clase para visualizar, y los AUC conservan el cálculo completo.

Puedes abrir cada .tex en el editor integrado de Codex, o subirlo a Overleaf.
Compilador sugerido: pdfLaTeX (dos pasadas). Requieren Beamer, TikZ/PGFPlots,
babel español, lmodern, tabularx y xcolor, disponibles en instalaciones TeX completas.
Comandos locales si tienes TeX instalado:

```bash
pdflatex informe_primer_parcial.tex
pdflatex informe_primer_parcial.tex
pdflatex presentacion_video.tex
pdflatex presentacion_video.tex
```

Las notas de narración están en cada comando \note{...} de Beamer. Para
ensayar con ellas, activa la línea comentada \setbeameroption{show notes}.
Déjala comentada al grabar para mostrar solo las quince diapositivas.
Los dos gráficos originales de muestreo están en figuras/ y aparecen cuando
esa carpeta está disponible. En un compilador que solo lea el .tex, se muestran
alternativas autónomas con la misma asignación. Para obtener los gráficos
originales al compilar, subir juntos el .tex y la carpeta figuras/ a Overleaf.
El PDF previo del informe permanece disponible en la carpeta superior.

Compilación no confirmada: el compilador integrado no pudo descargar los paquetes
de Tectonic. El PDF es una vista previa creada con ReportLab. El guion actualizado
está en ../guion_presentacion_video.md. El video tiene un límite de tres minutos:
ensayar la narración breve; no leer literalmente todo el texto de las tablas.
