# What belongs behind this interface?

Read the invocation, including its arguments, search path, role and transaction wrapper. Inspect the resolved schema and overload. Preserve nullability, result names, types, cardinality, error behavior, ordering and side effects used by clients.

| Need | First choice to test | What would change it? |
|---|---|---|
| Reject invalid stored states across writers | [Constraint](../../postgres-schema/references/constraints.md) | A transition depends on a prior value or a multi-row protocol |
| Express a set transformation | One statement or a view for shared read policy | Parameters or a reusable typed result can justify a SQL function |
| Return a value or set within the caller's transaction | Function used in SELECT or a DML expression | Branching, diagnostics or recovery can justify PL/pgSQL |
| Invoke a command through CALL, possibly with output parameters | Procedure with an explicit commit owner | Internal commits lose all-or-nothing behavior and require an eligible call path |
| React automatically to each write | [Trigger](triggers.md) if all paths must participate | Explicit guarded DML can be easier to understand when its use is enforceable |
| Coordinate external calls and retries | Application or [worker](../../postgres-jobs/SKILL.md) with a durable handoff | A short purely local effect can share the database transaction |

## Attributes are promises to the planner

- VOLATILE is the default. Use it for writes or values that can change within one statement. STABLE promises equal results for equal arguments within a statement. IMMUTABLE promises independence from time, settings and mutable data. A lookup against today's rates cannot be immutable. A cached plan may keep a folded answer. For ordinary SQL and PL/pgSQL functions, stable and immutable reads use the calling query's snapshot. Volatile functions can acquire fresh snapshots for commands they execute, subject to isolation.
- STRICT skips a function call on null input. Confirm that skipping effects and yielding null for a scalar is intended. This differs from [INTO STRICT](plpgsql.md). Mark parallel safety only after checking callees, backend-local state and side effects. Keep the default PARALLEL UNSAFE if unknown. Investigate COST, ROWS for a set, inlining and actual loops when a call dominates a plan.
- Prefer caller privileges. With SECURITY DEFINER document the narrow privilege needed, restrict the owner, fix a trusted search_path with pg_temp last and qualify objects. Review inherited EXECUTE, default PUBLIC access, effective RLS and direct alternatives. Establish grants in the creation transaction. Test an allowed call and a denial through the deployed role.

## Who still depends on the old body?

Inspect exact input types, output tuple, named arguments, defaults, overloads and consumers. CREATE OR REPLACE cannot change an existing function's input identity or return type in place. A new input signature can create an overload. Preserve intended properties, privileges and old callers. For incompatible changes expand, migrate and retire only after the [overlap](../../postgres-migration/references/transition.md).

Catalog dependencies can miss dynamic SQL and string bodies. A parsed SQL body can record dependencies at definition time. Replacing a helper used by a CHECK, expression index or stored generated column can leave old values inconsistent with new calls. Plan fresh validation, rebuild or recomputation for affected objects, including rollback. Re-validating an already valid constraint alone will not rescan it.
