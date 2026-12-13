# Which event should a consumer observe?

Distinguish an attempted command, one affected row, a real value change and a committed business transition. Name the table or view actually targeted, row identity, operation, timing, level and effective role. Follow the write graph through other triggers and foreign keys.

| Timing and level | Observable behavior |
|---|---|
| BEFORE ROW | Can change NEW for insert or update. Return OLD for a normal delete. Returning null skips that row and later row triggers for it. Inspect the count and RETURNING seen by clients. |
| AFTER ROW | Sees the final row after preceding changes. The return is ignored. Still in the same transaction. An error can roll back the statement. |
| BEFORE or AFTER STATEMENT | Fires per matching command even when zero rows qualify. No individual OLD or NEW. Eligible AFTER triggers can inspect transition tables for set work. |
| INSTEAD OF ROW on a view | Owns the base changes. Return a suitable row to signal a handled operation and support RETURNING, or null to signal a skipped one. |
| Constraint trigger | AFTER ROW, possibly deferred. Its WHEN test is evaluated when the event occurs. Deferral alone cannot serialize competing writers. |

Use a no-argument function returning trigger for ordinary data triggers. OLD and NEW depend on the operation. Branch on TG_OP for shared functions. For TRUNCATE only statement triggers apply. DDL event triggers have a different database-wide scope and event_trigger return type. Check supported events and privileges separately.

## Check the less obvious paths

- UPDATE OF reacts to the target list. For actual transitions compare OLD and NEW with IS DISTINCT FROM, including nulls. Another BEFORE trigger can change an untargeted column. Triggers of the same kind for an event fire in name order. Make hidden sequencing explicit or remove it.
- INSERT ON CONFLICT DO UPDATE can run both insert and update trigger paths. Statement-level update triggers can fire even if the update branch changes no rows. [The price journal](changes.sql) uses transition tables and a key the writer cannot update. This diagnostic log trusts that writer with append rights. If keys can change, joining old and new sets by those keys loses the pairing. Consider AFTER ROW instead.
- Moving an updated row between partitions can appear as row DELETE and INSERT, while the parent sees an UPDATE statement. Test a direct write to a leaf too. Check cascades, COPY, restore and logical apply under the actual firing configuration. A guard based solely on trigger nesting depth can suppress a legitimate cascade.
- A trigger reading another row needs a [concurrency argument](../../postgres-transaction/references/race.md). Avoid recursion by proving a terminating change. Include writes to the same table, lock order and extra work on bulk operations. For an external effect store a durable handoff in the same transaction and let a [worker](../../postgres-jobs/references/ownership.md) deliver after commit.

Rehearse zero, one and several matches, a no-op, rollback and the relevant alternate entry point. Check both the base rows and what the consumer can observe.
