from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.check import Check


class CheckRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_types(self, machine_id: int) -> dict[str, str]:
        """Возвращает маппинг check_id -> type для всех проверок машины."""
        result = await self.db.execute(
            select(Check.config["check_id"].astext, Check.type).where(
                Check.machine_id == machine_id
            )
        )
        return dict(result.all())