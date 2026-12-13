# Who owns each value during the overlap?

Inventory explicit and positional inserts, SELECT *, cached row shapes, views, function bodies, replication consumers and background workers. Column addition can break a positional decoder. A legacy writer may keep changing the old field after a new client reads the new one.

**Expand.** Preserve the old write interface and choose one authoritative value. Compare deriving on read, a compatible default for a constant, an updated writer fleet or temporary synchronization at the database boundary. A default alone cannot keep a changing source in sync. Ensure every old and new write maintains the target before relying on it. If two versions can change different representations define precedence or stop the cutover. Test both directions.

**Finish under sustained writes.** Once every new write maintains the target, define a finite set of historical work. For a stable ordered key, persist the current high bound and scan only through it. Start without assuming a minimum. An empty initial set is already complete. Advance by the last key examined even on a page needing no changes. Another option is a shrinking set of violations that writers cannot replenish. Explain why new arrivals, key moves and delayed commits cannot leave gaps or keep the worker chasing new rows forever.

**Fill.** Use short committed batches with a time and resource budget. Compute from current state under the appropriate lock or recheck the expected version on write. Avoid overwriting a concurrent correction with an old selection. Revisit skipped work and reconcile the entire invariant, including non-null stale values. Commit progress with work or make replay safe. Pause on measured lock, latency, disk, WAL or replica thresholds agreed with operations.

**Switch.** Prove compatibility with old data, a new write, an old update to an already processed row and a restart. Validate the invariant while writers keep it true. Switch reads only after readiness, or use a defined fallback. Keep the old representation current through rollback. Remove the compatibility path only after the last incompatible process and its retry horizon retire.

[Label migration](labels.sql) illustrates a required mirror for explicit legacy clients. It keeps the old label authoritative. New clients also write label. The trigger overwrites a supplied mirror deliberately. It stays for as long as that write contract exists. The example uses a tiny batch and a check for completeness. A total reconciliation is a real scan to budget.
