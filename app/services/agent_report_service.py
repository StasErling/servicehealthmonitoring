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
        # 1. Валидация машины и токена
        machine = await self.machine_repo.get_by_name_and_token(
            report.machine_id, report.token
        )
        if not machine:
            return AgentReportResponseDto(
                status="error",
                message="Invalid machine_id or token"
            )

        # 2. Обновление last_seen_at (по серверному времени приёма)
        await self.machine_repo.update_last_seen(machine.id)

        # 3. Сохранение результатов с дедупом
        saved_count = 0
        skipped_count = 0
        for result in report.results:
            check = await self.check_repo.get_by_check_id(machine.id, result.check_id)
            check_type = check.type if check else "unknown"

            is_new = await self.result_repo.save_result(
                machine_id=machine.id,
                check_id=result.check_id,
                check_type=check_type,
                status=result.status,
                comment=result.message,
                executed_at=result.executed_at
            )
            if is_new:
                saved_count += 1
            else:
                skipped_count += 1

        # 4. Формируем ответ (config_update пока не реализуем — заглушка)
        message = f"Saved: {saved_count}, Skipped (duplicates): {skipped_count}"
        return AgentReportResponseDto(
            status="accepted",
            message=message,
            config_update=None  # TODO: реализовать при необходимости
        )