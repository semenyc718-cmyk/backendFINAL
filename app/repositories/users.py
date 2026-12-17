
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import User
from app.schemas.user import UserRegister
from app.core.security import get_password_hash, verify_password


# Регистрация нового пользователя
async def create_user(
    session: AsyncSession,
    user_create: UserRegister
) -> User:
    user_data = user_create.model_dump(exclude=["password"])

    new_user = User(
        **user_data,
        hashed_password=get_password_hash(user_create.password)
    )

    session.add(new_user)
    await session.commit()

    return new_user


# Получение пользователя по имени
async def get_user_by_username(
    session: AsyncSession,
    username: str
) -> User | None:
    statement = select(User).where(User.username == username)
    result = await session.execute(statement)
    user = result.scalar_one_or_none()

    return user


# Получение пользователя по email
async def get_user_by_email(
    session: AsyncSession,
    email: str
) -> User | None:
    statement = select(User).where(User.email == email)
    result = await session.execute(statement)
    user = result.scalar_one_or_none()

    return user


# Получение пользователя по ID
async def get_user_by_id(
    session: AsyncSession,
    user_id: int
) -> User | None:
    return await session.get(User, user_id)


# Аутентификация пользователя
async def authenticate(
    session: AsyncSession,
    username: str,
    password: str
) -> User | None:
    user = await get_user_by_username(session, username)

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user
