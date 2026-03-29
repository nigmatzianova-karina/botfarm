import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, text, String
from sqlalchemy.dialects.postgresql.base import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    """
    Сущность пользователя (бота) в системе BotFarm.

    Attributes:
        id (uuid.UUID): Уникальный идентификатор (Primary Key).
        created_at (datetime): Дата и время регистрации пользователя в системе (UTC).
        login (str): Почтовый адрес (Email), используется как уникальный логин.
        password (str): Хэшированный пароль (bcrypt) для доступа к аккаунту.
        project_id (uuid.UUID): Идентификатор проекта, к которому привязан бот.
        env (str): Тип окружения. Допустимые значения: 'prod', 'preprod', 'stage'.
        domain (str): Категория пользователя. Допустимые значения: 'canary', 'regular'.
        locktime (datetime, optional): Метка времени, до которой пользователь заблокирован.
            Если значение None или время истекло — пользователь считается свободным.
    """
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=text("TIMEZONE('utc', now())"))
    login: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    env: Mapped[str] = mapped_column(String(20), nullable=False)
    domain: Mapped[str] = mapped_column(String(20), nullable=False)
    locktime: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<User {self.login} (env={self.env})>"
