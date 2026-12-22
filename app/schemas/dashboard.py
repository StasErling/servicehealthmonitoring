from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CheckStatus(BaseModel):
    check_id: str
    check_type: Literal["http", "systemd", "file"]
    target: str = Field(min_length=1)
    interval_sec: int = Field(gt=0)
    stale_after_sec: int = Field(gt=0)
    executed_at: datetime | None
    status: Literal["OK", "FAIL", "ERROR"] | None
    message: str
    freshness: str


class MachineStatusResponseDto(BaseModel):
    id: int
    hostname: str
    last_seen: datetime | None
    connection: str
    checks: list[CheckStatus]


class HistoryPoint(BaseModel):
    timestamp: datetime
    ok: int
    fail: int
    error: int


class Dashboard(BaseModel):
    machines: list[MachineStatusResponseDto]
    history: list[HistoryPoint]
