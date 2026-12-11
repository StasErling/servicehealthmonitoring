from agent.repository.config_repository import ConfigRepository
from agent.dto.agent_config_dto import AgentConfigDTO
from agent.dto.server_response_dto import ConfigUpdateDTO
import logging


class ConfigService:
    """Сервис для работы с конфигурацией агента."""

    def __init__(self, config_repo: ConfigRepository):
        self.config_repo = config_repo
        self.config: AgentConfigDTO = None

    def load_initial_config(self) -> AgentConfigDTO:
        """Загрузить начальную конфигурацию при старте."""
        self.config = self.config_repo.load_config()
        logging.info(f"Загружена конфигурация для машины {self.config.machine_id}")
        return self.config

    def get_current_config(self) -> AgentConfigDTO:
        """Получить текущую конфигурацию."""
        if self.config is None:
            raise RuntimeError("Конфигурация не загружена. Вызовите load_initial_config()")
        return self.config

    def apply_updates(self, update: ConfigUpdateDTO) -> None:
        """Применить обновления конфигурации от центра."""
        if self.config is None:
            raise RuntimeError("Конфигурация не загружена")

        updated = False

        if update.check_interval_sec is not None:
            old_interval = self.config.check_interval_sec
            self.config.check_interval_sec = update.check_interval_sec
            logging.info(f"Обновлен интервал: {old_interval} -> {self.config.check_interval_sec} сек")
            updated = True

        if update.checks is not None:
            old_count = len(self.config.checks)
            self.config.checks = update.checks
            logging.info(f"Обновлен список проверок: {old_count} -> {len(self.config.checks)} шт.")
            updated = True

        if updated:
            self.config_repo.save_config(self.config)
            logging.info("Конфигурация сохранена")