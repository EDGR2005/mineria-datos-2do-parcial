---
name: estilo-informe-entrega
description: Aplica el estilo editorial y visual del informe del primer parcial a informes y entregables académicos de este proyecto.
---

# Skill: estilo del informe de entrega

Usa estas instrucciones cuando se prepare o edite el informe técnico, reporte final o entregable escrito del segundo parcial. El objetivo es conservar la presentación acordada para el primer parcial y adaptar el contenido a la consigna nueva.

## Antes de redactar

- Lee la consigna y los documentos técnicos del segundo parcial disponibles en `docs/`.
- Organiza el informe en el mismo orden y con los nombres de los puntos que indique la consigna. No inventes apartados o requisitos.
- Usa evidencia, resultados y decisiones que estén respaldados por archivos del proyecto o por una ejecución reproducible. No traslades al segundo parcial cifras, resultados, clases, modelos ni conclusiones del primero.
- Cuando falte información, marca el dato como pendiente o solicita únicamente lo imprescindible; nunca lo inventes.

## Portada e identidad

- Entrega la fuente en LaTeX editable y, si es parte de la solicitud y hay compilador disponible, el PDF correspondiente.
- En la portada incluye: Benemérita Universidad Autónoma de Puebla, Facultad de Ciencias de la Computación, título del proyecto, número del parcial, materia **Minería de datos**, profesor **Ivan Olmos Pineda**, integrantes del equipo (segundo parcial): **Gabriel Pérez Aguilar** (202364686), **José Eduardo García Rojas** (202361892), **Stefano Mijangos Martínez** (202363738) y **Luis Ángel Martínez González** (202363322, mg202363322@alm.buap.mx), y fecha.
- Coloca el logo de la BUAP centrado como marca de agua tenue detrás del contenido. Reutiliza el recurso de logo ya disponible en el proyecto si es adecuado; conserva su atribución o procedencia documentada.
- Mantén una portada sobria, centrada y legible. No uses el logo como elemento decorativo repetido en todas las páginas.

## Estilo visual

- Usa una paleta monocromática: negro `#161616`, gris claro `#EEEEEE` y gris medio `#D4D4D4`.
- Los títulos y subtítulos van en negro o gris oscuro. **No uses títulos azules** ni colores saturados para destacar secciones.
- Las tablas llevan encabezado negro con texto blanco en negritas y filas alternadas en gris claro y gris medio. Mantén bordes discretos, buen espaciado y unidades explícitas.
- Conserva tipografía serif clara, tamaño académico legible, márgenes equilibrados, numeración de página y espaciado consistente. Evita párrafos comprimidos y tablas que excedan el ancho de página.
- Aplica la misma paleta a gráficas, diagramas y leyendas. Usa color solo cuando una figura necesite distinguir series; privilegia grises y alto contraste.

## Organización y contenido

- Sigue punto por punto la consigna, usando secciones numeradas que se correspondan claramente con sus apartados.
- En cada punto explica: objetivo, método, justificación técnica, procedimiento aplicado, resultados relevantes, interpretación y limitaciones. Ajusta el nivel de detalle a la complejidad real de la etapa.
- Define los términos y métricas antes de interpretarlos. Incluye unidades, tamaños de muestra, particiones, semillas, parámetros y criterios de selección cuando sean pertinentes.
- Distingue entrenamiento, validación y prueba; documenta cualquier riesgo de fuga de información. No presentes una métrica de entrenamiento como evidencia de generalización.
- Interpreta las figuras y tablas en el texto. No las uses como sustituto de una explicación ni afirmes causalidad a partir de correlación.
- Incluye una conclusión breve que responda al objetivo y señale limitaciones importantes.
- Incluye **bibliografía** con fuentes que realmente se citaron en el informe. Da prioridad a la consigna, documentos técnicos entregados y documentación oficial de las herramientas. Usa un formato coherente y enlaces o datos bibliográficos verificables.
- No agregues una sección de video ni un apartado de reproducción de comandos/código dentro del informe. Esos materiales, si se solicitan, van como archivos separados.

## Calidad y archivos de salida

- Conserva el `.tex` editable y organiza las figuras en una carpeta `figuras/` junto al documento o en una ubicación con rutas relativas.
- Verifica que cada tabla, figura, ecuación y fuente citada aparezca en el documento y tenga título o pie claro.
- Revisa que el PDF no tenga texto cortado, tablas fuera del margen, páginas vacías, enlaces visibles sin formato o referencias sin correspondencia.
- Si no es posible compilar o hacer una revisión visual, conserva el `.tex` y declara esa limitación; no afirmes que el PDF fue verificado.
- No alteres los datos originales ni los resultados para hacer que el informe se vea mejor. Documenta cambios de criterio con transparencia.

## Referencia visual del primer parcial

El ejemplo base está en `entregables/ejemploReporte/informe_primer_parcial.tex`. Sirve para consultar portada, marca de agua, tabla monocromática y organización; es una referencia de estilo, no una fuente de contenido para el segundo parcial.
