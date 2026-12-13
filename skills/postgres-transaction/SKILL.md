---
name: postgres-transaction
description: PostgreSQL transactions. Use for ACID, isolation anomalies, savepoints, competing writes, deadlocks, uncertain commits or tenant visibility on a pooled connection.
---

# What can each client still observe?

Start with the [scope and evidence](../postgres-query/references/decision.md). Identify the protected fact, all actors that can change it, their effective roles, isolation and actual transaction boundaries. State the valid final states and which replies each permits.

- What must survive concurrency or a host failure? [ACID, MVCC and isolation levels](references/guarantees.md)
- Where does the unit of work end after an error? [Autocommit, savepoints and lock lifetime](references/control.md)
- Does a read authorize a later write? [Snapshots, arbitration and a controlled race](references/race.md)
- Could a retry duplicate the effect? [Commit evidence and reconciliation](references/outcomes.md)
- Can the next borrower see the previous scope? [Privileges and RLS](references/roles.md)

Follow the shortest consequential interleaving through both clients' replies and a fresh observation of durable state. When choosing isolation, show whether the writers collide on the same row or only through a shared rule. Explain what changes when that distinction flips. Include a permitted success and identify any dependence on cooperating writers. Separate what the server guarantees, what a driver delivered and what the business permits next.
