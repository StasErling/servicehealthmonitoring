from sqlalchemy import select
from app.models.check import Check


class CheckRepository:
    def __init__(self, db):
        self.db = db

    async def get_types(self, machine_id: int) -> dict:
        """check_id -> type для всех проверок машины."""
        res = await self.db.execute(
            select(Check.config["check_id"].astext, Check.type).where(Check.machine_id == machine_id)
        )
        return dict(res.all())