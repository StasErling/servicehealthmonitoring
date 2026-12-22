from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.check import Check
from typing import List, Optional


class CheckRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_machine_id(self, machine_id: int) -> List[Check]:
        """Все проверки машины."""
        query = select(Check).where(Check.machine_id == machine_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_check_id(self, machine_id: int, check_id: str) -> Optional[Check]:
        """Поиск проверки по устойчивому ID из конфига агента."""
        query = select(Check).where(
            Check.machine_id == machine_id,
            Check.config['check_id'].astext == check_id
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()