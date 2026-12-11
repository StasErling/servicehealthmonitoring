from dataclasses import dataclass
from typing import Optional


@dataclass
class CheckConfigDTO:
    """Конфигурация одной проверки."""
    check_id: str
    check_type: str          # "systemd" | "http" | "file"
    target: str              # Имя службы, URL или путь к файлу
    timeout_sec: int
    max_age_sec: Optional[int] = None       # Только для file
    expected_http_code: Optional[int] = None  # Только для http
