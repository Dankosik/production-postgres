-- Disposable fixture. A workshop number is unique within a campus.
CREATE TABLE workshop (
    campus integer NOT NULL,
    number integer NOT NULL,
    PRIMARY KEY (campus, number)
);
CREATE TABLE enrollment (
    campus integer NOT NULL,
    learner integer NOT NULL,
    workshop_no integer NOT NULL,
    PRIMARY KEY (campus, learner),
    CONSTRAINT own_workshop FOREIGN KEY (campus, workshop_no)
        REFERENCES workshop (campus, number) ON DELETE RESTRICT
);
INSERT INTO workshop VALUES (1, 7), (2, 8);
INSERT INTO enrollment VALUES (1, 40, 7), (2, 40, 8);
