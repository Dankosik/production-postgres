SELECT o.id
FROM orders AS o
WHERE EXISTS (SELECT 1 FROM captured AS p WHERE p.order_id = o.id)
ORDER BY o.id;

SELECT o.id
FROM orders AS o
JOIN (SELECT DISTINCT order_id FROM captured) AS receipts ON receipts.order_id = o.id
ORDER BY o.id;
