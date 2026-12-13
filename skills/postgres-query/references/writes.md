# What did the caller actually win?

Identify the row key, expected prior state, allowed transition and returned identity. A conditional UPDATE with RETURNING can combine a decision and its effect. PostgreSQL counts updated rows including assignments of unchanged values. A BEFORE trigger may suppress an update. Zero can mean absent, invisible, stale or already handled. Expose distinctions only when promised and authorized. A later SELECT may see a different state.

For UPDATE FROM prove at most one source row per target. Otherwise the chosen source can be unpredictable. Enforce uniqueness, select a winner under a declared tie rule or reject ambiguous input. A scalar subquery can surface duplicates but yields NULL on no match, unlike an inner join.

For an upsert identify the unique arbiter and behavior on replay with changed payload. DO NOTHING and a conflicting DO UPDATE whose WHERE fails can both return no row. At Read Committed a competing insert that prevented insertion may be invisible to the statement snapshot. A same-statement fallback query can still be empty. Test the competing commit and abort. Avoid a dummy update just to get an ID without accounting for triggers, versions and locks.

Check client-visible counts, values and affected keys, including untouched rows. RETURNING precedes any deferred checks and commit outcome. For [uncertain completion](../../postgres-transaction/references/outcomes.md) preserve the operation identity.
