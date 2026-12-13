---
name: postgres-transaction
description: PostgreSQL transaction semantics. Use for competing writes, deadlocks, uncertain commits, tenant visibility or role reuse on a pooled connection.
---

# What can each client still observe?

Start with the [scope and evidence](../postgres-query/references/decision.md). Identify the protected fact, all actors that can change it, their effective roles, isolation and actual transaction boundaries. State the valid final states and which replies each permits.

- Does a read authorize a later write? [Snapshots, arbitration and a controlled race](references/race.md)
- Could a retry duplicate the effect? [Commit evidence and reconciliation](references/outcomes.md)
- Can the next borrower see the previous scope? [Privileges and RLS](references/roles.md)

Follow the shortest consequential interleaving through both clients' replies and a fresh observation of durable state. Include a permitted success. Make any dependence on cooperating writers explicit. Separate what the server guarantees, what a driver delivered and what the business permits next.
