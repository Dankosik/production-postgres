-- Legacy
CREATE TABLE parcel(id int PRIMARY KEY, label text NOT NULL);
INSERT INTO parcel VALUES (1,'A'), (2,'B'), (3,'C');
-- Expand
BEGIN;
ALTER TABLE parcel ADD COLUMN display_label text;
CREATE FUNCTION sync_label() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    NEW.display_label := lower(NEW.label);
    RETURN NEW;
END
$$;
CREATE TRIGGER keep_label BEFORE INSERT OR UPDATE ON parcel
FOR EACH ROW EXECUTE FUNCTION sync_label();
COMMIT;
-- Batch
WITH batch AS (
    SELECT id FROM parcel
    WHERE display_label IS DISTINCT FROM lower(label)
    ORDER BY id LIMIT 2 FOR UPDATE
)
UPDATE parcel AS p SET display_label = lower(p.label)
FROM batch WHERE p.id = batch.id RETURNING p.id;
-- Require
ALTER TABLE parcel ADD CONSTRAINT present NOT NULL display_label NOT VALID;
-- Validate
ALTER TABLE parcel VALIDATE CONSTRAINT present;
-- Verify
SELECT count(*) FROM parcel WHERE display_label IS DISTINCT FROM lower(label);
