"""Cross-statement checks for PostgreSQL 18.7 using the shared disposable cluster."""
from lab import require


def snapshots(db, example):
    setup, transfer = example("transaction", "balances").split("-- Transfer")
    db.sql(setup)
    for level, second in [("READ UNCOMMITTED", "110"), ("READ COMMITTED", "110"),
                          ("REPEATABLE READ", "100"), ("SERIALIZABLE", "100")]:
        db.sql("UPDATE balance SET units=100;")
        with db.session() as reader, db.session() as writer:
            require(reader.run(f"BEGIN ISOLATION LEVEL {level}; SELECT units FROM balance WHERE account=1"), "100")
            require(writer.run(transfer), "90\n110")
            require(reader.run("SELECT units FROM balance WHERE account=2"), second)
            require(reader.run("COMMIT"), "")
        require(db.sql("SELECT sum(units) FROM balance;"), "200")
        print(level, "two reads", 100 + int(second), "committed total 200")

    require(db.sql(example("transaction", "savepoint")), "1|25")
    with db.session() as c:
        require(c.run("BEGIN; UPDATE balance SET units=91 WHERE account=1; SAVEPOINT item"), "")
        require(c.outcome("UPDATE balance SET units=-2 WHERE account=2"), "23514")
        require(c.outcome("SELECT 1"), "25P02")
        require(c.outcome("ROLLBACK TO item"), "00000")
        require(c.run("SELECT units FROM balance ORDER BY account"), "91\n110")
        require(c.run("RELEASE item; ROLLBACK"), "")
    require(db.sql("SELECT units FROM balance ORDER BY account;"), "90\n110")
    print("23514 then 25P02, recovered to savepoint, outer rollback discarded earlier write")

    with db.session() as a, db.session() as b:
        for c in (a, b):
            require(c.run("BEGIN ISOLATION LEVEL REPEATABLE READ; "
                          "SELECT units FROM balance WHERE account=1"), "90")
        require(a.run("UPDATE balance SET units=89 WHERE account=1; COMMIT"), "")
        require(b.outcome("UPDATE balance SET units=88 WHERE account=1"), "40001")
        require(b.outcome("ROLLBACK"), "00000")
    require(db.sql("SELECT units FROM balance WHERE account=1;"), "89")
    print("REPEATABLE READ same-row writer rejected 40001")

    db.sql("CREATE TABLE duty(id int PRIMARY KEY, active boolean); INSERT INTO duty VALUES(1,true),(2,true);")
    for mode, expected, remaining in [("REPEATABLE READ", "00000", "0"), ("SERIALIZABLE", "40001", "1")]:
        db.sql("UPDATE duty SET active=true;")
        with db.session() as a, db.session() as b:
            for c in (a, b):
                require(c.run(f"BEGIN ISOLATION LEVEL {mode}; SELECT count(*) FROM duty WHERE active"), "2")
            require(a.run("UPDATE duty SET active=false WHERE id=1; COMMIT"), "")
            code = b.outcome("UPDATE duty SET active=false WHERE id=2")
            if code == "00000":
                code = b.outcome("COMMIT")
            else:
                require(b.outcome("ROLLBACK"), "00000")
            require(code, expected)
        require(db.sql("SELECT count(*) FROM duty WHERE active;"), remaining)
        print(mode, "both read two, A committed, B", code, "remaining", remaining)


def cursors(db, example):
    require(db.sql(example("query", "cursor")), "1\n2\n3")
    db.sql("CREATE TABLE ledger_line(id int PRIMARY KEY); INSERT INTO ledger_line VALUES (1),(2);")
    with db.session() as owner, db.session() as other:
        require(owner.run("BEGIN; DECLARE page NO SCROLL CURSOR WITH HOLD FOR "
                          "SELECT id FROM ledger_line ORDER BY id; FETCH 1 FROM page; COMMIT"), "1")
        require(other.outcome("FETCH NEXT FROM page"), "34000")
        require(other.outcome("UPDATE ledger_line SET id=3 WHERE id=2"), "00000")
        require(owner.run("FETCH NEXT FROM page"), "2")
        require(owner.run("CLOSE page; SELECT count(*) FROM pg_cursors WHERE name='page'"), "0")
        require(owner.run("BEGIN; DECLARE locked NO SCROLL CURSOR FOR "
                          "SELECT id FROM ledger_line ORDER BY id FOR UPDATE; MOVE 1 FROM locked; CLOSE locked"), "")
        require(other.outcome("SELECT id FROM ledger_line WHERE id=1 FOR UPDATE NOWAIT"), "55P03")
        require(owner.run("ROLLBACK"), "")
        require(other.outcome("SELECT id FROM ledger_line WHERE id=1 FOR UPDATE NOWAIT"), "00000")
    require(db.sql("SELECT id FROM ledger_line ORDER BY id;"), "1\n3")
    print("savepoint kept position, held cursor session-local 34000, MOVE lock survived CLOSE 55P03")


