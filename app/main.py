
import logging

from pathlib import Path
from typing import Callable, Awaitable

from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles

from app.api.routes.auth import router as auth_router
from app.api.routes.chat import router as chat_router


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("bookhelp")


app = FastAPI(
    title="BookHelp API",
    description="Чат-бот поддержки книжного магазина"
)


# Логирование запросов и ошибок
@app.middleware("http")
async def log_requests(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    try:
        response = await call_next(request)

    except Exception:
        logger.exception(
            "Ошибка: %s %s",
            request.method,
            request.url.path
        )
        raise

    if response.status_code >= 400:
        logger.warning(
            "%s %s %s",
            request.method,
            request.url.path,
            response.status_code
        )
    else:
        logger.info(
            "%s %s %s",
            request.method,
            request.url.path,
            response.status_code
        )

    return response


# Подключение роутеров
app.include_router(auth_router)
app.include_router(chat_router)


# Подключение frontend
app.mount(
    "/",
    StaticFiles(
        directory=Path(__file__).parent / "frontend",
        html=True
    ),
    name="frontend"
)
