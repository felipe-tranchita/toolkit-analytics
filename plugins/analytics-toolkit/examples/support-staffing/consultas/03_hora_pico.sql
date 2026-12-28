-- Pregunta: ¿Qué parte del día y qué duración tiene la hora de mayor carga?
-- Grano: una sola fila, últimas ocho semanas

WITH por_hora AS (
  SELECT hour, SUM(calls) AS calls, 1.0 * SUM(calls * handle_seconds) / NULLIF(SUM(calls), 0) AS handle_seconds
  FROM calls
  WHERE call_date >= (SELECT date(MAX(call_date), '-55 days') FROM calls)
  GROUP BY hour
)
SELECT 'pico' AS periodo, hour, 1.0 * calls / NULLIF((SELECT SUM(calls) FROM por_hora), 0) AS hour_share, handle_seconds
FROM por_hora
ORDER BY calls DESC
LIMIT 1
