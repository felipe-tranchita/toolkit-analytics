-- Pregunta: ¿Cómo cambió el servicio entre trimestres?
-- Grano: una fila por periodo

WITH tickets_periodo AS (
  SELECT CASE WHEN created_date < '2026-07-01' THEN 'abr-jun' ELSE 'jul-sep' END AS period, first_response_min, resolution_hours, reopened, csat
  FROM tickets
), ordenados AS (
  SELECT period, resolution_hours,
         ROW_NUMBER() OVER (PARTITION BY period ORDER BY resolution_hours) AS posicion,
         COUNT(*) OVER (PARTITION BY period) AS total
  FROM tickets_periodo
), medianas AS (
  SELECT period, AVG(resolution_hours) AS median_hours
  FROM ordenados
  WHERE posicion IN ((total + 1) / 2, (total + 2) / 2)
  GROUP BY period
)
SELECT t.period, COUNT(*) AS tickets,
       1.0 * SUM(CASE WHEN first_response_min <= (SELECT value FROM params WHERE name = 'sla_minutos') THEN 1 ELSE 0 END) / NULLIF(COUNT(t.first_response_min), 0) AS sla_rate,
       m.median_hours,
       1.0 * SUM(t.reopened) / NULLIF(COUNT(*), 0) AS reopen_rate,
       1.0 * SUM(CASE WHEN t.csat >= 4 THEN 1 ELSE 0 END) / NULLIF(COUNT(t.csat), 0) AS csat_rate,
       1.0 * COUNT(t.csat) / NULLIF(COUNT(*), 0) AS survey_rate
FROM tickets_periodo AS t
JOIN medianas AS m ON m.period = t.period
GROUP BY t.period, m.median_hours
ORDER BY t.period
