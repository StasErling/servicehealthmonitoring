from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.machine import Machine


class MachineRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, machine_id: int) -> Machine | None:
        """Поиск машины по integer id."""
        result = await self.db.execute(
            select(Machine).where(Machine.id == machine_id)
        )
        return result.scalar_one_or_none()

    async def touch_last_seen(self, machine_id: int) -> None:
        """Обновление last_seen по серверному времени."""
        await self.db.execute(
            update(Machine).where(Machine.id == machine_id).values(last_seen=func.now())
        )