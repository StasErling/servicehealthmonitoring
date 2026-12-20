import time
import logging
from typing import List, Dict
# from dataclasses import asdict

from agent.config_loader import (
    load_config, save_config,
    CheckConfig, AgentConfig, CheckResult,
    DEFAULT_CHECK_INTERVAL_SEC
)
from agent.checks.systemd_check import check_systemd
from agent.checks.http_check import check_http
from agent.checks.file_check import check_file
from agent.reporter import send_report, extract_config_update

# Настраиваем логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_checks(config: AgentConfig) -> List[CheckResult]:
    """
    Выполняет все проверки, указанные в конфигурации.

    Важно: Ошибка одной проверки не прерывает выполнение остальных.

    Args:
        config: Текущая конфигурация агента.

    Returns:
        Список объектов CheckResult.
    """
    results = []

    for check in config.checks:
        try:
            if check.check_type == "systemd":
                result = check_systemd(check)
            elif check.check_type == "http":
                result = check_http(check)
            elif check.check_type == "file":
                result = check_file(check)
            else:
                # Этот блок теоретически недостижим благодаря валидации в __post_init__,
                # но оставлен для защиты от будущих изменений или прямого вызова.
                result = CheckResult(
                    check_id=check.check_id,
                    status="ERROR",
                    message=f"Неизвестный тип проверки: {check.check_type}",
                    executed_at=time.time()
                )

            results.append(result)

        except Exception as e:
            logger.error(f"Критическая ошибка при выполнении проверки '{check.check_id}': {e}")
            results.append(CheckResult(
                check_id=check.check_id,
                status="ERROR",
                message=f"Исключение: {str(e)}",
                executed_at=time.time()
            ))

    return results


def apply_config_updates(config: AgentConfig, config_path: str, update: Dict) -> None:
    """
    Применяет обновления конфигурации, полученные от центрального сервера.

    Использует конструкторы dataclass для автоматической валидации входящих данных.
    Если данные от сервера невалидны, обновление отклоняется, а агент продолжает
    работать со старой конфигурацией.

    Args:
        config: Текущий объект конфигурации (будет изменен inplace).
        config_path: Путь к файлу для сохранения обновленной конфигурации.
        update: Словарь с обновлениями от сервера.
    """
    updated = False

    try:
        # 1. Обновление интервала
        if "check_interval_sec" in update:
            new_interval = int(update["check_interval_sec"])
            if new_interval == config.check_interval_sec:
                pass
            elif new_interval > 0:
                old_interval = config.check_interval_sec
                config.check_interval_sec = new_interval
                logger.info(f"Интервал обновлен: {old_interval}s -> {config.check_interval_sec}s")
                updated = True
            else:
                logger.warning(f"Сервер прислал невалидный интервал: {new_interval}. Игнорируется.")

        # 2. Обновление списка проверок
        if "checks" in update and isinstance(update["checks"], list):
            # Мы заново создаем объекты CheckConfig, чтобы сработал их __post_init__
            # и отбросил невалидные данные от сервера.
            new_checks = [CheckConfig(**check_data) for check_data in update["checks"]]
            old_count = len(config.checks)

            config.checks = new_checks
            logger.info(f"Список проверок обновлен: {old_count} -> {len(config.checks)} шт.")
            updated = True

        # 3. Сохранение на диск, если были изменения
        if updated:
            save_config(config_path, config)
            logger.info("Обновленная конфигурация успешно сохранена на диск")

    except (ValueError, TypeError) as e:
        logger.error(f"Ошибка валидации обновлений от сервера: {e}. Конфигурация не изменена.")
    except Exception as e:
        logger.error(f"Непредвиденная ошибка при применении обновлений: {e}")


def main() -> None:
    """
    Главная точка входа агента. Управляет жизненным циклом:
    загрузка, бесконечный цикл проверок, отправка отчетов, обработка обновлений.
    """
    config_path = "config/agent_config.json"

    # 1. Начальная загрузка конфигурации
    try:
        config = load_config(config_path)
    except FileNotFoundError:
        logger.critical(f"Файл конфигурации не найден: {config_path}. Агент не может быть запущен.")
        return
    except Exception as e:
        logger.critical(f"Ошибка чтения конфигурации: {e}. Агент не может быть запущен.")
        return

    logger.info(f"Агент запущен для машины: '{config.machine_id}'")
    logger.info(f"Загружено проверок: {len(config.checks)}")
    logger.info(f"Начальный интервал опроса: {config.check_interval_sec} сек.")

    # 2. Основной бесконечный цикл
    while True:
        try:
            # 2.1. Выполнение проверок
            results = run_checks(config)

            # 2.2. Отправка отчета на сервер
            response = send_report(
                server_url=config.server_url,
                machine_id=config.machine_id,
                token=config.token,
                results=results
            )

            # 2.3. Обработка ответа и применение обновлений
            config_update = extract_config_update(response)
            if config_update:
                apply_config_updates(config, config_path, config_update)
            elif response.get("status") == "error":
                logger.warning(f"Сервер вернул ошибку: {response.get('message')}")

            # 2.4. Ожидание до следующего цикла.
            # Используем актуальное значение из конфига (может быть обновлено сервером)
            sleep_interval = max(1, config.check_interval_sec)
            logger.debug(f"Ожидание {sleep_interval} сек. до следующего цикла...")
            time.sleep(sleep_interval)

        except KeyboardInterrupt:
            logger.info("Получен сигнал завершения (Ctrl+C). Агент останавливается.")
            break
        except Exception as e:
            # Глобальный перехват непредвиденных ошибок, чтобы цикл не падал
            logger.critical(f"Непредвиденная ошибка в главном цикле: {e}", exc_info=True)

            # ИСПРАВЛЕНИЕ: Сначала пробуем использовать актуальный интервал из конфига
            # (который мог быть обновлен сервером), а константу используем только как крайний fallback
            try:
                sleep_interval = max(1, config.check_interval_sec)
                logger.info(f"Используем интервал из конфига после ошибки: {sleep_interval} сек.")
                time.sleep(sleep_interval)
            except Exception:
                # Только если даже config недоступен (что крайне маловероятно), используем константу
                logger.warning("Конфигурация недоступна, используем DEFAULT_CHECK_INTERVAL_SEC как fallback")
                time.sleep(DEFAULT_CHECK_INTERVAL_SEC)


if __name__ == "__main__":
    main()
