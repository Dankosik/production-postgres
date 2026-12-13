# Which unit is still open?

Trace the actual connection from checkout to release. Check driver autocommit, implicit BEGIN, statement grouping, isolation setting and pool mode. In ordinary autocommit a successful standalone statement commits before the next request. Multiple statements in one simple-query message can share an implicit transaction. An application transaction must keep its connection. Set transaction characteristics before the first relevant read or write.

## Partial failure

A statement error normally aborts an explicit transaction. More SQL can produce 25P02 and obscure the original error. Retain the first SQLSTATE, affected constraint and intended effect. Roll back before reuse. A COMMIT command sent to an aborted transaction can report ROLLBACK. Deferred checks can fail at commit even after successful RETURNING.

If the contract allows rejecting one input while preserving earlier work, place SAVEPOINT before that input. On a recognized local error, ROLLBACK TO it, then RELEASE when done. An unexpected error should reach the owner of the enclosing transaction. RELEASE merges the work into its parent. A later outer rollback still discards it. A second BEGIN is no independent nested transaction. For exception blocks and procedure commits see [PL/pgSQL](../../postgres-routines/references/plpgsql.md).

[One transfer and a rejected adjustment](savepoint.sql) uses a deliberately abandoned change. Try an actual check violation too. Verify that only the preceding accepted work can commit. A savepoint cannot restore a [cursor position](../../postgres-query/references/cursors.md), reclaim a sequence value, recall an external message or safely restart a serialization failure inside the same snapshot.

## Waiting or giving up

- For optimistic concurrency update by key and expected version. Check the returned identity, resolve no match and publish only after commit. For a hot decision compare taking a row lock before computing the change.
- FOR UPDATE excludes competing updates and locking reads of that row. FOR NO KEY UPDATE can coexist with KEY SHARE. FOR SHARE excludes writers while allowing other shared readers. KEY SHARE protects referenced key stability while allowing many ordinary updates. Check all resources acquired by foreign keys and triggers.
- Row and table locks normally last to transaction end. Rolling back a savepoint releases locks first acquired after it. Transaction advisory locks follow transaction ownership. Session advisory locks can outlive rollback and a pool lease. Define a shared lock namespace and ordering for every participant before relying on one.
- NOWAIT makes a conflicting row lock fail promptly. SKIP LOCKED permits omission. Neither eliminates needed table locks. Bound lock waits separately from statement duration and the overall caller deadline. Account for idle transactions between fetches, cancellation cleanup and [ambiguous completion](outcomes.md).
