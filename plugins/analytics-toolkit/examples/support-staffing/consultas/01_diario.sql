-- Pregunta: ¿Cuántas llamadas llegan cada día?
-- Grano: una fila por día

SELECT call_date, SUM(calls) AS calls
FROM calls
GROUP BY call_date
ORDER BY call_date
