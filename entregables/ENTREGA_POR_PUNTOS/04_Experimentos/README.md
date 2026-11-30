# Punto 4 · Experimentos y variación estadística (2.5 pts)
Equipo: Gabriel Pérez Aguilar (202364686), José Eduardo García Rojas (202361892), Stefano Mijangos Martínez (202363738), Luis Ángel Martínez González (202363322). Profesor: Ivan Olmos Pineda.

**Consigna.** Realizar los experimentos para determinar el mejor modelo sin sobreajuste, con las métricas pertinentes; documentar con tablas y gráficas la evolución de los resultados y calcular la variación estadística estimada.

## Qué se hizo (`04_experimentos.ipynb`)
1. **Candidatos:** las 5 mejores configuraciones distintas de la rejilla (M1 a M5).
2. **Validación cruzada repetida 5×5** (25 medidas por modelo) sobre train, con intervalo de confianza corregido de Nadeau-Bengio.
3. **Comparación pareada (prueba t):** ninguna diferencia significativa (p mínimo 0.51); se elige el modelo más pequeño de mayor F1 medio: **M2**, MLP (32, 16, 8), tanh, LR 0.05, momentum 0.9, 1,235 parámetros.
4. **Sobreajuste:** curva de aprendizaje, curvas por época, brecha entrenamiento–validación.
5. **Variación por inicialización:** 10 semillas evaluadas en validation.
6. **Evaluación en test** del modelo ya elegido, con bootstrap (2,000 remuestreos), matriz de confusión y ROC.
7. **Referencia:** clasificador de clase mayoritaria.

## Resultados
| Evidencia | Valor |
|---|---|
| CV repetida 5×5, F1 macro de M2 | 0.9873 ± 0.0042 (IC 95% [0.9827, 0.9919]) |
| 10 semillas, validation, F1 macro | 0.9838 ± 0.0035 |
| Test: F1 macro | 0.9944 (IC 95% [0.9890, 0.9984]) |
| Test: accuracy / balanced accuracy | 0.9969 / 0.9921 |
| Test: AUC ROC macro | 0.99997 |

**Interpretación.** La variación estimada del F1 macro es de unas 0.004. El resultado alto se debe a que las clases las generó DBSCAN con las mismas variables que recibe la red: un modelo lineal casi la iguala (F1 0.9877 en test). Con etiquetas barajadas la red cae a F1 0.27, así que no hay fuga de información. Detalle en la sección 6 del informe.

## Archivos
- `04_experimentos.ipynb` · `tablas/04_*.csv` · `figuras/04_*.png` · `modelos/mlp_final.joblib`
