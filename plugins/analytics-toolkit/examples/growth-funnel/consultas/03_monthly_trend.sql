-- Pregunta: ¿Qué canal cambió su activación y cuándo?
-- Grano: una fila por mes y canal
-- Nota: Activación mensual por canal (mes de creación del lead)

SELECT substr(created_date, 1, 7) AS month, channel,
       COUNT(*) AS leads,
       COUNT(signup_date) AS signups,
       SUM(CASE WHEN julianday(activated_date) - julianday(signup_date)
                 <= (SELECT value FROM params WHERE name = 'ventana_activacion_dias') THEN 1 ELSE 0 END) AS activated,
       1.0 * SUM(CASE WHEN julianday(activated_date) - julianday(signup_date)
                 <= (SELECT value FROM params WHERE name = 'ventana_activacion_dias') THEN 1 ELSE 0 END)
           / NULLIF(COUNT(signup_date), 0) AS activation_rate
FROM leads GROUP BY 1, 2 ORDER BY 1, 2
