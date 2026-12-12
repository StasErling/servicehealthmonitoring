import time
import logging
from config_loader import load_config, save_config, CheckConfig, AgentConfig
from checks.systemd_check import check_systemd
from checks.http_check import check_http
from checks.file_check import check_file
from reporter import send_report
from config_loader import CheckResult

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def run_checks(config: AgentConfig) -> List[CheckResult]:
    """Выполнить все проверки из конфигурации."""
    results = []

    for check in config.checks:
        try:
            # TODO: Маршрутизация по check.check_type
            # TODO: Если "systemd" -> вызвать check_systemd(check)
            # TODO: Если "http" -> вызвать check_http(check)
            # TODO: Если "file" -> вызвать check_file(check)
            # TODO: Если неизвестный тип -> создать CheckResult со статусом "ERROR"
            # TODO: Добавить результат в results
            pass
        except Exception as e:
            # TODO: Залогировать ошибку
            # TODO: Создать CheckResult со статусом "ERROR" и сообщением str(e)
            # TODO: Добавить в results
            pass

    return results


def apply_config_updates(config: AgentConfig, config_path: str, update: Dict) -> None:
    """Применить обновления конфигурации от центра."""
    updated = False

    # TODO: Если в update есть "check_interval_sec":
    #   - Обновить config.check_interval_sec
    #   - Залогировать изменение
    #   - updated = True

    # TODO: Если в update есть "checks":
    #   - Преобразовать список словарей в список CheckConfig
    #   - Обновить config.checks
    #   - Залогировать изменение
    #   - updated = True

    # TODO: Если updated == True:
    #   - Вызвать save_config(config_path, config)
    #   - Залогировать сохранение
    pass


def main():
    """Главная функция агента."""
    config_path = "config/agent_config.json"

    # 1. Загрузить конфигурацию (один раз!)
    config = load_config(config_path)

    logging.info(f"Agent started for machine {config.machine_id}")
    logging.info(f"Loaded {len(config.checks)} checks")

    # 2. Бесконечный цикл
    while True:
        try:
            # 2.1. Выполнить все проверки
            results = run_checks(config)

            # 2.2. Отправить отчет на сервер
            response = send_report(
                server_url=config.server_url,
                machine_id=config.machine_id,
                token=config.token,
                results=results
            )

            # 2.3. Применить обновления конфигурации (если есть)
            if response.get("status") == "accepted" and "config_update" in response:
                apply_config_updates(config, config_path, response["config_update"])

            # 2.4. Подождать до следующего цикла
            time.sleep(config.check_interval_sec)

        except KeyboardInterrupt:
            logging.info("Agent stopped by user")
            break
        except Exception as e:
            logging.error(f"Error in main loop: {e}")
            # TODO: Использовать config.check_interval_sec, но с защитой от None
            try:
                time.sleep(config.check_interval_sec)
            except:
                time.sleep(20)  # fallback


if __name__ == "__main__":
    main()