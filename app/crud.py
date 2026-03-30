from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import bcrypt

from app.models import User
from app.schemas import UserCreate


async def create_user(session: AsyncSession, user_in: UserCreate) -> User:
    """
    Создает нового пользователя с хешированным паролем
    """
    password_bytes = user_in.password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt).decode("utf-8")

    user_dict = user_in.model_dump(exclude={"password"})
    user_dict["password"] = hashed_password

    db_user = User(**user_dict)
    session.add(db_user)

    await session.flush()
    await session.refresh(db_user)

    return db_user


async def get_users(session: AsyncSession):
    stmt = (
        select(User)
        .order_by(
            User.created_at.desc()
        )
    )

    result = await session.execute(stmt)

    return result.scalars().all()
