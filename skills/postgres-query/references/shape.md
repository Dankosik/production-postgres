# What will the next join change?

Read the [two totals queries](rows.md) by counting the matches each relation can contribute. Each LATERAL aggregate without GROUP BY or HAVING emits one row even on empty input. Adding GROUP BY could drop an order here. A LEFT JOIN LATERAL with ON true preserves a missing result but still needs a bound on matches. Compare loops for a small page and a full export.

A CTE earns a name when a reader can tell what qualifies and which key remains. A side-effect-free non-recursive CTE used once may fold into its parent. Multiple uses can retain work once but prevent useful pushdown. Check the actual plan before forcing materialization. A local subquery keeps a one-use filter near the affected join. The captured view centralizes a policy used by multiple consumers. Check its definition, effective role and any work hidden behind it before reusing it for net revenue.

[Two ways to list orders with receipts](presence.sql) show where uniqueness comes from. EXISTS states the question directly. A join to deduplicated keys is also valid. A maintainer adding a receipt field might extend the deduplication key and count an order twice. Check an order with two different receipts. If the caller actually wants one row per receipt, the intended grain has changed.

[Two ways to pick a receipt](latest.sql) return the greatest payment ID per order. ID order here is the requirement, not evidence of commit time. A window preserves input cardinality until the outer filter. A deterministic tie-breaker matters for row_number. Use rank when all ties belong. A running sum with default ordered frame includes peers. For one step per row use a total order and an explicit ROWS frame.
