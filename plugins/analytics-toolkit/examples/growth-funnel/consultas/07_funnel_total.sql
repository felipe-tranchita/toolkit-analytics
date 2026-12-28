-- Pregunta: ¿En qué etapa se pierden más leads en total?
-- Grano: una sola fila

SELECT COUNT(*) AS leads,
       COUNT(signup_date) AS signups,
       SUM(CASE WHEN julianday(activated_date) - julianday(signup_date)
                 <= (SELECT value FROM params WHERE name = 'ventana_activacion_dias') THEN 1 ELSE 0 END) AS activated,
       SUM(CASE WHEN julianday(paid_date) - julianday(signup_date)
                 <= (SELECT value FROM params WHERE name = 'ventana_pago_dias') THEN 1 ELSE 0 END) AS paid
FROM leads
