-- Disposable demonstration of a partial commit. Use a fresh name per trial.
CREATE TABLE progress_event(run_name text, phase int CHECK (phase > 0),
                            PRIMARY KEY (run_name, phase));
CREATE PROCEDURE record_phases(p_run text, p_last int)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO progress_event VALUES (p_run, 1);
    COMMIT;
    INSERT INTO progress_event VALUES (p_run, p_last);
END;
$$;
