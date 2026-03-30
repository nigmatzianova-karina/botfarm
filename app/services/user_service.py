from datetime import datetime, timedelta
import uuid

from sqlalchemy import select, or_, update, CursorResult, Result
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


async def lock_user(session: AsyncSession, project_id: uuid.UUID, env: str):
    """
    Ищет свободного бота и блокирует его на 1 час.
    Свободным считается бот, у которого locktime IS NULL или locktime < NOW.
    """
    now = datetime.utcnow()

    stmt = (
        select(User)
        .where(
            User.project_id == project_id,
            User.env == env,
            or_(
                User.locktime == None,
                User.locktime < now
            )
        )
        .limit(1)
        .with_for_update(skip_locked=True)
    )

    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user:
        user.locktime = now + timedelta(hours=1)

        session.add(user)
        await session.flush()
        await session.refresh(user)

        return user
    return None


async def free_users(session: AsyncSession, project_id: uuid.UUID, env: str):
    """
    Массово освобождает всех ботов конкретного проекта и окружения.
    Устанавливает locktime в None.
    Возвращает количество освобожденных ботов.
    """
    stmt = (
        update(User)
        .where(
            User.project_id == project_id,
            User.env == env,
        )
        .values(locktime=None)
        .execution_options(synchronize_session="fetch")
    )

    result: Result = await session.execute(stmt)
    cursor_result: CursorResult = result  # type: ignore
    return cursor_result.rowcount
