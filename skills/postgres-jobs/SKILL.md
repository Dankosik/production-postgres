---
name: postgres-jobs
description: PostgreSQL background jobs. Use for pg_cron, pgAgent, external schedules, missed runs, SKIP LOCKED queues, worker leases or duplicate delivery.
---

# Which work is still owed?

Start with the [scope and evidence](../postgres-query/references/decision.md). Identify the business result, its owner, due time, durable identity and acceptable delay. If three runs were missed, should one catch-up suffice or must all three periods be accounted for?

- Choosing or operating a scheduler, calendar or catch-up policy? [Schedules and completion](references/scheduling.md)
- Can two workers claim a task or can a stale one finish it? [Ownership, retries and external delivery](references/ownership.md)
- Can one invocation commit only part of its effects? [Procedure boundaries](../postgres-routines/references/plpgsql.md)

Trace one run from trigger to durable completion, including a manual retry and the most costly interruption. Separate the scheduler's status, committed database state and what the destination observed. Name the signal for overdue work and the safe action to recover it. Keep the existing mechanism when it meets the promise.
