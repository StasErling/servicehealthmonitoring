import requests
import time
from config_loader import CheckConfig, CheckResult


def check_http(config: CheckConfig) -> CheckResult:
    """Проверить HTTP-эндпоинт."""
    executed_at = time.time()

    # TODO: Вызвать requests.get(config.target, timeout=config.timeout_sec)
    # TODO: Если status_code == config.expected_http_code -> статус "OK", сообщение "HTTP {code}"
    # TODO: Если status_code != expected -> статус "FAIL", сообщение "Expected {expected}, got {actual}"
    # TODO: При Timeout -> статус "ERROR", сообщение "Request timeout"
    # TODO: При ConnectionError -> статус "ERROR", сообщение "Connection failed"
    # TODO: При других исключениях -> статус "ERROR", сообщение с ошибкой
    # TODO: Вернуть CheckResult с executed_at
    pass