def expressions(db, example):
    packet = example("query", "collections")
    rows = "1|[]\n2|[null]\n3|[7, null, 7, 2]"
    require(db.sql(packet), rows + "\n" + rows)
    # Dropping the synthetic row by value would also drop real null elements.
    setup = packet.split("SELECT id, to_jsonb")[0]
    wrong = db.sql(setup + """
        SELECT p.id, coalesce(jsonb_agg(u.v ORDER BY u.ord)
            FILTER (WHERE u.v IS NOT NULL),'[]'::jsonb)
        FROM packets p LEFT JOIN LATERAL unnest(p.readings) WITH ORDINALITY AS u(v,ord) ON true
        GROUP BY p.id ORDER BY p.id;""")
    require(wrong, "1|[]\n2|[]\n3|[7, 7, 2]")
    for zone in ("UTC", "Asia/Tokyo"):
        require(db.sql(f"SET TIME ZONE '{zone}';\n" + example("query", "calendar")),
                "2024-03-10|23|f\n2024-11-03|25|f\n2|1")
    require(db.sql(example("query", "operators")), "{1,3}\n{1,2}\n{2}\n{1}\n{2,3}")
    print("real NULL retained, 23/25 hour days, repeated midnight 2 vs 1, six index methods defined")


def constraints(db, example):
    db.sql(example("schema", "periods"))
    for sql, code in [
        ("DELETE FROM license_window WHERE lower(span)='2026-04-01';", "23503"),
        ("INSERT INTO pass VALUES (2,1,'[2026-01-01,2026-04-01)');", "23503"),
        ("INSERT INTO license_window VALUES (1,'[2026-03-30,2026-04-02)');", "23P01"),
    ]:
        db.sql(sql, error=code)
        require(db.sql("TABLE pass;"), "1|1|[2026-03-15,2026-04-15)")
        require(db.sql("SELECT span FROM license_window ORDER BY span;"),
                "[2026-03-01,2026-04-01)\n[2026-04-01,2026-05-01)")
    db.sql("CREATE TABLE ranks(pos int CONSTRAINT unique_pos UNIQUE DEFERRABLE INITIALLY DEFERRED);")
    for boundary in ("COMMIT", "SET CONSTRAINTS unique_pos IMMEDIATE"):
        with db.session() as c:
            require(c.run("BEGIN"), "")
            require(c.outcome("INSERT INTO ranks VALUES(1),(1)"), "00000")
            require(c.run("SELECT count(*) FROM ranks"), "2")
            require(c.outcome(boundary), "23505")
            if boundary != "COMMIT":
                require(c.outcome("ROLLBACK"), "00000")
        require(db.sql("SELECT count(*) FROM ranks;"), "0")
        print("two rows visible before", boundary, "23505, none survived")


def routines(db, example):
    db.sql(example("routines", "cardinality"))
    require(db.sql("SELECT tick_all() IN (1,2);"), "t")
    require(db.sql("TABLE meter ORDER BY id;"), "1|1\n2|1")
    require(db.sql("SELECT try_reset();"), "reset/P0003")
    require(db.sql("TABLE meter ORDER BY id;"), "1|1\n2|1")
    print("one scalar, two effects. P0003 kept local phase but reverted both changes")
    db.sql(example("routines", "phases"))
    db.sql("BEGIN; CALL record_phases('outer',2); COMMIT;", error="2D000")
    require(db.sql("TABLE progress_event;"), "")
    db.sql("CALL record_phases('partial',-1);", error="23514")
    require(db.sql("TABLE progress_event;"), "partial|1")
    db.sql("CALL record_phases('complete',2);")
    require(db.sql("TABLE progress_event ORDER BY 1,2;"), "complete|1\ncomplete|2\npartial|1")
    print("outer wrapper rolled back, top-level failure left phase 1, success committed both")
    db.sql(example("routines", "adjustment"))
    require(db.sql("SELECT post_adjustment(1,10,-3);"), "skipped")
    require(db.sql("TABLE adjustment;"), "1|base|10")
    require(db.sql("SELECT post_adjustment(2,20,5);"), "accepted")
    db.sql("SELECT post_adjustment(1,80,5);", error="23505")
    db.sql("SELECT post_adjustment(3,-1,5);", error="23514")
    require(db.sql("TABLE adjustment ORDER BY batch,kind;"), "1|base|10\n2|base|20\n2|extra|5")
    print("optional rejection retained base, required errors propagated")


