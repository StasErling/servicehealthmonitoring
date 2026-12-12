import subprocess
import time
from config_loader import CheckConfig, CheckResult


def check_systemd(config: CheckConfig) -> CheckResult:
    """Проверить состояние systemd-службы."""
    executed_at = time.time()

    # TODO: Вызвать subprocess.run(['systemctl', 'is-active', config.target],
    #       capture_output=True, text=True, timeout=config.timeout_sec)
    # TODO: Если returncode == 0 -> статус "OK", сообщение "Service is active"
    # TODO: Если returncode != 0 -> статус "FAIL", сообщение "Service is {stdout}"
    # TODO: При TimeoutExpired -> статус "ERROR", сообщение "Systemctl timeout"
    # TODO: При других исключениях -> статус "ERROR", сообщение с ошибкой
    # TODO: Вернуть CheckResult с executed_at
    pass