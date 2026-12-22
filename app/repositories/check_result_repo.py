from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert
from app.models.check_result import CheckResult
from datetime import datetime

class CheckResultRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_result(
        self,
        machine_id: int,
        check_id: str,
        type: str,
        status: str,
        comment: str,
        executed_at: datetime
    ) -> None:
        """Сохранение с дедупом: ON CONFLICT DO NOTHING"""
        stmt = insert(CheckResult).values(
            machine_id=machine_id,
            check_id=check_id,
            type=type,
            status=status,
            comment=comment,
            executed_at=executed_at
        ).on_conflict_do_nothing(
            index_elements=['machine_id', 'check_id', 'executed_at']
        )
        await self.session.execute(stmt)
        await self.session.commit()