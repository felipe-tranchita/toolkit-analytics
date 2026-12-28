-- Pregunta: ¿Cómo se reparte el día por hora?
-- Grano: una fila por hora, últimas ocho semanas

WITH recientes AS (
  SELECT hour, calls, handle_seconds
  FROM calls
  WHERE call_date >= (SELECT date(MAX(call_date), '-55 days') FROM calls)
)
SELECT hour, SUM(calls) AS calls,
       1.0 * SUM(calls) / NULLIF((SELECT SUM(calls) FROM recientes), 0) AS hour_share
FROM recientes
GROUP BY hour
ORDER BY hour
