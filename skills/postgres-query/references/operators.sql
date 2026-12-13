CREATE TABLE tile (
    id int PRIMARY KEY, tag text, flags int[], span int4range, network inet
);
INSERT INTO tile VALUES
    (1,'alpha','{1,7}','[1,3)','192.0.2.0/25'),
    (2,'beta','{7,9}','[3,7)','192.0.2.128/25'),
    (3,'alpha','{}','[8,9)','198.51.100.0/24');
CREATE INDEX tag_eq ON tile USING hash (tag);
CREATE INDEX has_flags ON tile USING gin (flags);
CREATE INDEX overlaps_span ON tile USING gist (span);
CREATE INDEX covers_address ON tile USING spgist (network inet_ops);
CREATE INDEX id_ranges ON tile USING brin (id);

SELECT array_agg(id ORDER BY id) FROM tile WHERE tag='alpha';
SELECT array_agg(id ORDER BY id) FROM tile WHERE flags @> ARRAY[7];
SELECT array_agg(id ORDER BY id) FROM tile WHERE span && int4range(3,8);
SELECT array_agg(id ORDER BY id) FROM tile WHERE network >>= inet '192.0.2.4';
SELECT array_agg(id ORDER BY id) FROM tile WHERE id BETWEEN 2 AND 3;
