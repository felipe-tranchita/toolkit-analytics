-- Pregunta: ¿Dónde se pierde más en el embudo de cada canal?
-- Grano: una fila por canal
-- Nota: Embudo por canal, con las ventanas de activación y pago de metricas.json

WITH w AS (
  SELECT (SELECT value FROM params WHERE name = 'ventana_activacion_dias') AS act,
         (SELECT value FROM params WHERE name = 'ventana_pago_dias') AS pay
), f AS (
  SELECT channel,
         COUNT(*) AS leads,
         COUNT(signup_date) AS signups,
         SUM(CASE WHEN julianday(activated_date) - julianday(signup_date) <= w.act THEN 1 ELSE 0 END) AS activated,
         SUM(CASE WHEN julianday(paid_date) - julianday(signup_date) <= w.pay THEN 1 ELSE 0 END) AS paid
  FROM leads, w
  GROUP BY channel
)
SELECT channel, leads, signups, activated, paid,
       1.0 * signups / leads AS signup_rate,
       1.0 * activated / signups AS activation_rate,
       1.0 * paid / signups AS paid_rate,
       1.0 * paid / leads AS lead_to_paid
FROM f ORDER BY leads DESC
