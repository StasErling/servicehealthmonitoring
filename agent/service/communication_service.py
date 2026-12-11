from agent.dto.agent_report_dto import AgentReportDTO
from agent.dto.server_response_dto import ServerResponseDTO


class CommunicationService:
    """Отправка отчетов на центр и получение обновлений конфигурации."""

    def __init__(self, server_url: str, token: str):
        self.server_url = server_url
        self.token = token

    def send_report_and_get_updates(self, report: AgentReportDTO) -> ServerResponseDTO:
        # TODO: Сериализовать report в JSON (с учетом форматирования datetime)
        # TODO: Отправить POST на f"{self.server_url}/api/v1/agent/report"
        # TODO: Распарсить ответ в ServerResponseDTO
        # TODO: При ошибке сети вернуть ServerResponseDTO со статусом "error"
        pass
