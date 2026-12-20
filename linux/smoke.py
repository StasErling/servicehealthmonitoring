"""Run only on the disposable CI runner created for this branch."""
import json
import os
import subprocess
import time
from urllib.request import Request, urlopen

base = "http://127.0.0.1:8765"


def dashboard():
    with urlopen(base + "/api/v1/dashboard", timeout=5) as r:
        return json.load(r)


def wait_for(expected):
    for _ in range(50):
        machine = dashboard()["machines"][0]
        states = {c["check_id"]: c["status"] for c in machine["checks"]}
        if all(states.get(k) == v for k, v in expected.items()):
            print(machine["hostname"], states, flush=True)
            return
        time.sleep(2)
    raise RuntimeError(f"Expected {expected}, got {states}")


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("CI only")
    with urlopen(base + "/", timeout=5) as r:
        assert b'id="root"' in r.read()
    healthy = {"http": "OK", "service": "OK", "heartbeat": "OK"}
    wait_for(healthy)
    req = Request(base + "/api/v1/settings/check-interval", method="PUT",
                  headers={"Content-Type": "application/json", "Origin": base},
                  data=b'{"check_interval_sec":15}')
    with urlopen(req, timeout=5) as r:
        assert json.load(r)["check_interval_sec"] == 15
    subprocess.run(["sudo", "systemctl", "stop", "shm-sample"], check=True)
    try:
        wait_for({"service": "FAIL", "heartbeat": "FAIL"})
    finally:
        subprocess.run(["sudo", "systemctl", "start", "shm-sample"], check=True)
    wait_for(healthy)
    assert dashboard()["history"]
    subprocess.run(["docker", "compose", "restart", "panel"], check=True)
    for _ in range(20):
        try:
            assert dashboard()["history"]
            print("History available after restart")
            break
        except OSError:
            time.sleep(2)
    else:
        raise RuntimeError("Panel unavailable after restart")
