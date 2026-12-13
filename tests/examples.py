"""Execute the shipped examples and challenge their observable results."""
from collections import Counter
from pathlib import Path
from time import monotonic
from lab import cluster, require
from advanced import snapshots, cursors, expressions, constraints, routines, triggers, workers

ROOT = Path(__file__).resolve().parents[1] / "skills"
seen = set()


def example(owner, name):
    path = ROOT / ("postgres-" + owner) / "references" / (name + ".sql")
    seen.add(path)
    return path.read_text().strip()


def totals(db):
    db.sql(example("query", "orders"))
    expected = ["1|120|100", "2|70|0", "3|0|0"]
    for name in ("grouped", "correlated"):
        sql = example("query", name)
        got = db.sql(sql).splitlines()
        require(Counter(got), Counter(expected))
        require(got, expected)
        print(name, "bag and order", got)
        require(db.sql("CREATE TEMP VIEW result AS " + sql + """
            SELECT attname, atttypid::regtype FROM pg_attribute
            WHERE attrelid='result'::regclass AND attnum>0 ORDER BY attnum;
        """), "id|integer\nitems|bigint\npaid|bigint")
    for name, result in [("presence", "1\n1"), ("latest", "1|2\n1|2")]:
        pair = example("query", name)
        left, right, end = pair.split(";")
        require(end, "")
        for statement in (left, right):
            require(db.sql(statement + ";"), result.splitlines()[0])
        print(name, "both alternatives", result.splitlines()[0])

    raw = """SELECT o.id, coalesce(sum(l.amount),0), coalesce(sum(p.amount),0)
             FROM orders o LEFT JOIN line l ON l.order_id=o.id
             LEFT JOIN captured p ON p.order_id=o.id GROUP BY o.id ORDER BY o.id;"""
    distinct = """SELECT o.id,
                    coalesce((SELECT sum(amount) FROM line WHERE order_id=o.id),0),
                    coalesce((SELECT sum(DISTINCT amount) FROM captured WHERE order_id=o.id),0)
                  FROM orders o ORDER BY o.id;"""
    for sql, first in [(raw,"1|240|300"), (distinct,"1|120|50")]:
        got = db.sql(sql).splitlines()
        require(got,[first,*expected[1:]])
        require(Counter(got)==Counter(expected), False)
        print("caught",got)
    grouped = example("query","grouped").removesuffix(";")
    repeated = db.sql(f"({grouped}) UNION ALL SELECT 1,120,100;").splitlines()
    require(set(repeated),set(expected))
    require(Counter(repeated)==Counter(expected),False)
    reversed_rows = db.sql(grouped+" DESC;").splitlines()
    require(Counter(reversed_rows),Counter(expected))
    require(reversed_rows==expected,False)
    print("caught extra duplicate and order-only mutation")

    # A single paid order cannot distinguish partitioned from global ranking.
    db.sql("INSERT INTO payment VALUES (5,3,10,'captured'),(6,1,1,'captured');")
    for name, result in [("presence", "1\n3"), ("latest", "1|6\n3|5")]:
        left, right, end = example("query", name).split(";")
        require(end, "")
        for statement in (left, right):
            require(db.sql(statement + ";"), result)
    global_rank = """SELECT order_id, id FROM (
        SELECT order_id, id, row_number() OVER (ORDER BY id DESC) AS position
        FROM captured
    ) AS numbered WHERE position=1 ORDER BY order_id;"""
    require(db.sql(global_rank),"1|6")
    print("caught missing partition: expected 1|6 and 3|5, got 1|6")


def integrity(db):
    db.sql(example("schema","integrity"))
    state = "SELECT * FROM enrollment ORDER BY campus, learner;"
    for stmt, code in [
        ("INSERT INTO enrollment VALUES (1,41,8);","23503"),
        ("UPDATE enrollment SET workshop_no=8 WHERE campus=1;","23503"),
        ("DELETE FROM workshop WHERE campus=1;","23001"),
        ("INSERT INTO enrollment VALUES (1,40,7);","23505"),
        ("INSERT INTO enrollment VALUES (1,42,NULL);","23502"),
    ]:
        db.sql(stmt,error=code)
        require(db.sql(state), "1|40|7\n2|40|8")
        require(db.sql("SELECT * FROM workshop ORDER BY campus;"),"1|7\n2|8")
    print("without FK",require(db.sql("""
        BEGIN;
        ALTER TABLE enrollment DROP CONSTRAINT own_workshop;
        INSERT INTO enrollment VALUES (1,41,8) RETURNING *;
        ROLLBACK;"""),"1|41|8"))
    require(db.sql(state),"1|40|7\n2|40|8")


def blocked(a,b):
    until = monotonic()+5
    while a.run(f"SELECT {a.pid}=ANY(pg_blocking_pids({b.pid}))") != "t":
        if monotonic()>until:
            raise TimeoutError("Expected blocking edge absent")
    print("observed wait",b.pid,"on",a.pid)


