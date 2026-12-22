from fastapi import APIRouter, Depends
from app.schemas.agent import AgentReportRequestDto, AgentReportResponseDto
from app.services.agent_report_service import AgentReportService
from app.dependencies import get_agent_report_service

router = APIRouter(prefix="/api/v1/agent", tags=["agent"])


@router.post("/report", response_model=AgentReportResponseDto)
async def submit_report(
    report: AgentReportRequestDto,
    service: AgentReportService = Depends(get_agent_report_service)
):
    """Приём отчёта от агента. Валидация токена, запись результатов с дедупом."""
    return await service.process_report(report)