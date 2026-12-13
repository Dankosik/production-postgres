---
name: postgres-migration
description: PostgreSQL schema evolution on populated systems. Use for rolling DDL, backfills, constraint validation, concurrent builds or recovery after a partial migration.
---

# Which client still works after this commit?

Start with the [scope and evidence](../postgres-query/references/decision.md). Fix the starting data, target invariant, server and runner versions, transaction boundaries and live readers and writers. Include retries, imports and old jobs. A one-line change can reach every row.

- Changing representation with overlapping clients? [Authority, backfill and cutover](references/transition.md)
- Adding a default, constraint or index? [Locks, rewrites and failed builds](references/ddl.md)
- Could a step be interrupted or irreversible? [Runner and recovery](references/recovery.md)
- Changing a stored routine or trigger? [Dependent objects and callers](../postgres-routines/references/contract.md)
- Can overlapping workers or a missed run leave holes? [Jobs and recovery](../postgres-jobs/SKILL.md)

For each material commit identify the authoritative representation, compatible clients, locks and work, observable completion, residue on interruption and the safe next action. Rehearse the risky boundary on populated disposable data with a competing writer and a restart. Separate local proof from production volume and provider assumptions.

Name the last safe rollback and what must be recovered after it. Hold contraction until the incompatible writers, readers and retries are accounted for. A deployment plan grants no execution authority.
