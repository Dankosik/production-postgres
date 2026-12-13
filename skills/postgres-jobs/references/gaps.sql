-- One calendar, one immutable database-only close per completed day.
CREATE TABLE closed_day(day date PRIMARY KEY);
INSERT INTO closed_day VALUES (date '2026-03-07'),(date '2026-03-09');
-- Reconcile
WITH due AS (
    SELECT date '2026-03-07' + i AS day FROM generate_series(0,2) AS g(i)
)
INSERT INTO closed_day(day)
SELECT d.day FROM due d
WHERE NOT EXISTS (SELECT FROM closed_day c WHERE c.day = d.day)
ORDER BY d.day LIMIT 2
ON CONFLICT(day) DO NOTHING RETURNING day;
