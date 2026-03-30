from typing import Optional

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Настройки приложения.
    ВСЕ чувствительные данные должны быть в .env файле!
    """
    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str
    db_host: str
    db_port: str
    secret_key: SecretStr

    database_url: Optional[str]

    debug: bool = False
    app_env: str = "production"
    lock_timeout_seconds: int = 3600

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    @field_validator("postgres_user", "postgres_db", "db_host", "db_port", mode="before")
    @classmethod
    def validate_not_empty(cls, v: str, info) -> str:
        """Проверяем, что обязательные поля не пустые"""
        if not v or v.strip() == "":
            raise ValueError(f"{info.field_name} must be set in .env file")
        return v.strip()

    @field_validator("database_url", mode="before")
    @classmethod
    def build_database_url(cls, v: Optional[str], info) -> Optional[str]:
        """Если DATABASE_URL не задан, вернём None (будет собран позже)"""
        return v if v else None

    @property
    def database_url_with_auth(self) -> str:
        """Получить URL с подставленными паролями"""
        if self.database_url:
            return self.database_url

        return (
            f"postgresql+asyncpg://{self.postgres_user}:"
            f"{self.postgres_password.get_secret_value()}@"
            f"{self.db_host}:{self.db_port}/{self.postgres_db}"
        )

    @property
    def sync_database_url(self) -> str:
        """Синхронная версия для Alembic"""
        return self.database_url_with_auth.replace("+asyncpg", "")

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_testing(self) -> bool:
        return self.app_env == "testing"


settings = Settings(_env_file_=".env") # type: ignore

if __name__ == "__main__":
    print("Настройки загружены из .env")
    print(f"Postgres user: {settings.postgres_user}")
    print(f"Postgres host: {settings.db_host}:{settings.db_port}")
    print(f"Database: {settings.postgres_db}")
    print(f"Debug mode: {settings.debug}")
    print(f"Secret key set: {bool(settings.secret_key.get_secret_value())}")
