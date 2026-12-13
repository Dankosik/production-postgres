BEGIN;
DECLARE readings NO SCROLL CURSOR FOR
    SELECT n FROM generate_series(1,4) AS g(n) ORDER BY n;
FETCH NEXT FROM readings;
SAVEPOINT chunk;
FETCH NEXT FROM readings;
ROLLBACK TO chunk;
FETCH NEXT FROM readings;
MOVE FORWARD 1 FROM readings;
FETCH NEXT FROM readings;
CLOSE readings;
COMMIT;
