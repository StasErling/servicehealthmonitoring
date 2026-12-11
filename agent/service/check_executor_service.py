from agent.dto.check_config_dto import CheckConfigDTO
from agent.dto.check_result_dto import CheckResultDTO
from agent.service.systemd_check_service import SystemdCheckService
from agent.service.http_check_service import HttpCheckService
from agent.service.file_check_service import FileCheckService


class CheckExecutorService:
    """Маршрутизатор: выбирает нужный сервис проверки по типу."""

    def __init__(self):
        self.systemd_service = SystemdCheckService()
        self.http_service = HttpCheckService()
        self.file_service = FileCheckService()

    def execute_check(self, config: CheckConfigDTO) -> CheckResultDTO:
        # TODO: Маршрутизация по config.check_type
        # TODO: Обернуть вызов в try/except
        # TODO: При любой ошибке вернуть CheckResultDTO со статусом "ERROR"
        pass
