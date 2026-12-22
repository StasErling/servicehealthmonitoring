from fastapi.staticfiles import StaticFiles
from app.main import app

app.mount("/", StaticFiles(directory="frontend/dist", html=True))
