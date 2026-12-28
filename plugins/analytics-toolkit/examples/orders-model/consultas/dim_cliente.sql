-- Pregunta: ¿Qué segmento y ciudad tenía cada cliente en cada momento?
-- Grano: una fila por versión de cliente

SELECT customer_id || '-' || updated_date AS cliente_version,
       customer_id AS cliente_id,
       city AS ciudad,
       segment AS segmento,
       updated_date AS valido_desde,
       COALESCE(LEAD(updated_date) OVER (PARTITION BY customer_id ORDER BY updated_date), '9999-12-31') AS valido_hasta
FROM customers
ORDER BY cliente_version
