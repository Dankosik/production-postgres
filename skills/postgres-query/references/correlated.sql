SELECT o.id, coalesce(l.items, 0) AS items, coalesce(r.paid, 0) AS paid
FROM orders AS o
CROSS JOIN LATERAL (
    SELECT sum(amount) AS items FROM line WHERE order_id = o.id
) AS l
CROSS JOIN LATERAL (
    SELECT sum(amount) AS paid FROM captured WHERE order_id = o.id
) AS r
ORDER BY o.id;
