-- Pregunta: ¿Se mantienen los clientes de cada cohorte?
-- Grano: una fila por mes de pago
-- Nota: Retención de clientes por cohorte de mes de pago; NULL si la ventana no está completa

WITH c AS (
  SELECT substr(paid_date, 1, 7) AS cohort, paid_date, churned_date
  FROM leads
  WHERE paid_date IS NOT NULL
    AND julianday(paid_date) - julianday(signup_date) <= (SELECT value FROM params WHERE name = 'ventana_pago_dias')
)
SELECT cohort, COUNT(*) AS customers,
  CASE WHEN date(MAX(paid_date), '+30 days') <= '2026-11-30' THEN
    AVG(CASE WHEN churned_date IS NULL OR julianday(churned_date) - julianday(paid_date) > 30 THEN 1.0 ELSE 0 END) END AS retention_m1,
  CASE WHEN date(MAX(paid_date), '+60 days') <= '2026-11-30' THEN
    AVG(CASE WHEN churned_date IS NULL OR julianday(churned_date) - julianday(paid_date) > 60 THEN 1.0 ELSE 0 END) END AS retention_m2,
  CASE WHEN date(MAX(paid_date), '+90 days') <= '2026-11-30' THEN
    AVG(CASE WHEN churned_date IS NULL OR julianday(churned_date) - julianday(paid_date) > 90 THEN 1.0 ELSE 0 END) END AS retention_m3
FROM c GROUP BY cohort ORDER BY cohort
