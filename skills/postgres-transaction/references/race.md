# What stops both writers?

At Read Committed two clients can both read a remaining quantity of one. If each later assigns its computed zero, both can report success. Locking the write alone did not arbitrate admission. In the [stock example](stock.sql) the condition and decrement share a single UPDATE. A competing updater waits and rechecks the condition against a committed replacement. One returned row means a provisional win. No returned row means no admission.

For the last seat use a unique seat identity if it expresses the rule directly. Locking an empty result locks no future seat. For a cross-row budget compare a single guarded counter, a common parent locked by every writer before a fresh Read Committed check, or Serializable transactions with whole-operation retry. Include imports, deletes and transfers. Revisit the snapshot after any wait. A lock on an unchanged parent cannot refresh a Repeatable Read snapshot.

Repeatable Read fixes a snapshot at the first qualifying statement. Two doctors can each observe two on call and update different rows leaving none. Serializable can abort an incompatible history when all relevant participants follow that protocol. For multi-object writes acquire resources in one order across paths. Deadlock victims are not predetermined. SKIP LOCKED is useful when a queue tolerates omission, hazardous for a complete inventory.

## Rehearse the failure

Use separate connections and explicit barriers in an authorized test instance. Establish both initial observations. Keep A's write uncommitted. Dispatch B's conflicting operation. Observe its blocking edge if expected, then commit A and collect B's result. Repeat with A aborting when that changes the outcome. Bound waits and clean up both transactions. Check return values, errors and committed state from a third view. A sleep cannot prove the order. Remove the decisive guard in a disposable copy to see which observation catches the mistake.
