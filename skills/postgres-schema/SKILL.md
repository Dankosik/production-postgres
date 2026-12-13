---
name: postgres-schema
description: PostgreSQL data modeling. Use to design tables, define identity and relationships, choose types or decide where to enforce a business invariant.
---

# Which fact changes here?

Use the [scope and evidence](../postgres-query/references/decision.md). Describe a row in domain language, including whose fact it is, when it holds and what identifies it. Trace creation, correction, replacement and deletion through actual readers and writers.

- Could changing one value require edits in several places? [Keys, decomposition and historical facts](references/facts.md)
- Is precision, a local clock, JSON or an interval part of the promise? [Representation](references/values.md)
- Can an importer, restore or competing writer admit forbidden state? [Enforcement and lifecycle](references/rules.md)
- Moving existing data or overlapping releases? [Migration](../postgres-migration/SKILL.md)

For each consequential invariant identify the enforcing object or the protocol every writer must follow. Distinguish legal states from legal transitions. Prefer the representation that makes the next rule change local and leaves consumers a clear read path.

Demonstrate the boundary with an allowed change and the nearest forbidden one. Check the reason for rejection and the surviving state. If removing a guard admits nothing new, find the actual owner before adding another guard.
