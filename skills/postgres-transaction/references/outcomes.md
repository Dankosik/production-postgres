# Which outcome can the caller prove?

Start at the retry decision. Two errors may look alike to the caller while only one rules out a commit. Keep the evidence for that distinction available where the client chooses between replay and reconciliation.

A confirmed abort, including a serialization failure (40001) or deadlock victim (40P01), leaves no committed changes from that transaction. Re-evaluate the entire eligible operation with fresh reads and bounded retries within the deadline. Account for prior external effects and non-transactional sequence advances. Most constraint failures need a business decision. Retrying every error can amplify overload.

A lost reply after COMMIT dispatch may hide success. Preserve a stable operation ID scoped to the caller and intent. Store the request identity and replay result with the mutation in one transaction. Reuse with different contents needs a defined conflict. Resolve against authoritative state, including an original attempt still running. A single absent read, replica lag or a cancelled caller cannot justify a second unguarded effect. Check retention against the longest replay horizon. Downstream effects need their own delivery and deduplication contract.

For Rust SQLx or Go pgx and database/sql, use rust-postgres or go-postgres when available for cancellation, cleanup, pool leases and generated metadata. For another driver inspect its resolved behavior. For an unresolved promise about retries or partial success involve the contract owner or service-contract. Leave an unknown outcome unknown until evidence settles it.
