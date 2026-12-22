from fastapi import FastAPI
from app.controllers import agent_controller

app = FastAPI(
    title="Service Health Monitoring Central Server",
    description="MVP: приём отчётов от агентов",
    version="0.1.0"
)

app.include_router(agent_controller.router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}