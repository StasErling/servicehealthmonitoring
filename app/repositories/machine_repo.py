from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from app.models.machine import Machine
from typing import Optional


class MachineRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_name_and_token(self, name: str, token: str) -> Optional[Machine]:
        """Поиск машины по hostname и токену (валидация агента)."""
        query = select(Machine).where(
            Machine.name == name,
            Machine.auth_token == token
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def update_last_seen(self, machine_id: int) -> None:
        """Обновление времени последней связи (по серверному времени)."""
        stmt = update(Machine).where(Machine.id == machine_id).values(
            last_seen_at=func.now()
        )
        await self.session.execute(stmt)
        await self.session.commit()