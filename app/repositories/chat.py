
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ChatSession, Message


# Создание новой чат-сессии
async def create_chat_session(
    session: AsyncSession,
    user_id: int
) -> ChatSession:
    new_session = ChatSession(user_id=user_id)

    session.add(new_session)
    await session.commit()
    await session.refresh(new_session)

    return new_session


# Получение чат-сессии пользователя
async def get_chat_session(
    session: AsyncSession,
    session_id: int,
    user_id: int
) -> ChatSession | None:
    statement = select(ChatSession).where(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    )

    result = await session.execute(statement)
    chat_session = result.scalar_one_or_none()

    return chat_session


# Сохранение сообщений
async def create_message_pair(
    session: AsyncSession,
    user_message: Message,
    bot_message: Message
) -> tuple[Message, Message]:
    session.add(user_message)
    session.add(bot_message)

    await session.commit()

    await session.refresh(user_message)
    await session.refresh(bot_message)

    return user_message, bot_message


# Получение истории переписки
async def get_messages(
    session: AsyncSession,
    session_id: int
) -> list[Message]:
    statement = (
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at, Message.id)
    )

    result = await session.execute(statement)
    messages = list(result.scalars().all())

    return messages
