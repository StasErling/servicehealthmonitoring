import os
import time
from config_loader import CheckConfig, CheckResult


def check_file(config: CheckConfig) -> CheckResult:
    """Проверить свежесть файла."""
    executed_at = time.time()

    # TODO: Проверить os.path.exists(config.target)
    # TODO: Если файл не существует -> статус "FAIL", сообщение "File not found"
    # TODO: Получить время модификации через os.path.getmtime(config.target)
    # TODO: Вычислить возраст: executed_at - mtime
    # TODO: Если age <= config.max_age_sec -> статус "OK", сообщение "File age: {age}s"
    # TODO: Если age > max_age_sec -> статус "FAIL", сообщение "File too old: {age}s > {max_age}s"
    # TODO: При других исключениях -> статус "ERROR", сообщение с ошибкой
    # TODO: Вернуть CheckResult с executed_at
    pass