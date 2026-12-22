#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose version
if [[ ! -e .env ]]; then
  (umask 077; python3 - <<'PY'
import secrets
with open(".env","x") as f:
    for name in ("DB_PASSWORD","SHM_AGENT_TOKEN"):
        print(name+"="+secrets.token_hex(32),file=f)
PY
  )
fi
docker compose up --build -d --wait
id shm-agent >/dev/null 2>&1 || sudo useradd --system --home-dir /var/lib/shm-agent --shell /usr/sbin/nologin shm-agent
id shm-sample >/dev/null 2>&1 || sudo useradd --system --home-dir /var/lib/shm-sample --shell /usr/sbin/nologin shm-sample
sudo install -d /opt/shm/agent/checks
sudo install -m 644 agent/*.py /opt/shm/agent/
sudo install -m 644 agent/checks/*.py /opt/shm/agent/checks/
sudo install -m 644 linux/sample.py /opt/shm/
sudo python3 -m venv /opt/shm/venv
sudo /opt/shm/venv/bin/python -m pip install 'requests>=2.32,<3'
sudo install -d -m 700 -o shm-agent -g shm-agent /var/lib/shm-agent/config
sudo python3 - <<'PY'
import json, os, shutil
from pathlib import Path
path = Path("/var/lib/shm-agent/config/agent_config.json")
if not path.exists():
    config = json.loads(Path("linux/agent.example.json").read_text())
    config["token"] = dict(line.split("=",1) for line in Path(".env").read_text().splitlines() if "=" in line)["SHM_AGENT_TOKEN"]
    os.umask(0o077)
    path.write_text(json.dumps(config))
    shutil.chown(path, user="shm-agent", group="shm-agent")
PY
sudo install -m 644 linux/shm-*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now shm-sample.service shm-agent.service
curl -fsS --retry 10 --retry-connrefused --retry-delay 2 http://127.0.0.1:8765/api/v1/dashboard
