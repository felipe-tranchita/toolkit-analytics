-- Pregunta: ¿Qué productos se venden y en qué categoría?
-- Grano: una fila por producto, más una fila para ventas sin ficha de producto

SELECT product_id AS producto_id, product_name AS producto, category AS categoria
FROM products
UNION ALL
SELECT 'sin_ficha', 'Sin ficha de producto', 'sin_dato'
ORDER BY producto_id
