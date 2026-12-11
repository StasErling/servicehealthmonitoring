from abc import ABC, abstractmethod
from agent.dto.agent_config_dto import AgentConfigDTO


class ConfigDAO(ABC):
    """Интерфейс для работы с конфигурацией агента."""

    @abstractmethod
    def load_config(self) -> AgentConfigDTO:
        """Загрузить конфигурацию из источника."""
        pass

    @abstractmethod
    def save_config(self, config: AgentConfigDTO) -> None:
        """Сохранить конфигурацию в источник."""
        pass
