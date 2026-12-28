-- Pregunta: ¿El cumplimiento de Facturación cambió más de lo esperable por azar?
-- Grano: una fila por periodo, solo Facturación

SELECT CASE WHEN created_date < '2026-07-01' THEN 'abr-jun' ELSE 'jul-sep' END AS period, COUNT(first_response_min) AS answered, SUM(CASE WHEN first_response_min <= (SELECT value FROM params WHERE name = 'sla_minutos') THEN 1 ELSE 0 END) AS within_sla
FROM tickets
WHERE team_id = 'facturacion'
GROUP BY period
ORDER BY period
