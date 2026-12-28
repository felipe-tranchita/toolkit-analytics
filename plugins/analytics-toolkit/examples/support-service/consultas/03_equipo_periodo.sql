-- Pregunta: ¿Qué equipo explica el cambio y con qué volumen?
-- Grano: una fila por equipo y periodo

SELECT e.team_name AS team, CASE WHEN created_date < '2026-07-01' THEN 'abr-jun' ELSE 'jul-sep' END AS period, e.agents, COUNT(*) AS tickets,
       1.0 * COUNT(*) / NULLIF(COUNT(DISTINCT created_date), 0) AS tickets_day,
       COUNT(first_response_min) AS answered, SUM(CASE WHEN first_response_min <= (SELECT value FROM params WHERE name = 'sla_minutos') THEN 1 ELSE 0 END) AS within_sla,
       1.0 * SUM(CASE WHEN first_response_min <= (SELECT value FROM params WHERE name = 'sla_minutos') THEN 1 ELSE 0 END) / NULLIF(COUNT(first_response_min), 0) AS sla_rate
FROM tickets AS t
JOIN teams AS e ON e.team_id = t.team_id
GROUP BY team, period, e.agents
ORDER BY team, period
