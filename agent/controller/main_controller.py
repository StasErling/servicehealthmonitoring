import time
import logging
from datetime import datetime
from agent.repository.config_repository import ConfigRepository
from agent.service.check_executor_service import CheckExecutorService
from agent.service.communication_service import CommunicationService
from agent.dto.agent_report_dto import AgentReportDTO
from agent.dto.agent_config_dto import AgentConfigDTO


class MainController:
    """Главный контроллер агента. Оркестрирует весь жизненный цикл."""

    def __init__(
        self,
        config_repo: ConfigRepository,
        executor: CheckExecutorService,
        communication: CommunicationService,
    ):
        self.config_repo = config_repo
        self.executor = executor
        self.communication = communication
        self.config: AgentConfigDTO = None

    def run(self) -> None:
        # TODO: 1. Загрузить конфигурацию через config_repo
        # TODO: 2. Залогировать старт агента и количество проверок
        # TODO: 3. Запустить бесконечный цикл:
        #       while True:
        #           3.1. Для каждой проверки в self.config.checks вызвать executor.execute_check()
        #           3.2. Собрать результаты в список
        #           3.3. Сформировать AgentReportDTO
        #           3.4. Вызвать communication.send_report_and_get_updates(report)
        #           3.5. Если в ответе есть config_update:
        #                - Обновить check_interval_sec (если передан)
        #                - Обновить checks (если передан)
        #                - Сохранить новую конфигурацию через config_repo.save_config()
        #           3.6. time.sleep(self.config.check_interval_sec)
        # TODO: 4. Обработать KeyboardInterrupt для graceful shutdown
        # TODO: 5. Обработать общие исключения, не прерывая цикл
        pass
