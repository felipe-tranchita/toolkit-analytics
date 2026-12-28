-- Pregunta: ¿Cuál es la diferencia total?
-- Grano: una sola fila

WITH presupuesto AS (
  SELECT line, SUM(units) AS units, SUM(revenue_usd) AS revenue, SUM(cost_usd) AS cost
  FROM budget
  GROUP BY line
), ejecutado AS (
  SELECT line, SUM(units) AS units, SUM(revenue_usd) AS revenue, SUM(cost_usd) AS cost
  FROM actuals
  GROUP BY line
)
SELECT 'total' AS periodo, SUM(p.revenue) AS revenue_plan, SUM(e.revenue) AS revenue_real, SUM(e.revenue) - SUM(p.revenue) AS variance,
       1.0 * (SUM(e.revenue) - SUM(p.revenue)) / NULLIF(SUM(p.revenue), 0) AS variance_share,
       1.0 * (SUM(p.revenue) - SUM(p.cost)) / NULLIF(SUM(p.revenue), 0) AS margin_plan,
       1.0 * (SUM(e.revenue) - SUM(e.cost)) / NULLIF(SUM(e.revenue), 0) AS margin_real
FROM presupuesto AS p
JOIN ejecutado AS e ON e.line = p.line
