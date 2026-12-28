-- Pregunta: ¿Qué línea se aparta del presupuesto?
-- Grano: una fila por línea de negocio

WITH presupuesto AS (
  SELECT line, SUM(units) AS units, SUM(revenue_usd) AS revenue, SUM(cost_usd) AS cost
  FROM budget
  GROUP BY line
), ejecutado AS (
  SELECT line, SUM(units) AS units, SUM(revenue_usd) AS revenue, SUM(cost_usd) AS cost
  FROM actuals
  GROUP BY line
)
SELECT p.line, p.units AS units_plan, e.units AS units_real, p.revenue AS revenue_plan, e.revenue AS revenue_real,
       e.revenue - p.revenue AS variance, 1.0 * (e.revenue - p.revenue) / NULLIF(p.revenue, 0) AS variance_share,
       1.0 * (p.revenue - p.cost) / NULLIF(p.revenue, 0) AS margin_plan, 1.0 * (e.revenue - e.cost) / NULLIF(e.revenue, 0) AS margin_real
FROM presupuesto AS p
JOIN ejecutado AS e ON e.line = p.line
ORDER BY variance
