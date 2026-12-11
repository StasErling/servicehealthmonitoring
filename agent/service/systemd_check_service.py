from agent.dto.check_config_dto import CheckConfigDTO
from agent.dto.check_result_dto import CheckResultDTO


class SystemdCheckService:
    """Проверка состояния systemd-службы через bash-скрипт."""

    def execute(self, config: CheckConfigDTO) -> CheckResultDTO:
        # TODO: Вызвать subprocess.run(['bash', 'scripts/check_systemd.sh', config.target],
        #       capture_output=True, text=True, timeout=config.timeout_sec)
        # TODO: Распарсить JSON-ответ из stdout
        # TODO: Вернуть CheckResultDTO со статусом OK/FAIL/ERROR
        pass
