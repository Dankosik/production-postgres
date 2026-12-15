---
name: postgres-query
description: PostgreSQL SELECT and DML. Use for wrong totals, built-in functions, pagination, export cursors, write outcomes or comparing SQL plans and indexes.
---

# What does one row promise?

Start with the [scope and evidence](references/decision.md). Read the consumer and the keys it can rely on. Freeze the result grain, names, types, nullability, filters, multiplicities and any promised order. For writes identify the target set, effects and how the client distinguishes outcomes. Derive a disputed result from business examples before consulting the old output.

- Two independent child sets, missing matches or tied values? [Counting facts and preserving order](references/rows.md)
- Streaming a result, fetching in batches or restarting an export? [Cursors and delivery](references/cursors.md)
- Can a function change a type, discard a null or change peers? [Expressions](references/expressions.md)
- Which day or clock applies? [Time boundaries](references/time.md)
- Choosing a subquery, view, CTE, existence test or window? [Reading a query through its next edit](references/shape.md)
- Updating from another table, upserting or interpreting zero affected rows? [Write results](references/writes.md)
- Comparing access paths, a slow statement or a proposed index? [Work per call and per write](references/access.md)
- Which index method supports this operator and order? [Access methods](references/methods.md)
- Could another client change the answer before the effect? [Transaction](../postgres-transaction/SKILL.md)

Follow one distinguishing input through each join, filter, grouping, window and limit. Name the key at which a new join could multiply a fact. Name the stage where rows reach the promised grain. A maintainer changing eligibility or a calculation should see which totals must follow. Give each shared rule one owner. Keep independent policies separate even when their filters or formulas coincide today.

Check the returned rows against an independent expectation with duplicates intact. Check order separately when promised. Preserve a correct query when a rewrite buys no clarity or measured benefit.
