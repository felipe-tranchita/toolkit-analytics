---
name: statistics
description: Estadística básica con supuestos explícitos - descriptiva, comparación de proporciones o medias y lectura de pruebas A/B. Úsalo cuando pregunten si una diferencia es real o significativa.
---

# statistics

Declara en `analisis.json` cada análisis sobre un resultado de consulta:
- `proportions`: `{id, type, query, group_column, groups:[base, comparación], success, total}` (prueba z e IC 95 %).
- `means`: `{id, type, query, group_column, groups, column}` (permutación; una fila por unidad).
- `describe`: `{id, type, query, column}`.

Ejecuta `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" stats --case <caso>`; queda en `resultados/estadistica.json`.

Al interpretar: reporta tamaño del efecto e intervalo, no solo el p; avisa si `supuestos_ok` es falso o la muestra
es pequeña; con muchas comparaciones, dilo; sin asignación aleatoria no hay causa. No cubre aún series de tiempo,
regresión ni diseño de experimentos (fase 2).
