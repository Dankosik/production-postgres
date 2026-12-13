CREATE TABLE meter (id int PRIMARY KEY, ticks int NOT NULL);
INSERT INTO meter VALUES (1,0),(2,0);

CREATE FUNCTION tick_all() RETURNS int LANGUAGE sql VOLATILE AS $$
    UPDATE meter SET ticks = ticks + 1 RETURNING id
$$;

CREATE FUNCTION try_reset() RETURNS text LANGUAGE plpgsql AS $$
DECLARE
    changed int;
    phase text := 'start';
BEGIN
    BEGIN
        phase := 'reset';
        UPDATE meter SET ticks = 0 RETURNING id INTO changed;
    EXCEPTION WHEN too_many_rows THEN
        RETURN phase || '/' || SQLSTATE;
    END;
    RETURN 'one or fewer';
END;
$$;
