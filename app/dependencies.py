from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.machine_repo import MachineRepository
from app.repositories.check_repo import CheckRepository
from app.repositories.check_result_repo import CheckResultRepository
from app.services.agent_report_service import AgentReportService
from app.services.dashboard_service import DashboardService

# --- Repositories Dependencies ---
def get_machine_repo(db: AsyncSession = Depends(get_db)) -> MachineRepository:
    return MachineRepository(db)

def get_check_repo(db: AsyncSession = Depends(get_db)) -> CheckRepository:
    return CheckRepository(db)

def get_check_result_repo(db: AsyncSession = Depends(get_db)) -> CheckResultRepository:
    return CheckResultRepository(db)

# --- Services Dependencies ---
def get_agent_report_service(
    machine_repo: MachineRepository = Depends(get_machine_repo),
    check_repo: CheckRepository = Depends(get_check_repo),
    result_repo: CheckResultRepository = Depends(get_check_result_repo)
) -> AgentReportService:
    return AgentReportService(machine_repo, check_repo, result_repo)

def get_dashboard_service(
    machine_repo: MachineRepository = Depends(get_machine_repo),
    check_repo: CheckRepository = Depends(get_check_repo),
    result_repo: CheckResultRepository = Depends(get_check_result_repo)
) -> DashboardService:
    return DashboardService(machine_repo, check_repo, result_repo)