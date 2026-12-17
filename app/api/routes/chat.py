
from fastapi import APIRouter, HTTPException, status, Path

from app.api.deps import SessionDep, CurrentUserDep
from app.models import Message, ChatSession
from app.schemas.chat import (
    ChatSessionResponse,
    ChatMessageCreate,
    ChatMessageResponse,
    ChatHistoryResponse
)
from app.repositories.chat import (
    create_chat_session,
    get_chat_session,
    create_message_pair,
    get_messages
)
from app.services.chat_service import get_bot_response


router = APIRouter(prefix="/chat", tags=["Чат"])


# Создание новой чат-сессии
@router.post("/session", response_model=ChatSessionResponse)
async def create_session(
    session: SessionDep,
    current_user: CurrentUserDep
) -> ChatSession:
    new_session = await create_chat_session(
        session,
        current_user.id
    )

    return new_session


# Отправка сообщения
@router.post("/message", response_model=ChatMessageResponse)
async def send_message(
    message_data: ChatMessageCreate,
    session: SessionDep,
    current_user: CurrentUserDep
) -> Message:
    chat_session = await get_chat_session(
        session,
        message_data.session_id,
        current_user.id
    )

    if chat_session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Чат-сессия не найдена"
        )

    user_message = Message(
        session_id=chat_session.id,
        sender="user",
        content=message_data.content
    )

    bot_message = Message(
        session_id=chat_session.id,
        sender="bot",
        content=get_bot_response(message_data.content)
    )

    await create_message_pair(
        session,
        user_message,
        bot_message
    )

    return bot_message


# Получение истории переписки
@router.get(
    "/history/{session_id}",
    response_model=ChatHistoryResponse
)
async def get_chat_history(
    session: SessionDep,
    current_user: CurrentUserDep,
    session_id: int = Path(gt=0)
) -> ChatHistoryResponse:
    chat_session = await get_chat_session(
        session,
        session_id,
        current_user.id
    )

    if chat_session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Чат-сессия не найдена"
        )

    messages = await get_messages(
        session,
        session_id
    )

    return ChatHistoryResponse(
        session_id=session_id,
        messages=messages
    )
