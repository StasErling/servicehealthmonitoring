from dataclasses import dataclass
from typing import List
from agent.dto.check_config_dto import CheckConfigDTO


@dataclass
class AgentConfigDTO:
    """Полная конфигурация агента (может обновляться от центра)."""
    machine_id: str
    server_url: str
    token: str
    check_interval_sec: int
    checks: List[CheckConfigDTO]
