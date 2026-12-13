-- Setup
CREATE TABLE stock (
    id int PRIMARY KEY,
    remaining int NOT NULL CHECK (remaining >= 0)
);
INSERT INTO stock VALUES (1, 1);
-- Admission
UPDATE stock
SET remaining = remaining - 1
WHERE id = 1 AND remaining > 0
RETURNING remaining;
