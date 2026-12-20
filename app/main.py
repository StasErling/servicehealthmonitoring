from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.controllers.dashboard_controller import router
from app.controllers.reporting import router as reporting_router

app = FastAPI(title="Мониторинг сервисов")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_methods=["GET"],
)
app.include_router(router)
app.include_router(reporting_router)
