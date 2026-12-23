"""Приём отчётов от агента. Тонкий контроллер, логика в сервисе."""
import os
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_agent_report_service
from app.schemas.agent import Report

router = APIRouter(prefix="/api/v1", tags=["agent"])

READ_INTERVAL = text("SELECT check_interval_sec FROM monitoring_settings WHERE singleton")


@router.post("/agent/report")
async def report(
    body: Report,
    db: AsyncSession = Depends(get_db),
    service=Depends(get_agent_report_service),
):
    # 1. Проверка токена (глобальный ENV)
    secret = os.environ.get("SHM_AGENT_TOKEN")
    if not secret or body.machine_id != os.getenv("SHM_MACHINE_ID") or not secrets.compare_digest(
        body.token.get_secret_value().encode(), secret.encode()
    ):
        raise HTTPException(403, "Неизвестный агент")

    mid = int(body.machine_id)

    # 2-5. Валидация, запись, дедуп, last_seen
    try:
        await service.process(body, mid)
    except ValueError as e:
        raise HTTPException(422, str(e))

    interval = await db.scalar(READ_INTERVAL)
    await db.commit()
    return {"status": "accepted", "config_update": {"check_interval_sec": interval}}