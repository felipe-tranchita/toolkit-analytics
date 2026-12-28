# De la pregunta al método

Todos llevan `id`, `pregunta`, `type` y `query`. Aquí van los campos propios. Un número puede señalar un parámetro
(`{"param": "meta"}`) o una celda (`{"query", "where", "column"}`): no lo copies a mano. `query` puede ser `detalle_<id>` de un
análisis anterior.

| Pregunta | `type` | Campos | Cuidado |
|---|---|---|---|
| ¿Qué hay en los datos? | `describe` | `column` | Mira mediana y percentiles, no solo la media |
| ¿Dos tasas son distintas? | `proportions` | `group_column, groups:[base, comparación], success, total` | Diez o más casos por celda |
| ¿Dos promedios son distintos? | `means` | `group_column, groups, column` | Una fila por unidad, no por grupo |
| ¿Dos variables se mueven juntas? | `correlation` | `x, y` | Usa Spearman; no es causa |
| ¿Dónde se concentra? | `concentration` | `group_column, column, target` | No asumas 80/20 |
| ¿Cambió la tasa o la mezcla? | `mix_effect` | `group_column, num0, den0, num1, den1` | Una fila por segmento, ambos periodos |
| ¿El ingreso cambió por precio, volumen o mezcla? | `price_volume_mix` | `group_column, units0, revenue0, units1, revenue1` | Una fila por producto |

**Con validación (`apto`).** Lee `modelos.md` antes de usarlos.

| Pregunta | `type` | Campos |
|---|---|---|
| ¿Funcionó el cambio? Hubo asignación al azar | `ab_test` | `group_column, groups, success, total, efecto_minimo, reparto` |
| ¿Funcionó el cambio? Hay grupo de control sin azar | `diff_in_diff` | `group_column, groups, unit, period, inicio, column` |
| ¿Qué factores se asocian? | `linear_regression`, `logistic_regression` | `x:[...], y` |
| ¿Qué grupos existen? | `kmeans` | `columns:[...], k, log:[...]` |
| ¿Qué pasará? | `forecast` | `time, column, horizonte, estacionalidad` |

**Reglas de cálculo, sin validación.** `rfm` (`recencia, frecuencia, valor`) agrupa clientes; `staffing` está en el skill `cs-ops`.
Para comparar opciones con dinero usa el caso de negocio (`problem-solving`), que incluye `sensibilidad`.
