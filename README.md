# Production Postgres

Seven English Agent Skills for PostgreSQL, independent of application language. Start with the fact a future maintainer needs to preserve. Keep the existing design when it already satisfies the contract at the required cost.

| If someone asks… | Start here |
|---|---|
| Can an agreed price change with the catalog? | [postgres-schema](skills/postgres-schema/SKILL.md) |
| Why do totals double, can we resume this cursor, and which index helps? | [postgres-query](skills/postgres-query/SKILL.md) |
| Which isolation level protects this rule and what survives a rollback or crash? | [postgres-transaction](skills/postgres-transaction/SKILL.md) |
| Should a function, procedure or trigger own this change? | [postgres-routines](skills/postgres-routines/SKILL.md) |
| Who retries a missed run or finishes a claimed task? | [postgres-jobs](skills/postgres-jobs/SKILL.md) |
| How can both versions write during a backfill? | [postgres-migration](skills/postgres-migration/SKILL.md) |
| Can we accept this SQL or rollout as written? | [postgres-review](skills/postgres-review/SKILL.md) |

## Use locally

Clone the repository and enter the distribution root.

```sh
git clone https://github.com/Dankosik/production-postgres.git
cd production-postgres
```

Copy the seven sibling directories under [skills](skills) together into a project's skill directory. They share relative references. Only these folders belong on the discovery path. No profile, service, network or database connection is required to read them.

For a host using `.agents/skills`, run this from the distribution root with `project` set to an existing checkout. It checks every name before copying and refuses to replace an existing folder or symlink.

```sh
(
  set -eu
  : "${project:?Set project to your existing checkout first}"
  test -d "$project"
  dest="$project/.agents/skills"
  mkdir -p "$dest"
  for src in skills/postgres-*; do
    target="$dest/${src##*/}"
    if test -e "$target" || test -L "$target"; then
      printf 'Already present %s\n' "$target" >&2
      exit 1
    fi
  done
  cp -R skills/postgres-* "$dest/"
)
```

Use the host's equivalent project folder if different. Reload discovery or start a fresh session. Check the seven names above. Each SKILL.md provides portable name and description metadata. The optional agents/openai.yaml files enable implicit selection and supply prompts. For updates or removal compare only these directories with your installed revision and preserve local edits.

## Try it

> Add totals for items and payments to our list of orders. Several payments may have the same amount. New orders can be unpaid.

The [fixture](skills/postgres-query/references/orders.sql) chooses one currency and gross captured payments. Clarify refunds and the unit of money before using that choice in a product. Three items worth 30, 40 and 50 and two receipts of 50 give 120 and 100. A raw join gives 240 and 300. Deduplicating receipt amounts gives 50. The [grouped query](skills/postgres-query/references/grouped.sql) and [correlated query](skills/postgres-query/references/correlated.sql) preserve the unpaid order. Compare actual work for a single order, a page or an export before choosing.

For a direct request name the skill, for example `$postgres-review` on hosts supporting that syntax. Supply the intended behavior, schema, SQL revision and relevant evidence. A review stays read-only. Independent review needs a [clean handoff](skills/postgres-review/references/handoff.md). Local checks and live actions have [different authority](skills/postgres-query/references/decision.md).

## Try a boundary case

| Ask the agent | Evidence that would settle the decision |
|---|---|
| Will a higher isolation level protect this transfer? | [Two reads and a concurrent transfer](skills/postgres-transaction/references/guarantees.md), then a conflicting decision on different rows |
| Can we retry a rejected batch by rolling back to a savepoint? | [The next cursor position](skills/postgres-query/references/cursors.md) and the last durable chunk |
| Why did one returned value change two rows? | [Scalar and set behavior](skills/postgres-routines/references/plpgsql.md) and the stored values after a failure |
| Should a command with zero updates create an audit entry? | [The trigger path](skills/postgres-routines/references/triggers.md) and the actual changed set |
| Can a timed-out worker still deliver? | [A reclaimed task](skills/postgres-jobs/references/ownership.md) and the destination's replay contract |

## Use with other skills

For a service-wide incident, postgres-performance can locate the bottleneck. Use postgres-query to compare specific access paths while preserving the answer. For Rust or Go, rust-postgres and go-postgres can check driver cancellation, pool ownership, migrations and generated client artifacts. For a disputed retry promise use service-contract. For a change of system ownership use system-design. None is required.

## Verify the distribution

Run from this directory. The offline [package check](tests/package.py) uses Python 3.10+ and the standard library. The [example suite](tests/examples.py) also needs a trusted local Docker engine on a Unix socket and the official `postgres:18.7-bookworm` image already present. A separate `docker pull postgres:18.7-bookworm` fetches it if needed.

```sh
python3 -B tests/package.py
python3 -B tests/examples.py
```

The [harness](tests/lab.py) uses a new network-disabled container, private Unix socket, synthetic data and no host mounts or application DSNs. It checks server identity and removes its own container and anonymous volume on exit. Local trust authentication belongs only in that isolated fixture. The suite prints the image ID and server settings. It expects exactly PostgreSQL 18.7 with pg_stat_statements available to preload.

The SQL files are fixture components. Use the runner, especially for the [migration phases](skills/postgres-migration/references/labels.sql) and [two-client schedule](skills/postgres-transaction/references/stock.sql). It separates commits, repeats batches and checks errors, replies and final rows. Running all the phases once as a single migration skips required work.

The [additional checks](tests/advanced.py) compare the four SQL isolation levels and exercise savepoints, cursors, time boundaries, index definitions, temporal constraints using btree_gist, routine and trigger effects and competing queue workers. The suite needs no running scheduler. It does not exercise a live pg_cron, pgAgent or external destination.

The suite checks SQL semantics and controlled histories on this target. It makes no claim about model quality, production throughput, other majors, poolers or managed services. Check the project's actual release and runner before applying advice.

## License

Copyright © 2026 Dankosik. You may use this project under either the [MIT License](LICENSE-MIT) or the [Apache License 2.0](LICENSE-APACHE).
