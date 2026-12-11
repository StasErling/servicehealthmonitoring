from agent.dao.config_dao import ConfigDAO
from agent.dto.agent_config_dto import AgentConfigDTO


class ConfigRepository(ConfigDAO):
    """Реализация работы с JSON-файлом конфигурации."""

    def __init__(self, config_path: str):
        self.config_path = config_path

    def load_config(self) -> AgentConfigDTO:
        # TODO: Прочитать JSON из self.config_path
        # TODO: Распарсить в AgentConfigDTO
        # TODO: Обработать FileNotFoundError, JSONDecodeError
        pass

    def save_config(self, config: AgentConfigDTO) -> None:
        # TODO: Сериализовать config в JSON
        # TODO: Записать в self.config_path
        # TODO: Обработать ошибки записи
        pass