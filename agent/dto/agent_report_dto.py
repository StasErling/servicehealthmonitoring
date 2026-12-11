from dataclasses import dataclass
from datetime import datetime
from typing import List
from agent.dto.check_result_dto import CheckResultDTO


@dataclass
class AgentReportDTO:
    """Отчет, который агент отправляет на центральный сервер."""
    machine_id: str
    token: str
    timestamp: datetime
    results: List[CheckResultDTO]
