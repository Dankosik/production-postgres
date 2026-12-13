CREATE TABLE adjustment (
    batch int, kind text, amount int NOT NULL,
    PRIMARY KEY (batch, kind),
    CONSTRAINT positive_amount CHECK (amount > 0)
);

CREATE FUNCTION post_adjustment(p_batch int, p_base int, p_extra int)
RETURNS text LANGUAGE plpgsql AS $$
DECLARE
    failed_rule text;
BEGIN
    INSERT INTO adjustment VALUES (p_batch,'base',p_base);
    BEGIN
        INSERT INTO adjustment VALUES (p_batch,'extra',p_extra);
    EXCEPTION WHEN check_violation THEN
        GET STACKED DIAGNOSTICS failed_rule = CONSTRAINT_NAME;
        IF failed_rule IS DISTINCT FROM 'positive_amount' THEN
            RAISE;
        END IF;
        RETURN 'skipped';
    END;
    RETURN 'accepted';
END;
$$;
