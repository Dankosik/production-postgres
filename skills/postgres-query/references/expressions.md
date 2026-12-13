# What information survives the expression?

Compare the shortest expression preserving the contract with a concrete rival. Check value, type, cardinality, order and error behavior on distinguishing inputs. For a reusable policy or a new routine see [where to put the rule](../../postgres-routines/SKILL.md).

## Collections and missing values

- For an array already in the right shape, direct conversion with to_jsonb preserves order, duplicates and null elements. Expand with unnest only if elements need independent work. Multiple arrays can pad with nulls. Check lengths if positions must pair. WITH ORDINALITY gives a one-based sequence, not necessarily the original array subscript.
- A LEFT JOIN LATERAL preserves an empty parent by adding a null-extended row. In [the two conversions](collections.sql), filter on a real position before aggregating. Filtering on value discards real null elements. Order inside the aggregate. Decide separately whether a missing collection is allowed. cardinality of an empty array is zero, array_length for an absent dimension is null.
- ANY against an empty array gives false for equality. A null element with no match can make the result unknown. A nullable NOT IN can suppress the answer. For absence by identity consider NOT EXISTS with explicit null matching.
- With JSONB test key presence and jsonb_typeof before text extraction when absent means leave unchanged and JSON null means clear. The string "null" is a third case. Missing paths can yield SQL NULL. Check whether a nested update should create intermediate objects. Test malformed values before a cast.

## Boundaries that look equivalent

| Question | Distinguishing check |
|---|---|
| Is the result fractional? | Integer division truncates before a later cast. Cast an operand before division. Choose rejection or NULL for a zero denominator. Round per item or after summing as the contract requires. Confirm sum and count return types. |
| Which day owns an event? | For unique boundaries convert consecutive local midnights independently at the business zone and use a half-open instant range. The [clock example](calendar.sql) spans 23 and 25 hours, then checks a repeated midnight. |
| Which clock does the caller mean? | now() and current_timestamp follow transaction start. statement_timestamp() tracks receipt of the latest client command message. Several statements sent together can share it. clock_timestamp() can change within a statement. A lock wait can consume a lease computed too early. |
| When are two names equal? | Check collation, case, normalization and locale on real examples. length(text) counts characters and octet_length bytes. A displayed grapheme can span several characters. Align lookup and uniqueness expressions. |
| Can a gap disappear? | range_agg keeps disjoint spans as a multirange. range_merge can cover the gap. Test a point in it. |
| Do ties share a rank? | Adding a unique ID to rank changes peers. Use a separate total order for output. For last_value over the whole partition specify an ending frame of UNBOUNDED FOLLOWING. |

If a boundary itself repeats or does not exist, agree on the business rule. In Havana on 2024-11-03 midnight occurred twice. Converting that wall time to one instant can exclude the earlier occurrence. For a report defined by the displayed date, derive the local date from each instant as an oracle. Compare an optimized range against it on both sides of the transition. A local day can even be skipped. Use the same rule for scheduled periods.
