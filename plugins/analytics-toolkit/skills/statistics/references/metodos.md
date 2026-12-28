# De la pregunta al método

Todos llevan `id`, `pregunta`, `type` y `query`. Aquí van los campos propios de cada uno.

| Pregunta | `type` | Campos | Cuidado |
|---|---|---|---|
| ¿Qué hay en los datos? | `describe` | `column` | Mira mediana y percentiles, no solo la media |
| ¿Dos tasas son distintas? | `proportions` | `group_column, groups:[base, comparación], success, total` | Diez o más casos por celda |
| ¿Dos promedios son distintos? | `means` | `group_column, groups, column` | Una fila por unidad, no por grupo |
| ¿Dos variables se mueven juntas? | `correlation` | `x, y` | Usa Spearman; no es causa |
| ¿Dónde se concentra? | `concentration` | `group_column, column, target` | No asumas 80/20 |
| ¿Cambió la tasa o cambió la mezcla? | `mix_effect` | `group_column, num0, den0, num1, den1` | Una fila por segmento, ambos periodos |
| ¿El ingreso cambió por precio, volumen o mezcla? | `price_volume_mix` | `group_column, units0, revenue0, units1, revenue1` | Una fila por producto |
