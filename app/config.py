from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@postgres:5432/servicehealthmonitoring"

    class Config:
        env_file = ".env"


settings = Settings()