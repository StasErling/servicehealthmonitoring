from dataclasses import dataclass, field
from typing import Optional, List
from agent.dto.check_config_dto import CheckConfigDTO


@dataclass
class ConfigUpdateDTO:
    """Обновление конфигурации от центра."""
    check_interval_sec: Optional[int] = None
    checks: Optional[List[CheckConfigDTO]] = None


@dataclass
class ServerResponseDTO:
    """Ответ центрального сервера на отчет агента."""
    status: str                      # "accepted" | "error"
    message: Optional[str] = None
    config_update: Optional[ConfigUpdateDTO] = None