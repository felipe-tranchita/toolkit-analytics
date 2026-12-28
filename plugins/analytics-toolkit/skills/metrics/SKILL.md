---
name: metrics
description: Define métricas antes de calcularlas (fórmula, grano, unidad, dueño) y mantiene el diccionario. Úsalo cuando pidan CAC, LTV, conversión, churn, SLA, margen o cualquier KPI, o cuando dos áreas midan distinto.
---

# metrics

`metricas.json` es la fuente: `dataset_note`, `fuentes`, `parametros` (ventanas, márgenes), `dimensiones` y
`metricas`, cada una con `id, nombre, definicion, formula, grano, unidad, dueno, columns`.

1. Por cada métrica pregunta lo que cambie el resultado: ventana, población, exclusiones, atribución, dueño.
2. Declara los supuestos (margen, tope de LTV) como `parametros` visibles.
3. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" metrics --case <caso>` genera `metricas.md`.
4. La persona las aprueba en G1. Cambiar una definición vence G1 y todo lo posterior.

Si faltan datos para una métrica (p. ej. NRR sin expansión), no la aproximes: dilo y déjala fuera de alcance.
