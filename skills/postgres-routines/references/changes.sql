CREATE TABLE tariff(id int PRIMARY KEY, cents int);
CREATE TABLE tariff_change(id int, before_cents int, after_cents int);
CREATE TABLE update_batch(rows_seen int NOT NULL);

-- The writer interface can update cents only. The pairing assumes a stable id.
CREATE FUNCTION log_price_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO update_batch SELECT count(*) FROM after_rows;
    INSERT INTO tariff_change
    SELECT b.id, b.cents, a.cents
    FROM before_rows AS b JOIN after_rows AS a USING (id)
    WHERE b.cents IS DISTINCT FROM a.cents;
    RETURN NULL;
END;
$$;

CREATE TRIGGER price_change AFTER UPDATE ON tariff
REFERENCING OLD TABLE AS before_rows NEW TABLE AS after_rows
FOR EACH STATEMENT EXECUTE FUNCTION log_price_change();
INSERT INTO tariff VALUES (1,10),(2,NULL),(3,30);
CREATE ROLE tariff_writer LOGIN;
GRANT SELECT, INSERT, UPDATE (cents) ON tariff TO tariff_writer;
-- Invoker rights. This diagnostic log is not a tamper-proof audit trail.
GRANT INSERT ON update_batch, tariff_change TO tariff_writer;
