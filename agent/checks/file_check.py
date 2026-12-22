import os
import time
from agent.config_loader import CheckConfig, CheckResult
import os
import time
import math

def check_file(config: CheckConfig) -> CheckResult:
    """
    Проверяет существование и актуальность файла.

    Получает путь к файлу и максимально допустимый возраст из конфигурации,
    вычисляет время с момента последней модификации файла и определяет,
    соответствует ли файл заданным требованиям.

    Args:
        check_config (CheckConfig): Конфигурация проверки:
            target (str): Путь к проверяемому файлу.
            max_age_sec (int | float): Максимально допустимый возраст
                файла в секундах. Значение должно быть неотрицательным
                числом.

    Returns:
        CheckResult: Результат проверки:
            - OK: файл существует и его возраст не превышает допустимый.
            - FAIL: файл не является обычным файлом или его возраст
              превышает допустимый.
            - ERROR: некорректная конфигурация или ошибка при проверке.

    Example:
        Пример использования:

        >>> config = CheckConfig(
        ...     check_id="api-health",
        ...     target="/tmp/report.csv",
        ...     max_age_sec=300
        ... )
        >>> result = check_file(config)
        >>> print(result.status)
        'OK'
    """

    executed_at = time.time()

    # Проверяем путь
    if not config.target:
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message="Target path is empty",
            executed_at=executed_at
        )

    # Проверяем максимальный возраст
    if (
            isinstance(config.max_age_sec, bool)
            or not isinstance(config.max_age_sec, (int, float))
            or not math.isfinite(config.max_age_sec)
            or config.max_age_sec < 0
    ):
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message="Invalid max_age_sec",
            executed_at=executed_at
        )

    # Проверяем, что это именно файл, а не директория
    try:
        if not os.path.exists(config.target):
            return CheckResult(
                check_id=config.check_id,
                status="FAIL",
                message="File not found",
                executed_at=executed_at
            )

        # Проверить os.path.exists(config.target)
        if not os.path.isfile(config.target):
            return CheckResult(
                check_id=config.check_id,
                status="FAIL",
                message="Target is not a file",
                executed_at=executed_at
            )

        # Получить время модификации через os.path.getmtime(config.target)
        mtime = os.path.getmtime(config.target)

        # Вычислить возраст: executed_at - mtime
        age = executed_at - mtime

        # Если age <= config.max_age_sec -> статус "OK", сообщение "File age: {age}s"
        if age <= config.max_age_sec:
            status = "OK"
            message = f"File age: {age}s"

        # Если age > max_age_sec -> статус "FAIL", сообщение "File too old: {age}s > {max_age}s"
        elif age > config.max_age_sec:
            status = "FAIL"
            message = (
                f"File too old: {age}s > {config.max_age_sec}s")

        # Вернуть CheckResult с executed_at
        return CheckResult(
            check_id=config.check_id,
            status=status,
            message=message,
            executed_at=executed_at
        )

    # При других исключениях -> статус "ERROR", сообщение с ошибкой
    except Exception as error:
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=str(error),
            executed_at=executed_at
        )
