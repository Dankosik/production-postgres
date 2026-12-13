# Trace the affected rows, returned rows and surviving changes

## Assignment and control flow

A scalar LANGUAGE SQL function returns the first row of its final query or null for none. Unless ordered, which row comes first can be unspecified. A final UPDATE RETURNING can still update all matches. In [one scalar call](cardinality.sql) both counters change. Use a unique target or an explicit set result when that is the promise.

| PL/pgSQL form | No result | More than one |
|---|---|---|
| SELECT INTO | Null fields, FOUND false | First row, choose a total order if meaningful |
| Static DML RETURNING INTO | Null fields, FOUND false | Error even without STRICT |
| EXECUTE ... INTO | Null fields | First row. The command can still affect many |
| INTO STRICT | NO_DATA_FOUND | TOO_MANY_ROWS |

One row containing null passes the row-count test. An aggregate without GROUP BY can return one row on empty input. Check FOUND immediately after a statement that sets it. PERFORM discards a result and sets FOUND. EXECUTE leaves FOUND alone. Read GET DIAGNOSTICS ... = ROW_COUNT before another statement changes it.

Qualify column references and distinguish variables and parameters. Use static SQL for fixed objects and data parameters. It can reuse plans. For changing object names allow only the intended objects, use format with %I for each identifier and bind data with USING where parameters are supported. Quoting an identifier does not grant authority. Dynamic EXECUTE replans each time. Check real skew and call count before paying that cost.

Prefer one set operation to a loop of dependent queries when semantics agree. For a loop identify the exit, empty input and restart point. RETURN NEXT and RETURN QUERY append rows and continue. PL/pgSQL buffers the result set and can spill before returning. A refcursor requires a live [portal](../../postgres-query/references/cursors.md).

For example, an import accepts an optional second adjustment. Keep the required write outside the inner exception block. [The adjustment fixture](adjustment.sql) records the first write, recognizes one named rejection and returns a diagnostic. Removing the inner boundary would also undo the required write. If the contract requires both, propagate the error instead.

## Which work committed?

PL/pgSQL BEGIN and END delimit a code block. A function cannot commit. A procedure can end transactions only in an eligible CALL or DO chain, outside an explicit transaction block, with no intervening function invocation. A procedure declared SECURITY DEFINER or with a SET clause cannot do so. Neither can code inside an active exception subtransaction. Check driver and runner grouping.

[Two phases](phases.sql) make the cost observable. A top-level CALL can commit phase one before phase two fails. Wrapping that body in BEGIN causes its internal COMMIT to fail. If the caller needs atomicity, remove inner transaction control and let the caller decide. If each phase must commit, persist progress with its effects, make replay safe and define recovery. A new transaction starts automatically after internal commit. AND CHAIN preserves transaction characteristics. In a read-only cursor loop the first commit can force full evaluation and release locks.

When an EXCEPTION handler catches an error, transactional changes inside the protected block roll back. Local variables keep their values at failure. Ordinary nextval and setval effects are not undone. PL/pgSQL uses these blocks instead of explicit savepoint commands. Catch only expected conditions. Inspect SQLSTATE and GET STACKED DIAGNOSTICS, including the actual constraint. Re-raise unexpected failures. A blanket unique_violation handler can hide an unrelated trigger failure. Keep [whole-transaction retry](../../postgres-transaction/references/outcomes.md) with the caller.