def race(db):
    setup, admission = example("transaction","stock").split("-- Admission")
    db.sql(setup)
    for sql, finish, second in [(admission,"COMMIT",""),(admission,"ROLLBACK","0"),
                               ("UPDATE stock SET remaining=0 WHERE id=1 RETURNING remaining",
                                "COMMIT","0")]:
        db.sql("UPDATE stock SET remaining=1;")
        with db.session() as a, db.session() as b:
            for c in (a,b):
                require(c.run("BEGIN; SELECT remaining FROM stock"),"1")
            print("A and B read 1. A returned",require(a.run(sql),"0"))
            b.send(sql)
            blocked(a,b)
            require(a.run(finish),"")
            print("A",finish,"B returned",repr(require(b.read(),second)))
            require(b.run("COMMIT"),"")
        print("B committed. Fresh view",require(db.sql("TABLE stock;"),"1|0"))
    print("caught stale assignment by two success replies despite final zero")


def roles(db):
    db.sql(example("transaction","tenant"))
    with db.session("reader_app") as app:
        who = app.run("SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user")
        require(who,"reader_app|f|f")
        print(who,"backend",app.pid)
        for tenant, note, end in [(1,"one","COMMIT"),(2,"two","ROLLBACK")]:
            require(app.run("SELECT count(*) FROM tenant_note"),"0")
            require(app.run(f"BEGIN; SET LOCAL app.tenant='{tenant}'; SELECT note FROM tenant_note"),note)
            require(app.run(f"INSERT INTO tenant_note VALUES ({tenant},'mine') RETURNING tenant"),str(tenant))
            require(app.run(end),"")
            require(app.run("SELECT count(*) FROM tenant_note"),"0")
            require(app.run("SELECT pg_backend_pid()"),app.pid)
            print("scope",tenant,note,end,"then no rows")
    db.sql("BEGIN; SET LOCAL app.tenant='1'; INSERT INTO tenant_note VALUES (2,'wrong');",
           user="reader_app",error="42501")
    print("owner sees",require(db.sql("TABLE tenant_note ORDER BY tenant,note;"),"1|mine\n1|one\n2|two"))


def migrate(db):
    script = example("migration","labels")
    blocks = {}
    for mark in ("Verify","Validate","Require","Batch","Expand","Legacy"):
        script, blocks[mark] = script.split("-- " + mark + "\n")
    require(script,"")
    db.sql(blocks["Legacy"])
    old_read = "SELECT id,label FROM parcel ORDER BY id;"
    require(db.sql(old_read),"1|A\n2|B\n3|C")
    db.sql(blocks["Expand"])
    require(db.sql(old_read),"1|A\n2|B\n3|C")
    batch = blocks["Batch"]
    require(db.sql(blocks["Verify"]),"3")
    with db.session() as job:
        # Simulate interruption before the batch commit by closing its session.
        require(sorted(job.run("BEGIN;\n"+batch).splitlines()),["1","2"])
    print("lost worker, still missing",require(db.sql(blocks["Verify"]),"3"))
    with db.session() as job, db.session() as old:
        require(sorted(job.run("BEGIN;\n"+batch).splitlines()),["1","2"])
        old.send("UPDATE parcel SET label='Fresh' WHERE id=1 RETURNING label")
        blocked(job,old)
        require(job.run("COMMIT"),"")
        require(old.read(),"Fresh")
    print("legacy update after wait",require(db.sql("SELECT * FROM parcel WHERE id=1;"),"1|Fresh|fresh"))
    db.sql("INSERT INTO parcel(id,label) VALUES (4,'Late');")
    print("retry without cursor",require(db.sql(batch),"3"))
    require(db.sql(batch),"")
    require(db.sql(blocks["Verify"]),"0")
    db.sql(blocks["Require"])
    db.sql(blocks["Validate"])
    db.sql(blocks["Validate"])
    require(db.sql("SELECT convalidated,conenforced FROM pg_constraint WHERE "
                   "conrelid='parcel'::regclass AND conname='present';"),"t|t")
    require(db.sql("UPDATE parcel SET label='New' WHERE id=2 RETURNING display_label;"),"new")
    require(db.sql("INSERT INTO parcel(id,label) VALUES (5,'Old') RETURNING label;"),"Old")
    require(db.sql(old_read),"1|Fresh\n2|New\n3|C\n4|Late\n5|Old")
    print("mixed clients",require(db.sql("TABLE parcel ORDER BY id;"),
                                  "1|Fresh|fresh\n2|New|new\n3|C|c\n4|Late|late\n5|Old|old"))
    require(db.sql(blocks["Verify"]),"0")
    print("without trigger, stale rows",require(db.sql("""BEGIN;
        ALTER TABLE parcel DISABLE TRIGGER keep_label;
        UPDATE parcel SET label='Again' WHERE id=1;
        """+blocks["Verify"]+"ROLLBACK;"),"1"))
    require(db.sql(blocks["Verify"]),"0")


if __name__ == "__main__":
    with cluster() as server:
        for check in (totals,integrity,race,roles,migrate):
            check(server)
            print("PASS",check.__name__,flush=True)
        for check in (snapshots, cursors, expressions, constraints, routines, triggers, workers):
            check(server, example)
            print("PASS", check.__name__, flush=True)
        require(seen,set(ROOT.rglob("*.sql")))
        print("PASS all",len(seen),"SQL files")
