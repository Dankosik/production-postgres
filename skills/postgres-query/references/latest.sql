SELECT order_id, id
FROM (
    SELECT order_id, id,
           row_number() OVER (PARTITION BY order_id ORDER BY id DESC) AS position
    FROM captured
) AS numbered
WHERE position = 1
ORDER BY order_id;

SELECT DISTINCT ON (order_id) order_id, id
FROM captured
ORDER BY order_id, id DESC;
