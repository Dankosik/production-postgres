CREATE TABLE balance (account int PRIMARY KEY, units int NOT NULL CHECK (units >= 0));
INSERT INTO balance VALUES (1,100),(2,100);
-- Transfer
BEGIN;
UPDATE balance SET units=units-10 WHERE account=1 RETURNING units;
UPDATE balance SET units=units+10 WHERE account=2 RETURNING units;
COMMIT;
