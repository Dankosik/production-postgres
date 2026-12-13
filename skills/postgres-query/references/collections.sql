CREATE TEMP TABLE packets(id int PRIMARY KEY, readings int[] NOT NULL);
INSERT INTO packets VALUES (1,'{}'),(2,'{NULL}'),(3,'{7,NULL,7,2}');

SELECT id, to_jsonb(readings) AS values_json FROM packets ORDER BY id;

SELECT p.id, coalesce(
    jsonb_agg(u.v ORDER BY u.ord) FILTER (WHERE u.ord IS NOT NULL),
    '[]'::jsonb
) AS values_json
FROM packets AS p
LEFT JOIN LATERAL unnest(p.readings) WITH ORDINALITY AS u(v,ord) ON true
GROUP BY p.id
ORDER BY p.id;
