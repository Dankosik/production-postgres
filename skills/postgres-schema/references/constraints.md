# Which pair must be impossible, and when?

Test one admitted pair, one conflicting pair and the state after the expected failure. A declaration and its backing index have different jobs. Inspect the constraint's columns, predicate, deferrability, validation, enforcement and dependencies as well as index validity.

- A primary key gives one mandatory identity. A unique constraint can supply another candidate key. Both normally provide their own B-tree. A unique partial index can enforce one active subscription per account. A foreign key cannot use that subset as a general identity. Decide how inactive rows and nulls should behave.
- An ordinary FK needs an eligible nondeferrable key or matching nonpartial unique index. It does not automatically index the referencing side. Budget parent checks and updates. With a composite reference MATCH SIMPLE exempts a row if any component is null. MATCH FULL requires all or none to be null. Make every component mandatory if absence is illegal.
- For a swap, nondeferrable uniqueness can fail as each row changes. A deferrable unique constraint checked at statement end or deferred to transaction end can admit the intended operation. SET CONSTRAINTS ... IMMEDIATE checks outstanding changes retroactively. A deferrable constraint cannot arbitrate ON CONFLICT. CHECK and NOT NULL cannot be deferred. [Validating old rows](../../postgres-migration/references/ddl.md) is a different decision.
- For a pairwise conflict beyond equality compare EXCLUDE using the actual operators. A null comparison can escape the conflict. Make inputs mandatory when needed. For partitioned keys check whether the partition key can be included without weakening the business rule. Unique within a month may be wrong for an all-time reference.

## Time is part of the key

On PostgreSQL 18, WITHOUT OVERLAPS on the last range or multirange of a primary or unique key excludes overlap for equal preceding keys. Empty periods are rejected. A PERIOD foreign key requires coverage of the entire referencing period by matching parent periods together. The endpoint convention determines whether adjacent periods meet. Check GiST operator classes and supported referential actions.

In [the coverage fixture](periods.sql) a pass spans two adjacent licenses. Neither alone covers it. Try removing one, introducing a gap or adding an overlap. On older versions exclusion can express non-overlap. Proving combined coverage needs a separate design, including concurrency. Confirm extension availability and authority before proposing it.
