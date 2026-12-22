import os


class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://localhost/shm")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", "90"))
    OFFLINE_TIMEOUT = int(os.getenv("OFFLINE_TIMEOUT", "300"))


settings = Settings()
