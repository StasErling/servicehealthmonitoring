from typing import List
from app.repositories.machine_repo import MachineRepository
from app.repositories.check_repo import CheckRepository
from app.repositories.check_result_repo import CheckResultRepository
from app.services.freshness_service import FreshnessService
from app.schemas.dashboard import MachineStatusResponseDto

class DashboardService:
    def __init__(
        self,
        machine_repo: MachineRepository,
        check_repo: CheckRepository,
        result_repo: CheckResultRepository
    ):
        self.machine_repo = machine_repo
        self.check_repo = check_repo
        self.result_repo = result_repo
        self.freshness_service = FreshnessService()

    async def get_all_machines_status(self) -> List[MachineStatusResponseDto]:
        """Получает список всех машин и вычисляет их статусы на лету."""
        pass

    async def get_machine_status(self, machine_id: str) -> MachineStatusResponseDto:
        """Получает детальный статус конкретной машины."""
        pass