# Before connecting or executing SQL

Before connecting, resolve the actual endpoint, database, role and environment behind the command, including defaults and wrappers. Unknown target means stay offline. Verify authorized identity, server version, recovery state and limits before a probe. Protect credentials, sensitive binds and plans. Working database access requires permission for the target, action and bounds. Local editing grants no deployment, maintenance, cancellation, load test or live data access.

Prefer a disposable matching server and synthetic fixtures. Even a SELECT can call a function. EXPLAIN ANALYZE executes the statement. A rollback can leave sequence advances, external effects, locks during execution and real resource costs. Use existing plans or a safe bounded planning probe where appropriate. Check version-specific documentation, release notes, provider limits and relevant extensions before relying on behavior.
