WITH lines_by_order AS (
    SELECT order_id, sum(amount) AS items
    FROM line GROUP BY order_id
), receipts_by_order AS (
    SELECT order_id, sum(amount) AS paid
    FROM captured GROUP BY order_id
)
SELECT o.id, coalesce(l.items, 0) AS items, coalesce(r.paid, 0) AS paid
FROM orders AS o
LEFT JOIN lines_by_order AS l ON l.order_id = o.id
LEFT JOIN receipts_by_order AS r ON r.order_id = o.id
ORDER BY o.id;
