from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.controllers.dashboard_controller import router
from app.controllers.reporting import router as reporting_router
from app.controllers.agent_controller import router as agent_router

app = FastAPI(
    title="Мониторинг сервисов",
    version="0.1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_methods=["GET"],
)
app.include_router(router)
app.include_router(reporting_router)
app.include_router(agent_router)
