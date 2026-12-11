import time
import logging
from datetime import datetime
from agent.service.config_service import ConfigService
from agent.service.check_executor_service import CheckExecutorService
from agent.service.communication_service import CommunicationService
from agent.dto.agent_report_dto import AgentReportDTO


class MainController:
    """Главный контроллер агента. Оркестрирует весь жизненный цикл."""

    def __init__(
        self,
        config_service: ConfigService,  # ← Теперь Service, а не Repository!
        executor: CheckExecutorService,
        communication: CommunicationService,
    ):
        self.config_service = config_service
        self.executor = executor
        self.communication = communication

    def run(self) -> None:
        # 1. Загрузить конфигурацию через Service
        config = self.config_service.load_initial_config()
        logging.info(f"Агент запущен для машины {config.machine_id}")
        logging.info(f"Загружено проверок: {len(config.checks)}")

        # 2. Бесконечный цикл
        while True:
            try:
                # 2.1. Получить текущую конфигурацию
                current_config = self.config_service.get_current_config()

                # 2.2. Выполнить все проверки
                results = []
                for check_config in current_config.checks:
                    result = self.executor.execute_check(check_config)
                    results.append(result)

                # 2.3. Сформировать отчет
                report = AgentReportDTO(
                    machine_id=current_config.machine_id,
                    token=current_config.token,
                    timestamp=datetime.now(),
                    results=results,
                )

                # 2.4. Отправить отчет и получить обновления
                response = self.communication.send_report_and_get_updates(report)

                # 2.5. Применить обновления через Service
                if response.config_update:
                    self.config_service.apply_updates(response.config_update)
                    # Обновить ссылку на конфигурацию
                    current_config = self.config_service.get_current_config()

                # 2.6. Подождать до следующего цикла
                time.sleep(current_config.check_interval_sec)

            except KeyboardInterrupt:
                logging.info("Агент остановлен пользователем")
                break
            except Exception as e:
                logging.error(f"Ошибка в цикле агента: {e}")
                # Используем дефолтный интервал, если конфигурация недоступна
                try:
                    time.sleep(self.config_service.get_current_config().check_interval_sec)
                except:
                    time.sleep(20)  # fallback
