-- Pregunta: ¿El problema es del canal?
-- Grano: una fila por canal, tercer trimestre

SELECT channel, COUNT(*) AS tickets, 1.0 * SUM(CASE WHEN first_response_min <= (SELECT value FROM params WHERE name = 'sla_minutos') THEN 1 ELSE 0 END) / NULLIF(COUNT(first_response_min), 0) AS sla_rate
FROM tickets
WHERE created_date >= '2026-07-01'
GROUP BY channel
ORDER BY sla_rate DESC
