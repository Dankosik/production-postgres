# What gets counted?

An order with three lines and two payments contributes six pairs when the children meet on order ID. Even a LEFT JOIN multiplies matching rows. DISTINCT on amount merges two independent payments of 50. Neither the order key nor a final GROUP BY repairs the input.

Ask which payments count, how refunds, currencies and pending states work, and whether an absent child means zero or unknown. In [this fixture](orders.sql) there is one currency, final line amounts and **gross** captured payments. A refund leaves gross unchanged. A net report would need its own signed reversal policy. The [grouped query](grouped.sql) reduces each set to at most one row per order. A [correlated alternative](correlated.sql) can work from a small eligible parent set. Preserve orders without matches. A right-side filter in WHERE after a left join can remove them.

For the first two orders expect (1,120,100) and (2,70,0). Add equal amounts with different identities, a void attempt, an empty parent and repeated output values. Compare actual and expected in both directions with EXCEPT ALL or compare client multisets. Check types and nulls independently. SQL coercion during comparison can mask a changed type.

## Which rows make the page?

Choose the parent page before child work only when totals cannot change membership or ordering. For latest first with non-null keys, order by created_at DESC, id DESC and seek strictly below the last pair. Keep the same filters and comparison semantics. Mixed directions, NULL placement and collations need matching cursor logic. Order the outer result explicitly. Check tied values across a page boundary and the complete returned sequence.

A cursor bounds position. Across snapshots an updated key can move past it twice or disappear. Decide whether callers want a live feed or a stable export. For the latter consider a bounded consistent snapshot or a frozen export including values. Retaining a snapshot has a vacuum cost. Freezing only IDs does not freeze attributes.
