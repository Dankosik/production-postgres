# Who keeps the promise?

A CHECK rejects false and admits unknown. Pair with NOT NULL for required inputs. A unique constraint normally permits multiple nulls. On supporting versions use NULLS NOT DISTINCT if missing keys must collide. Prefer a key, FK or exclusion for rules involving other rows. A lookup inside a CHECK can become false later and break restore.

Decide whether each relationship can disappear. Cascading a draft's components may match ownership. A receipt that outlives the source needs retained facts and a deliberate deletion rule. RESTRICT prevents deferring the check. Deferred NO ACTION can allow a repair before its check runs. Verify constraint timing at commit.

A valid status list does not prevent reopening a sealed record. Compare a conditional write with a restricted write interface, immutable event or trigger checking OLD and NEW. For a frozen fact cover update, delete and recreation. Verify actual grants, inherited rights and ownership. If only a function may write, close alternate paths and review execution identity and search path. Triggers must cover all relevant operations. A trigger reading a second row still needs a [concurrency argument](../../postgres-transaction/SKILL.md).

Walk insert, update, bulk load, repair and restore. Ordinary COPY FROM runs checks and triggers, with restrictions under RLS. A restore may install triggers after data or suppress them. Recheck invariants from restored data and ensure later enforcement is active. State which privileged operations remain trusted. Application validation helps feedback. It covers only the writers passing through it.

Try a wrong-owner reference and a legal sibling in the [campus fixture](integrity.sql). Also delete a referenced parent. Check the exact operation and server release before promising a SQLSTATE. PostgreSQL 18 changed a parent-side RESTRICT violation to 23001. Inserting a child with a missing parent still gives 23503. Verify the surviving parent and child in each case.
