## BookHelp

Чат-бот поддержки книжного магазина. Проект сделан на FastAPI,
данные хранятся в SQLite. Интерфейс сделан на HTML, CSS и JavaScript.

## Основные возможности

В приложении можно зарегистрироваться, войти в аккаунт,
отправлять сообщения боту, просматривать историю переписки
и очищать чат.

Бот отвечает на вопросы о книгах, заказах, доставке, оплате
и возврате. Ответы подбираются по ключевым словам.

## Используемые технологии

- Python
- FastAPI
- SQLAlchemy
- SQLite и aiosqlite
- Uvicorn
- Pydantic
- Alembic
- JWT
- Pytest
- HTML, CSS, JavaScript

## Структура проекта

- alembic
- app
  - api
  - core
  - models
  - repositories
  - schemas
  - services
  - frontend
  - main.py
- tests
- alembic.ini
- requirements.txt

## Запуск проекта

Команды нужно выполнить в терминале из папки проекта.
Для Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

После запуска приложение доступно по адресу http://127.0.0.1:8000

Документация Swagger http://127.0.0.1:8000/docs

## Примеры запросов

Регистрация POST /auth/register

```json
{
    "username": "reader",
    "email": "reader@example.com",
    "password": "password123"
}
```

Авторизация POST /auth/login

```json
{
    "username": "reader",
    "password": "password123"
}
```

Полученный access_token нужно вставить в Authorize в Swagger.

Создание диалога POST /chat/session

Тело запроса не требуется. В ответе приходит id диалога.

Отправка сообщения POST /chat/message

```json
{
    "session_id": 1,
    "content": "Сколько стоит доставка?"
}
```

Получение истории GET /chat/history/1

Вместо 1 нужно указать id своего диалога.

## Тестирование

Для запуска тестов

```powershell
python -m pytest -v
```