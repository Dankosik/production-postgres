# Which instant belongs to this period?

Compare the result and type against the caller's contract. Test both sides of each boundary.

| Question | Distinguishing check |
|---|---|
| Which day owns an event? | For unique boundaries convert consecutive local midnights independently at the business zone and use a half-open instant range. The [clock example](calendar.sql) spans 23 and 25 hours, then checks a repeated midnight. |
| Which clock does the caller mean? | now() and current_timestamp follow transaction start. statement_timestamp() tracks receipt of the latest client command message. Several statements sent together can share it. clock_timestamp() can change within a statement. A lock wait can consume a lease computed too early. |

If a boundary itself repeats or does not exist, agree on the business rule. In Havana on 2024-11-03 midnight occurred twice. Converting that wall time to one instant can exclude the earlier occurrence. For a report defined by the displayed date, derive the local date from each instant as an oracle. Compare an optimized range against it on both sides of the transition. A local day can even be skipped. Use the same rule for scheduled periods.
