from fastapi import Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from app.repositories.dashboard_repo import DashboardRepository
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.dashboard_service import DashboardService

# --- Repositories Dependencies ---

def get_machine_repo(db: AsyncSession = Depends(get_db)):
    from app.repositories.machine_repo import MachineRepository

    return MachineRepository(db)


def get_check_repo(db: AsyncSession = Depends(get_db)):
    from app.repositories.check_repo import CheckRepository

    return CheckRepository(db)


def get_check_result_repo(db: AsyncSession = Depends(get_db)):
    from app.repositories.check_result_repo import CheckResultRepository

    return CheckResultRepository(db)

# --- Services Dependencies ---

def get_agent_report_service(
    machine_repo = Depends(get_machine_repo),
    check_repo = Depends(get_check_repo),
    result_repo = Depends(get_check_result_repo)
):
    from app.services.agent_report_service import AgentReportService

    return AgentReportService(machine_repo, check_repo, result_repo)


async def get_dashboard_service(db=Depends(get_db)):
    try:
        yield DashboardService(DashboardRepository(db))
    except (SQLAlchemyError, OSError) as error:
        raise HTTPException(503, "База данных недоступна") from error
