from fastapi import APIRouter, Depends
from typing import List
from app.schemas.dashboard import MachineStatusResponseDto
from app.services.dashboard_service import DashboardService
from app.dependencies import get_dashboard_service

router = APIRouter(prefix="/api/v1/machines", tags=["dashboard"])

@router.get("/", response_model=List[MachineStatusResponseDto])
async def get_all_machines_status(
    service: DashboardService = Depends(get_dashboard_service)
):
    """Получение списка всех машин с агрегированным статусом."""
    pass

@router.get("/{machine_id}/status", response_model=MachineStatusResponseDto)
async def get_machine_status(
    machine_id: str,
    service: DashboardService = Depends(get_dashboard_service)
):
    """Детальный статус конкретной машины со списком проверок."""
    pass