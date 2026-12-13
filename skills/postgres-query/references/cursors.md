# Who owns the next row?

A page token stores an ordering boundary. A PostgreSQL cursor is a named portal on one backend. A driver may buffer an entire result even when a client iterates one row at a time. Ask what has to survive a pause, a commit, a lost connection and a change to the source.

| Need | First option to compare | What can go wrong |
|---|---|---|
| A live page after reconnect | [Seek by a total key](rows.md) | Moving keys and changing membership |
| One sequential export | COPY (query) TO STDOUT or verified driver streaming | Restart and partial destination writes still need a protocol |
| Incremental consumption or positioned work in one transaction | NO SCROLL cursor WITHOUT HOLD | Long transaction, snapshot retention, session pinned |
| Further fetches after commit on one session | WITH HOLD | Materialization at commit and session lifetime |
| Reproducing yesterday's exact report on another backend | A sealed export or retained immutable source version | IDs alone cannot reproduce corrected values |

## Walk the portal

[Follow the positions](cursor.sql). DECLARE opens before the first row. FETCH FORWARD n returns up to n rows. MOVE advances without delivering the rows. A short nonempty last batch still needs processing. For backward or absolute navigation request SCROLL explicitly and check the plan cost. Re-fetching volatile expressions can give different values. Locking cursors disallow SCROLL and WITH HOLD. With FOR UPDATE even rows stepped past by MOVE can be locked. CLOSE frees the portal, row locks normally remain until the transaction ends.

WITHOUT HOLD needs an explicit transaction and closes at its end. WITH HOLD survives a successful creating commit on the same backend. Budget time, memory and temporary storage for retaining the output. Rollback of the creating transaction discards it. A refcursor returned by PL/pgSQL is a portal name. Fetch on the owning connection while valid. Through transaction pooling use a transaction-scoped portal within the same transaction. A later borrower cannot rely on the same session.

An ordinary read cursor continues the opened query's snapshot. A second standalone Read Committed query can already see newer data. For WHERE CURRENT OF use a suitable non-grouping query over the target, normally with FOR UPDATE. Verify that the cursor is positioned on a row and check the affected identity. Without locking, plan shape can affect whether positioned updates work.

A savepoint rollback closes cursors opened since that savepoint. It neither rewinds an earlier cursor's fetches nor undoes CLOSE. A portal whose execution failed can be unusable. Retry a rejected batch from retained bytes or restart from a durable boundary. Repeating FETCH can silently skip rows.

## What counts as delivered?

For a restartable exact export freeze ordered values or a reproducible version, identify chunks by export and ordinal, write repeatably and checkpoint only durable output. Resolve a lost acknowledgement by checking the same destination key and content. Publish a manifest only after reconciling order, counts and completeness. Test failure after the write but before the checkpoint and changes to a source value before reconnect.

Measure time to first row, complete transfer, client memory, commit or spool cost and snapshot age. FETCH size bounds a batch. A sort can still read everything. Verify the deployed driver's portal mode, fetch size, cancellation and cleanup, including early exit.
