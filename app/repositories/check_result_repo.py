from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.check_result import CheckResult


class CheckResultRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add(self, rows: list[dict]) -> int:
        """Массовая вставка с дедупом (ON CONFLICT DO NOTHING). Возвращает число добавленных строк."""
        stmt = insert(CheckResult).values(rows).on_conflict_do_nothing(
            index_elements=["machine_id", "check_id", "timestamp"]
        )
        result = await self.db.execute(stmt)
        return result.rowcount