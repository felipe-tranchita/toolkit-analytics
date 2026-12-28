-- Pregunta: ¿La diferencia es de un mes o constante?
-- Grano: una fila por mes

SELECT p.month, 1.0 * (SUM(a.revenue_usd) - SUM(p.revenue_usd)) / NULLIF(SUM(p.revenue_usd), 0) AS variance_share
FROM budget AS p
JOIN actuals AS a ON a.month = p.month AND a.line = p.line
GROUP BY p.month
ORDER BY p.month
