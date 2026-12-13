"""Disposable PostgreSQL. The only SQL channel is docker exec on our new ID."""
import os
import re
import selectors
import subprocess as sp
import time
from contextlib import contextmanager

IMAGE = "postgres:18.7-bookworm"
PSQL = ["psql", "-XqAt", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=sqlstate",
        "-U", "postgres", "-h", "/var/run/postgresql", "-d", "postgres"]


def require(actual, expected):
    if actual != expected:
        raise AssertionError(f"got {actual!r}, expected {expected!r}")
    return actual


class Server:
    def __init__(self, docker, cid):
        self.prefix = [*docker, "exec", "-i", "-u", "postgres", cid]

    def sql(self, statement, *, error=None, flags=(), user="postgres", timeout=45):
        args = PSQL.copy()
        args[args.index("-U")+1] = user
        r = sp.run([*self.prefix, *args, *flags, "-f", "-"], input=statement + "\n",
                   text=True, capture_output=True, timeout=timeout)
        if error:
            require(r.returncode, 3)
            require(re.findall(r"ERROR:\s+([0-9A-Z]{5})\b", r.stderr), [error])
            print("rejected", error, statement.strip()[:120])
        elif r.returncode:
            raise RuntimeError((r.stderr, statement[:400], r.stdout[-300:]))
        return r.stdout.strip()

    def session(self, user="postgres"):
        return Session(self.prefix, user)


class Session:
    """Controlled protocol for these trusted fixtures with short, one-line rows."""
    def __init__(self, prefix, user):
        args = PSQL.copy()
        args[args.index("-U")+1] = user
        self.proc = sp.Popen([*prefix, *args], stdin=sp.PIPE, stdout=sp.PIPE,
                             stderr=sp.STDOUT, bufsize=0)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.proc.stdout, selectors.EVENT_READ)
        self.pending = b""
        self.pid = self.run("SELECT pg_backend_pid()")
        if not self.pid.isdigit():
            raise RuntimeError(self.pid)

    def send(self, statement):
        self.proc.stdin.write((statement + ";\n\\echo __end__\n").encode())

    def read(self):
        deadline = time.monotonic() + 12
        while b"__end__\n" not in self.pending:
            if not self.selector.select(max(0, deadline-time.monotonic())):
                raise TimeoutError(self.pending)
            data = self.proc.stdout.read(8192)
            if not data:
                raise RuntimeError(self.pending)
            self.pending += data
        out, _, self.pending = self.pending.partition(b"__end__\n")
        return out.decode().strip()

    def run(self, statement):
        self.send(statement)
        return self.read()

    def outcome(self, statement):
        """One statement, including a possible rejection, on the same connection."""
        self.proc.stdin.write(("\\set ON_ERROR_STOP off\n" + statement +
                               ";\n\\echo state :SQLSTATE\n\\set ON_ERROR_STOP on\n"
                               "\\echo __end__\n").encode())
        fields = re.findall(r"^state ([0-9A-Z]{5})$", self.read(), re.M)
        require(len(fields), 1)
        return fields[0]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.proc.stdin.close()
        self.selector.close()
        self.proc.wait(timeout=15)
        self.proc.stdout.close()
        if not exc[0]:
            require(self.proc.returncode, 0)


@contextmanager
def cluster():
    if os.environ.get("DOCKER_HOST"):
        raise RuntimeError("Use an explicit local Docker context without DOCKER_HOST")
    ctx = sp.check_output(["docker", "context", "show"], text=True).strip()
    endpoint = sp.check_output(["docker", "context", "inspect", ctx, "--format",
                                "{{.Endpoints.docker.Host}}"], text=True).strip()
    if not endpoint.startswith("unix:///"):
        raise RuntimeError("Select a local Docker Unix socket")
    docker = ["docker", "--context", ctx]
    image = sp.check_output([*docker, "image", "inspect", IMAGE, "--format", "{{.Id}}"],
                            text=True).strip()
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise RuntimeError("Missing local image")
    cid = sp.check_output([*docker, "run", "--rm", "--pull=never", "--network=none",
                           "-d", "-e", "POSTGRES_HOST_AUTH_METHOD=trust", image,
                           "-c", "shared_preload_libraries=pg_stat_statements",
                           "-c", "statement_timeout=30000", "-c", "lock_timeout=8000",
                           "-c", "jit=off", "-c", "max_parallel_workers_per_gather=0",
                           "-c", "timezone=UTC"], text=True).strip()
    if not re.fullmatch("[0-9a-f]{64}", cid):
        raise RuntimeError("Unexpected container ID")
    try:
        server = Server(docker, cid)
        require(sp.check_output([*docker, "inspect", "-f", "{{.HostConfig.NetworkMode}}",
                                 cid], text=True).strip(), "none")
        for _ in range(160):
            if sp.run([*server.prefix, "sh", "-c",
                       'test "$(cat /proc/1/comm)" = postgres && pg_isready -q -h /var/run/postgresql'],
                      timeout=5).returncode == 0:
                break
            time.sleep(.25)
        else:
            raise TimeoutError("PostgreSQL startup")
        require(server.sql("SELECT current_setting('server_version_num'), current_database(), "
                           "current_user, inet_server_addr() IS NULL, pg_is_in_recovery();"),
                "180007|postgres|postgres|t|f")
        print("image", image, "network none, private socket", flush=True)
        print(server.sql("SELECT version(); SELECT name,setting,unit FROM pg_settings "
                         "WHERE name IN ('shared_buffers','work_mem','wal_level','fsync',"
                         "'shared_preload_libraries','random_page_cost','TimeZone','jit',"
                         "'max_parallel_workers_per_gather','autovacuum','block_size',"
                         "'default_transaction_isolation','server_encoding','lc_collate',"
                         "'lock_timeout','statement_timeout') ORDER BY 1;"))
        yield server
    finally:
        sp.run([*docker, "rm", "-f", "-v", cid], check=True, stdout=sp.DEVNULL)
