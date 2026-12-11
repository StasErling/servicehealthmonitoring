from agent.dto.check_config_dto import CheckConfigDTO
from agent.dto.check_result_dto import CheckResultDTO


class HttpCheckService:
    """Проверка HTTP-эндпоинта через bash-скрипт."""

    def execute(self, config: CheckConfigDTO) -> CheckResultDTO:
        # TODO: Вызвать subprocess.run(['bash', 'scripts/check_http.sh',
        #       config.target, str(config.timeout_sec), str(config.expected_http_code)],
        #       capture_output=True, text=True, timeout=config.timeout_sec)
        # TODO: Распарсить JSON-ответ
        # TODO: Вернуть CheckResultDTO
        pass
