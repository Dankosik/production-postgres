# What must remain true after interference or failure?

Use the ACID property that can change the decision. For an explanation, keep one running example and vary one condition. For an implementation, state the forbidden outcome before choosing isolation.

## A transfer of 10 between two accounts

- **Atomicity.** Debit, credit and the durable operation record should commit together. A credit that matches zero rows can succeed as a statement. Check both effects before committing. A card processor or a file is outside this transaction.
- **Consistency.** Even perfectly serialized code can credit the wrong account. Identify the conserved quantity, units and [enforcing rule](../../postgres-schema/references/rules.md) for all writers. Separate constraints checked during a statement from those checked at commit.
- **Isolation.** A balance report must not combine the debit from one snapshot with the credit from another. A single ordinary SELECT can be enough. Two statements may need a shared snapshot. A decision to spend based on that report can need stronger arbitration.
- **Durability.** Specify the failure to survive. On logged tables, normal local commit with fsync and reliable storage waits for WAL flush. Recovery can replay WAL before changed data pages reach disk. With synchronous_commit off, an acknowledged recent transaction may vanish after a crash. Unlogged contents can be truncated on crash recovery. A local flush alone cannot cover losing the host.

For failover check the actual synchronous standbys, quorum, per-transaction mode and which node may be promoted. With synchronous replication, remote_write waits for a standby OS write, on for remote flush and remote_apply for replay on the selected synchronous standbys. Reads elsewhere can still lag. Consider availability when a required standby disappears. Backup restoration and a duplicate after a [lost response](outcomes.md) are separate problems.

## What can the next read see?

MVCC keeps row versions. A snapshot selects visible committed versions plus the transaction's earlier changes. A long-lived snapshot can hold back cleanup. Ordinary reads and writes can coexist, though table locks still matter. In PostgreSQL 18 the following applies to ordinary reads and committed outcomes with all relevant participants using the indicated protocol.

| Level | Snapshot | Can a reread change or gain matching rows? | Can a nonserial history commit? |
|---|---|---|---|
| Read Uncommitted | Same as Read Committed | Yes | Yes |
| Read Committed | New per statement | Yes | Yes |
| Repeatable Read | Fixed at first snapshot-taking command | No, including phantoms | Yes |
| Serializable | Fixed snapshot plus dependency tracking | No | No, conflicting attempts may abort |

None permits a dirty read of another transaction's uncommitted row. A nonrepeatable read sees a changed row. A phantom changes predicate membership. Read skew combines observations that never held together. PostgreSQL Repeatable Read prevents phantoms even though the SQL standard allows them at that level.

A **lost update** can occur when two Read Committed clients compute a replacement from the same old value. Compare an atomic delta with a version predicate and a visible conflict. Under Repeatable Read the same-row concurrent update can abort. A stale value carried over from an earlier request still needs validation. **Write skew** changes different rows and breaks a joint condition. Follow the [two-writer history](race.md) before trusting a stable snapshot.

Serializable snapshot isolation tracks dependencies, including predicate reads that do not themselves block writers. It may abort a potentially unsafe execution with 40001. Recompute the decision on a whole eligible retry. For a long consistent report that must be serializable consider SERIALIZABLE READ ONLY DEFERRABLE if waiting for a safe initial snapshot is acceptable. Use only a successfully completed result.

Compare a report rereading [these accounts](balances.sql) before and after the other client commits. A sum of 210 assembled from the old debit account and the new credit account is impossible in either committed state.
