# What survived the interruption?

Preserve applied history and inspect the runner's tracking table, grouping, checksum and lock lifetime. Check the exact release and actual invocation. A session advisory lock needs the same backend throughout. A transaction pool can break that assumption. In SQLx 0.8.6 file discovery looks for a leading no-transaction directive. Other runners use different controls. Even a non-transactional file can fail when commands are sent together in one implicit transaction.

Rehearse interruption before and after the significant commit, including a missing runner receipt. Compare catalog definition, data invariant and migration ledger. If nothing committed, diagnose and retry from the prior state. If part committed, resume only the missing work after checking definitions and writer compatibility. Reconcile history through supported runner operations. Never mark completion on object name or worker exit alone.

Before a destructive step check pg_depend and also dynamic SQL, function text, exports, grants, downstream schemas, prepared statements and old binaries. Avoid blind CASCADE. Identify the last version capable of reading every new value. The rollback boundary can be the first lossy write, earlier than DROP.

After that boundary choose a tested forward repair or restore a known base and WAL to an isolated point, extract lost facts, reconcile later writes and verify consumers before a controlled switch. Establish recovery time, acceptable loss, retained evidence, ownership and fallback if replay fails. Restoring over live data can discard unrelated commits. A down migration that recreates an empty column cannot recover its contents.
