---
name: postgres-review
description: Review a fixed PostgreSQL query, schema, routine, transaction, job or migration. Use for a read-only verdict, counterexample or assessment of evidence.
---

# What could overturn this verdict?

Use the [scope and evidence](../postgres-query/references/decision.md). Identify the exact artifact and promise. For an independent assignment use a [fresh context](references/handoff.md). With author history label the result self-review. Preserve the supplied scope.

Predict the expected observation from requirements before tracing the candidate. Seek the smallest reachable difference. Does a second match multiply the result, a competing writer defeat admission or a retry preserve incomplete state? Remove just the decisive guard in thought. Distinguish executed failures from reasoning. Check whether the supplied test would notice and whether legal work still succeeds.

Open only the disputed boundary. Check [identity](../postgres-schema/SKILL.md), [row counts and plans](../postgres-query/SKILL.md), [competing effects](../postgres-transaction/SKILL.md), [trigger and routine effects](../postgres-routines/SKILL.md), [missed or repeated jobs](../postgres-jobs/SKILL.md) or [version overlap](../postgres-migration/SKILL.md). If several callers enforce a rule, name the change they must all make and the valid exception that a shared edit might break, if any. Refute a suspicion when the actual constraint or execution path rules it out.

Lead with accept, change or unresolved and why. Anchor each material finding to the SQL or rollout step, a reachable input or history, observed or predicted consequence and smallest useful remedy or check. Separate proof gaps from defects. If sound, state the assumptions that make it sound and stop.
