import json
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class CheckConfig:
    """Конфигурация одной проверки."""
    check_id: str
    check_type: str          # "systemd" | "http" | "file"
    target: str              # Имя службы, URL или путь к файлу
    timeout_sec: int
    max_age_sec: Optional[int] = None       # Только для file
    expected_http_code: Optional[int] = None  # Только для http


@dataclass
class AgentConfig:
    """Полная конфигурация агента."""
    machine_id: str
    server_url: str
    token: str
    check_interval_sec: int
    checks: List[CheckConfig]


@dataclass
class CheckResult:
    """Результат выполнения одной проверки."""
    check_id: str
    status: str              # "OK" | "FAIL" | "ERROR"
    message: str
    executed_at: float       # Абсолютное время (timestamp)


def load_config(path: str) -> AgentConfig:
    """Загрузить конфигурацию из JSON-файла."""
    # TODO: Открыть файл path
    # TODO: Распарсить JSON
    # TODO: Преобразовать в AgentConfig (включая список checks)
    # TODO: Обработать FileNotFoundError, JSONDecodeError
    pass


def save_config(path: str, config: AgentConfig) -> None:
    """Сохранить конфигурацию в JSON-файл."""
    # TODO: Преобразовать config в словарь
    # TODO: Записать JSON в файл path
    # TODO: Обработать ошибки записи
    pass