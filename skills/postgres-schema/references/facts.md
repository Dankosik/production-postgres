# What would have to be edited twice?

Write a candidate dependency as a promise. For a given shop and SKU, is there exactly one current list price? Can a sale of that SKU have a different agreed price? An observed coincidence on today's rows cannot answer this.

If every sale repeats the current product name, renaming needs many writes, creating a product without a sale becomes awkward and deleting its final sale can erase the name. Keep the product fact under its own key. Check that decomposition rejoins without spurious pairs or lost optional facts and that each dependency can still be enforced.

A historical agreement has a different determinant, such as (order_id, line_no). Store the accepted amount and currency at confirmation. Changing today's quote must leave yesterday's agreement intact. A reference to a retained immutable price version can work when it uniquely determines the actual agreement, including overrides. A cached total is another decision. Give it a source, tolerated lag, repair and reconciliation path.

A surrogate ID locates a row. Keep the business key too. If numbers restart per tenant, make (tenant_id, number) unique and mandatory. A child with two independent foreign keys to tenant and object can still combine different owners. Reference a unique pair. Decide how inactive rows, absent values, case and collation affect equality. A partial unique index can protect a live subset but cannot serve as a general FK target.

Read the proposed names from a caller. Prefer charged_minor_units to amount when the distinction matters. Record non-obvious origin, unit, rounding point or policy in a durable column comment. Test the next plausible change against the design. Which writers, reports and historical rows must move together?
