from datetime import datetime, timezone
from app.schemas.agent import Report


class AgentReportService:
    def __init__(self, machine_repo, check_repo, result_repo):
        self.machine_repo = machine_repo
        self.check_repo = check_repo
        self.result_repo = result_repo

    async def process(self, body: Report, mid: int) -> dict:
        # 1. Проверка, что машина существует
        machine = await self.machine_repo.get_by_id(mid)
        if machine is None:
            raise ValueError("Неизвестная машина")

        # 2. Валидация: только известные check_id, без дублей в отчёте
        types = await self.check_repo.get_types(mid)
        ids = {r.check_id for r in body.results}
        if not ids <= types.keys() or len(ids) != len(body.results):
            raise ValueError("Неизвестная или повторная проверка")

        # 3. Защита от кривых часов агента (максимум +30 сек в будущем)
        now = datetime.now(timezone.utc)
        if any(r.executed_at > now.timestamp() + 30 for r in body.results):
            raise ValueError("Проверьте часы агента")

        # 4. Запись результатов с дедупом
        rows = [
            dict(
                machine_id=mid,
                type=types[r.check_id],
                check_id=r.check_id,
                status=r.status,
                comment=r.message,
                timestamp=datetime.fromtimestamp(r.executed_at, timezone.utc),
            )
            for r in body.results
        ]
        saved = await self.result_repo.add(rows)

        # 5. Обновление last_seen
        await self.machine_repo.touch_last_seen(mid)

        return {"saved": saved, "total": len(rows)}