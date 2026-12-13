-- Final line amounts and gross captured payments in one currency.
CREATE TABLE orders (id integer PRIMARY KEY);
CREATE TABLE line (
    id integer PRIMARY KEY,
    order_id integer NOT NULL REFERENCES orders,
    amount integer NOT NULL
);
CREATE TABLE payment (
    id integer PRIMARY KEY,
    order_id integer NOT NULL REFERENCES orders,
    amount integer NOT NULL,
    state text NOT NULL CHECK (state IN ('captured', 'void', 'refund'))
);
INSERT INTO orders VALUES (1), (2), (3);
INSERT INTO line VALUES (1,1,30), (2,1,40), (3,1,50), (4,2,70);
INSERT INTO payment VALUES (1,1,50,'captured'), (2,1,50,'captured'),
                           (3,1,20,'refund'), (4,3,90,'void');
CREATE VIEW captured AS
SELECT id, order_id, amount FROM payment WHERE state = 'captured';
