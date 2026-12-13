# Which question can the index answer?

Write the exact predicate, parameter types, operator, collation, order and limit. Check the operator class and available extensions on the target. An index that is usable can still lose to a scan. Compare with existing keys and the [whole workload](access.md).

| Candidate | Reason to try it | Counterexample to test |
|---|---|---|
| B-tree | Equality prefix, ordered range, first matching rows, unique key | Many values on the leading column can make suffix-only searches expensive. A reverse scan flips all directions. Mixed directions and null placement may need a different definition. |
| Hash | Single-column equality on a large key when equality dominates | Lossy matches require verification. Cannot supply a range, sort or uniqueness. Compare the B-tree already needed by other callers. |
| GIN | Element or document membership with many search keys per row | A frequent key returns much of the table. Maintenance, pending-list cleanup and update tails can dominate. For arrays check containment versus scalar ANY. For JSONB default jsonb_ops supports key existence, jsonb_path_ops trades that away for supported containment and path queries. |
| GiST | Range overlap, exclusion, geometric search or nearest neighbors with a matching class | Equality for a scalar alongside overlap can need btree_gist. Test lossy rechecks and distributions with very broad ranges. |
| SP-GiST | Space partitioning for supported point, network or prefix operators | The data type alone cannot establish operator or distance-order support. Compare the exact predicate on clustered and dispersed keys. |
| BRIN | Large physically correlated append ranges where small summaries skip most pages | Out-of-order imports, unsummarized ranges and broad scans increase rechecks. Compare pages_per_range and summarization cost. BRIN does not supply sorted output. |

Use [the same facts](operators.sql) to distinguish supported predicates. These tiny tables exercise semantics and index definition only. Do not require a particular plan. For a new operator class check release notes for correctness fixes and any required rebuild, including existing indexes after an upgrade.

For a partial index show why this query implies its predicate at planning time. Compare literal, custom and generic plans. For an expression key ensure the indexed expression, casts and collation match and that the function is truly immutable. A result depending on the session zone is a poor immutable key. For a covering index large INCLUDE columns cost writes and may exceed tuple limits. For a business guarantee identify the [owning constraint](../../postgres-schema/references/constraints.md) before considering removal.
