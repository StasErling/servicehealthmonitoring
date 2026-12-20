import subprocess
import time
import logging
from agent.config_loader import CheckConfig, CheckResult

logger = logging.getLogger(__name__)


def check_systemd(config: CheckConfig) -> CheckResult:
    """
    Выполняет проверку состояния systemd-службы.

    Вызывает команду `systemctl is-active <service_name>` и определяет статус службы
    на основе кода возврата и вывода команды.

    Args:
        config: Конфигурация проверки, содержащая:
            - target: Имя systemd-службы (например, "nginx", "docker")
            - timeout_sec: Максимальное время выполнения команды
            - check_id: Идентификатор проверки для результата

    Returns:
        CheckResult с одним из статусов:
            - "OK": Служба активна (returncode == 0, вывод "active")
            - "FAIL": Служба неактивна (returncode != 0, вывод "inactive", "failed" и т.д.)
            - "ERROR": Произошла ошибка (таймаут, служба не найдена, исключение)

    Example:
        >>> config = CheckConfig(
        ...     check_id="nginx-service",
        ...     check_type="systemd",
        ...     target="nginx",
        ...     timeout_sec=5
        ... )
        >>> result = check_systemd(config)
        >>> print(result.status, result.message)
        OK Service is active

    Note:
        Команда `systemctl is-active` возвращает:
            - 0 и "active", если служба запущена
            - 3 и "inactive", если служба остановлена
            - 3 и "failed", если служба упала с ошибкой
            - 4 и "unknown", если служба не существует
    """
    executed_at = time.time()

    try:
        # Выполняем команду systemctl is-active
        result = subprocess.run(
            ['systemctl', 'is-active', '--', config.target],
            capture_output=True,
            text=True,
            timeout=config.timeout_sec
        )

        # Парсим вывод команды (убираем пробелы и переносы строк)
        service_status = result.stdout.strip()

        # Определяем статус на основе кода возврата
        if result.returncode not in (0, 3) or not service_status:
            return CheckResult(config.check_id, "ERROR", "Cannot read service state", executed_at)
        if result.returncode == 0 and service_status == "active":
            # Служба активна
            logger.debug(f"Systemd проверка '{config.check_id}': служба '{config.target}' активна")
            return CheckResult(
                check_id=config.check_id,
                status="OK",
                message=f"Service is {service_status}",
                executed_at=executed_at
            )
        else:
            # Служба неактивна (inactive, failed, activating и т.д.)
            logger.warning(
                f"Systemd проверка '{config.check_id}': служба '{config.target}' "
                f"в статусе '{service_status}' (returncode={result.returncode})"
            )
            return CheckResult(
                check_id=config.check_id,
                status="FAIL",
                message=f"Service is {service_status}",
                executed_at=executed_at
            )

    except subprocess.TimeoutExpired:
        logger.error(
            f"Systemd проверка '{config.check_id}': превышено время ожидания "
            f"выполнения systemctl ({config.timeout_sec}с)"
        )
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=f"Systemctl timeout after {config.timeout_sec}s",
            executed_at=executed_at
        )

    except FileNotFoundError:
        # Команда systemctl не найдена (например, система без systemd)
        logger.error(f"Systemd проверка '{config.check_id}': команда 'systemctl' не найдена")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message="Command 'systemctl' not found",
            executed_at=executed_at
        )

    except PermissionError:
        # Недостаточно прав для выполнения systemctl
        logger.error(f"Systemd проверка '{config.check_id}': недостаточно прав для выполнения systemctl")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message="Permission denied for systemctl",
            executed_at=executed_at
        )

    except subprocess.SubprocessError as e:
        # Другие ошибки subprocess
        logger.error(f"Systemd проверка '{config.check_id}': ошибка subprocess - {e}")
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=f"Subprocess error: {str(e)}",
            executed_at=executed_at
        )

    except Exception as e:
        # Ловим вообще все исключения на случай непредвиденных ошибок
        logger.critical(f"Systemd проверка '{config.check_id}': критическая ошибка - {e}", exc_info=True)
        return CheckResult(
            check_id=config.check_id,
            status="ERROR",
            message=f"Unexpected error: {str(e)}",
            executed_at=executed_at
        )
