# Punto 3 · Optimización de hiperparámetros (2.0 pts)
Equipo: Gabriel Pérez Aguilar (202364686), José Eduardo García Rojas (202361892), Stefano Mijangos Martínez (202363738), Luis Ángel Martínez González (202363322). Profesor: Ivan Olmos Pineda.

**Consigna.** Establecer el proceso de optimización por rejilla de la red (neuronas, capas ocultas, épocas, LR, momentum, etc.) con scikit-learn (`MLPClassifier`), indicar otros parámetros propios de la herramienta y buscar modelos que generalicen. Archivo: `entrenamiento.py`.

## Qué se hizo
- **Modelo:** `Pipeline(StandardScaler, MLPClassifier)`; el escalador se ajusta solo con el entrenamiento de cada fold.
- **Rejilla (576 configuraciones × 5 folds = 2,880 ajustes):** 8 arquitecturas (1 a 3 capas, 8 a 64 neuronas), LR 0.001/0.01/0.05, momentum 0/0.5/0.9, épocas máximas 50/300, α 1e-4/1e-2, activación relu/tanh.
- **Otros parámetros de scikit-learn:** `solver='sgd'` (único con momentum), `nesterovs_momentum`, `learning_rate='constant'`, `batch_size='auto'`, `early_stopping=True` (validation_fraction 0.1, `n_iter_no_change` 10, `tol` 1e-4), `shuffle`, `random_state`.
- **Métrica principal:** F1 macro (clases desbalanceadas); también accuracy y balanced accuracy.
- **Selección anti-sobreajuste:** regla de una desviación estándar con desempate por menor brecha entrenamiento–validación y menos parámetros.

## Resultado
- Mejor por F1 de validación cruzada: [64, 32], LR 0.05, momentum 0.9, relu: F1 macro 0.9893.
- Seleccionada por la regla: [32, 16, 8], LR 0.01, momentum 0.9, tanh: F1 macro 0.9878.
- 224 de 576 configuraciones superan 0.98; la brecha entrenamiento–validación es muy pequeña en toda la rejilla. La LR y el momentum son lo que más importa.

## Archivos
- `entrenamiento.py` · `03_entrenamiento.ipynb` · `tablas/03_rejilla_resultados.csv` (576 filas), `03_seleccion.json` · `figuras/` · `modelos/`

La búsqueda completa tarda unos 45 minutos con 8 núcleos (`python src/entrenamiento.py --rejilla reducida` para una prueba rápida).
