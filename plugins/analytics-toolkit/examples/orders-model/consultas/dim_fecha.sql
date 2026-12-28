-- Pregunta: ¿Por qué periodos se puede agrupar la venta?
-- Grano: una fila por día con pedidos

SELECT DISTINCT order_date AS fecha,
       substr(order_date, 1, 7) AS mes,
       substr(order_date, 1, 4) || '-Q' || ((CAST(substr(order_date, 6, 2) AS INTEGER) + 2) / 3) AS trimestre
FROM orders
ORDER BY fecha
