-- Pregunta: ¿Cuánto cuesta y cuánto devuelve cada canal?
-- Grano: una fila por canal
-- Nota: CAC, ARPA, churn, LTV y payback por canal

WITH p AS (
  SELECT (SELECT value FROM params WHERE name = 'margen_bruto') AS margin,
         (SELECT value FROM params WHERE name = 'tope_ltv_meses') AS cap,
         (SELECT value FROM params WHERE name = 'ventana_pago_dias') AS pay
), c AS (
  SELECT channel, COUNT(*) AS new_customers, AVG(mrr_usd) AS arpa,
         SUM(CASE WHEN churned_date IS NOT NULL THEN 1 ELSE 0 END) AS churned,
         SUM((julianday(COALESCE(churned_date, '2026-11-30')) - julianday(paid_date)) / 30.0) AS customer_months
  FROM leads, p
  WHERE paid_date IS NOT NULL AND julianday(paid_date) - julianday(signup_date) <= p.pay
  GROUP BY channel
), s AS (
  SELECT channel, SUM(spend_usd) AS spend FROM spend GROUP BY channel
), u AS (
  SELECT c.channel, s.spend, c.new_customers, 1.0 * s.spend / c.new_customers AS cac, c.arpa,
         c.churned / c.customer_months AS monthly_churn
  FROM c JOIN s ON s.channel = c.channel
)
SELECT channel, spend, new_customers, cac, arpa, monthly_churn,
       arpa * margin * MIN(COALESCE(1.0 / NULLIF(monthly_churn, 0), cap), cap) AS ltv,
       cac / (arpa * margin) AS payback_months,
       arpa * margin * MIN(COALESCE(1.0 / NULLIF(monthly_churn, 0), cap), cap) / cac AS ltv_cac
FROM u, p ORDER BY ltv_cac DESC
