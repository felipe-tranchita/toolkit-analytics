-- Pregunta: ¿Desde cuándo cambia el cumplimiento de cada equipo?
-- Grano: una fila por mes y equipo

SELECT substr(created_date, 1, 7) AS month, e.team_name AS team, COUNT(*) AS tickets,
       1.0 * SUM(CASE WHEN first_response_min <= (SELECT value FROM params WHERE name = 'sla_minutos') THEN 1 ELSE 0 END) / NULLIF(COUNT(first_response_min), 0) AS sla_rate
FROM tickets AS t
JOIN teams AS e ON e.team_id = t.team_id
GROUP BY month, team
ORDER BY month, team
