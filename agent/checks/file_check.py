import os
import time
from agent.config_loader import CheckConfig, CheckResult
import os
import time
import math

def check_file(check_config: CheckConfig) -> CheckResult:
    """Проверить свежесть файла."""
    executed_at = time.time()

    # Проверяем путь
    if not check_config.target:
        return CheckResult(
            check_id=check_config.check_id,
            status="ERROR",
            message="Target path is empty",
            executed_at=executed_at
        )

    # Проверяем максимальный возраст
    if (
            isinstance(check_config.max_age_sec, bool)
            or not isinstance(check_config.max_age_sec, (int, float))
            or not math.isfinite(check_config.max_age_sec)
            or check_config.max_age_sec < 0
    ):
        return CheckResult(
            check_id=check_config.check_id,
            status="ERROR",
            message="Invalid max_age_sec",
            executed_at=executed_at
        )

    # Проверяем, что это именно файл, а не директория
    if not os.path.isfile(check_config.target):
        return CheckResult(
            check_id=check_config.check_id,
            status="FAIL",
            message="Target is not a file",
            executed_at=executed_at
        )


    # Проверить os.path.exists(config.target)
    try:
        if not os.path.exists(check_config.target):
            # Если файл не существует -> статус "FAIL", сообщение "File not found"
            return CheckResult(
                check_id=check_config.check_id,
                status="FAIL",
                message="File not found",
                executed_at=executed_at
            )

        # Получить время модификации через os.path.getmtime(config.target)
        mtime = os.path.getmtime(check_config.target)

        # Вычислить возраст: executed_at - mtime
        age = executed_at - mtime

        # Если age <= config.max_age_sec -> статус "OK", сообщение "File age: {age:.1f}s"
        if age <= check_config.max_age_sec:
            status = "OK"
            message = f"File age: {age:.1f}s"

        # Если age > max_age_sec -> статус "FAIL", сообщение "File too old: {age}s > {max_age}s"
        elif age > check_config.max_age_sec:
            status = "FAIL"
            message = (
                f"File too old: {age}s > {check_config.max_age_sec}s")

        # Вернуть CheckResult с executed_at
        return CheckResult(
            check_id=check_config.check_id,
            status=status,
            message=message,
            executed_at=executed_at
        )

    # При других исключениях -> статус "ERROR", сообщение с ошибкой
    except Exception as error:
        return CheckResult(
            check_id=check_config.check_id,
            status="ERROR",
            message=str(error),
            executed_at=executed_at
        )
