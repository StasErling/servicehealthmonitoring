from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import get_dashboard_service
from app.schemas.dashboard import Dashboard, MachineStatusResponseDto

router = APIRouter(prefix="/api/v1", tags=["dashboard"])


@router.get("/dashboard", response_model=Dashboard)
async def dashboard(response: Response, service=Depends(get_dashboard_service)):
    response.headers["Cache-Control"] = "no-store"
    return await service.get_dashboard()


@router.get("/machines/", response_model=list[MachineStatusResponseDto])
async def get_all_machines_status(service=Depends(get_dashboard_service)):
    return await service.get_all_machines_status()


@router.get("/machines/{machine_id}/status", response_model=MachineStatusResponseDto)
async def get_machine_status(machine_id: int, service=Depends(get_dashboard_service)):
    machine = await service.get_machine_status(machine_id)
    if machine is None:
        raise HTTPException(404, "Машина не найдена")
    return machine
