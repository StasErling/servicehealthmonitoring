import logging
from agent.controller.main_controller import MainController
from agent.repository.config_repository import ConfigRepository
from agent.service.config_service import ConfigService
from agent.service.check_executor_service import CheckExecutorService
from agent.service.communication_service import CommunicationService


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    # 1. Создать зависимости (Dependency Injection)
    config_path = "config/agent_config.json"
    config_repo = ConfigRepository(config_path)
    config_service = ConfigService(config_repo)  # ← Service оборачивает Repository

    # Загрузить конфигурацию для инициализации communication_service
    config = config_service.load_initial_config()

    executor = CheckExecutorService()
    communication = CommunicationService(
        server_url=config.server_url,
        token=config.token,
    )

    # 2. Создать и запустить главный контроллер
    controller = MainController(
        config_service=config_service,  # ← Передаем Service, а не Repository!
        executor=executor,
        communication=communication,
    )

    controller.run()


if __name__ == "__main__":
    main()
