"""Switch a Compose deployment. State contains a SHA, public settings and a test row only."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.request import Request, urlopen

from monitor import Monitor

here = Path(__file__).resolve().parent
work = Path(os.getenv("DEPLOY_STATE", ".evidence")).resolve()
work.mkdir(exist_ok=True, parents=True)
state = work / "healthy.json"
port = int(os.getenv("HTTP_PORT", "8080"))
url = f"http://127.0.0.1:{port}/api"
timeout = int(os.getenv("READY_TIMEOUT", "240"))
project = os.getenv("COMPOSE_PROJECT_NAME", "selab6")
compose = ["docker", "compose", "-p", project, "-f", str(here.parent / "docker-compose.prod.yml")]


def run(*args, capture=False, limit=180):
    result = subprocess.run(args, check=True, timeout=limit, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def api(path, instructor=None, payload=None):
    headers = {"Content-Type": "application/json"}
    if instructor is not None:
        headers["X-Demo-User-Id"] = str(instructor)
    data = json.dumps(payload).encode() if payload else None
    with urlopen(Request(url + path, data=data, headers=headers), timeout=5) as response:
        if response.status != 200:
            raise RuntimeError(f"{path} HTTP {response.status}")
        return json.load(response)


def select(release):
    os.environ.update(VERSION=release["sha"], DB_HOST=release["db_host"],
                      IMAGE_ROOT=release["root"])


def ready():
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        ids = run(*compose, "ps", "-aq", "backend", capture=True, limit=15).split()
        statuses = run("docker", "inspect", "--format",
                       "{{.State.Status}} {{.State.Health.Status}}", *ids,
                       capture=True, limit=15).splitlines() if ids else []
        if statuses != last:
            print("Readiness:", statuses, flush=True)
            last = statuses
        if statuses == ["running healthy"] * 3:
            return
        if any(s.startswith(("dead", "exited")) for s in statuses):
            raise RuntimeError("backend stopped before becoming ready")
        time.sleep(3)
    raise TimeoutError(f"not all three backends became healthy in {timeout}s")


def verify(release, row):
    # Allow the three-second resolver cache to expire before testing public traffic.
    time.sleep(4)
    seen = set()
    for _ in range(21):
        reply = api("/whoami")
        if reply.get("version") != release["sha"]:
            raise RuntimeError(f"unexpected version: {reply}")
        seen.add(reply["instance"])
        if len(seen) == 3:
            break
        time.sleep(.22)
    if len(seen) != 3:
        raise RuntimeError(f"only {len(seen)} instances answered through Nginx")
    print("GET /api/whoami 200", reply, "instances", sorted(seen))
    if row is None:
        owner = next(u["id"] for u in api("/users") if u["role"] == "INSTRUCTOR")
        payload = {"code": "CI-" + str(time.time_ns())[-15:], "title": "آزمون ماندگاری درس"}
        created = api("/courses", owner, payload)
        row = dict(payload, id=created["id"], owner=owner)
        print("POST /api/courses 200", row["id"], row["code"])
    result = api("/courses/" + str(row["id"]), row["owner"])
    if any(result.get(key) != row[key] for key in ("id","code","title")):
        raise RuntimeError("stored course does not match")
    print(f'GET /api/courses/{row["id"]} 200 code={result["code"]} title={result["title"]}')
    return row


def switch(release, row, replace):
    select(release)
    print("Starting", release["sha"], "database host", release["db_host"], flush=True)
    if replace:
        run(*compose, "stop", "-t", "10", "backend")
        run(*compose, "rm", "-f", "backend")
    run(*compose, "up", "--no-build", "-d", "--wait", "--wait-timeout", "90", "db")
    # A fresh database must be seeded by exactly one copy of the application.
    if not replace:
        run(*compose, "up", "--no-build", "--no-deps", "-d", "--scale", "backend=1",
            "--wait", "--wait-timeout", str(timeout), "backend", limit=timeout + 20)
        print("Initial backend healthy; database initialized")
    run(*compose, "up", "--no-build", "--no-deps", "-d", "--scale", "backend=3", "backend")
    ready()
    run(*compose, "up", "-d", "--no-build", "--no-deps", "nginx")
    return verify(release, row)


def record(release, row):
    temp = work / "healthy.tmp"
    temp.write_text(json.dumps(dict(release, row=row), ensure_ascii=False))
    temp.replace(state)
    print("Healthy release recorded:", release["sha"], flush=True)


def main():
    sha = sys.argv[1]
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError("use a full commit SHA")
    previous = json.loads(state.read_text()) if state.exists() else None
    host = "db" if "--bootstrap" in sys.argv else json.loads((here / "release.json").read_text())["db_host"]
    target = {"sha": sha, "db_host": host, "root": os.environ["IMAGE_ROOT"]}
    select(target)
    # Pull first so that broken downloads cannot take a healthy release offline.
    if os.getenv("LOCAL_IMAGES") != "1":
        run(*compose, "pull", "backend", "nginx", "db", limit=480)
    if previous is None:
        try:
            record(target, switch(target, None, False))
        except Exception:
            print("First release failed. No healthy release to restore.")
            raise
        return
    select(previous)
    ready()
    row = verify(previous, previous["row"])
    print("Saved previous version and settings:", previous["sha"], previous["db_host"], flush=True)
    with Monitor(url + "/whoami", work / "requests.csv"):
        try:
            start = time.monotonic()
            record(target, switch(target, row, True))
            print(f"Switch and smoke test: {time.monotonic() - start:.2f}s")
        except Exception as error:
            print("DEPLOY FAILED:", error, flush=True)
            try:
                switch(previous, row, True)
                print("ROLLBACK OK:", previous["sha"], "course", row["code"], flush=True)
            except Exception as recovery:
                print("ROLLBACK FAILED:", recovery, flush=True)
                raise
            raise SystemExit(1)


if __name__ == "__main__":
    main()
