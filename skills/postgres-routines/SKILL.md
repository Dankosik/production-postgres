---
name: postgres-routines
description: PostgreSQL server programming. Use for SQL functions, PL/pgSQL, CALL, stored procedures, triggers or changing a routine used by existing clients.
---

# What happens at one call?

Start with the [scope and evidence](../postgres-query/references/decision.md). Identify the real caller or firing event, execution role, transaction owner and promised changes, rows or error. Include effects hidden behind views, cascades and other triggers.

- Choosing SQL, a function, a procedure or application code? Changing attributes, rights or signatures? [Call contract and deployment](references/contract.md)
- Can the body select several rows, recover from an error, build SQL or commit halfway? [PL/pgSQL execution](references/plpgsql.md)
- Which event should cause the side effect, and how many times? [Trigger behavior](references/triggers.md)
- Need a built-in operation in one expression? [Functions and operators](../postgres-query/references/expressions.md)

Keep the simplest owner that protects the rule across entry points. Verify a real invocation from the caller's context. Compare the rows affected with what the caller receives, then inspect state after an error and after the outer transaction ends. Successful creation cannot establish that a rarely used branch works.
