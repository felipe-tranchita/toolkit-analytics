---
name: metrics
description: Define métricas y KPI antes de calcularlos - fórmula, grano, unidad, dueño, umbral - y mantiene el diccionario. Úsalo cuando pidan definir CAC, LTV, conversión, churn, SLA o margen, elegir KPI, o cuando dos áreas midan distinto. No calcula resultados.
---

# metrics

Archivo: `metricas.json` (se aprueba en G1)

`dataset_note`, `fuentes`, `parametros` (ventanas, márgenes, metas), `dimensiones` y `metricas`, cada una con
`id, nombre, definicion, formula, grano, unidad, dueno, columns` (las columnas de las consultas que la contienen).

1. Por cada métrica pregunta solo lo que cambie el resultado: ventana, población, exclusiones, atribución, dueño.
2. Todo número elegido (margen, meta, tope) es un `parametro` visible, no un valor escondido en una consulta.
3. Pocas: las que cambian la decisión. Una columna pertenece a una sola métrica.
4. La persona las aprueba en G1. Cambiar una definición vence G1 y lo que sigue. `tk metrics` genera `metricas.md`.

**Uso recurrente.** En la ruta `bi` cada métrica añade: `sentido` (sube, baja o rango), `umbral` y quién lo acordó, `frecuencia`,
`fuente`, `contrapeso` (qué empeora si se fuerza esta métrica) y `tipo` (anticipa o confirma).

Si faltan datos para una métrica, no la aproximes: déjala fuera de alcance y dilo. Las de marketing, soporte y finanzas tienen
definiciones de partida en su skill de dominio.
