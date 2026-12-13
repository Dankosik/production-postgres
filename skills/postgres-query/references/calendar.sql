WITH days(d) AS (VALUES (date '2024-03-10'),(date '2024-11-03')),
bounds AS (
    SELECT d, d::timestamp AT TIME ZONE 'America/New_York' AS starts_at,
           (d+1)::timestamp AT TIME ZONE 'America/New_York' AS ends_at
    FROM days
)
SELECT d, extract(epoch FROM ends_at-starts_at)::int / 3600 AS hours,
       (starts_at+interval '24 hours' = ends_at) AS fixed_length_works
FROM bounds ORDER BY d;
