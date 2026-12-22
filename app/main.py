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

#from fastapi import FastAPI
#from app.controllers import agent_controller
#
#app = FastAPI(
#    title="Service Health Monitoring Central Server",
#    description="MVP: приём отчётов от агентов",
#    version="0.1.0"
#)
#
#app.include_router(agent_controller.router)
#
#@app.get("/health")
#async def health_check():
#    return {"status": "ok"}
