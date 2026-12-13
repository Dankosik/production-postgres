-- Synthetic time is an argument so the fixture never sleeps.
CREATE TABLE task (
    id int PRIMARY KEY,
    work_key text NOT NULL UNIQUE,
    due_at timestamptz NOT NULL,
    generation bigint NOT NULL DEFAULT 0,
    claim_id text UNIQUE,
    lease_until timestamptz,
    finished_at timestamptz
);
INSERT INTO task(id,work_key,due_at) VALUES
    (1,'report-1','2026-01-01 00:00Z'),(2,'report-2','2026-01-01 00:00Z');

CREATE FUNCTION claim_task(p_claim text, p_now timestamptz)
RETURNS TABLE(task_id int, attempt bigint) LANGUAGE sql VOLATILE STRICT AS $$
    WITH candidate AS (
        SELECT id FROM task
        WHERE finished_at IS NULL AND due_at <= p_now
          AND (lease_until IS NULL OR lease_until <= p_now)
        ORDER BY due_at,id LIMIT 1 FOR UPDATE SKIP LOCKED
    )
    UPDATE task AS t
    SET generation = t.generation + 1, claim_id = p_claim,
        lease_until = p_now + interval '1 minute'
    FROM candidate AS c WHERE t.id = c.id
    RETURNING t.id,t.generation
$$;

CREATE FUNCTION complete_task(p_id int, p_claim text, p_attempt bigint, p_now timestamptz)
RETURNS SETOF int LANGUAGE sql VOLATILE AS $$
    UPDATE task SET finished_at=p_now,lease_until=NULL
    WHERE id=p_id AND claim_id=p_claim AND generation=p_attempt AND finished_at IS NULL
      AND lease_until > p_now
    RETURNING id
$$;
