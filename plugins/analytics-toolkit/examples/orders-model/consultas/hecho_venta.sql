-- Pregunta: ¿Cuánto se vendió, de qué producto y a qué versión de cliente?
-- Grano: una fila por línea de pedido

SELECT i.order_id || '-' || i.line AS venta_id,
       o.order_date AS fecha,
       c.customer_id || '-' || c.updated_date AS cliente_version,
       COALESCE(p.product_id, 'sin_ficha') AS producto_id,
       o.status AS estado,
       i.units AS unidades,
       i.amount_usd AS venta_usd
FROM order_items AS i
JOIN orders AS o ON o.order_id = i.order_id
JOIN customers AS c ON c.customer_id = o.customer_id
 AND c.updated_date = (SELECT MAX(v.updated_date) FROM customers AS v
                       WHERE v.customer_id = o.customer_id AND v.updated_date <= o.order_date)
LEFT JOIN products AS p ON p.product_id = i.product_id
ORDER BY venta_id
