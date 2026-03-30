from typing import List

from fastapi import APIRouter, status, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import create_user, get_users
from app.dependencies import get_db
from app.schemas import UserCreate, UserResponse, UserLockRequest
from app.services.user_service import lock_user, free_users

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=List[UserResponse])
async def get_users_endpoint(db: AsyncSession = Depends(get_db)):  # type: ignore
    """Эндпоинт получение всех юзеров"""
    return await get_users(session=db)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user_endpoint(user_in: UserCreate, db: AsyncSession = Depends(get_db)):  # type: ignore
    """Эндпоинт создания юзера"""
    return await create_user(session=db, user_in=user_in)


@router.post("/lock", response_model=UserResponse)
async def lock_user_endpoint(user_data: UserLockRequest, db: AsyncSession = Depends(get_db)): # type: ignore
    """Эндпоинт блокировки юзера"""
    result = await lock_user(session=db, project_id=user_data.project_id, env=user_data.env)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Нет свободных ботов для данного проекта и окружения"
        )
    return result


@router.post("/free")
async def free_users_endpoint(user_data: UserLockRequest, db: AsyncSession = Depends(get_db)): # type: ignore
    """Эндпоинт разблокировки юзеров"""
    result = await free_users(session=db, project_id=user_data.project_id, env=user_data.env)
    return {
        "status": "success",
        "freed_count": result
    }
