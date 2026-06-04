# FastAPI KR5 — управление задачами, WebSocket-чат и DI

REST API для управления задачами, WebSocket-комнаты для обмена сообщениями, внедрение зависимостей и проверка прав доступа (роли `user` / `admin`).

## Стек

- Python 3.12
- FastAPI + Pydantic v2
- Uvicorn
- pytest + Starlette TestClient
- Docker / docker compose

## Структура проекта

```
app/
  main.py              # точка входа, /health
  dependencies.py      # get_current_user, require_admin, get_storage
  schemas.py           # Pydantic-схемы (валидация ввода/вывода API)
  storage.py           # in-memory хранилище задач
  websocket_manager.py # RoomManager для WebSocket
  models/
    task.py            # доменная модель Task + enum TaskStatus
  routers/
    tasks.py           # /tasks
    users.py           # /users
    admin.py           # /admin
    ws.py              # WebSocket /ws/rooms/{room_id} и /rooms/{room_id}/users
tests/                 # интеграционные тесты
```

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Документация Swagger UI: http://localhost:8000/docs

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
# []

curl http://localhost:8000/health
# {"status":"ok","env":"docker"}
```

## Авторизация

Для имитации авторизации используются заголовки:

- `X-User-Id` — идентификатор пользователя (обязателен, должен приводиться к `int`)
- `X-User-Role` — роль (`user` по умолчанию, либо `admin`)

Без корректного `X-User-Id` API возвращает `401`.

## Основные эндпоинты

| Метод  | Маршрут                       | Описание                                   |
|--------|-------------------------------|--------------------------------------------|
| POST   | /tasks                        | Создать задачу (201)                       |
| GET    | /tasks                        | Список задач (фильтры status/min_priority) |
| GET    | /tasks/{id}                   | Получить задачу                            |
| PATCH  | /tasks/{id}/status            | Изменить статус                            |
| DELETE | /tasks/{id}                   | Удалить свою задачу (204)                  |
| GET    | /users/me                     | Текущий пользователь                       |
| GET    | /users/{id}                   | Пользователь по id                         |
| GET    | /admin/stats                  | Статистика (только admin)                  |
| DELETE | /admin/tasks/{id}             | Удалить любую задачу (admin)               |
| GET    | /health                       | Проверка состояния                         |
| WS     | /ws/rooms/{room_id}?username= | WebSocket-комната                          |
| GET    | /rooms/{room_id}/users        | Активные пользователи комнаты              |

## WebSocket

Подключение: `/ws/rooms/{room_id}?username=alice`. Без `username` (или из одних пробелов) соединение закрывается с кодом `1008`.

Отправка сообщения:

```json
{ "type": "message", "text": "Всем привет" }
```

Рассылка всем участникам комнаты:

```json
{ "type": "message", "room_id": "python", "username": "alice", "text": "Всем привет" }
```

Сообщение длиннее 300 символов:

```json
{ "type": "error", "detail": "Message is too long" }
```

## Что покрыто

- **Задание 1** — REST API задач, разделение на роутеры/схемы/зависимости, корректные HTTP-статусы, тесты в `tests/test_tasks.py`.
- **Задание 2** — `Dockerfile`, `docker-compose.yml`, `.dockerignore`, маршрут `/health`, тест `tests/test_health.py`.
- **Задание 3** — класс `RoomManager`, WebSocket-маршрут, `/rooms/{room_id}/users`, тесты в `tests/test_websocket.py`.
- **Задание 4** — модульная архитектура (`routers/tasks.py`, `users.py`, `admin.py`), зависимости `get_current_user`, `require_admin`, `get_storage`, группировка по тегам в Swagger, тесты в `tests/test_dependencies_and_routing.py`.