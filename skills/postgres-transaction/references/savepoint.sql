BEGIN;
CREATE TEMP TABLE draft (entry int PRIMARY KEY, amount int CHECK (amount > 0));
INSERT INTO draft VALUES (1, 25);
SAVEPOINT optional_entry;
INSERT INTO draft VALUES (2, 15);
ROLLBACK TO optional_entry;
RELEASE optional_entry;
COMMIT;
TABLE draft;
