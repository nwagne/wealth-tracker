from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env", extra="ignore"
    )
    postgres_password: str
    postgres_port: int = 5432


settings = Settings()
url = URL.create(
    "postgresql+psycopg",
    username="wealth",
    password=settings.postgres_password,
    host="127.0.0.1",
    port=settings.postgres_port,
    database="wealth",
)
engine = create_engine(url)
SessionLocal = sessionmaker(engine)


class Base(DeclarativeBase):
    pass
