---
name: dashboard
description: Genera un tablero HTML autocontenido desde resultados aprobados, con compuertas, definiciones y trazabilidad. Úsalo cuando pidan un tablero, reporte visual o entregable de un caso.
---

# dashboard

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" render --case <caso>` escribe `entregables/tablero.html`.
Exige G1, G2 y G3 vigentes; si falta una, no la saltes: pide la aprobación. Los «no lo sé» de la entrevista aparecen
como supuestos por confirmar.

El texto sale de `hallazgos.json`:
`titulo, canal_destacado, resumen, evidencia, hallazgos[{id,titulo,texto,evidencia,confianza,limitacion}],
recomendaciones[{texto,evidencia}], supuestos[], limitaciones[]`.
Las cifras van como `{marcador}` con `evidencia.marcador = {query, where, column, format}` (o `{param, format}`).
Formatos: `int, num, pct, pp, usd, months, ratio, pvalue, text`.

El renderizador actual es para casos de embudo: usa las consultas `01_funnel_by_channel`, `02_unit_economics`,
`03_monthly_trend`, `04_cohorts` y `06_totals` con las columnas del ejemplo. Para otra forma de datos, dilo y
acuerda si se construye el tablero a mano citando los resultados.
