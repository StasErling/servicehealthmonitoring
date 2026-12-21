from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class CheckResultDto(BaseModel):
    check_id: str
    status: str  # "OK" | "FAIL" | "ERROR"
    message: str
    executed_at: datetime

class AgentReportRequestDto(BaseModel):
    machine_id: str
    token: str
    timestamp: datetime
    results: List[CheckResultDto]

class ConfigUpdateDto(BaseModel):
    check_interval_sec: Optional[int] = None

class AgentReportResponseDto(BaseModel):
    status: str  # "accepted" | "error"
    message: Optional[str] = None
    config_update: Optional[ConfigUpdateDto] = None