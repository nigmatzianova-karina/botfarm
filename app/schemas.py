import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class EnvType(str, Enum):
    PROD = "prod"
    PREPROD = "preprod"
    STAGE = "stage"


class DomainType(str, Enum):
    CANARY = "canary"
    REGULAR = "regular"


class UserBase(BaseModel):
    """Общие поля для всех схем пользователя"""
    login: EmailStr
    project_id: uuid.UUID
    env: EnvType
    domain: DomainType


class UserCreate(UserBase):
    """Схема для создания пользователя"""
    password: str = Field(min_length=6, max_length=100)


class UserResponse(UserBase):
    """Схема для ответа API"""
    id: uuid.UUID
    created_at: datetime
    locktime: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class UserLockRequest(BaseModel):
    """Данные для запроса на блокировку бота"""
    project_id: uuid.UUID
    env: EnvType
