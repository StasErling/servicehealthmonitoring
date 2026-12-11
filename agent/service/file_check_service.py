from agent.dto.check_config_dto import CheckConfigDTO
from agent.dto.check_result_dto import CheckResultDTO


class FileCheckService:
    """Проверка свежести файла через bash-скрипт."""

    def execute(self, config: CheckConfigDTO) -> CheckResultDTO:
        # TODO: Вызвать subprocess.run(['bash', 'scripts/check_file.sh',
        #       config.target, str(config.max_age_sec)],
        #       capture_output=True, text=True, timeout=config.timeout_sec)
        # TODO: Распарсить JSON-ответ
        # TODO: Вернуть CheckResultDTO
        pass
