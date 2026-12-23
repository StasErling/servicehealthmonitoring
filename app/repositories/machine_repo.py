from sqlalchemy import select, update, func
from app.models.machine import Machine


class MachineRepository:
    def __init__(self, db):
        self.db = db

    async def touch_last_seen(self, machine_id: int) -> None:
        await self.db.execute(
            update(Machine).where(Machine.id == machine_id).values(last_seen=func.now())
        )