from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.machine import Machine
from typing import Optional

class MachineRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_hostname_and_token(self, hostname: str, token: str) -> Optional[Machine]:
        query = select(Machine).where(
            Machine.hostname == hostname,
            Machine.auth_token == token
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def update_last_seen(self, machine_id: int) -> None:
        stmt = update(Machine).where(Machine.id == machine_id).values(
            last_seen=func.now()
        )
        await self.session.execute(stmt)
        await self.session.commit()