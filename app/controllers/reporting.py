"""Report ingestion. Local stand binds to loopback only."""
import os
import secrets
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import text

from app.database import get_db

router = APIRouter(prefix="/api/v1")
read_interval = text("SELECT check_interval_sec FROM monitoring_settings WHERE singleton")


class Result(BaseModel):
    check_id: str
    status: Literal["OK", "FAIL", "ERROR"]
    message: str = Field(max_length=4096)
    executed_at: float = Field(gt=0, le=4102444800)


class Report(BaseModel):
    machine_id: str
    token: SecretStr
    timestamp: float = Field(gt=0, le=4102444800)
    results: list[Result] = Field(min_length=1, max_length=500)


class Interval(BaseModel):
    check_interval_sec: Literal[15, 20, 30, 60]

# new/correct version in app/controllers/agent_controller.py
# @router.post("/agent/report")
# async def report(body: Report, db=Depends(get_db)):
#     secret = os.environ.get("SHM_AGENT_TOKEN")
#     if not secret or body.machine_id != os.getenv("SHM_MACHINE_ID") or not secrets.compare_digest(
#         body.token.get_secret_value().encode(), secret.encode()
#     ):
#         raise HTTPException(403, "Неизвестный агент")
#     mid = int(body.machine_id)
#     rows = await db.execute(text("""
#         SELECT config->>'check_id', type FROM config WHERE machine_id=:mid
#     """), {"mid": mid})
#     types = dict(rows.all())
#     ids = {r.check_id for r in body.results}
#     if not ids <= types.keys() or len(ids) != len(body.results):
#         raise HTTPException(422, "Неизвестная или повторная проверка")
#     now = datetime.now(timezone.utc)
#     if any(r.executed_at > now.timestamp() + 30 for r in body.results):
#         raise HTTPException(422, "Проверьте часы агента")
#     await db.execute(text("""
#         INSERT INTO check_results(machine_id, type, check_id, status, comment, timestamp)
#         VALUES (:mid,:kind,:cid,:status,:message,:at)
#     """), [dict(mid=mid, kind=types[r.check_id], cid=r.check_id, status=r.status,
#                message=r.message, at=datetime.fromtimestamp(r.executed_at, timezone.utc))
#            for r in body.results])
#     await db.execute(text("UPDATE machines SET last_seen=now() WHERE id=:mid"), {"mid": mid})
#     interval = await db.scalar(read_interval)
#     await db.commit()
#     return {"status": "accepted", "config_update": {"check_interval_sec": interval}}
#

@router.get("/settings/check-interval")
async def interval(db=Depends(get_db)):
    return {"check_interval_sec": await db.scalar(read_interval)}


@router.put("/settings/check-interval")
async def change(body: Interval, request: Request, db=Depends(get_db)):
    if not os.getenv("SHM_LOCAL_ORIGIN") or request.headers.get("origin") != os.getenv("SHM_LOCAL_ORIGIN"):
        raise HTTPException(403, "Изменение доступно только с локальной панели")
    params = {"seconds": body.check_interval_sec}
    await db.execute(text("UPDATE monitoring_settings SET check_interval_sec=:seconds WHERE singleton"), params)
    await db.execute(text("""
        UPDATE config SET config=jsonb_set(config,'{interval_sec}',to_jsonb(CAST(:seconds AS integer)))
    """), params)
    await db.commit()
    return body
