import json
import os
from dataclasses import dataclass, asdict
from typing import List, Optional, Union

# ==============================================================================
# Константы по умолчанию
# ==============================================================================
DEFAULT_CHECK_INTERVAL_SEC = 20
DEFAULT_TIMEOUT_SEC = 5
VALID_CHECK_TYPES = frozenset({"systemd", "http", "file"})


# ==============================================================================
# Модели данных (DTO)
# ==============================================================================

@dataclass
class CheckConfig:
    """
    Конфигурация одной проверки.

    Атрибуты:
        check_id: Уникальный идентификатор проверки в рамках машины.
        check_type: Тип проверки. Допустимые значения: 'systemd', 'http', 'file'.
        target: Цель проверки (имя службы, URL или путь к файлу). Обязательное поле.
        timeout_sec: Максимальное время выполнения проверки в секундах (> 0).
        max_age_sec: Максимально допустимый возраст файла в секундах (>= 0).
            Обязательное поле для check_type == 'file'.
        expected_http_code: Ожидаемый HTTP-код ответа (100-599).
            Обязательное поле для check_type == 'http'.
    """
    check_id: str
    check_type: str
    target: str
    timeout_sec: int = DEFAULT_TIMEOUT_SEC
    max_age_sec: Optional[Union[int, float]] = None
    expected_http_code: Optional[int] = None

    def __post_init__(self):
        """
        Валидация инвариантов после автоматической инициализации полей.
        Вызывается автоматически сразу после __init__.
        """
        # --- Общие поля ---
        self.check_id = str(self.check_id).strip()
        if not self.check_id:
            raise ValueError("check_id не может быть пустым")

        self.check_type = str(self.check_type).strip().lower()
        if self.check_type not in VALID_CHECK_TYPES:
            raise ValueError(
                f"Недопустимый check_type: '{self.check_type}'. "
                f"Ожидается один из: {VALID_CHECK_TYPES}"
            )

        self.target = str(self.target).strip()
        if not self.target:
            raise ValueError("target не может быть пустым")

        if not isinstance(self.timeout_sec, int) or self.timeout_sec <= 0:
            raise ValueError(
                f"timeout_sec должен быть целым числом > 0, получено: {self.timeout_sec}"
            )

        # --- Специфичные проверки по типу ---
        if self.check_type == "file":
            # max_age_sec ОБЯЗАТЕЛЕН для file-проверок
            if self.max_age_sec is None:
                raise ValueError(
                    f"Для check_type='file' поле max_age_sec обязательно"
                )
            # Разрешаем int и float, но не bool (bool — подтип int в Python)
            if isinstance(self.max_age_sec, bool) or not isinstance(self.max_age_sec, (int, float)):
                raise ValueError(
                    f"max_age_sec должен быть int или float, получено: {type(self.max_age_sec).__name__}"
                )
            if self.max_age_sec < 0:
                raise ValueError(
                    f"max_age_sec должен быть >= 0, получено: {self.max_age_sec}"
                )

        if self.check_type == "http":
            # expected_http_code ОБЯЗАТЕЛЕН для http-проверок
            if self.expected_http_code is None:
                raise ValueError(
                    f"Для check_type='http' поле expected_http_code обязательно"
                )
            if not isinstance(self.expected_http_code, int) or isinstance(self.expected_http_code, bool):
                raise ValueError(
                    f"expected_http_code должен быть int, получено: {type(self.expected_http_code).__name__}"
                )
            if not (100 <= self.expected_http_code < 600):
                raise ValueError(
                    f"expected_http_code должен быть в диапазоне 100-599, получено: {self.expected_http_code}"
                )


@dataclass
class AgentConfig:
    """
    Полная конфигурация агента.

    Атрибуты:
        machine_id: Уникальный идентификатор машины.
        server_url: Базовый URL центрального сервера для отправки отчетов.
        token: Токен авторизации агента на центральном сервере.
        check_interval_sec: Интервал между циклами проверок в секундах (> 0).
        checks: Список конфигураций отдельных проверок.
    """
    machine_id: str
    server_url: str
    token: str
    check_interval_sec: int = DEFAULT_CHECK_INTERVAL_SEC
    checks: List[CheckConfig] = None  # type: ignore

    def __post_init__(self):
        """Валидация инвариантов конфигурации агента."""
        self.machine_id = str(self.machine_id).strip()
        if not self.machine_id:
            raise ValueError("machine_id не может быть пустым")

        self.server_url = str(self.server_url).strip().rstrip('/')
        if not self.server_url.startswith(("http://", "https://")):
            raise ValueError(
                f"server_url должен начинаться с http:// или https://, "
                f"получено: {self.server_url}"
            )

        self.token = str(self.token).strip()
        if not self.token:
            raise ValueError("token не может быть пустым")

        if not isinstance(self.check_interval_sec, int) or self.check_interval_sec <= 0:
            raise ValueError(
                f"check_interval_sec должен быть целым числом > 0, "
                f"получено: {self.check_interval_sec}"
            )

        if self.checks is None:
            self.checks = []
        elif not isinstance(self.checks, list):
            raise TypeError(f"Ожидается список checks, получено: {type(self.checks)}")


@dataclass
class CheckResult:
    """
    Результат выполнения одной проверки.

    Атрибуты:
        check_id: Идентификатор проверки, к которой относится результат.
        status: Статус выполнения: 'OK', 'FAIL' или 'ERROR'.
        message: Краткое пояснение результата.
        executed_at: Абсолютное время выполнения проверки (UNIX timestamp, float).
    """
    check_id: str
    status: str
    message: str
    executed_at: float

    def __post_init__(self):
        """Валидация инвариантов результата."""
        self.status = str(self.status).strip().upper()
        if self.status not in ("OK", "FAIL", "ERROR"):
            raise ValueError(
                f"Недопустимый статус: '{self.status}'. "
                f"Ожидается 'OK', 'FAIL' или 'ERROR'"
            )

        if not isinstance(self.executed_at, (int, float)) or self.executed_at <= 0:
            raise ValueError(
                f"executed_at должен быть положительным числом (timestamp), "
                f"получено: {self.executed_at}"
            )


# ==============================================================================
# Функции работы с хранилищем
# ==============================================================================

def load_config(path: str) -> AgentConfig:
    """
    Загружает конфигурацию агента из JSON-файла.

    Args:
        path: Путь к JSON-файлу конфигурации.

    Returns:
        Экземпляр AgentConfig с валидированными данными.

    Raises:
        FileNotFoundError: Если файл конфигурации не найден.
        json.JSONDecodeError: Если файл содержит невалидный JSON.
        ValueError: Если данные в JSON не проходят валидацию инвариантов.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Файл конфигурации не найден: {path}")

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    checks_data = data.get('checks', [])
    checks = [CheckConfig(**check) for check in checks_data]

    return AgentConfig(
        machine_id=data['machine_id'],
        server_url=data['server_url'],
        token=data['token'],
        check_interval_sec=data.get('check_interval_sec', DEFAULT_CHECK_INTERVAL_SEC),
        checks=checks
    )


def save_config(path: str, config: AgentConfig) -> None:
    """
    Сохраняет конфигурацию агента в JSON-файл.

    Args:
        path: Путь для сохранения JSON-файла.
        config: Экземпляр AgentConfig для сохранения.

    Raises:
        IOError: Если возникла ошибка при записи в файл.
    """
    data = {
        'machine_id': config.machine_id,
        'server_url': config.server_url,
        'token': config.token,
        'check_interval_sec': config.check_interval_sec,
        'checks': [asdict(check) for check in config.checks]
    }

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
