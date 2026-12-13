# What if no process woke up?

A scheduled attempt can fail, run late or do nothing successfully. Record the required business outcome independently. A cleanup may need only the latest cutoff. A settlement can require every period, in order, even after downtime.

## Compare the existing scheduler first

- **pg_cron.** Check the installed package, extension version, provider allowlist, preload configuration, database holding the schedule and target database. Adding preload may require a restart. Verify the executing role and connection path. Local libpq connections and background workers consume different capacity. Check cron.max_running_jobs, available workers or connections, timeouts, cron.timezone and logging limits.
- In pg_cron 1.6.8 executions of one job are serialized. Separate job IDs, manual launches and retries can still overlap. A long interval-in-seconds job can coalesce ticks while a calendar job can queue matching minutes. Do not infer the missed-period policy from this. A standby does not run jobs in hot standby. Check promotion, restored definitions, outstanding work and the active scheduler before enabling a second copy.
- **pgAgent.** The upstream project is deprecated. For an existing installation inventory running daemons, database connections, OS identity for shell steps, host selection, step order, on-error actions and handling of missed schedules. A job with a successful final status may have ignored a failed step. Before replacement, drain old executors and compare pending periods.
- **External scheduler.** Prefer the team's existing worker platform when the job needs remote APIs, long CPU work or dependencies outside the database. Verify overlap policy, leadership, deadlines, duplicate or missed triggers, retry budget and what a successful dispatch acknowledges.

## Make missing periods visible

Choose a zone and define each civil period with [independent calendar boundaries](../../postgres-query/references/expressions.md). Handle a skipped or repeated local time and late input. Persist a stable, non-null business identity such as account, settlement kind and local date. Use the same identity across catch-up, manual retries and the normal schedule. Keep the per-attempt claim ID separate. Define how a correction differs from replay.

Compare expected periods with durable **completed** results. A unique pending row alone can strand work after a crash. Bound the backlog per pass, preserve ordering when required and rediscover holes, including in-flight work past its lease. For external delivery separate calculation from publication and [reconcile the destination](ownership.md).

Monitor oldest overdue period, backlog growth, last completed outcome and failure reasons alongside scheduler history. Budget retention for run details and replay records. Test outage across a boundary, overlapping launch, late completion and restart. To stop, disable future launches and account for work already running. Changing a live schedule or installing an extension needs explicit authority.

## What did a successful run accomplish?

For pg_cron compare the definition in cron.job with the intended database, owner, command and cadence. Check cron.job_run_details if logging is enabled and visible to this role. Three successful runs of INSERT ... ON CONFLICT DO NOTHING for one date can create **one** statement and leave a different date missing. A row absent from history may reflect logging, permissions or retention. After cron.unschedule, check outstanding runs and their effects separately.

In [the gap example](gaps.sql) the newest date has already closed. Choosing only dates after the most recent success loses an earlier day. The bounded calendar here is authoritative. In production page through the full owed set, including prior windows, and distinguish missing from unfinished work.