def triggers(db, example):
    db.sql(example("routines", "changes"))
    upsert = """INSERT INTO tariff AS t VALUES (1,10),(2,20),(3,35),(4,40)
        ON CONFLICT(id) DO UPDATE SET cents=excluded.cents
        WHERE t.cents IS DISTINCT FROM excluded.cents;"""
    db.sql("BEGIN;\n" + upsert + "\nROLLBACK;", user="tariff_writer")
    require(db.sql("SELECT count(*) FROM tariff_change; SELECT count(*) FROM update_batch;"), "0\n0")
    require(db.sql("TABLE tariff ORDER BY id;"), "1|10\n2|\n3|30")
    for command, counts in [(upsert, "2"), (upsert, "0\n2"),
                            ("UPDATE tariff SET cents=cents;", "0\n2\n4")]:
        db.sql(command, user="tariff_writer")
        require(db.sql("SELECT rows_seen FROM update_batch ORDER BY 1;"), counts)
        require(db.sql("TABLE tariff_change ORDER BY id;"), "2||20\n3|30|35")
    db.sql("UPDATE tariff SET id=8 WHERE id=1;", user="tariff_writer", error="42501")
    require(db.sql("TABLE tariff ORDER BY id;"), "1|10\n2|20\n3|35\n4|40")
    require(db.sql("TABLE tariff_change ORDER BY id;"), "2||20\n3|30|35")
    print("upserts and no-op touched 2/0/4 update rows, actual changes 2/0/0")


def workers(db, example):
    setup, reconcile = example("jobs", "gaps").split("-- Reconcile")
    db.sql(setup)
    require(db.sql(reconcile), "2026-03-08")
    require(db.sql(reconcile), "")
    require(db.sql("TABLE closed_day ORDER BY day;"), "2026-03-07\n2026-03-08\n2026-03-09")
    print("found older missing day, repeat inserted nothing")
    db.sql(example("jobs", "queue"))
    claim = "SELECT * FROM claim_task('{}','2026-01-01 00:00Z')"
    require(db.sql("BEGIN; " + claim.format("aborted") + "; ROLLBACK;"), "1|1")
    with db.session() as a, db.session() as b:
        require(a.run("BEGIN; " + claim.format("first")), "1|1")
        require(b.run("BEGIN; " + claim.format("second")), "2|1")
        require(db.sql(claim.format("busy") + ";"), "")
        require(a.run("COMMIT"), "")
        require(b.run("COMMIT"), "")
    require(db.sql("SELECT * FROM complete_task(1,'aborted',1,'2026-01-01 00:00:30Z');"), "")
    require(db.sql("SELECT generation,claim_id,finished_at IS NULL FROM task WHERE id=1;"), "1|first|t")
    print("rolled-back claim and committed successor both returned 1|1, old claim ID rejected")
    require(db.sql("SELECT * FROM complete_task(2,'second',1,'2026-01-01 00:00:30Z');"), "2")
    require(db.sql("SELECT * FROM complete_task(1,'first',1,'2026-01-01 00:01Z');"), "")
    require(db.sql("SELECT * FROM claim_task('third','2026-01-01 00:01Z');"), "1|2")
    require(db.sql("SELECT * FROM complete_task(1,'first',1,'2026-01-01 00:01:01Z');"), "")
    require(db.sql("SELECT * FROM complete_task(1,'third',1,'2026-01-01 00:01:01Z');"), "")
    require(db.sql("SELECT generation,finished_at IS NULL FROM task WHERE id=1;"), "2|t")
    print("live claim ID with obsolete generation rejected before successful completion")
    require(db.sql("SELECT * FROM complete_task(1,'third',2,'2026-01-01 00:01:01Z');"), "1")
    require(db.sql("SELECT * FROM complete_task(1,'third',2,'2026-01-01 00:01:02Z');"), "")
    require(db.sql("SELECT id,generation,finished_at IS NOT NULL FROM task ORDER BY id;"), "1|2|t\n2|1|t")
    print("distinct claims, empty while busy, expired and stale acknowledgements rejected, replay inert")
