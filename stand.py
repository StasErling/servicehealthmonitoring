"""Local Windows stand. Launch from repository root with .venv/Scripts/python stand.py."""
import asyncio
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import asyncpg
import uvicorn

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
RUN = ROOT / ".runtime"
BIN = RUN / "node_modules/@embedded-postgres/windows-x64/native/bin"
PG = RUN / "pgdata"
ORIGIN = "http://127.0.0.1:8765"
PORT = 55437
TOKEN = secrets.token_hex(32)
CHECKS = [
    dict(check_id="orders", check_type="http", target="http://127.0.0.1:8766/health", expected_http_code=200),
    dict(check_id="dashboard", check_type="http", target=ORIGIN+"/api/v1/machines/", expected_http_code=200),
    dict(check_id="heartbeat", check_type="file", target=".runtime/heartbeat", max_age_sec=30),
]


def postgres(*args):
    subprocess.run([BIN / "pg_ctl.exe", "-D", PG, "-w", *args], check=True)


def start_database():
    password = RUN / "pg-password"
    if not (PG / "PG_VERSION").exists():
        password.write_text(secrets.token_hex(24), encoding="ascii")
        subprocess.run([BIN / "initdb.exe", "-D", PG, "-U", "shm",
                        "--pwfile=" + str(password), "-A", "scram-sha-256",
                        "--no-locale", "-E", "UTF8"], check=True)
    dsn = f"postgresql://shm:{password.read_text().strip()}@127.0.0.1:{PORT}/postgres"
    os.environ.update(DATABASE_URL=dsn.replace("postgresql:", "postgresql+asyncpg:"),
                      FRONTEND_URL=ORIGIN, SHM_LOCAL_ORIGIN=ORIGIN, SHM_AGENT_TOKEN=TOKEN)
    if subprocess.run([BIN / "pg_ctl.exe", "-D", PG, "status"]).returncode == 0:
        print("Existing local PostgreSQL instance")
    else:
        postgres("-l", RUN / "postgres.log", "-o", f"-p {PORT} -h 127.0.0.1", "start")
    return dsn


async def prepare(dsn):
    db = await asyncpg.connect(dsn)
    try:
        async with db.transaction():
            if not await db.fetchval("SELECT to_regclass('public.machines')"):
                await db.execute(Path("database/migrations/001_initial_schema.sql").read_text(encoding="utf8"))
            await db.execute(Path("database/migrations/002_reporting.sql").read_text(encoding="utf8"))
            mid = await db.fetchval("SELECT id FROM machines WHERE hostname='practice-win-01'")
            if mid is None:
                mid = await db.fetchval("INSERT INTO machines(hostname) VALUES('practice-win-01') RETURNING id")
            os.environ["SHM_MACHINE_ID"] = str(mid)
            interval = await db.fetchval("SELECT check_interval_sec FROM monitoring_settings")
            for check in CHECKS:
                if not await db.fetchval("SELECT 1 FROM config WHERE machine_id=$1 AND config->>'check_id'=$2",
                                         mid, check["check_id"]):
                    await db.execute("INSERT INTO config(machine_id,type,config) VALUES($1,$2,$3)",
                                     mid, check["check_type"], json.dumps(dict(check,interval_sec=interval)))
            return interval
    finally:
        await db.close()


class PracticeService(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response((503 if failed.is_set() else 200) if self.path == "/health" else 404)
        self.end_headers()


failed = threading.Event()
wake = threading.Event()
stop = threading.Event()


def worker(interval):
    from agent.main import AgentConfig, CheckConfig, run_checks, send_report, extract_config_update
    cfg = AgentConfig(machine_id=os.environ["SHM_MACHINE_ID"], server_url=ORIGIN,
                      token=TOKEN, check_interval_sec=interval, checks=[CheckConfig(**c) for c in CHECKS])
    while not stop.is_set():
        wake.clear()
        results = run_checks(cfg)
        response = send_report(ORIGIN, cfg.machine_id, TOKEN, results)
        update = extract_config_update(response)
        if update:
            cfg.check_interval_sec = update["check_interval_sec"]
        print("Agent:", response.get("status"), [r.status for r in results], cfg.check_interval_sec, flush=True)
        wake.wait(cfg.check_interval_sec)


def serve(interval):
    from app.main import app
    from fastapi import Request, HTTPException
    from fastapi.responses import FileResponse
    from fastapi.staticfiles import StaticFiles
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])

    @app.get("/control")
    def control():
        return FileResponse("control.html")

    @app.post("/control/{action}")
    def change(action: str, request: Request):
        if request.headers.get("origin") != ORIGIN:
            raise HTTPException(403)
        if action == "fail":
            failed.set()
        elif action == "restore":
            failed.clear()
        elif action != "check":
            raise HTTPException(404)
        wake.set()
        return {"code": 503 if failed.is_set() else 200}

    app.mount("/", StaticFiles(directory="frontend/dist", html=True))
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8765, log_level="warning"))
    def start_agent():
        while not server.started:
            if stop.wait(.2):
                return
        threading.Thread(target=worker, args=(interval,), daemon=True).start()
        if "--open" in sys.argv:
            import webbrowser
            webbrowser.open(ORIGIN)
            webbrowser.open(ORIGIN + "/control")
        while not stop.wait(5):
            (RUN / "heartbeat").touch()

    with ThreadingHTTPServer(("127.0.0.1",8766), PracticeService) as service:
        (RUN / "heartbeat").touch()
        threading.Thread(target=service.serve_forever, daemon=True).start()
        threading.Thread(target=start_agent, daemon=True).start()
        print(ORIGIN, ORIGIN+"/control", flush=True)
        try:
            server.run()
        finally:
            stop.set()
            wake.set()
            service.shutdown()


if __name__ == "__main__":
    import msvcrt
    with (RUN / "stand.lock").open("a+b") as lock:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        dsn = start_database()
        try:
            serve(asyncio.run(prepare(dsn)))
        finally:
            postgres("-m", "fast", "stop")
