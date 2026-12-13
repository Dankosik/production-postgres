-- Disposable PostgreSQL 18 fixture. Requires btree_gist.
CREATE EXTENSION btree_gist;
CREATE TABLE license_window (
    issuer int, span daterange,
    PRIMARY KEY (issuer, span WITHOUT OVERLAPS)
);
CREATE TABLE pass (
    id int PRIMARY KEY, issuer int NOT NULL, span daterange NOT NULL,
    FOREIGN KEY (issuer, PERIOD span) REFERENCES license_window (issuer, PERIOD span)
);
INSERT INTO license_window VALUES
    (1,'[2026-03-01,2026-04-01)'),(1,'[2026-04-01,2026-05-01)');
INSERT INTO pass VALUES (1,1,'[2026-03-15,2026-04-15)');
