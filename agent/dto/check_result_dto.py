from dataclasses import dataclass
from datetime import datetime


@dataclass
class CheckResultDTO:
    """Результат выполнения одной проверки."""
    check_id: str
    status: str              # "OK" | "FAIL" | "ERROR"
    message: str
    executed_at: datetime    # Время выполнения (для оценки свежести на сервере)
