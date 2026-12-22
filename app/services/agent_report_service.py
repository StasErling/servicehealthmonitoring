from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.agent import AgentReportRequestDto, AgentReportResponseDto
from app.repositories.machine_repo import MachineRepository
from app.repositories.check_repo import CheckRepository
from app.repositories.check_result_repo import CheckResultRepository


class AgentReportService:
    def __init__(
            self,
            machine_repo: MachineRepository,
            check_repo: CheckRepository,
            result_repo: CheckResultRepository
    ):
        self.machine_repo = machine_repo
        self.check_repo = check_repo
        self.result_repo = result_repo

    async def process_report(self, report: AgentReportRequestDto) -> AgentReportResponseDto:
        # 1. Валидация токена
        machine = await self.machine_repo.get_by_hostname_and_token(
            report.machine_id, report.token
        )
        if not machine:
            return AgentReportResponseDto(
                status="error",
                message="Invalid machine_id or token"
            )

        # 2. Обновление last_seen
        await self.machine_repo.update_last_seen(machine.id)

        # 3. Сохранение результатов с дедупом
        for result in report.results:
            check = await self.check_repo.get_by_check_id(machine.id, result.check_id)
            check_type = check.type if check else "unknown"

            await self.result_repo.save_result(
                machine_id=machine.id,
                check_id=result.check_id,
                type=check_type,
                status=result.status,
                comment=result.message,
                executed_at=result.executed_at
            )

        # 4. Ответ (config_update пока не реализуем)
        return AgentReportResponseDto(status="accepted")