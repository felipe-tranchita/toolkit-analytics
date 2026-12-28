-- Pregunta: ¿Qué cambió en social pago con la campaña de alcance amplio?
-- Grano: una fila por periodo
-- Nota: paid_social antes y durante la campaña de alcance amplio

WITH p AS (
  SELECT (SELECT value FROM params WHERE name = 'ventana_activacion_dias') AS act,
         (SELECT value FROM params WHERE name = 'ventana_pago_dias') AS pay
), l AS (
  SELECT CASE WHEN created_date < '2026-07-01' THEN 'ene-jun' ELSE 'jul-sep' END AS period,
         COUNT(*) AS leads,
         COUNT(signup_date) AS signups,
         SUM(CASE WHEN julianday(activated_date) - julianday(signup_date) <= p.act THEN 1 ELSE 0 END) AS activated,
         SUM(CASE WHEN julianday(paid_date) - julianday(signup_date) <= p.pay THEN 1 ELSE 0 END) AS new_customers
  FROM leads, p WHERE channel = 'paid_social' GROUP BY 1
), s AS (
  SELECT CASE WHEN month < '2026-07' THEN 'ene-jun' ELSE 'jul-sep' END AS period,
         SUM(spend_usd) AS spend, COUNT(*) AS months
  FROM spend WHERE channel = 'paid_social' GROUP BY 1
)
SELECT l.period, leads, signups, activated, new_customers, spend,
       1.0 * activated / signups AS activation_rate,
       1.0 * spend / new_customers AS cac,
       1.0 * spend / months AS spend_per_month,
       1.0 * new_customers / months AS customers_per_month
FROM l JOIN s ON s.period = l.period ORDER BY l.period
