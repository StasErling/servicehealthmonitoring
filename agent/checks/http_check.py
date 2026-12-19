import requests
import time
import logging
from agent.config_loader import CheckConfig, CheckResult

logger = logging.getLogger(__name__)


def check_http(config: CheckConfig) -> CheckResult:
    """
    Выполняет проверку HTTP-эндпоинта.

    Отправляет GET-запрос на указанный URL и сравнивает полученный HTTP-код
    с ожидаемым. Учитывает таймаут и обрабатывает все возможные сетевые ошибки.

    Args:
        config: Конфигурация проверки, содержащая:
            - target: URL для проверки
            - timeout_sec: Максимальное время ожидания ответа
            - expected_http_code: Ожидаемый HTTP-код (например, 200)
            - check_id: Идентификатор проверки для результата

    Returns:
        CheckResult с одним из статусов:
            - "OK": Получен ожидаемый HTTP-код
            - "FAIL": Получен неожиданный HTTP-код
            - "ERROR": Произошла ошибка (таймаут, недоступность, исключение)

    Example:
        >>> config = CheckConfig(
        ...     check_id="api-health",
        ...     check_type="http",
        ...     target="http://localhost:8080/health",
        ...     timeout_sec=3,
        ...     expected_http_code=200
        ... )
        >>> result = check_http(config)
        >>> print(result.status, result.message)
        OK HTTP 200
    """
    executed_at = time.time()

    try:
        # Выполняем GET-запрос с указанным таймаутом
        response = requests.get(
            config.target,
            timeout=config.timeout_sec,
            allow_redirects=True  # Разрешаем редиректы (3xx -> 2xx)
        )

        # Проверяем, совпадает ли полученный код с ожидаемым
        if response.status_code == config.expected_http_code:
            logger.debug(f"HTTP проверка '{config.check_id}' успешна: {response.status_code}")
            return CheckResult(
                check_id=config.check_id,
                status="OK",
                message=f"HTTP {response.status_code}",
                executed_at=executed_at
            )
        else:
            logger.warning(
                f"HTTP проверка '{config.check_id}' вернула неожиданный код: "
                f"ожидался {config.expected_http_code}, получен {response.status_code}"
            )
            return CheckResult(
                check_id=config.check_id,
                status="FAIL",
                message=f"Expected {config.expected_http_code}, got {response.status_code}",
                executed_at=executed_at
            )

    except requests.exceptions.Timeout:
        logger.error(f"HTTP проверка '{config.check_id}': превышено время ожидания ({config.timeout_sec}с)")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=f"Request timeout after {config.timeout_sec}s",
            executed_at=executed_at
        )

    except requests.exceptions.ConnectionError as e:
        logger.error(f"HTTP проверка '{config.check_id}': ошибка соединения - {e}")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message="Connection failed",
            executed_at=executed_at
        )

    except requests.exceptions.TooManyRedirects:
        logger.error(f"HTTP проверка '{config.check_id}': слишком много редиректов")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message="Too many redirects",
            executed_at=executed_at
        )

    except requests.exceptions.RequestException as e:
        # Ловим все остальные исключения requests
        logger.error(f"HTTP проверка '{config.check_id}': непредвиденная ошибка - {e}")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=f"Request error: {str(e)}",
            executed_at=executed_at
        )

    except Exception as e:
        # Ловим вообще все исключения на случай непредвиденных ошибок
        logger.critical(f"HTTP проверка '{config.check_id}': критическая ошибка - {e}", exc_info=True)
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=f"Unexpected error: {str(e)}",
            executed_at=executed_at
        )