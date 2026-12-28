-- Pregunta: ¿Cuáles son los totales del embudo?
-- Grano: una sola fila
-- Nota: Totales del periodo

WITH p AS (SELECT (SELECT value FROM params WHERE name = 'ventana_pago_dias') AS pay),
t AS (
  SELECT COUNT(*) AS leads, COUNT(signup_date) AS signups,
         SUM(CASE WHEN julianday(paid_date) - julianday(signup_date) <= p.pay THEN 1 ELSE 0 END) AS paid,
         SUM(CASE WHEN julianday(paid_date) - julianday(signup_date) <= p.pay THEN mrr_usd ELSE 0 END) AS mrr
  FROM leads, p
), s AS (SELECT SUM(spend_usd) AS spend FROM spend)
SELECT leads, signups, paid, mrr, spend, 1.0 * paid / signups AS paid_rate, 1.0 * spend / paid AS cac
FROM t, s
