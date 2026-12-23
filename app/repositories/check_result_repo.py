from datetime import datetime
from sqlalchemy.dialects.postgresql import insert
from app.models.check_result import CheckResult


class CheckResultRepository:
    def __init__(self, db):
        self.db = db

    async def add(self, rows: list[dict]) -> int:
        """Массовая вставка с дедупом. Возвращает число реально добавленных строк."""
        stmt = insert(CheckResult).values(rows).on_conflict_do_nothing(
            index_elements=["machine_id", "check_id", "timestamp"]
        )
        res = await self.db.execute(stmt)
        return res.rowcount