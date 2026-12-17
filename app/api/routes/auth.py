
from datetime import timedelta

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models import User
from app.api.deps import SessionDep
from app.core.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token
)
from app.repositories.users import (
    create_user,
    get_user_by_username,
    get_user_by_email,
    authenticate
)
from app.schemas.user import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse
)


router = APIRouter(
    prefix="/auth",
    tags=["Авторизация"]
)


# Регистрация пользователя
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(
    user_data: UserRegister,
    session: SessionDep
) -> User:
    existing_username = await get_user_by_username(
        session,
        user_data.username
    )

    existing_email = await get_user_by_email(
        session,
        user_data.email
    )

    if existing_username or existing_email:
        raise HTTPException(
            status_code=400,
            detail="Пользователь с таким именем или email уже существует"
        )

    try:
        new_user = await create_user(session, user_data)
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=400,
            detail="Пользователь уже существует"
        )

    return new_user


# Авторизация пользователя
@router.post("/login", response_model=TokenResponse)
async def login(
    user_data: UserLogin,
    session: SessionDep
) -> TokenResponse:
    user = await authenticate(
        session=session,
        username=user_data.username,
        password=user_data.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Неверное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token_expires = timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer"
    )
